# Film 001 â€” path-traced window-light bake proof (`bake/lighting/`)

**Status (updated 2026-12-31):** the v2 bake is **integrated and locked with Film 001** (`LightingV5` / `SetV5` sample it; exposure `LIGHTING_CALIB.v2.exposure = 9.0`). This README is the v1 blockout proof/procedure; reuse recipe: `research/2026-12-31-realistic-picture-pipeline-reuse.md`; integration notes: `src/film/v5/README-set.md`.

Status (original proof record): **proof complete on the enclosed laundry-room blockout; not integrated into `src/film/`** (film src untouched). Owner verdict is still the gate.

Goal proven: free local headless **Blender 4.5.9 LTS Cycles (CPU)** path-traces the real Film 001 laundry room (rear-left window 0.9 Ã— 1.1 m at `x=-1.0`, garden outside, sun + physical sky, multi-bounce GI) into lighting data that **Three.js / Remotion** can sample deterministically. Final frames remain Three.js/Remotion; Blender is only the offline bake tool.

Review artifacts (copied, 12 MB): `projects/washing-machine-escape/review/v5-plan/lighting-proof/`
Canonical outputs (11 MB): `projects/washing-machine-escape/bake/lighting/out/`

---

## 1. Deliverables

| What | Where | Format / size |
|---|---|---|
| Cycles target stills (hero camera, drum/door close-up, wide window, high cheat) | `out/targets/target-*.png`, copied to review | PNG 540Ã—960, 8-bit sRGB, AgX Base Contrast, exposure +2.2 EV |
| IBL equirect environment panorama | `out/env/env_equirect.hdr` (+ `env_equirect_preview.png`) | Radiance RGBE `.hdr` 1024Ã—512, scene-linear, 1.58 MB |
| SH irradiance probe grid (dynamic bodies) | `out/probes/probes_sh_l2.json` | JSON, 125 probes Ã— 9 RGB SH (L2) coefficients, 54 KB |
| Diffuse GI lightmaps (static shell: floor, ceiling, back/left/right walls) | `out/lightmaps/lm_*.hdr` (+ `lightmap-preview.png`) | 5 Radiance RGBE `.hdr` maps, 512â€“576 px, ~5 MB total |
| Blockout geometry for the proof | `out/blockout.glb` | GLB, 154 mesh objects, 447 KB, Three.js metres / +Y up, `film_role` in extras |
| Three.js proof (env-IBL + sun) | `out/three-proof/three-proof-<cam>.png` | PNG 540Ã—960, three r178 + ACES + bloom + vignette |
| Three.js proof (lightmap mode, extra) | `out/three-proof-lm/three-proof-<cam>-lm.png` | PNG 540Ã—960, shell lightMaps + env IBL + probes + weak sun |
| Side-by-side comparison sheet | `review/.../comparison-sheet.png` | rows: hero, closeup, wide_window, high_cheat; cols: target / env+sun / lightmap |
| Merged metadata + calibration + luminance stats | `out/bake_metadata.json` | JSON; copied to review |
| Pipeline scripts | `scripts/` | Python (Blender `bpy` + system Python/Node-free runner) |

Everything in `review/v5-plan/lighting-proof/` is a copy of `out/` for owner review; the `out/` tree is canonical.

---

## 2. What was built

### 2.1 Blockout (`scripts/room_blockout.py`)

Dimensions come from `src/film/Set.tsx` + `camera.ts` (Three.js metres, Y up, camera looks toward âˆ’Z):

- room interior x[âˆ’1.5, 1.5], y[0, 2.6], z[âˆ’0.6, 3.2]; rear wall z=âˆ’0.6 with real opening x[âˆ’1.45,âˆ’0.55], y[0.95,2.05] (0.9Ã—1.1 m, centre x=âˆ’1.0, y=1.5).
- window frame/sill/sash/mullions copied from Set.tsx dimensions; thin glass pane; curtain rod + two sheer panels.
- washer hero block x[âˆ’0.30,0.30], y[0.06,0.85], z[âˆ’0.55,0] with feet, door ring/glass, control strip, cyan display; dryer sibling at x=+0.7; utility sink cabinet/counter/basin/faucet under the window; shelf + bottles/towels/pot; clock; rail; picture; pendant lamp and bulb (tiny emissive visual accent only); floor detergent prop.
- garden: lawn, gravel path, 30-pale fence + rails at z=âˆ’4.3, hedge at z=âˆ’3.55, tree at (âˆ’2.3, âˆ’3.4) with trunk/limbs and 5 displaced-icosphere canopy blobs, 3 low shrubs under the window.
- materials: Principled BSDF blockout materials (procedural tile grid, noise-tinted grass/foliage/fence); no sourced textures, no hand-copied v4 prop meshes.

**Enclosure deviation (deliberate):** v4 has side walls only from z=âˆ’0.6 to 1.0 and no front wall (cameras shoot in from the open side). A physically closed room is required for GI/IBL, so the proof adds full-depth side walls (z âˆ’0.6â€¦3.2), a front wall at z=3.2 (never on camera; v4 cameras max z=2.55), ceiling and rear wall boxes with 0.12â€“0.16 m thickness, and a floor slab. Visible surfaces match v4; the open camera side is filled. Integration must decide whether to keep this enclosure hidden from camera or close the set permanently.

**Object naming:** every mesh is named and carries `film_role` / `film_group` in glTF extras so a sourced asset kit can replace the blockout part-by-part (`washer_body`, `window_frame`, `sink_cabinet`, `floor`, â€¦).

### 2.2 Lighting rig (same in every stage)

