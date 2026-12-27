# T1 — Tool review: `artemnovitckii/claude-animation-skills` → `/zach-d-films` / `/zach-3d-films`

**Reviewer:** T1 (tool-review subagent)  
**Date checked:** 25 Dec 2026 (GitHub API read at **05:08 UTC**; local clone at `main@e225238`)  
**Film 003 context:** hand-coded 1080×1920 / 30 fps clone of the current Zack D. Films short format; current pipeline `C:\Users\Narwal\Desktop\projects\remotion\power-bill` (Remotion + Three.js); local VoxCPM2 only; no AI image/video generation; no paid APIs.  
**Method:** public GitHub API + shallow clone into `C:\Users\Narwal\AppData\Local\Temp\opencode\t1-review\claude-animation-skills`; source read only. I did **not** run `install.sh`, `setup.ps1`, `render.mjs`, or any project code.

## Verdict

> **PARTIALLY USEFUL — borrow specific caption/VFX/material snippets; do not adopt the engine, render stack, install scripts, or its shot-cutting recipe.**

**Confidence:** **High** for repository identity, license, source structure and arithmetic from the example timeline. **Medium** for visual-quality judgement (based on official stills and a low-resolution GIF tile; engine not run). **Low / unverified** for claimed render speed, Windows end-to-end reliability, and untested 1080p output quality.

**One-line:** It is a real, coherent, MIT-licensed 1.6k-line Three.js **cartoon starter project wrapped in a Claude Code skill** — not a general procedural engine and not a thin prompt wrapper. Its caption sizing/chunking and a few impact/energy-flow shaders are genuinely reusable. Its armour-demo content, hard-cut 9-shot edit, single daylight sky, 720×1280 Playwright render, and Kokoro/-14 LUFS audio path are all wrong for Film 003.

---

## 1. Repository identity and facts

| Item | Verified value | Confidence |
|---|---|---|
| Owner / repo | `artemnovitckii` / `claude-animation-skills` | High |
| Canonical URL | **https://github.com/artemnovitckii/claude-animation-skills** | High |
| Skill folder (real) | https://github.com/artemnovitckii/claude-animation-skills/tree/main/skills/zach-d-films | High |
| Alias folder | https://github.com/artemnovitckii/claude-animation-skills/tree/main/skills/zach-3d-films — a 16-line pointer that redirects to `zach-d-films` | High |
| Standalone repo? | **None found.** `artemnovitckii/zach-3d-films` and `.../zach-d-films` return HTTP 404. It is a directory in a 16-style monorepo. | High |
| Created | 2026-11-01T02:53:31Z | High |
| Last push / latest commit | 2026-12-14T01:59:55Z; `e225238a715e5533c0c8f1579eb159a2b849760a` (14 Dec 2026, “Five new styles…”) | High |
| API `updated_at` | 2026-12-25T05:07:48Z (read at check time; metadata/stars, not a code push after 14 Dec) | High |
| Stars / forks / watchers | **3,840** / **573** / **27** (as of 05:08 UTC 25 Dec 2026) | High |
| Open issues / PRs | API open-issue count **10** = 4 open issues (`#12`, `#18`, `#23`, `#24`) + 6 open PRs (`#16`, `#17`, `#19`, `#20`, `#21`, `#22`). Several are spam/unrelated; `#12` is the substantive Windows-support thread. | High |
| License | **MIT** — “Copyright (c) 2026 Artem Novitckii”; GitHub detects `MIT` | High |
| Default branch / releases | `main`; no GitHub Releases or tags found | High |
| History / CI | 17 commits; no `.github/workflows`, no test suite, no `postinstall`; contributors: `artemnovitckii` (11) plus 3 one-commit contributors (including Windows/loopback-hardening PRs) | High |
| Repo size | Git reports 11,547 KB; mostly `docs/all-styles.gif` (8.69 MB) + demo WAV. Engine itself is **10 files, 86 KB, ~1,630 lines**. | High |

**Authenticity / misattribution check:** The repo is real and matches Artem Novitckii’s own site pages (`novitckii.com/resources/animation-skills/` and `/animation-styles/`), GitHub account (created 2019), and launch posts. It is explicitly a Claude Code skill set and is openly Claude-assisted — “AI-generated/misattributed” would be the wrong criticism. The README states the skills are **not affiliated with or endorsed by** Zack D. Films, Sony, EA, Roblox, etc., and include no game files/logos/footage. The “Zack D. Films” name is used as a style label only. Star/fork velocity is unusually high for a 7-week-old repo, but I found no evidence of fake attribution; that is an observation, not a fraud finding.

