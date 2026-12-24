# 01 — Three.js cinematic capability (late 2026)

*Research date: 24 Dec 2026. Figures marked "est." are planning estimates, not benchmarks of Filmcraft scenes.*

**Short answer:** No. "Everything except photorealism" overstates what Three.js can do. It can carry the **cinematography** and **procedural, stylised worlds** of a complete short film. Authored characters, production cloth/hair/fluids/destruction, physically exact area-light GI, and reliable long sequence rendering still need a DCC/simulation tool or offline path tracer.

## Capability map

| Capability | Three.js, late 2026? | How it works / gap | Performance note |
|---|---|---|---|
| Renderer + headless | Yes | `WebGPURenderer` + TSL, `RenderPipeline`/MRT, compute; `WebGLRenderer` maintained. WebGPU path still labelled experimental; headless must not silently use SwiftShader. | RTX 3060 primary; Iris Xe preview/light shots. |
| Colour + HDR | Yes | Linear-sRGB, sRGB out, ACES/AgX/Neutral/Cineon, HalfFloat buffers, EXR/HDR loaders. | Cheap; watch VRAM for HalfFloat/2K targets. |
| Motivated lighting + IBL | Mostly | PBR + PMREM/IBL, soft PCF, spot/directional/point. `RectAreaLight` has no shadows; `LightProbeGrid` is baked SH with optional bounces; old `LightProbe` deprecated in r188. | Shadow maps/IBL cheap on 3060; limit shadowed lights on Iris Xe. |
| Global illumination | Partial | SSGI, SSR, GTAO, VXGI, `RayTracedRadiosity`; `@pmndrs/gi` DDGI/radiance cache (prototype, WebGPU-only, no WebGL fallback). Screen-space leaks; no full-scene bounce. | Heavy: 3060 low/mid presets; Iris Xe drafts only. |
| DoF, focus pulls, lens look | Approx. | `dof()` uniforms focusDistance/focalLength/bokehScale; bloom, chromatic aberration, `barrelUV`, vignette, film grain, LUT, flares. No true optical bokeh. | High-quality DoF/SSR/SSGI expensive; use half-res; grain/vignette nearly free. |
| Motion blur | Yes, two routes | Velocity `motionBlur()` (16 samples default) or 6 accumulated subframes. Post blur is cheaper; accumulation is more accurate. | 6x render cost; velocity blur for drafts/Iris Xe. |
| Camera + focal length | Yes | `PerspectiveCamera` fov/filmGauge/`setFocalLength`, keyframes/curves/handheld noise. No physical lens solver. | Negligible. |
| Procedural worlds, textures, instancing | Yes, stylized | TSL noise, Canvas2D/DataTexture, code geometry, `InstancedMesh`/`BatchedMesh`, LOD crossfade + dither (r188), splats. No sculpt/photogrammetry/UV authoring. | Instancing essential; 6 GB VRAM and fill rate cap unique detail. |
| Particles, fog, volumetrics | Yes, bounded | Instanced/compute particles, volumetric-fog example, god rays; 40,000 raindrops in one draw call in a 2026 film. | Overdraw heavy; cap counts/resolution on Iris Xe. |
| Physics + secondary motion | Yes | Rapier/cannon (WASM) or procedural springs/noise; shipped in production folios. | CPU/WASM cost; modest active bodies only. |
| Water, cloth, hair | Demo-grade | Compute water (128² heightfield), Verlet cloth, community particle-fluid and strand demos; no production solver/groom. | Small scripted effects OK on 3060; complex sims need Houdini/Blender. |
| Characters/rigs | Stylized only | Hand-built robots/mannequins or 2D billboards in 3D; no rigging, face, hair or animation authoring. Human assets require DCC. | Billboards cheap; skinned meshes fine if assets exist. |
| Path-traced hero stills | Stills only | `three-gpu-pathtracer` v0.0.31: WebGPU-only, 0.0.x, OIDN/FSR, SSS/fog; not sequences. | ~30 s-3 min/still on 3060 (est.); Iris Xe impractical. |

## 1. Where Three.js stands (Dec 2026)

