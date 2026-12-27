# T15 — `AustinZ21/cinematic-skills` review

*Review date: 25 Dec 2026. Reviewer: subagent T15. Method: GitHub API + shallow clone to `C:\Users\Narwal\AppData\Local\Temp\opencode\t15-review` (read-only; nothing installed or executed).*

## 1. Repo facts (verified 25 Dec 2026)

| Field | Value |
|---|---|
| Repo | `AustinZ21/cinematic-skills` — "Agent skills that direct films, not just generate them" |
| Owner / contributors | AustinZ21 (Austin Z.), **1 contributor**, 3 commits total |
| Created / last push | 2026-11-12 08:16 UTC / **2026-11-13 18:17 UTC** (no code updates in ~6 weeks) |
| HEAD | `0e5b3fe` (2026-11-13): "Add footage-as-light: projecting moving images onto 3D form" |
| Stars / forks / watchers | **455 stars / 66 forks / 3 watchers**; 3 open issues |
| Issues / releases / tags | 3 open: #1 "Update README.md" (empty), #2 "Update SKILL.md" (empty), #3 "Need free claude" (spam); **no releases, no tags** |
| License | **MIT**, © 2026 AustinZ21; `NOTICE.md` credits upstream sources |
| Languages / size | Python 67,193 B; JavaScript 24,480 B; HTML 2,810 B; Shell 1,206 B; 54 files, ~2.59 MB |
| Structure | 2 skills: `shot-director` (text/references) and `still-to-film` (pipeline, scripts, WebGL renderer, HyperFrames template, Blender example); 8 README figures; no tests, no CI |
| Activity read | One-shot viral repo: all 3 commits within 2 days, single author, issues unanswered; README labels `shot-director` "Stable" and `still-to-film` "v0.1, evolving" |

**Attribution / license caveats:** `NOTICE.md` says `shot-director`'s move vocabulary, six-layer structure, templates and cheat sheets are adapted from Adrian Punk's two Chinese AI-video camera guides (@AdrianPunk115); `blender-route.md` and social-delivery notes are adapted from MrTactical (@MrTacticalX); `footage-as-light.md` generalises aicreataro's post. The repo says text was rewritten from scratch, but upstream tweets/articles have no explicit license. `prep_plate.py` downloads Depth Anything V2 **Large** (NOTICE itself flags non-commercial model license) and Swin2SR weights at runtime.

## 2. What it actually provides

| Part | Contents | Actionable for hand-coded 3D? |
|---|---|---|
| `shot-director` | 22 camera moves (12 basic + 10 advanced), 9 look-alike pairs (pan/truck, tilt/pedestal, zoom/dolly, etc.), six-layer shot structure, six-item move spec, prompt templates, choose-by-feeling/task cheat sheets, Nolan-style time-and-space chapter, failure checklist, depth-renderer mapping | **Partly.** The camera vocabulary, sealed-move spec and review checklist are directly usable as text for Three.js camera contracts. The **prompt templates are for AI video generators** (Sora, Veo, Kling, Runway, etc.), not code. No lighting/material reference, no Three.js/Remotion implementation, no editing or caption system. |
| `still-to-film` | Pipeline for AI/photos → 4x upscale + monocular depth → WebGL2 depth-parallax shots in HyperFrames/GSAP → optional Blender CG inserts → ffmpeg finish → flash/loudness QA. Includes `depthshot.js`, `prep_plate.py`, mask/starfield/finish/QA scripts, Blender mothership example, pitfalls, finishing, Blender route, footage-as-light | **Mostly no.** It is a 2.5D stills pipeline built on AI upscaling/depth models, HyperFrames/GSAP and Blender, not our Three.js/Remotion hand-coded 3D stack. A few scripts/ideas transfer: `flash_check.py`, the target-frame/test-still loop, per-shot colour matching, some pitfalls. |
| Editing / sound / captions | No editing tool or timeline system; beat-grid animatic advice only. Sound is **music-only by default**, optional SFX, fade from title, social target about **−16 LUFS**. No caption spec; only "keep caption/UI safe zones clear" and a HOME preference against on-screen text in in-world screens | **No / conflicts.** No caption cadence, size, placement or style guidance. Audio and caption defaults conflict with the measured 2026 Zack format. |

**Bottom line on "prompt packs vs hand-coded":** `shot-director` is mostly a well-written camera-language/prompt-craft manual; `still-to-film` is real code but for a different (2.5D AI-still) pipeline. Neither is a hand-coded 3D toolkit.

## 3. Quality / rigor vs our measured 2026 format

**Strengths:** clear, concise, practical; good taxonomy and before/after examples; honest limits ("a vocabulary buys precision, not a guaranteed first-try result"; ROADMAP lists what is not generalised); useful failure list from a real project; proper `NOTICE.md`.

**Weaknesses:** evidence base is **n=1 film** (HOME: 2:03, 60 fps, 2:3 vertical, 125 BPM, AI stills + Blender); no measured pacing, no tests/CI, no releases, no maintenance since 13 Nov 2026; examples are slow 2-minute sci-fi/narrative scenes (astronaut hangar, courier office tower), **not 9:16 ~45 s Zack-style explainers**; no 32-changes/min example, no caption/sound measurements. Stars/forks reflect virality, not validation.