**Exact evidence links:**
- Repo: https://github.com/artemnovitckii/claude-animation-skills
- README at pinned commit: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/README.md
- Alias: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/skills/zach-3d-films/SKILL.md
- License: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/LICENSE
- Site: https://novitckii.com/resources/animation-skills/ and https://novitckii.com/resources/animation-styles/

---

## 2. What it actually does

**It is an agent workflow plus a template project, not an engine package.** `/zach-d-films/SKILL.md` tells Claude Code to copy `engine/` into a new folder, write `script.json`, create or take a voiceover, align words, replace `CAPTIONS`/`DURATION`, write one JS function per shot in `src/shots.js`, check stills, then render. The “generation” is Claude editing hand-written Three.js code; the runtime is deterministic frame-stepping.

### 2.1 Files that matter

| File | Lines | What it really is |
|---|---:|---|
| `skills/zach-d-films/SKILL.md` | 80 | Workflow, Windows instructions, file map, 8 steps, style rules. |
| `engine/src/shots.js` | 454 | **The edit + the whole armour demo**: `DURATION=29.49`, 34 `CAPTIONS`, one `FADES` dip, 9 shot functions, `SHOTS` array. Project-specific content, not a reusable scene library. |
| `engine/src/human.js` | 364 | One procedural base man built from capsules/spheres/lathes: skin-tone head, quiff, goatee, mouth/jaw/brow controls; outfits `vest`, `chainmail`, `plate`, `knight`, `archer`; `setPose` joint map. |
| `engine/src/props.js` | 279 | Pistol, first-person gun arm, morphing bullet, sword, shield, spiked mace, arrow, dynamic bow, wooden stand, `glowSprite`, GPU `sparks`, `streak`, **`rippleOverlay`** shader. |
| `engine/src/main.js` | 151 | Fixed 720×1280 renderer, PMREM softbox environment, `makeStage`, post chain (DOF → bloom → ACES output → vignette+grain), `window.renderAt(t)`, caption/fade DOM updates. |
| `engine/src/textures.js` | 141 | Seeded canvas textures: steel roughness/colour scratches, chainmail rings, wood, fabric, skin bump, radial glow. |
| `engine/src/anim.js` | 68 | Easings, `kf` keyframes, `cam`, `place`, subtle `shake`, two-bone `ikArm`. |
| `engine/src/materials.js` | 41 | Named physical/standard materials built on the canvas textures. |
| `engine/captions.py` | 35 | Groups word-timestamp JSON into 1–3-word caption chunks (max 18 chars), breaks at punctuation, avoids dangling small words; prints JS arrays. |
| `engine/index.html` | 32 | Caption CSS overlay, fade layer, debug HUD, import map. |
| `engine/render.mjs` | 64 | Loopback static server → Playwright Chromium → per-frame `page.screenshot()` PNG → ffmpeg pipe. |

**Total: 10 files, 86,104 bytes, ~1,630 lines.**

### 2.2 End-to-end pipeline

1. Claude copies `engine/` into a new project and links `kit/node_modules` (Windows uses a junction).
2. Voice: optional Kokoro local TTS or user recording → `audio/vo.wav`.
3. `kit/words.py` runs NVIDIA Parakeet (int8 NeMo transducer via `sherpa-onnx`), then `SequenceMatcher`-resnapshots heard words to script spelling; words missed by ASR get timestamps linearly interpolated between neighbours.
4. `captions.py` makes a flat `[start, text]` list; pasted over `CAPTIONS` in `shots.js`.
5. Claude writes shot functions in `shots.js`. Each `build({makeStage})` returns `{scene, camera, update(t)}`; `update` gets local shot time and may return `{dof, bloom, exposure}`.
6. `node render.mjs stills …` screenshots stills for review; `node render.mjs video silent.mp4 30` renders.
7. Manual final ffmpeg step scales **720×1280 → 1080×1920**, muxes the WAV, and applies `apad,loudnorm=I=-14:TP=-1.5` (AAC 192 kbps).

### 2.3 Actual technical implementation

