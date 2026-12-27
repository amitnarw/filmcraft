# T10 — Character deep dive for Film 003: Mixamo vs the alternatives (live re-check, 25 Dec 2026)

**Reviewer:** T10 (character-research subagent)
**Date checked:** 25 Dec 2026 (all live checks below were performed on this date unless a date is printed next to the source)
**Question from the owner:** for Film 003 (hand-coded Three.js/Remotion, no AI generation, no paid APIs/tools, Windows laptop RTX 3060 6 GB / 16 GB RAM), what characters should we use — Mixamo, or is there something better, given T6's Mixamo review?
**Read first:** `T6-mixamo-characters-animations.md`; `2026-12-24-reference-study/00-README.md`, `03-zack-picture-motion.md` character notes, `05-synthesis-film003-rebuild-spec.md` §6.2/§6.6; `T5-zack-history-short-skill.md` (MakeHuman/CMU notes).
**Method and limits:** web / GitHub raw / npm registry / HTTP HEAD checks only. **I did not log in, create an account, install anything, download any asset, render anything, or pay anything.** No files other than this report were created or modified. Look judgements are *not* from my own renders: they rest on T6's contact-sheet review, primary project docs, and dated third-party reviews. Where I am judging rather than reporting, it is tagged `[judgement]`; untested claims are tagged `[untested]`.

---

## Verdict

> **Mixamo is no longer the default first choice for Film 003. As of 25 Dec 2026 the best first pick is Microsoft Rocketbox (MIT), consumed as the ready-made three.js GLBs from `ch-bas/rocketbox-threejs` v0.3.0 — for 1–2 silent, face-visible medium beats — plus an implied-human silhouette (same avatar, blacked out) at the landing. Mixamo Remy stays the runner-up and is still the stronger *body-acting / mocap* library: use it if the Rocketbox look test fails, or for one broad reaction beat where hands-on-head hides the static face.**
> Nothing else comes close for this film. No other free option beats these two on the combination of look, correct licence and pipeline cost.

| Question | Answer | Confidence |
|---|---|---|
| Does anything beat Mixamo? | **Yes on rights, time-to-first-frame, facial support and three.js readiness: Rocketbox via `rocketbox-threejs`.** **No on raw mesh polish and breadth/strength of body acting: Mixamo still leads there.** | Medium-High (facts High; look comparison untested by us) |
| Best choice for Film 003 | **Rocketbox `rocketbox-threejs`** (MIT; 115 avatars; GLB + 25 clips incl. `sit_table_idle`, `work_table`, `phone_text`; 52 ARKit shapes + 7 named expressions; no account, no Blender, npm loader) | Medium-High |
| Runner-up | **Mixamo Remy** (free Adobe ID; best mocap acting — `Sitting Disbelief — Hands On Head`, `Agony — Holding The Head`, `Typing`; ~35k tris; but zero blendshapes, FBX→GLB conversion, no raw redistribution) | High |
| Always keep | **Implied human, no asset:** seated silhouette in the lit kitchen window (stage 17) and the existing finger/pen on bill (stage 15) | High |
| What changed since T6 | Rocketbox-threejs did not exist when T6 was written: v0.1.0 (12 Dec) → **v0.3.0 (24 Dec 2026)**, npm package, 25 animation clips, named facial expressions, R3F example. Rocketbox's "10 GB download" became 38–102 MB; "no pipeline" became npm + GLB. Meanwhile MakeHuman's community asset repo/forums went dark (Oct–Nov 2026), Cascadeur's free tier is confirmed non-commercial, SMPL-X is academic-only, Ready Player Me is dead | High |
| Does Mixamo remain useful? | **Yes** — licence clean for a monetised rendered film; body mocap catalogue unmatched for free; a legitimate second test / fallback, not a dead end | High |

**One-line:** Use **Rocketbox (MIT, via rocketbox-threejs) for a half-day look test first** — it is the only free option that gives a three.js-native, redistributable, facially expressive human that can sit at a table or work at a desk today; keep **Mixamo Remy** as the body-acting runner-up; keep the **silhouette/hands "implied human"** at the landing either way.

---

## 1. What changed since T6 (the short list)

| Finding (25 Dec 2026) | Why it matters | Source |
|---|---|---|
| **`ch-bas/rocketbox-threejs` completed phases 1–3**: all 115 Rocketbox avatars as optimised GLB (mid / low / high / full), **25 shared clips per skeleton** in a 1.7 MB pack, a TypeScript loader on npm, a React Three Fiber example, and **`FaceExpression`** with 7 named expressions (neutral, happy, sad, angry, surprised, afraid, disgusted) | Turns Rocketbox from "10 GB FBX research archive, archived repo" into a drop-in three.js character kit — **no login, no Blender, no conversion, MIT, tiny files** | README, CHANGELOG, npm registry, release atom feed; HEAD checks 200 |
| Rocketbox-threejs releases: v0.1.0 **12 Dec 2026** → v0.2.0 (20 Dec, expressions by name, hand props, seating info) → v0.3.0 (**24 Dec 2026**, pause/resume, play-then-next) | Actively maintained right now, 9 releases in 13 days; but young, single-maintainer — vendor/pin it | GitHub releases atom; npm `rocketbox-threejs` 0.3.0 modified 2026-12-24 |
| Microsoft's upstream `microsoft/Microsoft-Rocketbox` is read-only: live page says **"archived by the owner on Oct 2, 2026"** (T6 read Oct 2022); still fully downloadable, pinned by the converter at commit `0943055` | No upstream updates coming; licence is MIT (avatar MIT since Dec 2020); the converter is now the de-facto maintenance layer | GitHub page text; `docs/catalog.md` |
| **MakeHuman / MPFB2** is very much alive: **MPFB 2.0.18 (10 Oct 2026)**, Blender 4.2 LTS+, hair editor fixed through **Blender 5.2**, ARKit **faceunits01** pack (52 shapes, 0.2 MB), expressions library (2.0.16), visemes packs, an official **"Animating characters using Mixamo" tutorial (18 Apr 2026)** — **but** the legacy forum and asset repository were shut down (21 Oct 2026), forums permanently closed (8 Nov 2026), community moved to Discord; one 16 Nov 2026 issue reported the asset hosts returning NXDOMAIN from the reporter's network (the master `assets.json` and static asset-pack site both answered **HTTP 200** from here on 25 Dec 2026) | Still viable for a CC0 custom human + Mixamo auto-rig, but a multi-hour-to-multi-day Blender project with community-infrastructure risk — not a first test | MakeHuman static site news 2026; extensions.blender.org; GitHub issues #467/#472; my HTTP checks |
| **Cascadeur Free is non-commercial and exports only `.casc`**; FBX/DAE export and commercial use require **Indie $19/mo ($8/mo annual)**, commercial only under $100k/yr revenue. Its AutoPosing / Inbetweening / AutoInterpolation / Video Mocap are AI tools (AutoPhysics etc. are not). The 2026 EULA (27 Nov 2026) forbids building commercially on Free then upgrading to export | **Rejected** on both "no paid" and "no AI" grounds | cascadeur.com/plans; cascadeur.com/help/category/285; EULA summary (AI Teller JP, 2026-09-06; gamedevaitools 2026-10-24) |
| **Bandai Namco Research Motion Dataset** (~3,000 BVH) is **CC BY-NC 4.0** (non-commercial) | **Rejected** for a monetised film | GitHub repo LICENSE files |
| **SMPL-X / Meshcapade** body models: academic research licence only; commercial from **€1,500/yr (Micro) / €25,000/yr (SME)** | **Rejected** (paid) | smpl-x.is.tue.mpg.de/modellicense.html; meshcapade.com/assets/body-models |
| **Blender Studio** character library (25 Dec 2026): free CC-BY human rigs are **Einar** (still 14 Dec 2022 / Blender 3.5, 553 MB), **Rain v4** (**12 Nov**, Blender 5.2 LTS, 64.2 MB), Snow, Security Bot, Huginn, Pack Bot; Mikassa is paid (28). No GLB, no mocap packs | Still Blender-only animation rigs — **not** a three.js asset source; unchanged verdict | studio.blender.org/characters |
| **Quaternius** kept shipping CC0: **Universal Animation Library 2** (Jan 2026, 130+ clips, free Standard 42 clips, 17 MB zip; updated to v2.2 on 28 Sep 2026), after UAL 1 (Mar 2025, 120+), UBC (Aug 2025, 6 characters) | Clean CC0 animation/mesh fallback, still toy-like | quaternius.com pack pages; itch.io devlog 2026-06-16 |
| New 2026 options checked and not recommended as primary: **Ara 3D Gen** (MIT code + CC0 MakeHuman data + CMU mocap, repo created 20 Oct 2026, web/CLI generator, "212 animations", Mixamo-named game rig), **Mesh2Motion Update 14** (19 Nov 2026, MIT app + CC0 clips, ~250 human clips, manual skeleton fitting, GLB/FBX, no account), **Broadside2037 CC0 anime VRM avatars** (50 free / 1,754 total per site, Dec 2026, 17 expressions), **Rokoko free packs**, **ActorCore/AccuRIG 2.1.1** | All either anime/toy style, same MakeHuman look, or game-locomotion clip sets — none beats Rocketbox/Mixamo for our 2 beats | see §2–§4 |

