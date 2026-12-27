# T2 - Tool review: `joshpocock/explainer-3d` ("Blender + AI Hybrid") for Film 003

**Review date:** 2026-12-25
**Reviewer:** T2 (tool-review subagent)
**Repository reviewed:** <https://github.com/joshpocock/explainer-3d>
**Commit reviewed:** `35778125e9003ee04159aa31952ea9ada0d4442d` (2026-12-12; only commit on `main`)
**Local snapshot:** shallow clone at `C:\Users\Narwal\AppData\Local\Temp\opencode\t2-review\explainer-3d`; source was read statically, **not executed**.
**Verdict:** **Partially useful - reference and engineering-idea source only; do not adopt it as Film 003's renderer, style authority or workflow.**

**Confidence at a glance**

| Question | Confidence | Basis |
|---|---|---|
| Is the repo real and correctly attributed? | **High** | GitHub API, clone + commit author, owner profile, YouTube oEmbed |
| What does it actually automate? | **High** | Full read of README, SKILL.md, 14 Python files, references, examples |
| Does it match the 2026 Film 003 target? | **High** | Direct comparison with fresh studies 05 and 07; source constants checked |
| How good are its outputs? | **Medium-High** | Author's own blind-review numbers, small low-res demo assets, no independent users |
| Blender render time on RTX 3060 6 GB / 16 GB | **Low-Medium** | No local Blender install, no full 1080p benchmark in repo; extrapolated from repo and sibling repo |
| Would scripted Blender beat our Three.js look ceiling? | **Low / untested** | Renderer capability is plausible on paper; this repo does not demonstrate it |

---

## 1. Verification and provenance

**Verified on 2026-12-25 via GitHub REST API and a shallow clone.**

| Field | Value |
|---|---|
| Owner / repo | `joshpocock` / `explainer-3d` |
| URL | <https://github.com/joshpocock/explainer-3d> |
| Description | "Free Claude skill: turn a what-happens-if question into a vertical 3D explainer Short" |
| Created | 2026-12-12T23:23:24Z |
| Latest commit | 2026-12-12T23:23:13Z (`35778125e9003ee04159aa31952ea9ada0d4442d`), author Josh Pocock `<josh@executivestride.com>` |
| Pushed / updated | pushed 2026-12-12T23:23:31Z; API `updated_at` 2026-12-22T00:57:10Z (no later push) |
| Commit count / branch / tags | 1 commit; only `main`; no tags |
| Releases / issues / PRs | 0 / 0 / 0 |
| Stars / forks / contributors | **1 star / 0 forks / 1 contributor** |
| License | **MIT** ("Copyright (c) 2026 Josh Pocock") |
| Size / language | 4,870 KB reported by API; ~5.2 MB working tree; Python |
| Topics | `blender`, `claude-code`, `claude-skill`, `explainer` |
| Account | `joshpocock` (Josh Pocock, Toronto; company ExecutiveStride.com; account created 2020-08-15; 63 public repos; 70 followers at read) |

