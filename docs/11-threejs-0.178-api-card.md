# 11 — Three.js 0.178 API card (for Film 003: three + R3F inside Remotion)

Pinned stack (verified 25 Dec 2026 against `node_modules`): **three 0.178.0**, `@remotion/three` **4.0.536**, `@react-three/fiber` **9.2.0**, `@react-three/postprocessing` 3.0.4 / `postprocessing` 6.39.5, React 19.2.3, Remotion renders with **WebGLRenderer only** (no `three/webgpu`, no `three/tsl`). Everything below is WebGL and was checked against the installed 0.178 package. Adapted (filtered, re-verified, rewritten) from CloudAI-X/threejs-skills, MIT — see attribution at the bottom.
## 0. What exists vs does not exist in 0.178

| In 0.178 (verified) | NOT in 0.178 (r180+/r188 only — do not copy from r188 docs) |
|---|---|
| `RGBELoader`, `EXRLoader`, `GLTFLoader`, `DRACOLoader`, `KTX2Loader`, `FontLoader`, `libs/meshopt_decoder.module.js` | `HDRLoader` (renamed r180 → use `RGBELoader`); `UltraHDRLoader` (skip) |
| `Timer` at `three/addons/misc/Timer.js` (`.connect(document)`, `.update()`, `.getDelta()`, `.getElapsed()`, `.dispose()`); `THREE.Clock` still works | `THREE.Timer` from core; `Clock` deprecation is r183 |
| `Color`, colour management, `SRGBColorSpace`, `MRT`-ready `WebGLRenderTarget`, `PMREMGenerator.fromScene/fromEquirectangular` | `Object3D.pivot` (`mesh.pivot` absent) |
| `EffectComposer`, `RenderPass`, `ShaderPass`, `UnrealBloomPass`, `OutputPass`, `SSAOPass`, `GTAOPass`, `SSRPass`, `SMAAPass`, `HalftonePass`, `FilmPass`, `FXAAPass`, `SSAARenderPass` | `renderer.setEffects()`, `outputBufferType`, `PostProcessing`/`RenderPipeline` (r183+), `GammaCorrectionShader` (removed), `TAARenderPass` |
| `RectAreaLight` + `RectAreaLightUniformsLib`, `LightProbe`, `PMREMGenerator`, `BatchedMesh`, `InstancedMesh`, `Line2/LineGeometry/LineMaterial`, `RoomEnvironment`, `CSS2DRenderer` (not for film frames) | `SunLight`, `LightProbeGridWebGL`, `GPUTimer`, `renderer.resolveTimestampsAsync()`, `Object3D.DEFAULT_MATRIX_AUTO_UPDATE`, `Clock` warnings |
| `PCFShadowMap`, `PCFSoftShadowMap` (still works, not yet deprecated), `VSMShadowMap`, `BasicShadowMap` | TSL/node materials, `MeshStandardNodeMaterial`, `three/nodes`, `LightProbeGenerator` (deprecated r188) |
| `MeshPhysicalMaterial.iridescenceThicknessRange: [min, max]`; `clearcoat`, `transmission`, `sheen`, `anisotropy`, `dispersion`, `specularIntensity` exist | `iridescenceThicknessMinimum/Maximum` |
| `texture.channel` (0=`uv`,1=`uv1`,2=`uv2`,3=`uv3`), `scene.environmentIntensity`, `environmentRotation` | `scene.environment` does **not** light Lambert/Phong on WebGPU (irrelevant here) |

## 1. PBR material recipes, colour space, channel packing

House material starts (Film 003 design targets, 03 §5 P1.2) — all `MeshStandardMaterial` / `MeshPhysicalMaterial`, lit by lights/IBL:

| Surface | Material | roughness | metalness | Extras |
|---|---|---|---|---|
| Paper bill | Standard or Physical | 0.75–0.9 | 0 | fibre normalMap, print decal albedo, clearcoat 0.05–0.15 / clearcoatRoughness 0.4 |
| Brushed / painted steel | Physical | 0.25–0.45 | 0.8–1.0 | streak normal, `anisotropy` 0.6–1 + `anisotropyRotation` |
| Porcelain insulator | Physical | 0.2–0.35 | 0 | `clearcoat` 0.6, clearcoatRoughness 0.08 |
| Rubber cable | Standard | 0.7 | 0 | dark albedo, low specular |
| Concrete / housing | Standard | 0.8–0.9 | 0 | stain mask + aoMap |
| Plastic housing | Physical | 0.4–0.6 | 0 | clearcoat 0.3–0.5 only if glossy |
| Meter glass / acrylic | Physical | 0.05–0.15 | 0 | `transmission` 0.9, `thickness`, `ior` 1.5 — **≤2 glass props** (see §4) |
| LCD / LED / lamp | Standard | 0.3–0.5 | 0 | `color` near-black, `emissive`, `emissiveMap` (sRGB), `emissiveIntensity` 2–6 so HDR > bloom threshold |