- Latest release **r188** (`three@0.188.0`, 21 Dec 2026). Development is concentrated in `WebGPURenderer` + TSL (compiled to WGSL or GLSL), `RenderPipeline` + MRT, node post effects and compute; `WebGLRenderer` is maintained but no longer gets major features.
- Official docs still call `WebGPURenderer` "experimental"; churn is real: `PostProcessing` became `RenderPipeline` (r183), WebGPU `PCFSoftShadowMap` was removed (r186), old `LightProbe` plus classic GTAO/SSAO/SSR/TAA/Refractor/Water2 passes were removed or deprecated (r188).
- Browser support (caniuse via State of Three.js, 27 Nov 2026): WebGL2 97.29%, WebGPU 86.83% full plus 3.32% partial.
- Colour handling is solid: Linear-sRGB working space, sRGB output, ACES/AgX/Neutral/Cineon, HalfFloat output buffers, EXR/HDR loaders. `RenderPipeline` applies tone mapping and output conversion at the end; `renderOutput()` lets FXAA/LUT run at the right stage.
- TSL stack covers DoF, velocity motion blur, bloom, GTAO/SSAO, SSGI, SSR, chromatic aberration, barrel distortion, vignette, film grain, LUT, lens flare and god rays.
- **Remotion caveat:** `<ThreeWebGPUCanvas>` exists (v4.0.503+) but is flagged experimental; Remotion 5.0 uses ANGLE by default and falls back to SwiftShader when no compatible GPU is available. A headless run that falls back to WebGL2 still runs TSL but loses or emulates native-WebGPU features (storage textures, workgroup memory, indirect draws, fast compute). Log `renderer.backend.isWebGPUBackend` on the render machine.
- Filmcraft currently pins three 0.178 / R3F 9.2.0. Upgrading to r188 is a separate migration because of the r183+ post-processing and light-probe removals.

## 2. What needs Blender or an offline path tracer

- **Physically exact light:** multi-bounce GI, caustics, true area-light soft shadows, volumetric subsurface scattering, dispersion. SSGI/SSR are screen-space and leak; `RectAreaLight` casts no shadows; `LightProbeGrid` is baked SH.
- **Authored content and simulation:** human/creature rigs, facial performance, groomed hair, sewn cloth, smoke/fire/large fluid/destruction, and large unique hard-surface environments.
- **Path-traced hero frames:** `three-gpu-pathtracer` is v0.0.31 (10 Dec 2026), WebGPU-only (WebGLPathTracer removed in 0.0.29), still 0.0.x with an explicit instability warning and a pinned `three-mesh-bvh` 0.10.1 dependency. It supports PBR + TSL node graphs (with limitations), area and emissive lights, SSS/fog volumes, dispersion, optional OIDN denoising and FSR upscaling. `@pmndrs/pathtracer` is a newer MIT alternative with provisional speed advantages.
- **Measured reference:** `three-gpu-pathtracer` ran roughly 50-61 ms/spp at 1280×720 on an RTX 3060 Laptop for a simple Sponza-white scene. Pixel-scaled (est.): 1080×1920 about 110-136 ms/spp; 2K about 200-242 ms/spp. At 256 spp that is ~28-35 s (1080p) and ~51-62 s (2K) before denoise; 1-3 min per frame is realistic for moderate scenes. **Hero stills practical on RTX 3060; whole sequences, 6-subframe blurred sequences or Iris Xe: not.**

## 3. Performance: RTX 3060 6 GB vs Iris Xe (i5-1235U)

- RTX 3060 Laptop (3,840 CUDA cores, 336 GB/s, 60-115 W) vs Iris Xe 80 EU (~1.5 TFLOPS FP32, 51-77 GB/s shared RAM). PassMark G3D Mark 13,089 vs 2,584 (~5.1x) and GPU Compute 5,604 vs 1,145 (~4.9x) on 24 Dec 2026. Expect roughly **4-8x** for GPU-bound Three.js work.
- 1080×1920 is 2.07 MP; six subframes means 12.4 MP shaded per output frame. 1440×2560 is 3.69 MP; six subframes means 22.1 MP. Sustaining 30 fps requires ~373 MP/s and ~664 MP/s shaded before overdraw and post.
- **RTX 3060, 1080×1920:** est. 0.03-0.12 s/frame light-to-moderate, 0.12-0.5 s heavy; 2K roughly double. Full DoF + SSR + SSGI + transmission stack slows sharply.
- **Iris Xe, 1080×1920:** est. 0.15-1 s/frame light-to-moderate, 1-4+ s heavy; 2K likely 0.3-2 s moderate, 2-7+ s heavy. Use velocity blur, half-res post, fewer shadowed lights, no compute/SSR/SSGI for drafts.
- **6 GB VRAM:** adequate for procedural scenes and 2K float targets; not for many 4K texture sets, large BVHs/texture atlases or huge unique geometry. Benchmark real Filmcraft scenes.

