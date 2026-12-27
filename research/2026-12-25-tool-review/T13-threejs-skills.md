# T13 — `CloudAI-X/threejs-skills` (Three.js skill pack)

*Tool-review subagent T13. Reviewed 25 Dec 2026 for Film 003 (hand-coded Three.js 0.178 / @remotion/three 4.0.536 / R3F 9.2.0 / React 19.2.3, RTX 3060 6 GB). Method: GitHub API + shallow clone to `C:\Users\Narwal\AppData\Local\Temp\opencode\t13-review` (nothing installed or executed); read README, LICENSE and all 18 `SKILL.md`; version claims spot-checked against the locally installed `three@0.178.0` package. Not spiked in a render.*

**Verdict: Partially useful** — a high-quality, current Three.js **API reference** (best part: "Common Mistakes" outdated→fix lists), but written for **three r188 / WebGPU-TSL / real-time browser apps**, not for Remotion's frame-driven offline render or our pinned r178 stack. Borrow by condensing into a Filmcraft r178 API card; do **not** install as-is or follow its r188-only fixes.

---

## 1. Repo identity and activity (GitHub API, 25 Dec 2026)

| Field | Value |
|---|---|
| URL / owner | https://github.com/CloudAI-X/threejs-skills — `CloudAI-X` (personal user, not an org) |
| Created / last push | 2026-01-19 / 2026-12-23 (clone HEAD `9dd1234`, 23 Dec 2026, "restore the full physics skill, add AO settings…") |
| Stars / forks / watchers | **5,648** / 667 / 18; 2 open issues/PRs; 1 contributor (`CloudAI-X`, 49 commits); no releases |
| Licence | **MIT** © 2026 CloudAI-X (LICENSE present; reuse/adaptation allowed with notice) |
| Languages / contents | Markdown only. `README.md`, `LICENSE`, **18 × `skills/threejs-*/SKILL.md`** (~200 KB total). No `package.json`, no tests, no example project, no scripts — the README's "verified against three@0.188.0 / R3F 9.8.2 / drei 10.7.9" claim is the author's, not reproducible from the repo |
| Security / hygiene | Docs-only, no executable code. README offers `npx skills add` / `gh skill install` — do **not** run (T0 no-installer rule); cloning/reading is enough |

**Skills present (18):** fundamentals, geometry, materials, lighting, textures, animation, loaders, shaders, postprocessing, interaction, performance, react-three-fiber, asset-pipeline, webxr, labels, physics, audio, exporters.

## 2. What each skill contains and how good it is

Uniform structure per file (126–372 lines): frontmatter → Quick Start (runnable snippet) → topic sections with short code → **WebGPU and TSL** (mirror of everything under `WebGPURenderer`) → **Common Mistakes** (wrong/outdated code → fix + reason) → See Also. Prose is dense and specific; examples are small but real (not pseudo-code). Reviewing all 18:

