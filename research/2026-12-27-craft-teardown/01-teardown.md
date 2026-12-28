# 30. Craft teardown — outside agent-built 3D games, code films and studios, read at source (2026-12-27)

> **Historical research record (2026-12-27).** External prototype research kept as provenance; no code from it is used in Filmcraft. Current integrated rules: `docs/21-craft-rules.md` and `implementation/README.md`. File numbers below are the original research numbering.


**Status:** research record (desk + source level, 2026-12-26/27). Implements nothing by itself; the build order is [02-adoption-plan.md](02-adoption-plan.md). Applies the tier/licence/decision rules below; a new source is appended, never rewritten.

**Checked:** 2026-12-26 / 2026-12-27.
**Question:** what from the newest public code-built games, code films and agent studios can raise the production quality of our videos — and what is noise?
**Method:** went through the user's links directly; x.com does not fetch, so tweets and their quoted long articles were read via the `api.fxtwitter.com` mirror; repos were read at source (README, licenses, package manifests, commit history, shader/QA files); three parallel research agents covered (a) X accounts, (b) `MengTo/Skills` + WorldKit docs, (c) game source internals and listicle claims. **Nothing here is frame-watched**: no video and no playable game was run; every number is documented in its source or measured inside the source project, not by us.

**Evidence tags used throughout:** `[V]` verified by us at source (repo/file/licence); `[S]` self-reported by the maker (X post, README claim); `[M]` measured inside the source project's own tests; `[H]` heuristic / opinion / small-n.

---

## 1. Triage: real vs fake

Almost nothing was fake in the "does not exist" sense. The mismatch is in the **claims**, and it repeats:

- "One prompt" threads later admit 12 h, 38 render pieces of which 15 were redone, 4 review rounds, ~$78 of compute.
- "Pure code" pages usually have a credits block: Roofline MX uses a Tripo rider, 20 Sketchfab CC-BY cars and a shared sound library; Sora Drift uses MakeHuman/Mint CC0 assets; Too Close runs on a closed engine and CC0/original assets. *After the Rain* (0 asset files) is the exception.
- Listicle threads (`m4lkxx`, `cryptowluha`, `gognaa`, `theozguratillay`) wrap real giant repos in a model-hype headline; star counts are mostly accurate and stale; they are funnels to an article, a waitlist or an ambassador deal.

**Tier every future source before spending time on it:**

