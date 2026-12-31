# Approach â€” lighting (v5 rebuild)

**Owner decision (2026-12-30):** baked path-traced lighting. Offline path-traced light baked into Three.js/Remotion; final frames stay Three.js/Remotion. Free Blender LTS allowed for headless conversion/cleaning/lighting bakes. Owner: "light realistic, coming in from the window ... something like ray tracing".

## Wheel check (existing before building)

- v4 lighting (`src/film/Film.tsx` `buildEnvScene` PMREM + RectAreaLight + one directional light) was a hand-guessed Three.js approximation and is rejected by owner.
- Docs 18 permits Blender as headless converter/baker (not full pipeline switch); docs 00/03/06 and `research/2026-12-27-craft-teardown` ban TAA/SSR/SSGI/history-dependent realtime tricks and require deterministic frame-pure picture.
- Free local path tracer: Blender LTS (Cycles CPU). Blender is not on PATH; manager installs to `C:\Users\admin\tools\blender-4.5.9-windows-x64\blender.exe`.
- Three.js r178 supports baked `scene.environment` (HDR), lightmaps (`lightMap`/`aoMap`) and can sample custom irradiance probes.

## Chosen design (to be proven by bake agent before film integration)

- Cycles path traces the actual room shell + window + garden/sky + static dressing with sun through the real window and multiple bounces.
- Bake outputs: HDR environment/reflection probes, diffuse GI/contact lightmaps for static shell, sparse SH irradiance probes for moving bodies (washer/owner/clothes), path-traced target still(s) for look comparison only (not final frames).
- Three.js/Remotion renders final frames: deterministic buffers, baked lighting data, PBR sourced assets and soft sun shadow; no SSR/SSGI/TAA.
- Work dir: `bake/lighting/`. No edits to `src/film/` until manager integrates; proof outputs go to `review/v5-plan/lighting-proof/`.

## Status

- [x] Blender installed/verified (Blender 4.5.9 LTS at `C:\Users\admin\tools\blender-4.5.9-windows-x64\blender.exe`, headless Cycles CPU)
- [x] exporter/bake/import prototype on blockout matching v4 room shell + window (`bake/lighting/`)
- [x] proof renders + comparison target (`review/v5-plan/lighting-proof/`)
- [ ] Three.js/env/lightmap/probe integration into `src/film/` (manager pass; not started â€” film src untouched)
- [ ] owner look gate on the lighting proof

## Proof result â€” 2026-12-30 (lighting/bake subagent)

Pipeline built and run in `projects/washing-machine-escape/bake/lighting/` (see its `README.md` for formats/timings/re-bake steps). Blockout = enclosed 3.0Ã—3.8Ã—2.6 m room from `Set.tsx` coordinates (window opening 0.9Ã—1.1 m at x=-1.0, y=1.5; washer 0.6Ã—0.79Ã—0.55, dryer, sink, shelf, decor, garden/fence/hedge/tree), with closed camera-side/front wall added for physical GI (front wall never on camera). Free/local only; no AI, no paid APIs; no edits to `src/film/` or review log/status.

Baked outputs (all Filmcraft originals; Blender GPL tool only):
- **Cycles target stills** â€” `review/v5-plan/lighting-proof/target-{hero,closeup,wide_window,high_cheat}.png` (540Ã—960, AgX Base Contrast, +2.2 EV, 64 spp + OIDN; sun 4.0 W/mÂ² at ~52Â° from back-left with 1Â° disc, Nishita sky without disc Ã—2.5; hero = camera.ts frame 0, closeup = shot 3 end, wide_window = proof-only, high_cheat = shot 5 start). Target timings ~102â€“123 s each.
- **IBL equirect** â€” `env_equirect.hdr` (Radiance RGBE, 1024Ã—512, scene-linear, PMREM-ready; `environmentRotation.y=-Ï€/2`; preview PNG included). 141 s HDR + 122 s preview.
- **SH L2 probe grid** â€” `probes_sh_l2.json` (125 probes, 5Ã—5Ã—5 free-air grid, Three.js `SphericalHarmonics3` basis, irradiance convolution A0=Ï€, A1=2Ï€/3, A2=Ï€/4 documented). 234 s.
- **Static-shell GI lightmaps** â€” `lm_{floor,ceiling,back_wall,left_wall,right_wall}.hdr` (Cycles DIFFUSE direct+indirect, 96 spp, 48-576 px, window portal, Ïƒ3 blur, irradiance E = Ï€Â·bake/albedo, planar UVs documented; RLE RGBE because Three RGBELoader requires RLE). 163 s.
- **Three.js r178 proof** â€” `three-proof-<cam>.png` (env-IBL + DirectionalLight sun + shadow + ACES/bloom/vignette, PMREM env, blockout GLB loaded) and `three-proof-<cam>-lm.png` (shell lightMaps + env IBL + probes + weak sun). Comparison sheet `comparison-sheet.png`; merged metadata `bake_metadata.json`.

