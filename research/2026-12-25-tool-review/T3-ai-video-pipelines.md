# T3 — AI Video Generation Pipelines (`zackd-director` / `zack-higgsfield`)

- **Review date:** 2026-12-25 (IST)
- **Reviewer:** T3 (tool-review subagent)
- **Film 003 constraints applied:** hand-coded Three.js / Remotion / Python / numpy only; **no AI image or video generation**; **no paid APIs**; local **VoxCPM2** only.
- **Method:** GitHub API metadata, web checks, and shallow clones read statically. **No repository code was executed and no API keys were used.** Clones: `C:\Users\Narwal\AppData\Local\Temp\opencode\t3-review\zack-d-films-ai-video-generator` at `24fe4cc` and `...\VibeCode-Protocol-Suite` at `38ebecb`. I did run my own MP4 atom parser against the Anil demo files (not repo code) to check durations and track types.
- **Bottom line:** **Do not adopt either as a pipeline.** Both put AI image/video generation and paid services at the core, so they violate Film 003 constraints. The Anil repo is additionally unreliable and has a licensing defect. The VibeCode Zack package is a more serious workflow/spec package with a few useful **non-AI planning and edit-grammar ideas** worth borrowing and reimplementing in our own codebase.

---

## 1. Repository identity and metadata

All counts below are GitHub API snapshots taken on **2026-12-25**; stars/forks are live values and will drift.