| Dimension | Repo default | Film 003 measured target | Verdict |
|---|---|---|---|
| Pacing / cuts | "Even, readable pacing"; one main move per shot; static first; hold longer than comfortable; one held near-silent beat; cut on beat grid | 31.9 changes/min; 25 changes / 44.9 s (17 stages + IR1–IR8); 95.8% fast continuous reframes; 0–1 hard cut; no static holds; no beat grid | **Conflict** — repo would slow the film down |
| Camera | Sealed move (start/end/speed/limits) is good; "every shot moving" is listed as a failure; "static first" | Continuous base move every stage + 1–2 micro-changes; snap reframes 0.1–0.4 s | **Partial** — borrow spec, reject static-first/anti-motion rules |
| Sound | Music-only default; optional SFX; fade from title; ~−16 LUFS; "drop to silence" / held silence | Wall-to-wall low/mid bed from 0.00 s; −11 ±1 LUFS; LRA 6–8; 2 LF accents + optional sweep; no dry/silent passage; tail 0.55–0.65 s | **Conflict** — do not use its audio guidance |
| Aspect / delivery | 4:5 "safest portrait"; HOME 2:3; first frame = thumbnail | 9:16 1080×1920; frame 0 = poster/world, caption ≤0.10 s | **Partial** — keep frame-0 rule; reject 4:5 |
| Captions / in-world text | No spec; HOME preference "no on-screen text inside in-world screens" | White outlined captions from frame 0, 48–52 chunks, 2–3 words, centre 77.5–78.4% H; in-world graphics/labels required | **Conflict / gap** |
| Look / grade | "One accent colour at a time"; cool shadows/warm highlights; grain 3, vignette PI/5.8; single warm source | High-key clean saturated or low-key warm-practical/cool ambient; multiple in-world accents allowed; brightness 78.6–142.3, contrast 40.9–54.2, edge ≥~0.075; post at 1080p unverified | **Partial** — "light has a source" aligns; grade defaults conflict |
| AI generation | Prompt templates for Sora/Veo/Kling/Runway; still-to-film generates missing stills, AI upscale/depth, optional image-to-video handover | **No AI image/video generation, no paid APIs**; hand-coded Three.js/Remotion/Python/numpy; VoxCPM2 only | **Hard conflict** — do not install/run pipeline |

## 4. Concrete borrow list (with license / attribution)

All borrows are from an **MIT** repo: include `Copyright (c) 2026 AustinZ21` + MIT notice, and preserve `NOTICE.md` credits (Adrian Punk for move vocabulary/templates/cheat sheets; MrTactical for Blender-route/social notes; aicreataro for footage-as-light). Safest is to rewrite in our own words and cite the repo + upstream credits.

1. **P1 — Sealed camera-move contract** (`shot-director/references/instructions.md`, `foundations.md`, `moves.md`): every move gets name, direction, speed, object, start/end frame, stability/limits; multi-move gets main move + secondary move + trigger + holds. Adapt into a per-stage/per-IR camera contract for our 17 stages + 8 reframes (e.g. `cam(u)` start/end pose, framing, easing, what stays fixed, trigger). This is the single most useful borrow.
2. **P1 — Look-alike pairs + move vocabulary** (`moves.md`): pan vs truck, tilt vs pedestal, zoom vs dolly, crane vs pedestal, roll vs Dutch, dolly zoom vs zoom, long take vs slow motion. Use to name moves correctly in shot specs and review notes; prevents "zoom/dolly" ambiguity in Three.js camera code. Use only the moves that fit the format (push, pull, truck, pedestal, tilt, orbit, rack focus, zoom, whip, combined); ignore FPV/drone/barrel-roll as default tools.
3. **P1 — Failure checklist adapted** (`review.md`): subject/camera fighting, direction with no start/end, mixing move and zoom, device name with no route, handheld as random shake, POV showing full body, FPV with no path, dolly zoom where subject changes size, long take sneaking a cut. Drop the repo's "every shot moving" and "no still moment" items (opposite of 2026 grammar); add our measured checks (25 changes, 0–1 hard cut, no static holds, frame-0 caption).
4. **P1 — `flash_check.py`** (`still-to-film/scripts/flash_check.py`): per-frame luma scan for near-white frames and local luma jumps; exit code 1 for CI/render gates. Adapt into our QA scripts with MIT header + attribution; tune thresholds because 2026 allows 0–1 white flash and 2.5% brightness-extreme/dark-impact transitions, and add a **dark-spike** check (the script only catches bright flashes).
5. **P2 — Target-frame / test-still loop** (`still-to-film/references/blender-route.md`, `pipeline.md`): target frame → key-moment stills (start/big moment/end) → honest look → fix and re-render the same frames (≥3 rounds) → low-res motion preview → final frames to disk → contact sheet; print the actual render device; seed every random generator; one folder per film; lead writes plan, subagent builds, lead reviews test stills. Aligns with our Stage 3 hardest-stage look test and 16 GB budget; borrow as a process checklist, not code.
6. **P2 — Time-and-space principles** (`time-and-space.md`): scale needs a ruler, establish geography before action, hold screen direction, stage in depth, motivated light source, match cuts, every shot changes what the audience knows. Mostly overlaps our `director-pass`; useful as cross-check vocabulary for stage design (tiny bill vs huge data hall; PJM map geography; bill line → graph line match cut). Ignore Nolan-scale advice (cross-cutting timelines, slow motion, held silence) for a 45 s Short.
7. **P3 — Finishing/QA details** (`finishing.md`, `pitfalls.md`): match shots per time range before the film-wide look; judge on a contact sheet with neighbouring shots side by side; spectrogram check for audio surprises; `format=gbrp` before colour filters; tag bt709; `+faststart`. Some already in our docs; borrow only gaps.
8. **P3 — Optional `footage-as-light`** (`footage-as-light.md`): project procedural/data reels onto a blank 3D hero object with two projectors + haze. Creative option only; not measured 2026 grammar and not needed for Film 003. If used, use procedural reels only (no AI footage) and run a look test.

