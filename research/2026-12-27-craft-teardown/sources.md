# Sources, licences and adoption decisions (2026-12-27)

**Checked:** 2026-12-26 / 2026-12-27. This is an index; the full per-source detail, URLs/handles, techniques and constraints are in [`01-teardown.md`](01-teardown.md) §2–3 and §7. Re-verify licences, stars and current APIs before any future adoption.

**Adoption policy used:** permissive code only (MIT, MIT-0, Apache-2.0, BSD). Unlicensed or non-commercial sources are ideas-only. No AGPL/GPL integration. No OpenStreetMap data for cities (Filmcraft house rule). No paid APIs. No AI image/video generation. Nothing in this index is implemented in Filmcraft yet.

---

## 1. Permissive sources (adopt / borrow candidates)

| Source | Licence | Tier | Research decision |
|---|---|---|---|
| Too Close (`spawnite/arcade`, `too-close`) | MIT-0 (game code; engine `@spawnite/engine` closed/free-to-use; assets CC0 / original / 4 AI-then-edited sounds) | A | Film-tier render settings, ray-marched storm, temporal-history math, generated 64^3 noise, instanced debris, ground-ring shader, `AGENTS.md` QA manual. Reference implementation only; not copied into Filmcraft |
| xikhar/papercraft | MIT (5,315 stars at check) | A | Paper scene kit, fixed-clock motion, contact sheets, look metrics, blind A/B sheet ideas |
| MengTo/Skills | MIT (14.3k stars) | A | Densest numeric craft tables: hit-feel, post, camera, lens blur, transitions, telegraphs, weather/atmosphere; realism review protocol |
| WorldKit (`pcomans/worldkit-harness`) | MIT (place data ODbL; assets CC-BY) | A | Evidence ladder, suspects thresholds, blind shootout + visual review, 8-image rule, measured/seen/guessed, "fix the rule not the output". **Rules only; no OSM import** |
| majidmanzarpour/threejs-game-skills | MIT | A | Three.js gameplay/AAA graphics/QA reference skills; check QA rules |
| three-geospatial (takram) | MIT | A | Sky/atmosphere reference; API migrating WebGL to WebGPU, so reference only and not adopted as a dependency |
| Spark (World Labs) | MIT | A | 3D Gaussian splatting renderer; later realism layer candidate only; not low-poly |
| Mesh2Motion | MIT code + CC0 art | A | Offline GLB rig/animation fitting/export tool candidate |
| Kimodo (NVIDIA) | Apache-2.0 code; model weights separate NVIDIA licence | A | Offline motion source candidate; retarget by hand; no GLB/FBX export |
| three.quarks, pmndrs/postprocessing, Tone.js, Poly Haven | MIT / MIT / MIT / CC0 | A | Adjacent stack references: GPU particles, post stack, audio synthesis, textures |
| blosm | GPL (README), Blender add-on | A (offline) | Avoid integrating: GPL + OSM/Google terms; offline geometry reference only |
| infinigen | BSD-3 | A (offline) | Offline plate/asset bakery candidate, not runtime |

New implementation code in Filmcraft should be clean-room original work based on the research notes, not copied from these repos unless a specific permissively licensed snippet is deliberately adapted and its notice added to `THIRD_PARTY_NOTICES.md`.

---

## 2. Real artefacts with no reusable code (ideas only)

| Source | Tier | Licence / status | Lesson recorded |
|---|---|---|---|
| Sora Drift (`somnath-07/sora-drift`, @SomnathMhnta) | A/B | Public repo, **no LICENSE** (all rights reserved) | Lens pipeline, bloom pyramid, depth-aware shafts, reprojection blur, wet-road mirror and phone tiers: ideas only; no code |
| Roofline MX (@theozguratillay) | B | No repo/licence; minified bundle; third-party credits | Planar mirror, road wetness/puddle shaders, motion-blur formula: ideas only; no code |
| xikhar/spiderbench | B | Non-commercial, no redistribution | Ceiling of AI-written Three.js; ideas only; no code |
| WHITEOUT / Tiny Wheels (@fuzzwaa) | B | Closed shipped apps, no source | Low-res 3D + nearest-neighbour upscale look; idea only |
| Paris 1792 (@chazm_ball) | C/B | Video only | Reference-matching loop and second-agent scoring; idea only |
| Time Fracture / Ashes of the Bells (@Haruk9an) | B | No repo; playable artifact third-party-inspected | Per-world lighting, procedural + GLB mix, portal transitions, event-synced audio; idea only |
| Sunwind (@TokenGremlin) | B | Single HTML artifact, no source | Small single-file auto-orbit cinema ride; idea only |
| Adidotdev F1 film | B | Claude artifact, no source | 75 s code film in one HTML, zero assets; idea only |
| @Leo_Elory | D/C | No playable/source; waitlist | Drop view-count marketing until shipped |

---

## 3. Listicle threads and rejected directions

| Thread / source | Verdict for Filmcraft |
|---|---|
| @m4lkxx 20-repo thread / "Claude Opus 5.6: How to Build a 3D Motion Studio" | Stars check out; weak fit. Adjacent three.js/R3F/drei, three.quarks, postprocessing, Playwright, Tone.js useful; Godot/Bevy/Unity/Blender MCP/Hunyuan3D etc. irrelevant. Article has real process value |
| @cryptowluha 20-repo thread / "Opus 5.6 Playbook" | Repos real, stars accurate, one-liners oversell. Relevant: three-geospatial, Spark, Mesh2Motion, Kimodo, blosm/infinigen offline; playbook is craft reading |
| @gognaa "AAA rendering pipeline" thread | Unverifiable buzzwords; warning: TAA/velocity motion blur are history-dependent and conflict with deterministic per-frame rendering; contact shadows not built into Three.js; checklist-level only |
| @theozguratillay 20-repo thread | Roughly accurate, slightly stale; author is a Tripo ambassador; `majidmanzarpour/threejs-game-skills` is the useful pick |
| OpenMontageInc/OpenMontage | AGPL-3.0; idea source only (preflight, cue-to-landmark assertions, QA gate); no code/integration |
| HyperFrames (heygen-com) | Apache-2.0; shortlisted substrate/reference pattern only; not adopted |
| Remotion Editor Starter | Paid template; rejected for now |
| Clipkit / Twick / other editors | Mixed licences/paid/cloud; not adopted now (see `research/2026-12-27-review-ui-and-quality-workflow/`) |

---

## 4. Out of scope / house rules

- No TAA, velocity reprojection blur, SSR or SSGI in deterministic frame pipelines.
- No paid model APIs, no AI image/video generation, no stock footage.
- No CC0-unfriendly or unlicensed assets; sound is measured during QA and only the user listens.
- No OSM city data; use our own regional style rules.
- No games/gameplay/physics engines; only feel/render/QA/process lessons transfer.

Full source list and watch list: `01-teardown.md` §7. Full rule evidence: `03-rulebook.md`.