## 4. What 2025-26 work demonstrates

| Work | What it proves | Caveat |
|---|---|---|
| **A Day** (Daiki Fujita / mesh3d, 14 Dec 2026) | r187 WebGPU + TSL with WebGL2 fallback; five fixed-camera scenes, TSL film-print post chain (teal grade, halation, soft lens edges, vignette, grain); FWA perfect score reported | Midjourney, Meshy and Blender prepared assets; ~2 weeks, ~300 commits; not Blender-free |
| **Bruno Simon, Folio 2025** (Awwwards 11 Mar 2026; FWA 16 Jan 2026) | r183 WebGPU + TSL + Rapier, open source; 78,400 grass triangles, instancing, palette textures, KTX2/Draco, mobile quality tiers | Blender-built island |
| **Active Theory x Santioni Spirits, "Notturno"** (LBB, 17 Sep 2026) | WebGL/Hydra comic-cathedral, custom shaders, 3D/2D frame masking, vortex debris/particles | Midjourney storyboards, real voice actor; art direction sets ceiling |
| **Canberk Polat / HOLM, "Chasing the Moment"** (Codrops, 12 Oct 2026) | Instanced city blocks, `fwidth`-faded shader windows, 16 ms budget | Blender/Mixamo runner |
| **"What the Rain Saw"** (Codrops, 2 Dec 2026) | Kuwahara + LIC brushwork, temporal paint reprojection, 40,000 instanced raindrops in one draw call; optimized Kuwahara filter on an integrated Intel laptop 720p went 14 fps overall to 54→29 ms | Strong evidence for stylised looks and integrated-GPU limits |
| **The Bridge That Fell for a Song** (claude-animated-shorts) | 67 s vertical short, Three.js + Remotion, low-poly 3D world with Canvas2D-drawn characters on billboards | Its own context doc says the early result looked "flat, pastel and cheap" next to references; proves workflow, not cinema-grade ceiling |
| Apple-style showcase pages | A third-party audit (10 Nov 2026) found zero canvases on three Apple product pages; they rely on video and sticky sections | Not Three.js |
| Lumen Decor Studio (author-reported, Oct 2026) | SSGI + SSR in WebGPU on three.js homepage | Author calls SSGI experimental at higher resolutions |

## 5. What is not realistically achievable in Three.js

- Convincing human characters: faces, skin, eyes, hair, acting, crowds without DCC-authored rigs.
- Feature-quality simulation: long hair, multi-layer cloth, fire/smoke/ocean/destruction, large-scale physics.
- Physically exact lighting: multi-bounce GI, caustics, area-light soft shadows, true SSS/dispersion, optical bokeh, rolling shutter.
- Reliable long 2K sequences with WebGPU-only effects under headless Remotion, and 30 fps path-traced or 6-subframe path-traced sequences.
- Large unique worlds with heavy texture and triangle counts without asset optimization or DCC tooling.

## Bottom line for Filmcraft

"Everything except photorealism" is false. Three.js in late 2026 can do the **cinematography** (camera, focal-length feel, motivated PBR/IBL lighting, focus pulls, DoF, motion blur, grain, bloom, lens character, colour, particles, fog, instancing, modest physics/water/cloth) and **stylised procedural worlds** end to end. It cannot replace Blender/Houdini/path tracing for authored organic content, feature-quality simulation or physically exact light. Stay code-first and stylised, render finals on the RTX 3060, use the Iris Xe laptop for previews and light shots, and keep path tracing as an optional hero-still tool.

## Sources

