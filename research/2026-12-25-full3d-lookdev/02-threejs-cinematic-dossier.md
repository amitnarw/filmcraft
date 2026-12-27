# 02 — Three.js r178 cinematic dossier (WebGL frame-capture pipeline)

**Scope:** implementation notes for Film 003 v4, verified against the installed `three@0.178.0` in `projects/remotion/node_modules/three` on 25 Dec 2026. This is the **WebGLRenderer + addons** path (`three/addons/...`), not the r18x WebGPU/TSL pipeline. Anything marked **MUST** is needed for the film’s premium bar; **NICE** is optional polish; **SKIP** is a time-sink or a visual risk here.

**Verified locally**
- r178 addons present: `EffectComposer`, `RenderPass`, `GTAOPass`, `BokehPass`, `UnrealBloomPass`, `OutputPass`, `TexturePass`, `ShaderPass`, `SSAARenderPass`, `TAARenderPass`, `SSAOPass`, `Reflector`, `FullScreenQuad`, `RoundedBoxGeometry`, `BufferGeometryUtils`.
- The HDR-accumulation chain below was run in headless desktop Chrome via Playwright on this machine (AMD Radeon iGPU, `ANGLE ... Direct3D11`) at 540×960 with GTAO(Default) + BokehPass + 3-subframe accumulation + TexturePass→Bloom→OutputPass→Grade, zero page errors. Files: `_test/accum.html`, `_test/accum.js`, `_test/run.cjs`, still `_test/accum-test.png`. 1080×1920 timing on heavy sets is still unmeasured.
- v3 proof baseline (local): 720 frames at 1080×1920, 4 pages, 4 parallel pages, avg 224 ms/frame including `page.screenshot` JPEG q95, 44.5 s wall render, 28.3 s x264 slow encode. Treat that as the *floor*, not the budget for this stack.

---

## 0. The recommended per-frame pipeline (read this first)

```
For each output frame f (0-based, 30 fps):
  clear accumRT (HalfFloat linear, 1080×1920, no depth)

  Repeat k = 0..N-1   (N = 1 draft, 3 final default, 4 hero/fast):
    u  = (k + 0.5) / N
    t  = (f + SHUTTER * (u - 0.5)) / 30        // SHUTTER = 0.5 (180° shutter → 1/60 s exposure)
    setTime(t)                                  // pure function: pose camera, lights, character, FX, shaders
    jitter x/y in [-0.5, 0.5] px from Halton(k+1; 2, 3)   // supersampled AA + temporal samples
    hdrComposer.render(1/30)                    // RenderPass → [GTAO Default] → [Bokeh]
    accumRT += hdrComposer.readBuffer.texture * (1/N)     // additive FullScreenQuad, no tone map

  clear jitter; seed grain with f
  displayComposer.render(1/30):
    TexturePass(accumRT.texture)                // still linear HDR
    → UnrealBloomPass (once per frame, not per subframe)
    → OutputPass (renderer tone mapping + sRGB)
    → GradePass (display-space contrast, split tone, halation, vignette, deterministic grain)
  page.screenshot()
```

Why this order:
- **DOF and GTAO need scene depth**, which changes per subframe → they run inside `hdrComposer`.
- **Bloom is a lens/sensor effect on the integrated exposure** → run once on the accumulated linear image. Cheaper and temporally calmer.
- **Tone map + sRGB happen once** on the averaged linear HDR result. Averaging in sRGB/8-bit would crush highlights and produce wrong motion blur.
- **No history between frames** → every frame is a pure function of `f`; worker pages are independent and deterministic.

Pass-order rule: **RenderPass → GTAO (Default) → Bokeh → accumulation → Bloom → OutputPass → Grade**. Both GTAO and Bokeh temporarily override scene materials; they must be before accumulation and before any pass that expects final linear color.

---

## 1. Colour pipeline, tone mapping, grade (MUST)

### What it buys
A coherent filmic response: warm practicals roll off without clipping, night shadows hold colour, bloom and grain behave like a photographed image instead of a viewport readout. Tone mapping choice is the single biggest determinant of how red warning lines, amber lamps and cyan data lights read.

### The r178 facts
- Supported `renderer.toneMapping`: `NoToneMapping`, `LinearToneMapping`, `ReinhardToneMapping`, `CineonToneMapping`, `ACESFilmicToneMapping`, `AgXToneMapping`, `NeutralToneMapping`, `CustomToneMapping`. `OutputPass` supports ACES, AgX, Neutral, Cineon, Reinhard, Linear (reads the renderer settings and applies colour-space conversion).
- `EffectComposer` internal targets default to **HalfFloatType**. Keep that; do not set a `UnsignedByteType` target for the HDR composer.
- v3 proof used `ACESFilmicToneMapping`, exposure 0.90, OutputPass then a display-space grade. It observed that the HDR red bill line read **orange-red/salmon** rather than deep crimson under ACES + bloom — the classic ACES red hue shift. Plan for it.

### Recommendation
1. **Pick ACES or AgX once for the whole film; don’t mix.** Start tests with **ACES Filmic** for the warm/cool punch (exposure ~0.85–1.05), then A/B the gauge, bill line and red pulses under **AgX** (more hue-preserving highlight roll-off, flatter starting contrast; needs +contrast and saturation in Grade). Use **Neutral** only if you need product-accurate colours and accept less “cinema”.
2. **Restrain saturated reds in HDR** regardless of mapper: base albedo around `#c21a28`/`#b01822`; emissive intensity 1.2–3.0 rather than 10+. If red is the story colour (bill line, cap, cost pulses), check patches at exposure or switch that shot family to AgX.
3. **Tag textures correctly:** albedo/emissive canvases `texture.colorSpace = THREE.SRGBColorSpace`; roughness/metalness/normal/AO/data maps stay `NoColorSpace` (default).
4. **Grade in display space after OutputPass**, not before tone mapping (unless you deliberately want a linear grade). Keep the grade restrained: contrast around pivot ~0.40, gentle cool-shadow/warm-highlight split, slight desaturation of extreme gamut, vignette, fine grain. Halation (warm red-orange bleed around highlights) is a nice film touch.
5. **Never double tone-map:** if you use `OutputPass`, set `renderer.toneMapping` and let OutputPass do it; don’t add another ACES shader in Grade. If you write your own combined tone-map+grade pass, remove OutputPass and apply tone mapping there. Direct `renderer.render(scene,camera)` to canvas (no composer) tone-maps automatically; inside an HDR composer before OutputPass it does not.

### Minimal pattern (grade already in tested form in `_test/accum.js`)
```js
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; // or THREE.AgXToneMapping
renderer.toneMappingExposure = 0.95;

const disp = new EffectComposer(renderer);              // HalfFloat targets by default
disp.addPass(new TexturePass(accumRT.texture));         // accumulated linear HDR
disp.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), 0.30, 0.55, 1.0));
disp.addPass(new OutputPass());                         // ACES/AgX + linear→sRGB
disp.addPass(gradePass);                                // ShaderPass, display-space finish
```

### Display-space grade shader (compact, tested shape)
```glsl
uniform sampler2D tDiffuse; uniform float uSeed; uniform vec2 uRes;
varying vec2 vUv;
float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x*p.y); }
void main(){
  vec3 c = texture2D(tDiffuse, vUv).rgb;              // sRGB-encoded display values
  // 1. filmic contrast around pivot (do not crush blacks to zero)
  c = (c - 0.40) * 1.06 + 0.405;
  float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
  // 2. gentle split tone: cool shadows / warm highlights
  c += vec3(-0.006, 0.002, 0.012) * (1.0 - smoothstep(0.0, 0.42, l));
  c += vec3( 0.012, 0.005,-0.010) * smoothstep(0.50, 1.0, l);
  // 3. keep saturation from looking like a game screenshot
  l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = mix(vec3(l), c, 0.955);
  // 4. vignette (ellipse slightly wider than the 9:16 frame)
  vec2 q = (vUv - 0.5) * vec2(1.06, 1.0);
  c *= mix(1.0, 0.70, smoothstep(0.32, 0.82, length(q)));
  // 5. luminance-weighted grain, deterministic per frame (uSeed = f*17 + 3)
  float g = hash(vUv * uRes + uSeed) - 0.5;
  c += g * 0.040 * (0.55 + 0.45 * (1.0 - smoothstep(0.2, 0.95, l)));
  gl_FragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
}
```
Gotchas: clamp at the end or bright grain in highlights wraps; evaluate `length(q)` in rectangular normalized pixels — aspect already applied via `vec2(1.06,1.0)`; don’t seed grain with `Math.random()`; grain runs **after** accumulation (one seed per output frame).

---