- **Three.js usage:** real, idiomatic `three@0.169.0`; `WebGLRenderer` with ACES tone mapping, PCF soft shadows, `EffectComposer` + `RenderPass` + `BokehPass` + `UnrealBloomPass` + `OutputPass` + custom vignette/grain pass. PMREM environment is generated from a procedural scene with dark studio walls and emissive softbox panels (`main.js:41-58`), which is why armour/metal reads glossy.
- **Characters:** genuinely procedural, not imported models — lathe torso shells, spheres/capsules, per-frame joint rotations, a jaw group + mouth/brow/eyelid controls, 2-bone arm IK. But **one base sculpt** with one hairstyle/goatee; “outfits” only change armour and limb material. Not a character system for a cast.
- **Physics:** **No physics engine.** “Slow-mo impacts” are kinematic keyframes and analytic functions: bullet path and morph-target flattening, spark particles with initial velocity + `0.5*g*t²`, arrow translation into a plate, `THREE.Raycaster` to find the exact hit point/normal. “Red force ripple” is a procedural GLSL overlay mesh added as a child of the target geometry. It looks like force propagation; it does not deform or simulate anything.
- **Overlays/effects:** `glowSprite` (additive sprite), `sparks` (additive `Points`, seeded deterministic velocities), `streak` (open cylinder aligned between two points), `rippleOverlay` (fragment-shader noise rings + core). All operate on arbitrary meshes in principle.
- **Lighting:** hard-coded bright blue studio sky + bluish hemisphere + warm key directional (1536² shadow map) + cool rim + PMREM softbox env. Per-shot `sunDir`, `sun`, `shadowSize`; exposure/DOF/bloom returnable per frame. **No night/interior/volumetric/practical-light/IBL-HDRI system.**
- **Textures/materials:** all canvas-generated; no external image/model assets. £0 asset licensing; also limited realism/detail.
- **Captions/fades:** DOM overlay above the canvas (`#cap`, `#fade`), not WebGL. Caption changes are **direct text swaps**, no fade; the only fade is an optional dip to black. `CAPTIONS` is one global track independent of shots.
- **Render settings:** **720×1280**, 30 fps default, WebGL target 4× MSAA half-float, PNG screenshot per frame, libx264 `preset medium` CRF 17, yuv420p; no audio in the engine render. No motion blur in the renderer (only `BokehPass` DOF and bloom). The skill’s ffmpeg step upscales to 1080×1920 with Lanczos.
- **Remotion?** No. It is Playwright + custom HTML/Three.js, with a manual caption track. Our existing Remotion `Canvas3D.tsx` already renders native 1080×1920 with 4-subframe centred-shutter motion blur and integer accumulation, so the repo’s renderer is a downgrade for us.

### 2.4 Dependencies, install, OS support

- **Requirements:** ffmpeg, Node 18+, Python 3.9+ (voice needs 3.10–3.13), Google Chrome or Playwright Chromium.
- **npm (`kit/package.json`, lockfile present):** `three@0.169.0`, `playwright@1.49.1`, `@fontsource/montserrat@5.1.0`.
- **Other downloads:** GSAP 3.12.5 minified from cdnjs (no checksum); `hyperframes@0.8.34` via `npx --yes`; with `--voice`: unpinned pip `numpy scipy soundfile kokoro-onnx sherpa-onnx`, plus ~1 GB of Kokoro + Parakeet model files from GitHub release URLs (no checksum).
- **macOS/Linux:** `install.sh` symlinks every skill into `~/.claude/skills/` and calls `kit/setup.sh`.
- **Windows:** README says **only `/zach-d-films` has a PowerShell setup (`kit/setup.ps1`)** and quick skills were run from Git Bash; the rest is untested on Windows (`README.md:39-42`; issue `#12` is still open awaiting confirmation). `setup.ps1` installs ffmpeg via `winget` if missing, prefers installed Chrome, otherwise downloads Playwright Chromium. Windows support is community-contributed (PR `#13`, merged 6 Dec 2026).
- **The skill’s own recommendation:** “a working session, not one command”; “0.2 to 0.5 s a frame on a Mac” (`SKILL.md:18-19, 29`).

---

## 3. Output quality and claim check

### 3.1 What I could actually look at