| Skill | Lines | Content quality / notes |
|---|---:|---|
| materials | 204 | Strong. PBR/physical (clearcoat, transmission, sheen, iridescence, anisotropy, dispersion), colour space of maps, UV `channel` packing (aoMap r / roughness g / metalness b), stencil, env maps, `needsUpdate` trigger list, GLSL/TSL split |
| lighting | 239 | Strong. Units matter: Point/Spot in **candela** with decay 2 (values in the hundreds), RectAreaLight in nits (Standard/Physical only, no shadows, needs `RectAreaLightUniformsLib.init()`), directional shadow default ±5 unit frustum, `normalBias` 0.02, freezing shadows (`shadow.autoUpdate=false`), shadow-map cost. r188-only: LightProbeGrid, SunLight |
| postprocessing | 222 | Good for WebGL basics: EffectComposer → RenderPass → effects → **OutputPass** last; composer not MSAA unless custom `WebGLRenderTarget({samples})`; pixel ratio before composer; selective bloom via layers; custom `ShaderPass`. No DoF/halation/grain for WebGL. Its "no AO pass" claim is **r188-only** (see §3) |
| performance | 173 | Strong. `renderer.info` semantics, draw-call multipliers (transmission double-render, transparent DoubleSide), merging/instancing/BatchedMesh/LOD, texture VRAM math (2048² RGBA8+mips ≈22 MB), fill-rate = pixel-ratio squared, shadow passes, CPU matrix cost, `compileAsync`. TSL/WebGPU compute part not applicable |
| geometry | 196 | Good. `mergeGeometries`, `mergeVertices`, InstancedMesh matrix updates + `computeBoundingSphere`, BatchedMesh, TextGeometry, `BufferAttribute` normalisation, renamed options (CapsuleGeometry `height`, TextGeometry `depth`). `mesh.pivot` is **not in 0.178** |
| textures | 173 | Good. sRGB vs NoColorSpace rules, DataTexture defaults, mipmap rule, packed channel conventions, repeat/needsUpdate, env-map prefilter sizes, disposal; KTX2/transmission notes |
| shaders | 219 | Good. ShaderMaterial vs RawShaderMaterial, uniform rules, `tonemapping_fragment`/`colorspace_fragment` includes, `onBeforeCompile` chunk names (use `opaque_fragment`, not `output_fragment`), GLSL3/#version behaviour, debugging, instanced attribute note, TSL porting |
| react-three-fiber | 170 | Good for R3F apps: Canvas props, `flat` (ACES on by default in fiber), `frameloop`, JSX/extend/primitive, hooks, useGLTF/useTexture, SkeletonUtils clone, drei subset (OrbitControls, Text, Html), disposal. Targets R3F 9.8/drei 10.7/React 19.2; no Remotion mention, all real-time loop/input oriented |
| animation | 161 | Decent API map (AnimationClip/Mixer/Action, track names, Bezier tangents, clip utilities, skinned bounding-sphere culling, `SkeletonUtils.clone`). No retiming/offline determinism; TSL half not applicable |
| loaders | 151 | Good. GLTFLoader + DRACO/Meshopt/KTX2 wiring, PLY Float64 caveat, cloning, disposal, traversal-free of children. Its `HDRLoader` fix is wrong for r178 (use `RGBELoader`) |
| asset-pipeline | 176 | Good if needed: gltf-transform `optimize`/`inspect`/`validate`, Draco vs Meshopt vs quantize, KTX2/WebP/AVIF, EXT_mesh_gpu_instancing, gltfjsx. Requires installing the CLI — only optional for Rocketbox/GLB prep |
| fundamentals | 175 | Good baseline: imports, renderer, ACES/AgX/Neutral tone mapping, shadow type, colour, cleanup. `Timer` example is core-r188 only |
| labels | 167 | Useful: label-type table; CSS2D/CSS3D renderers are **HTML over the canvas and never appear in canvas captures or post** — implies "use canvas-texture Sprites / TextGeometry for anything that must be rendered into the film" |
| audio, interaction, physics, webxr, exporters | 126–372 | Mostly out of scope for Film 003 (audio is Remotion/numpy; no user input; Rapier physics is a new dependency; no XR; exporters only for debug). Quality looks fine, but low relevance |

No factual errors found in the parts we could check against 0.178; the main defect is **version drift**, plus the lack of tests/examples in-repo.

## 3. Compatibility with our stack (checked against installed `three@0.178.0`)

Installed here: `three 0.178.0`, `@remotion/three 4.0.536`, `@react-three/fiber 9.2.0`, `@react-three/drei 10.7.9`, `@react-three/postprocessing 3.0.4`, `postprocessing 6.39.5`, `react 19.2.3`.

**Works unchanged on 0.178:** material properties above, `scene.environmentIntensity`, texture `channel`, `ShaderMaterial`/`onBeforeCompile` chunk guidance, `EffectComposer`/`RenderPass`/`ShaderPass`/`UnrealBloomPass`/`OutputPass` (all present), `RectAreaLightUniformsLib`, `GLTFLoader`/`DRACOLoader`/`KTX2Loader` addons, `SkeletonUtils`, `BatchedMesh` (`perObjectFrustumCulled`, `sortObjects`), `mergeGeometries`, `SMAAPass()`/`HalftonePass(params)`/`FilmPass(intensity, grayscale)` signatures (already match r175+). `RGBELoader` (not HDRLoader), `SSAOPass`/`GTAOPass`/`SSRPass` **still exist in 0.178**.

**Do NOT copy from the skills into an 0.178 project (absent/different in 0.178):**
- `HDRLoader` (renamed at r180) → use `RGBELoader`.
- `new THREE.Timer()` from core → in 0.178 it is `three/addons/misc/Timer.js`; `THREE.Clock` is still fine (deprecation is r183).
- `LightProbeGridWebGL`, `SunLight` addon, `renderer.setEffects()`, `PostProcessing`/`RenderPipeline`, `GPUTimer`, `resolveTimestampsAsync`, `Object3D.pivot`, `iridescenceThicknessMinimum/Maximum` (0.178 uses `iridescenceThicknessRange`).
- Their "fix" of replacing `SSAOPass`/`GTAOPass` with TSL — on 0.178 those passes are still available under WebGL (benchmark; expensive); `n8ao` is an extra dep.
- All `three/webgpu` / `three/tsl` code blocks (roughly a third of every file). `@remotion/three` renders with `WebGLRenderer`; TSL is the r188 upgrade path our docs (`docs/03-visual-language.md` §"Cinema-grade camera…") already park for later.
- `PCFSoftShadowMap` is deprecated only from r182; still works on 0.178.