## 2. Image-based lighting with PMREM (MUST)

### What it buys
Physically plausible ambient fill and specular reflections on metal, glass, wet asphalt and skin without extra lights. Night scenes need a controlled environment (dark blue sky + a few bright practical/streak sources) so metals don’t go black and wet surfaces pick up lamp colour.

### Cost
One-off at load (PMREM `fromScene`/`fromEquirectangular` is milliseconds to a few hundred ms), negligible per frame. VRAM: one cube-UV PMREM target.

### r178 facts
- `new THREE.PMREMGenerator(renderer)`; methods `fromScene(scene, sigma=0, near=0.1, far=100, options={size, position})`, `fromEquirectangular(texture)`, `fromCubemap(cubemap)`, `compileEquirectangularShader()`, `compileCubemapShader()`, `dispose()`.
- Result render targets are **owned by the caller**; dispose them yourself. `PMREMGenerator.dispose()` only frees generator internals.
- `scene.environment` can be assigned `rt.texture`; control with `scene.environmentIntensity` (r178) and `scene.environmentRotation` (Euler) and `scene.backgroundBlurriness`/`backgroundIntensity` if used as background.

### Minimal pattern — procedural night environment (no file downloads)
```js
function buildNightEnvironment(renderer) {
  const env = new THREE.Scene();
  env.background = new THREE.Color(0x0a1420);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(20, 24, 12),
    new THREE.MeshBasicMaterial({ color: 0x16304f, side: THREE.BackSide }));
  env.add(dome);
  // horizon glow: cheap emissive strip
  const band = new THREE.Mesh(new THREE.CylinderGeometry(8, 8, 1.4, 32, 1, true),
    new THREE.MeshBasicMaterial({ color: new THREE.Color(0.18, 0.32, 0.50), side: THREE.BackSide }));
  band.position.y = 1.0; env.add(band);
  // warm practicals as HDR cards: values >1 are what specular needs
  for (const [x, y, z, r, g, b] of [[3, 4, 2, 10, 5, 2.2], [-4, 3.2, 1, 6, 3, 1.4], [0.5, 5, -5, 4, 7, 12]]) {
    const card = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.9),
      new THREE.MeshBasicMaterial({ color: new THREE.Color(r, g, b), side: THREE.DoubleSide }));
    card.position.set(x, y, z); card.lookAt(0, 1, 0); env.add(card);
  }
  const pmrem = new THREE.PMREMGenerator(renderer);
  const rt = pmrem.fromScene(env, 0.04);       // sigma rad
  pmrem.dispose();
  env.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } });
  return rt;                                    // keep rt; dispose when scene is torn down
}
const envRT = buildNightEnvironment(renderer);
scene.environment = envRT.texture;
scene.environmentIntensity = 0.55;             // night ambient must stay below direct pools
```

### Equirectangular HDRI route (Poly Haven CC0, e.g. `cobblestone_street_night`, `courtyard_night`, `dikhololo_night`)
```js
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
const hdr = await new RGBELoader().loadAsync('/assets/hdri/night_2k.hdr');
hdr.mapping = THREE.EquirectangularReflectionMapping;
const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromEquirectangular(hdr);
scene.environment = envRT.texture;
scene.environmentIntensity = 0.35;   // 0.25–0.6 for night; HDRI daylight values are much brighter
hdr.dispose(); pmrem.dispose();
// Optional: scene.background = envRT.texture; scene.backgroundBlurriness = 0.35; scene.backgroundIntensity = 0.5;
```
Gotchas: a daylight HDRI as environment makes night scenes grey and flat — use night/indoor HDRIs, lower `environmentIntensity`, rotate, or rely on direct lights; `metalness:1` objects with no env are black; don’t regenerate per frame; PMREM output minimum face size 256; keep raw HDR texture for background separately if you want it unblurred.

---

## 3. Motivated lighting rig (MUST)

### What it buys
The “Zack D.” look is strongly lit, not under-lit. One motivated warm key pool, a cool rim/fill to carve silhouettes, visible practical sources in frame, and darkness elsewhere. Night ≠ low contrast.

### Cost
Each real light adds fragment-shader cost across lit pixels. 3–6 lights per scene is normal; 8 is upper limit on this iGPU. Shadow-casting lights are much more expensive (extra depth render per subframe). Use emissive meshes for décor lights; they cost no shading and drive bloom.

### Minimal pattern (per scene, tune by histogram)
```js
// warm practical: lamp shade mesh is emissive; SpotLight is the actual light
const lampSpot = new THREE.SpotLight(0xffb15e, 2.4, 9, 0.72, 0.85, 2); // (color, cd, range, angle, penumbra, decay)
lampSpot.position.set(0.35, 0.82, 0.25);
lampSpot.target.position.set(-0.10, 0.55, 0.20);
scene.add(lampSpot, lampSpot.target);
lampSpot.castShadow = true;
lampSpot.shadow.mapSize.set(2048, 2048);
lampSpot.shadow.camera.near = 0.05; lampSpot.shadow.camera.far = 6;
lampSpot.shadow.bias = -0.0004; lampSpot.shadow.normalBias = 0.035;
lampSpot.shadow.camera.fov = 60; // match effective cone; keep tight
// lamp shade glow (visible source) — HDR so bloom triggers
const shadeMat = new THREE.MeshStandardMaterial({ color: 0x6b4a2a, roughness: 0.8,
  emissive: new THREE.Color(1.0, 0.48, 0.16), emissiveIntensity: 2.6 });

// cool exterior rim/fill: no shadow
const moonRim = new THREE.DirectionalLight(0x7fa8ff, 1.6); moonRim.position.set(4, 6, -2); scene.add(moonRim);
const skyFill = new THREE.HemisphereLight(0x6f8fbf, 0x1a1410, 0.5); scene.add(skyFill);
// a tiny unshadowed warm bounce near skin/paper helps faces without flattening
const bounce = new THREE.PointLight(0xffb070, 0.35, 2.5, 2); bounce.position.set(0.1, 0.85, 0.7); scene.add(bounce);
```
Note on intensities: r178 is physically based by default (Spot/Point intensity in candela, Directional in lux, decay 2). The right numbers depend on distance, exposure and albedo; the values above are starting points for a small interior set, not universal. Exterior floods need tens–hundreds of candela, directional moon/rim ~0.5–3 lux. Judge by exposure and sampled pixel stats, not by “is the number large”.

### Gotchas
- `RectAreaLight` has **no shadows** and needs `RectAreaLightUniformsLib.init()` from `three/addons/lights/RectAreaLightUniformsLib.js`; good for soft window spill/under-cabinet fill, not as the sole key.
- Keep light count constant across frames. Toggling visibility/add/remove changes the shader light count and can trigger recompiles/stalls. Animate `intensity`/`color` only.
- Shadowed key light: tighten `shadow.camera.near/far` and cone; `normalBias` 0.02–0.05 (metres) removes acne on PBR surfaces; use `PCFSoftShadowMap`.
- Shadow map updates: with static casters and only camera moves, update once; with animated characters/props, `renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = true` once before each `hdrComposer.render` (v3 pattern; Bokeh depth pass reuses it). If you forget `needsUpdate`, shadows freeze.
- Three visible light sources stated repeatedly as “practical in frame” can be the emissive mesh + bloom while only 1–2 have real lights; don’t add 12 real point lights for a server room.

---

## 4. Soft shadows and contact grounding (MUST)

### What it buys
Objects stop floating. Soft shadow pools under character/table and crisp occluders under railings/fences/fans create the “built set” feel.

### Cost
`PCFSoftShadowMap` per shadow-casting light = an extra depth pass over shadow casters per subframe. One 2048² shadow map is cheap relative to GTAO/Bokeh; three are not. Blob contact shadows cost one transparent quad each.

### Minimal patterns
A. **Shadow map (one key, PCFSoft)**
```js
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = false;         // we update deliberately once per frame (or per subframe if needed)
function beforeFrame(shadowDirty) {
  if (shadowDirty) renderer.shadowMap.needsUpdate = true;
}
// mesh.castShadow = true for hero props, character, big furniture, cooled racks; receiveShadow = true for floors/walls/table
```
B. **Blob contact shadow decal** (cheap, always works)
```js
function contactShadow(w, d, opacity = 0.5) {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d');
  const grd = g.createRadialGradient(64,64,4,64,64,62);
  grd.addColorStop(0,'rgba(0,0,0,0.95)'); grd.addColorStop(0.55,'rgba(0,0,0,0.45)'); grd.addColorStop(1,'rgba(0,0,0,0)');
  g.fillStyle = grd; g.fillRect(0,0,128,128);
  const tex = new THREE.CanvasTexture(c);
  const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity, depthWrite: false, color: 0x000000,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1, toneMapped: false });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), mat);
  m.rotation.x = -Math.PI/2; m.position.y = 0.003; m.renderOrder = 1;
  return m;
}
```
Use it under mugs, bills, chair legs, transformers, breaker cabinets, fence posts; stretch/rotate to match the light direction if needed. Add a soft vertical gradient card behind furniture on walls, and dark seam strips where walls meet floors/ceilings (ambient-occlusion geometry) — these sell rooms even when GTAO is off.