---

## 2. Candidate findings (verified live)

### 2.1 Microsoft Rocketbox + `ch-bas/rocketbox-threejs` — **best first choice**

**Upstream (`microsoft/Microsoft-Rocketbox`)**
- URL: https://github.com/microsoft/Microsoft-Rocketbox — archived/read-only (archived date shown on page: **2 Oct 2026**); README still fully available; pinned by the converter at commit `0943055`.
- Licence: **MIT** — repo README: "The library of avatars is now released under MIT License" (Nov/Dec 2020); `LICENSE-ROCKETBOX.md` in the converter: "MIT License, Copyright (c) 2020 Microsoft"; every `.glb` carries `asset.copyright = "Copyright (c) 2020 Microsoft. Microsoft Rocketbox, MIT License"`. Animations are MIT per T6 and the converter's README (`LICENSE-ROCKETBOX.md` / CREDITS in each zip). **Redistributable with the notice** (unlike Mixamo).
- Contents (converter's measured catalogue of the pinned commit): **115 avatars** = 40 adults (19 F / 21 M), 4 children, 71 professions (business 11, fire 10, construction 9, medical 8, military 8, police 8, sports 6, pilot 5, security 2, chef/delivery/gardener/wood 1 each); 41 F / 74 M. Sources: 230 FBX (290 MB) + 986 uncompressed TGA (**9.91 GB**) + previews; animations **471 FBX files, 1,395 MB** across `static` (326), `xy` (71), `xyz` (74) — Microsoft's README says "417 animations" (unique clips; variants/female/male account for the difference).
- Rig: 3ds Max Biped, **80 bones**, same names/order across avatars (28 face bones incl. eyes, jaw, lips, brows); A-pose, metres, feet y=0, facing +Z after conversion. Exceptions: `Female_Adult_16` 53 bones (burqa, no face bones), `Police_Female_01` and `Police_Male_02` 64 bones (no mouth/cheek bones); 4 women built on the male skeleton.
- Face: **175 shape keys upstream** (15 visemes, 52 ARKit, 48 FACS, 42 SRanipal, 17 Headbox extras, 1 no-op) — same names on every avatar, **even the three rigs without face bones**. Upstream README updates: facial blendshapes 2/2022, ARKit-compatible 6/2022, Headbox 3/2022. This is the feature Mixamo lacks.
- Look: 4,344–15,517 triangles (median 8,146) — vs Remy's ≈35.2k; textures 2048 px upstream. Independent 2026 review (Javier Ledesma, 21 Nov 2026): "highly professional… efficient polygons… fully rigged with well weighted skeletons", 174 blendshapes, MIT "fine for a commercial product", cons: unmaintained, "two skeleton names" to handle in Blender, "a look that's more than a decade old". T6's read: older look than Mixamo. **[judgement] Base mesh/material polish is probably slightly below Remy; whether that still holds in motion with an animated face is exactly what the look test must decide.**

**Converter (`ch-bas/rocketbox-threejs`)**
- URL: https://github.com/ch-bas/rocketbox-threejs · live demo https://ch-bas.github.io/rocketbox-threejs/ · npm `rocketbox-threejs@0.3.0` (MIT, published 12 Dec 2026, last modified 24 Dec 2026, unpacked 372 KB, **peer `three >= 0.160.0`**, Node ≥ 22.12) · three.js forum thread 13 Dec 2026.
- Pipeline/toolchain used by the author: Blender 5.3.1, Node 24, glTF-Transform 4.5.1, meshoptimizer 1.3.0, three r187 (R3F example pins R3F 9.8.2 / React 19.3.1 / three 0.187.0). **Our repo has three 0.178.0, React 19.2.3, R3F 9.2.0, Node 22.23.2, and `three/examples/jsm/libs/meshopt_decoder.module.js` present** → inside the peer range but the exact combination is untested.
- Output: `.glb` with `EXT_meshopt_compression`, `EXT_texture_webp`, `KHR_mesh_quantization` (needs `MeshoptDecoder` + WebP, both fine in Chrome/three r178).
- Levels (all 115 avatars converted, 0 failures):

| Level | Textures | Mesh | Face shapes | Per avatar | Zip |
|---|---|---|---|---:|---:|
| `low` | 512 px | simplified 50–75 % tris (2.2k–10.9k) | 67 (ARKit + visemes) | 0.16–0.96 MB | 38.0 MB |
| `mid` (default) | 1024 px | full 4,344–15,517 tris | 67 | 0.37–2.15 MB | **102.4 MiB** (HEAD 200, v0.1.0 URL) |
| `high` | 2048 px | full | 67 | 1.16–7.24 MB | 331.3 MB |
| `full` | 1024 px | full | **175** | 0.47–2.79 MB | 117.6 MB |

  Plus `rocketbox-threejs-animations.zip` **1.7 MiB** (HEAD 200; 1.32 MB female + 1.46 MB male clip GLBs + index.json) and `thumbs.zip` 0.5 MB (256×144 WebP thumbnails, posed, for cast selection). Zips are on the releases page (v0.1.0 URLs verified 200 today; use the latest release's assets — v0.2.0 rebuilt the clip files and four avatars).
- **25 shared clips** (same names on both skeletons; 30 fps, body rotation keys + pelvis translation, loop seams closed, face bones only when they move, root-motion/loop/speed metadata in `clip.userData`/`index.json`):

| Category | Clips (female / male duration in s where given) |
|---|---|
| idle | `idle` (15.5 / 11.7), `idle_breathe` (2.7 / 2.7), `idle_look_around` (4.5 / 4.6), `yawn` (6.5 / 9.2) |
| walk | `walk`, `stroll`, `walk_start`, `walk_stop`, `turn_left_90`, `turn_right_90` |
| **sit** | `sit_down_chair`, `sit_chair_idle` (33.2 / 36.1), `stand_up_chair`, `sit_down_table` (5.0 / 4.2), **`sit_table_idle` (26.2 / 45.7)**, `stand_up_table` |
| gesture | `talk` (27.3 / 35.6), `listen` (21.4 / 32.5), `wave` |
| **action** | `phone_talk`, `phone_text` (20.5 / 34.5), `drink` (11.9 / 35.0), `newspaper`, `knock_door`, **`work_table` (28.3 / 11.3)** |

- **Face API:** default files carry 52 ARKit shapes (`AK_…`) + 15 visemes (`AA_VI_…`); loader exposes `setMorph(name, weight)`, `resetMorphs()`. **`FaceExpression.set(name, { fade, weight })`** fades between **neutral, happy, sad, angry, surprised, afraid, disgusted**; each expression is 5–12 ARKit shapes with weights tuned by side-by-side renders on a woman, a man and a child at 256 px, "kept at `low`". Blinks and eye gaze are separate (never touched by expressions; a blink in the R3F example is driven manually via shapes). Author's caveat: **single shapes are subtle — "a smile alone barely shows at a normal viewing size"**; expressions combine several shapes to read. Motion clips do **not** drive visemes (only jaw/eye bones for talk clips). No lip-sync needed for Film 003.
- **Verified quality notes from the author's own phase reports:** 25 clips play on all 115 bodies (male/female sets are separate takes but cross-play); no twisted limbs/fingers; feet within ±13 mm; seated female clips sink toes ~1 cm (source data); sitting clips need a seat placed 0.45 m behind (root-motion xyz clip lowers/moves the hips back; or in-place variant); turns end rotated 90°; crossfading root-motion clips blends pelvis height; children play the adult set scaled; hair-shell/BLEND hair sorting left as-is. Demo/CI screenshots rendered on Apple M3 Pro (ANGLE Metal) — **no Windows/RTX numbers published**.
- **Licence verdict:** MIT code + MIT avatars/animations → safe for monetised YouTube, safe to modify and recolour, **safe to commit the chosen GLBs inside the project repo** with the MIT notice/CREDITS (keep `LICENSE-ROCKETBOX.md`). No account, no "no-AI-training" clause like Adobe's (we still won't train on them). No attribution required beyond preserving the copyright/licence text in distributions containing the files.
- **Verdict:** the only candidate that gives an animated, facially expressive, sit-at-a-table / work-at-a-desk human **in three.js today with zero conversion, zero login, zero payment and a redistributable licence**. Weaknesses: dated base mesh, subtle expressions, young single-maintainer tooling, no broad "shock/despair" body clip in the converted 25 (those exist only upstream in the 417/471 FBX if one ever installs Blender).

### 2.2 Mixamo (baseline — T6's findings stand)

- Live check today: `https://www.mixamo.com/` → **HTTP 200**; no sign of a 2026 refresh. Catalogue, licence, pitfalls: see T6 (114 characters, 97 on the 65-joint rig, ≈2,317 clips, 30 fps FBX, no blendshapes/visemes, 2014–15 look, outages, free Adobe ID, logged-in download only, **no raw redistribution, no AI/ML use**).
- Strengths for Film 003's beats: **body-acting clip depth** — `Sitting Disbelief — Sitting Disbelief With Hands On Head` (159 f, 5.3 s), `Agony — Agony Holding The Head` (112 f, 3.7 s), `Defeated — Showing Frustration After A Loss` (203 f), `Typing — Sitting At A Computer And Typing` (495 f, 16.5 s), `Sitting Idle — Sitting In Chair Hands Resting On Thighs` (193 f, 6.4 s), `Sitting Angry`, `Writing — Male Writing While Seated`, `Texting While Standing`; Remy ≈35.2k tris.
- Weakness unchanged: **static face**; any face-visible medium shot of 2 s is carried only by body pose + snap zoom + in-world graphics. The best Mixamo beat is one **where the pose hides the face** (hands on head, back-of-head, over-the-shoulder, typing from behind).
- Cost to first frame: owner login → FBX downloads → Blender headless (≈1 GB install, disk was ~10 GB free) or `fbx2gltf`+merge → material fix (alpha BLEND, gloss) → look-dev. T6 time-boxed this at one day and **did not execute it**; still untested.
- **Verdict:** runner-up; still the best free body-mocap library; use for Beat B-style broad reactions or if Rocketbox's look fails.

### 2.3 MakeHuman / MPFB2 / CharMorph / Ara 3D Gen / MB-Lab

| Project | Status 25 Dec 2026 | Licence | Facial / animation | Verdict |
|---|---|---|---|---|
| **MPFB 2 (MakeHuman for Blender)** | **2.0.18, 10 Oct 2026**; extension 43.8 MB, ~234k downloads (≈half a million across the 2.x line per 19 Dec news, "8th most downloaded extension"); compatibility "**Blender 4.2 LTS and newer**"; 5.2 fixes shipped (hair editor, EEVEE). Legacy forum + asset repo down since 21 Oct 2026, forums permanently closed 8 Nov, Discord only; asset files still online via `assets.json` (HTTP 200 here today) and static **Asset Packs** (unaffected; active in 2026: Hair editor 24 Oct, poses packs, jewelry, suits) | **GPL add-on; CC0 core assets** (clothes/hair/skins/rigs/poses/expressions); some CC-BY materials (eye materials 03) | **2.0.15** visemes01 (22, Microsoft) + visemes02 (15, Meta) + **faceunits01 (52 ARKit)** shape-key packs; **2.0.16** MakeExpression composer + Expressions library (JSON weights, mixable); **2.0.18** asymmetry targets; tutorial **"Animating characters using Mixamo" (18 Apr 2026)** = MPFB character → Mixamo auto-rig → Mixamo clips. Open issue #472 (27 Nov 2026, Blender 5.0 on Win10): old MakeHuman pose-based expressions do not load — only the new ARKit shape-key expressions do | **Not a first test.** Look is PS3-era/cartoon-realistic (T5 read of `code3d` contact sheet: "stylised/cartoon-realistic… flat/soft faces, simple hair… not photoreal"). Needs Blender + addon + system packs + faceunits01 + auto-rig + glTF export: **multi-hour-to-days**, outside the "Three.js/Remotion/Python" default stack. Only worth it if we specifically need a bespoke older/younger homeowner the libraries lack |
| **CharMorph** | MB-Lab's successor (MB-Lab archived Jul 2024, no longer works past 4.2 reliably); **Blender 5.2 LTS dev release 1 Dec 2026**; GPL-3.0; Rigify with full face rig; asset download split in 5.2; smaller community than MPFB | GPL add-on; models from ManuelbastioniLAB/MB-Lab lineage (check per-model) | Same PS3-era family look as MB-Lab; no ready GLB | Not recommended over MPFB; more setup, same look ceiling |
| **Ara 3D Gen (`TuriaArt/3d-gen-TU`, ara3dgen.com)** | **New 2026**: repo created 20 Oct 2026, 34 commits; browser + Node CLI (MIT), built on **CC0 MakeHuman data** (935 morphs, 219 sliders, 20 photo skins, ~5k–120k tris), 19–32 presets, MakeHuman clothes/hair, auto game rig **with Mixamo bone names** (optional face bones), **CMU mocap** animations ("48" in README vs "212 animations" on site), exports GLB/FBX/OBJ; parametric, not ML | MIT code, CC0 character data, CMU clips (commercial OK, no resale as data) | Same MakeHuman face ceiling; face bones optional, no evidence of ARKit expression export quality | Interesting CC0 automation of the MakeHuman path; **not verified by us**; same look ceiling as MPFB. Watch only |
| **MB-Lab** | Archived Jul 2024; last 1.8.1 requires Blender 4.0+, never tested on 4.2+ | GPL | Forks/rewrites exist | Dead |

### 2.4 Blender Studio characters

- https://studio.blender.org/characters — free human rigs: **Einar** (Charge; CC-BY 4.0; 14 Dec 2022; Blender 3.5+; 553.0 MB; credit "Einar Rig (CC-BY) Blender Foundation | studio.blender.org"; Oct 2026 comments still report a missing `ACT-Mouth_Corner` bone in lip drivers), **Rain v4** (**12 Nov**, Blender 5.2 LTS, 64.2 MB, CC-BY, credit "Rain Rig (CC) Blender Foundation | studio.blender.org"), **Snow**; Security Bot, Huginn, Pack Bot also free (non-human); Mikassa is paid (28).
- Rigs are **CloudRig bone-based film/animation rigs** (shape-key correctives + bone face rig, drivers, UI scripts, library-override workflow) — no game rig, **no GLB, no mocap packs**. Exporting to three.js means: install Blender 5.x, animate by hand or retarget mocap, bake, strip control bones/drivers, glTF-export, re-author materials in three — days of Blender work, outside the hand-coded stack, and the result is still not the Zack doll look. **Reject for Film 003.**

### 2.5 Other character / avatar sources

| Source | Facts 25 Dec 2026 | Licence | Format / rig / face | Verdict for Film 003 |
|---|---|---|---|---|
| **Quaternius** | Universal Base Characters (Aug 2025; 6 models Superhero/Regular/Teen M+F, 20 hairstyles, ~13k tris); UAL 1 (Mar 2025, 120+ clips; free Standard 45 per 80.lv) and **UAL 2 (Jan 2026, 130+ clips, free Standard 42, 17 MB; v2.2 28 Sep 2026)** — combat/parkour/farming/zombie, new idles, 8-dir walk; compatible with Mixamo rigs | **CC0** | FBX/GLB/Blend; humanoid universal rig; stylised low-poly, no usable facial blendshapes | Clean licence fallback for a *stylised* film or tinted background crowd; look is toy-like, further from Zack than either Rocketbox or Mixamo |
| **Polygonal Mind "100 Avatars" R1/R2** | 167 rigged low-poly humanoids (73+94), Mixamo-compatible, FBX/glTF per a Sep 2026 guide citing them | CC0 (per guide; **not primary-verified**) | Low-poly stylised, no facial animation noted | Crowd/tint fallback only |
| **VRoid / VRM** | VRoid Studio free; sample models `AvatarSample_A–Z` usable commercially, **not CC0**, no credit needed; VRM Public Licence 1.0 per-model flags. **Broadside2037**: 50 free anime characters **CC0** (14 Dec 2026; 67 bones, **17 expression blend shapes**, VRM 0.x/GLB/FBX, 9.1k–13.9k tris, no animations; 1,754 CC0 anime avatars on site 16 Dec 2026) | VRM PL / CC0 subsets | Anime style, VRM humanoid rig; retargeting Mixamo clips to VRM possible but not turnkey; heavy anime proportion mismatch with Zack's live-action-ish doll humans | Wrong style for the power-bill homeowner; a CC0 anime crowd is not what the film needs |
| **Renderpeople free** | Free "Rigged People" FBX/UE4/Unity/Max/C4D/Maya downloads, **no registration**; 10–15k polys, 8K maps, skinned skeleton + facial rig; free commercial use; FAQ/T&C allow rendered commercial output, forbid making the 3D data available to third parties as single files | Free commercial-use licence (not open source, no redistribution) | Photoreal scans of real people; no animations for the free rigged set (separate free animated samples); FBX + heavy textures | Photoreal uncanny next to Zack's smooth doll style; heavy textures (8K), retargeting needed; **reject** |
| **SMPL-X / STAR / Meshcapade** | Academic research licence; commercial via Meshcapade: **€1,500/yr Micro, €25,000/yr SME**; 30-day trial not commercial | Non-commercial only unless paid | Parametric body+hands+face, research tooling | **Reject** (paid) |
| **Ready Player Me** | Service + creator + API shut down **31 Jan 2026** (per T6; forum announcement 19 Dec 2025); legacy GLBs non-commercial for website avatars | CC BY-NC-SA 4.0 (legacy) | Full-body GLB + ARKit blendshapes | **Dead.** No free drop-in replacement emerged; the 2026 "replacements" are paid (Meshcapade, Avatar SDK), anime VRM (VRoid/Broadside) or parametric CC0 (MPFB/Ara) |
| **ActorCore / AccuRIG (Reallusion)** | **AccuRIG 2.1.1 (29 Sep 2026)**, free Windows auto-rigger, FBX/USD export, free for personal & commercial use per FAQ, requires account login, no weight editing; ActorCore store: **33 free motions**, 3 free characters (Toon Goon, Party-M/F), "up to 10 free daily downloads" + paid packs; Content EULA updated **1 Nov 2026** | Free tool OK; content under Reallusion EULA (account; per-item terms) | High-quality realistic mocap retarget presets; FBX/BVH; paid characters are the good ones | Not better than Mixamo for free; an optional specialist tool if we ever need to auto-rig a CC0 mesh without Mixamo |
| **Human Generator (Blender add-on)** | Paid add-on (not checked in depth) | Paid | — | Out of scope |

### 2.6 Animation libraries beyond Mixamo

| Source | Facts | Licence | Fit for Film 003 |
|---|---|---|---|
| **Rocketbox upstream 417/471 clips** | MIT; `static` 326 (1,101 MB), `xy` 71, `xyz` 74; categories idle 74, sit 70, interaction 58, listen 42, talk 36, gesture 31 (wave/cheer/clap/**shrug/laugh**), dance 9, crouch 6, locomotion etc. Only 25 converted to GLB | **MIT** | The converted 25 cover our beats; anything more (e.g. upstream shrug/laugh/sit variants) needs a Blender conversion pass — optional later |
| **Rokoko free packs** | 263-asset pack + themed packs (fight, sports, dance, magic, walk/run cycles, club, **10 everyday idles**); FBX 30 fps on **Mixamo, UE4/UE5 and Human IK skeletons**, fingers; download behind a sign-up modal | Site: "including for commercial use"; **ToU effective 16 Jul 2026 §5.1**: licence to Rokoko/Motion Library assets "limited to the period in which you have an Account" — read before relying on it | Drop-in *supplement* for Mixamo-rigged characters (idles/walk), not needed for our 2 beats, no reaction clips |
| **CMU Motion Capture Database** | ~2,605 recordings; ASF/AMC + community BVH/FBX conversions; fingers/thumb not captured; already used in `zack-history-short` | "free for all uses… may include in commercially-sold products, but may not resell this data directly, even in converted form" | Raw academic motion; needs cleanup + retarget; motion only. Useful only in a DIY MPFB path |
| **ActorCore free motions** | 33 free items (e.g. `Sit Talk`, `Stand Talk`, `Female Idle-2`, `Stand to Sit`, `Walk Think`); account; FBX/BVH | Reallusion Content EULA | Not compelling vs Mixamo; retargeting needed for Rocketbox |
| **Quaternius UAL 1/2, Mesh2Motion, Cinevva library, ActionForge, Moveset Free (55 procedural clips, Dec 2026)** | CC0 clip libraries, 100–260 clips each, mostly locomotion/combat/emotes/farming; Mixamo-compatible import or universal rigs | CC0 / MIT+CC0 | Good licence-clean animation ecosystem if we ever drop Mixamo; weak on nuanced "reading a bill at a kitchen table" acting |
| **Cascadeur** | See §1 — Free non-commercial `.casc`-only; Indie $19/mo for FBX; AI tools built in | Paid for commercial | **Reject** |
| **Bandai Namco Research Motion Dataset** | ~3,000 BVH, style-varied walking/dance | **CC BY-NC 4.0** | **Reject** (non-commercial) |

---

## 3. What beats does the 05 spec actually want? (practical read)

Script timings from `05` §4: s1 0.0–3.6 ("Your power bill is rising, and AI is part of why."), s2 3.6–6.9, s7 26.1–31.2 ("PJM's independent monitor estimates data centers added twenty-nine point four billion dollars to capacity costs."), s9 35.5–37.5, s10 37.5–44.9. Voice is **narrator-only**, no lip-sync, no speaking characters — so the face-blendshape gap only matters for *silent expression*, never for visemes.

| Beat | Spec slot (today) | What the picture needs | Screen time | Best asset route |
|---|---|---|---|---|
| **A. Homeowner reads the bill** (hook) | Stage 2, 2.2–4.2 s (kitchen counter + analog meter today) | A waist-up/knees-up 3/4 medium of an adult at the kitchen table, bill in foreground, lamp key + cool window rim; quiet worry → flash of surprise at the red-line/number pop. Motion is small, so **the face must be alive** | **2.0 s** (overlaps s1 tail 2.2–3.6, pause, s2 start 3.6–4.2) | **Rocketbox** (`Adults` male/female picked from thumbnails for a middle-aged homeowner; `sit_table_idle`; `FaceExpression` neutral→`surprised`/`sad`/`afraid` + blinks). Keep stage 1 bill macro untouched as frame 0; move the meter idea to IR3 (stage 7's home-meter inset) or keep the meter glass out-of-focus beside the bill. Mixamo alternative (`Sitting Idle`) reads as a static-faced mannequin at this size — weaker |
| **B. Analyst at the monitor desk** (the estimate lands) | Stage 11, 25.6–28.4 s (today explicitly "no person") | Seated analyst at the desk, 3/4 rear/side, monitor glow on cheek/glasses, hands working; at IR6 (~27.0 s push into the "ESTIMATE" panel) the reaction: stop, lean, brows up / mouth open; big UI must stay legible | **2.8 s** (character visible 2.0–2.8 s if IR6 pushes past them) | **Rocketbox** `Business_Male_0x`/`Business_Female_0x` + `work_table` (male 11.3 s / female 28.3 s) + `surprised`/`angry` fade. **Or Mixamo Remy**: `Typing` → `Sitting Disbelief — Hands On Head` (face covered by hands = hidden static face; strongest broad "Zack" pose). Optional beat — drop it if it hides the UI or the expression reads too subtle |
| **C. Landing: someone is home** | Stages 15–17, 35.5–44.9 s (bill macro + finger/pen; kitchen close; pull-back wide to lit kitchen window) | The bill stays the hero; the lit kitchen window in stage 17 shows a **seated silhouette** at the table; stage 15's circling finger stays (already allowed: hand/forearm ≤5 % frame) | 3.1 s silhouette (no face) | **Implied human, no new asset**: blacked-out Rocketbox homeowner in `sit_table_idle` behind the window (or simple cutout); already within the spec's "silhouette ≤5 % frame". Costs ~0 |

**Rejected beat shapes:** no close-up face acting (head > ~35 % of frame), no speaking, no crowd, no third character, and **no person in the data hall / substation / cutaway / map / auction / law / construction stages** — those are the film's hard-surface strength and only 2.1–2.8 s each. Whatever is added must keep 17 stages, 25 named composition changes, 0–1 hard cut, captions timing and the 44.9 s budget. Adding people at frame 0 or in stages 2/11 changes the 05 §10 acceptance item ("no-character technical variant") and the §6.2 line "No characters/faces" → **owner/producer sign-off is a prerequisite** (same gate T6 flagged).

**"Implied human" vs real character, per beat:**
- Beat C (silhouette) → implied human wins outright (zero risk, zero licence, zero look-dev; a real face at 3 s from the end would pull focus from the bill).
- Beat A (quiet worry at a table) → a **face that can blink and change expression** is the whole beat; Rocketbox is the only free zero-install way to get it. A silhouette here would just be a dark figure at a kitchen table — weaker than the current bill macro.
- Beat B (estimate reaction) → body can do the work (hands to head) → Mixamo is at its best here if face is hidden; Rocketbox is adequate if face stays visible.

**Realism per hour `[judgement]`:** implied-human silhouette/hand (2–4 h, low ceiling, zero risk) > Rocketbox look test (≈half a day to first rendered frames, medium ceiling) > Mixamo look test (≥1 day before first frame, medium ceiling for body, low for face) > MPFB custom human (≥1–2 days, PS3 ceiling) > Blender Studio (days, wrong pipeline).

---

## 4. Decision matrix

Scores 1–5 (5 best). Weights sum to 1.00. Q = look/acting vs a 2026 Zack medium silent beat; L = licence/rights hygiene (monetised YouTube + repo); C = cost (no paid tools); S = setup effort to a usable GLB in three.js (5 = trivial); P = pipeline fit (three/Remotion/R3F, deterministic, no extra desktop tools); A = animation richness for *our* beats; F = facial support; R = risk / bus factor / longevity (5 = low risk). **All scores are reviewer judgement on the facts above**, not measurements. Rows are ordered by recommendation rank (see below), not by score. Disqualified options are listed below the table.

| Option | Q | L | C | S | P | A | F | R | **Weighted** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **1. Rocketbox via `rocketbox-threejs` (v0.3.0)** | 3.0 | 5.0 | 5.0 | 5.0 | 5.0 | 3.0 | 5.0 | 3.5 | **4.20** |
| 2. Mixamo Remy/Michelle (T6 baseline) | 3.0 | 4.0 | 5.0 | 2.5 | 4.0 | 5.0 | 1.0 | 3.0 | **3.35** |
| 3. MPFB2 (+ Mixamo auto-rig & clips) | 2.5 | 4.5 | 5.0 | 1.5 | 3.0 | 4.0 | 4.5 | 1.5 | **3.11** |
| 4. Quaternius UBC + UAL/UAL2 (CC0) | 1.5 | 5.0 | 5.0 | 4.0 | 4.5 | 2.5 | 1.0 | 4.5 | **3.26** |
| 5. ActorCore / AccuRIG (free tier) | 3.0 | 3.0 | 3.5 | 2.5 | 2.5 | 2.5 | 2.5 | 3.0 | **2.76** |
| 6. VRM anime (VRoid sample / Broadside CC0) | 1.0 | 4.0 | 5.0 | 3.0 | 3.0 | 1.5 | 3.5 | 3.5 | **2.70** |
| 7. Renderpeople free scans | 2.0 | 3.5 | 5.0 | 2.0 | 3.0 | 1.0 | 3.0 | 3.5 | **2.60** |
| 8. Blender Studio Einar / Rain (CC-BY) | 3.0 | 4.0 | 5.0 | 1.0 | 1.5 | 1.0 | 3.5 | 2.0 | **2.44** |
| *Baseline:* Implied human only (no asset) | 2.0 | 5.0 | 5.0 | 5.0 | 5.0 | 4.0 | 1.0 | 5.0 | **3.82** |
| **Disqualified:** Cascadeur (free non-commercial, `.casc` only, AI tools; Indie $19/mo) · Bandai Namco mocap (CC BY-NC) · SMPL-X/Meshcapade (academic only; €1,500+/yr commercial) · Ready Player Me (shut 31 Jan 2026) · Sketchfab "CC0" Mixamo re-uploads (licence laundering) · paid Reallusion Character Creator / iClone / Human Generator | — | — | — | — | — | — | — | — | **DQ** |

*Sanity check on the weights:* if "facial support" drops to 0.05 and "animation richness" rises to 0.17, Rocketbox 4.09 vs Mixamo 3.55 — order unchanged. If "quality vs Zack" is given 0.35 and setup/pipeline shrink, they converge (≈3.8 each): **the decision is robust unless Rocketbox's look test fails outright.**

**Why implied-human-only scores 3.82 yet is not #1:** it is the cheapest, safest thing to do, and it should be kept for the landing regardless — but it does not close the format gap (24/25 2026 references contain humans), so it is the **floor/fallback**, not the answer to "which characters".

### Ranked recommendation for Film 003

1. **Rocketbox via `rocketbox-threejs@0.3.0` — primary; run its half-day look test first.** MIT, no login, 38–102 MB zips + 1.7 MB clips, 1–2 avatar GLBs of ~1 MB, npm loader, 52 ARKit shapes + 7 expressions, `sit_table_idle` / `work_table` / `phone_text` / `idle_look_around` / `phone_talk`, hand-prop attachment, R3F example, peer `three >= 0.160`. **Does it beat Mixamo?** On rights, setup, facial support, and three.js fit — clearly. On raw mesh polish and body-acting range — not claimed; test it against the reference and against Remy.
2. **Mixamo Remy — runner-up / specialist.** Best free body mocap; licence clean for the rendered film but **do not commit raw FBX/GLB**; FBX→GLB conversion needs Blender (or `fbx2gltf`), which is not installed. Use it (a) if Rocketbox fails the look test, or (b) as an optional Beat B specialist where the "hands on head" pose hides the missing face, or (c) if the owner wants the biggest reaction pose.
3. **Implied human (silhouette + hands) — always, for the landing**; goes into stage 17/15 whether or not any asset passes.
4. **MPFB2 (+ Mixamo auto-rig) — only on a specific need** (e.g. the owner wants a bespoke older woman/man and is willing to spend 1–2 days in Blender, with MakeHuman's PS3-era look as the accepted ceiling; mind the community asset-host situation).
5. **Quaternius / VRM anime — only if the film ever goes deliberately stylised** or needs a tinted distant crowd; do not mix them with Rocketbox/Mixamo in the same frame.
6. **Rejected:** Blender Studio (wrong pipeline, no GLB/mocap, CC-BY credit), Renderpeople (photoreal/unheavy), Cascadeur, Bandai Namco, SMPL-X, Ready Player Me, ActorCore/AccuRIG (not better than free Mixamo), all Sketchfab "CC0" Mixamo mirrors.

**Honest answer to "does anything beat Mixamo?"** — **Not at being Mixamo** (the free body-mocap catalogue). **Yes at being a Film-003-ready character:** Rocketbox-threejs is a clearly better fit for 2 silent medium beats with a live face, and it is the one alternative I would put ahead of Mixamo today. If the Rocketbox look test reads "old VR avatar" on our screen, then Mixamo Remy (Beat B, hands-on-head) and the implied-human no-character variant are the honest fallbacks — and the fallback is not a failure.

---

## 5. Concrete test plan (half-day Rocketbox first; Mixamo only on fallback)

**Pre-conditions / owner sign-off (15 min):** accept adding 1–2 silent medium beats (≈4.8–7.9 s of 44.9 s, 11–18 %, mostly supporting) → updates 05 §10 item 5 and the §6.2 "No characters/faces" line; confirm repo visibility (Rocketbox GLBs may be committed with MIT notice; Mixamo raw files never); log licences + dates in the project record. **No Blender needed for Phase R.**

### Phase R — Rocketbox look test (target: first rendered frames in ≤4 h, go/no-go in 6–8 h)

**R1. Download (15 min).** From the latest `ch-bas/rocketbox-threejs` release (v0.3.0; v0.1.0 asset URLs HEAD-checked 200 today):
- `rocketbox-threejs-mid.zip` (102.4 MiB) + `rocketbox-threejs-animations.zip` (1.7 MiB) + `rocketbox-threejs-thumbs.zip` (0.5 MB). Optional later: `high.zip` (331.3 MB) or single `high` GLB if `mid` looks soft on the hero face.
- Unzip into a local, git-ignored working folder (e.g. `power-bill/_licensed/rocketbox/`). Keep `LICENSE-ROCKETBOX.md`, `CREDITS.md`, `index.json`. Copy only the chosen `<Name>.mid.glb` (0.37–2.15 MB each) + the split animation GLB (`rocketbox-anims-male.glb` 1.46 MB / female 1.32 MB) into the Remotion static folder if the test passes (MIT allows this; add the licence text).

**R2. Cast (20 min).** Browse `thumbs.zip` or the live gallery (filters for age/gender/profession) and pick:
- **Homeowner (Beat A, C):** a middle-aged-looking adult from the `Adults` set in casual clothes (e.g. one of `Male_Adult_01…21` / `Female_Adult_01…17`); avoid `Female_Adult_16` (burqa) and, for hero shots, `Police_Female_01`/`Police_Male_02` (no mouth/cheek face bones). Record the id + chosen gender clip set (male/female).
- **Analyst (Beat B, optional):** `Business_Male_0x` or `Business_Female_0x`.
- Print the 115-avatar list; the owner chooses the faces — I could not view them.

**R3. Integrate (1–2 h).** `npm install rocketbox-threejs@0.3.0` (keep `three@0.178.0`; peer range ≥0.160; do **not** upgrade three or R3F for this — dedupe `three` if Vite complains). Register `MeshoptDecoder` with `GLTFLoader`/`useGLTF` (file present at `node_modules/three/examples/jsm/libs/meshopt_decoder.module.js`). Build a small `RocketboxStage.tsx` modelled on `AssetStage.tsx`:
- Load once, clone per instance (own bones/face weights, shared geometry/textures — `template.clone()`); `frustumCulled = false` on skinned meshes; dispose in the effect cleanup.
- **Frame-pure clock:** Remotion's `<ThreeCanvas>` renders with `frameloop="never"`; do not rely on wall-clock `useFrame` deltas. Drive the loaded clip with `mixer.setTime(t)` per Remotion frame (or pause the animator and seek), and apply expression weights for the exact frame (call `FaceExpression.set(..., {fade:0})` at the interpolated weights, or `update(1/30)` once per frame). **The loader's `AvatarAnimator` is documented for playback/pause/crossfade; deterministic seek was not verified — if it cannot be seeked, bypass it and use `THREE.AnimationMixer` directly on the returned skeleton (clips bind by bone name, `Bip01_*`).**
- Log `gltf.animations.map(a => a.name + ' ' + a.duration)` and confirm clip names (`sit_table_idle`, `work_table`, …).

**R4. Shots to render (1080×1920, 30 fps, 2–3 s each, `remotion render --gl=angle`):**
- **Shot A — Homeowner, `sit_table_idle` (male 45.7 s / female 26.2 s loop):** start at an arbitrary loop time (e.g. t=4.0 s); seated at a simple table, bill prop + mug + lamp in foreground, warm key + cool window rim, 40–50 mm, knees-up/waist-up 3/4. Expression: `neutral` at frame 0 → fade to `surprised` (or `afraid`/`sad` if surprise reads cartoonish) over 0.15 s at +0.8 s; blinks at +0.3 s and +1.6 s via ARKit eye-blink shapes; optional micro push-in (1.0→1.06). Captions at 77.5–78.4 % H over the chest. Try `high` textures for this shot.
- **Shot B — Analyst, `work_table` (male 11.3 s / female 28.3 s):** 3/4 rear/side at desk, monitor with the "Monitoring Analytics — ESTIMATE" UI positioned so IR6's push keeps it legible; expression `neutral` → `surprised` (alt `angry`/`sad`) over 0.15 s at +1.4 s (IR6 time); small camera push synced.
- **Shot C — Landing silhouette:** same homeowner, `sit_table_idle`, dark material / unlit black with warm window backlight; place behind the stage 17 window frame, ~15–25 % of window area; no expression needed; verify it reads as a person, not a blob, at 144×256.
- Material/look-dev (reuse T6 §3.4): the loader already fixes colour tinting, hair shine, body/head transparency and rough-from-specular; if still plastic, swap to `MeshPhysicalMaterial` (metalness 0, skin roughness 0.45–0.6, spec 0.35–0.5; cloth 0.65–0.85), recolour a shirt to a saturated identity colour, one shadow-casting light max, existing post stack, captions.

**R5. Pass / fail criteria (all judged on the rendered 1080×1920 frames, phone-scale side-by-side with `l6wc3_g3phc`, `2n5x7gSqNYE`, `zHEC3ojOCA0`, plus `KpxhAYKfZFE` as the no-character variant):**
1. **Read test:** A + P (+ H quick look) answer **yes** to "would I accept this as a silent supporting shot in a 2026 Zack-format Short?", not "this looks like a 2010s VR avatar / game NPC".
2. **Living face:** at 480×854 the expression change is visible without reading the caption (brows/eyes/mouth change readable), blinks are visible, eyes do not look painted on. **If the `surprised`/`sad` weight table reads too subtle on the chosen face** (the author warns single shapes are subtle at 256 px face size), the team may hand-tune ARKit weights (documented shapes) — if still invisible at two tries, **Beat A fails** and falls back to implied-human or Mixamo.
3. **No artefacts at medium framing:** no BLEND hair-sorting pops, no alpha slabs, no obvious toe sinking (seated female −1 cm; frame feet or crop), no hand/prop intersections (bill stays a foreground prop, not "held" unless attached via `attachToHand`), chair/seat alignment right (`sit_table_idle` is a seated loop; use `sit_down_table` only if the sit-down is on screen).
4. **Determinism:** re-render the same frame twice (and scrub away and back) → identical pose/expression; clip switches land on expected frames.
5. **Performance budget:** ≤ 2.0 s/frame hard, ≤ 1.5 s/frame average at 1080×1920 with final post; RAM ≤ 12 GB; VRAM ≤ 5.5 GB; one shadow-casting light max. (Expected negligible on RTX 3060 — 8k–15k tris, 80 bones, 1–2 avatars — but unmeasured.)
6. **Plan integrity:** 17 stages, 25 named changes, 0–1 hard cut, caption timing, 44.9 s and per-stage lighting bands unchanged; stage 2's meter function preserved (IR3 inset or out-of-focus meter).
7. **Licence hygiene:** MIT notice + CREDITS shipped with any committed GLB; no Mixamo raw files in repo/public/release if Mixamo used.

**R6. Decision (end of day):**
- **Pass** → lock Rocketbox: commit chosen avatars + licence, rewrite stages 2 (Beat A) and optionally 11 (Beat B) and 17 (silhouette), keep 05 for everything else. Total character screen time: 4.2 s (A + C) or 7.0–7.9 s (A + B + C).
- **Partial pass** (e.g. face reads too static, or `work_table` weak) → keep whichever beat passed; try Mixamo for Beat B only; add implied-human silhouette regardless.
- **Fail** → stop character work; 05 no-character plan + implied-human silhouette/hand only; do not sink more days.

### Phase M — Mixamo fallback / Beat-B specialist (only if Phase R fails or Beat B is approved as an extra; ≥1 day, needs owner)

- **Owner actions (never share password):** personal Adobe ID (not Enterprise/Federated, not China country-code) → log in at mixamo.com → download into git-ignored `_licensed/mixamo/`; record date + licence URLs.
- **Character:** **Remy** — FBX Binary, With Skin, T-pose, 30 fps. (Second choice **Michelle** for a female homeowner/analyst; check she is on the 65-bone standard rig in `characters.csv`.)
- **Clips, each downloaded with Remy selected** (FBX Binary, Without Skin, 30 fps, Keyframe Reduction none, In Place ON for set-placed clips):

| Use | Clip | Frames / length | Priority |
|---|---|---|---|
| Beat B setup | `Typing — Sitting At A Computer And Typing` | 495 f / 16.5 s | Core |
| Beat B reaction (face hidden) | `Sitting Disbelief — Sitting Disbelief With Hands On Head` | 159 f / 5.3 s | **Core — the best Mixamo beat for this film** |
| Beat B reaction alt | `Agony — Agony Holding The Head` | 112 f / 3.7 s | Core alt |
| Beat A idle | `Sitting Idle — Sitting In Chair Hands Resting On Thighs` | 193 f / 6.4 s | Core (if Beat A is retried) |
| Landing / anger alt | `Sitting Angry — Sitting Slightly Aggravated` | 105 f / 3.5 s | Optional |
| Standing/phone alt | `Texting While Standing — Texting On A Smart Phone While Standing` | 708 f / 23.6 s | Optional |
| Writing alt | `Writing — Male Writing While Seated` | 151 f / 5.0 s | Optional |

- **Convert:** Blender 4.2+ headless with an `easy-mixamo`-style merge (keeps `mixamorig:` names, fixes 4.6 m scale, slotted actions, alpha BLEND, double-sided hair) **or** the no-Blender `fbx2gltf` + `gltf-transform animation-merge` spike (T6 §3.2). Validate as T6 §3.6.
- **Test:** Shot B: `Typing` for 0.6 s → snap cut/snap zoom at IR6 → `Sitting Disbelief` excerpt (hands rise to head, 1.5–2.0 s), captions over chest, green/red monitor glow. Pass criteria as R5 (items 1, 3, 4, 5, 6, 7), with the "living face" criterion replaced by "the pose reads as shock/frustration without relying on the face".

### Time & compute estimate `[judgement]`

| Path | Wall time | Extra disk | Needs |
|---|---|---|---|
| Implied-human silhouette/hand only | 2–4 h | 0 | nothing |
| Rocketbox first frames | 3–4 h | ~105 MB zips + ~5 MB chosen files (up to 440 MB if high zip too) | npm, Chrome, RTX 3060 |
| Rocketbox full go/no-go incl. look-dev + render timings | 6–8 h | same | as above |
| Mixamo fallback (if Rocketbox fails) | +1–1.5 days | Blender ≈1–1.5 GB (disk ≈10 GB free) + 60–120 MB FBX/GLB | Adobe login, owner approval for conversion-only Blender |

---

## 6. Untested assumptions and what I could not verify

1. **No asset was downloaded, loaded, converted or rendered.** Every look/quality statement about Rocketbox vs Remy is a dated-document + third-party judgement; the head-to-head is the whole point of the look test. The owner's Mixamo screenshots were not available to me.
2. **`rocketbox-threejs` is 13 days old** (first release 12 Dec 2026) and effectively single-maintainer; no independent review of its visual quality was found. Its own checks ran on Apple M3 Pro (ANGLE Metal), Blender 5.3.1, three r187 / R3F 9.8.2 / React 19.3.1. Our stack (Windows 11, RTX 3060, three 0.178.0, R3F 9.2.0, React 19.2.3, Remotion 4.0.536) is inside the peer range (`three >= 0.160`) but **untested**; the `AvatarAnimator` deterministic seek path was **not** inspected in source (fallback: raw `AnimationMixer.setTime(t)` + explicit morph weights).
3. **Expression readability is the key unknown.** Author: expressions were tuned at 256 px face and "single shapes are subtle… a smile alone barely shows at a normal viewing size". Whether `surprised`/`sad`/`angry` read at phone scale on *our* chosen homeowner is unverified; the seven-expression table is a starting palette, not a guarantee of Zack-broad reactions.
4. **Avatar cast not visually inspected** — age/wardrobe/gender fit (middle-aged homeowner; office-wearing analyst) must be chosen from `thumbs.zip` / the demo gallery by the owner; I only verified names and counts.
5. **Rocketbox motion quality was not viewed.** Author's checks (six bodies, every clip: no twisted limbs, fingers follow, feet ±13 mm, loop seams closed) are credible but are the converter's own report; "research-grade mocap" vs Mixamo's acted mocap is a judgement.
6. **Licences are readings, not legal advice.** MIT (Rocketbox) and CC0 (MPFB/Quaternius) are unambiguous; Mixamo's in-film permission rests on T6's reading of the official FAQ + General Terms §3.6 + Additional Terms (Medium-High for the "modify" reading; High for no raw redistribution and no AI use). Rokoko's page says commercial use but its ToU §5.1 ties the asset licence to an active account; CC-BY credit strings for Blender Studio must be carried if ever used.
7. **MakeHuman infrastructure is unstable in late 2026** (forum + asset repo shut 21 Oct; asset browse down; one 16 Nov NXDOMAIN report from a user; `assets.json` and static asset packs returned 200 from here on 25 Dec). Any MPFB plan should mirror asset packs locally.
8. **Archive date discrepancy:** the live Microsoft-Rocketbox page says archived 2 Oct 2026; T6 recorded Oct 2022. Either way it is read-only and unchanged; the converter pins commit `0943055` and verified 115/115 conversions.
9. **The 05 spec's acceptance gates change:** stages 2 and 11 currently describe no person and §6.2 says "No characters/faces; optional hand/forearm/silhouette ≤5 % frame only". The beat plan is a proposal that needs the owner's modal-variant sign-off and must be judged against the Stage 3 look test, not asserted as an improvement.
10. **Time/disk estimates** are planning guesses; actual render timings for 1–2 skinned Rocketbox avatars with the final post chain on the RTX 3060 were not benchmarked.
11. **Not verified at primary source:** Polygonal Mind 100 Avatars CC0 counts (secondary guide), Morpheo/Quaternius "realistic people" listing (free account needed), Human Generator pricing, Mixamo live catalogue counts (T6's Hugging Face metadata snapshot), and the "MakeHuman 2 alpha" status (one secondary article).

---

## 7. Evidence index (all accessed 2026-12-25 unless dated)

| # | Source | Establishes |
|---:|---|---|
| 1 | `ch-bas/rocketbox-threejs` README, CHANGELOG, `docs/phase1.md`, `phase2.md`, `phase3.md`, `docs/catalog.md`, `docs/wiki/Face-shapes.md`, `package.json`, `LICENSE`, `LICENSE-ROCKETBOX.md`, `examples/react-three-fiber/` — https://github.com/ch-bas/rocketbox-threejs | 115 avatars; levels/sizes; 25 clips + durations/known issues; 67/175 face shapes; 7 expressions; peer `three >= 0.160`; MIT code + Microsoft MIT avatars; R3F example pins R3F 9.8.2 / React 19.3.1 / three 0.187.0; 10.19 GB source, 471 animation FBX across static/xy/xyz |
| 2 | GitHub releases page + `releases.atom`; npm registry `rocketbox-threejs` (0.3.0, created 2026-12-12, modified 2026-12-24, license MIT, unpacked 372,197 B); HEAD `.../releases/download/v0.1.0/rocketbox-threejs-mid.zip` → 200, 107,382,882 B; `...animations.zip` → 200, 1,833,934 B | Release timeline v0.1.0 → v0.3.0; files live; sizes |
| 3 | three.js Discourse thread 99008, 13–15 Dec 2026 — https://discourse.threejs.org/t/rocketbox-threejs-the-115-microsoft-rocketbox-avatars-as-small-gltf-files-with-25-shared-animations-and-a-loader/99008 | Author's description; no account; MIT code + avatars/animations; launched 13 Dec 2026 |
| 4 | `microsoft/Microsoft-Rocketbox` README + GitHub page — https://github.com/microsoft/Microsoft-Rocketbox | 115 avatars; 417 animations; facial blendshapes 2/2022, ARKit 6/2022; MIT since 12/2020; page: "archived by the owner on Oct 2, 2026. It is now read-only." |
| 5 | Javier Ledesma, "115 free avatars Microsoft stopped looking after", 21 Nov 2026 — https://blog.javierledesma.com.ar/en/115-avatares-gratis-que-microsoft-dejo-de-cuidar | Third-party review: 174 blendshapes, 9,208 tris on one avatar, MIT fine commercially, unmaintained, "look that's more than a decade old", Biped two-skeleton-name caveat |
| 6 | Mixamo live fetch (HTTP 200); `T6-mixamo-characters-animations.md` (25 Dec 2026) and its evidence #1–#29 | Mixamo licence, catalogue, no blendshapes, conversion paths, stack fit |
| 7 | MPFB — Blender Extensions page (updated 10 Oct 2026) https://extensions.blender.org/add-ons/mpfb ; releases index; 2.0.18 notes (10 Oct 2026), 2.0.16 (13 Jun 2026), 2.0.15 (5 May 2026); 2.0.17 (22 Jul 2026) — https://static.makehumancommunity.org/mpfb/releases/ | 2.0.18; Blender 4.2 LTS+; hair editor 4.2–5.2; GPL add-on, CC0 assets; 43.8 MB; downloads |
| 8 | MakeHuman news: "Community services shut down" 21 Oct 2026; "Community is moving to discord" 8 Nov 2026; homepage 19 Dec 2026 — https://static.makehumancommunity.org/ ; Asset packs index — https://static.makehumancommunity.org/assets/assetpacks ; Faceunits 01 page (52 ARKit shapes, 0.2 MB) | Forum/asset repo down, asset files + packs still online; faceunits01/visemes packs; 2026 asset pack updates |
| 9 | `makehumancommunity/mpfb2` issues #467 (16 Nov 2026, asset host NXDOMAIN from reporter), #472 (27 Nov 2026, Blender 5.0 Windows, expressions only via ARKit shape keys) and docs `faceops.md`, `fileformats/expression.md`; GitHub releases page (v2.0.18 tag) | MPFB real-world 5.x usage; DNS instability report; ARKit-based expressions; my checks: `files…/assets.json` 200, static pack page 200 |
| 10 | MakeHuman news "Animating characters using Mixamo", 18 Apr 2026 — https://static.makehumancommunity.org/news/2026-04-18-animating-characters-using-mixamo.html | Official MPFB → Mixamo workflow tutorial (2026) |
| 11 | `animate1978/MB-Lab` retirement discussion #410 + releases (archived Jul 2024, 1.8.1); `RandomAffect/CharMorph` release `blender-5.2.lts-dev.0` (1 Dec 2026); blendercharacterproject.org; CGDive directory; CG Channel 24 Mar 2025 | MB-Lab dead; CharMorph active for Blender 5.2 LTS, Rigify + face rig, GPL-3.0 |
| 12 | `TuriaArt/3d-gen-TU` README/LICENSE (repo created 20 Oct 2026); ara3dgen.com docs (CLI, characters, licence: MIT code + CC0 MakeHuman data + CMU clips) | Ara 3D Gen 2026 CC0 generator with Mixamo-named rig; same MakeHuman look |
| 13 | Blender Studio Characters index, Einar v1, Rain v4 pages — https://studio.blender.org/characters ; 2026-10/11 page comments | Einar (14 Dec 2022, Blender 3.5, 553 MB, CC-BY, credit line, lip-driver bone issue reported Oct 2026); Rain v4 (12 Nov, Blender 5.2 LTS, 64.2 MB, CC-BY); free vs paid list |
| 14 | Quaternius pack pages: Universal Base Characters (Aug 2025), Universal Animation Library (Mar 2025), Universal Animation Library 2 (Jan 2026; page + itch.io devlog 16 Jun 2026 + GameMakers JP 26 Jan 2026 + 80.lv 27 Jan 2026 v2.2 28 Sep 2026) — https://quaternius.com/packs/ | CC0; counts; free Standard 45 / 42 clips; UAL2 17 MB zip; updated 2026 |
| 15 | VRoid: AvatarSample_A–Z conditions (vroid.pixiv.help), VRoid commercial-use FAQ, VRoid Studio page, VRM Public Licence 1.0 (vrm.dev/en/licenses/1.0); Broadside2037 itch.io page (14 Dec 2026) + site (16 Dec 2026) | VRoid samples commercial-OK not CC0; VRM PL per-model flags; Broadside CC0 anime 67-bone, 17 expressions, VRM/GLB/FBX |
| 16 | Renderpeople free 3D people page + FAQ + T&C — https://renderpeople.com/free-3d-people ; 3dart.it listing (checked 13 Dec 2026) | Free rigged FBX (no registration), 10–15k polys, 8K textures, facial rig; free commercial use; no single-file redistribution |
| 17 | SMPL-X model licence — https://smpl-x.is.tue.mpg.de/modellicense.html ; Meshcapade body models pricing — http://meshcapade.com/assets/body-models | Academic only; commercial €1,500/yr Micro, €25,000/yr SME; trial non-commercial |
| 18 | ActorCore: AccuRIG page + FAQ (free personal/commercial, Windows, FBX/USD), update notes 2.1.1 (29 Sep 2026), free character/motion pages (3 characters, 33 motions, 10/day), Content EULA updated 1 Nov 2026 — https://actorcore.reallusion.com | Free rigger; account-gated content EULA; free tier contents |
| 19 | Cascadeur plans page, "Use Of AI Tools" help category, AutoPhysics help, EULA 2026 coverage (aito teller JP 6 Sep 2026; gamedevaitools 24 Oct 2026; CGinterest 27 Nov 2026) | Free = non-commercial, `.casc` only; Indie $19/mo ($8/mo annual, <$100k revenue); AI tools AutoPosing/Inbetweening/AutoInterpolation/VideoMocap; EULA anti-avoidance |
| 20 | Rokoko free resources + 263-asset page (FBX, 30 fps, Mixamo/UE4/UE5/Human IK skeletons, sign-up) + Services ToU effective 16 Jul 2026 §5.1 | Free mocap packs; account-linked licence wording |
| 21 | CMU mocap homepage + FAQ — http://mocap.cs.cmu.edu/ ; Free Game Dev Assets entry (verified 23 Oct 2026) | "free for all uses", commercial products allowed, no resale even converted; no fingers; ~2,605 recordings |
| 22 | Bandai Namco Research Motion Dataset repo + LICENSE files | CC BY-NC 4.0 → non-commercial |
| 23 | Mesh2Motion site/GitHub/API (250 human animations), Update 14 coverage (IndieTooling 23 Nov 2026, GameFromScratch 21 Nov 2026, starterloot test 17 Nov 2026, Voyager 20 Nov 2026) | MIT code + CC0 animations, no account, GLB/FBX, manual fitting, Mixamo-compatible import |
| 24 | Free-Game-Dev-Assets / Cinevva guide 5 Sep 2026 (Polygonal Mind 100 Avatars 167 CC0, Mixamo-compatible); Cinevva animation library (260 CC0 motions, 23 Dec 2026); ActionForge; Moveset Free (Blender Extensions 2 Dec 2026) | Secondary references for CC0 crowd/animation ecosystem |
| 25 | Local read-only checks: repo `package.json` (three 0.178.0, React 19.2.3, R3F 9.2.0, Remotion 4.0.536), `node_modules/three/examples/jsm/libs/meshopt_decoder.module.js` exists | Stack compatibility boundary for the Rocketbox test |
| 26 | `T5-zack-history-short-skill.md` (25 Dec 2026); `03-zack-picture-motion.md` §2.5/§6.6; `05-synthesis-film003-rebuild-spec.md` §4 timing table, §6.2 stages, §6.6, §10 | MakeHuman "PS3-era/cartoon-realistic" look read; Zack character grammar; script timings s1/s7/s10; 17-stage/25-change/no-character-variant constraints |