**Sources:** [repository](https://github.com/joshpocock/explainer-3d), [repo API](https://api.github.com/repos/joshpocock/explainer-3d), [commit](https://github.com/joshpocock/explainer-3d/commit/35778125e9003ee04159aa31952ea9ada0d4442d), [owner profile](https://github.com/joshpocock), [owner repo list](https://api.github.com/users/joshpocock/repos?per_page=100), [README](https://github.com/joshpocock/explainer-3d/blob/main/README.md), [LICENSE](https://github.com/joshpocock/explainer-3d/blob/main/LICENSE).

**Attribution checks**

- **Real and correctly attributed.** Commit author, README ("Made by Josh Pocock", links to Stride AI Academy), repo owner and the demo video agree. YouTube oEmbed for <https://www.youtube.com/watch?v=Pu-XgczUtD8> returns title *"This Free Claude Skill Builds Zack D Films Style 3D Explainer Shorts"* and author *Josh Pocock* (`@joshfpocock`).
- **"Blender + AI Hybrid" is not the repo's own label.** The repo calls itself **Explainer 3D** and offers **two separate routes**: a free local Blender route and a paid external AI route. It is not a per-pixel hybrid pipeline. The phrase better describes the wider Josh Pocock skill family, especially the sibling repo [`joshpocock/blender-director`](https://github.com/joshpocock/blender-director), where Claude drives Blender through an MCP connector.
- **Not affiliated** with Anthropic, the Blender Foundation, ElevenLabs, OpenAI, Poly Haven or any video-model maker (README fine print).
- **No independent validation yet.** One commit, one star, no forks/issues/PRs/releases, and all quality claims are the author's own (see §3). It is a real, coherent, freshly published project, not a fake repo; it is also not a battle-tested tool.

**Related account / sibling repos**

| Repo | What it is | Relevance to Film 003 |
|---|---|---|
| [`joshpocock/blender-director`](https://github.com/joshpocock/blender-director) | Claude skill that writes a `toybox.py` `bpy` scene script and drives Blender through Blender Lab's MCP bridge; 40-65 word story Shorts, one shot per line, ElevenLabs optional; MIT; 1 star / 0 forks at read; created 2026-12-12, last push 2026-12-13 | Closer to a true "Claude + live Blender" hybrid. Adds MCP add-on, online access and AI-written live Blender code (its own setup doc quotes Blender Lab's warning that this runs code "with no guards"). Not a current-Zack visual match either. |
| [`joshpocock/ink-diorama`](https://github.com/joshpocock/ink-diorama) | "built entirely in code. No AI video" animated story Short; flat cartoon characters, gliding camera, day-to-night arc; MIT; 0 stars | Sibling code-only animation skill, different style; not reviewed in depth. |
| `joshpocock/whiteboard-video`, `faceless-story-engine`, `collage-explainer`, `video-jury` | Other free Claude skills for different formats | Not Film 003 candidates. |

The related-account metadata for `blender-director` came from the same 2026-12-25 read of the owner repo list; its README and `references/connector-setup.md` were read raw. `strideaiacademy.com/r/explainer-3d` is a client-rendered guide page; a plain fetch returned only the generic library shell, so it was not used as primary evidence.

---

## 2. What the repo actually is and automates

**One-line answer:** a **Claude Code skill** - Markdown instructions plus standard-library Python wrappers and **one ~35 KB (34.9 KB git blob, ~858 lines) `bpy` scene template** - not a standalone prompt-to-video engine or a general Blender scene builder.

**Contents (13 Python files in `scripts/` + `blender/`, ~147 KB of Python; 30 unit tests):**

- `SKILL.md` - the orchestration prompt/workflow Claude follows (9 steps).
- `scripts/`: `doctor.py`, `selftest.py`, `check_script.py`, `make.py`, `voice.py`, `plan.py`, `render.py`, `ai_plan.py`, `sound.py`, `compose.py`, `review.py`, `_common.py`.
- `blender/scene_template.py` - the entire Blender-side implementation (one file, 34,915 bytes / ~858 lines).
- `references/`: `five-rules.md`, `script-formula.md`, `ai-route.md`, `scene-guide.md`, `voices.md`, `blind-review.md`.
- `scenes/`: `grape` (Blender + AI example), `shrimp` (AI-route example, with cost receipt and exact prompts), `starter`.
- `examples/`: two animated GIF previews and two contact-sheet JPGs.
- `fonts/Poppins-ExtraBold.ttf` + OFL license; `tests/` with 30 pure-Python unit tests and three only-text "saved runs" (no voice, render or paid call).

### 2.1 The two routes

| | Blender route | AI route |
|---|---|---|
| Cost claim | "Free" (code and Blender), plus your time; voice is your own recording or paid ElevenLabs | "Under $20 a Short on a yearly plan", ~400-500 credits; grape ~400 credits / ~$9-34; shrimp 464 credits / ~$10-40 |
| What runs where | Local `blender -b --factory-startup -P blender/scene_template.py` renders JPEG frames; ffmpeg composes | `ai_plan.py` only **writes prompts and a shot plan**; the user runs external image + image-to-video models (ChatGPT image, Seedance 2.5 in examples) and saves files; `compose.py --shots` edits them |
| Inputs | One `scene.json` (subject, setting, devices, shots) + `plan.json` + voice/word timings | One `ai.json` + `plan.json` + voice/word timings + externally generated `s1.mp4...` |
| Output | 1080x1920 H.264/AAC mp4 with captions and sound | Same, from generated shots |
| AI dependence | **No AI calls in `scene_template.py`/`render.py`**; LLM (Claude) is used to author script/scene in the intended workflow | **Fully AI-generated visuals**; banned for Film 003 |
| Status evidence | Grape preview GIF (9 s, 240x426) uses a 3D grape generated from a photo + CC0 microwave that are **not included**; template's own test frames are primitive shapes | Shrimp preview GIF (12 s, 216x384), frames strip, exact prompts and cost receipt included |

### 2.2 What the "one prompt" experience really is

- **Not a single API call or standalone CLI `prompt -> video`.** `scripts/` contains no LLM call and no scene-generation model.
- In Claude Code, `/explainer-3d <question>` starts a **multi-turn agent workflow**: Claude checks facts in two sources, writes a 60-70 word script, **asks the user to approve the first sentence**, asks which route and voice to use, authors `scene.json` or `ai.json`, and runs helper scripts.
- `make.py all <job> --wav take.wav` chains script check -> voice/timings -> plan -> Blender render -> sound -> compose. It starts from an **existing job folder** (`scene.json`/`script.txt`), not from a question.
- **Voice has no local TTS.** `voice.py` accepts your own recording (`--wav`, e.g. could be fed a pre-rendered VoxCPM2 WAV) or calls ElevenLabs (`--elevenlabs`; paid API, key in env). Otherwise `--no-voice` uses pre-existing timings. It also **cuts all pauses longer than 0.30 s down to 0.30 s** by default, which would erase Film 003's two storyboarded 0.4 s pauses unless disabled/reworked.
- The AI route produces **prompts, not video**. A human must run the paid image/video tools and bring the shots back.
- Therefore: **as shipped, it is best described as rules + helper scripts + one fixed Blender template.** The "one question in, mp4 out" claim only holds inside the full Claude Code agent workflow, with human gates, a voice input, and (for the AI route) external paid services.

### 2.3 What `blender/scene_template.py` actually builds

- Fixed one-scene "toy studio": a saturated ground plane; optional open-front `chamber` shell; **one subject** (`sphere`, `capsule`, `box`, `cylinder`, `split-sphere`, or imported `glb`); optional devices/effects (`glow`, `arcs`, `flame` volumetric, `rings`, `beads`, `xray`, `arrow`, `atoms`); four fixed area lights scaled around the subject.
- One camera per shot + aim target, **keyed on every frame**; moves: `push`, `pull`, `orbit`, `drift`, `whip`, `rise`, `crash`; smooth/shallow DOF default f/2.8.
- Renderer: **EEVEE Next** (or EEVEE fallback), raytracing `SCREEN`, shadows, fast GI, volumetric tile 4 / 64 samples, motion blur shutter 0.5, Standard view transform, compositor bloom (Glare threshold 2.5, strength 0.18, size 0.45), JPEG quality 92. Not Cycles.
- Resolution hard-coded 1080x1920 base, `resolution_percentage = --scale` (default **50% = 540x960**; true 1080p requires `--scale 100`). FPS 30 (from plan). Frames go to `frames/<shot>/fNNNN.jpg` including handle frames (default `HANDLE = dissolve//2 + 2 = 4`).
- **Not supported:** people, animals, crowds, multiple locations/sets, character animation, physics/destruction, facial work, or arbitrary node graphs. README: "The Blender route cannot build people or animals." Scene variety is one subject + 3-5 devices on one colour.
- `compose.py` (Blender route): ffmpeg `xfade` linear dissolves (default **5 frames**), hard-swap captions drawn with `drawtext` using Poppins ExtraBold at `FONT_SIZE = 74`, `CAPTION_Y = 0.78`, white fill, 5 px black border, 6 px / 45% shadow, then H.264 CRF 17 + AAC.
- `sound.py`: code-generated pink-noise whoosh on every angle change, synthetic hit on crash, a synthetic 4-sine bed at `-9 dB`, mastered to `-12 LUFS` with loudnorm + limiter.

### 2.4 Dependencies and platform support

| Requirement | Detail |
|---|---|
| OS | Windows 11 or macOS stated; Windows 11 tested; Mac not yet run; Linux not in `doctor.py` install map |
| Python | 3.8+, standard library only |
| Blender | **4.2+**, tested on **5.2**; installed separately; no add-ons needed for `explainer-3d` |
| ffmpeg/ffprobe | Required; full build with `drawtext`, `xfade`, `loudnorm` |
| Optional | `faster-whisper` or `openai-whisper` for local word timing (local ASR models; faster-whisper path is CPU int8); `ELEVENLABS_API_KEY` for paid TTS |
| Disk | Repo says about 2 GB free; frames add more |
| Network | None in normal Blender route; `voice.py --elevenlabs` posts script to ElevenLabs; `doctor.py --fix` runs winget/brew installs |

---

## 3. Quality, evidence and self-reported results

### 3.1 Demo assets actually included

| Asset | What it shows | What it proves / does not prove |
|---|---|---|
| `examples/template-frames.jpg` (1080x480 strip) | Three 25% test frames (270x480) + one composed frame: split-sphere "grape" as glossy toy halves, arcs, beads, teal ground, large caption | What the template itself renders: clean, colourful, **very simple/toy-like**, minimal material/lighting detail |
| `examples/grape-preview.gif` (2.5 MB, 240x426, 9 s) | Blender grape route v4 with custom grape + microwave, captions | Better-looking than test frames, but README says the generated grape and CC0 microwave are **not included**; a 9 s low-res GIF, not the full Short |
| `examples/shrimp-preview.gif` (2.0 MB, 216x384, 12 s) and `examples/shrimp-frames.jpg` | Near-photoreal AI-route shrimp shots, 7 frames | Shows the **AI route**, not Blender; generated with Seedance 2.5 + ChatGPT image model |
| `scenes/grape/words.json`, no audio | Word timings only | No voice, no full mp4, no 1080p render in repo |
| `selftest` | 3 frames at 25% (270x480) + a 4 s clip assembled from those 3 stills + synthetic AI-route test clips | Proves tool plumbing, not motion quality or 1080p performance |
| `tests/outputs/*` | Three script/plan/SHOTS/FACTS text sets | Text planning only; "No voice, render or paid call" (README) |

### 3.2 Author's own blind-review scores (README / `references/blind-review.md`)

| Candidate | Style match | Survives feed | Render quality | Clarity |
|---|---:|---:|---:|---:|
| Real reference Short (story) | 5 | 5 | 6 | not scored |
| Real reference Short (explainer, same channel) | 3 | 4 | 3 | not scored |
| **Grape, AI route** | 4 | 5 | **6** | 6 |
| **Grape, Blender route (best of 4 rounds)** | 4 | 5 | **3** | 5 |

- This is refreshingly honest self-reporting, and the control-test idea is good methodology. It is **not independent**: one candidate, author-run, two controls, no raw answer files or reviewer IDs in repo.
- README's own conclusions: "**The Blender route looks like toys.** Captions, camera moves, colour, pacing and the hook passed every review. Materials, light through the subject and realistic models failed every review." "One real model is not a fix by itself... A realistic model next to simple shapes reads as mixed." "Cannot build people or animals."
- The "five rules" are measured from **three public Shorts** ("two explainers about 30 s each and one 56 s story") and explicitly "a strong hint, not a law." That is a much thinner and older/different basis than our 12-clip frame-accurate 2026 study 07.

### 3.3 Engineering quality

**Positives:** clean, readable, no obfuscation; small stdlib scripts; 30 unit tests; explicit `--help`; no hidden telemetry; `blender -b --factory-startup` (no user add-ons); defensive fallbacks for Blender versions; non-overwriting versioned outputs; good failure messages; honest README; author/sibling reports show plausible EEVEE throughput for simple toy scenes (not Film 003-grade sets).

**Gaps:** full 600-frame template render never timed ("A full 600 frame render of this template has not been timed yet"); full 1080p render not timed; the only polished Blender preview relies on assets not in the repo; no Windows CI/test log; no independent reviews; caption/sound constants are from a thin 3-clip sample and, as §4 shows, disagree with our 2026 measurements.

---

## 4. Fit against the Film 003 target (05 / 07)

Fresh research read: [`05-synthesis-film003-rebuild-spec.md`](../2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md) and [`07-frame-level-motion-captions.md`](../2026-12-24-reference-study/07-frame-level-motion-captions.md). Film 003 target: **44.9 s, 1080x1920, 30 fps, 134 tokens, 10 sentences, 4 core turns, 17 stages + 8 internal reframes = 25 composition changes (~33.4/min), 98.7% non-hard (95.8% fast continuous reframes), 48-52 caption chunks (2-3 words), near-continuous caption track, deliberate no-character technical variant, no AI assets, VoxCPM2 only.**

| Dimension | Repo default / rule | Film 003 target (05/07) | Fit |
|---|---|---|---|
| Length / script | 60-70 words, 20-23 s, 5-beat result-first; "Now, this is because"; no questions; numbers as words; `check_script.py` | 134 tokens, 44.9 s, 10 sentences, mean 13.4 words, 4 core turns (So/Because/But/Then), **one question allowed/used**, 3 numeric sentences with exact figures on screen | **Mismatch.** A 134-word script fails `check_script.py` length. Do not use its formula/checker as style authority. |
| Transition grammar | "Dissolve, don't cut": linear **4-9 frame cross-dissolve** between angles; new angle every 1.5-2.8 s | 31.9 changes/min; **95.8% fast continuous snap reframes, 2.5% dark-impact, 0.4% dissolve, 1.3% hard cut**; 25 changes, 0-1 hard cut | **Direct conflict.** Its default dissolves would push us back toward old-style grammar. |
| Captions | `compose.py`: Poppins ExtraBold **74 px** at 78% H, white + 5 px black border + soft shadow, hard swaps; 1-5 words, chunker breaks around 3-4 words | 66.7 chunks/min, median **2 words** (mean 2.5, p90 4), 48-52 chunks for 134 tokens; fill height **2.22-2.58% H**, envelope 2.93-3.16% H, centre 77.5-78.4%, white + near-black outline + soft shadow, direct swaps | **Partly right grammar, wrong constants.** 74 px Poppins rendered statically here gives ~80 px ink height for mixed-case lines = **~4.2% H** (~4.7% with border/shadow), roughly **1.7x too tall** vs 2.2-2.6% fill (target implies ~43-49 px fill, ~42-46 px font size for this face). Chunk length is also too long. 78% centre, colour/outline/shadow and instant swaps are right ideas. |
| Sound | Synthetic bed at `-9 dB`, target **-12 LUFS**, whoosh on every angle change, hit on crash, 4-9 effects/min | Pause floor **-16 ±3 dB rel. speech** (15.8 dB below speech), master **-11 ±1 LUFS**, **0 confirmed pause SFX**, no high-frequency whoosh; two low-frequency turn accents + optional soft sweep as proposal; tail rules | **Not compliant.** Replace entirely with our measured sound design. |
| Voice | Own WAV or paid ElevenLabs; pauses >0.30 s cut to 0.30 s; timings via Whisper/estimate | Local **VoxCPM2 only**, two storyboarded 0.4 s pauses, exact sentence timing; no paid APIs | **Need adapter/rework.** Can feed a VoxCPM2 WAV into `--wav` only if pause-cutting is disabled/replaced and timings come from our pipeline. Never use ElevenLabs. |
| World / characters | One subject, 3-5 devices, one studio/chamber; examples use ~10 shots over 20 s; **no people/animals, no multi-location** | Deliberately no-character technical variant, but needs 17 stages across data hall, PJM map, auction/ledger desk, law document, home bill, kitchen/night exterior; rich industrial/technical detail | **Template far too narrow.** No-character is not the blocker for Film 003; the missing multi-set world-building and detail is. |
| Evidence base | 3 public Shorts; 7-shot AI cost example; 4 review rounds self-run | 25-clip corpus, 12-clip frame-accurate motion/caption study, 24 TTS clips | **Much weaker basis; do not import its numbers.** |

**Conclusion of fit test:** the repo is aimed at a different product (20 s, one-subject, toy-like "what happens if" Shorts for vertical Shorts channels) than current 2026 Zack D. Films-style vertical narrative/technical explainers. Its five rules and defaults would move Film 003 backward on transitions, caption size/cadence and sound.

---

## 5. Film 003 feasibility: scripted Blender vs hand-coded Three.js

### 5.1 Is a scripted Blender pipeline compatible with "hand-coded only, no AI generation"?

- **The Blender route's render code is genuinely non-AI/hand-coded.** `blender/scene_template.py` + `render.py` + `compose.py` are local, scripted Python/bpy/ffmpeg. No image/video/TTS model is called. This part is compatible in spirit.
- **The repo as a whole is not a clean "no-AI" dependency.** Its default user flow is a Claude Code skill; the headliner "looks real" route is external AI image+video generation; its optional "better" voice is paid ElevenLabs; its review workflow asks for fresh Claude subagents as judges; its README recommends image-to-3D GLBs as a visual upgrade. For Film 003, only isolated code ideas (or an explicitly stripped, self-written `bpy` script) are usable.
- **Policy change still required.** 05's fixed constraint names "Three.js/Remotion/Python/numpy" and the prior Filmcraft rule was "no Blender, no AI assets." A scripted Blender path should be approved by the producer as a deliberate renderer exception/pilot, not slipped in under "Python".
- **Verdict on compatibility:** *a from-scratch, code-only Blender pipeline* can satisfy hand-coded + no-AI-generation + no-paid-API; *adopting this repo as-is* does not, because of its AI-first workflow and asset advice.

### 5.2 Could scripted Blender beat Three.js on lighting/detail (the 65-75% ceiling)?

**On capability, possibly for some shots; this repo does not prove it.**

- Blender's genuine advantages: offline **EEVEE Next** (raytraced screen-space reflections/refraction, global illumination approximation, soft area shadows, volumetrics, DOF, motion blur, compositor bloom/glare, filmic/AgX view transforms) or **Cycles** path tracing (true GI, caustics, physically based SSS, accurate reflections/volumetrics). `bpy` gives full procedural control of geometry, modifiers, geometry nodes, shaders and compositor. For hard-surface industrial interiors, night/volumetric lighting, glass/water/emissive materials, depth of field and motion blur, this is a deeper renderer than headless Three.js/WebGL, where we hand-build approximations.
- But the **repo's template is not that pipeline**: it is EEVEE only, four area lights, Principled BSDF + noise mottle, fixed simple shapes, one set. Its own blind review gave render quality **3/10** and said materials/light realism failed every round. It cannot build people/animals; it has no multi-room world, no volumetric light shafts beyond a small flame volume, no asset kit for racks, pylons, houses, maps or bills.
- **The 65-75% ceiling is an untested forecast**, not a measured Blender-vs-Three.js result. Renderer choice mostly affects the materials/lighting/depth slice; our largest gaps are content density, choreography/reframes, art direction and pipeline reliability. A custom Blender pipeline could plausibly add meaningful polish on the hardest night/volume shots, but that is `[interpretation, untested]`; it could also lose points by looking "toy/CG" unless sets/materials are built to a much higher standard.
- **On our RTX 3060 6 GB laptop within the 60-minute Film 003 render budget, Cycles is unlikely to be practical at 1080x1920 30 fps without aggressive compromises.** EEVEE Next is the only realistic Blender route, and its visual lead over a well-crafted Three.js look is smaller and unproven. A hybrid (Blender only for 2-3 hero shots, Remotion/Three.js for the rest) adds two-pipeline integration cost and style-matching risk.

### 5.3 Render/time budget on RTX 3060 6 GB / 16 GB RAM

**Frame count:** 45 s x 30 fps = **1,350 base frames**. Repo's handle-frame logic adds `2 x HANDLE` per shot (default 8 frames with dissolve 5): about **1,486 frames for 17 shots** or **1,550 for 25 shots**, before retries. If Film 003 uses no cross-dissolves, handles can be reduced; budget at least ~1,350 frames.

| Path | What we know | Implied 45 s cost (1,350 frames) | Assessment |
|---|---|---|---|
| Repo's own template | Full 600-frame render **not timed**; the scene it was built from took ~5 min at **720x1280** split across two Blender processes; selftest 3 frames at 25% = 26.8 s idle / 194 s busy GPU; suggests test frames ~2-4 s each at 25% samples 8 | At 1080p, roughly **30-90+ min** (estimate only) | No solid benchmark; detailed sets will be slower. Must be measured. |
| EEVEE Next, sibling `blender-director` (toy 189-object 1080x1920 example) | **~1.3 s/frame alone, ~3.4 s/frame with GPU shared** (README; different machine/scene, same author) | 1.3 s/frame = **29 min**; 1.5 s/frame = **34 min**; 2 s/frame = **45 min**; 3.4 s/frame = **77 min**; 5 s/frame = **112 min** | Plausible inside 60-min target only at **<= ~2.2 s/frame**; detailed 1080p sets with heavy raytracing/volumetrics/high textures could blow it. Budget target in 05: <=1.5 s avg, <=2.0 s hard. |
| Cycles path tracing | Not used or benchmarked in repo. On a 6 GB RTX 3060 Laptop, 1080x1920 path tracing with denoise is commonly seconds-to-tens-of-seconds/frame depending on scene (not measured here) | Illustratively 5 s/frame = **1.9 h**; 10 s = **3.75 h**; 20 s = **7.5 h** | **Not compatible with a 60-min final render** at useful quality; possible only for short hero inserts at low samples/resolution, or as look-dev, not the full film. |
| VRAM / RAM | Film 003 budget: VRAM <=5.5 GB, RAM <=12 GB; VoxCPM2 alone peaked 6,214/6,441 MB VRAM in pilot | 6 GB VRAM is tight for 1080p with high-res textures, high poly counts, raytracing + volumetrics; 16 GB RAM is workable; **do not run VoxCPM2 and Blender concurrently** | Risk on detailed multi-set scenes; keep textures <=2K, instance repeats, limit volumetrics/raytracing. |
| Disk | 1,350-1,550 JPEG frames q92 at 1080x1920 (~0.3-1.0 MB each estimate) = **~0.5-1.6 GB**; PNG/EXR higher | Within 15 GB budget | Not a constraint. |
| CPU/post | captions/audio/ffmpeg encode in repo: 4 s clip in seconds; AI-route edit of 6 shots 25 s on author machine | Minutes | Not a constraint; Remotion/ffmpeg can handle captions separately. |

All times above are **estimates/extrapolations**, not measured on our laptop. The repo supplies no 1080p full-template render; the sibling 1.3 s/frame is a *simple toy world*, not Film 003's 17 dense sets. A pilot measurement is mandatory before any pipeline decision.

### 5.4 Local machine check (2026-12-25)

- `python` 3.11 present; **Blender and ffmpeg/ffprobe are not installed** on this laptop.
- `nvidia-smi`: **NVIDIA GeForce RTX 3060 Laptop GPU, 6144 MiB**, driver 610.47, idle (0 MiB used at check).
- Consequence: no local pilot was run; this review is static/remote-evidence only. Installing Blender/ffmpeg would be a new system dependency and was out of scope.

---

## 6. Security, dependencies and licensing

### 6.1 Static security read (no code executed)

| Item | Finding |
|---|---|
| Obfuscation / telemetry / unexpected network | None found. Static scan of all `.py`: only outbound network call is `voice.py` -> `https://api.elevenlabs.io/...` when `--elevenlabs` is explicitly selected; API key read from env and sent as header |
| Subprocess use | `subprocess.run`/`Popen` with argument lists, `shell=False`; calls expected local `blender`, `ffmpeg`, `ffprobe`; `doctor.py --fix` invokes **winget/brew system installs** (do not run automatically) |
| `make.py all` | Runs check/voice/plan/render/sound/compose; writes inside job folder; versioned outputs; `write_captions` deletes/recreates only `<job>/captions` |
| `render.py` / Blender | Headless `--factory-startup -noaudio`; good isolation from user add-ons. `scene_template.py` can import a user-supplied **GLB** via `bpy.ops.import_scene.gltf` - only load trusted GLBs; parser is part of Blender attack surface |
| `review.py` | No network; prepares contact sheets/briefs and parses local markdown answers; the "fresh reviewers" are human-directed AI subagents, so no automated API key use here |
| `ai_plan.py` | Pure local prompt/plan writer; no API calls; using its prompts in external image/video services is a data/cost/AI-policy decision |
| Claude skill | `SKILL.md` runs Claude Code with shell access; as with any skill, review before installing into `~/.claude/skills`. Do not run its one-line `doctor.py --fix` on our machine |
| `blender-director` (sibling, not this repo) | Uses Blender Lab **MCP bridge** with "Allow Online Access" and executes AI-written code in Blender; its own setup doc quotes the warning "runs code written by the AI inside Blender with no guards." Do not confuse with `explainer-3d`, which does **not** use MCP |

**Security rating for `explainer-3d`:** low-to-moderate. The Blender route (headless, factory startup, no network, static script) is reasonably contained; the main risks are system-installing `doctor --fix`, pasting a key/script into ElevenLabs, running untrusted GLBs, and the generic risk of an LLM-driven shell workflow. No malware indicators.

### 6.2 License

| Component | License | Implication for Film 003 |
|---|---|---|
| Repo code/docs | **MIT**, Copyright (c) 2026 Josh Pocock | Can reuse/modify with copyright + permission notice. Compatible with our internal project. |
| `fonts/Poppins-ExtraBold.ttf` | SIL Open Font License (`fonts/OFL.txt`) | Embeddable, including in video; keep OFL notice if redistributing font files. Our measured font is unverified; test against 2026 reference before choosing. |
| Blender | GPL (separate application) | Running Blender to render our own scenes does not license our video/scripts under GPL; no issue for internal render. Do not redistribute a modified Blender without complying. |
| Demo shrimp/grape outputs | Not explicitly licensed as assets; AI-generated with external models; custom grape/microwave assets not included | Do not reuse GIFs/frames/assets in Film 003. |
| AI route outputs / ElevenLabs | External terms/costs; **prohibited by Film 003 constraints** | Do not use. |

**License verdict:** code reuse is compatible (MIT/OFL), but the AI route and demo assets are out of bounds. Not legal advice.

---

## 7. Verdict and recommendations

### 7.1 Verdict: **Partially useful**

- **Not useful** as Film 003's production pipeline, style bible, or "single prompt" solution: wrong format, wrong transition/caption/sound grammar, toy-level template quality, AI-first workflow, no full 1080p benchmark.
- **Useful** as a compact reference implementation for *headless, scripted, non-AI Blender via `bpy`*, and for a few concrete engineering/review ideas. It is good raw material for an optional scripted-Blender pilot, not a drop-in upgrade.

### 7.2 Recommend: keep Three.js/Remotion as the Film 003 primary; optional isolated Blender pilot only

1. **Do not switch Film 003's main renderer now.** Continue the current Remotion/Three.js build against 05/07 gates. A late stack change to Blender would add a two-pipeline handoff, duplicate camera/choreography logic, create new VRAM/time risk, and delay the film without a proven visual gain.
2. **If the producer wants to test the renderer ceiling, run a narrowly scoped, hand-coded Blender pilot** (not this repo's skill):
   - Install Blender 4.2+/5.x directly from blender.org (not `doctor.py --fix`); use only official build, no add-ons, `--factory-startup`.
   - Build **2-3 hardest Film 003 shots only** (suggested per 05/03: data hall, map/ledger desk, night pull-back/kitchen), 1080x1920, 30 fps, ~2-3 s each (60-90 frames), EEVEE Next first, our VoxCPM2 audio/timings, captions kept in Remotion.
   - Measure real wall-clock **s/frame**, peak VRAM, peak RAM, disk, and subjective review vs the Three.js baseline. **Go criteria:** <=1.5-2.0 s/frame average, peak VRAM <=5.5 GB, total 1,350-frame extrapolation <=60 min, materially better look on the hardest stages, no AI assets, no paid APIs. Otherwise archive and stay on Three.js.
   - Explicitly avoid concurrent VoxCPM2 + Blender runs; TTS first, then render.
3. **Borrow ideas now (without adopting the repo):**
   - **Headless scripted `bpy` pattern:** `blender -b --factory-startup -P scene.py -- --job ... --scale ...`; JSON scene description in, frames out.
   - **Per-frame keyed camera rig** with a small vocabulary of eased moves (`push`/`pull`/`orbit`/`whip`/`rise`/`crash`) and one camera per shot. The idea is useful even if we rewrite it for our 25-change reframe grammar.
   - **EEVEE Next starting settings** in `scene_template.py` L776-811: raytracing/shadows/fast GI, motion blur 0.5, DOF, compositor bloom (threshold 2.5, strength 0.18). A sensible starting point only if we pilot Blender; measure cost.
   - **Review methodology:** control-test blind review (score 2-3 real 2026 Zack Shorts with the same brief before scoring ours) and every-frame strips around transitions. Useful with human/offline judges; skip the Claude subagent part.
   - **Versioned outputs, explicit missing-input checks, separate `plan`/`render`/`compose` stages.**
4. **Do not adopt:**
   - AI route (`ai_plan.py` prompts, Seedance 2.5, ChatGPT image), ElevenLabs voice, Claude subagent judges, image-to-3D GLBs or any AI-generated asset.
   - `five-rules.md` / `script-formula.md` / `check_script.py` as style authority (60-70 words, 20-23 s, forced "Now, this is because", no questions, 4-9 frame dissolves, whoosh bed, 74 px captions).
   - `compose.py` caption size/chunking and `sound.py` defaults; replace with 05/07 measured targets.
   - `doctor.py --fix` auto-install; installing the skill into `~/.claude/skills`; running the repo's one-liner unread.
5. **If there is no time for a pilot:** treat `explainer-3d` as **reference-only**, record the decision, and revisit only if the current Three.js look test fails the lighting/material gates. The repo will still be there; it has no dependency we need now.

### 7.3 Would a custom scripted Blender pipeline likely beat Three.js here?

**Possibly on lighting/material polish; not proven, and not by this repo.** On a 6 GB RTX 3060 Laptop within a 60-minute 45 s render budget, only EEVEE Next is realistic; Cycles is a look-dev/hero-shot tool at best. EEVEE's advantages (real GI approximations, volumetrics, DOF/motion blur, compositor) are real but require a rich hand-coded set/asset kit to matter. The repo's template is a toy-object starter and self-scores 3/10 on render quality. My recommendation is therefore **do not bet Film 003 on Blender now**; spend the effort on set density, motion/reframe choreography and the measured look test in the existing pipeline. If a pilot later shows <=1.5-2 s/frame and clearly better hardest-stage frames, a **hybrid** (Blender renders only 2-3 hero stages, Remotion handles captions/edit/everything else) is a lower-risk adoption path than a full port.

---

## 8. Evidence index and method

**Primary repo sources (all read 2026-12-25, commit `3577812...`):**

- [README.md](https://github.com/joshpocock/explainer-3d/blob/main/README.md) - routes, costs, requirements, blind scores, timing caveats, fine print.
- [SKILL.md](https://github.com/joshpocock/explainer-3d/blob/main/SKILL.md) - Claude workflow and hard rules.
- [blender/scene_template.py](https://github.com/joshpocock/explainer-3d/blob/main/blender/scene_template.py) - full scene builder, cameras, EEVEE/compositor settings.
- [scripts/render.py](https://github.com/joshpocock/explainer-3d/blob/main/scripts/render.py), [plan.py](https://github.com/joshpocock/explainer-3d/blob/main/scripts/plan.py), [compose.py](https://github.com/joshpocock/explainer-3d/blob/main/scripts/compose.py), [voice.py](https://github.com/joshpocock/explainer-3d/blob/main/scripts/voice.py), [sound.py](https://github.com/joshpocock/explainer-3d/blob/main/scripts/sound.py), [ai_plan.py](https://github.com/joshpocock/explainer-3d/blob/main/scripts/ai_plan.py), [review.py](https://github.com/joshpocock/explainer-3d/blob/main/scripts/review.py), [make.py](https://github.com/joshpocock/explainer-3d/blob/main/scripts/make.py), [check_script.py](https://github.com/joshpocock/explainer-3d/blob/main/scripts/check_script.py), [doctor.py](https://github.com/joshpocock/explainer-3d/blob/main/scripts/doctor.py), [selftest.py](https://github.com/joshpocock/explainer-3d/blob/main/scripts/selftest.py).
- [references/five-rules.md](https://github.com/joshpocock/explainer-3d/blob/main/references/five-rules.md), [script-formula.md](https://github.com/joshpocock/explainer-3d/blob/main/references/script-formula.md), [ai-route.md](https://github.com/joshpocock/explainer-3d/blob/main/references/ai-route.md), [scene-guide.md](https://github.com/joshpocock/explainer-3d/blob/main/references/scene-guide.md), [voices.md](https://github.com/joshpocock/explainer-3d/blob/main/references/voices.md), [blind-review.md](https://github.com/joshpocock/explainer-3d/blob/main/references/blind-review.md).
- [tests/test_core.py](https://github.com/joshpocock/explainer-3d/blob/main/tests/test_core.py) (30 test methods), [scenes/grape/scene.json](https://github.com/joshpocock/explainer-3d/blob/main/scenes/grape/scene.json), [scenes/grape/ai.json](https://github.com/joshpocock/explainer-3d/blob/main/scenes/grape/ai.json), [scenes/shrimp/cost.md](https://github.com/joshpocock/explainer-3d/blob/main/scenes/shrimp/cost.md), [scenes/shrimp/prompts-used.md](https://github.com/joshpocock/explainer-3d/blob/main/scenes/shrimp/prompts-used.md).
- Demo assets inspected: [examples/template-frames.jpg](https://github.com/joshpocock/explainer-3d/blob/main/examples/template-frames.jpg), [examples/grape-preview.gif](https://github.com/joshpocock/explainer-3d/blob/main/examples/grape-preview.gif), [examples/shrimp-frames.jpg](https://github.com/joshpocock/explainer-3d/blob/main/examples/shrimp-frames.jpg), [examples/shrimp-preview.gif](https://github.com/joshpocock/explainer-3d/blob/main/examples/shrimp-preview.gif).

**Metadata / attribution:**

- [GitHub repo API](https://api.github.com/repos/joshpocock/explainer-3d) (stars, forks, dates, license, size, topics), [commits](https://api.github.com/repos/joshpocock/explainer-3d/commits?per_page=10), [branches](https://api.github.com/repos/joshpocock/explainer-3d/branches), [releases](https://api.github.com/repos/joshpocock/explainer-3d/releases), [issues](https://api.github.com/repos/joshpocock/explainer-3d/issues?state=all), [pulls](https://api.github.com/repos/joshpocock/explainer-3d/pulls?state=all), [contributors](https://api.github.com/repos/joshpocock/explainer-3d/contributors), [languages](https://api.github.com/repos/joshpocock/explainer-3d/languages), [owner](https://api.github.com/users/joshpocock).
- [YouTube oEmbed for Pu-XgczUtD8](https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=Pu-XgczUtD8&format=json) - title/author check.
- [blender-director](https://github.com/joshpocock/blender-director), [its README](https://github.com/joshpocock/blender-director/blob/main/README.md), [its connector-setup.md](https://github.com/joshpocock/blender-director/blob/main/references/connector-setup.md) (MCP bridge, security warning, 1.3/3.4 s per frame benchmark).
- [ink-diorama](https://github.com/joshpocock/ink-diorama) (owner repo description only).

**Fresh research inputs:**

- [`05-synthesis-film003-rebuild-spec.md`](../2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md) - fixed constraints, 17 stages + 8 internal reframes, 134 tokens / 44.9 s, caption/sound/render budget, VoxCPM2 peak VRAM.
- [`07-frame-level-motion-captions.md`](../2026-12-24-reference-study/07-frame-level-motion-captions.md) - 31.9 changes/min, 98.7% non-hard, caption chunks/typography, lighting/post unverified at 1080p.

**Checks performed locally:**

- `git clone --depth 1` of both repos into `C:\Users\Narwal\AppData\Local\Temp\opencode\t2-review\`; `git rev-list --count HEAD` = 1; commit author/log checked.
- Static scan of every `.py` for network/eval/exec/`shell=True` (only expected ElevenLabs call and normal subprocess wrappers).
- Asset metadata via Pillow (GIF frame counts: 90 frames / 9 s for grape, 72 frames / 12 s for shrimp; sizes above).
- Caption height check via Pillow with repo's own `Poppins-ExtraBold.ttf` at 74 px: mixed-case lines with descenders rendered 75-81 px ink height -> ~3.9-4.2% of 1920 H, before outline/shadow; vs 07 target 2.22-2.58% fill.
- Tool/GPU check: Python 3.11; Blender/ffmpeg absent; RTX 3060 Laptop 6 GB driver 610.47.
- **Not performed:** running repo scripts, `doctor.py --fix`, `selftest.py`, Blender/ffmpeg renders, installing anything, or executing any untrusted install code.

**What would change this verdict**

- An independent 1080p 45 s EEVEE benchmark on a 6 GB RTX 3060 Laptop showing <=1.5-2 s/frame for dense multi-set scenes, plus a side-by-side pilot clearly beating the Three.js hardest-stage look, would upgrade scripted Blender (not this repo's template) to "useful to pilot/adopt for hero stages."
- If producer explicitly keeps "no Blender" and Three.js only, the verdict for Film 003 becomes **Not useful** operationally (reference reading only).
- If the repo later adds full 1080p examples, character/multi-set support, or independent reviews, re-check; none exist at commit `3577812` on 2026-12-25.