C. **GTAO** (next section) for dynamic contact in close-ups.

Gotchas: shadow acne vs peter-panning — tune `normalBias`; don’t apply `castShadow` to transparent cones/steam cards; large open world shadow camera frustums kill resolution — limit shadow camera to the foreground set and fake distant contact with blobs; `Reflector` renders the scene from a virtual camera, so it may update shadows once more if autoUpdate is on — keep autoUpdate off.

---

## 5. Ambient occlusion: GTAO / SSAO / baked (NICE→MUST in hero close-ups; fakes MUST)

### What it buys
Dark contact lines in corners, under racks, around table props, inside breaker cabinets and around fingers. It adds the “rendered” density cheap lighting alone misses.

### r178 reality
- `GTAOPass(scene, camera, width, height)` exists and is higher quality than `SSAOPass`; `SAO` is legacy.
- **Critical API gotcha:** `gtaoPass.output = GTAOPass.OUTPUT.Denoise` shows **only the AO buffer** (debug); `OUTPUT.AO` shows raw AO; `OUTPUT.Diffuse` shows unmodified colour. For a lit frame use **`GTAOPass.OUTPUT.Default`** (default 0), which draws scene colour and blends denoised AO via `blendIntensity`. The official r178 GTAO example sets `Denoise` because it is demonstrating the AO buffer — do not copy that line into a beauty pipeline.
- In Default mode, GTAO renders its own normal+depth G-buffer (one scene override pass at GTAO size), computes AO, Poisson-denoises, then blends.
- Cost: roughly one extra scene render (override material) + two full-screen AO/denoise dispatches, per call. With 3 subframes, that is 3 extra G-buffer renders per output frame. Run half-res for non-hero shots if needed (`gtao.setSize(W/2, H/2)` **after** composer sizing; `composer.addPass`/`composer.setSize` will reset it to full).

### Minimal pattern (verified in `_test/accum.js`)
```js
const gtao = new GTAOPass(scene, camera, W, H);
gtao.output = GTAOPass.OUTPUT.Default;          // composite, NOT Denoise
gtao.blendIntensity = 0.8;
gtao.updateGtaoMaterial({ radius: 0.45, distanceExponent: 1.4, thickness: 1.0, scale: 1.0,
  samples: 16, distanceFallOff: 1.0, screenSpaceRadius: false });
gtao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 4, radiusExponent: 1.0, rings: 2, samples: 16 });
hdrComposer.addPass(gtao);
// optional half-res for wide/cheap shots, AFTER addPass/setSize:
// gtao.setSize(Math.round(W/2), Math.round(H/2));
```
Tune `radius` to scene scale: metres sets (kitchen, gauge, law desk) 0.1–0.6; server aisle 0.3–0.8. Official example defaults above are good starting points. `blendIntensity` 0.6–0.9; if corners look like black dirt, lower it before lowering `scale`.

### The transparent-FX gotcha (important)
GTAO’s G-buffer pass uses `scene.overrideMaterial = MeshNormalMaterial`, which is opaque. It hides `Points`/`Line` but **not transparent meshes**. Steam cards, additive light cones, glow planes and glass panes would be rasterised as opaque normal geometry and corrupt AO and edges. Patch the pass so FX are hidden only during the G-buffer render:
```js
const baseOverride = gtao._overrideVisibility.bind(gtao);
gtao._overrideVisibility = function () {
  baseOverride();
  scene.traverse(o => {
    if (o.isMesh && o.material && (o.material.transparent || o.material.depthWrite === false)) o.visible = false;
  });
};
```
(`baseOverride` caches original visibility for every object and sets points/lines invisible; `_restoreVisibility` then restores everything, including the FX you hid.) Mark any opaque decal that *should* occlude in AO with `userData.keepInAO = true` and respect that flag.

### Alternatives / complements
- **Baked/geometry AO (cheap, use everywhere):** contact blob decals (§4), dark seam strips, wall gradient cards, vertex colours on corners, low-res `aoMap` on repeated wall/floor materials. For `aoMap`, r178 samples the texture channel set by `map.channel`: add `geometry.setAttribute('uv1', ...)`, set `aoMap.channel = 1`; or keep `channel = 0` to reuse primary UVs.
- **Don’t** use SSAO + GTAO together; pick one.
- GTAO is screen-space: it disappears at frame edges, can halo around foreground silhouettes, and fails on very thin geometry; do not use it as the only grounding for hero props in macro shots. Contact blobs + shadows cover that.
- For town/grid wide shots and fast crane shots, **disable GTAO**; fog, emissive windows and contact blobs do more for less.

---

## 6. Depth of field: BokehPass (MUST where lens wants it; NICE elsewhere)

### What it buys
A photographic hierarchy: bill needle/paper crisp while face and window melt; gauge digits crisp while sodium lamps become bokeh; law desk pen/seal crisp while bookshelf is soft. It also hides background weaknesses and adds “expensive lens” feel.

### r178 facts and cost
- `new BokehPass(scene, camera, { focus, aperture, maxblur })`; 41-tap gather from a fixed disc (not physical bokeh); `focus` is distance along the camera look axis in world units; larger `aperture` = shallower focus; `maxblur` is a UV-space clamp (0.01–0.02 typical).
- BokehPass renders its own depth pass (MeshDepthMaterial, RGBA depth packing) + blur composite → **one extra scene render per call**. With 3 subframes it triples; use it only on shots that need it, and consider 3 subframes cap there.
- Update values at runtime through `bokeh.uniforms.focus.value`, `.aperture.value`, `.maxblur.value`. Enable/disable per shot with `bokeh.enabled = true/false` (toggling pass enabled doesn’t change shader programs).

### Minimal pattern with rack focus
```js
const bokeh = new BokehPass(scene, camera, { focus: 1.2, aperture: 0.018, maxblur: 0.018 });
bokeh.enabled = false; hdrComposer.addPass(bokeh);

const fwd = new THREE.Vector3(), rel = new THREE.Vector3();
function focusDistanceTo(worldPoint) {
  camera.updateMatrixWorld();
  camera.getWorldDirection(fwd);
  rel.copy(worldPoint).sub(camera.position);
  return Math.max(0.05, rel.dot(fwd));       // distance along view axis, not Euclidean
}
// per frame:
bokeh.enabled = SHOT.dof;
const focusNear = focusDistanceTo(billCenter), focusFar = focusDistanceTo(characterFace);
bokeh.uniforms.focus.value = lerp(focusNear, focusFar, smoothstep(1.2, 2.2, t));
bokeh.uniforms.aperture.value = 0.018;       // v3 proof shot 2: 0.020, maxblur 0.020, focus auto to bill
```
v3 proof settings that worked at 1080×1920: shot 2 (bill hero, character soft behind) `aperture 0.020`, `maxblur 0.020`, focus = distance to bill centre. Start there for Shots 2, 6, 10, 12, 14 (inside). Use 0.006–0.012 for mild separation on shots 1, 5, 9.

### Gotchas
- **Depth-pass FX bug (same family as GTAO):** BokehPass sets `scene.overrideMaterial = MeshDepthMaterial` for the whole scene; additive steam/cone cards/glass will write depth and create wrong blur/holes. Hide transparent FX for the duration of the pass:
```js
const baseBokehRender = bokeh.render.bind(bokeh);
bokeh.render = function (renderer, writeBuffer, readBuffer, dt, mask) {
  const hidden = [];
  scene.traverse(o => {
    if (o.isMesh && o.material && (o.material.transparent || o.material.depthWrite === false)) {
      if (o.visible) { o.visible = false; hidden.push(o); }
    }
  });
  baseBokehRender(renderer, writeBuffer, readBuffer, dt, mask);
  for (const o of hidden) o.visible = true;
};
```
- BokehPass can smear sharp foreground objects over blurred background at high `maxblur`, and highlights do not produce true polygonal bokeh discs; keep `maxblur ≤ 0.02` for 1080×1920 and inspect edges of lamps/railings.
- Focus is axis distance, not Euclidean. Using Euclidean `distanceTo` subtly shifts rack focus when the subject is off-centre.
- Don’t put BokehPass after Bloom/OutputPass; it must see linear HDR colour + depth. In our pipeline it sits inside `hdrComposer` after GTAO.
- For wide shots (3, 4, 7, 11, 13) keep Bokeh **off**; let depth and fog do the work. A 41-tap full-res blur on a crane shot is wasted GPU.