1. three.js r188 release notes — https://github.com/mrdoob/three.js/releases/tag/r188 (21 Dec 2026); npm `three@0.188.0` — https://registry.npmjs.org/three/latest (accessed 24 Dec 2026).
2. three.js Migration Guide — https://github.com/mrdoob/three.js/wiki/Migration-Guide (updated 21 Dec 2026).
3. Three.js Resources, "State of Three.js 2026" — https://threejsresources.com/state-of-threejs (updated 27 Nov 2026; data fetched 24 Dec 2026).
4. three.js manual, "WebGPURenderer" and "Post-Processing with WebGPURenderer" — https://threejs.org/manual/pages/webgpurenderer and https://threejs.org/manual/pages/webgpu-postprocessing.html (accessed 24 Dec 2026).
5. Three.js Resources, "WebGPU Post-Processing in Three.js: RenderPipeline, Bloom, DOF, SSR and AO" — https://threejsresources.com/webgpu/post-processing (Nov 2026; verified r186).
6. three.js TSL docs — https://threejs.org/docs/pages/TSL.html (accessed 24 Dec 2026); WebGPU DoF example — https://threejs.org/examples/webgpu_postprocessing_dof.html.
7. three.js manual, "Color Management" — https://threejs.org/manual/pages/color-management (accessed 24 Dec 2026).
8. three.js docs: RectAreaLight — https://threejs.org/docs/pages/RectAreaLight.html; LightProbeGrid — https://threejs.org/docs/pages/LightProbeGrid.html; EXRLoader — https://threejs.org/docs/pages/EXRLoader.html; PerspectiveCamera — https://threejs.org/docs/pages/PerspectiveCamera.html (accessed 24 Dec 2026).
9. `pmndrs/gi` README — https://github.com/pmndrs/gi (accessed 24 Dec 2026).
10. `three-gpu-pathtracer` v0.0.31 — https://www.npmjs.com/package/three-gpu-pathtracer (published 10 Dec 2026); API/README/CHANGELOG — https://github.com/gkjohnson/three-gpu-pathtracer (accessed 24 Dec 2026).
11. `pmndrs/pathtracer`, P3-GATE (18 Nov 2026) — https://github.com/pmndrs/pathtracer/blob/main/bench/results/P3-GATE.md; STATUS.md (26 Nov 2026, includes RTX 3060 Laptop figures) — https://github.com/pmndrs/pathtracer/blob/main/STATUS.md.
12. Remotion docs: `<ThreeWebGPUCanvas>` — https://www.remotion.dev/docs/three-webgpu-canvas; "Using WebGL and WebGPU during renders" — https://www.remotion.dev/docs/webgl (accessed 24 Dec 2026).
13. Intel i5-1235U specifications — https://www.intel.com/content/www/us/en/products/sku/226261/intel-core-i51235u-processor-12m-cache-up-to-4-40-ghz/specifications.html; CPU-Monkey (updated 5 Nov 2026) — https://www.cpu-monkey.com/en/cpu-intel_core_i5_1235u; NVIDIA RTX 30-series laptop specs — https://www.nvidia.com/en-us/geforce/laptops/compare/30-series; PassMark comparison (24 Dec 2026) — https://www.videocardbenchmark.net/compare/4265vs4342/Intel-Iris-Xe-vs-GeForce-RTX-3060-Laptop-GPU.
14. mesh3d, "Inside Daiki Fujita's worlds, from dreams to the Japanese coast" — https://mesh3d.gallery/blog/daiki-fujita-a-day (14 Dec 2026).
15. Awwwards, "Bruno's Portfolio Case Study" — https://www.awwwards.com/brunos-portfolio-case-study.html (11 Mar 2026); The FWA, "Insights... Bruno's Portfolio" — https://legacy.thefwa.com/article/insights-brunos-portfolio (16 Jan 2026); source — https://github.com/brunosimon/folio-2025.
16. LBB, "The Notturno Experience: How Active Theory Built Santioni Spirits' Launch" — https://lbbonline.com/news/the-notturno-experience-how-we-built-santioni-spirits-launch (17 Sep 2026).
17. Codrops, "Chasing the Moment..." — https://tympanus.net/codrops/2026/10/12/chasing-the-moment (12 Oct 2026); "What the Rain Saw..." — https://tympanus.net/codrops/2026/12/02/what-the-rain-saw/ (2 Dec 2026).
18. `mromidev/claude-animated-shorts` — https://github.com/mromidev/claude-animated-shorts; look-match context — https://github.com/mromidev/claude-animated-shorts/blob/main/references/reports/CONTEXT.md (accessed 24 Dec 2026).
19. DappaSol, "Websites Like Apple: 12 Sites That Scroll Like It (2026)" — https://dappasol.com/guides/websites-like-apple/ (10 Nov 2026; updated 30 Nov 2026; third-party audit, unverified independently).
20. Anderson Mancini, "Lumen Decor Studio is on the three.js homepage" — https://andersonmancini.dev/blog/lumen-decor-studio-on-threejs-homepage (9 Oct 2026; author-reported).