**Remotion:** zero mentions in the repo. Every lifecycle example uses `setAnimationLoop`, `Timer`/delta, `useFrame`, pointer events, browser autoplay — none of which is how a Remotion ThreeCanvas frame is driven (pure function of `useCurrentFrame()`, asset loading via `delayRender`/`continueRender`, one GL context per render worker). The R3F skill's React/hooks/drei notes are still relevant, but R3F-9.8-specific bugs (drei `Html` portal, `state.clock` warning) may not apply to our R3F 9.2.

## 4. Overlap with our existing material

- `skills/director-pass`, `skills/anti-slop-audit`, `docs/09-zack-format-bible`, `05` §6: **art direction, measured targets and gates** (lighting rigs per stage, colour script, PBR value ranges, post starting values, 17-stage table, budget). No API mechanics — near-zero overlap.
- `docs/03-visual-language.md` ("Cinema-grade camera, light and Three.js limits"): already states stay on **three 0.178 / WebGL**, r188/WebGPU is a separate migration, ANGLE on RTX 3060. T13 confirms that stance; this repo is literally the r188 migration's documentation.
- **T5** (`zack-history-short.skill`, clean-room borrow list): already supplies a fuller *Film-specific* post/grade stack (GTAO + half-res CoC DoF shader + 14-tap bloom + ACES/grain/vignette), seeded procedural textures (`tex.js`), deterministic `frame(t)` architecture and numpy audio. T13 overlaps on textures/materials/post but with **better current-API correctness, disposal hygiene, instancing/batching rules and R3F notes**.
- **T1** (`claude-animation-skills` borrow list): rippleOverlay/energy sprites/PMREM softbox/seeded textures — overlap on materials; T13 adds the API-level "why/how" and gotchas.
- **T10** (Rocketbox character track): T13's loaders/animation/R3F notes cover the same ground as T10's existing loader/animation hints at a more general level (MeshoptDecoder, `SkeletonUtils.clone`, raw mixer clock); no Rocketbox-specific content.

## 5. Concrete borrow list for Film 003 (all MIT; adapt, pin version, add notice)

Add one condensed card, e.g. `skills/threejs-r178-api/SKILL.md` (or `docs/10-threejs-r178-api-card.md`, ~250–350 lines), sourced from these files with r188-only items removed; keep a `THIRD_PARTY_NOTICES` entry: *"Portions adapted from CloudAI-X/threejs-skills (MIT © 2026 CloudAI-X), commit 9dd1234, https://github.com/CloudAI-X/threejs-skills"* + MIT text.