**Do not borrow:** `still-to-film` pipeline, `prep_plate.py` (AI models, non-commercial weights), `depthshot.js` (2.5D HyperFrames/GSAP, not our stack), `finish.py` grade/audio defaults, 4:5/−16 LUFS/beat-grid/static-first advice, AI-video prompt templates, "no on-screen text in in-world screens".

## 5. Overlaps with our existing skills

- **`director-pass`**: strong overlap on controlling idea, POV/blocking, motivated key/fill/colour, artifact pass, edit tests, test screening. Repo adds little; its pacing defaults conflict. Our 2026 update is more specific and measured.
- **`anti-slop-audit`**: repo's review checklist overlaps on frame 0, focal point, legibility, no slop; our audit is far more detailed and measured. `flash_check.py` is the one concrete QA addition.
- **`film-finish`**: repo's finishing overlaps on grade/grain/vignette/encode; ours is more advanced and measured; repo defaults conflict.
- **`story-beat-sheet`, `film-scoring`, `music-supervisor`, voice skills**: no meaningful overlap; repo has no story/beat or sound-design system.
- **`vendor/`**: repo is another vendor candidate, but not worth vendoring whole; a distilled reference is enough.

## 6. Security / operational risks

- **No malicious code or prompt injection found** in 54 files. Python uses `subprocess` with list args (no shell injection); no obfuscation, no credential access, no unexpected network calls in scripts.
- **Network / supply chain:** `prep_plate.py` downloads Hugging Face models at runtime; `templates/depth-shot/index.html` loads GSAP from jsDelivr **without SRI**; template scripts use `npx --yes hyperframes@0.9.34`; `hyperframes.json` references an external schema URL. Don't execute these in our pipeline.
- **Resource / license:** `Image.MAX_IMAGE_PIXELS = None` disables decompression-bomb protection; Depth Anything V2 Large is non-commercial per NOTICE; Swin2SR/GSAP/HyperFrames have their own terms. Don't use `prep_plate.py` for commercial work.
- **Agent instructions:** `AGENTS.md` tells an agent to copy `skills/*` into `~/.agents/skills` when asked to install. We did not install; keep it read-only and do not run install instructions.
- **Maintenance:** single contributor, no updates since 13 Nov 2026, no tests/CI/releases; treat as a static reference, not a maintained dependency.

## 7. Verdict

**Partially useful.** Not a primary skill and not a hand-coded 3D toolkit. `shot-director` is a good, concise camera-language manual with a genuinely useful sealed-move spec, look-alike pairs and failure checklist, but it is written for AI-video prompting and its pacing/static-first/beat-grid/sound/aspect defaults conflict with our measured 2026 Zack format. `still-to-film` is a different 2.5D AI-still pipeline; only `flash_check.py` and the target-frame/test-still process loop transfer cleanly. High star count is not evidence of fit or maintenance.

**Borrow list (priority):** (1) sealed camera-move contract + look-alike pairs; (2) adapted failure checklist; (3) `flash_check.py` per-frame luma QA (tuned, plus dark-spike check); (4) target-frame/test-still/3-round loop and render-device/seed discipline; (5) time-and-space cross-check principles; (6) small finishing/QA details; optional footage-as-light only as a look-test experiment.

**Integration suggestion:** Do **not** install or vendor the repo as a skill. Add a short "camera move contract" subsection to `skills/director-pass/SKILL.md` or `docs/03-visual-language.md` (or a small `skills/camera-move-spec/SKILL.md`) distilled from `shot-director` and explicitly scoped to 2026 continuous reframes; cite `AustinZ21/cinematic-skills` (MIT) + Adrian Punk per `NOTICE.md`. Port `flash_check.py` into our QA scripts with MIT notice and tune for 0–1 flash/dark-impact transitions. Add the target-frame/3-round/motion-preview checklist to the Stage 3 look-test gate. Ignore the rest.

**Confidence:** **High** on repo facts and content (all skill/reference/script files read; metadata via GitHub API); **medium** on integration effort (not executed); **high** that the repo should not replace or drive our pipeline.