- **Repo preview GIF:** `docs/all-styles.gif` — 940×1056, 40 frames at 100 ms = 4.0 s loop; 5×3 grid of all styles; the `/zach-3d-films` tile is only **188×176 px** (roughly 4 s sample: hero with mace → chest close-up with red concentric rings expanding across plate → captions). It is **not** the 29 s film and cannot support 1080p quality claims.
- **Official site stills:** https://novitckii.com/lib/animation-skills/zach-d-films.webp and https://novitckii.com/lib/animation-styles/zach-3d-films.webp (both 540×960; fetched 25 Dec 2026). They show a handlebar-moustached clay-like man in glossy plate armour, an arrow tip touching the breastplate, red hit glow, caption “arrows” / “at stopping”.
- **Not available:** the full 29.49 s MP4, its voiceover, any screenshot sheets, or benchmark logs. The engine ships with **no audio folder**; the skill says the example “ships without its voiceover, so you bring a voice” (`SKILL.md:18`). I found no full demo video in the repo or on the two official resource pages (they embed the WebP stills, not video).

### 3.2 Visual read

- **Looks like:** a bright, clean, stylised **mid-2010s mobile-game / Blender-primitives cartoon** — strong glossy metal from the PMREM softboxes, soft blue daylight, clean silhouette, readable action, simple readable captions. It is **not** a Zack D. Films-grade photoreal/stylised-cinematic look: face anatomy is primitive-sphere uncanny (bug eyes, separate moustache bars, flat skin, oversized jaw/cheeks); armour is a smooth lathe shell with a few bands; no cloth folds, hair strands, skin detail, real fingers, or facial performance. The ripple is visually dominant (concentric target-like rings) rather than physically integrated.
- **Would I use it for Film 003’s hero look?** No. I would use its effects/caption grammar only. The “power bill” film is a no-character technical-explainer variant, so the armour demo is not representative of our scene content anyway.

### 3.3 Claim check against source

| Claim / implication | What source shows | Status |
|---|---|---|
| “Three.js procedural engine” | Real Three.js project: primitives, lathe/tube/extrude geometry, procedural canvas textures, PMREM env, shaders. But 1.6k lines total and domain-specific to one armour reel. | **Partly true** — real but small starter, not a general engine |
| Procedural characters | One procedural base male, 5 armour/archer outfits, joint pose map + 2-bone IK; no face/hair/skin/body variants in core. Community `castfig` add-on exists separately. | **True but narrow** |
| Physics | None. Analytic kinematics, seeded particles, raycast contact, morph targets, overlay shader. | **False if literal; “physics-inspired” is fair** |
| Headless Chrome / Remotion | Playwright Chromium headless, not Remotion. | **Headless Chrome yes; Remotion no** |
| Captions timed to voice | Parakeet word timestamps → 1–3-word chunks → direct DOM swaps; example has 34 chunks, 75 words, 69.2 chunks/min, mean 2.21 words/chunk, first at 0.0 s, last ends 28.8 s = 0.69 s before end. Example CSS centre computes to **77.60% H**; 46 px em = 3.59% H, cap-height ≈2.5% H (typical Montserrat cap ≈0.70 em, not measured). | **True; genuinely close to 2026 caption statistics** |
| “0.2–0.5 s/frame” | Author claim only; no benchmark included, machine unknown, resolution 720×1280. | **Unverified** |
| “Finished 29 s example” | All 9 shot functions and 29.49 s timeline exist; no voiceover/silent MP4 in repo. | **Code yes; finished video/audio not included** |
| “1080×1920” | Built/rendered at **720×1280**; upscaled in final ffmpeg. | **Misleading if read as native 1080p** |
| “Works on Windows” | `setup.ps1` + Windows notes + merged PR #13; README explicitly says only `/zach-d-films` has this, rest untested; maintainer still asks for confirmation in issue #12. | **Partial / unverified** |
| “Use your own voice or free built-in” | Kokoro ONNX + Parakeet via `--voice` (~1 GB). Free/local. | **True; but violates our VoxCPM2-only constraint if used** |
| “No paid APIs / no external assets” | Engine uses no paid APIs, no AI image/video generation, no external textures/models. Installer uses `npx`, pip, GitHub downloads. `stick-figure` side has an optional ElevenLabs script, not used here. | **Mostly true for zach engine** |
| License/affiliation | MIT; explicit disclaimer not affiliated with Zack D. Films. | **Confirmed** |

### 3.4 Fit against the 2026 reference findings (critical mismatch)