| Name in brief | Exact GitHub repository | Owner | Stars | Forks | Created | Last push | License at HEAD | What it actually is |
|---|---|---|---:|---:|---|---|---|---|
| `zackd-director` / “Zack D Films AI Video Generator” | [Anil-matcha/zack-d-films-ai-video-generator](https://github.com/Anil-matcha/zack-d-films-ai-video-generator) | `Anil-matcha` (user) | 220 | 35 | 2026-10-06 | 2026-10-06 | **None** (API `license: null`; see §2.4) | Agent skill (`SKILL.md`) + 9 Python scripts + references + AI-generated demo clips. Skill/package name is `zackd-director`. |
| `zack-higgsfield` | **No standalone repo.** Lives inside [J-StaR-Films-Studios/VibeCode-Protocol-Suite](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite) at [`assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/tree/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield) | `J-StaR-Films-Studios` (organization) | 28 | 8 | 2025-11-05 | 2026-12-25 | **ISC** (clear `LICENSE` at repo root) | One internal skill of the four-skill `zack-production-suite`. Frontmatter name is `zack-d-films`; folder is `zack-higgsfield`. |
| “VibeCode Protocol Suite (`zack-higgsfield`)” | Same repo: [J-StaR-Films-Studios/VibeCode-Protocol-Suite](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite) | `J-StaR-Films-Studios` (organization) | 28 | 8 | 2025-11-05 | 2026-12-25 | **ISC** | Large multi-skill “vibe coding” monorepo (README claims 160+ skills across 31 suites; ~53 MB checkout, 2,240 files). Zack package is a small subfolder. |

**Attribution / naming corrections**

- GitHub repo search for `zackd-director` and `zack-higgsfield` returned **0 repositories** on 2026-12-25. These are **skill/package names**, not repository slugs.
- The owner is **`J-StaR-Films-Studios`** (organization), not `J-StaR-Films`. The repo’s `package.json` still points at the older `JStaRFilms` URL, which redirects to the org repo.
- “Zack D Films AI Video Generator” is the display title of the **Anil-matcha** repo, not a third repository.
- Metadata sources: [Anil repo API](https://api.github.com/repos/Anil-matcha/zack-d-films-ai-video-generator), [Anil commits API](https://api.github.com/repos/Anil-matcha/zack-d-films-ai-video-generator/commits?per_page=20), [VibeCode repo API](https://api.github.com/repos/J-StaR-Films-Studios/VibeCode-Protocol-Suite), [VibeCode commits API](https://api.github.com/repos/J-StaR-Films-Studios/VibeCode-Protocol-Suite/commits?per_page=10). API values were captured before the unauthenticated rate limit was hit; the clones were taken at the commit SHAs listed in §2.3 and §3.3.

---

## 2. `Anil-matcha/zack-d-films-ai-video-generator` (skill `zackd-director`)

Clone HEAD: `24fe4cca18cd15f1b960cebfd6c526f7f852b1a5` (“Swap project content with Zack D Films generator”, 2026-10-06T21:14:57Z).

### 2.1 What it is and what it calls

It is an **agent skill + local Python wrapper**, not a standalone app. The agent reads [`SKILL.md`](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/SKILL.md); scripts call **MuAPI** (`https://api.muapi.ai/api/v1`) and local `ffmpeg`/`ffprobe`.

- **Paid API key required for every generation stage:** `MUAPI_API_KEY` (or `MUAPI_KEY`) is sent as `x-api-key` in [`scripts/provider.py`](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/provider.py#L15-L27). The README explicitly warns generation stages “can incur provider costs” ([README.md L216-L221](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/README.md#L216-L221)). MuAPI’s own docs describe a pay-as-you-go, prepaid-credit wallet where “[e]very API call deducts credits” ([MuAPI pricing](https://muapi.ai/docs/pricing), checked 2026-12-25).
- **Endpoints targeted:**
  - Images: `nano-banana-2` with `flux-dev` fallback ([`provider.py` L99-L121](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/provider.py#L99-L121)).
  - Motion: `veo3.1-fast-image-to-video` with `veo3.1-image-to-video` fallback ([`provider.py` L123-L146](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/provider.py#L123-L146)).
  - Narration: `minimax-speech-2.6-turbo` ([`provider.py` L148-L166](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/provider.py#L148-L166)).
- **Local dependencies:** Python `requests` (imported in `provider.py`), plus `ffmpeg`/`ffprobe`. README lists `pillow` but none of the scripts import PIL.
- **No local/offline generation path exists.** Without MuAPI credits the generation stages cannot work, and as shown below they do not fail cleanly—they fabricate “success.”

### 2.2 Claimed pipeline vs. what the code actually does

| Stage / claim | What the code actually does | Evidence |
|---|---|---|
| “Trend research” finds curiosity topics | Returns a **hard-coded list of four topics**. The CLI `query` argument is parsed and ignored. | [`scripts/trend_research.py` L11-L55](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/trend_research.py#L11-L55) |
| Script generator writes a curiosity-loop script from a topic | Writes a **static 3-beat / 5-shot template**. Only two scene descriptions and the opening narration interpolate the topic. Beat 2 and 3 narration and most scene text are hard-coded for a body/digestion story; no LLM or API call. | [`scripts/script_generator.py` L19-L103](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/script_generator.py#L19-L103) |
| Character turnaround sheets anchor visual consistency | Generates one image per sheet name with a generic prompt. `generate_image(..., reference_images=...)` only **prints** the refs; its API payload contains only `prompt` and `aspect_ratio`. No sheet image is actually fed into keyframe generation. | [`character_sheets.py` L30-L45](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/character_sheets.py#L30-L45); [`provider.py` L99-L113](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/provider.py#L99-L113); [`keyframes.py` L38-L52](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/keyframes.py#L38-L52) |
| Fails gracefully / reports real status | On API failure, `generate_image` and `animate_image` return a **fabricated URL** `https://api.muapi.ai/v1/outputs/...` and `status: "success"`. Callers print `[OK]` regardless; some branches write literal text such as `MOCK_KEYFRAME_DATA_FOR_<shot>` or `MOCK_MP4_CLIP_DATA_FOR_<shot>` into `.png`/`.mp4` files. | [`provider.py` L112-L121, L138-L146](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/provider.py#L112-L146); [`keyframes.py` L45-L54](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/keyframes.py#L45-L54); [`clips.py` L40-L53](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/clips.py#L40-L53) |
| Cloned voice narration + BGM | **`--voice-sample` is ignored.** `clone_voice_and_tts` only prints the sample path, then requests a preset `voice_id: "male_doc_fast"` with `speed: 1.1`. The “BGM” is always the literal text `MOCK_BGM_AUDIO_DATA` in `audio/bgm.mp3`; on failed narration it writes `MOCK_NARRATION_AUDIO_DATA` to `audio/narration.mp3`. | [`provider.py` L148-L166](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/provider.py#L148-L166); [`audio.py` L28-L47](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/audio.py#L28-L47) |
| Assembly is “voice-led,” mixes narration/music, ducks BGM, adds captions, zooms on impact beats, adds screen shakes | `assemble.py` **only reads `clips/`** from `beats.json`. It never opens `audio/narration.mp3`, `audio/bgm.mp3`, or any caption/subtitle file. It ignores `duration_sec` and `narration`. Audio is only each clip’s native audio track (or silent fallback) crossfaded with `acrossfade`. `zoom_impact` is a **static** center crop of 720×1280 from a 756×1344 scale (~1.05×), not an animated zoom. No screen-shake, ducking, EQ, loudness normalization, drawtext, or subtitle code exists. | [`assemble.py` L83-L171](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/assemble.py#L83-L171) and [L215-L290](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/assemble.py#L215-L290); claim in [`SKILL.md` L107-L115](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/SKILL.md#L107-L115) and [`README.md` L121-L131](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/README.md#L121-L131) |
| Shots are 2–4 seconds, “never longer than 4 seconds” | The beat schema says 3.0 s per shot, but the assembler ignores it. **Every included demo clip is 8.000 s**; the included `final.mp4` is **38.600 s**, exactly `5 × 8.0 − 4 × 0.35` transition overlap. A full countdown of my MP4 atom parse: each clip has `vide` + `soun`; final has `vide` + `soun` only, **no subtitle track**. | [`examples/swallow_gum_beats.json`](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/examples/swallow_gum_beats.json); [`out/test_run/beats.json`](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/out/test_run/beats.json); [`out/test_run/final.mp4`](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/out/test_run/final.mp4); pacing claim in [`references/beat-layer.md` L28-L38](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/references/beat-layer.md#L28-L38) |

**What is genuinely implemented**

- `scripts/assemble.py` is the only substantive piece (~288 lines). It probes duration/audio via `ffprobe`, normalizes clips to 720×1280 @30 fps, builds a filter graph with `xfade` (fade → wipeleft → slideleft → circleopen) and matching `acrossfade`, injects silent audio for clips without sound, and atomically replaces `final.mp4` via a temp file. That is a real, reasonably careful local FFmpeg concat/transition helper.
- `scripts/provider.py` is a real MuAPI HTTP client skeleton (submit, poll, download, upload), but its error handling and reference-image/TTS behavior undermine it.

**Other documentation red flags**

- The docs claim features the code does not implement: `voices.md` claims automatic −18 dB ducking and FFmpeg speech EQ; the “Dynamic Zoom-In” recipe is a static scale/crop; the ducking recipe is a fixed 0.15 gain mix, not sidechain ducking. None of these recipes are called by `assemble.py` ([`references/voices.md` L25-L27](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/references/voices.md#L25-L27); [`references/models-and-gotchas.md` L41-L58](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/references/models-and-gotchas.md#L41-L58)).
- `prompt-guide.md` contains a stray Korean word (`피부`) in an English sentence, and `character-sheets.md` quotes “Example logic in keyframes.py” that does not exist in the actual script ([`references/prompt-guide.md` L11](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/references/prompt-guide.md#L11); [`references/character-sheets.md` L43-L50](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/references/character-sheets.md#L43-L50)).
- The “Zack D Films” formulas and retention claims are unsourced assertions, not verified facts about the actual channel.

### 2.3 Provenance and quality assessment

- Repo has **4 commits, 1 contributor, all on 2026-10-06 within about 3 hours 11 minutes** ([commits API](https://api.github.com/repos/Anil-matcha/zack-d-films-ai-video-generator/commits?per_page=20)).
- First commit `86cf4d1` (2026-10-06T18:03:48Z) is **“Add Nano Banana 2.1 API guide and examples”** and contains `LICENSE`, `README.md`, `TOPICS.txt`, and two Nano Banana examples ([commit 86cf4d1](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/commit/86cf4d145e04fd38edd5eb76547404eb00fa85f5)).
- Final commit `24fe4cc` (2026-10-06T21:14:57Z) is **“Swap project content with Zack D Films generator”** ([commit 24fe4cc](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/commit/24fe4cca18cd15f1b960cebfd6c526f7f852b1a5)).
- **Assessment:** genuine as an agent-skill demo and MuAPI/FFmpeg scaffold, but **not a trustworthy end-to-end tool**. The pervasive gap between README/SKILL claims and actual code, the silent mock “success” behavior, and the same-day content swap from another project point to a quick, likely AI-assisted/repurposed build (“slop-adjacent”) rather than a vetted pipeline. The included real demo clips only prove that paid MuAPI/Veo calls produced media; they do not prove the narration/caption/voice-clone/pacing pipeline works.

### 2.4 License (defect)

- **At HEAD there is no `LICENSE` file**, and GitHub’s license API reports `null`.
- The README, `README.zh.md`, and `package.json` nevertheless claim **MIT** and link to a non-existent `LICENSE` ([README.md L223-L225](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/README.md#L223-L225); [`package.json` L24-L25](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/package.json#L24-L25)).
- The original pre-swap commit **did** contain an MIT license (`Copyright (c) 2026 MuAPI community contributors`). The current tree dropped it. Treat reuse as **legally ambiguous / unlicensed at HEAD**; the README statement alone is not a substitute for the license text. Do not copy code or assets from this repo into Filmcraft.

### 2.5 Security and operational risks

- No hardcoded API keys were found; the key comes from the environment and is sent only to `api.muapi.ai`. However, keyframes are uploaded to MuAPI’s CDN, and outputs are downloaded from provider-returned URLs without validation.
- **Silent failure / fake-success semantics** are the biggest engineering hazard: scripts can exit looking successful while leaving missing media or literal `MOCK_*` text in `.mp4`/`.png`/`.mp3` files. A downstream step may then either crash or silently use garbage.
- No need to run any of it to know it violates Film 003: paid MuAPI + AI image/video/TTS generation is the core.

### 2.6 Verdict for Film 003

**Not useful as a pipeline; do not run, install, or copy from it.** The only low-value things one could inspect as raw ideas are the lightweight `beats.json` shot-list shape (`shot_id`, `type`, `duration_sec`, `scene_description`, `camera_move`, `character_refs`, `zoom_impact`) and the `xfade`/`acrossfade`-with-silent-fallback approach in `assemble.py`—both are generic and better reimplemented natively in Remotion/Three.js if needed.

---

## 3. `J-StaR-Films-Studios/VibeCode-Protocol-Suite` — `zack-production-suite` / `zack-higgsfield`

Clone HEAD: `38ebecb3ba606cc7f51634496042c4358b48a30d` (“feat(skills): add reference whiteboards and style reconstruction to video editor”, 2026-12-25T01:45:35Z).

Relevant package: [`assets/.agent/skills/zack-d-films-production-suite/`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/tree/main/assets/.agent/skills/zack-d-films-production-suite).

### 3.1 What it is

- The parent repo is a **large multi-skill agent toolkit** (`package.json` name `takomi`, v2.5.32, JavaScript/TypeScript, ISC). It claims “160+ Skills Across 31 Suites” and includes plugins, Pi runtime extensions, docs, a web UI, and third-party skill collections ([root README](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/README.md); [`package.json`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/package.json)). The root checkout has 2,240 files and includes a 47 MB stray `20260629-0229-20.6603957.mp4`, personal notes, and an apparently OCR-dumped `security.md`.
- The Zack package was added as one commit, `22670e0` (“docs(skills): add zack production suite agent skill package”, 2026-08-06T10:13:26Z; 32 files, +1939) ([commit 22670e0](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/commit/22670e052fee789bc4c427d8761c3ffe42ea3b5a)).
- `zack-d-films-production-suite/SKILL.md` is a **router** into four internal skills ([router SKILL.md](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/SKILL.md)):
  1. **`zack-higgsfield`** — “legacy” end-to-end producer over external Higgsfield MCP tools.
  2. **`takomi-flow`** — Google Flow browser-automation provider (Playwright + MCP/CLI).
  3. **`zack-browser-planner`** — research/pre-production planner that produces a locked “Zack Production Package” without generating media.
  4. **`zack-local-flow-producer`** — local executor that consumes the locked package and calls TakomiFlow plus local editing.
- Shared contract: [`resources/shared/contracts/zack-production-package.md`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/shared/contracts/zack-production-package.md), JSON schema, validator, and starter template tree.

### 3.2 What it calls / external requirements

**Higgsfield path (`zack-higgsfield`)**

- `SKILL.md` locks models and tool surfaces: stills/character sheets → `seedream_v5_pro`; animated blocks → `gemini_omni`; narration → `seed_audio`; shell/editing → Higgsfield `sandbox_exec`; delivery → `media_upload` + presign PUT, then `media_confirm`; also `upscale_video`, `job_display`, voice tools ([`zack-higgsfield/SKILL.md` L26-L56](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/SKILL.md#L26-L56), [L119-L205](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/SKILL.md#L119-L205)).
- **No Higgsfield MCP server code exists in this repo.** The skill assumes those MCP tools are already exposed to the agent. I could not live-verify exact tool names, schemas, or model IDs without an account; the skill itself references them as external commands.
- **Paid AI credits:** Higgsfield’s official pricing page says credits are the main cost unit; free/unlimited generations are only on `higgsfield.ai` and “not available in MCP/CLI, Canvas, or Supercomputer” ([Higgsfield pricing, updated 2026-12-25](https://higgsfield.ai/pricing.md?region=EG); [official help article](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp)). So this path spends credits and uses AI models for every asset and narration take—squarely outside Film 003.

**TakomiFlow path (`takomi-flow`)**

- The parent repo does contain real Node.js code in [`plugins/takomi-flow/`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/tree/main/plugins/takomi-flow): an MCP server + CLI, Playwright browser automation, request/result schemas, asset collection, review/report, and self-test code.
- It operates **Google Flow’s public web UI** (`https://labs.google/fx/tools/flow`) through a trusted Chrome instance via CDP on `127.0.0.1:9222` or a persistent isolated browser profile, not through an official API ([`takomi-flow/SKILL.md` L113-L126](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/takomi-flow/SKILL.md#L113-L126); [`browser.mjs`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/plugins/takomi-flow/scripts/lib/browser.mjs); [`trusted-chrome.mjs`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/plugins/takomi-flow/scripts/lib/trusted-chrome.mjs)).
- It requires a signed-in Google account with Flow access/credits, no credentials are automated, and spend is gated by `allowSpend=true` or `TAKOMI_FLOW_ALLOW_SPEND=true` ([`request.mjs` L46-L48](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/plugins/takomi-flow/scripts/lib/request.mjs#L46-L48); [`generation.mjs` L24-L28](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/plugins/takomi-flow/scripts/lib/generation.mjs#L24-L28)). Still AI generation + paid Google credits + browser-automation/ToS risk → unusable for Film 003.

### 3.3 What is genuinely implemented and how good is it

**Real, substantive design work in the Zack package**

- The **production package contract** is coherent and unusually thoughtful for an agent skill ([contract](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/shared/contracts/zack-production-package.md)):
  - separates browser-side creative planning from computer-side execution;
  - explicit `DRAFT` vs `LOCKED_FOR_PRODUCTION` states and immutable locked package, with execution state written under `execution/`;
  - approval booleans `scriptLocked`, `productionPlanLocked`, `flowCreditSpendApproved`;
  - claims must map to source IDs; sources keep URLs/metadata; uncertainty must be preserved;
  - generation jobs express intent/dependencies/acceptance checks/credit flags, not fragile UI selectors;
  - deviations must be logged with job ID, reason, and whether creative meaning changed.
- The **offline validator** (`validate_handoff.py`, 109 lines) enforces required fields, safe relative POSIX paths (no `..`, drive letters, absolute paths), lock-state approval consistency, existence of mapped files, and **reconciles budget image/video counts and video seconds against the generation queue** ([`validate_handoff.py` L20-L25, L66-L112](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/shared/scripts/validate_handoff.py#L66-L112)). It is dependency-free and readable.
- **Planning rules** are concrete: 28–32 s / 75–85 words, five beats (Myth → Twist → Mechanism A → Mechanism B → Kicker), timed shot lists in 10 s blocks, shot fields, asset roster with damage/wear states, “characters never lip-sync,” red/green annotation grammar, explicit negative constraints ([`scriptwriter.md`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/references/scriptwriter.md); [`scene-planning.md`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/references/scene-planning.md); [`zack-browser-planner/SKILL.md` L106-L132](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-browser-planner/SKILL.md#L106-L132)).
- **Two small real scripts exist for the Zack edit:** `zack_edit.py` emits an FFmpeg video-filter expression from an edit map; `assemble_oneshot.sh` is a 10-line template that calls it, concats blocks, mixes narration, and exports H.264/AAC ([`zack_edit.py`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/scripts/zack_edit.py); [`assemble_oneshot.sh`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/scripts/assemble_oneshot.sh)).
- **TakomiFlow plugin** has real code organization, JSON request/result schemas, a no-spend self-test, and a spend guard defaulting to off. Its self-test does not execute paid generation.

**Limits, caveats, and static code observations**

- **It is a workflow/spec package, not a standalone generator.** For the direct Higgsfield route there is no executable code beyond `zack_edit.py`; everything else is instructions for an agent using external MCP tools. The Google Flow route’s real code is in the optional TakomiFlow plugin, not in the Zack package itself.
- **No demonstrated end-to-end Zack output or reference package** is included: templates are blank/empty placeholders (empty arrays and a placeholder `handoff.json`), with no filled shot list, no sample MP4, and no test fixture for the Zack validator/edit script beyond the starter tree. Claims such as “recreates the Zack D Films production line — normally a 50-person team,” “proven bug,” “proven full template,” and “matching the channel’s real growth engine” are **unverified marketing/author assertions**, not evidence.
- **Pacing heuristics conflict across the two repos and are unsourced:** this skill says **6–9 hard cuts per 10 s block (~1.0–1.6 s/shot)**; the Anil repo’s reference says **every shot 2–4 s**; the Anil demo actually uses 8 s clips. Do not treat either as established fact about the real channel.
- **Static issues in `zack_edit.py`** (not executed, so treat as review findings to re-verify if ever used): no validation for zero/negative durations or missing/odd values; the “punch” term is `sin(π·(t−t0)/d)` between `t0` and `t0+d`, i.e. a **0 → peak → 0 pulse** that returns to scale 1.0 after 0.4 s, not a ramp-and-hold 1.00→1.08 zoom; shake offsets are added to the centered crop x/y with no guaranteed zoom headroom—when no punch is active the scale is 1, so a ±1% offset moves a full-frame crop outside the input bounds unless FFmpeg clamps it.
- **Static issues in `assemble_oneshot.sh`:** assumes `[0:a]` exists in the concat input (fails on silent blocks); does not normalize frame rate/resolution before `-f concat`; does not trim to narration end + tail in the template; relies on the caller to supply a pre-normalized concat list and valid edit map. The skill text compensates with extra instructions, but the template is not turnkey.
- **TakomiFlow browser automation is inherently brittle and risky:** it depends on Google Flow DOM/selectors/labels and downloads via the page; Flow UI changes can break it. The trusted-Chrome profile lives under `~/.takomi-flow/trusted-chrome-profile` and exposes CDP on localhost port 9222; that profile holds a logged-in Google session. Browser automation of Flow may also run into Google ToS/account-review issues. None of this was run here.
- **Parent repo hygiene is mixed:** the 47 MB stray root MP4, OCR-style `security.md`, 160+ heterogeneous skills (including third-party collections), parts sourced from other skill repos, and a root `postinstall` patch hook make the monorepo a poor thing to install wholesale into any agent environment. Treat its skills as untrusted prompt/code—they are designed to steer agents. No hardcoded API keys or private keys were found in my scans of the relevant files, but the repo is not a security-audited dependency.
- **Provenance:** 1 contributor (`JStaRFilms`), 390 commits; the Zack package was added in one 32-file commit. The Zack package itself reads like a coherent, carefully written spec; the surrounding repo is a sprawling personal “vibe coding” toolkit. My assessment: **not generated slop in the Zack path—genuine (if unvalidated) prompt/workflow engineering—but not a reliable production tool and not usable under our constraints.**

### 3.4 Security and license

- **License:** root [`LICENSE`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/LICENSE) is **ISC** (`Copyright (c) 2025 J StaR Films Studios`), and the API confirms ISC; `package.json` also declares ISC. Clear and permissive, but if we copy code/text we must preserve the copyright/permission notice. Ideas/facts are not copyrightable; copy-pasting their wording or `zack_edit.py` would trigger the notice requirement.
- **Security positives in the design:** package paths are checked for traversal; spend guard defaults to false; browser automation avoids credential entry and stops at captcha/quota/consent; secrets are not embedded in packages; locked package is read-only in principle.
- **Security risks:** installing/running the parent suite means executing untrusted agent skills, a Playwright/MCP stack, and a root postinstall hook; a trusted-Chrome CDP session on port 9222 is powerful; AI skill text can act as prompt injection if loaded into an agent. Do not install or load these skills into the Film 003 agent context.

### 3.5 Verdict for Film 003

**Not usable as a generation pipeline**—it exists to orchestrate paid AI media generation through Higgsfield MCP/Google Flow and contains no Three.js/Remotion/numpy/local-VoxCPM2 implementation. **Useful only as an idea mine** for non-AI pre-production discipline and edit grammar; see §4.

---

## 4. What (if anything) is borrowable for Film 003

Both repos are rejected at the execution/dependency level. The following are **ideas to reimplement in our own codebase**, not code to import:

1. **Shot-list / scene-plan schema fields (from VibeCode Zack package).** Per shot: `start`, `end`, `size`, `angle`, `subject`, `action`, `camera`, `annotation`, `assets`, `narrationBeat`; stable asset IDs for recurring people/props/environments with separate damage/wear states; an edit map with `punches: [{time, duration, scale}]` and `shakes: [{time, duration, amount}]`. This maps cleanly onto a hand-coded Remotion timeline + Three.js scene manifest. (Evidence: [scene-planning.md](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/references/scene-planning.md), [zack-browser-planner](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-browser-planner/SKILL.md#L106-L132).)
2. **Edit-grammar numbers (VibeCode, `scene-planning.md` §4; implement natively in Remotion, not FFmpeg).**
   - punch-in: scale ~1.00 → 1.08 over ~0.4 s on reveals/kicker;
   - shake: ±1% crop jitter for ~0.3 s on impacts/block boundaries;
   - narration starts at `t=0`; duck production audio to ~25% beneath narration;
   - loudness normalize around −16 LUFS integrated, true peak −1.5 dB; trim to narration end + ~0.4 s.
   These are concrete starting values to A/B test, not proven laws.
3. **Five-beat script checklist + rewrite pass (VibeCode `scriptwriter.md`).** 28–32 s ≈ 75–85 words at ~2.5–2.8 words/s; Myth → Twist → Mechanism A → Mechanism B → Kicker; cut hedges, replace vague scale words with concrete numbers/comparisons, delete adjectives that do not change a renderable image, every sentence maps to a visual beat. Useful as a writing checklist if Film 003 uses that shape; unverified as “the Zack formula.”
4. **Package/approval discipline (VibeCode contract + validator).** A single locked JSON plan with separate research claims → source IDs, script lock, shot plan, asset roster, edit map, QC checklist, and an execution/deviation log. We do not need the multi-agent browser split, but the idea of a **machine-readable locked shot list validated offline** (path safety, every plan asset exists, every sentence maps to a shot) fits a hand-coded pipeline well. The budget reconciliation in `validate_handoff.py` is irrelevant to us because we spend no credits, but the structural validation pattern is sound.
5. **FFmpeg transition/crossfade helper (Anil `assemble.py`) — lowest value.** If a future offline tool needs FFmpeg instead of Remotion, its temp-file atomic output and silent-audio fallback for clips without audio are sensible. The `xfade`/`acrossfade` transition chain is generic. We do not need it for Film 003 and should not reuse the repo.
6. **Explicit “never claim success without QC” rule.** VibeCode’s Phase 8 QC checklist and “never silently switch providers / never claim media was generated” contrast sharply with Anil’s mock-file success behavior. Worth mirroring as a principle in our scripts.

**Do not borrow as fact:** “6–9 cuts per 10 s,” “2–4 s shots,” “50-person team,” “real growth engine,” “proven” prompt tricks, or any of the generated demo media. The AI-generated Anil demo assets are both out of constraints and of unverified quality.

---

## 5. Final recommendation and risk summary

| Question | Answer |
|---|---|
| Use Anil-matcha repo for anything in Film 003? | **No.** Paid AI generation, mock/fake-success scripts, missing license, no working voice/caption/audio integration. At most read its `beats.json` shape as a generic example. |
| Use VibeCode Zack package for anything in Film 003? | **No as a pipeline or dependency.** Paid AI generation (Higgsfield credits / Google Flow), external MCP/browser automation, no demo/validation, huge untrusted monorepo. Borrow the non-AI planning/edit-grammar/contract ideas in §4 and implement them ourselves. |
| Core constraint verdict | **Both fail** “no AI image/video generation, no paid APIs.” Neither offers a local, hand-coded Three.js/Remotion/Python/numpy path, and neither integrates VoxCPM2. |
| Biggest risks if adopted anyway | Constraint violation and spend; unlicensed code (Anil); silent fake outputs (Anil); brittle browser automation and account/ToS risk (TakomiFlow); prompt-injection/supply-chain exposure from installing agent-skill suites; unsourced creative “facts.” |
| Confidence | **High** on repo identity, metadata, license status, static code behavior, demo MP4 facts, constraint violation. **Medium** on current external pricing/credit mechanics (official pages read 2026-12-25; not purchased/tested). **Low/unverified** on actual Higgsfield MCP tool names/model behavior (no account), and on all claims about real Zack D Films pacing/format; the VibeCode package has no runnable sample to evaluate end-to-end. |

### Evidence index (all checked 2026-12-25 unless noted)

- Anil repo: [GitHub](https://github.com/Anil-matcha/zack-d-films-ai-video-generator) · [API metadata](https://api.github.com/repos/Anil-matcha/zack-d-films-ai-video-generator) · [README](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/README.md) · [SKILL.md](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/SKILL.md) · [provider.py](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/provider.py) · [assemble.py](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/assemble.py) · [audio.py](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/audio.py) · [script_generator.py](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/script_generator.py) · [trend_research.py](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/scripts/trend_research.py)
- Anil provenance/license: [commit 86cf4d1 (original Nano Banana guide, MIT LICENSE present)](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/commit/86cf4d145e04fd38edd5eb76547404eb00fa85f5) · [commit 24fe4cc (content swap)](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/commit/24fe4cca18cd15f1b960cebfd6c526f7f852b1a5) · [commits API](https://api.github.com/repos/Anil-matcha/zack-d-films-ai-video-generator/commits?per_page=20)
- Anil demo files inspected with own MP4 parser: [`out/test_run/`](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/tree/main/out/test_run) (5 clips at 8.000 s each; `final.mp4` 38.600 s; `vide`+`soun` tracks only).
- VibeCode repo: [GitHub](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite) · [API metadata](https://api.github.com/repos/J-StaR-Films-Studios/VibeCode-Protocol-Suite) · [zack-d-films-production-suite](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/tree/main/assets/.agent/skills/zack-d-films-production-suite) · [zack-higgsfield/SKILL.md](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/SKILL.md) · [commit 22670e0](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/commit/22670e052fee789bc4c427d8761c3ffe42ea3b5a)
- VibeCode contract/code: [production package contract](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/shared/contracts/zack-production-package.md) · [JSON schema](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/shared/contracts/zack-production-package.schema.json) · [validate_handoff.py](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/shared/scripts/validate_handoff.py) · [zack_edit.py](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/scripts/zack_edit.py) · [assemble_oneshot.sh](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/scripts/assemble_oneshot.sh) · [scene-planning.md](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/references/scene-planning.md) · [scriptwriter.md](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/references/scriptwriter.md)
- TakomiFlow: [SKILL.md](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/takomi-flow/SKILL.md) · [plugin directory](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/tree/main/plugins/takomi-flow) · [generation.mjs](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/plugins/takomi-flow/scripts/lib/generation.mjs) · [browser.mjs](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/plugins/takomi-flow/scripts/lib/browser.mjs) · [trusted-chrome.mjs](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/plugins/takomi-flow/scripts/lib/trusted-chrome.mjs) · [selftest.mjs](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/plugins/takomi-flow/scripts/lib/selftest.mjs)
- License: [VibeCode LICENSE (ISC)](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/LICENSE) · Anil HEAD has no `LICENSE` file.
- External cost checks: [MuAPI pricing](https://muapi.ai/docs/pricing) · [Higgsfield pricing](https://higgsfield.ai/pricing.md?region=EG) · [Higgsfield MCP credits help](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp)