- **Colour space:** LDR colour maps (`map`, `emissiveMap`, specular/sheen colour) → `texture.colorSpace = THREE.SRGBColorSpace`; scalar maps (normal, roughness, metalness, ao, alpha, displacement, lightMap is HDR) leave at default `NoColorSpace`. HDR env is `LinearSRGBColorSpace` (loader sets it). `new THREE.Color(0xff0000)` is linearised automatically.
- **IBL:** `scene.environment` lights Standard/Physical (and Lambert/Phong on WebGL). In 0.178 `material.envMapIntensity` does **not** scale `scene.environment` — the renderer feeds `scene.environmentIntensity` into that uniform. Dim the world with `scene.environmentIntensity`, not per material.
- **Channel packing:** `aoMap` reads **R**, `roughnessMap` **G**, `metalnessMap` **B**, `alphaMap` **G**, `emissiveMap` RGB. Pack AO/roughness/metalness in one RGBA8 `NoColorSpace` texture (R/G/B) and assign the same texture to `aoMap`, `roughnessMap`, `metalnessMap`. aoMap/lightMap sample `uv` by default in 0.178 (no uv2 needed); set `map.channel = 1` for `uv1`.
- **CanvasTexture / DataTexture:** after redrawing a canvas or editing pixels set `texture.needsUpdate = true` (once per change). Set colourSpace/wrap/filter/anisotropy **before** first upload; after that they need `needsUpdate = true`. `repeat > 1` needs `wrapS/wrapT = RepeatWrapping`. `DataTexture` defaults to `NearestFilter`, `flipY=false`, no mipmaps. Keep procedural canvas sizes power-of-two (256/512/1024) and `generateMipmaps = true` for surfaces; redraw animated canvas textures only when content changes (or pre-render atlases).
- **`material.needsUpdate = true` only** after changing a compiled-in setting: `transparent`, `side`, `blending`, `flatShading`, `vertexColors`, `dithering`, `premultipliedAlpha`, `alphaHash`, adding/removing a map slot, shader source. **Not** needed for `color`, `roughness`, `metalness`, `emissiveIntensity`, `opacity` scalar tweaks (needed for adding a `map` after first render). Adding/removing lights or toggling `castShadow` recompiles every lit material — switch via `light.intensity = 0`.
- Transparent cutouts (`alphaTest` + `transparent:false`) cost one pass; `transparent:true` + `side: DoubleSide` draws twice unless `forceSinglePass = true`.

## 2. Lighting: units, falloff, RectAreaLight, shadows

| Light | Intensity unit | Shadows | Notes |
|---|---|---|---|
| `AmbientLight`, `HemisphereLight` | multiplier | no | Fill 0.3–0.5× key; hemisphere(sky, ground colour, intensity). Both add specular to PBR. |
| `DirectionalLight` | multiplier, no falloff | yes, 1 map | Key 2–4 (0.178 has no physically-based lux). Shines from `position` toward `target`; if you move `target`, add it to the scene. |
| `PointLight` | **candela**, inverse-square (`decay` 2) | yes, 6 cube faces | Useful values are in the **hundreds** (≈ `d² × desired`): 100–800 at 1–5 m. `distance` = smooth cutoff range (0 = ∞). `power` setter = lumens. Avoid point shadows. |
| `SpotLight` | candela, `decay` 2 | yes, 1 map | `angle` (rad) + `penumbra` 0–1. Shadow fov = `2·angle·focus`; far comes from `distance` (keep `distance > 0` or set `shadow.camera.far`). |
| `RectAreaLight` | **nits** | **no** | Soft window/panel/lamp: `new RectAreaLight(color, intensity, width, height)`; `lookAt(target)` aims it. Standard/Physical only. Call `RectAreaLightUniformsLib.init()` **once** at module load/warm-up. |
| `scene.environment` | `environmentIntensity` | — | Equirect HDR: `env.mapping = EquirectangularReflectionMapping; scene.environment = env;` (0.178 prefilters files itself; `PMREMGenerator.fromScene(new RoomEnvironment())` is only for procedural envs). |