From our research `07-frame-level-motion-captions.md` §0: 2026 refs have **31.9 composition changes/min** (p10–p90 26.7–35.6), **98.7% non-hard** (95.8% fast continuous reframes, 2.5% brightness-extreme/dark-impact, 0.4% dissolve) and only **1.3% hard cuts**. The synthesis targets **17 stages + 8 named internal reframes = 25 changes over ~44.9 s (33.4/min)** and **0–1 hard cut**.

The `/zach-d-films` example and instructions point the opposite way:

- `SHOTS` = **9 shots / 29.49 s** → 8 scene boundaries = **16.3 boundaries/min**. **7 are visible hard cuts; 1 is a dip to black** (`FADES = [[6.02, 6.2, 6.3, 6.46]]` spans the 6.25 s boundary). That is **≈14.2 hard cuts/min**, vs a 2026 reference hard-cut rate of ~0.4/min.
- Inside each shot, camera work is mostly a single slow `easeInOut` push/pan, with a tiny sinusoidal handheld offset (`shake` amplitude 0.006). There is **no transition/reframe system, no whip/snap helper, no motion blur, no shot-to-shot continuity**. The GIF confirms a slow push-in across the ripple shot.
- `SKILL.md:62` explicitly advises: **“Plan a shot every 2 to 4 s (8 to 10 for 30 s, 3 for 10 s), cutting on caption beats… Quick cuts on caption beats; one dip to black on the ‘But’ turn.”** Following that recipe recreates the exact old Film 003 failure mode identified in research (hard cuts, ~4–16 changes/min, static holds), not the continuous ~32/min reframing grammar.

**Implication:** the engine’s `kf`/`range`/`place` helpers could be used to code custom continuous reframes, but the repo does not ship this and its only worked example does not demonstrate it. Treat the edit guidance as **outdated / wrong for our target**.

Caption cadence is the pleasant exception: the example’s 34 chunks / 69.2 chunks/min / 2.21 words per chunk / direct swaps / 77.6% centre are in the same family as the 2026 reference (66.7 chunks/min, 2.50 words/chunk, 99.8% direct swaps, 77.5–78.4% centre). The chunker allowing 1-word chunks (5/34 here) and breaking immediately at punctuation needs adjustment for our 48–52-chunk, 2–3-word target, but the starting point is sound.

---

## 4. Usefulness for Film 003

| Film 003 need | What this repo provides | Verdict |
|---|---|---|
| Current-format edit rhythm (~32 changes/min, ≈0–1 hard cut) | Hard-cut 9-shot example; “shot every 2–4 s” instructions; slow camera drift only; no motion blur | **Does not solve; contradicts target. Do not use as edit model.** |
| Cinematic lighting for data hall / grid / night kitchen / map desk | Bright blue studio sky + softbox PMREM env + key/rim; per-shot exposure/DOF/bloom | **Mostly irrelevant.** Hardcoded daylight; no interiors, night, practicals, volumetrics. |
| Hard-surface detail: bill, ledger, monitor, turbines, pylons, racks, substations | No relevant props at all; only generic procedural material techniques | **Does not solve.** Scene must be built in our own shot kit. |
| Captions at 77.5–78.4% centre, 2.2–2.6% fill, direct swaps, 48–52 chunks | CSS at 46 px/1280, centre 77.6% (computed), Montserrat 700 white + shadow/stroke; direct swap; punctuation-aware 1–3-word chunker | **Useful starting values.** Port styling + chunk rules, tune to 2–3 words, no per-caption fade, keep our own timeline. |
| VFX for price spikes / power flow / auction-cap shock | `rippleOverlay`, `streak`, `glowSprite`, `sparks`, Raycaster contact helper | **Useful small kit**; port shaders/primitives selectively. |
| Procedural humans | One stylised base male + armour outfits; 2-bone IK/pose/mouth controls; optional unmerged `castfig` 3D add-on | **Low relevance** (Film 003 is the no-character variant). If a human is added, quality is below reference; use only as a quick stylised extra. |
| Voice / meaning of timing | Kokoro TTS + Parakeet word timestamps; captions pasted manually | **Do not use.** Violates VoxCPM2-only; keep our VoxCPM2 + alignment assets. Word-level array shape is trivial. |
| Audio mix / master | Muxes dry WAV only; `loudnorm=I=-14`, AAC 192k, no music/SFX bed | **Do not use.** Our target is −11 ±1 LUFS with continuous −16 ±3 dB bed under speech. |
| Render performance / GPU budget | 720×1280 PNG screenshot loop, 1536² shadow map, 4× MSAA HalfFloat composer target, DOF/bloom; scenes never disposed | **Do not adopt.** Existing Remotion `Canvas3D` already gives native 1080p + 4-subframe motion blur; this is 720p, no blur, unknown speed. |
| QA / gates (motion, flow, caption geometry, safe area) | None in the engine; quick skills have a contact-sheet helper only | **Does not solve.** Build our own QA (already in progress). |