- Sun lamp: strength 4.0 W/mÂ², colour (1.0, 0.96, 0.90), angular diameter 1.0Â°, direction toward `(-0.28, 0.788, -0.55)` (elevation â‰ˆ 52Â° from back-left/outside, so the window-shaped beam + mullion cross lands on the floor in front of the washer and in the hero frame).
- World: Nishita sky (Blender 4.5), `sun_disc=False`, `sun_elevation=52Â°`, `sun_rotation=140Â°`, altitude 0, air/dust/ozone 1.0, background strength 2.5. Sun disc is disabled so the Sun lamp carries the direct light with a controlled 1Â° penumbra.
- Cycles CPU: bounces max 8 / diffuse 4 / glossy 3 / transmission 4, transparent 12; caustics off; indirect clamp 8; light tree off (few lights, faster); white balance / colour management neutral per stage below.
- Thin window pane = Fresnel Mix of Transparent + Glossy BSDF (zero-refraction thin glass; avoids caustic blocking/noise). Sheer curtains = Principled alpha 0.42. Pendant bulb and washer display are tiny emissive accents (visually only; negligible light).

### 2.3 Proof cameras (`PROOF_CAMERAS` in `room_blockout.py` and `CAMERAS` in `proof.js` must match)

| name | pos / target (Three coords) | fov | source |
|---|---|---|---|
| `hero` | (0.28,0.42,1.05) â†’ (0,0.58,0.05) | 95 | camera.ts shot 1 start (frame 0) |
| `closeup` | (0,0.60,0.62) â†’ (0,0.55,0) | 71 | camera.ts shot 3 end (frame 600 / 20 s) |
| `wide_window` | (âˆ’0.55,1.15,2.85) â†’ (âˆ’0.55,0.85,âˆ’0.40) | 66 | proof-only: shows window + garden + beam + washer |
| `high_cheat` | (0,2.35,1.05) â†’ (0,0.35,âˆ’0.15) | 90 | camera.ts shot 5 start (frame 720 / 24 s) |

Blender cameras use `sensor_fit=VERTICAL`, `sensor_height=24`, `lens = 12 / tan(fov/2)` â†’ exact match to Three `PerspectiveCamera(fov, aspect, ...)` for 9:16.

---

## 3. Bake stages, formats and usage

### 3.1 Target stills â€” `scripts/bake_targets.py`

Cycles CPU 540Ã—960, 64 spp (adaptive threshold 0.02, min 16), OIDN ACCURATE (albedo+normal), AgX view / Base Contrast look / exposure **+2.2 EV**. These are look targets only, never film frames.

Outputs: `target-{hero,closeup,wide_window,high_cheat}.png`, `targets.json`.

### 3.2 Environment panorama (.hdr IBL) â€” `scripts/bake_panorama.py`

- Camera: Cycles `PANO` / `EQUIRECTANGULAR`, full 360Ã—180Â°, eye at Three **(0.0, 1.30, 1.45)**; image centre looks toward film âˆ’Z (window), image up = film +Y, image right = film +X.
- 1024Ã—512, 64 spp adaptive (0.03, min 16), OIDN, scene-linear output (`Standard` view, 0 EV) â†’ Radiance RGBE `.hdr` (RLE, Blender-written). A second AgX/exposure +2.2 render makes `env_equirect_preview.png`.
- Three.js usage (implemented in `scripts/three_proof/proof.js`):

```js
const hdr = await new RGBELoader().loadAsync('/out/env/env_equirect.hdr');
hdr.mapping = THREE.EquirectangularReflectionMapping;
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromEquirectangular(hdr).texture;
scene.environmentIntensity = 0.45;                     // calibration knob, see Â§6
scene.environmentRotation = new THREE.Euler(0, -Math.PI / 2, 0); // align baked room to world
```

  The âˆ’90Â° Y rotation is needed because the baked image centre is world âˆ’Z while Three's equirect convention puts u=0.5 on +X. The panorama already includes the brighter window, garden light, sun patch and room bounce, so it is both a diffuse ambient and a reflection source (see the room/window reflected inside the washer door in `three-proof-closeup.png`).

### 3.3 SH probe grid for dynamic bodies â€” `scripts/bake_probes.py`

- 125 probes, grid 5Ã—5Ã—5 in free air in front of fixtures: x âˆˆ {âˆ’1.10,âˆ’0.55,0,0.55,1.10}, y âˆˆ {0.20,0.60,1.10,1.60,2.15}, z âˆˆ {0.20,0.75,1.30,1.85,2.40} (Three metres). Appliance/decor geometry starts at zâ‰¤0, so every probe is unobstructed air.
- Each probe: Cycles equirect 64Ã—32, 32 spp, OIDN, scene-linear EXR â†’ 9 RGB real-SH coefficients (L2) integrated in numpy with equirect cos(lat) weight. Radiance SH basis is exactly three.js `SphericalHarmonics3.getBasisAt(dir)` (y-up; order `Y00, Y1-1, Y10, Y11, Y2-2, Y2-1, Y20, Y21, Y22`).
- JSON schema (`format: film001.probes.sh_l2.v1`): `grid`, `basis`, `probes[{index,grid:[ix,iy,iz],pos:[x,y,z],sh:[[r,g,b]Ã—9],irradiance_samples:{up,toward_window}}]`.
- Evaluation for a surface normal **n** (analytic, deterministic; no ray tracing in realtime):

```
E(n) = Î£_lm A_l Â· sh[lm] Â· Y_lm(n)        A0 = Ï€, A1 = 2Ï€/3, A2 = Ï€/4
diffuse outgoing radiance = albedo / Ï€ Â· E(n)
```

  `evalSH()` in `proof.js` implements it; trilinear interpolation between neighbouring probes (nearest-probe fallback used in the proof) is the recommended integration step.
- Sanity values from the bake: centre probe (0,1.1,1.3) E_up â‰ˆ (0.115,0.138,0.125); near-window probe (âˆ’1.1,1.6,0.2) E_toward_window â‰ˆ (1.96,2.56,2.93); median E_up â‰ˆ 0.10.
- Proof status: `probes=1` loads the JSON and adds a weak albedo-weighted emissive ambient from the nearest probe to `washer_body`/`washer_front` only (E_up â‰ˆ (0.08,0.10,0.09), Ã—0.10). It proves the data path; full diffuse/specular probe shading of all dynamic bodies is integration work.

### 3.4 Static-shell diffuse GI lightmaps â€” `scripts/bake_lightmap.py`