---

## 7. UnrealBloomPass (MUST, restrained)

### What it buys
Lamp halos, glowing red line, LED pinpoints, sodium lamps bleeding into night haze, gauge backlight — the visual cue that a surface is emitting light. It should be **motivated and local**, not a soft-focus filter over the whole frame.

### r178 facts
- `new UnrealBloomPass(resolution, strength=1, radius, threshold)`; `radius` must be in [0,1]; `threshold` is luminance threshold on the input (linear HDR in our pipeline). Implementation builds a mip chain; `needsSwap = false` (blends in place).
- UnrealBloomPass docs note tone mapping must be enabled in renderer; in our chain OutputPass handles it, so keep `renderer.toneMapping` set. Bloom runs before OutputPass on linear values.
- Because accumulation averages HDR subframes first, bloom is computed once per output frame on the motion-blurred linear image.

### Starting values for this night film
```js
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.30, 0.55, 1.0);
// strength 0.15–0.45, radius 0.35–0.65, threshold 0.85–1.15
```
- Practical emission should sit around 2–12 in linear HDR; lit diffuse surfaces (bill paper, face, shirt, lit wall) should stay below ~0.8–0.9 so they don’t bloom. If paper/face/sky glows, raise threshold or lower their lighting before touching bloom strength.
- Exterior wide shots: raise threshold (~1.0–1.2) and keep strength ≤0.35; LED instances can carry HDR colours (e.g. 1.5–4) to bloom without a real light.

### Gotchas
- One global threshold: bright cyan data-centre windows, red pulses and white highlights all bloom together. Keep bright whites off non-practical surfaces; avoid pure white albedo.
- Bloom is not selective by material in stock `UnrealBloomPass`; don’t add another bloom pass for “selective” without understanding cost. Coloured bloom can be approximated with selective emission tuning or skipped.
- Very high threshold + very high emission makes only tiny cores bloom and looks like a star filter; keep strength/radius restrained.
- Over-bloom tells: halos wash text, lamp glow > ~15–20 % of frame width, contrast around practicals collapses. Halve strength, raise threshold, shrink emissive quad area.

---

## 8. Subframe accumulation: true motion blur + supersampled AA (MUST for final)

### What it buys
- **True motion blur** for camera moves, fans, needle slam, rolling digits, bill line draw, steam, headlights, character motion, light pulses — anything moving during the shutter.
- **Supersampled AA** via subpixel projection jitter: thin wires, catenary lines, rack uprights, paper edges and LED points resolve cleanly at 1080×1920 without FXAA/SMAA blur.
- **Temporal noise reduction** on dithering/grain/specular if jitter is varied.

### Cost
Linear in N scene renders per output frame (plus DOF/GTAO/Reflector costs per subframe). N=3 final is the default; N=4 for gauge slam, cranes and fast moves; N=1 for drafts. Accumulation itself is 2 full-screen passes (add + display) plus N copies — negligible.

### r178 specifics / pitfalls
- Use `SHUTTER = 0.5` (180° shutter) at 30 fps → exposure 1/60 s, centered on frame time. `SHUTTER = 0.33` (≈120°) reduces mush on fast cranes; 0.5 is a good photographic default.
- Jitter with `camera.setViewOffset(W, H, jx, jy, W, H)`, `jx/jy ∈ [-0.5, 0.5]` px from a Halton(2,3) sequence, then `camera.clearViewOffset()` **after** the subframe loop. `setViewOffset` calls `updateProjectionMatrix`; `clearViewOffset` restores it. If a shot uses an intentional lens shift (`view.offsetX/Y`), add jitter to the existing offset and restore the base offset instead of clearing.
- `hdrComposer.renderToScreen = false`: after `render()`, the last pass result is in **`hdrComposer.readBuffer.texture`** (passes swap read/write; TexturePass/Bloom with `needsSwap=false` write into the read buffer). Verified in `_test/accum.js`.
- Accumulator must be **HalfFloatType linear**, no depth buffer, cleared to black, additive quad writes `texture * (1/N)`. Keep `renderer.autoClear = false` while drawing the quad, else it clears the accumulator each subframe.
- `preserveDrawingBuffer: true` on the WebGLRenderer so Playwright `page.screenshot` sees the final canvas after `evaluate` returns.
- `camera.setViewOffset` and BokehPass focus both depend on the projection/camera state; compute focus after camera pose, before `setViewOffset` (view offset does not change view-axis distances, so ordering is safe as long as pose is final).
- Don’t use `TAARenderPass` (history-dependent, not parallel-frame-safe) or `SSAARenderPass` (static multi-sample supersampling, no temporal motion blur, 2^sampleLevel cost) as the primary. They are not substitutes.
- Post motion blur from depth/velocity (GPU Gems 3 ch. 27) only handles camera velocity unless you write velocity for every moving object; fans, steam, LEDs and character motion would stay sharp. Accumulation captures all of it.
- Grain is applied once after accumulation with the output frame seed; do not average grain across subframes.

### Tested minimal accumulation core (from `_test/accum.js`)
```js
const accumRT = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, depthBuffer: false });
accumRT.texture.minFilter = THREE.LinearFilter; accumRT.texture.magFilter = THREE.LinearFilter;
accumRT.texture.generateMipmaps = false;

const accumMat = new THREE.ShaderMaterial({
  uniforms: { tSrc: { value: null }, uWeight: { value: 1 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`,
  fragmentShader: `uniform sampler2D tSrc; uniform float uWeight; varying vec2 vUv;
    void main(){ gl_FragColor = vec4(texture2D(tSrc, vUv).rgb * uWeight, 1.0); }`,
  blending: THREE.AdditiveBlending, transparent: true, depthTest: false, depthWrite: false, toneMapped: false,
});
const accumQuad = new FullScreenQuad(accumMat);

function halton(i, b) { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; }

function renderAccum(f, N = 3, shutter = 0.5) {
  renderer.setRenderTarget(accumRT);
  renderer.setClearColor(0x000000, 0);
  renderer.clear(true, false, false);

  for (let k = 0; k < N; k++) {
    const u = N === 1 ? 0.5 : (k + 0.5) / N;
    setTime((f + shutter * (u - 0.5)) / FPS);                    // pure scene time
    camera.setViewOffset(W, H, halton(k + 1, 2) - 0.5, halton(k + 1, 3) - 0.5, W, H);
    renderer.shadowMap.needsUpdate = true;                      // only if animated shadow casters
    hdrComposer.render(1 / FPS);                                // linear HDR, no OutputPass
    accumMat.uniforms.tSrc.value = hdrComposer.readBuffer.texture;
    accumMat.uniforms.uWeight.value = 1 / N;
    renderer.autoClear = false; renderer.setRenderTarget(accumRT); accumQuad.render(renderer); renderer.autoClear = true;
  }
  camera.clearViewOffset();
  gradePass.uniforms.uSeed.value = f * 17 + 3;
  disp.render(1 / FPS);                                         // TexturePass → Bloom → OutputPass → Grade
  renderer.setRenderTarget(null);
}
```
Notes: for `N === 1` the sample time is the frame time (fine for drafts). When `bokeh.enabled`, BokehPass runs per subframe (correct; focus can animate with t). `setTime` must also update shader uniforms (pulse progress, blink time, steam), not just object transforms.

---

## 9. Wet surfaces, puddles and reflections (MUST material-based; NICE one Reflector)

### What it buys
Night exteriors come alive: sodium lamps and red beacons stretch across wet asphalt, the data-centre apron mirrors roof chillers and warning lights, the house window smears on the street in the final pull-back. Without this, night concrete reads as flat grey plastic.

### Three-layer recipe
1. **Wet material base (all wet exterior ground).** `MeshPhysicalMaterial` with dark albedo, roughness map with puddle/low-roughness patches, clearcoat, subtle normal map. The PMREM environment supplies broad sky/ambient gloss; low-roughness patches pick up the bright practicals baked into the env. Add actual `PointLight`/`SpotLight` highlights for local lamp glints (a real light's specular streak is what the eye reads as wet).
2. **Procedural puddle mask.** Generate a 1024² canvas roughness map: noise blotches mapped to roughness 0.08–0.25 (puddles) vs 0.45–0.7 (damp asphalt); use it as `roughnessMap` (white = rough, so invert carefully); add a normal map from the same height field for ripples/cracks (scale 0.15–0.3). Base color darker where puddles are; lane paint gets its own roughness/clearcoat. `clearcoat: 0.9–1.0`, `clearcoatRoughness: 0.06–0.16`, `ior: 1.33–1.5`, `envMapIntensity: 1.2–1.8`.
3. **Hero puddle mirrors (only where the camera lingers).** `Reflector` from `three/addons/objects/Reflector.js` on irregular puddle-shaped `ShapeGeometry`, 2 mm above asphalt, `{ clipBias: 0.003, textureWidth: 540, textureHeight: 960, multisample: 0, color: 0x8899aa }`. It renders the scene a second time from the mirrored camera → cost is another full scene pass **per subframe**. Use at most one small reflector, or only in shots 4, 9 and 13 where the puddle is a hero foreground; disable or skip on 4-subframe shots if it breaks the budget. The stock shader is an opaque mirror with overlay blend; keep puddle geometry puddle-shaped so asphalt remains visible around it. For blurrier, wetter look either lower reflector resolution (360×640) or skip Reflector and rely on layer 1.

### Minimal pattern
```js
const wetAsphalt = new THREE.MeshPhysicalMaterial({
  color: 0x0d1117, roughness: 0.55, roughnessMap: asphaltRoughTex, // dark/black channels = smooth wet patches
  metalness: 0.0, normalMap: asphaltNormalTex, normalScale: new THREE.Vector2(0.45, 0.45),
  clearcoat: 1.0, clearcoatRoughness: 0.12, clearcoatNormalMap: rippleNormalTex,
  clearcoatNormalScale: new THREE.Vector2(0.25, 0.25), ior: 1.4, envMapIntensity: 1.6,
});
const apron = new THREE.Mesh(new THREE.PlaneGeometry(60, 30, 1, 1), wetAsphalt);
apron.rotation.x = -Math.PI/2; apron.receiveShadow = true; scene.add(apron);