### What it would save

- **~0.5 day:** a caption presentation/chunker starting point that is already closer to the measured 2026 caption spec than the current power-bill captions (`Inter 500`, 42 px, warm, 40-char cards, fade in/out).
- **~0.5–1 day:** a few compact, readable effect snippets (`rippleOverlay`, `streak`, `glowSprite`, seeded `sparks`, `surfaceHit`) for power-flow/price-shock visuals.
- **~2–4 hours:** optional lookdev patterns (procedural canvas roughness/bump, PMREM softbox panel env) if we need more metal/painted surfaces in the data hall.
- **Little else:** no story, no scene assets for energy/billing, no voice/audio solution, no transition system, no test harness.

---

## 5. Concrete borrow list (license-compatible, MIT)

MIT permits reuse/adaptation with copyright + permission notice. Three.js is MIT; Montserrat font files are SIL OFL 1.1 (keep OFL notice). Borrow small pieces, reimplement in TypeScript/React where needed, and record attribution in a `THIRD_PARTY_NOTICES` or source-header comment. No need to copy the repo or run its installer.

| Priority | Borrow | Source | Adaptation for Film 003 | Effort / confidence |
|---|---|---|---|---|
| **P0** | **Caption CSS + chunk logic** | `engine/index.html:7-16`; `captions.py:14-40`; `main.js:139-143` | Match metrics without copying WebGL: Montserrat 700 white, 46 px at 720p equivalent (≈69 px at 1080p; cap ≈2.5% H), centre 77.6% H, 2–3-word chunks, max 18 chars, break at punctuation, avoid dangling small words, **direct swap** no fade. Tune output to research gate 48–52 chunks / 134 tokens; allow 1-word chunks only for deliberate beats. Add near-black outline/soft shadow; don't claim exact font match (font unverified at 1080p). | <0.5 day · **High** |
| **P0/P1** | **`rippleOverlay` impact/contour pulse** | `engine/src/props.js:258-293`; usage `shots.js:230,253-256,268-282` | Port GLSL shader to a mesh-attached overlay on the bill, PJM map, or a metering surface; use sparsely as a “cap hits / rate shock spreads” accent. Verify triangle density and moiré at 1080p; tone down ring count 380→150–220 and alpha 0.88 as needed. | 2–4 h · **High** (code clear, visual already seen) |
| **P0/P1** | **Energy-flow and impact FX primitives** | `props.js:208-256` (`glowSprite`, `sparks`, `streak`), `shots.js:24-31` (`surfaceHit`) | `streak` for animated transmission-line energy pulses; `glowSprite` for meter/LED/hotspot blooms; seeded `sparks` (Points) for transformer/arc flashes; raycast `surfaceHit` for callout anchor points. Replace fixed `THREE.PointsMaterial` `toneMapped:false` colours if matching our grade. | 0.5–1 day · **High** |
| **P2** | **Procedural material/env patterns** | `main.js:41-58` (PMREM softbox env); `textures.js:31-65,119-140`; `materials.js` | Reuse only if our data-hall metal/painted-metal materials look flat: deterministic canvas roughness maps + tiny PMREM panel scene. Not a lighting solution; hardcoded blue sky must not be copied. | 0.5 day if needed · **Medium** |
| **P2** | **Actor rig (only if a human enters the film)** | `human.js:167-322`; `anim.js:58-74` | Could drape a stylised “homeowner” in the kitchen ending or a technician in the data hall. Base face is one specific caricature and looks uncanny; would need redesign for neutral/diverse cast. Optional community `castfig` (`cast3d.js`, MIT, 1 star, unmerged) adds bodies/outfits/skins/animals, but inspect separately before trusting. | 1–2 days if needed · **Low priority** |
| — | **Do NOT borrow** | `SKILL.md:53-80` edit recipe; `render.mjs`; `kit/setup.*`; `main.js` 720p renderer; `Kokoro/Parakeet`; ffmpeg `-14 LUFS`; armour props | Use own Remotion pipeline, own 17-stage/25-change edit, own VoxCPM2 audio, own QA gates. | — |