```js
import { RectAreaLightUniformsLib } from "three/addons/lights/RectAreaLightUniformsLib.js";
RectAreaLightUniformsLib.init(); // once per page, before first render — the LTC tables every RectAreaLight needs
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;                    // default soft filter; PCFSoftShadowMap still emits soft shadows in 0.178
const key = new THREE.DirectionalLight(0xfff1dd, 3);
key.position.set(2.5, 4, 3); key.castShadow = true;
Object.assign(key.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 12 });
key.shadow.camera.updateProjectionMatrix();                      // default frustum is only ±5 units: tighten to the set
key.shadow.mapSize.set(1024, 1024);                              // 2048 max, raise only if a macro needs it
key.shadow.normalBias = 0.02; key.shadow.bias = -0.0001;         // acne: normalBias first, small negative bias second
key.shadow.autoUpdate = false; key.shadow.needsUpdate = true;    // static set: render the map once; set needsUpdate = true when a caster moves
scene.add(key, key.target);
```

- Budget: **1–2 shadow-casting lights** (one directional key or spot; static sets freeze their shadow). Shadow passes re-draw every `castShadow` mesh each frame while updating and show up in `renderer.info.render.calls`.
- `VSMShadowMap` works on directional/spot only (point lights silently skip); `shadow.radius` only widens PCF/VSM, not `BasicShadowMap`.

## 3. Post-processing chain (WebGL addons, 0.178)

- **Order:** `RenderPass` → linear-space effects (AO, DoF, streak/halation, custom `ShaderPass`) → `UnrealBloomPass` → optional `SMAAPass`/`FXAAPass` (FXAA needs sRGB) → **`OutputPass` last**. `OutputPass` applies `renderer.toneMapping` + `toneMappingExposure` + sRGB once. Everything before it works on linear HDR (`HalfFloatType`).
- R3F `Canvas` defaults to `ACESFilmicToneMapping` unless `flat`; `ThreeCanvas` is an R3F Canvas, so set `gl={{ toneMapping: THREE.AgXToneMapping }}` (or Neutral) deliberately. Do not add tone-mapping chunks to passes that will be followed by `OutputPass`.
- `EffectComposer` copies the renderer pixel ratio at construction; call `setPixelRatio` before it. Its default buffers are `HalfFloatType` but **not multisampled** — pass a `WebGLRenderTarget({ type: HalfFloatType, samples: 4 })` and `composer.setSize(w, h)` (CSS px; it multiplies by pixel ratio). On any size change call `composer.setSize` again; never resize passes by hand.
- Film 003 house starting values (unmeasured, 03 §5 P1.1): ACES/AgX/Neutral → bloom threshold ≈0.8, strength 0.35–0.6, radius 0.4–0.7 → halation 0.15–0.25 → DoF on hero (bokeh scale 2–4, half-res) → vignette 0.12–0.22 → fine grain. DoF, halation, grain, vignette are **not** in three's WebGL addons: write them as `ShaderPass` (uniform `tDiffuse` = previous pass output). DoF is per-stage: shallow on close-ups, deep on diagrams/tabletop.

```js
const dpr = 1;                                        // fixed 1080x1920 render; no window dependence
renderer.setPixelRatio(dpr);                          // MUST precede EffectComposer construction
const rt = new THREE.WebGLRenderTarget(w * dpr, h * dpr, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, rt);
composer.setSize(w, h);                               // CSS px; composer scales by dpr
composer.addPass(new RenderPass(scene, camera));
// ... linear effects here: AO, DoF ShaderPass, halation ...
composer.addPass(new UnrealBloomPass(new THREE.Vector2(w, h), 0.5, 0.6, 0.8)); // resolution, strength, radius, threshold
composer.addPass(new OutputPass());                   // last; reads renderer.toneMapping / toneMappingExposure
```