Proof observations:
- Hero/wide/high mean luminance: env-IBL+sun within Ã—0.91â€“1.05 of target; lightmap mode Ã—1.10â€“1.17 (closeup env mode Ã—1.30, lightmap Ã—1.08). Window beam + mullion shadow land correctly; env reflections show the room/window in the washer glass. Target AgX vs Three ACES explains the cooler/bluer proof hue (film convention ACES kept).
- Env-IBL+sun has no interior bounce (dark ceiling/floor) â€” lightmaps are needed and do work; floor map slightly mottled/soft; lightmap currently contains direct sun so realtime sun is reduced/split (lmi 0.42/sun 1.0) rather than a clean indirect-only map.
- Probes are parsed and demonstrated as a weak ambient add-on on the washer block; full trilinear SH shading of dynamic bodies is integration work.
- Final film exposure is not 0.96 for this data: proof uses ACES exposure 4.0 with env 0.45 / sun 4.0 to match the +2.2 EV AgX target; integration must calibrate exposure/environmentIntensity/sun together.
- Blockout only (no sourced assets yet; procedural materials overridden in Three by material name); no DoF/grain in proof; sky backdrop in Three is a proof-only gradient plane (Three background black); glass/curtains approximations differ.

Open for the next pass: swap sourced assets into the blockout roles, re-bake (commands in `bake/lighting/README.md` Â§7), integrate env + lightmap UVs + probes + calibrated exposure into `src/film/` (manager), then owner eye gate.

## v2 real-asset bake â€” 2026-12-30 (lighting/bake subagent, follow-up)

Curated sourced kit swapped into the Cycles scene; v1 outputs left intact under `out/` + `review/v5-plan/lighting-proof/`. New canonical outputs `bake/lighting/out-v2/` and review copy `review/v5-plan/lighting-proof-v2/` (20 files, 10 MB). No `src/film/`, review-log or status edits.

Scripts: `scripts/room_v2.py` (asset import/normalise + shell/garden/PBR setup), `build_scene_v2.py` (GLB export + manifest), `bake_v2.py` (`--stage targets|env|probes|lightmap|all`), `assemble_v2.py`; README v2 section Â§10.