// Optional hero puddle geometry
import { Reflector } from 'three/addons/objects/Reflector.js';
const puddleShape = new THREE.Shape(); /* irregular closed blob, 2–4 m wide */
const puddle = new Reflector(new THREE.ShapeGeometry(puddleShape), {
  clipBias: 0.003, textureWidth: 540, textureHeight: 960, multisample: 0, color: 0x9aa8bd,
});
puddle.rotation.x = -Math.PI/2; puddle.position.y = 0.004; scene.add(puddle);
```
Gotchas: `Reflector` recursion — don’t put reflectors inside reflectors; exclude FX cards from reflection if they double up visibly (you can use `layers` or temporarily hide); `Reflector` needs rendering before accumulation (it updates inside its `onBeforeRender` during each scene render). If the reflected area is off-screen, it still renders once per camera/view unless culled. `SSRPass` (screen-space reflections) exists in r178 but is expensive, noisy and only reflects what is already on screen; **skip** for this film. Wet ground must receive shadows and look darker than dry ground; don’t just set `metalness: 1`.

---

## 10. Haze, light cones, steam and fog cards (MUST ≥1 atmospheric layer; cones NICE→MUST at practicals)

### What it buys
- **Depth separation:** far houses/pylons recede into cool haze; practicals bloom through it.
- **Visible light paths:** sodium/spot cones over the wet apron, lamp cone in kitchen, desk-lamp cone, cyan shaft in server aisle.
- **Plumes:** cooling-tower and exhaust steam give the wide shots their “living machine” read.

### 10.1 `FogExp2` (cheap, always)
```js
scene.fog = new THREE.FogExp2(0x0b1624, 0.012);   // tune 0.004–0.025 by scene scale
```
Use a cool night colour slightly lifted toward the practical/horizon hue; set `material.fog = false` on sprites/led/emissive halos that should punch through (lamp mesh staying fogged is fine and realistic). Fog is per-fragment but nearly free; it also fogs the `scene.background`? No — background is not fogged, so choose background/environment colour close to fog colour or use a sky dome/backdrop mesh (fog applies to meshes) for continuity. Fog on transparent/additive cones will tint them; usually set `fog: false` on cone ShaderMaterial and fade manually.

### 10.2 Additive light cone / shaft (fake volumetrics)
A truncated cone from lamp to floor, camera-independent, soft edge via facing falloff, vertical fade at base, low-frequency noise drift:
```js
function makeLightCone(color = 0xffb060, height = 4.5, topR = 0.10, botR = 1.9, intensity = 0.09) {
  const geo = new THREE.CylinderGeometry(topR, botR, height, 40, 1, true);
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fog: false,
    uniforms: { uColor: { value: new THREE.Color(color) }, uTime: { value: 0 }, uIntensity: { value: intensity } },
    vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      void main(){ vUv = uv; vec4 mv = modelViewMatrix * vec4(position,1.0);
        vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform vec3 uColor; uniform float uTime; uniform float uIntensity;
      varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
      float noise(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
        return mix(mix(hash(i),hash(i+vec2(1,0)),f.x), mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x), f.y); }
      void main(){
        // thin at the silhouette, brighter through the body: soft cone edge
        float body = pow(abs(dot(normalize(vN), normalize(vV))), 0.9);
        // soften both ends (cylinder UV runs apex→base; flip vUv.y if you orient it the other way)
        float along = smoothstep(0.0, 0.18, vUv.y) * (1.0 - 0.7 * smoothstep(0.82, 1.0, vUv.y));
        float dust = 0.72 + 0.28 * noise(vec2(vUv.x * 9.0 + uTime * 0.12, vUv.y * 7.0 - uTime * 0.08));
        float a = uIntensity * body * along * dust;
        gl_FragColor = vec4(uColor * a, a);
      }`,
  });
  const cone = new THREE.Mesh(geo, mat);
  cone.userData.fx = true; // see GTAO/Bokeh hiding patches
  cone.renderOrder = 10;
  return cone;
}
```
Place apex at lamp: cylinder is centred, so `cone.position.set(x, y + height/2, z)` or build from apex down; if the bright end is at the floor instead of the lamp, flip `CylinderGeometry(topR, botR, …)` arguments or use `1.0 - vUv.y` in `along`. Update `uTime` in `setTime(t)`. Tune intensity 0.04–0.14; too bright reads as solid geometry. Add a soft floor glow plane (radial gradient additive, `depthWrite:false`) under the lamp to hide the cone’s open bottom edge. Do not use a flat-opacity `MeshBasicMaterial` cone — it has a hard rim and reads as a plastic party hat.

### 10.3 Steam / plume / smoke cards
For cooling towers and exhaust stacks, use a **GPU Points/sprite plume** or instanced camera-facing quads: 60–160 puffs, each with an `offset` phase and `id`. Closed-form:
```js
// per frame in GLSL: age = fract(uTime * rate + aPhase); pos = origin + dir * rise * age + wind * age * age + curl * age
// size = mix(s0, s1, age); alpha = uOpacity * smoothstep(0,0.15,age) * (1.0-age)^1.4;
// texture: soft cloud puff (radial noise alpha) rendered with NormalBlending, depthWrite=false, depthTest=true
```
Light the plume from below/behind with a warm/cool tint per-instance or via shader gradient; cooling-tower steam at night is blue-grey with a cyan/teal data-centre glow upstream, sodium-lit near the base. Keep opacity low (0.12–0.35 per puff), many overlapping puffs, `renderOrder` after solids. Avoid updating a `CanvasTexture` per frame. For exhaust heat shimmer, skip true refraction; use a small low-opacity warm cone/card plus fast-flickering plume and it will read.

### 10.4 Ground mist / fog cards (use sparingly)
Large soft horizontal planes with scrolling alpha noise at y = 0.05–0.3 for the apron/street, or vertical cards behind pylons. Max 2–3 overlapping large transparent layers; overdraw kills the iGPU and washes blacks. Mark all fog cards so GTAO/Bokeh depth passes skip them (§5/§6).

### Skip
- GPU Gems 3-style radial volumetric scattering post-process: cheap in theory but leaks light shafts over foreground objects, uses screen-space light position, and needs guard bands; readable caveat list in GPU Gems 3 ch.13. Our cone/fog-card approach is more controllable and respects depth.
- Full volumetric raymarch/froxel shader: overkill for 14 short shots.
- Depth-fade soft particles requiring scene depth texture: nice but adds pass coupling; only if an intersection edge is visible.

---

## 11. Instancing and merged static geometry (MUST for repeats)

### What it buys
Hundreds of racks/LEDs/windows/cars/fence posts/cooling-fan blades with few draw calls; headroom for lights and subframes. Also the visual richness of *many* objects without a heavy scene graph.

### Cost
One draw call per InstancedMesh (per material), plus CPU matrix/colour updates if dynamic. Vertex cost scales with instance count; keep LED quads tiny and low-poly. `castShadow` on huge instanced meshes can be costly; disable for LEDs/small parts.

### r178 facts
- `new THREE.InstancedMesh(geometry, material, count)`; `setMatrixAt(i, matrix)`, `setColorAt(i, color)`; set `instanceMatrix.needsUpdate = true` / `instanceColor.needsUpdate = true` after edits; `instanceMatrix.setUsage(THREE.DynamicDrawUsage)` for per-frame animated instances; call `computeBoundingSphere()` after moving instances widely, or set `frustumCulled = false` for scene-spanning instanced sets (but then it always draws).
- `instanceColor` multiplies the material colour (and works with `MeshBasicMaterial` for HDR LEDs in our HalfFloat pipeline). `MeshStandardMaterial` instance colour multiplies diffuse, **not emissive** — for glowing LEDs/windows use `MeshBasicMaterial({ color: 0xffffff })` + HDR instance colours, or separate meshes.

### Patterns
```js
// Static repeated racks with per-instance tint
const rackMesh = new THREE.InstancedMesh(rackGeo, rackMat, 24);
rackMesh.castShadow = rackMesh.receiveShadow = true;
const m = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(1,1,1), p = new THREE.Vector3(), col = new THREE.Color();
let seed = 1337; const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
for (let i = 0; i < 24; i++) {
  p.set(2.0 * (i % 2), 1.1, -1.4 - Math.floor(i / 2) * 0.62);
  m.compose(p, q, s); rackMesh.setMatrixAt(i, m);
  col.setRGB(0.7 + 0.25 * rnd(), 0.72 + 0.25 * rnd(), 0.75 + 0.2 * rnd()); rackMesh.setColorAt(i, col);
}
rackMesh.instanceMatrix.needsUpdate = true; rackMesh.instanceColor.needsUpdate = true;
scene.add(rackMesh);

// 2,000 blinking LEDs in one draw call
const ledMat = new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false }); // still linear HDR in composer
const leds = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.012, 0.008), ledMat, LED_COUNT);
leds.frustumCulled = false; leds.castShadow = false; leds.receiveShadow = false;
// per frame in setTime(t): for each LED, decide state from hash(i) and t (closed form), write Color(r,g,b) possibly > 1
// leds.instanceColor.needsUpdate = true;   (only if changed)
```
LED blink rule: `state = step(threshold, fract(t * rate + phase))` or smoothed `smoothstep`; choose mostly green/blue at 0.6–1.8 intensity with 5–10 % amber (2–3) and occasional off; slow overall breathing on a few hundred + fast flicker on 5 % avoids a static LED wall. 1,000–3,000 instanced LED quads are cheap.

Fan blades across many units: either 8–12 individual fan groups (fine) or one `InstancedMesh` for all blades; per blade `matrix = fanWorld * rotZ(spinPhase) * bladeLocal`. For repeated houses/trees: use 2–3 InstancedMeshes per species/house variant with per-instance scale/rotation/tint; never a hundred unique draw calls of the same asset. Merge static architectural pieces (rack frame, door, handles, cable tray segments) with `mergeGeometries` from `three/addons/utils/BufferGeometryUtils.js`. Use `RoundedBoxGeometry` (`three/addons/geometries/RoundedBoxGeometry.js`) for machined metal parts and appliance casings; small chamfers catch specular highlights and immediately look less “primitive”.

Gotchas: instanced meshes share one material/geometry; don’t animate material per instance expecting separate colours; `setColorAt` before first render creates `instanceColor`, otherwise it stays null; updating every LED every frame is usually fine but avoid uploading a 50k-element colour buffer per subframe if only 50 blink — split steady and blinking LEDs into two InstancedMeshes.

---

## 12. Procedural PBR textures, decals and in-world text (MUST)

### What it buys
Skin-adjacent props (paper, wood, enamel, painted metal, asphalt, brick, rubber, wax) look real without external assets. Generated maps are deterministic and instant; 512–1024 px tiles created once at load are usually enough for midshots, 1024–2048 px for macro gauge/law bill.

### Cost
One-off generation at load (Canvas2D loops of 10k–100k iterations are milliseconds–tens of ms), plus texture VRAM. 4K maps are pointless on 1080p vertical; use 2K max for close-ups.

### Pattern: albedo + roughness + normal from seeded Canvas2D
```js
function seeded(seed){ let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
function makeCanvas(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; }
function texFromCanvas(canvas, { srgb = false, repeat = [1,1] } = {}) {
  const t = new THREE.CanvasTexture(canvas);
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat);
  t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  t.needsUpdate = true; return t;
}
// height canvas → normal map (Sobel; OpenGL +Y green up; wrap tiles)
function normalMapFromHeight(heightCanvas, strength = 2.0, repeat = [1,1]) {
  const w = heightCanvas.width, h = heightCanvas.height, g = heightCanvas.getContext('2d');
  const src = g.getImageData(0, 0, w, h).data;
  const out = makeCanvas(w, h, (c) => {
    const img = c.getContext('2d').createImageData(w, h), d = img.data;
    const at = (x, y) => src[((y + h) % h * w + (x + w) % w) * 4] / 255;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const dx = (at(x + 1, y) - at(x - 1, y)) * strength;
      const dy = (at(x, y + 1) - at(x, y - 1)) * strength;
      let nx = -dx, ny = dy, nz = 1; const l = Math.hypot(nx, ny, nz); nx /= l; ny /= l; nz /= l;
      const i = (y * w + x) * 4; d[i] = (nx * 0.5 + 0.5) * 255; d[i+1] = (ny * 0.5 + 0.5) * 255; d[i+2] = (nz * 0.5 + 0.5) * 255; d[i+3] = 255;
    }
    c.getContext('2d').putImageData(img, 0, 0);
  });
  return texFromCanvas(out, { repeat });
}
const woodHeight = makeCanvas(1024, 1024, (g, w, h) => { /* seeded grain lines, plank grooves, knots */ });
const woodMat = new THREE.MeshStandardMaterial({
  map: texFromCanvas(woodAlbedo, { srgb: true }), roughnessMap: texFromCanvas(woodRough), roughness: 1.0, metalness: 0.0,
  normalMap: normalMapFromHeight(woodHeight, 2.2), normalScale: new THREE.Vector2(0.7, 0.7),
});
```
Material tuning reminders: `roughness` multiplies the roughness map; if you supply a roughness map keep `roughness = 1.0`. Paper is rough (0.75–0.9) with a faint bump/print sheen; enamel gauge face 0.25–0.4 with slight orange-peel normal; machined brass/steel `metalness 0.85–1.0` with anisotropy/roughness 0.15–0.4 and env map; painted metal 0.45–0.65 roughness with chips/wear to bare metal; wet surfaces per §9. Small scale variation is what separates PBR from “coloured box”.

### Text, gauge numerals and decals
- **In-world text** (bill, law doc, gauge dial, meter faces): generate at 2× target resolution, use known fonts, `await document.fonts.ready`, seeded stains. Bill 1024×1376; law document 1536×2172 (two pages/side by side or one dense page); gauge dial 1024–2048 px. Use real layout (hierarchy, rules, fine print, column, signature line) not lorem ipsum — the law doc can look authentic without legal claims being real.
- **Rolling digits** (gauge, meter): build odometer wheels as cylinder/plane strips using a pre-rendered digit strip (0–9 repeated) or 3D extruded digits; rotate wheel objects with mechanical stepping (lower digit rolls fast through multiple turns, higher digits advance at carry). Do not regenerate a CanvasTexture per frame; do not fake with a 2D overlay.
- **Wax seal / embossed relief:** 3D cylinder/disc with turned rim + embossed ring (torus/tube or bump/normal from canvas), deep red `MeshPhysicalMaterial` (`clearcoat 0.4`, `roughness 0.35`, slight sheen) rather than a flat printed circle. Fountain pen: lathe/cylinder + cone nib + clip + band, rotated 15–25° across the page.
- **Decals:** thin planes 0.002–0.005 m off the surface with `polygonOffset` and `depthWrite:false`; `DecalGeometry` for stamps/labels wrapping curved transformers/racks; wet stains as roughness decals (render into roughness canvas) rather than floating planes.
- **Labels vs story:** small physical labels on equipment (warning triangle, “DANGER”, unit numbers) are good set dressing; do not add floating UI chips. Captions/caveats live in the compositor/HTML layer, not baked into the 3D scene except where SPEC says on-screen caveat.

Gotchas: context colour space — `CanvasTexture` with `SRGBColorSpace` gets decoded in shader; data maps must not be sRGB; CanvasTexture `flipY` defaults true and matches three’s UV convention; ensure `texture.anisotropy` is set before first upload; avoid huge per-frame canvas draws; font fallback can change metrics — pin fonts available on the render machine and wait for `document.fonts.ready`.

---

## 13. Deterministic procedural animation (MUST)

### What it buys
Frame-pure renders, repeatable hashes, parallel workers, clean accumulation subframes, and the ability to re-render only one shot after a fix.

### Rules
1. **One time input:** `setTime(t)` is a pure function of absolute scene time. No `Clock`, `performance.now()`, `Date`, `requestAnimationFrame` delta accumulation, unseeded `Math.random`, or `Math.random`-seeded particle states inside render.
2. **Seed at build time only:** use a small LCG/PRNG for placements and canvas textures; store per-object constants (phase, speed, seed) as attributes.
3. **Closed-form motion:** rotations = `omega * t + phase`; pulses = `smoothstep(t0, t1, t)`; LEDs = `fract(t * rate + phase)`; steam = function of `fract(t * rate + phase)`; fans = `angle = t * radPerSec + phase`. If a physical simulation is essential, precompute it into keyframes/arrays at load, then sample by `t` (no per-frame state integration).
4. **Character (Rocketbox):** drive the mixer explicitly, then apply morphs/overrides. Working v3 pattern:
```js
function poseCharacter(t, sceneT) {
  avatar.resetMorphs();
  animator.mixer.setTime(sceneT);   // deterministically samples the clip at absolute time
  animator.update(0);
  blendExpressions(avatar, weightsAt(t));  // e.g. sad 0→0.4, afraid 0→0.1
  avatar.setMorph('AK_11_EyeLookDownLeft', look); avatar.setMorph('AK_12_EyeLookDownRight', look);
  headBone.rotation.x = baseHeadX + headTiltAt(t);
}
```
To slow/hold a clip, change the *clip time mapping* (`sceneT = animStart + k * t`) rather than adding lerp state. Blinks are explicit morph windows driven by `t`.
5. **Shaders:** pass `uTime = t` (not accumulated time), and drive all pulse/blink/noise from it. If flow speed changes per frame, compute phase from closed-form integral, not accumulation.
6. **Camera:** compute camera pose from `t` via smooth curves; deterministic micro-drift via low-frequency sines, e.g. `0.004 * Math.sin(t * 0.9 + 1.3)` m. Amplitude tiny; no roll unless intentional. For loops/clips, use the shot-local `t` so the same frame index maps identically regardless of worker.

### Test for determinism
Render frame `f` twice with a different frame rendered in between and a `seekRoundTrip`; hash `canvas.toDataURL()` or pixel buffer. v3 hashed `bdd0dc98`/`bce99df8` identically across runs. Do this on 2 frames per shot before final render; also hash one frame across two different Chromium pages/workers.

---

## 14. Performance budget and parallel-safe renderer setup (MUST)

### Renderer/launch baseline (proven in v3)
```js
// Chrome flags
['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-webgl', '--disable-gpu-vsync', '--hide-scrollbars']
// executable: C:/Program Files/Google/Chrome/Application/chrome.exe; headless: true
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1); renderer.setSize(1080, 1920);
const gl = renderer.getContext(); const dbg = gl.getExtension('WEBGL_debug_renderer_info');
console.log(dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
// Must show ANGLE ... D3D11 (AMD/NVIDIA/Intel), never SwiftShader.
```
Antialias false is right when accumulation jitter handles AA; MSAA on the default framebuffer would be lost anyway once rendering through composer targets, and adds fill cost. (If you render a single subframe draft with no accumulation, set `antialias: true` or accept slight aliasing.)

Page sizing: Playwright page viewport exactly `{ width: 1080, height: 1920 }`, `deviceScaleFactor: 1`; CSS stage 1080×1920, `overflow:hidden`, no scrollbars, canvas display block. v3 used JPEG q95 `page.screenshot({ type:'jpeg', quality:95 })` per frame; PNG for hero stills/hash. After `page.evaluate(f => window.__scene.renderFrame(f))` resolves, call `page.screenshot`. With `preserveDrawingBuffer:true`, the canvas retains the last displayed frame until screenshot. JPEG q95 is visually fine for x264 and much faster/smaller than PNG; red lines/LEDs at high contrast are where JPEG chroma subsampling shows — inspect the encoded frame at 100%, switch to PNG for shots with dense red thin lines if needed.

### Budgets (starting caps; measure and adjust)
| Resource | Cap per page/scene | Notes |
|---|---|---|
| Output | 1080×1920, 30 fps, 3 subframes final (4 hero), bloom once | 540×960 preview for look-dev; N=1 for camera blocking |
| Frame time | target 1.5–4.5 s/frame at 1080×1920 with full stack on this AMD iGPU | v3 baseline 0.22 s/frame (single room, 1 subframe, no GTAO); expect 5–15× with richer scenes + 3 subframes + GTAO/Bokeh |
| Render wall time | 14 shots (~1400 frames) target ≤ 30–45 min with 4 pages | if a shot > 5 s/frame: GTAO half-res, Bokeh only on close-ups, subframes 2–3, simpler reflections |
| Draw calls | ≤ ~600 per subframe | use instancing/merging; inspect `renderer.info.render.calls` |
| Triangles | ≤ ~1.5–2 M visible per subframe | instanced trees/racks; no subdivision-heavy primitives; RoundedBox segments 2–3 |
| Real lights | 4–8; shadow casters 1 (max 2) | toggle intensity only; no recompiles |
| Textures | 512–1024 tiles; 2048 max on hero macro | share materials/textures; keep VRAM ≤ ~1.5–2 GB/page |
| Shadow maps | 1×2048² (key), optional 1×1024² | tight frustum; autoUpdate=false |
| Transparent layers | ≤ 3 full-screen-equivalent additive layers | fog cards/cones/steam; alpha overdraw is the iGPU killer |
| GTAO | full-res hero close-ups; half-res or OFF on wides | `OUTPUT.Default`; hide transparent FX |
| BokehPass | ON only shots 2, 6, 9(partial)/10, 12, 14(partial); OFF wides | one extra scene depth render per subframe |
| Reflector | at most 1 small puddle, only where seen | one extra scene render per subframe |

GPU memory for this stack at 1080×1920 is roughly: HDR composer buffers 2×~16 MB, display composer 2×~16 MB, accumulation ~16 MB, Bokeh depth ~16 MB, GTAO targets (normal/depth, AO, denoise) ~60–100 MB, bloom mips ~15–25 MB, shadow maps ~16–32 MB, textures/geometry. Four pages fit comfortably in 6 GB VRAM; 2 GB iGPU shared memory needs fewer pages (test 2–3) and lower texture sizes. **Don’t run 4 pages on a 2 GB shared-memory GPU without checking.**

### Parallel render orchestration (v3 pattern, keep)
- 1 browser process, 4 pages/workers. Each page loads the shot scene independently, waits for `window.__state.ready`, renders its frame range, screenshots to unique files, closes. Split frames contiguous (or interleaved); every frame pure.
- Avoid holding two heavy shots in one page concurrently; reload/close page per shot to free GPU textures/render targets. (One page per set for look-dev stills is fine.)
- Log per-frame times; save `render-state.json` with workers, frame count, avg/min/max, encode settings, GPU string, determinism hashes.
- Missed frames check; verify non-zero file size and decode-able frames; then ffmpeg encode once:
```
ffmpeg -framerate 30 -i frames/f_%04d.jpg -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p" ^
  -c:v libx264 -preset slow -crf 18 -profile:v high -level 4.2 ^
  -x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709 ^
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 ^
  -movflags +faststart -r 30 -an out.mp4
```
(v3 command; CRF 17–18; raise bitrate/CRF only if grain/motion smears.) Delete frame caches after encode as v3 did.

### Determinism checklist
- `await document.fonts.ready`; load all GLTF/PMREM/textures before `ready=true`; warm up each shot by rendering 2 frames (compiles GTAO/Bokeh/Bloom/Output/Grade shaders) before marking ready.
- Seed all Canvas2D/PRNG; no `Math.random()` in render path; grain seed = `f*17+3`; hash frames after an away-frame + seek round trip.
- Fixed `setPixelRatio(1)`, fixed viewport, no CSS zoom/transform; if page zoom/deviceScaleFactor differs, output size changes silently.
- All pass toggles/parameters set per shot at build time, not mutated nondeterministically at render.
- `renderer.info.autoReset = false; renderer.info.reset()` per frame if you want summed-subframe stats; re-enable autoReset after.

---

## 15. Consolidated `renderFrame` skeleton

See `_test/accum.js` for the actual runnable test (it compiles and renders this chain). The production shape:

```js
// ---- once per shot (page load) ----
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = shotCfg.toneMapping === 'agx' ? THREE.AgXToneMapping : THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = shotCfg.exposure;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.shadowMap.autoUpdate = false;
document.getElementById('stage').appendChild(renderer.domElement);

// build scene (PMREM env, procedural textures, geometry, instancing, lights, character, FX)
// const world = buildWorld(renderer, shotCfg);  // sets scene, camera, setTime(t), focusPoints, shadowDirty, fx list

// HDR composer
const hdr = new EffectComposer(renderer); hdr.renderToScreen = false;
hdr.addPass(new RenderPass(scene, camera));
const gtao = new GTAOPass(scene, camera, W, H); gtao.output = GTAOPass.OUTPUT.Default; /* params… */
if (shotCfg.gtao) { hdr.addPass(gtao); patchFxOverrides(gtao, scene); if (shotCfg.gtaoHalf) gtao.setSize(W >> 1, H >> 1); }
const bokeh = new BokehPass(scene, camera, { focus: 1, aperture: 0.014, maxblur: 0.018 });
bokeh.enabled = shotCfg.dof; hdr.addPass(bokeh); patchFxForBokeh(bokeh, scene);

// Accumulation target
const accumRT = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, depthBuffer: false });
// accumMat + accumQuad as in §8 / _test/accum.js

// Display composer
const disp = new EffectComposer(renderer);
disp.addPass(new TexturePass(accumRT.texture));
disp.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), shotCfg.bloomStrength, shotCfg.bloomRadius, shotCfg.bloomThreshold));
disp.addPass(new OutputPass());
const grade = makeGradePass(); disp.addPass(grade);

// ---- per frame ----
window.__scene = {
  renderFrame(f) {
    const N = shotCfg.subframes ?? 3, tFrame = f / FPS;
    // per-frame camera focus / DOF parameters (focus on view axis):
    if (bokeh.enabled) { /* bokeh.uniforms.focus.value = ...; aperture/maxblur from shot config */ }
    renderAccum(f, N, shotCfg.shutter ?? 0.5);
    return { frame: f, calls: lastCalls, tris: lastTris };
  },
  hashCanvas() { return fnv1a(renderer.domElement.toDataURL('image/png')); },
  seekRoundTrip(tAway) { world.setTime(tAway); },
};
```
Order of operations inside `setTime(t)`: set camera pose (position/lookAt/fov/roll), update camera matrices, set character mixer/morphs, update all object transforms, shader uniforms (time, pulses), light intensities, then Bokeh focus from the final camera pose. Shadow map gets `needsUpdate = true` once per subframe if `world.shadowDirty` (animated casters) or once per output frame if static.

---

## 16. Priority matrix

| # | Technique | Priority | Reason |
|---|---|---|---|
| 1 | Colour pipeline: HalfFloat composer, ACES/AgX via OutputPass, display-space grade | **MUST** | Without it everything looks like flat viewport output |
| 2 | Motivated lighting rig + visible practicals | **MUST** | Primary premium lever; shadows/fill/rim |
| 3 | PMREM environment (procedural or CC0 night HDRI) | **MUST** | Needed for metal/glass/wet surfaces; cheap |
| 4 | Contact grounding: shadow map + blobs + seams | **MUST** | Stops floating props, cheapest realism |
| 5 | Subframe accumulation N=3 (N=4 hero) + grain seeded per output frame | **MUST** for final | True motion blur + AA + clean thin lines |
| 6 | GTAO in close-ups/interiors (Default output; FX patched; half-res when needed) | **MUST** in hero close-ups, **NICE** elsewhere | Strong contact shading, but costs an extra scene pass/subframe |
| 7 | BokehPass with rack focus on 2, 6, 9/10, 12, 14 | **MUST where lens wants it** | Depth hierarchy; off for wide shots |
| 8 | Restrained UnrealBloom (threshold > lit diffuse, strength 0.15–0.45) | **MUST** | Practical glow; easy to overdo |
| 9 | Wet asphalt/wet apron materials + puddles | **MUST** on exteriors 3, 4, 8, 9, 13, 14 | Night exterior signature |
| 10 | `Reflector` on 1 small hero puddle | **NICE** (only if budget allows) | Strong mirror; one extra scene pass/subframe |
| 11 | InstancedMesh/merged geometry | **MUST** for racks/town/LEDs/trees/fans | Keeps richness affordable |
| 12 | Canvas/SVG generated PBR textures + in-world text + decals | **MUST** | Fills local asset gap; makes props bespoke |
| 13 | FogExp2 + 1–2 additive cones + steam plumes/fog cards | **MUST** (fog + plume), **NICE** (cones where no practical visible) | Depth + visible light + living atmosphere |
| 14 | Deterministic `setTime(t)` + character mixer setTime | **MUST** | Subframes + parallel workers depend on it |
| 15 | Lens extras: halation, chromatic aberration, film grain, vignette | **MUST** grain/vignette; **NICE** halation/CA | Film finish; halation helps red practicals feel photographed |
| 16 | `SSAARenderPass`/`TAARenderPass`/post motion blur/SSR/SSGI/transmission-heavy glass/ray-marched volumes/path tracing | **SKIP** | Cost, history dependence, artifacts, not needed for 14 short shots on iGPU |
| 17 | Half-res GTAO + dimmer/cheaper settings on wides | **NICE** | Fallback when frame time > 5 s |

---

## 17. Sources and local authority

**Local primary sources (authoritative for r178):**
- `node_modules/three/package.json` — version 0.178.0.
- `node_modules/three/examples/jsm/postprocessing/{EffectComposer,GTAOPass,BokehPass,UnrealBloomPass,OutputPass,SSAARenderPass,TAARenderPass,TexturePass}.js` and `examples/jsm/shaders/{BokehShader,GTAOShader,PoissonDenoiseShader}.js`.
- `node_modules/three/examples/jsm/objects/Reflector.js`; `examples/jsm/geometries/RoundedBoxGeometry.js`; `examples/jsm/lights/RectAreaLightUniformsLib.js`.
- `power-bill-v3-proof/{scene-proof.js,render-proof.cjs,README.md}` — baseline pipeline, timings, red-under-ACES finding, Rocketbox setTime pattern.
- `_test/{accum.html,accum.js,run.cjs}` — tested HDR accumulation + GTAO + Bokeh + bloom chain.

**Public references fetched 25 Dec 2026:**
1. three.js docs — PMREMGenerator: https://threejs.org/docs/pages/PMREMGenerator.html
2. three.js docs — GTAOPass: https://threejs.org/docs/pages/GTAOPass.html; source + official example (r178): https://raw.githubusercontent.com/mrdoob/three.js/r178/examples/webgl_postprocessing_gtao.html
3. three.js docs — BokehPass: https://threejs.org/docs/pages/BokehPass.html
4. three.js docs — UnrealBloomPass: https://threejs.org/docs/pages/UnrealBloomPass.html; official example: https://raw.githubusercontent.com/mrdoob/three.js/r178/examples/webgl_postprocessing_unreal_bloom.html
5. three.js docs — OutputPass: https://threejs.org/docs/pages/OutputPass.html; InstancedMesh: https://threejs.org/docs/pages/InstancedMesh.html; Reflector: https://threejs.org/docs/pages/Reflector.html
6. three.js ocean example for PMREM `fromScene` usage: https://raw.githubusercontent.com/mrdoob/three.js/r178/examples/webgl_shaders_ocean.html
7. three.js SSAA example: https://raw.githubusercontent.com/mrdoob/three.js/r178/examples/webgl_postprocessing_ssaa.html
8. NVIDIA GPU Gems 3, Ch. 13 — Volumetric Light Scattering as a Post-Process (Mitchell): https://developer.nvidia.com/gpugems/gpugems3/part-ii-light-and-shadows/chapter-13-volumetric-light-scattering-post-process
9. NVIDIA GPU Gems 3, Ch. 27 — Motion Blur as a Post-Processing Effect (Rosado): https://developer.nvidia.com/gpugems/gpugems3/part-iv-image-effects/chapter-27-motion-blur-post-processing-effect
10. Heitz 2018, *Sampling the GGX Distribution of Visible Normals* (cited by PMREM docs): https://jcgt.org/published/0007/04/01/
11. Poly Haven licence (CC0) and assets: https://polyhaven.com/license; ambientCG licence (CC0): https://ambientcg.com/license

*Benchmark numbers for the new stack are projections from v3’s measured baseline and the smoke test, not measured 1080×1920 timings for the final sets. Benchmark each set before committing to 4 subframes or Reflector.*