**Attribution wording if copied:** “Portions adapted from `artemnovitckii/claude-animation-skills` (MIT © 2026 Artem Novitckii), commit `e225238`.” If we copy `rippleOverlay` or other shader/JS blocks, include the MIT notice text in our third-party notices. Do not copy the “Zack D. Films” name into public marketing; it is an unaffiliated style label.

### Optional add-on note — `BarakBurger/castfig`

The README links a community character add-on, `https://github.com/BarakBurger/castfig` (MIT, 1 star, 0 forks, 7 commits on `master`; checked 25 Dec 2026). It offers `cast3d.js` with six builds, six outfits, six hairstyles, four beards, three glasses, eight skin tones, 20 hair colours, plus animal heads/pets, using the same joint map. It is **not merged** into the core repo (PR #9 closed unmerged) and I only read its README, not its code or renders. Relevant only if Film 003 adds characters beyond the core rig; do not treat it as vetted. Core engine remains the safer borrow.

---

## 6. Risks and caveats

### Security / supply chain — **Medium risk if installed; Low if read/cherry-picked**

- **Installer is the main risk:** `install.sh` symlinks the skills into `~/.claude/skills/` and runs `kit/setup.sh`; `setup.sh` runs `npm install` (pinned via `package.json` + lockfile) and an **unpinned** `pip install` (`numpy scipy soundfile kokoro-onnx sherpa-onnx`), curls GSAP from cdnjs **without checksum**, downloads ~1 GB model assets from GitHub release URLs without checksums, `npx --yes hyperframes@0.8.34`, and writes an IPv4 `sitecustomize.py` on the Python path for the install. `setup.ps1` **auto-runs `winget install Gyan.FFmpeg`** if ffmpeg is missing and installs the same unpinned Python packages. These are normal convenience-installer behaviours, not obviously malicious, but they are unnecessary for us.
- **Runtime engine is clean:** `render.mjs` binds to `127.0.0.1` and resolves static paths only inside the engine root (hardened by merged PR #7); no remote fetches in `main.js`, `shots.js`, or `props.js`; no telemetry/analytics; only subprocess is `ffmpeg` with fixed args. Browser code loads only local modules/fonts/audio.
- **No obvious exfiltration:** grep for network/eval/telemetry in the engine and kit found only the documented downloads and localhost server. No `postinstall` hook. npm dependencies are version-pinned with a lockfile; Python and GSAP/model downloads are not integrity-pinned.
- **Community/PR surface:** open PRs include a large unmerged “Reels production” branch (#16, 243 files) and #20 (214 files), plus open Windows fixes; issue tracker has spam. There is no CI or test suite. Don’t merge or run unvetted branches; pin `e225238` if cloning.
- **Recommendation:** never run the installer on our production laptop. Fetch individual files from the pinned commit, port manually, and keep our existing Remotion/Three stack.

### Technical/quality risks if adopted beyond snippets

- **Wrong platform:** Playwright + DOM captions vs our Remotion + React; 3D scene lifecycle cannot be reused without rewriting. Three.js 0.169 vs our 0.178; post-processing imports likely compatible but untested.
- **Memory/leaks:** `main.js` builds and caches every shot scene in `built` Map and never disposes geometries/materials; fine for 9 shots, riskier for a 17+ stage 1080p film in one page. Existing `Canvas3D` has explicit disposal.
- **Stateful shot workaround:** shot 7 mutates `relPos/relDir` and re-enters `this.update(TR - 1e-3)` for post-release random access; the skill itself warns not to copy that pattern. A CA-based renderer must be strictly pure in `t`.
- **Resolution/perf unknown:** 720×1280 PNG loop, `page.screenshot`, 1536² shadow map, 4× MSAA half-float composer target + DOF + bloom; claimed 0.2–0.5 s/frame has no machine or benchmark attached. Upscaling to 1080p softens output. No native motion blur.
- **Asset coordinates are centimetre-ish metres for a narrow 1.8 m subject:** camera/FOV tips (`fov 34–40`, bullets 0.02–0.1 units) are not transferable to bill/map/data-hall staging.
- **Mitigation:** cherry-pick maths/shaders, preserve attribution, unit-check shaders, rerun our own motion/caption QA gates.

### Brand/IP risk — Low

MIT covers code; the repo explicitly claims no game files/logos/footage and no affiliation with Zack D. Films. The style label in our private build is fine, but don’t publish as a Zack D. Films product or reuse the wordmark. Fonts are OFL; keep their notices.

---

## 7. Bottom line for Film 003

**Verdict: Partially useful (6.5/10 as a reference/toolkit; 2–3/10 as a drop-in engine for Film 003).**

- **Use it for:** (1) caption typography/placement/chunker starting point and direct-swap behaviour; (2) the `rippleOverlay` shader and compact `streak`/`glow`/seeded-`sparks`/raycast-contact helpers for energy-flow and “rate shock” moments; (3) optional procedural roughness-map + PMREM softbox pattern.
- **Do not use it for:** edit rhythm (its hard-cut 9-shot example and “shot every 2–4 s” instructions directly contradict the measured ~32 continuous changes/min, ≈0–1 hard-cut target), hero characters, cinematic lighting, scene content, render pipeline, voice generator, audio master, or installer.
- **What remains unsolved by this repo:** essentially all of Film 003’s actual visual world (bill, data hall, PJM map, auction clock, monitor ledger, law document, night kitchen), its 17-stage/25-change continuous camera grammar, final-grade lighting/materials, native 1080p motion-blurred rendering within the 16 GB / RTX 3060 6 GB budget, and its audio/caption gate QA. Those still have to come from our own pipeline and research spec.

**Confidence in verdict:** High that the repo cannot serve as the Film 003 base; Medium-positive on the specific borrow list (based on reading full engine source and inspecting official stills, not on a test render). A cheap next step, if desired, would be a 2-hour spike: port the caption CSS/chunker and `rippleOverlay` into `power-bill` and inspect one 1080×1920 frame; do **not** import the installer or renderer.

---

## Appendix — evidence index

**Primary repo (pinned to `e225238a715e5533c0c8f1579eb159a2b849760a`):**
- README: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/README.md
- Skill instructions: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/skills/zach-d-films/SKILL.md
- Timeline/example: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/skills/zach-d-films/engine/src/shots.js
- Character rig: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/skills/zach-d-films/engine/src/human.js
- Effects: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/skills/zach-d-films/engine/src/props.js
- Renderer/post: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/skills/zach-d-films/engine/src/main.js
- Headless runner: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/skills/zach-d-films/engine/render.mjs
- Caption CSS: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/skills/zach-d-films/engine/index.html
- Caption chunker: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/skills/zach-d-films/engine/captions.py
- Setup scripts: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/kit/setup.sh · https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/kit/setup.ps1
- Word timing: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/kit/words.py
- Preview GIF: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/docs/all-styles.gif
- License: https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/LICENSE

**Official web evidence (checked 25 Dec 2026):**
- https://novitckii.com/resources/animation-skills/
- https://novitckii.com/resources/animation-styles/
- https://novitckii.com/lib/animation-skills/zach-d-films.webp (540×960)
- https://novitckii.com/lib/animation-styles/zach-3d-films.webp (540×960)

**Local research used for fit assessment:**
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-24-reference-study\05-synthesis-film003-rebuild-spec.md` (TL;DR items 6, 8, 10, 12–15; §4.1 gates; 17 stages/25 changes; caption and audio targets)
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-24-reference-study\07-frame-level-motion-captions.md` (§0 TL;DR items 1, 7–12; caption geometry/timing)
- `C:\Users\Narwal\Desktop\projects\remotion\power-bill\src\components\Captions.tsx`, `src\theme.ts`, `src\components\Canvas3D.tsx` (current pipeline baseline)
- Local read-only clone and extracted preview crops: `C:\Users\Narwal\AppData\Local\Temp\opencode\t1-review\` (working artifacts only; not part of the review deliverable)

**Limits of this review:** no code executed, no install performed, no full demo video watched, no 1080p still rendered, no Windows/RTX 3060 performance measurement, no legal advice. Star/fork/open-issue counts are as of 25 Dec 2026 05:08 UTC and change quickly.