- Receiver planes sit 2 mm inside the real interior surfaces (floor y=0.002; ceiling y=2.598; back wall z=âˆ’0.598 with the real window hole; left/right walls x=âˆ“1.498). The original shell stays as opaque outer occluder so no sky/sun leaks through the zero-thickness planes.
- Each receiver carries its surface's real diffuse albedo (floor â‰ˆ #b7a996, walls #e8e0d2, ceiling #ddd5c4), spec 0. A Cycles **window portal** (Area light 0.9Ã—1.1 m, `is_portal=True`, outside the glass) guides sky sampling through the opening.
- Bake: `bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT','INDIRECT'})`, 96 spp fixed, no adaptive, no OIDN (bake denoising not effective in 4.5), margin 8, linear float buffer â†’ `E = Ï€ Â· bake / albedo` â†’ Gaussian blur Ïƒ = 3.0 px (lightmaps are low-frequency) â†’ Radiance RGBE `.hdr` written **with RLE scanlines** (three's `RGBELoader` only accepts RLE).
- Maps and planar UV projections (u,v â†’ 0..1, `v` up in the HDR):

| map | pixels | UV mapping | mean E (RGB) | file |
|---|---|---|---|---|
| `lm_floor.hdr` | 512Ã—640 | u=(x+1.5)/3.0, v=(z+0.6)/3.8 (toward camera) | 0.164, 0.232, 0.292 | 1.32 MB |
| `lm_ceiling.hdr` | 384Ã—480 | u=(x+1.5)/3.0, v=(z+0.6)/3.8 | 0.117, 0.147, 0.148 | 0.75 MB |
| `lm_back_wall.hdr` | 576Ã—512 | u=(x+1.5)/3.0, v=y/2.6 (window hole excluded) | 0.045, 0.054, 0.052 | 1.19 MB |
| `lm_left_wall.hdr` | 576Ã—384 | u=(z+0.6)/3.8, v=y/2.6 | 0.170, 0.230, 0.283 | 0.89 MB |
| `lm_right_wall.hdr` | 576Ã—384 | u=(z+0.6)/3.8, v=y/2.6 | 0.106, 0.133, 0.143 | 0.89 MB |

- Three.js usage (implemented in `proof.js` with `lm=1`): add a planar `uv` attribute from world positions on each shell mesh, `mat.lightMap = hdrTexture; mat.lightMapIntensity = 1.0; mat.lightMap.channel = 0`. Three r178 adds `lightMapTexel.rgb * lightMapIntensity` to indirect irradiance, then multiplies by `albedo/Ï€` â€” so the stored E is directly consumed. Reduce the shell's own `envMapIntensity` (0.08 in the proof) to avoid double-counting IBL, and because the map already contains **direct sun + sky + bounces**, lower or drop the realtime sun on shell surfaces (proof uses sun 1.0 vs 4.0 and lmi 0.42).
- Not mapped: window reveal/frame, baseboards, floor edges under appliances (occluded) and the front wall. `lm_back_wall` mean E is low (~0.05) because the rear wall only receives indirect bounce; near-window left wall peaks at ~1.7.

### 3.5 Merged metadata & calibration â€” `scripts/assemble_metadata.py`, `scripts/preview_lightmaps.py`

`out/bake_metadata.json` merges every stage's JSON, adds luminance comparison stats and calibration notes, copies all review artefacts and builds the comparison sheet. `preview_lightmaps.py` writes `out/lightmaps/lightmap-preview.png` (tone-mapped eyeball view; not used at runtime).

---

## 4. Timings (Intel i5-1235U, 12 threads, no GPU; Windows, Blender 4.5.9 LTS)

| Stage | Settings | Time |
|---|---|---|
| GLB export | 154 meshes, apply modifiers | 18.9 s |
| Targets Ã—4 | 540Ã—960, 64 spp adaptive + OIDN, AgX | hero 114.0 s, closeup 101.8 s, wide_window 122.8 s, high_cheat 118.1 s (7.6 min total) |
| Env equirect | 1024Ã—512, 64 spp adaptive + OIDN | HDR 140.9 s, preview 122.4 s (4.4 min) |
| Probes Ã—125 | 64Ã—32, 32 spp + OIDN each | 234.1 s (1.9 s/probe) |
| Lightmaps Ã—5 | 96 spp, portal, blur Ïƒ3.0, 512â€“576 px | 163.1 s (floor 37.5, ceiling 26.6, back 32.3, left 31.9, right 33.1 s; first test runs were slower without portal) |
| Three proof env+sun Ã—4 | Chrome headless 540Ã—960, three r178 | 5.3 / 1.7 / 1.3 / 1.3 s |
| Three proof lightmap Ã—4 | same | 6.1 / 2.0 / 2.0 / 1.9 s |
| Assemble | copy + stats + sheet | ~2 s |

Totals: ~12 min of Cycles CPU for the full final bake set (single background/foreground runs on a laptop that throttled; timings vary Â±30% with thermals). No large caches left: `out/` 11 MB, review copy 12 MB, `tmp/` removed.

Commands (exact, from `projects/washing-machine-escape/bake/lighting`):

```powershell
$bl = 'C:\Users\admin\tools\blender-4.5.9-windows-x64\blender.exe'
& $bl -b --factory-startup --python scripts/export_blockout.py -- --out out/blockout.glb
& $bl -b --factory-startup --python scripts/bake_targets.py -- --out-dir out/targets --width 540 --height 960 --samples 64 --adaptive-threshold 0.02 --adaptive-min-samples 16 --exposure 2.2 --cameras hero,closeup,wide_window,high_cheat
& $bl -b --factory-startup --python scripts/bake_panorama.py -- --out-dir out/env --width 1024 --height 512 --samples 64 --exposure 2.2
& $bl -b --factory-startup --python scripts/bake_probes.py -- --out-dir out/probes --width 64 --height 32 --samples 32
& $bl -b --factory-startup --python scripts/bake_lightmap.py -- --out-dir out/lightmaps --samples 96 --sigma 3.0
# Three proof (needs system Python 3 with `playwright` and local Chrome; serves only 127.0.0.1, no network)
python scripts/three_proof/render_proof.py --out out/three-proof --cams hero,closeup,wide_window,high_cheat --exposure 4.0 --env 0.45 --sun 4.0
python scripts/three_proof/render_proof.py --out out/three-proof-lm --cams hero,closeup,wide_window,high_cheat --exposure 4.0 --env 0.28 --sun 1.0 --lm 1 --lmi 0.42 --lme 0.08 --probes 1 --tag lm
python scripts/preview_lightmaps.py
python scripts/assemble_metadata.py
```

---

## 5. Three.js proof â€” what was shown

`scripts/three_proof/proof.js` (three r178 from `projects/washing-machine-escape/node_modules/three`, no network, no extra packages) loads `out/blockout.glb`, `out/env/env_equirect.hdr` (PMREM â†’ `scene.environment`, rotation âˆ’Ï€/2) and a DirectionalLight sun (colour (1.0,0.96,0.90), intensity 4.0, shadow 2048 PCF soft, camera Â±6.5 m). Post chain follows the film's `PostPipeline` conventions: ACES Filmic (`toneMappingExposure` 4.0), UnrealBloom strength 0.35 / radius 0.55 / threshold 0.85, vignette darkness 0.45 / offset 0.30, OutputPass; **DoF and grain are off** (draft-quality parity). Materials are overridden by Blender material name (glTF cannot carry Cycles procedural nodes): the floor gets a world-space tile shader (0.2167 m tiles, 6 mm grout, hashed tone) matching the Cycles brick grid; other materials are MeshStandard/Physical equivalents of the blockout colours. A gradient sky plane (proof-only) stands in for the Nishita sky because `scene.background` would otherwise be black outside the window.

Comparison (mean sRGB luminance of 540Ã—960 final images; see `bake_metadata.json â†’ proof_comparison_stats`):

| camera | target | env-IBL + sun | ratio | lightmap mode | ratio |
|---|---|---|---|---|---|
| hero | 0.271 | 0.286 | 1.05 | 0.305 | 1.13 |
| closeup | 0.206 | 0.269 | 1.30 | 0.222 | 1.08 |
| wide_window | 0.345 | 0.329 | 0.95 | 0.378 | 1.10 |
| high_cheat | 0.275 | 0.251 | 0.91 | 0.321 | 1.17 |

**Works:** window beam and mullion cross land in the right place and scale in both proofs; sun angle, window composition and garden silhouette line up with the target; env map gives believable reflections (room/window visible in the washer door glass in the closeup); PMREM environment + sun matches overall exposure within 5â€“9% on hero/wide/high_cheat; lightmap mode adds interior bounce (lit ceiling, soft floor/sill GI) and stays within 8â€“17% of target; wall/shelf/clock contact shadows appear in `lm_back_wall`; data formats load cleanly in three r178.

**Differences you can see (honest limits):**
- Target uses **AgX**; Three uses **ACES** (film convention). ACES renders cooler/bluer and more saturated in shadows; Cycles target reads warmer/creamier. This is tone-mapping, not transport error. A future look-dev pass could either match the film grade or switch the proof target to ACES.
- Env-IBL + sun has **no interior bounce**: ceiling is nearly black, floor/shadows are hard and dark, sun patch slightly doubled by env window radiance. That is expected â€” it is why the lightmap set exists.
- Lightmap mode floor looks slightly mottled/soft (Ïƒ=3 px blur, 96 spp CPU) and cooler than the target; the baked sun patch is a little softer; direct sun is present in both the map and a reduced realtime sun (lmi 0.42 / sun 1.0 calibration), so exact energy is split heuristically, not physically exact.
- Blockout only: no sourced assets/textures, tree is ellipsoid blobs, curtains opaque-ish in Three, glass approximated differently, no DoF/grain/contact shadows from Three shadow map alone, no real cloth; closeup lighting differs mainly because the Cycles glass door is dark olive translucent while the Three proof's clearcoat glass reflects the env map sharply.
- `closeup` env+sun is 30% brighter mean; lightmap mode fixes it to 8%.
- Probe grid is delivered and parsed but only demonstrated as a weak ambient emissive on the washer body; environment IBL carries most dynamic-body ambient in the proof.

---

## 6. Calibration notes (also in `bake_metadata.json`)

- Blender scene-linear units: sun 4.0 W/mÂ², sky background 2.5; targets exposed with AgX at +2.2 EV (Ã—4.59). Interior walls sit mid-grey; window/garden clip like an interior daylight photograph.
- Three env+sun proof: `toneMappingExposure = 4.0`, `scene.environmentIntensity = 0.45`, sun DirectionalLight 4.0. These values were tuned so mean sRGB luminance matches the target (Ã—0.91â€“1.05 on three cameras). **Final film exposure is not locked**: `PostPipeline` carries `exposure={0.96}` in `Film.tsx` for the old fake lights; the baked HDR is radiometric (roughly 0.02â€“3 linear), so integration must either set exposure â‰ˆ 4 (â‰ˆ +2 EV) or scale the baked inputs (e.g., environmentIntensity/lightMapIntensity/sun/shadow) together. Do NOT carry 0.96 over uncalibrated.
- Environment intensity is the main ambient knob: at 0.45 walls read close to target; at higher values walls wash out and window bloom grows. Sun directional light and env both contain window energy â€” calibrate both together.
- Lightmap mode calibration: `lmi = 0.42`, `lme = 0.08`, `environmentIntensity = 0.28`, sun = 1.0, exposure 4.0, probes on (weak washer emissive).
- Probe SH radiance is in the same scene-linear units (centre E_up â‰ˆ 0.13); multiply by albedo/Ï€ for diffuse outgoing radiance.
- Sky backdrop plane in the proofs uses radiance colour â‰ˆ (0.70, 0.74, 0.82) Ã— gradient to sit just under/around the bloom threshold while still reading as bright window daylight after ACES 4.0.

---

## 7. Re-bake once sourced assets / final export exist

The blockout is isolated in `scripts/room_blockout.py`; the bake stages import that one module. To move to real assets:

1. **Swap geometry:** export the sourced/final room + window + garden as a glTF/GLB in Three.js metres (+Y up), one mesh per surface/asset, keeping the same names/film roles, to `bake/lighting/out/blockout.glb` (or add a loader in `room_blockout.build_all()` that imports it). Requirements: static shell pieces floor/ceiling/back wall (with real window hole)/side walls must be separate meshes; real materials (Principled/Standard) with verified CC0/CC-BY textures; add ledger rows in `visual-asset-ledger.csv` first.
2. **Re-bake with the real geometry:** keep the same sun/sky rig unless the room/window changes; re-check sun patch placement in `wide_window` and `hero`. Run the commands in Â§4 (drop `export_blockout.py` if the GLB is authored elsewhere). Expected time on this laptop: ~12â€“15 min for all five stages; use `--quick`-style lower samples/res for iteration (`bake_targets.py --samples 16 --width 270 --height 480`).
3. **Lightmaps:** receiver planes in `bake_lightmap.py` are hard-coded to the blockout's surfaces. For the sourced shell, either move receiver planes to the new wall/floor coordinates and UV project, or UV-unwrap the sourced shell and bake directly onto its own lightmap atlas with real materials. Keep real albedo on receivers; keep the window portal sized to the real opening; add maps for the window reveal and any large static pieces (sink/dryer if static).
4. **Probes:** adjust grid bounds to clear the final props (`bake_probes.py` `xs/ys/zs`); re-run; integrate trilinear SH lookup into dynamic body shading.
5. **Env:** re-bake panorama from the chosen interior eye point; verify `environmentRotation.y = -Ï€/2` using a glossy reference (washer door/window reflection).
6. **Three side:** point the proof/integration material overrides at the sourced materials (or use final glTF PBR materials directly and only add `lightMap` UVs to the static shell); keep or remove the sky backdrop; re-run `render_proof.py` for both modes; re-check mean-luminance ratios in `assemble_metadata.py`; then (manager, not this proof) integrate into `src/film/`, update `review/render-config.json` cache inputs if new assets are referenced, and re-verify frame purity/loop determinism.
7. **Owner gate:** show `comparison-sheet.png`, `env_equirect_preview.png`, `lightmap-preview.png`; owner eye remains final.

---

## 8. Licences / provenance

- **Blender 4.5.9 LTS** (`C:\Users\admin\tools\blender-4.5.9-windows-x64\blender.exe`, zip from download.blender.org): GPL tool used only headless for baking/export; no Blender code linked into the film runtime.
- **Three.js r178**: already in `projects/washing-machine-escape/node_modules` (MIT), used locally via the importmap in the proof; no network fetch.
- **Playwright (Python) + local Chrome**: local headless screenshot runner only, not a runtime dependency.
- **Outputs**: every baked `.hdr`, `.glb`, `.png` and `.json` in `out/` and `review/v5-plan/lighting-proof/` is generated here by Filmcraft scripts from Filmcraft geometry â€” Filmcraft originals, no third-party assets, no AI generation.
- Procedural blockout colours/geometry were written for this proof from the film's own `Set.tsx` dimensions; no v4 hand-modelled prop geometry or textures were copied.

---

## 9. File map

```
bake/lighting/
  README.md
  scripts/
    room_blockout.py      shared Blender blockout + sun/sky/camera/Cycles setup
    bake_targets.py       Cycles target stills
    bake_panorama.py      equirect .hdr IBL + preview
    bake_probes.py        SH L2 probe grid
    bake_lightmap.py      static-shell GI lightmaps + RLE .hdr writer
    export_blockout.py    blockout GLB export
    preview_lightmaps.py  lightmap preview sheet (system Python)
    assemble_metadata.py  merged metadata, review copies, stats, comparison sheet
    three_proof/
      index.html          importmap + canvas host (served at /proof/)
      proof.js            Three.js proof (env+sun, optional lm=1, probes=1)
      render_proof.py     local server + Playwright/Chrome screenshots
  out/                    canonical bake outputs (11 MB): targets/, env/, probes/,
                          lightmaps/, three-proof/, three-proof-lm/, logs/,
                          blockout.glb, blockout_export.json, bake_metadata.json

projects/washing-machine-escape/review/v5-plan/lighting-proof/
  target-*.png, three-proof-*.png, three-proof-*-lm.png, comparison-sheet.png,
  env_equirect.hdr, env_equirect_preview.png, env_meta.json,
  probes_sh_l2.json, probes_meta.json, lm_*.hdr, lightmaps_meta.json,
  lightmap-preview.png, targets.json, blockout_export.json,
  three_proof_env_meta.json, three_proof_lm_meta.json, bake_metadata.json
```

---

# v2 â€” real-asset kit bake (`out-v2/`, `review/v5-plan/lighting-proof-v2/`)

Status: **v2 proof baked on the curated real kit; v1 blockout outputs under `out/` and `review/v5-plan/lighting-proof/` are untouched; no `src/film/` edits.** v2 has Cycles target stills + env/probes/lightmaps + GLB + manifest; a v2 Three.js proof was not part of this pass.

## 10.1 What changed vs v1

The blockout set is replaced by the curated sourced kit (Poly Haven CC0 room/garden assets in `assets/staging/room/`, plus the CC-BY-4.0 normalized hero washer `assets/derived/washer/topfrank-hero.glb`). Same room coordinates and real rear-left window (opening 0.9Ã—1.1 m at x=-1.0, y=1.5, rear wall z=-0.6). Scripts:

| file | job |
|---|---|
| `scripts/room_v2.py` | v2 builder module: imports/normalises assets, PBR texture-set materials, shell/garden/window, Sun+Nishita rig, window portal, scene manifest |
| `scripts/build_scene_v2.py` | reproducible builder + `out-v2/real_set.glb` export (textures downscaled â‰¤1024 px JPEG q62, garden tree LOD 0.10) + `scene_manifest.json` + optional `--preview` |
| `scripts/bake_v2.py` | `--stage targets|env|probes|lightmap|all` for v2 (reuses `bake_lightmap` RLE writer/blur/receivers and `bake_probes` SH helpers) |
| `scripts/assemble_v2.py` | merges `out-v2/bake_metadata_v2.json`, copies review artefacts, target stats + targets sheet + lightmap preview |

Asset placement / normalisation (full list with paths, positions, scales, decimate flags and tris in `out-v2/scene_manifest.json`):
- **Shell**: `beige_wall_001` walls/ceiling (box-projected UVs, 3.0 m repeat); `terracotta_floor_tiles` floor (2.08 m repeat); `long_white_tiles` splashback band on left wall above the cabinet + back-wall strip right of the window (1.27 m repeat); `painted_concrete_02` dark skirting (4.0 m repeat); `white_stucco` window sill + reveal lining and garden wall cap; `whitewashed_brick` garden wall; `leafy_grass` lawn. Window frame/mullions/sash + thin glass remain simple set geometry (white paint + Fresnel transparent/glossy glass pane, same as v1); v1 hand-built sheer curtains dropped (no curtain model in kit).
- **Washer hero**: `topfrank-hero.glb` (0.85 m tall, source front +X after Blender import â†’ rotated -90Â° to face film +Z; body back at z=-0.548, open door reaches z=+0.308; door fixed open as in source). Material override `washer_enamel_pbr`: source diffuse atlas `WM_End1_diffuse.png` + clean white-enamel Principled (roughness 0.26, metallic 0.02, coat 0.18) â€” the derived GLB's Sketchfab spec-gloss extension (`specularColorTexture` + `KHR_materials_ior: 1000`) imports in Cycles as a mirror/mottled metal, so it is not used for Cycles (derived GLB itself untouched; Three can use its own PBR conversion or this recipe).
- **Fixtures/props**: `painted_wooden_cabinet` under the window, uniform scale 0.86/1.181 = 0.7276 â†’ 0.86 m tall, top at 0.86, back on rear wall, x centre -1.0; `potted_plant_01` (scale 0.56) + `watering_can_metal_01` on its wood top (no sink basin/faucet exists in the kit â€” left as empty/dressed top, no custom sink built); `steel_frame_shelves_01` right of washer with its 10Ã— glTF scale fixed by uniform 0.1 â†’ 1.097Ã—2.14Ã—0.502 m at x=0.89, back on wall; shelf bottles on the second-from-top shelf (y=1.50): `multi_cleaner_bottle`, `plastic_bottle_gallon`, `all_purpose_cleaner`, `multi_cleaner_5_litre`; `potted_plant_04` on the top shelf; `wicker_basket_02` on floor between cabinet and washer; `wall_clock` upper right wall above shelving (0.80, 2.33, -0.60); `hanging_picture_frame_02` on left wall (rotated +90Â° to face +X); `power_box_01` on rear wall between window and shelving.
- **Garden**: `island_tree_02` at (-2.30, -0.10, -4.55), scale 1.0, rot Y 18Â° (full 1.07 M tris for targets; `Decimate` collapse ratio 0.10 proxy for env/probes/lightmaps/GLB); `shrub_02` scale 0.50 at (-1.35, 0.26, -3.95); `celandine_01` scale 1.20 at (-1.10, -0.10, -2.65); `fern_02` scale 0.78 at (-1.45, -0.10, -1.95).
- **Material normalisation for Cycles**: `beige_wall_001` walls/ceiling use constant roughness 0.90/0.95, specular 0.20/0.12, normal strength 0.12/0.05 (full-strength 2K plaster normal + arm roughness read as glossy embossed smears under daylight); `long_white_tiles` constant rough 0.32; trim rough 0.82; floor/stucco/brick/grass keep their diffuse+normal maps (roughness map for floor/brick/stucco/grass). Other imported glTF materials (cabinet, shelves, bottles, plant, etc.) use their imported Poly Haven PBR maps.

## 10.2 v2 lighting rig and calibration

- Sun 4.5 W/mÂ², colour (1.0, 0.96, 0.90), disc angle 1.0Â°, direction toward (-0.28, 0.788, -0.55) (same ~52Â° back-left as v1).
- Nishita sky, `sun_disc=False`, elevation 52Â°, rotation 140Â°, altitude 0, air/dust/ozone 1.0, **background strength 3.5** (v1 2.5).
- **Cycles window portal** at the opening (Area 0.90Ã—1.10 m at window centre, z=-0.66 outside the glass, `cycles.is_portal=True`, local -Z facing into the room): sampling helper for sky light through the window, not a light, invisible to camera, excluded from GLB.
- Targets colour management: **AgX / Base Contrast / exposure +4.7 EV** (v1 +2.2 EV); OIDN ACCURATE with albedo+normal guides. Real PBR surfaces are much darker than the blockout (beige wall mean linear albedo 0.34 vs 0.8; terracotta floor 0.07 vs 0.45), so sky fill, sun, exposure and a portal were needed.
- Sampling lesson (important for re-bakes): this darker real interior is much noisier than v1. At 24â€“48 spp + OIDN the denoiser paints smeared/embossed patches (or leaves heavy grain with RGB-only OIDN); **target stills need 128 spp (adaptive threshold 0.012, min 24)** to converge cleanly. Env 96 spp HDR + 48 spp preview, probes 32 spp, lightmaps 160 spp + Ïƒ3.0 px blur.

## 10.3 v2 outputs and timings (Cycles CPU, i5-1235U; 78 mesh objects; full-tree scene 1,428,717 tris; LOD scene 463,726 tris)

| stage | settings | time | files |
|---|---|---|---|
| targets Ã—3 | 540Ã—960, 128 spp adaptive (0.012/min 24) + OIDN, full 1.07M-tri tree, AgX +4.7 EV | hero 109.8 s, closeup 139.8 s, wide_window 130.2 s (6.3 min total) | `out-v2/targets/target-{hero,closeup,wide_window}.png`, `targets_v2.json` |
| env equirect | 1024Ã—512, HDR 96 spp + AgX preview 48 spp, OIDN, garden LOD | 45.7 s HDR + 38.0 s preview (build+LOD ~43 s) = 127 s total | `out-v2/env/env_equirect.hdr` (1.68 MB), `env_equirect_preview.png`, `env_meta.json` |
| probes SH L2 | 125 probes 5Ã—5Ã—5, 64Ã—32, 32 spp + OIDN, garden LOD | 147.6 s render (+43 s build) | `out-v2/probes/probes_sh_l2.json` (54 KB), `probes_meta.json` |
| lightmaps Ã—5 | 160 spp DIFFUSE direct+indirect, window portal, Ïƒ3.0 px blur, 512â€“576 px, receiver real albedos, garden LOD | 373.9 s (floor 84.2, ceiling 56.2, back_wall 74.7, left_wall 80.6, right_wall 75.4 s) | `out-v2/lightmaps/lm_{floor,ceiling,back_wall,left_wall,right_wall}.hdr`, `lightmaps_meta.json`, `lightmap-preview.png` |
| GLB export | garden LOD 0.10, textures â‰¤1024 px JPEG q62 | 122.5 s total (build 43.6 s, export 44.3 s) | `out-v2/real_set.glb` (29.4 MB), `real_set_export.json`, `scene_manifest.json` |
| assemble | copy + stats + sheets | ~2 s | `out-v2/bake_metadata_v2.json`; 20 files / 10 MB copied to `review/v5-plan/lighting-proof-v2/` |

Total v2 bake wall-time on this laptop â‰ˆ 20 min (targets 6.3 + env 2.1 + probes 2.5 + lightmaps ~6.9 + export/builds ~2.5). v1 outputs untouched.

v2 target image stats (sRGB 0â€“255 mean): hero (65.9, 57.9, 53.1); closeup (70.7, 65.1, 62.8); wide_window (91.2, 84.1, 81.2).

v2 lightmaps (`E = Ï€ Â· Cycles DIFFUSE direct+indirect bake`, **no albedo division** â€” see calibration note in Â§10.4): floor mean E ≈ (0.046, 0.056, 0.075), neutral sun-patch max ≈ 1.42; ceiling mean ≈ (0.049, 0.048, 0.044) max 0.18; back_wall mean ≈ (0.010, 0.009, 0.008) max 0.07–0.08; left_wall mean ≈ (0.097, 0.115, 0.140) max 1.50–2.38; right_wall mean ≈ (0.037, 0.040, 0.044) max 0.09–0.13. Neighbour difference 2–4% after σ3 blur (smooth; the preview contact sheet is tone-mapped at gain 5).

## 10.4 v2 formats and integration notes

- **Targets**: 540Ã—960 PNG, AgX Base Contrast +4.7 EV, 128 spp. Use these as the v2 look targets; v1 targets remain for the blockout/integration proof only.
- **Env**: `env_equirect.hdr` â€” same conventions as v1 (1024Ã—512 Radiance RGBE RLE, scene-linear, Standard view / 0 EV, camera at (0, 1.30, 1.45), centre toward -Z, up +Y; Three use RGBELoader â†’ PMREM â†’ `scene.environment`, `environmentRotation.y = -Ï€/2`). v2 render uses sun 4.5 / sky 3.5 and garden LOD; calibrate `toneMappingExposure` / `environmentIntensity` against the +4.7 EV AgX targets (v1 proof values 4.0 / 0.45 were for v1 data and +2.2 EV).
- **Probes**: same JSON schema/basis as v1 (`format: film001.probes.sh_l2.v2`), 125 probes, grid unchanged (x {-1.1,-0.55,0,0.55,1.1}, y {0.2,0.6,1.1,1.6,2.15}, z {0.2,0.75,1.3,1.85,2.4}), Three SH3 basis, A0=Ï€, A1=2Ï€/3, A2=Ï€/4. Sanity: centre probe E_up â‰ˆ (0.056,0.074,0.096), median E_up â‰ˆ 0.042, near-window max E_toward_window â‰ˆ 2.21 (sky/sun through real window, real tree). v2 values are lower than v1 (darker real surfaces).
- **Lightmaps**: same 5 surfaces, sizes and planar UV projections as v1 (`u=(x+1.5)/3, v=(z+0.6)/3.8` floor/ceiling; back wall `u=(x+1.5)/3, v=y/2.6` with window hole; side walls `u=(z+0.6)/3.8, v=y/2.6`). Receiver planes sit 2 mm inside the v2 textured shell boxes (real shell stays as opaque occluder; all v2 props/garden present, real shadows/occlusion baked in). Receiver Base Color = mean linear albedo of the v2 diffuse texture per surface (terracotta floor [0.074,0.020,0.010], beige walls/ceiling [0.340,0.262,0.188]) so secondary bounces use real surface tone. **Calibration correction vs v1**: Cycles `bake(type='DIFFUSE', pass_filter={'DIRECT','INDIRECT'})` returns incoming radiance/Ï€ independent of receiver Base Color (verified: sun patch is channel-neutral at Eâ‰ˆ1.49), so v2 stores `E = Ï€ Â· bake` with **no albedo division**. The v1 script divided by albedo (`E = Ï€Â·bake/albedo`), inflating v1 maps by 1/albedo (â‰ˆ1.25Ã— walls, â‰ˆ2.2Ã— floor) â€” that is why v1 lightmap mode needed `lightMapIntensity 0.42`; v1 outputs were left untouched. v2 maps are true irradiance (floor mean E â‰ˆ 0.046/0.056/0.075, sun patch max â‰ˆ 1.49; ceiling mean â‰ˆ 0.046; back wall mean â‰ˆ 0.009; left wall mean â‰ˆ 0.10â€“0.14; right wall mean â‰ˆ 0.04). Set Three `material.lightMap = hdr`, `lightMap.channel = 0`, `lightMapIntensity` â‰ˆ 1 and calibrate env/sun split against the target; add planar `uv` attributes from world positions exactly as in v1 `proof.js`.
- **GLB**: `out-v2/real_set.glb` (29.4 MB) â€” Blender export, Three.js metres / +Y up, 78 named meshes with `film_role`/`film_group` extras (`floor`, `ceiling`, `wall_*`, `wall_band_white_tiles`, `baseboard_painted_concrete`, `washer`, `sink_cabinet`, `shelf_unit`, `shelf_bottle`, `wall_clock`, `wall_picture`, `power_box`, `potted_plant`, `watering_can`, `laundry_basket`, `garden_*`, `window_*`), garden tree decimated 0.10, textures downscaled to â‰¤1024 px JPEG q62. For final Three.js materials/props use the 2K sources in `assets/staging/room` directly (per asset-shortlist integration note) or this GLB for placement/lighting proof.

## 10.5 v2 â€” what looks good vs gaps / honest limits

Good: real distressed cabinet, real hero washer with visible drum/open door, steel shelving with real bottles/jars, power box, clock/picture, wicker basket, potted plant, terracotta tile grid with crisp dark grout, warm beige plaster, white strip splashback, real garden tree + ferns + flowering mounds + brick garden wall seen through the white-framed window, sun patch + mullion cross on the tiles and reading across the basket/floor, real contact shadows in the lightmaps (shelf tiers, clock disc, cabinet, washer, plant). The v2 targets are the first real-asset look for the manager/owner.

Gaps and limits (not hidden):
1. **No sink basin/faucet** in the curated kit: the cabinet stands under the window with its original dark wood top dressed with potted plant + watering can; no custom sink was hand-modelled (approach gate not raised). The sink gap remains owner/manager scope.
2. **Hero washer door is fixed open** (source asset); the door split/close is handled by a separate workstream. The closeup target shows the open door + drum opening rather than a closed glass door.
3. **Tree decimation**: full 1,067,213-tri `island_tree_02` is used only for the three target stills; env, probes, lightmaps and `real_set.glb` use a 10% collapse proxy (107k tris) to keep CPU/GLB size modest. Garden is viewed through the window so silhouette holds, but the proxy loses fine leaf twigs at close inspection.
4. **No curtains / blinds** (not in kit); v1 hand-built sheers dropped; window is clean.
5. **Ceiling, window frame/mullions/glass, skirting** remain set geometry + kit texture sets (no models in kit).
6. **Beige wall texture** shows plaster mottling/large-scale variation under raking daylight/on the ceiling (asset has visible brush/plaster strokes; normal strength already reduced to 0.12/0.05 and roughness flattened). Ceiling in the env preview reads tan/blotchy.
7. **Window/garden high-key**: at AgX +4.7 EV the window sky clips white and the tree reads pale/backlit in wide_window, greens read better in the hero top-left; this is an interior daylight exposure trade-off, tunable in grade.
8. **Open door washer material** is an override for Cycles (clean enamel over source diffuse atlas); Three integration should apply the same/its own PBR conversion to keep v2 target parity.
9. **No v2 Three.js proof** in this pass; v1 Three proof proved env-IBL+sun and lightmap modes, but v2 needs exposure/env/lightMap re-calibration against +4.7 EV targets before any owner A/B.
10. **Lightmap maps are blurred** (Ïƒ3.0 px) and cover only floor/ceiling/back/left/right wall shells; splashback tile band, window reveal/sill, skirting, front wall and all dynamic props rely on env/sun/probes. Dynamic prop geometry is not in the receiver maps (only as occluders/shadows).
11. **GLB size/quality**: textures embedded at â‰¤1024 px JPEG q62 (90 images downscaled), tree LOD; not a substitute for 2K sources. 29.4 MB.
12. **Noise/sampling cost**: real PBR interior is noisy; 128 spp + OIDN needed for clean targets (48 spp smears). Env/probes/lightmap checks are low-sample relative to targets and may show mild residual grain/mottling.
13. **Poly Haven label styles** on some bottles are stylised/vintage (shortlist caveat); not contemporary plain-label packaging.

## 10.6 v2 re-bake commands (from `projects/washing-machine-escape/bake/lighting`)

```powershell
$bl = 'C:\Users\admin\tools\blender-4.5.9-windows-x64\blender.exe'
# scene + GLB + manifest (garden LOD for GLB, textures <=1024 px)
& $bl -b --factory-startup --python scripts/build_scene_v2.py -- --out-v2 out-v2 --export-glb 1 --manifest 1 --glb-texture-max 1024
# targets (full garden tree, 128 spp, AgX +4.7 EV)
& $bl -b --factory-startup --python scripts/bake_v2.py -- --stage targets --out-v2 out-v2 --target-cams hero,closeup,wide_window --target-width 540 --target-height 960 --target-samples 128 --exposure 4.7 --sun-strength 4.5 --sky-strength 3.5
# equirect HDR + preview (garden LOD)
& $bl -b --factory-startup --python scripts/bake_v2.py -- --stage env --out-v2 out-v2 --env-width 1024 --env-height 512 --env-samples 96 --exposure 4.7 --sun-strength 4.5 --sky-strength 3.5
# SH probes (garden LOD)
& $bl -b --factory-startup --python scripts/bake_v2.py -- --stage probes --out-v2 out-v2 --probe-samples 32 --exposure 4.7 --sun-strength 4.5 --sky-strength 3.5
# shell lightmaps (garden LOD, 160 spp, sigma 3.0)
& $bl -b --factory-startup --python scripts/bake_v2.py -- --stage lightmap --out-v2 out-v2 --lm-samples 160 --lm-sigma 3.0 --exposure 4.7 --sun-strength 4.5 --sky-strength 3.5
# metadata merge + review copies + preview sheets
python scripts/assemble_v2.py
```

Or `--stage all` runs all four in one Blender process. Exported outputs: `out-v2/` (canonical) and `review/v5-plan/lighting-proof-v2/` (copies: `target-*.png`, `v2-targets-sheet.png`, `env_equirect.hdr`, `env_equirect_preview.png`, `probes_sh_l2.json`, `lm_*.hdr`, `lightmap-preview.png`, `scene_manifest.json`, `real_set_export.json`, stage JSONs, `bake_metadata_v2.json`). `real_set.glb` stays in `out-v2/` only (29.4 MB).