- AO: `SSAOPass(scene, camera, w, h)` and `GTAOPass(scene, camera, w, h)` both **exist in 0.178** (insert after `RenderPass`; pass width/height — they default to 512). Both are multi-pass, expensive, and prone to grain/halos on thin geometry: for static sets prefer baked `aoMap`; use GTAO only where contact grounding matters and measure frame time. r188 "AO passes were removed" warnings do not apply to 0.178. `SSRPass` also exists (reflective floor option).
- Not in three WebGL post: DoF, halation, film grain, vignette, colour LUT → own `ShaderPass` (LUT can be a 3D texture or 2D strip in the shader). `postprocessing` 6.39.5 / `@react-three/postprocessing` 3.0.4 are installed as an alternative (has SelectiveBloom/DoF); do not mix two composers.
- Pass constructors in 0.178: `FilmPass(intensity, grayscale)` (2 args only), `HalftonePass(params)`, `SMAAPass()`, `FXAAPass()`, `UnrealBloomPass(resolution, strength, radius, threshold)`.

**Selective bloom via layers** (rack LEDs, meter display, warning lamps): render a bloom-only composer off-screen with non-bloom objects suppressed, then add its texture to the clean render in a mix `ShaderPass`.

```js
const bloomLayer = 1; // put emissive bloom sources on layer 1; camera default enables layer 0 only -> camera.layers.enable(1)
const bloomComposer = new EffectComposer(renderer);
bloomComposer.renderToScreen = false;
bloomComposer.addPass(new RenderPass(scene, camera));
bloomComposer.addPass(new UnrealBloomPass(new THREE.Vector2(w, h), 0.5, 0.6, 0.8));
const mixPass = new ShaderPass(new THREE.ShaderMaterial({ // keep ShaderMaterial unset glslVersion
  uniforms: { baseTexture: { value: null }, bloomTexture: { value: bloomComposer.renderTarget2.texture } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
  fragmentShader: 'uniform sampler2D baseTexture, bloomTexture; varying vec2 vUv; void main(){ gl_FragColor = texture2D(baseTexture, vUv) + texture2D(bloomTexture, vUv); }',
}), 'baseTexture');
const finalComposer = new EffectComposer(renderer, rt);
finalComposer.addPass(new RenderPass(scene, camera));
finalComposer.addPass(mixPass);                       // base + bloom in linear space
finalComposer.addPass(new OutputPass());              // tone map + sRGB once, at the end
// per frame: suppress non-bloom objects with a black MeshBasicMaterial (keeps occlusion) or visible=false,
// null scene.background while bloomComposer.render(), then restore, then finalComposer.render()
```

- A hidden occluder does not write depth, so bloom sources behind it bleed through: swap non-bloom meshes to shared black `MeshBasicMaterial` rather than `visible = false` when that matters. `scene.background` is redrawn by every composer render → set it to `null` around the bloom pass. Bloom threshold is in linear HDR: emissive must exceed it (`emissiveIntensity` 2–6). Both composers need their own `setSize(w, h)`.

## 4. Instancing, BatchedMesh, merging, draw-call hygiene

- **Merge static clusters** per material with `BufferGeometryUtils.mergeGeometries([g1, g2], true)` (groups = material array). Inputs need identical attribute sets and must be all indexed or all non-indexed (otherwise returns null). One merged mesh = one bounding sphere = all-or-nothing culling: merge per cluster (one rack row, one map region), not the whole level. `mergeBufferGeometries` no longer exists.
- **InstancedMesh** for repeats (rack LEDs, insulators, house rows, pins, pylons): one geometry + one material, `setMatrixAt(i, matrix)` then `mesh.instanceMatrix.needsUpdate = true` once per batch; `setColorAt` creates `instanceColor` → set `instanceColor.needsUpdate = true`. After moving instances call `mesh.computeBoundingSphere()` (changed bounds) or set `mesh.frustumCulled = false` for shader-displaced/always-visible sets. `count` may be lowered (hide trailing instances) but the buffer size is fixed at construction.
- **BatchedMesh** for many *different* geometries sharing one material: `new BatchedMesh(maxInstances, maxVertices, maxIndices, material)`; `const gid = bm.addGeometry(geo)` then `const iid = bm.addInstance(gid)`, `bm.setMatrixAt(iid, matrix)`; added geometries need matching attributes and index state. WebGL uses `WEBGL_multi_draw` in one call where available (one draw per instance otherwise); per-instance culling/sorting (`perObjectFrustumCulled`, `sortObjects`) is on by default. `geometry` only renders through instances.
- **Draw-call multipliers to watch:** any `MeshPhysicalMaterial` with `transmission > 0` in view makes every opaque object draw a second time; transparent + DoubleSide = 2 passes; each shadow-casting light re-draws casters; post passes and fullscreen quads each add a call. `renderer.info.render.calls` is the number to watch.
- **Static transforms:** `mesh.matrixAutoUpdate = false; mesh.updateMatrix()` for scenery that never moves (only after final position/rotation/scale; per-frame `Render` still visits it but skips matrix composition).
- **Shaders compile lazily:** `await renderer.compileAsync(scene, camera)` once at warm-up (first frame after load), before the render loop. Same for `RectAreaLightUniformsLib.init()`, environment PMREM generation, and any `first-frame` material variant. Do not flip compiled-in material settings per frame.
- **VRAM:** RGBA8 2048² ≈ 22 MB with mips; 1024² ≈ 5.5 MB. Procedural 512–1024 maps are usually enough; cap anisotropy at 4–8.