- **Kit used**: Poly Haven CC0 â€” beige_wall_001 (walls/ceiling), terracotta_floor_tiles (floor), long_white_tiles (splashback band), painted_concrete_02 (skirting), white_stucco (sill/reveal/wall cap), whitewashed_brick + leafy_grass (garden), painted_wooden_cabinet (scaled to 0.86 m tall), steel_frame_shelves_01 (10Ã— glTF fixed, scale 0.1 â†’ 2.14 m), multi_cleaner_bottle / plastic_bottle_gallon / all_purpose_cleaner / multi_cleaner_5_litre, potted_plant_01 + potted_plant_04, watering_can_metal_01, wicker_basket_02, wall_clock, hanging_picture_frame_02, power_box_01, island_tree_02, shrub_02, celandine_01, fern_02. Washer = `assets/derived/washer/topfrank-hero.glb` (Francesco Coldesina / topfrank2013, **CC-BY-4.0, credit required**, 0.85 m tall, rotated -90Â°, fixed open door). No AI, no paid assets.
- **v2 rig**: same window/room coords; sun 4.5 W/mÂ² at same ~52Â° back-left, Nishita sky Ã—3.5 (vs v1 4.0/2.5); added Cycles window portal at the 0.9Ã—1.1 m opening for low-noise sky sampling; AgX Base Contrast **+4.7 EV** (real PBR surfaces much darker than blockout: beige wall albedo 0.34 vs 0.8, terracotta floor 0.07 vs 0.45). Sampling lesson: real interior is far noisier; targets need 128 spp + OIDN (48 spp smears); env 96 spp; probes 32 spp; lightmaps 160 spp + Ïƒ3 px.
- **Material normalisation**: beige walls/ceiling flat roughness + weak normal map (full plaster normal/arm-maps read as glossy smeared metal in daylight); washer `washer_enamel_pbr` (source diffuse atlas + clean white enamel) because the derived GLB's Sketchfab spec-gloss/specularColorTexture + IOR-1000 extension imports in Cycles as a mottled mirror. Derived GLB untouched.
- **Outputs/timings** (CPU i5-1235U): targets 540Ã—960 128 spp full 1.07M-tri tree â€” hero 109.8 s, closeup 139.8 s, wide_window 130.2 s; env 1024Ã—512 96 spp HDR 45.7 s + preview 38.0 s (garden LOD 0.10); probes 125 â†’ 147.6 s; lightmaps Ã—5 160 spp + portal + Ïƒ3 â†’ ~373.9 s (floor 84.2, ceiling 56.2, back wall 74.7, left wall 80.6, right wall 75.4 s) + ~41 s build; GLB `out-v2/real_set.glb` 29.4 MB (78 named meshes, roles in extras, textures â‰¤1024 px JPEG q62, garden tree LOD) build/export/manifest 122.5 s; assemble ~2 s. Total bake â‰ˆ 20 min (targets 6.3 + env 2.1 + probes 2.5 + lightmaps 6.9 + GLB export/build 2.0 min).
- **Lightmap calibration correction**: Cycles DIFFUSE direct+indirect bake returns incoming radiance/Ï€ independent of receiver Base Color (sun patch channel-neutral at Eâ‰ˆ1.49). v2 stores `E = Ï€Â·bake` (no albedo division). v1 divided by albedo, inflating v1 maps by 1/albedo (walls â‰ˆ1.25Ã—, floor â‰ˆ2.2Ã—) â€” v1 outputs left untouched; v2 maps are true irradiance (floor mean E â‰ˆ 0.046/0.056/0.075, sun-patch max â‰ˆ 1.49; ceiling â‰ˆ 0.046; back wall â‰ˆ 0.009; left wall â‰ˆ 0.10â€“0.14; right wall â‰ˆ 0.04). Three lightMap: irradiance E, `lightMapIntensityâ‰ˆ1`, channel 0, planar UVs as v1.
- **What looks good**: real cabinet + washer + shelves/bottles/clock/picture/power box/basket/plant, terracotta grout grid, sun patch + mullion cross, real tree/ferns/garden wall through white-framed window, real contact shadows in lightmaps. Target mean sRGB rgb: hero (0.259,0.228,0.209), closeup (0.278,0.256,0.247), wide (0.358,0.330,0.319).
- **Gaps / limits**: no sink basin/faucet model (cabinet top dressed with plant + watering can; no custom sink built); washer door fixed open; tree LOD 0.10 for non-target stages/GLB; no curtains/blinds; ceiling/window frame/glass remain set geometry + texture sets; beige plaster shows mottling on ceiling/raking light; window/garden clips high-key at +4.7 EV (tree pale in wide target); lightmaps exclude tile band/reveal/skirting/front wall and dynamic props; no v2 Three.js proof yet (v1 proof remains the integration demo); v2 Three integration must recalibrate exposure/env/lightMap against +4.7 EV targets; Poly Haven label styles on bottles stand.
- **Owner/manager next**: review `lighting-proof-v2/` targets + `v2-targets-sheet.png`; if approved, integrate `real_set.glb` (or 2K sources), env HDR, probes, corrected lightmaps and calibrated exposure into Three; resolve sink gap and open-door policy; then re-run matched A/B/owner gate.

