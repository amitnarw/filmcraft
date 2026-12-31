# Film 001 v5 — real-asset set + baked lighting modules

Owner files: `SetV5.tsx`, `LightingV5.tsx`, `AssetLoader.ts`, `probes.ts`, `washerAssets.ts` (this folder also hosts other agents' `ClothWaterV5.tsx` / `simBinary.ts` / cloth files — untouched).
No existing `src/film/*.tsx|ts`, review-log/status, `sim/` or `bake/lighting/` file was edited. Proof entry only: `bake/set-proof/index.tsx` (throwaway, not registered in `src/index.tsx`).

## 1. Wire into `Film.tsx` (manager)

```tsx
import { SetV5 } from './v5/SetV5';
import { LightingV5, LIGHTING_CALIB, DEFAULT_LIGHTING_VERSION } from './v5/LightingV5';
// inside <ThreeCanvas width={1080} height={1920} gl={GL_PROPS} shadows>
<CameraRig pose={pose} />
<LightingV5 quality={postQuality === 'final' ? 'final' : 'draft'} version="v2" />
<SetV5 version="v2" state={state} doorOpen={state.doorOpen} />   // Scene 1 hook: omit state/doorOpen => washer closed at rest
<PostPipeline quality={postQuality} exposure={LIGHTING_CALIB.v2.exposure} ...>  // keep children, set exposure from calib
```

- `SetV5` props: `{ version?: 'v2'|'v1'; state?: Partial<WasherPose>; doorOpen?: number }`. `state` accepts the film `MachineState` (uses `position`, `rotationY`, `rockX`, `rockZ`, `doorOpen` only); omit it for the rest pose. `doorOpen` 0 = closed (default), 1 = open 65°.
- `LightingV5` props: `{ quality?: 'final'|'draft'; version?: 'v2'|'v1'; enableProbes?: boolean; calibration?: Partial<LightingCalibration> }`. `quality` only changes shadow-map size (2048/1024).
- Both components call Remotion `delayRender()` at mount, load via cached promises, commit, call R3F `advance()` twice (ThreeCanvas runs `frameloop='never'`), then `continueRender()`. Do not capture before they are mounted.
- **Public dir (important):** shared assets live at repo-root `public/assets/...` (gitignored, restored by `scripts/fetch_assets.py`) and `AssetLoader` resolves them with Remotion `staticFile('assets/...')`. When the Remotion CLI runs with cwd `projects/remotion`, its default public dir is `projects/remotion/public`, so `scripts/render-scene.cjs` passes `--public-dir=<repo>/public` (or pass `--public-dir=../../public`); the local `projects/remotion/remotion.config.ts` also sets it. Proof command used:
  `node node_modules/@remotion/cli/remotion-cli.js still ../washing-machine-escape/bake/set-proof/index.tsx ProofHero out.png --frame=0 --public-dir=../../public`
  (run from `projects/remotion`; compositions `ProofHero`, `ProofWide`, `ProofCloseup`).
- `LightingV5` sets `scene.environment` (PMREM), `scene.environmentIntensity`, `scene.environmentRotation`, adds the shadow sun + probe HemisphereLight, forces `PCFSoftShadowMap`. It does not own tone-mapping exposure: pass `LIGHTING_CALIB[version].exposure` to `PostPipeline` (9.0 for v2 with the proof post settings; 0.96 from v4 is wrong for this radiometric data).
- `SetV5` binds the five baked `lm_*.hdr` lightmaps to the floor/ceiling/left/right/back-wall materials (`lightMap.channel = 1` using planar `uv1`); `LightingV5` must use the same `version`.

## 2. Washer asset (CC-BY-4.0, attribution required)

- Source: `topfrank2013` "Washing Machine" by **Francesco Coldesina**, Sketchfab, CC-BY-4.0 (credit line in `washerAssets.ts` `WASHER_ATTRIBUTION`; add to ledger/credits).
- Derived GLB: `assets/derived/washer/topfrank-hero-separated.glb` (4.46 MB, copied to `public/assets/washer/`). Built in Blender 4.5.9 from `assets/staging/washer/sketchfab-downloads/extracted/scene.gltf`: welded verts at 0.5 raw units, normalized height 0.85 m (raw height 4194.5), floor y=0, split by connected components into `WasherCabinet` (22 comps incl. hinge hardware, fixed porthole glass) and `WasherDoor` (4 comps: outer bowl, flat panel/ring, handle, handle bit). Door pivot = real vertical hinge axis (GLB-local x=0.112, z=0.140); closed by rotating +65° about it (source door is fixed open at 65°). Closed bboxes: cabinet x[-0.428,0.117], door x[0.031,0.146] (inner bowl nests into the recess), y/z body ±0.29 / 0..0.85.
- Node names `WasherCabinet`, `WasherDoor`. `WasherDoor.rotation.y = +65°` (1.134 rad) = closed; `0` = original open pose. `setWasherDoorOpen(door, 0..1)` handles it.
- Material: single `washer_enamel_pbr` (source diffuse atlas `WM_End1_diffuse.png`, roughness 0.30, metalness 0.05) — the Sketchfab spec-gloss/IOR-1000 extension is dropped (imported as mirror in Cycles; see v2 bake README).
- Rig group in `SetV5`: position (0, 0, -0.12), rotation.y = -90° (front → film +Z; cabinet front at z≈-0.003, back z=-0.548, same as v2 manifest).
- Cloth/water helper: `WASHER_RIG.drumCenterLocal = [-0.16, 0.469, 0]` (washer-local pre-rig, axis +X), `drumRadius 0.185`, `washerLocalToWorldPose(state)` → position/rotation/quaternion of washer-local frame.
- Previews: `review/v5-plan/previews/washer/topfrank-closed-{3q,3q-right,front,door}.png` (Cycles closed-door checks; hinge, rim, glass and handle intact, panel sits flush in the cabinet recess).

## 3. Public assets copied (all real PBR, no AI/paid)

Everything under `public/assets/` (198 MB total):

- `room/textures/<id>/{id}_diff_2k.jpg,_nor_gl_2k.jpg,_arm_2k.jpg` for `beige_wall_001` (walls/ceiling), `terracotta_floor_tiles` (floor), `long_white_tiles` (splashback band), `painted_concrete_02` (skirting), `white_stucco` (sill, reveals, garden wall + cap), `leafy_grass` (lawn). Poly Haven CC0 (see `assets/staging/room/manifest.json` for creators/sha256).
- `room/models/<id>/<id>_2k.gltf` (+ `.bin`, `textures/`): `painted_wooden_cabinet`, `steel_frame_shelves_01`, `multi_cleaner_bottle`, `plastic_bottle_gallon`, `all_purpose_cleaner`, `multi_cleaner_5_litre`, `wicker_basket_02`, `wall_clock`, `hanging_picture_frame_02`, `power_box_01`, `potted_plant_01`, `potted_plant_04`, `watering_can_metal_01`, `shrub_02`, `celandine_01`, `fern_02` — Poly Haven CC0.
- `room/models/island_tree_02_lod.glb` (30 MB, 192,998 tris): **derived LOD** of Poly Haven `island_tree_02` (CC0), Blender join + Decimate collapse 0.18, 2K textures re-encoded JPEG q86. Full source is 1.07 M tris / 56 MB; v2 bake baked garden tree at decimate 0.10 (107k tris) — LOD used here is a real reduction of the same asset and is not separately re-baked.
- `washer/topfrank-hero-separated.glb` (above).
- `lighting/v2/`: `env_equirect.hdr`, `probes_sh_l2.json`, `lm_{floor,ceiling,back_wall,left_wall,right_wall}.hdr` copied from `bake/lighting/out-v2/` (Filmcraft originals from the v2 real-asset bake). v1 blockout files were not copied; `LIGHTING_SETS.v1` constants exist for swapping if v1 data is copied later.
- Set geometry kept from the v2 Cycles bake (no models in kit, not sourced): window frame/mullions/sash/sill/reveals/glass/handle, ceiling/floor/wall slabs, sky backdrop gradient canvas plane. Window paint is a flat `#e9e6dd` MeshStandardMaterial (same constant colour as the v2 bake's `window_paint`); glass is thin transparent physical. No curtains/blinds (none in kit; v2 also dropped them).
- Optional `rubber_boots` was not copied/placed (optional in brief).

## 4. Placement / normalization (identical to `review/v5-plan/lighting-proof-v2/scene_manifest.json`)

Room x[-1.5,1.5], y[0,2.6], z[-0.6,3.2]; window opening x[-1.45,-0.55], y[0.95,2.05] at z=-0.6; enclosed front wall at z=3.2 and ceiling at y=2.6 (all film cameras stay inside x≤±1.05, y≤2.35, z≤2.6).
Cabinet: uniform scale 0.86/1.181 = 0.7282 → 0.86 m tall, pos (-1.0, 0, -0.6+0.282·scale), top dressed with plant (scale 0.56 at (-0.71,0.867,-0.36)) + watering can (rot 15° at (-1.27,0.861,-0.40)); **no sink basin/faucet** (gap in free kit).
Shelves: glTF export is 10× too large → scale 0.1 (1.097×2.14×0.502 m), pos (0.89, -0.349), back at z=-0.6. Bottles on 2nd-from-top shelf (y=1.50): white (0.555,-0.345), gallon (0.725,-0.34), pink (0.925,-0.34, rot 180°), 5 L jug (1.16,-0.345, rot 200°); small plant on top shelf (0.50,2.005,-0.43). Basket (-0.68,0,0.34, rot 10°). Clock (0.80,2.33,-0.60). Picture (-1.50,1.66,0.16, rot 90°). Power box (-0.04,1.76,-0.595).
Garden: tree (-2.30,-0.10,-4.55, rot 18°), shrub_02 (-1.35,0.26,-3.95, scale 0.5), celandine_01 (-1.10,-0.10,-2.65, scale 1.2), fern_02 (-1.45,-0.10,-1.95, scale 0.78); lawn top y=-0.10; white_stucco garden wall z=-4.85..-4.63, cap y=1.45..1.52; sky plane at (-0.5,8,-17) (44×28 m).
Shell UVs: Blender-style world box projection / physical repeat (wall/ceiling 3.0, floor 2.08, tiles 1.27, trim 4.0, stucco 1.998, grass 2.0), normal strength/roughness parity with v2 materials (walls rough 0.90/0.95, normal 0.12/0.05; floor arm roughness + normal 0.8; tiles rough 0.32, normal 0.5; trim rough 0.82; stucco/grass arm maps).
Shadows: shell walls/ceiling/front wall + window frame/mullions/reveals cast (closed occluder – ceiling and front wall casting is required to stop sun leaking over the rear wall top and is enabled); floor/glass/sky/garden do not cast; props cast+receive; garden receives unshadowed sun+env. Sun shadow camera ±6.5, near 0.5, far 30, bias -0.0004, normalBias 0.02, radius 2.5.

## 5. Baked lighting rig + calibration (v2)

- Env: `RGBELoader` → PMREM → `scene.environment`; `environmentRotation.y = -π/2`; `scene.background = null`.
- Sun: colour (1.0,0.96,0.90), toward `(-0.28, 0.788, -0.55)` at 9 m from target (0,0.6,0.2).
- Probes: `sampleProbeIrradiance()` = trilinear-interpolated SH L2 at room centre (0,1.1,1.3) for up/down normals → `HemisphereLight` (sky=E_up·gain·tint, ground=E_down·gain·tint). One-directional approximation; helper is exported for per-point use by other modules.
- Lightmaps: planar uv1 per role (same formulas as `bake/lighting` README/proof); `lightMapIntensity = lightMapIntensity calibration`, shell `envMapIntensity` lowered to `shellEnvMapIntensity`.
- `LIGHTING_CALIB.v2` (in `LightingV5.tsx`): `exposure 9.0, envIntensity 0.42, envRotationY -π/2, sunIntensity 2.5, lightMapIntensity 1.65, shellEnvMapIntensity 0.16, probeGain 1.25, probeTint [1.18,1.0,0.82], shadowMapSize 2048, shadowExtent 6.5`.
- Proof post settings (`bake/set-proof/index.tsx`): PostPipeline `quality="draft"` (AO off), DoF off, grain 0, bloom 0.35 / threshold 0.85 / radius 0.55, vignette offset 0.30 / darkness 0.45, `exposure = LIGHTING_CALIB.v2.exposure`.
- Proof results vs v2 Cycles targets (540×960, mean sRGB):
  - `review/v5-plan/set-proof/wide_window-v5.png` (0.338, 0.305, 0.283) vs target (0.358, 0.330, 0.319) — ratio ≈ 0.94.
  - `hero-v5.png` (0.327, 0.298, 0.285) vs target-hero (0.259, 0.228, 0.209) — ratio ≈ 1.26 (white closed-door enamel replaces the dark open drum in the target and ACES shadows are brighter/cooler).
  - `closeup-v5.png` (0.486, 0.512, 0.544) vs target-closeup (0.278, 0.256, 0.247) — closed white door fills the frame (target was an open dark drum); look is cool/clean.
  - Tonemapping: film uses ACES, Cycles targets are AgX +4.7 EV; `probeTint` is the only colour compensation knob. v1 reference values (exposure 4.0 / env 0.45 / sun 4.0) are for the blockout data and do not apply to v2.

## 6. Known limits / gaps

- No sink basin or faucet (no free model in kit; cabinet top dressed with plant + watering can, not a sink).
- Washer door glass reads near-black in Three (diffuse atlas dark region; source glass is minified away in the single diffuse map; proof closeup shows clean rim/handle/knobs). Washer is bright/cool vs AgX target under ACES.
- v2 lightmaps/env/probes were baked with the **open-door** washer and the tree at decimate 0.10; this set uses the closed door and a 0.18 LOD tree, so shell contact shadows around the door and tree silhouette differ slightly from the bake. Lightmaps are blurred (σ3px), cover only floor/ceiling/3 walls; tiles band, reveals, skirting, front wall and all props rely on env/sun/probe fill.
- Hero and closeup mean luminance differ from AgX targets (table above); exposure/env/sun/lightMapIntensity are single calibration constants for the manager's final look calibration.
- Tree LOD reduces twig detail at close inspection; garden is unshadowed realtime (Cycles target has sun/leaf interaction baked into lightmaps only on shell).
- Window frame paint is flat set geometry colour (same as v2 bake), not a sourced PBR texture. Sky backdrop is a gradient canvas plane (proof/v1/v2 convention), not a sourced HDRI.
- `background` is null; cameras must remain inside the enclosed room (all camera.ts poses do).