## 5. In-world text and labels (must be inside the WebGL image)

- **Never** `CSS2DRenderer`/`CSS3DObject`/drei `<Html>` for anything that must appear in the film frame: they are DOM overlays on top of the canvas, never captured in canvas readback/screenshots and never post-processed. (Remotion's own caption layer is separate DOM/HTML at the composition level — fine; in-world labels and 3D-anchored fact chips are not.)
- **`TextGeometry`** (stamped/printed/sticker text: bill header, "$337.83", seal, "FILMCRAFT"): load a `.typeface.json` with `FontLoader` (`three/addons/loaders/FontLoader.js`), build with `{ font, size, depth, curveSegments, bevelEnabled, bevelThickness, bevelSize }` — the extrusion option is `depth`, **not** `height` (a stale `height` is ignored and extrudes 50 units). `geometry.center()` to recentre. It is real geometry: lit, depth-tested, post-processed, needs lights/env; reuse a cached font JSON, and for repeated labels reuse the geometry. `TextGeometry` has `uv`; flat decals work better as an alpha-tested/alphaMap plane than beveled 3D glyphs when the text is tiny on screen.
- **Canvas-texture `Sprite`** (3D-anchored fact chips, count-up numerals, pin tags, glow dots): draw the label on a 2D canvas at 2–4× its on-screen size (e.g. 1024×256), then `new THREE.CanvasTexture(canvas)` with `colorSpace = SRGBColorSpace`, `anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy())`, `needsUpdate = true` after every redraw. `SpriteMaterial({ map, transparent: true, depthTest: true, depthWrite: false })` keeps it inside the scene (occluded by props, blooms, gets DoF); `sizeAttenuation: false` gives constant screen size. Position the sprite at a 3D anchor so it tracks the camera move; scale in world units for perspective chips. Additive glow sprites (leds, sun halo, lamp bulb) use the same technique with `blending: THREE.AdditiveBlending, depthWrite: false`. Dispose sprite `material.map` + `material` when the stage unmounts. For digits that change per frame, pre-render a glyph atlas (`0–9`, `$`, `.`, `,`, letters) and swap/blit or move UVs instead of re-uploading a full canvas texture every frame.

## 6. ShaderMaterial and onBeforeCompile (GLSL, WebGLRenderer)

- `ShaderMaterial` compiles as GLSL ES 3.00 with aliases; leave `glslVersion` unset so `texture()`, `textureLod()`, `dFdx()`, `varying` and `gl_FragColor` all work. Setting `THREE.GLSL3` removes the `gl_FragColor` alias. Never pass `glslVersion`/`extensions.derivatives` to emulate r188 samples.
- Declared for you in the vertex shader: `modelMatrix`, `modelViewMatrix`, `projectionMatrix`, `viewMatrix`, `normalMatrix`, `cameraPosition`, and attributes `position`, `normal`, `uv`; `instanceMatrix` on an InstancedMesh and `instanceColor` once `setColorAt` was called; `color` with `vertexColors`. Per-instance geometry needs `projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0)` — the shader must apply `instanceMatrix` itself. Any other attribute (`uv1..uv3`, `tangent`, custom) must be declared in the shader.
- Uniforms: update via `material.uniforms.time.value = t`; `THREE.Color` in a uniform is linear. Never name a uniform `position`, `normal`, `uv`, `modelMatrix`, `modelViewMatrix`, `cameraPosition`. `ShaderMaterial` never uploads `material.opacity` — declare your own `uniform float opacity`.
- **End every unlit/surface fragment shader with** `#include <tonemapping_fragment>` then `#include <colorspace_fragment>`. Direct-to-screen they apply `renderer.toneMapping` + sRGB; inside an EffectComposer render target they are no-ops, so `OutputPass` still does the transform once. Requires `glslVersion` unset (both chunks write `gl_FragColor`).
- Keep "time" a JS uniform fed from the Remotion frame (`t = frame / fps`), never `performance.now()`, not even a "shader clock" incremented in `useFrame`. Drive draw-on, flow, LED flicker (use a hash of `floor(t*step)`), pulses and glitch from `t`.
- **`onBeforeCompile(shader, renderer)`** on built-ins (e.g. add energy-flow stripes to `MeshStandardMaterial`): inject at vertex `#include <begin_vertex>` (`vec3 transformed = vec3(position)` already declared), `#include <beginnormal_vertex>` (`vec3 objectNormal`), `#include <project_vertex>`; fragment `#include <color_fragment>` (`diffuseColor` after map + vertex colours), `#include <opaque_fragment>` (writes final `gl_FragColor` before tone mapping — `output_fragment` does **not** exist), `#include <fog_fragment>`. Add uniforms by assigning `shader.uniforms.uTime = { value: 0 }` and keep a ref to `shader` to update it. Different shaders per material variant need `material.customProgramCacheKey = () => variantKey`, otherwise one cached program is reused. Debug compile errors with `renderer.debug.onShaderError = (gl, program, vs, fs) => { ... gl.getShaderInfoLog(fs) ... }`; confirm chunk names with `Object.keys(THREE.ShaderChunk)`.

## 7. GLB, Meshopt, SkeletonUtils, AnimationMixer — deterministic use

```js
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { clone as cloneSkeleton } from "three/addons/utils/SkeletonUtils.js";
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); // + .setDRACOLoader(new DRACOLoader()) / .setKTX2Loader(new KTX2Loader().detectSupport(renderer)) only if the GLB uses them
const gltf = await loader.loadAsync(url);            // EXT_meshopt_compression / KHR_mesh_quantization need the Meshopt decoder
const copy = cloneSkeleton(gltf.scene);              // Object3D.clone() shares the skeleton across skinned copies — never use it for characters
const mixer = new THREE.AnimationMixer(copy);
const action = mixer.clipAction(gltf.animations[0]); action.play();
// per frame: t = frame / fps  (absolute, frame-pure)
mixer.setTime(t);                                    // seek from 0 every frame; do NOT mixer.update(delta) with wall-clock delta
copy.traverse((o) => { if (o.isSkinnedMesh) o.frustumCulled = false; }); // pose can leave the rest-pose bounding sphere -> culled at screen edge
```

- One `AnimationMixer` per model instance; share the loaded `AnimationClip` array (clips are read-only data). `mixer.setTime(t)` resets the mixer clock to `t` each call — deterministic regardless of how many times React re-renders or which worker renders the frame. For blends/crossfades compute `action.weight` from `t` rather than relying on `crossFadeTo` timing; or call `mixer.setTime(t)` and then overwrite specific bones/quaternions after it (`update` would overwrite values set before it).
- `mixer.setTime(t)` also only applies actions that are `.play()`ed, and a one-shot `LoopOnce` action clamped at its end stops at the last frame (fine for frame-pure seeks; avoid `.reset()`/`.paused` state machines).
- Draco decoders and the Basis transcoder ship inside the `three` package by default; only `setDecoderPath`/`setTranscoderPath` if self-hosting, pinned to 0.178. `ktx2Loader.detectSupport(renderer)` needs a live renderer. KTX2 textures keep `flipY=false` and cannot generate mipmaps in-browser (embed them).
- Loaded materials: GLTFLoader sets colour spaces itself; fix `colorSpace`, `envMapIntensity` → use `scene.environmentIntensity`, `side`, `transparent`, `alphaTest` on the cloned materials as needed. A texture you add yourself to a glTF material needs `flipY = false` to match GLTFLoader's textures.
- `useGLTF`/`useTexture` from drei work inside `ThreeCanvas` but cache globally; `useGLTF` ships its own loader (three-stdlib) with Draco/meshopt — prefer one loader path (either hooks or your own `GLTFLoader`) so decoder settings are not duplicated.

## 8. Disposal, `needsUpdate`, `renderer.info` hygiene

- **Dispose per unmounting stage/subtree:** `object.traverse(child => { if (child.geometry) child.geometry.dispose(); ... })`; for each material, dispose the material **and every texture-valued property** (`for (const v of Object.values(mat)) if (v?.isTexture) v.dispose()`), then `material.dispose()`. `Object3D.dispose()` visits nothing; `material.dispose()` leaves its textures alone. R3F auto-disposes JSX-created objects/geometries/materials on unmount, but **never** primitives (`<primitive object={obj}/>`), objects passed via props, or assets returned by `useLoader`/`useGLTF` caches — those are yours (`dispose={null}` opts a JSX element out if you reuse it).
- Do not dispose an asset another mounted stage still references: share with an owner/ref count, or load per stage (each film worker renders one frame at a time, so per-stage loading + disposal is safe and keeps VRAM flat). Dispose only after the last `composer.render()` of the stage; a disposed texture still referenced re-uploads silently next render.
- **`renderer.info`:** counters reset at the start of every `renderer.render()`/`composer.render()` while `info.autoReset` is true (default) — with a composer + selective bloom you only see the last pass. For meaningful costs set `renderer.info.autoReset = false`, call `renderer.info.reset()` once at the top of your manual frame render, read after all passes and passes are done. Read `info.render.calls`, `info.render.triangles`, `info.render.points/lines`, `info.programs`, `info.memory.geometries`, `info.memory.textures` (live upload counts; drop after dispose). Log once per stage on a dev frame, never per frame in render.
- Don't allocate in `useFrame`: reuse scratch `Matrix4`, `Vector3`, `Quaternion`, `Color` objects; `setMatrixAt` loops on InstancedMesh should write into preallocated `Matrix4`/`Object3D` proxies.
- Target budget (T13/03): ≤1–2 shadow lights, ≤2 transmission props, merged/instanced static clusters, one compileAsync at warm-up, ≤1.5 s/frame target on the RTX 3060.

## 9. Remotion determinism pitfalls (ThreeCanvas 4.0.536 mechanics)

Verified in `@remotion/three` 4.0.536 dist: during **rendering**, `ThreeCanvas` forces the R3F `frameloop` to `"never"` and, whenever `useCurrentFrame()` changes, calls `advance(performance.now())` exactly once inside an effect, holding `delayRender` until that advance has run. In Studio/preview `frameloop` defaults to `"always"` (real-time loop). Every issue below comes from that one fact.

- **Never animate from `useFrame((state, delta) => ...)` delta, `state.clock`, `performance.now()`, `Date.now()`, `setTimeout`, or tween libraries.** `delta`/clock are wall-clock and change between preview, single-process render and multi-worker render. Use `const frame = useCurrentFrame(); const { fps } = useVideoConfig(); const t = frame / fps;` and set every animated property from `t` (camera position, light intensity, emissive, shader `uTime`, mixer `setTime(t)`, flicker via `hash(floor(t*step))`).
- **Takeover rendering properly.** `useFrame((state) => { ...update from t...; composer.render(); }, 1)` — a positive priority takes rendering over from R3F, so R3F will not render on its own and `composer.render()` is the only render. Without priority, R3F renders the scene and then your `composer.render()` would render twice (or `gl.render` twice). With `autoReset = false` reset counters once at the top of that callback.
- **State must be idempotent per frame.** R3F components, module caches and three objects persist across frames within a shot; reset everything that depends on `t` each frame (positions, opacity, `visible`, instance matrices, `needsUpdate`) and never do `x += delta`-style accumulation. Use `key`/`<Sequence>`-scoped remounts per stage so nothing leaks from the previous stage.
- **`useCurrentFrame()` inside Canvas children is relative to ThreeCanvas's internal `<Sequence>`; outside the Canvas it is composition-relative.** Pick one convention: compute `t` at the scene root and pass it down, or use `useCurrentFrame()` only inside the Canvas subtree and make the `ThreeCanvas`/`Sequence` `from` match. Hard-coding composition-global frame numbers in both places is the classic off-by-`from` bug.
- **No render-time randomness.** `Math.random()` at render time diverges between re-renders and workers. Use a seeded PRNG (e.g. mulberry32(seed)) or `hash(frame, i)`; if you must randomise at module load, seed it with a constant.
- **Preload everything before the first painted frame.** Inside the Canvas: Suspense (`useLoader`, `useGLTF`) is held by `ThreeCanvas`'s SuspenseLoader (it `delayRender`s until resolved). Imperative loads (`new GLTFLoader().loadAsync`, `new FontLoader().loadAsync` for `TextGeometry`, `RGBELoader`, texture creation, `document.fonts.load('700 64px Inter')` before drawing canvas labels) are **not** covered: wrap them with `delayRender()`/`continueRender()` (or `const { delayRender, continueRender } = useDelayRender()` in 4.0.536), start them before/at mount, never in `useFrame` or after first render. Cache promises module-level so concurrent frames/remounts reuse them. A label drawn before its webfont resolves silently renders the fallback font — a cross-worker pixel mismatch.
- **Sizing:** render at the composition's exact pixel size (1080×1920), `gl={{ antialias: false, powerPreference: 'high-performance' }}` if using an MSAA composer target, DPR 1. `ThreeCanvas` passes `width`/`height` to R3F and its internal `Scale` sets the renderer size and neutralises `setSize`, so window size is irrelevant; construct the composer after that, with the same `w/h` and pixel ratio.
- **Don't use in a film frame:** `OrbitControls` or any pointer/input code, drei `<Html>`, `CSS2DRenderer`, `frameloop="always"`-dependent logic, `invalidate()` hacks, `scene.background` HDR files unless preloaded, or any `THREE.Timer`/`Clock` as the animation source (Timer is fine only for dev profiling). Keep captions/Remotion HTML outside the Canvas; in-world labels follow §5.
- **Canvas capture:** the film gets whatever WebGL draws. CSS overlays, DOM labels, and HTML `<canvas>` siblings never reach the encoded frame from inside `ThreeCanvas`.

## 10. Quick guardrail list (0.178-filtered "common mistakes")

- `import { HDRLoader }` → `RGBELoader` (`three/addons/loaders/RGBELoader.js`); `new THREE.Timer()` → `three/addons/misc/Timer.js` or `Clock`.
- `mesh.pivot = ...` → wrap in a `Group` positioned at the pivot (0.178 has no pivot).
- `new THREE.WebGLRenderer({ outputBufferType })` / `renderer.setEffects([...])` → `EffectComposer` chain ending in `OutputPass`.
- `new ShaderMaterial({ glslVersion: THREE.GLSL3, ... gl_FragColor ... })` → omit `glslVersion`.
- `TextGeometry({ height: 0.2 })` → `{ depth: 0.2 }`; `CapsuleGeometry.parameters.length` → `.height`.
- `#include <output_fragment>` → `#include <opaque_fragment>`; `mergeBufferGeometries` → `mergeGeometries`.
- `scene.environmentIntensity = 1` exists; dim env only through it (not `material.envMapIntensity`).
- `material.stencilMask` does not exist → `stencilFuncMask` / `stencilWriteMask`.
- `new THREE.PMREMGenerator` for an equirect `.hdr` file is wasted work in 0.178 — assign with `EquirectangularReflectionMapping`; keep PMREM only for `fromScene`/procedural envs.
- `scene.add(probe.grid)` / `SunLight` / `LightProbeGridWebGL` → none in 0.178; use hemisphere + directional + RectArea lights and baked `aoMap`.
- `LineBasicMaterial({ linewidth: 4 })` → `Line2` + `LineGeometry` + `LineMaterial` from `three/addons/lines/` for thick glowing wires (WebGL lines are 1 px).
- `SSAOPass`/`GTAOPass` "removed" (r188 note) → they exist in 0.178; heavy, optional after `RenderPass`.
---
**Source & licence.** Mechanically adapted from `CloudAI-X/threejs-skills` (https://github.com/CloudAI-X/threejs-skills, commit `9dd1234`, 18 `SKILL.md` files: materials, lighting, postprocessing, performance, geometry, textures, shaders, labels, loaders, animation, react-three-fiber, fundamentals), r188 text filtered, rewritten for three 0.178.0 / R3F 9.2 / @remotion/three 4.0.536 and spot-verified against the installed package; Remotion section and selective-bloom snippet are ours. CloudAI-X/threejs-skills is MIT licensed, © 2026 CloudAI-X: Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