| Tier | Meaning | What we do with it |
|---|---|---|
| **A** | Artifact playable/inspectable **and** source readable, licence clear | Full teardown; code usable if permissive; rules ported |
| **B** | Real artifact, closed source (minified bundle, playable site, shipped app) | Frame/behaviour analysis; ideas only |
| **C** | Prompt / checklist / thread, no artifact | Only useful if the checklist can be tested on one of our beats (e.g. `gognaa`'s render checklist) |
| **D** | Claim not supported by repo / credits / commit history | Drop; record why |

---

## 2. Source inventory

### 2.1 Permissive — adopt / borrow

| Source | Licence | Tier | What it is | What we take |
|---|---|---|---|---|
| **Too Close** (`spawnite/arcade`, folder `too-close`) | **MIT-0** (game code only; engine `@spawnite/engine` closed, free-to-use; assets CC0 Poly Haven / original / 4 AI-then-edited sounds) | A | Shipped browser battle-royale (32 trucks, 4 tornadoes, multiplayer) | Film-tier render settings, ray-marched storm, temporal-history math, 64³ generated noise, instanced closed-form debris, shader ground ring; its `AGENTS.md` QA manual |
| **xikhar/papercraft** | **MIT** (5,315★) | A | Agent skill + library for pop-up paper scenes/videos (shipped from the Three.js pop-up game *Papertrails*) | `paperkit-2d/3d` (layers, hinges, folds, PCSS soft shadows, macro lens, sightline checks), `paper-motion.js` (latched spring, wind sway, **fixed clock**, continuity checks across cuts/loops), procedural paper foley + WAV, `capture.py`, `review_video.py` (contact sheets), `measure.py` (look metrics), `ab_sheet.py` (blind comparisons) |
| **MengTo/Skills** | **MIT** (14.3k★) | A | Agent skills from shipped games/films (Alderford, Rain Hollow, Halcyon, What the Hand Remembers, etc.) | Numeric craft tables for hit-feel, post, camera, lens blur, transitions, telegraphs, weather/atmosphere; `aaa-realism-persistence` review protocol; `game-vfx` method |
| **WorldKit** (`pcomans/worldkit-harness`) | **MIT** (place data ODbL; assets CC-BY) | A | Open-data real places → rules → 3D Tiles → Bevy/WebGPU player | Evidence ladder, suspects thresholds, blind shootout + visual-review protocols, 8-image rule, measured/seen/guessed convention, "fix the rule not the output". **We take rules, not the OSM import** (HANDOFF: our cities come from our own regional style rules, no OSM) |
| **majidmanzarpour/threejs-game-skills** | **MIT** | A | Agent skills for Three.js gameplay / AAA graphics / QA | Reference skills; check for QA rules |
| **three-geospatial** (takram) | **MIT** | A | Atmospheric scattering + volumetric clouds for three/R3F | Reference for our sky; note its API is migrating WebGL→WebGPU |
| **Spark** (World Labs) | **MIT** | A | Three.js 3D Gaussian Splatting renderer | Possible realism layer later; not low-poly, needs splat captures |
| **Mesh2Motion** | **MIT code + CC0 art** | A | Browser GLB rig / animation fitting / export | Offline tool for our GLBs |
| **Kimodo** (NVIDIA) | Apache-2.0 code; model weights separate NVIDIA licence | A | Text/constraint→motion diffusion (SOMA 77 joints, ~17 GB VRAM, outputs NPZ/CSV; no GLB/FBX export) | Offline motion source for actors, retargeted by hand |
| **three.quarks** (MIT), **pmndrs/postprocessing** (MIT), **Tone.js** (MIT), **Poly Haven** (CC0) | permissive | A | GPU particles; post stack; audio synthesis; textures | Already adjacent to our stack; three.quarks is what Too Close uses |
| **blosm** | GPL (README), Blender addon | A (offline) | OSM/Google cities → Blender | Offline city geometry generator only; GPL + OSM/Google terms → avoid integrating |
| **infinigen** | BSD-3 | A (offline) | Procedural photoreal nature/indoor worlds (Cycles) | Offline plate/asset bakery, not runtime |

### 2.2 Real artifact, no reusable code — ideas only

| Source | Tier | Why ideas-only | Best technique / lesson |
|---|---|---|---|
| **Sora Drift** (`somnath-07/sora-drift`, `@SomnathMhnta`) | A/B | Public repo but **no LICENSE** → all rights reserved. AI evidence strong: every commit `Co-Authored-By: Claude Opus 5.6` | Custom lens pipeline: 4×4 bright pass, 5-level bloom pyramid, 18-tap depth-aware sun shafts, `SHUTTER=1/56` reprojection motion blur that masks moving subjects, depth-aware contrast/saturation (land graded, sky untouched), vignette, grain, 12 fps speed lines; baked sky up to 8192 + 230-iteration horizon raymarch (geometric step 1.0195); two world-space PCF shadow maps; wet-road mirror with rough mip; fixed 1/90 physics; 6-tier phone ladder |
| **Roofline MX** (`roofline-mx.pages.dev`, `@theozguratillay`) | B | No repo/licence; minified bundle; credits Tripo + 20 Sketchfab CC-BY models + shared audio | Reprojection motion blur `(.24−.11·air−.056·wheelie)·clamp(.0167/Δt)`; planar mirror pass (layer 16, far 55 mobile/99 desktop); road `onBeforeCompile` 3-scale rain/puddle noise (wetness `.394–.604`, pool `.547–.593`), roughness −.30 wet / −.27 pool, mirror `textureLod` mix 3.26→.83, Fresnel `.094+.668·pow(shallow,3.15)`, fades at 95 m; internal render width caps (1440/1920/968/640) drawn through a 2D canvas |
| **xikhar/spiderbench** | B | Non-commercial, no redistribution | Ceiling of AI-written Three.js: cascaded shadows, screen-space GI/AO/reflections, bloom, TAA, motion blur, day/night/rain presets, Blender-Python assets, procedural Manhattan |
| **WHITEOUT / Tiny Wheels** (`@fuzzwaa`) | B | Shipped iOS/Android apps, no source | Pixel look = real 3D rendered at ~170 px wide then nearest-neighbour upscaled; mobile pipeline 2M tris → ~70K, Smart UV, Cycles bakes, ASTC + GLSL probes |
| **Paris 1792** (`@chazm_ball`) | C→B | Video only | **Reference-matching loop**: Blender blockout → screenshot per area → edit screenshots into "AAA" concept targets → a second agent scores the in-game recreation **/10 against the reference and iterates until ≥8**; overnight asset/lighting/shadow matching |
| **Time Fracture / Ashes of the Bells** (`@Haruk9an`) | B | No repo; *Ashes of the Bells* is a playable Claude artifact, third-party-inspected (39.5 MB load, separate GLBs/voices, Low→Ultra presets, rig toggle) | Build each world with its own lighting/atmosphere/materials; mix procedural geometry + imported GLBs; distinct portal transitions; small physical details (suspension, tire spray, debris, vegetation reaction, camera micro-moves); 29 event-synced spatial audio assets |
| **Sunwind** (`@TokenGremlin`, ChatGPT Site) | B | Single-functioning HTML artifact, no source | Single HTML <15 MB, no external assets, three r170, 4 cameras + auto-orbit "cinema ride"; 3 prompts, 1 h 11 m |
| **Adidotdev** (F1 game; 75 s film) | B | Claude artifacts, no source | 75 s code film = 2,977 lines, 157 KB single HTML, Three.js + synthesized Web Audio, zero assets. F1 took 20+ h and prompts were "make it AAA", "fix bugs", "why is it blurry" |
| **@Leo_Elory** (surfing 4.06M views, boss fight) | D/C | No playable/source; replies point to a waitlist (`elory.ai`) | Treat view counts as marketing until shipped |

### 2.3 Listicle threads

| Thread | Verdict | For us |
|---|---|---|
| **@m4lkxx** (20 repos, 166K views; quoted article "Claude Opus 5.6: How to Build a 3D Motion Studio") | Stars/repos check out; weak fit | Useful: three.js/R3F/drei, three.quarks, pmndrs/postprocessing, Playwright, Tone.js, Rapier only if we simulate motion. Irrelevant: Godot, Bevy, Unity/Godot MCP, Blender MCP, Hunyuan3D, UniRig, Anthropic/Claude-Code repo. The **article** has real value (see §4.7) |
| **@cryptowluha** (20 repos; quoted "Opus 5.6 Playbook") | Repos real, stars accurate; one-liners oversell | Relevant: three-geospatial, Spark, Mesh2Motion, Kimodo, blosm/infinigen offline. The **playbook** is the real craft (see §4.7) |
| **@gognaa** ("upgrade the entire rendering pipeline to AAA standards…", 398K views, 20 s video) | **Unverifiable**; checklist-level buzzwords | **Warning:** TAA and velocity-based motion blur are history-dependent and conflict with Remotion's independent per-frame deterministic rendering (use offline supersampling / motion accumulation instead); "AAA standards" and "physically accurate reflections" are non-actionable in WebGL; contact shadows are not built into Three.js; "apply consistently to every object" conflicts with optimisation. At most a one-beat experiment |
| **@theozguratillay** 20-repo thread | Roughly accurate, slightly stale; author is a Tripo ambassador (conflict of interest) | `majidmanzarpour/threejs-game-skills` (MIT) is the one directly useful repo |

---

## 3. Permissive sources in detail

### 3.1 Too Close (`spawnite/arcade/too-close`) — a shipped 3D game whose film mode is our blueprint

Game code **MIT-0**; engine `@spawnite/engine` closed (free to use, React over three/Rapier/Koota); `@spawnite/three` fork 0.187. Game built by agent `pixel` (versions 28→32 in ~4 days, Dec 23–27 2026; `AGENTS.md` is a 23.7 KB agent operations manual; `postinstall: spawnite ai-files`).

**Film vs realtime tiers (`src/views/level.ts`)** — quality is chosen by purpose, not one setting:

| Tier | march/deck steps | sky share | skyRatio | sunMap | notes |
|---|---|---|---|---|---|
| **film** | **260 / 90** | .75 | 4 | 8192 | pixel ratio doubled if width×dpr < 3000; `filmStorm {looks:1, fine:.4}`; **history keep = 0** (renders history-free) |
| High | 60 / 20 | .5 | 1.5 | 2048 | |
| Medium | 40 / 15 | .36 | 1.25 | 1536 | plants/whole/bits .8 |
| Low | 32 / 11 | .32 | — | 1024 | plants .55, whole .6, bits .6, clods .3 |
| Minimum | 15 / 6 | .3 | — | 1024 | `isBare`, view 620 m |

**Look** (`stormLook.ts`): exposure 1.1; bloom `{intensity .55, threshold 1.1}`; vignette `{offset .32, darkness .28}`; grading saturation .08 / contrast .05; AO, sun/fill, fog, characterLight off.

**Atmosphere** (`atmosphere.ts`, `stormView.ts`): one TSL ray-marched volume draws sky + cloud ceiling + funnel at reduced scale; full-res detail card at the funnel's own depth (softness 16 m, scene depth clamped 400 m) so barns hide it sharply and inside it fade; **temporal history reprojected by the funnel's own rotation/movement**, keep `.82`, near `.62+0.2·clamp((away−40)/70)`, reset when eye moves >20 m (400²), lightning reduces history `1−change·.9`; 5-tap soft composite; framecounter wraps 64; bare mode 1/6 noise looks; film renders look 1 with keep 0.

**Noise** (`storm/noise.ts`, `noiseData.ts`): worker builds one **64³ RGBA8 Data3DTexture** (value noise periods 4/8/16 weights .5/.3/.2; Worley 4/8/16 weights .6/.28/.12; `billow = smooth·.45 + worley·.55`; channels billow,w8,w16,smooth); plus 64³ red cube and 64×64 flat array (2 cut sets × 3 seeds).

**Debris** (`land/debris.ts`, `flight.ts`): vertex-shader closed-form motion on instanced attributes — **900 clods, 1,500 splinters, 520 straws**, gravity 15, funnel capture smoothstep(0,1.1,age), 64-knot ring buffer at .4 s (25.6 s of paths), share scaling floor .25, partial uploads.

**Ground ring** (`storm/ring.ts`): no mesh — strokes drawn in the ground/grass shaders (radius lift+1.3, 26 strokes, rotation seconds·.55, strength `.5 + near²·.75` over 26 m, colour lerps to the nearest truck's paint at 12/s).

**`AGENTS.md` / `CLAUDE.md` rules** (port these to our QA docs):
- "Prefer what the engine ships over code you write"; grep the engine `.d.ts` before guessing APIs.
- Finish one small change and see it work before the next.
- `npm run check` = types + `tsc --noEmit` + oxlint; each finding names the export to use.
- Visual QA: one sentence + camera → baseline screenshot; `compare_shots` with `accept: true` **only after opening the reference images**; moving objects get a `share` tolerance (e.g. 0.08 = 8%); `timeline` for motion; `check_model` for rigs/clips; `profile --hitch 25 --trace` for first-use hitch; **"Stop after three tries that get no closer."**
- `ponytail:` comments mark deliberate limits.

### 3.2 xikhar/papercraft — a craft + review kit (MIT)

A skill and library for pop-up paper scenes: `paperkit-2d/3d` (extruded layers, hinges, cross/fan/box/prism folds, PCSS soft shadows, macro lens, sightline checks), `paper-motion.js` (latched paper spring, wind sway, fixed clock, glide schedule, **continuity checks across cuts/loops**), procedural paper foley + felt-piano WAV export, and four QA tools we can port or imitate:
- `capture.py` — headless Playwright stills + MP4 with colour checks;
- `review_video.py` — contact sheets;
- `measure.py` — look metrics;
- `ab_sheet.py` — **blind comparisons**.
Its README says it carries "hard-won numbers from a shipped three.js pop-up game" (*Papertrails*). Same author: `playbanana3` (476★ MIT, image+depth/normal/seg maps → orbitable 3D), `papertrails` (436★ MIT).

### 3.3 MengTo/Skills — the densest numeric source (MIT)

- **Hit-feel table** (`pixel-game`, `pixel-game-shaders`): light hit stop .08 s / shake 7; heavy .14 / 14; parry .12 / 10 / flash .10; player hit .09 / 14 / .12; kill .12 / 12 / .12 **+ .35 s slow-mo**; shake decays `exp(−9·dt)`, flash `exp(−7·dt)`; slow-mo scales dt by .3; hitstop skips the update entirely; two clocks (`time` freezes in hitstop, `clock` always runs).
- **Flash is never white:** two warm per-channel gain frames (.6 then .28); screen flash cap .05; light-map ceiling rgb(214) so brightness tops at ×1.68 (measured kill frame brightness 85→69, near-white 7.6%→4%).
- **Camera:** look-ahead `player.x−900+dir·110`; alert foe within 900 px pulls target 45% to midpoint; easing `1−exp(−5·dt)` (never constant lerp); sway `sin(t·.43)·3 + sin(t·.19+1)·2` px; shake snapped to art pixels, vertical .6×.
- **Telegraphs:** wind-up .7–1.0 s, eye brightens, glint at **60%** of wind-up, tremble last 40%; turning .6–.7 s; one melee attacker at a time; roll .46 s with i-frames .04–.34 s; parry window .2 s.
- **Post:** shockwave ring width .05 (≈54 px at 1080p), travel 1.5 screen-heights/s, decay `exp(−3.2·dt)` (half-life .22 s; clears 16:9 in ~.6 s), strengths .011–.055 (default .03), max 4 rings; aberration base .006 (≈6 px corner at 1080p) + kicks .012–.03, decay `exp(−6·dt)` (.12 s), **scene only, not HUD**; bloom threshold **.88–.93**, knee .18, bloom .42–.62; light-map ambient rgb(76,84,108); selection = darken unchosen rgb(40,42,62) at `(1−lit)·.7` plus warm amber pool (255,196,128, α .55) — **never brighten the chosen alone**; fog 14 levels fbm 560/380 px drifting 12/13 px/s; grain ±1.5% on 2×2 **before HUD**; canvas divisible by 24.
- **QA hooks:** `__step(n)` deterministic stepping, seeded RNG, no randomness in draw, `bypass` toggles + diffed frames to prove subtle effects.
- **Lens/blur** (`light-shallow-focus-groves`): three depth bands must parallax at visibly different rates; lens radius from focal/sensor mm ×.001, f/5.6 example, **max radius = height×.013**, signed radius (+ behind / − in front), 7-bladed aperture, 32 samples; mist 28 steps Ultra / 9 Low; composite the sharp layer back over the blur.
- **`build-a-cyberpunk-room`:** block eye height / near frame / mid destination / far wall in metres; one practical source per light pool driven by the same clock; render all passes and construct the video frame before yielding; scan the decoded movie for **single-frame brightness dips** (waiting on a JPEG preview caused a black frame every interval).
- **Procedural film (9 skills):** beat table (verb, object of attention, visible change, **frame**); integer-frame shot IDs; local vs global clocks; mute pass; camera travel `t²(3−2t)`; gaze leads torso by a few frames; evaluate from frame time for reverse-seek; **transitions 6–12-frame handoff at 24 fps**, average subframe shutter samples in linear light; chromatic separation follows zoom **speed**, zero on settle; hands — pose object first, seat dominant pad, second contact for flexion not translation, release preserves world transform; eyewear hold ~2 frames then lens to eye over 16 frames; dot grid dot radius .085 cell, fade to average coverage πr² via smoothstep(.35,1,footprint) to kill moiré; realism order silhouette/support → material response → wear; exposure on neutral diffuse before grading.
- **`techniques-short`** (55 s short): 2.6 words/s; camera appears only ~3 times; voice −16 LUFS, music ~15 LU under and ducked, mix −14; 1080×1920 60 fps <30 MB; tail 0.2–0.5 s to land; twin lead 0.4 s, pad 0.3 s; text inside y 240–1680 (3:4 crop); checks lip-sync <40 ms, silences >1 s, OCR banned names, frozen frames; **2–3 blind judges re-judge until every line ≥8**.
- **`game-vfx`:** the simulation resolves an event once with a stable identity; effects/animation/audio/HUD consume that result; build "one clear silhouette with unlit geometry first, then material, then local light, then secondary motion"; if a new layer hides the target, narrow or remove it before adding another; check the contact frame against the damage log; test normal speed, slow-mo, smallest viewport; *"a third increase in particle count cannot reconnect a disconnected puddle."*
- **`aaa-realism-persistence`:** capture → rank → **predict (one cause, one change, one observation that would disprove it)** → change the owning system → compare same failure + a control at native and intended viewing size, **in motion and paused** → if the same flaw survives two similar adjustments, change the experiment → continue. **"A beautiful still is an inadequate completion test."**

### 3.4 WorldKit — measured answers about review and generated-world QA (MIT)

- **Fidelity ladder:** massing → inferred → dressed → decorated → family/unique hero; keep grey massing where evidence cannot support more; five breadth-first passes (shape, openings+roofs, secondary detail, materials, finish); one source per building; record edge differences >3 cm; check silhouette too (18 m map height vs 5.5 m walls + 6.26 m ridge).
- **Learnings from blind tests [M, small n]:** **8 images per review, not 20** (20 images → 0/5 finished, 57% of spend; 8 → 7/7 in <5 min); more review rounds ≠ better (1–2 rounds changed nothing visible in 4/7 blind pairs; one building grew 336→781 nodes, "more like noise"; removal/simplification is valid); corrections must be a **target measured against the photo**, never "more"; a ray check found **3 see-through holes** that passed two human reviews; **9/11 blind owner picks turned on broken geometry**; cheap describers got 42–58% of facts vs strong 88–93% (owner preferred strong 7/8); **vertical FOV matching**: a game shot using Street View's vertical FOV as horizontal came out ~1.4× too close and passed three reviews by eye (proper rerun aligns corners within ~20/1200 px).
- **Performance facts:** 163 shader programs from 18 shaders, ~80 ms each cold; LOD0 trees 35–60 m, impostor 90–140 → 600–900 m (impostor 5–15% narrower at switch); 25k-triangle building 33 ms native / 95–108 ms browser loader step; cold visit 3.3 s ground / 5.4 s / 14.9 MB / 205 requests.
- **`SUSPECTS`** — measurements that never fail a build but are always reported, ranked/explained/set apart, marked **STALE** when the build differs. Thresholds: ground off survey .5 m; road grade .15 over 10 m (short 4 m); crossfall .08; burial 1 m; ground over roof .25 m; barrier gaps .2–10 m; barrier cuts 1 m; wide opening 10 m; roof disagreement 3 m; stepped roof 3 m; deck off .5 m; join radius 25 m; top 40 at most 5/cell. Injected faults all found (1 m lifted building, 1.2 m hump, 20% ramp).
- **`SHOOTOUTS` / blind evaluation:** neutral labels, fixed test set, **author never judges own work**, repeat each one-shot 3×, report self-agreement. Visual QA needs a **declared stage** (`being_judged` + `not_judged` + `known_missing`); one verdict (accept / send back / can't judge); max one box. Matched views within ~1° heading/pitch (≈11 px at 1280), ~1 m position, 1–2° FOV, game fixed 70° vertical. Stats: start 40 cases (25 defect, 15 clean), grow to 100; rule of three false-alarm bound 3/n; 30 cases needs ~20 pt difference. Dry run (27 cases): model agreement only 46–70%, all ranges overlap; strong models sent back 8–14 of 16 accepted views; **program checks first** (pixel diff exact vs best model 40.7% on subtle change); audit 5% of verdicts (≥5/week); re-run shootout if owner disagrees >1 in 5.
- **Visual-review protocol:** freeze the sample before evaluating; hide identities, randomise sides; keep known defects / positive controls separate; include "both bad / no preference / can't tell"; side-swap repeats scored separately; no vote transfer after versions change; pixel diff only locates, never establishes correctness; report counts and denominators.
- **Conventions:** say how you know (measured / seen / guessed) and keep gaps visible; global grid addressing; generated tiles are disposable; **"fix the rule, not the output"** (built worlds are never hand-edited; corrections go into inputs); "better than gray is never acceptance".

---

## 4. The rulebook we can implement (with numbers)

### 4.1 QA and review

1. Program checks decide first; the vision model is a second opinion. (Best model caught 40.7% of subtle changes; models over-reject.) `[M]`
2. Contact sheets with burned frame numbers; review packets of **≤8 images**; one-sentence brief + camera per shot. `[M/H]`
3. Blind A/B against the previous version, randomised sides, fresh reviewer, keep the new version only if it wins; never grade your own work. `[H]`
4. Seam check (last frame vs first) inside the normal frame-to-frame range; **audio onsets vs picture 0..+1 frame late**; decoded MP4 length = audio, −14 LUFS ±1. `[H]`
5. Hook/frame-1 check: lit, moving, and reads at phone size (review at 320–360 px, not just full frame); hero ≥25% frame width (we already have `projectedBoxCoverage`); faces read at 320 px. `[H]`
6. Check at native and intended viewing size, **in motion and paused**; scan the decoded movie for single-frame brightness dips; contact sheets, not only stills. `[M/H]`
7. Declared stage: what is being judged, what is not, what is known missing; verdict accept / send back / can't judge. `[H]`
8. Stop after three tries that get no closer; evidence over adjectives; "a beautiful still is an inadequate completion test". `[H]`
9. Any correction must be a **target measured against a reference**, never "more". Removal is a valid fix. `[M]`

### 4.2 Motion and feel

10. Hitstop .05–.14 s (light .08, heavy .14, parry .12, player .09, kill .12 + .35 s slow-mo .3–.35×); shake 7–14 px decaying `exp(−9·dt)`; flash as warm two-frame gain (.6 then .28), never white-out; on-screen flash ≤.05; brightness ceiling ≈ ×1.68. `[H/M in source]`
11. Telegraph before payoff: wind-up .7–1.0 s, brightening cue, glint at 60% of wind-up, tremble last 40%; only one major event competes at a time. `[H]`
12. Entrances land on a long tail; exits accelerate and are 40–50% shorter; word stagger 60–120 ms; overlap next element when previous is 30–50% done; landed titles **dead still**; text holds ≥1 s. `[H]`
13. One idea per shot; carry an object from one shot into the next instead of a plain cut; transitions 6–12 frames at 24 fps (≈8–15 at 30 fps); cut mid-move at peak speed with matching direction; transitions have a cause; ≤1/3 hard cuts. `[H]`
14. Real motion library: film a real object (bouncing ball, towel) and drive the type from its tracked height/speed/squash. `[H]`
15. Speed effects (blur, chromatic separation, speed lines) follow **velocity** and vanish when settled; lingering fringes on a still are a bug. `[H/M]`

### 4.3 Camera and lens

16. Camera easing `1−exp(−5·dt)`, not a constant lerp; look-ahead toward travel direction; alert subjects pull the framing ~45%; two-sine handheld sway (px); shake snapped to pixels, vertical .6×. `[H]`
17. Gaze leads the torso by a few frames; anticipation, follow-through, the whole body acts. `[H]`
18. One lens model: focal/sensor/f-number; blur radius ≈ height×.013, signed distance (+ behind / − in front), 7-bladed aperture, ≥32 samples; composite the sharp layer back over the blur. `[H]`
19. Three explicit depth bands (near / mid / far) must parallax at distinct rates; light comes from one side, with a canopy gap before haze. `[H]`
20. Camera appears sparingly: ~3 moves in a 55 s short. `[H]`

### 4.4 Atmosphere, weather and post

21. "Never animate the plate as a whole": anchor every effect to something in the picture (plate pixels, not screen), at its own depth and clock; keep a breathing camera drift. `[H]`
22. Wind is one shared signal feeding rain slant, sway, cloud speed, pours, mist, reeds. `[H]`
23. Two or three incommensurate sines per clock, never one. `[H]`
24. Rain in three depths with depth-dependent speed/length; drops land on real catch surfaces; splashes only where they make sense (rings on water/puddle, puffs on roofs, beads only on dry stone); pools: 640 drops / 460 beads / 180 rings. `[H]`
25. Reflections copy only **lit** things; clouds must cross the moon; motes only where light falls. `[H]`
26. Ray-marched atmosphere at reduced internal resolution (sky share .3–.75 of screen side), film tier jumps steps 60/20 → 260/90 and turns temporal history **off**; depth card softness 16 m; one generated 64³ noise; depth-aware occlusion; history reset on cuts and flashes. `[M/V]`
27. Fog ends before the far plane so objects dissolve before culling; billboards for atmosphere/distant effects instead of particle soup; bake what does not change; "cheap consistent look > expensive unstable look". `[H]`
28. Post discipline: aberration only on low-pass + bloom, middle ~30% clean (measured 199,732 fringed pixels → 1,635); bloom threshold .88–.93 (or .55 intensity / 1.1 threshold at exposure 1.1); grain .03 (±1.5%) on 2×2 **before HUD**; vignette .32/.28; grading sat .08 / contrast .05; selection reads by darkening others, not brightening the winner. `[H/M]`
29. Same-clock practicals: one light source per pool driven by the same clock as the exterior. `[H]`
30. Determinism hooks: seeded RNG, no randomness in draw, step-and-diff/bypass to prove subtle effects. `[H]`

### 4.5 World and places

31. Fidelity ladder per place: massing → dressed → decorated → hero → lived-in streets (trees, lane markings, worn pavement); cost-tiered agents: zero agents for base rules, cheap for ordinary decoration, strong only for heroes and close views. `[H/M]`
32. Evidence tags measured/seen/guessed on every place record; keep gaps visible; **fix the rule not the output**. `[H]`
33. Suspects report (thresholds above) that never fails a build but is always printed and marked STALE when inputs change. `[M]`
34. Camera matching: fit one camera per reference (vertical FOV, ~1° / ~1 m); only then trust overlays; 8-image packets; blind matched comparisons. `[M]`
35. Budgets: shader compile ~80 ms/program cold; LOD distances; test a route across boundaries; no silent drops. `[M]`

### 4.6 Sound

36. Sound events are read from the same clock/events as the picture; hits land 0..+1 frame late; rotate two or three takes for repeated cues (same whoosh every cut is the tell); hits sit 3–6 dB over the bed; voice −16, music −23 ≈15 LU under and ducked, ambience −26, SFX −20, master −14 LUFS / −1 dBTP. `[H/M]`
37. "Audio is production, not polish": every important action gets an audible reaction; one audio system for all cues; preload; one-shots vs loops. `[H]`
38. Synthetic sound is legitimate when designed in layers (e.g. rain: distant curtain, roof tiles, ground, drips; birds from FM + harmonics); but our standing rule is CC0 library sound and the user's listening sign-off is still the final gate. `[H]`

### 4.7 Process rules from the two agent-studio playbooks (self-reported `[S]`)

39. **Stills-first gate:** one finished frame per shot → review → only then animate. Grey-box → light → materials → detail; show the grey version first; half the effort goes into one hero object; zoom 3 random spots at 200% and redo anything plastic. `[S]`
40. **Second-agent reference scoring:** compare in-game/final frames against a reference and score /10, iterate until ≥8; a fresh reviewer that never saw the design reviews only the rendered film. `[S]`
41. **"Make visuals look better."** as an explicit look-pass instruction (Anthropic's own note; +15–40% output tokens, only on the look pass). `[S]`
42. **One clock for picture, UI and sound** (`timing.json`); each agent role owns explicit files and "MUST NOT TOUCH" others; postmortem after every film adds ≤3 rules and deletes 2. `[S]`
43. **Night-shift rules:** own branch, never kill processes you did not start, never delete files you did not create, stop if the same check fails 3×, no spend over a set cap without approval. `[S]`
44. Frame-1 rule: lit, moving, and reads muted at phone size; the hook is frame 1 (or the first moving second). `[S]`

---

## 5. Contradictions to common practice — the "we do not" list

- **No TAA / velocity reprojection motion blur / SSR / SSGI in our pipeline** — history-dependent and nondeterministic; use offline supersampling / motion accumulation. Realtime designs (Sora Drift, Roofline) are not our architecture.
- **No more detail as a default fix** — added detail became "noise"; fix passes are remediation for defects a viewer would notice; removal is valid.
- **No model-only visual gate** — program checks first; "can't judge" is a valid answer.
- **No white hit flash** — warm per-channel gain, two frames, capped; keep outlines and hue.
- **No low-threshold bloom / no brighten-the-winner selection** — high threshold (.88–.93) + explicit emissive layer; darken the rest.
- **No horizontal-FOV matching** against reference film/Street View frames.
- **No 20-image review dumps** — 8 images.
- **No lingering aberration/blur on settles.**
- **No "one prompt" claims taken at face value** — check the work report / commit history / redo counts.
- **No code from unlicensed repos** (Sora Drift, Roofline) or non-commercial repos (spiderbench); no AGPL (OpenMontage, Strudel audio in `game-creator`); no GPL integration (blosm); no OSM data for our cities (HANDOFF rule — WorldKit conventions only).
- **No games** — gameplay, physics engines and "play it to test it" are not in scope; only the feel/render/QA/process lessons transfer.

---

## 6. What is still unverified / open

- No video or game above was actually watched or played by us; frame-level A/B has not been run. That is the experimental half of the research (see `02-adoption-plan.md`, benchmark milestone).
- `claude.ai/artifact/...` pages are unreadable without a browser; their contents are third-party-reported only.
- View counts, costs, "one prompt" and time claims are self-reported and unverified.
- Roofline is a minified bundle only; Sora Drift has no licence; both are ideas-only regardless of verification.
- WorldKit numbers are small-n (one test place, 27–40 cases in shootouts); MengTo numbers are tuned recipes, not controlled studies. Treat `[H]/[M-in-source]` accordingly and re-measure on our own output before hard gates.
- Three-geospatial's API is mid-migration to the WebGPU node API — evaluate before depending on it.

---

## 7. Updating this research (standing watch)

- **Re-check cadence:** weekly (or when the user sends new links). Add only sources that change a decision; append, never rewrite findings; date every entry.
- **Checklist for a new source:** (1) what is it; (2) Tier A–D; (3) licence; (4) verified artifact/source link; (5) 3–6 concrete techniques with numbers; (6) what it contradicts; (7) decision it changes in our factory.
- **Watch list from this pass:** `@theozguratillay`, `@Haruk9an`, `@xikhar`, `@fuzzwaa`, `@chazm_ball`, `@Adidotdev`, `@TokenGremlin`, `@SomnathMhnta`, `@m4lkxx`, `@cryptowluha`; GitHub: `spawnite/arcade`, `xikhar/papercraft`, `xikhar/papertrails`, `MengTo/Skills`, `pcomans/worldkit-harness`, `majidmanzarpour/threejs-game-skills`, `takram-design-engineering/three-geospatial`, `Mesh2Motion`, `nv-tlabs/kimodo`.
- **Reuse path:** this document is the teardown record; the implementation plan is `02-adoption-plan.md`; the integrated rules live in `docs/21-craft-rules.md`, mention them in `PROGRESS.md` and link from `02-prior-art.md` ("living update").