| Draft card section | Source skills | Film 003 use |
|---|---|---|
| PBR material recipes + value ranges | materials | Paper bill (roughness .75–.9, fibre normal, print decal, subtle clearcoat), brushed/painted steel (.8–1 metal, .25–45 rough), porcelain clearcoat .6, rubber cable .7, concrete .85 + stain, plastic .4–.6, transmission only on meter glass (≤2 props per `05` §6.7), LCD/LED emissive. Use the map-colour-space list to avoid washed-out decals; pack AO/rough/metal into one texture (channels r/g/b) to save VRAM |
| Lighting rig facts | lighting | Practical pools from Point/Spot lights (intensities in hundreds, decay 2), window/lamp panels via RectAreaLight (load LTC once, no shadows), tighten directional/spot shadow frustum before enabling shadows, `shadow.autoUpdate=false` + `needsUpdate` for static sets (racks, pylons, map), `normalBias` 0.02 to kill acne — directly supports "≤1–2 shadow lights, ≤1.5 s/frame" budget |
| Post chain on WebGL/r178 | postprocessing | Correct order `RenderPass → AO/DoF(custom) → UnrealBloomPass → OutputPass`; selective bloom by layers for rack LEDs, meter display, warning lamps, window glow; sampler/pixel-ratio notes. DoF, halation, grain, vignette still come from T5/our own `ShaderPass` (gap) |
| Instancing / batching / merging | geometry, performance | InstancedMesh for racks, LEDs, insulators, house rows, map pins, pylons; `BatchedMesh` for mixed-geometry same-material props; `mergeGeometries` per static cluster; `computeBoundingSphere()` after moving instances; watch the draw-call multipliers (transmission double pass, transparent DoubleSide) |
| Procedural + in-world text | geometry, labels, textures | `TextGeometry` (typeface JSON, bevel, `center()`) for stamped in-world text ("$337.83 at cap", "FILMCRAFT" bill header, seal/date); canvas-texture `Sprite` (depth-tested, written into the WebGL image) for fact chips — **never CSS2D/CSS3D/drei `Html` for in-film graphics**, since they live outside the canvas and post stack. `DataTexture`/`CanvasTexture` colour-space and needsUpdate rules for generated maps |
| Custom GLSL | shaders | `ShaderMaterial` conventions (`tonemapping_fragment` + `colorspace_fragment` includes, uniform rules, `opaque_fragment`, `onBeforeCompile` injection points, `customProgramCacheKey`, instanced attributes + `instanceMatrix` in vertex shader) for energy-flow ribbons, wire pulses, red-line draw-on, DoF/halation passes |
| GLB / character track | loaders, animation, react-three-fiber | GLTFLoader + MeshoptDecoder for Rocketbox files (`EXT_meshopt_compression`, `EXT_texture_webp`, `KHR_mesh_quantization`), `SkeletonUtils.clone`, `frustumCulled=false` on animated skinned meshes, mixer `setTime` vs manual bone edits, drei `useGLTF`/`useTexture` only if the Remotion scene uses R3F hooks |
| Leaks / compile / frame cost | performance, fundamentals, materials | `renderer.info` with `autoReset=false` + manual reset when several renders/passes per frame; dispose geometry+material+textures when a stage unmounts; never flip compiled material settings per frame (recompiles); `compileAsync` at warm-up |
| "Common Mistakes" appendix | all files | Re-filtered to 0.178 only (drop HDRLoader/Timer-core/SSAOPass-removal/LightProbe entries); high value as an agent guardrail |

**Ignore / do not adopt:** WebXR, physics (Rapier), audio, exporters, interaction (film has no user input, raycasting only for debug), the whole WebGPU/TSL half of every file, asset-pipeline CLI unless a GLB actually needs recompressing, and the R3F tutorial's real-time loop/browser patterns.

## 6. Gaps (what the repo does not give Film 003)

- **Remotion integration:** frame-pure animation, asset loading gates, multi-pass render per frame, no `setAnimationLoop`/wall-clock timers, `useVideoConfig`/`useCurrentFrame` patterns, determinism across workers.
- **DoF for WebGL, halation, grain, vignette, CA, anamorphic/lens, half-res post, velocity blur / sub-frame accumulation, motion-blur from camera velocity** — none (post skill covers Bloom/Output and WebGPU `dof` only).
- **Art direction:** no lighting design, colour script, shot/reframe vocabulary (snap zoom, whip, match-cut, drift noise), no measured targets — those stay with `05` §6 / `docs/09`.
- **Procedural texture synthesis** (noise, paper, brushed metal, LED panels, map relief) — T5 `tex.js` / T1 remain the source.
- **WebGL GPGPU / GPU particles** (only WebGPU compute shown); **seeded RNG / determinism**; **colour grading / LUT**; **camera path animation** (only OrbitControls etc.).
- **pmndrs `postprocessing` / `@react-three/postprocessing`** (already installed at 3.0.4 / 6.39.5) is not covered at all — the skills describe three's add-on passes only.

## 7. Risks, confidence

- **Version drift (main risk):** an agent applying the skills literally to 0.178 would hit `HDRLoader`, core `Timer`, `pivot`, `LightProbeGridWebGL`, TSL imports and "removed SSAOPass" misinformation. Mitigate by never exposing raw files to build agents — only the filtered r178 card.
- **False comfort / time sink:** 200 KB of API prose is large for an agent context and contains zero Film-003-specific craft; value is in the guardrails, not the volume.
- **Licence:** MIT — trivial compliance (notice + MIT text); no code copied verbatim if we paraphrase into our own card.
- **No picture-quality evidence:** nothing here was rendered; usefulness is judged from content and API fit.

**Confidence:** High on repo metadata, licence, content inventory and the 0.178 compatibility findings (checked against the installed package). Medium on usefulness rating and borrow-list payoff (judgement, not tested in a render).

**Bottom line:** Partially useful — adopt as a pinned, filtered **r178 "Common Mistakes" + API card** (materials, lighting, post chain, instancing, labels, shaders, loaders, performance hygiene) with MIT attribution; reject WebGPU/TSL, non-applicable skills and unverified as-is installation.
