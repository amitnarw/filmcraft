# T4 — Market Cross-Check & Open-Source Alternatives

**Research date:** 2026-12-25 (UTC)  
**Agent:** T4 (tool-review cross-check / alternatives)  
**Scope:** independently fact-check the owner-supplied "open-source Zack D Films" list; search for other hand-coded / procedural 3D video frameworks worth reviewing; assess Windows feasibility on the local machine; rank a final shortlist under **hand-coded, no AI generation, no paid APIs**.

**Method / limits:** GitHub REST API, raw `README.md` / `SKILL.md` / source files, `ungh.cc` GitHub mirror, web search, and read-only local environment checks. I did **not** install, clone, or run any of these repos, and I did not read the other reviewers' T1–T3 reports before writing this. Runtime/quality statements are therefore source inspection or third-party evidence, not my own benchmark. All star/fork counts are snapshots taken **2026-12-25 UTC** and move quickly.

**Confidence legend:** **High** = directly verified in repo metadata/source/API; **Medium** = documented by author and corroborated by source or independent coverage, but not run locally; **Low** = marketing/second-hand/unverified.

---

## 0. Bottom line

1. **The supplied list is not a set of comparable open-source 3D engines.** Only **Artem Novitckii's `/zach-d-films`** is a real local, hand-coded Three.js procedural engine. **Josh Pocock's `explainer-3d`** is a real but very early, candid two-route skill (Blender **or** paid AI), not a "hybrid" and not a strong look solution. **Anil-matcha's `zackd-director`** and **J-StaR's `zack-higgsfield`** are orchestration wrappers around paid AI image/video/voice services, not procedural 3D.
2. **"Zack D. Films-style" conflates format with look.** Artem's engine matches the *format* (question hook → misconception → "But" twist → examples → payoff; slow-mo impact, red force ripple, 1–3 word captions) in a **toy/clay cartoon** look. It does **not** reproduce Zack's glossy, realistic clay-human / anatomical cutaway look. The only supplied options that target that realistic look are paid AI routes (Anil, J-StaR, Josh's AI route).
3. **The biggest omissions from the owner list are:**
   - **[HyperFrames](https://github.com/heygen-com/hyperframes)** — 113,492★, Apache-2.0, active today, local HTML → headless Chrome → FFmpeg renderer with a tested Three.js runtime adapter. Best license-friendly substrate.
   - **[mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts)** — 7,669★ / 1,523 forks, MIT code, local Three.js + Remotion vertical cartoon pipeline with a measured style bible, audio synthesis and QA. Caveats: Remotion license, 2D-in-3D style, 1.3 GB of reference material, only two commits.
   - **[Leonxlnx/golden-temple](https://github.com/Leonxlnx/golden-temple)** — MIT, 161★, the strongest code-only cinematic Three.js **render/post/QA reference** I found (sub-frame accumulation, DOF/bloom/AgX-style grade, camera and flicker checks, direct RGBA → ffmpeg).
   - **[cumalibilgic/cinematic-3d-video](https://github.com/cumalibilgic/cinematic-3d-video)** — MIT, 38★, active, zero-npm-dependency deterministic renderer with workers, motion blur, QA, SFX, captions and Blender-frame ingest.
4. **Local machine:** Node 22.23.2, Chrome, Python 3.11.9, RTX 3060 Laptop 6 GB, 15.2 GB RAM, 8C/16T are workable. **Actual blockers:** `ffmpeg`/`ffprobe` are **not on PATH**; the C: drive has only **9.8 GB free**; Blender and Bun are not installed. `bpy` 5.1+ requires Python 3.13, so Python 3.11 can only use older `bpy` wheels (max 5.0.1 / 4.5.9); full Blender via winget is the practical Blender route.
5. **Recommended new review queue:** **1) HyperFrames** (substrate), **2) mromidev/claude-animated-shorts** (creative pipeline), **3) Golden Temple** (cinematic render/post reference), **4) cinematic-3d-video** (lightweight renderer/QA). Watchlist only: **vithree** (2 days old), **rcnsh/reel** (0★, needs Bun), and the Blender route (`castle-cinematic` / `bpy`) if realistic 3D becomes mandatory.

---

## 1. Owner-supplied list — claim-by-claim fact check

### 1.1 Summary table

| Supplied item | What it actually is | Hand-coded 3D? | Paid AI/API? | Stars / forks (2026-12-25) | License | Verdict |
|---|---|---|---|---|---|---|
| **Three.js Procedural Engine** in "Claude Animation Skills" by Artem Novitckii | Skill + local Three.js engine inside [`artemnovitckii/claude-animation-skills`](https://github.com/artemnovitckii/claude-animation-skills); skills `/zach-d-films` and `/zach-3d-films` | **Yes** (local, Three.js + Playwright/headless Chrome) | **No** (optional Kokoro/Parakeet local models; no API key) | 3,840 / 573 | MIT | **Real and closest direct fit**, but cartoon format match, 720×1280 source, young codebase, engine not independently benchmarked |
| **Blender + AI Hybrid (`explainer-3d`)** by Josh Pocock | Claude skill in [`joshpocock/explainer-3d`](https://github.com/joshpocock/explainer-3d) with **two separate routes**: simple Blender scene **or** paid AI video prompts/edit | Blender route: simple shapes only; no people/animals | AI route only (~$10–$40/Short; credits) | 1 / 0 | MIT | **Real, but "hybrid" is inaccurate**; early/low adoption; honest self-review says Blender route looks like toys and style match is 4/10 |
| **`zackd-director`** (Anil-matcha) | Skill name inside [`Anil-matcha/zack-d-films-ai-video-generator`](https://github.com/Anil-matcha/zack-d-films-ai-video-generator); MuAPI image/video/voice + FFmpeg | **No** — AI-generated keyframes/clips, not procedural 3D | **Yes** — `MUAPI_API_KEY`, Veo 3.1, nano-banana-2/Flux, minimax speech, voice clone | 220 / 35 | MIT | **Paid AI pipeline**, static since 2026-10-06; not in the hand-coded/no-paid track |
| **`zack-higgsfield`** + **VibeCode Protocol Suite** (J-StaR-Films) | Nested skill inside [`J-StaR-Films-Studios/VibeCode-Protocol-Suite`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite) (now branded **Takomi**) | **No** — Higgsfield MCP / Google Flow AI generation | **Yes** — locked Higgsfield models (`seedream_v5_pro`, `gemini_omni`, `seed_audio`) / credits | 28 / 8 (whole monorepo) | ISC | **Real repo, overclaimed Zack relevance**; paid AI orchestration among 160+ skills; not hand-coded |

### 1.2 Artem Novitckii — `claude-animation-skills` / `zach-d-films` / `zach-3d-films`

**Verified repo facts (API, 2026-12-25):** [`artemnovitckii/claude-animation-skills`](https://github.com/artemnovitckii/claude-animation-skills) — **3,840★, 573 forks, 10 open issues**, created **2026-11-01**, last push **2026-12-14**, MIT, 16 skill folders (including the `/zach-3d-films` alias) and 27 watchers/subscribers. **Confidence: High.**

| Owner claim | Finding | Confidence |
|---|---|---|
| "Three.js Procedural Engine (zach-d-films / zach-3d-films)" | **Real code, but not a standalone repo/product.** The engine lives at [`skills/zach-d-films/engine/`](https://github.com/artemnovitckii/claude-animation-skills/tree/main/skills/zach-d-films/engine) and is a worked **29.49 s armour short** — 9 shots including pistol/vest, bullet, sword/chain mail, mace/plate and archer/arrow — built from 10 small files: seven JS modules (`src/shots.js`, `human.js`, `props.js`, `anim.js`, `textures.js`, `materials.js`, `main.js`), plus `render.mjs`, `index.html`, `captions.py`. No test files are in the engine folder. | High |
| "`zach-d-films` / `zach-3d-films` skill names" | **Both are real skill names.** `skills/zach-d-films/SKILL.md` has `name: zach-d-films`; `skills/zach-3d-films/SKILL.md` has `name: zach-3d-films` and explicitly delegates to `zach-d-films` as "the same skill … under the name used in the reel". There is no Artem repo literally named `zach-d-films`. | High |
| "Procedural characters" | **Real.** `makeHuman(outfit)` builds simple stylized cartoon people (`vest`, `chainmail`, `plate`, `knight`, `archer`) from primitives/lathe shells, with pose joints, mouth control, pose interpolation and `standArmor()`; `human.js` is ~19 KB. Not realistic humans or anatomy. | High |
| "Slow-mo impacts, red force-ripple overlays" | **Real.** `shots.js` contains slow-motion impact staging; `props.js` exports `rippleOverlay` (the red force ripple), `sparks`, `streak`, `bullet` with flatten morph, `arrow`, `mace`, etc. | High |
| "Timed 1–3 word captions" | **Real.** `CAPTIONS` in `shots.js` is a `[start, text, end?]` list of short phrases; captions are DOM text (`#cap`) captured by screenshot; word timing comes from local Parakeet via `kit/words.py` or the user's own recording; optional voice via local Kokoro. | High |
| "Headless Chrome" | **Real.** `render.mjs` launches Playwright Chromium/Chrome headless, calls `window.renderAt(t)`, screenshots frames, pipes PNGs to `ffmpeg` (`libx264`, CRF 17). On Windows it prefers installed Chrome and falls back to bundled Chromium. | High |
| "Install via `/plugin marketplace add artemnovitckii/claude-animation-skills`" | **Partially correct — first step only.** The README's full plugin flow is `/plugin marketplace add artemnovitckii/claude-animation-skills` **then** `/plugin install animation-skills@claude-animation-skills`; plugin skills get a prefix (e.g. `/animation-skills:zach-d-films`). The repo's `.claude-plugin/marketplace.json` names the marketplace `claude-animation-skills` and the plugin `animation-skills`. The author explicitly says the **git clone route is the one tested end to end**, while the plugin route is documented. | High |
| "Open-source" / license | **MIT**, with three.js 0.169.0, Playwright 1.49.1, Montserrat font (OFL) installed at setup. Quick skills load GSAP 3.12.5 and HyperFrames 0.8.34; `/zach-d-films` itself uses the local Three.js engine. Voice models (~1 GB) and dependencies are downloaded at setup under their own terms. | High |
| "Renders on your own computer, no API key" | **True for the code path.** `kit/setup.ps1 -Voice` / `bash kit/setup.sh --voice` installs local Kokoro + Parakeet ONNX models; no API key appears in the setup or skill. | High |
| Visual "Zack D. Films" match | **Format match, not look match.** SKILL.md describes a "bright blue studio sky … cartoon people are simple shapes with big expressive faces"; README disclaims affiliation and says no game files/logos/footage are included. The author calls it a "3D cartoon 'what if' explainer", not a photoreal/clay-human Zack replica. | High |

**Important implementation caveat — native render size:** `render.mjs` sets a fixed **720×1280** viewport and captures 720×1280 PNGs. The SKILL's final ffmpeg command scales that to **1080×1920** (`-vf scale=1080:1920:flags=lanczos`). So the 1080×1920 deliverable is an upscale of 720×1280 WebGL, not native 1080p rendering. **Confidence: High** (source read).

**Windows specifics (README + `kit/setup.ps1` + SKILL "On Windows"):** Top-level README says install needs macOS or Linux, **but** `/zach-d-films` has a dedicated Windows section and `kit/setup.ps1`:
- `setup.ps1` installs FFmpeg via `winget` if missing, checks Node 18+, finds a real Python 3.9+ (skipping the Store `python3` stub), installs npm deps, uses installed Chrome if present (otherwise `npx playwright install chromium`), fetches GSAP, and warms up HyperFrames.
- `-Voice` creates `kit\.venv` with Python and downloads ~1 GB of Kokoro/Parakeet models. The voice range is Python 3.10–3.13; **our Python 3.11.9 is supported**.
- Use `Copy-Item -Recurse` and a directory **junction** instead of `ln -s`, and `python`/`py` instead of `python3`.
- **Confidence: High** for existence of Windows path; **Medium** for first-try success on this machine (not run).

**Market / independent evidence:**
- Star growth is real and fast: third-party trackers recorded ~2.5k on 2026-12-12, ~3.3k on 2026-12-19/20, and GitHub API shows **3,840** on 2026-12-25. This is launch-virality growth, not years of hardening.
- An independent hands-on review, [stringers.io "Claude Animation Skills 实测"](https://stringers.io/skills/reports/claude-animation-skills) (test date **2026-12-09**, Ubuntu VM, 6 cores, **no GPU**, Claude Opus 5.5), tested the **quick skills only** and reported: 2D outputs in ~1–2 min, 3D template reuse in ~3–5 min, new scenes in ~10–15 min, zero manual rework across six runs, no API key needed. But it called the quick skills "fixed showrooms" with one built-in scene each, noted subject fidelity can fail (a cat built as stacked bricks), English-first typography, and **no sound** in quick outputs. It explicitly **did not run** `/zach-d-films` or `/stick-figure`; it described the official 3D cartoon frames as clay-doll-like with big heads. **Confidence: Medium** for quick skills; **Low/Medium** extrapolated to `/zach-d-films`.
- The author's own README says `/zach-d-films` and `/stick-figure` are "a working session, not one command" and need the ~1 GB voice/timing models for full narration. **Confidence: High.**

**Verdict:** the supplied description is **substantively true** for code/features, but marketing shorthand overstates it as a general "Zack D Films procedural engine". It is a **specific, hand-coded Three.js cartoon-explainer engine + 29.5 s worked example**, with a real Windows path. It is the **strongest supplied option** under our constraints.

### 1.3 Josh Pocock — `explainer-3d`

**Verified repo facts (API, 2026-12-25):** [`joshpocock/explainer-3d`](https://github.com/joshpocock/explainer-3d) — **1★, 0 forks, 0 issues**, created **2026-12-12**, last push **2026-12-12**, MIT, ~4.9 MB. Author's YouTube video: ["This Free Claude Skill Builds Zack D Films Style 3D Explainer Shorts"](https://www.youtube.com/watch?v=Pu-XgczUtD8) (oEmbed checked 2026-12-25). **Confidence: High** for metadata; **Low** for independent adoption.

**What is actually real:**
- The skill (`SKILL.md` name `explainer-3d`) offers **one of two routes**, chosen after the script: **Blender** (free, headless, one real scene, simple shapes, "looks like toys") **or AI** (hero image → keyframe per line → image-to-video model in the user's own tools, "looks real, costs video credits"). It is **not a combined Blender + AI hybrid**, and the AI route never calls paid services itself — it writes prompts and edits footage the user supplies.
- The author's own README/skill is unusually honest: **blind style match 4/10 for both routes**, **render quality 3/10 for Blender vs 6/10 for AI route**; "The Blender route cannot build people or animals"; "One real model is not a fix by itself"; "The sound is plain"; estimated word timings drift ~0.25 s without `faster-whisper` or ElevenLabs. **Confidence: High** (author's own statements).
- Cost of AI route: about **400–500 credits/short**, "under $20 a Short on a yearly plan, more with credit packs" (prices read 2026-11-15); example receipt: 464 credits for 7 shots, ~$10–$20 yearly sale / ~$25–$40 credit packs. **Confidence: Medium** (author prices, not verified live).
- **Windows first-class:** README says "Windows 11 or macOS", tested on **Windows 11 with Blender 5.2**, `doctor.py --fix` installs Blender and FFmpeg with `winget` or Homebrew. The README's current fine print says Mac had not been run yet. **Confidence: High.**
- Good borrowables: the five measured rules (camera never still — longest still 0.37 s; dissolves 4–9 frames, new angle every 1.5–2.8 s; one subject on one strong colour; one caption at ~78% height; fast voice 155–190 wpm with payoff first), result-first script formula, `compose.py` (dissolves/caption swaps), `sound.py`, `review.py` blind/control review workflow. **Confidence: High** (README/SKILL read).

**Caveats / hype check:**
- **"Blender + AI Hybrid" is not accurate**: it is a fork in the road, not a fused pipeline.
- Very low adoption (1★, 0 forks) and a one-day code push; the author's YouTube video is the main distribution.
- Blender template uses spheres/capsules/boxes/cut-open split spheres/rings/beads/glow/atoms/arrows; no character rig or people, so not a fit for Zack's character-led scenes.
- Do not confuse with [`htekdev/explainer-3d`](https://github.com/htekdev/explainer-3d) (2★, no license, Remotion + React Three Fiber, last push 2026-06-12), which is an unrelated name collision.

**Verdict:** **real, candid, useful as a rulebook/review harness**; not a strong engine and not a "hybrid". Low priority for deep review; only relevant if we go the Blender route.

### 1.4 Anil-matcha — `zackd-director`

**Verified repo facts (API, 2026-12-25):** [`Anil-matcha/zack-d-films-ai-video-generator`](https://github.com/Anil-matcha/zack-d-films-ai-video-generator) — **220★, 35 forks, 1 open issue**, created **2026-10-06**, last push **2026-10-06** (static for ~2.5 months), MIT, ~22 MB. `package.json` name and SKILL frontmatter are `zackd-director`; repo name is different. **Confidence: High.**

**What is real:**
- A single-topic, agent-native pipeline: trend/script → character turnaround sheets → "3D keyframes" → motion clips → narration → FFmpeg assembly.
- Runs on **MuAPI** (`api.muapi.ai`) and requires `MUAPI_API_KEY`: character/keyframes use **nano-banana-2** with **flux-dev** fallback; motion uses **veo3.1-fast-image-to-video** with `veo3.1-image-to-video` fallback; narration uses **minimax-speech-2.6-turbo**; a cloned voice sample (~60 s) is supported. **Confidence: High** (README table/scripts).
- **"3D" here is AI-generated stills + image-to-video, not procedural 3D.** The repo's `assemble.py` does local FFmpeg impact zooms, transitions, caption styling, audio ducking. **Confidence: High.**
- Useful borrowables: `beats.json` structure, Gate 1/Gate 2 approval points, beat/pacing rules, character-sheet consistency concept, FFmpeg edit conventions. **Confidence: High.**

**Caveats / hype check:**
- Calls itself "3D animated short" but the imagery is generated by paid image/video models; no local 3D scene, no hand-coded characters, no procedural camera/lighting.
- README says "On Windows, install ffmpeg and ffprobe with your preferred package manager" for its otherwise macOS-oriented quickstart; Python scripts are cross-platform in principle, but **API key and credits are mandatory** for any real output. **Confidence: High.**
- Repo has had no commits since launch day. **Confidence: High** (API `pushed_at`).

**Verdict:** **real paid AI-generation pipeline, not a no-paid/hand-coded option.** Drop from the hand-coded track; mine only its beat/edit structure.

### 1.5 J-StaR-Films — `zack-higgsfield` / VibeCode Protocol Suite

**Verified repo facts (API, 2026-12-25):** [`J-StaR-Films-Studios/VibeCode-Protocol-Suite`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite) — **28★, 8 forks, 2 open issues**, created **2025-11-05**, last push **2026-12-25**, ISC, ~52 MB. `JStaRFilms/VibeCode-Protocol-Suite` redirects to the same repo. README is now titled **Takomi** ("160+ skills across 31 suites"), with an npm CLI `takomi`; it is a general agent-workflow monorepo, not a Zack tool. **Confidence: High.**

**What is real:**
- `zack-higgsfield` exists **inside** the repo: [`assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/SKILL.md`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/SKILL.md). Its frontmatter `name` is **`zack-d-films`**, not `zack-higgsfield`.
- It routes through a `zack-d-films-production-suite` entry point with four controllers: Zack Higgsfield Producer, TakomiFlow Provider (Google Flow browser automation), Zack Browser Planner, Zack Local Flow Producer. Preferred local route is **Google Flow/TakomiFlow** when installed; Higgsfield is route D. **Confidence: High.**
- The Higgsfield path **locks models**: stills/character sheets → `seedream_v5_pro`; animated blocks → `gemini_omni`; narration → `seed_audio`; all shell work (ffprobe, Whisper timing, ffmpeg edit, upload) runs in Higgsfield `sandbox_exec`, not on the client. It requires paid Higgsfield credits/MCP. **Confidence: High.**
- Useful borrowables (creative IP): five-act structure, curiosity-loop script formula (28–32 s, 75–85 words), targets of 6–9 hard cuts per 10 s block, green/red in-world annotation language (glowing green outlines/arrows, red dashed trajectories/cracks/impact bursts), "characters emote/gesture, never lip-sync" rule, zoom-ins/screen shakes. **Confidence: High** (source read).

**Caveats / hype check:**
- The SKILL claims to "Recreate the Zack D Films production line — normally a 50-person team — as one Claude chat over Higgsfield MCP." That is marketing: the actual work is outsourced to locked paid generative models, with no local 3D scene or hand-coded animation. **Confidence: High** that this is hype; **Low** on any quality claim.
- Transparency concern: runtime contract says "Never expose model names, phase names, or internal mechanics in chat" and never ask the user about a preset. Fine for white-label UX, but bad for auditability/cost control; model lock also removes fallback freedom. **Confidence: High** (source).
- VibeCode/Takomi itself is a broad prompt/workflow system with 160+ skills, not a focused 3D engine; 28★ for the whole monorepo.

**Verdict:** **real repo, real paid AI orchestration, not a hand-coded/no-paid 3D framework.** Drop from the engine track; use its beat/shot grammar as creative reference only.

---

## 2. Market context — what is real vs hype

### 2.1 This is a late-2026 agent-skill gold rush

- Most of these repos did not exist before October 2026: Artem (2026-11-01), mromidev (2026-11-01), Anil (2026-10-06), Golden Temple (2026-10-15), cinematic-3d-video (2026-11-08), vithree (2026-12-23), Josh (2026-12-12). **Confidence: High** (GitHub API).
- A [dev.to analysis of 40 public Claude animation skills](https://dev.to/keyframes/i-analyzed-40-claude-code-animation-skills-39-make-the-agent-look-at-its-own-frames-5-run-tests-3b13) (published **2026-12-22**) found: **28 of 40 created since 2026-10-01**, **21 had no commit in the last 30 days**, 39 tell the agent to look at rendered frames, only 18 have a test, only **5** run tests on push, and 10 show no clip at all. Author disclosure: the writer sells paid video skills, so treat as directional. **Confidence: Medium.**
- Star counts are volatile launch metrics: Artem went from ~2.5k (2026-12-12 tracker) to 3.84k (2026-12-25 API); mromidev has **7,669★ and 1,523 forks but only 2 commits and zero commits since launch day**; vithree has 10★ after 2 days. Stars signal attention, not production maturity. **Confidence: High** for counts/commits.

### 2.2 "Open-source" is being used for three different things

1. **Genuinely local + permissively licensed engine:** Artem (MIT), HyperFrames (Apache-2.0), Golden Temple (MIT), cinematic-3d-video (MIT), vithree (MIT), mromidev code (MIT, but Remotion is source-available).
2. **Open-source orchestration that calls paid AI APIs:** Anil (MuAPI/Veo), J-StaR (Higgsfield/Google Flow), Josh's AI route, MakeViral, VG31OP's optional Instagram stack. The repo license is real, but output costs money and pixels come from remote models.
3. **Open-source wrapper around a proprietary/mixed tool:** Remotion-based projects (mromidev, htekdev, antigravity port): Remotion is **not OSI open source**; its [LICENSE.md](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md) grants a free license only to individuals, non-profits, evaluators, and for-profit orgs with **up to 3 employees**; larger for-profit users need a company license. **Confidence: High.**

### 2.3 "Zack D. Films-style" means two different targets

- **Format/style family:** curiosity hook, "some people think… But…" turn, concrete examples, mechanism, payoff; slow-motion impact, force ripples/annotations, fast captions, hard cuts. Artem, Anil, J-StaR, mromidev's story formula all target this.
- **Visual look:** glossy stylized-realistic 3D, clay/plastic materials, realistic or semi-realistic humans, anatomical/mechanical cutaways, macro DOF, studio lighting. Only the paid AI routes (Anil, J-StaR, Josh AI) target this directly. Artem and Josh's Blender route are **toy/cartoon** 3D. **Confidence: High** (source/SKILL descriptions and Josh's own self-score).

**Bottom line on hype:** the genuinely impressive engineering here is not the AI-wrapper "Zack" repos; it is (a) Artem's compact local Three.js character/prop engine and (b) the infrastructure work in HyperFrames, Golden Temple, mromidev, cinematic-3d-video. The "recreate a 50-person studio with one prompt" and "3D keyframe rendering" language around Anil/J-StaR should be read as **paid AI generation + workflow orchestration**, not procedural 3D.

---

## 3. New alternatives — what is worth reviewing

**Ranking weights used below:** (1) hand-coded and no paid API; (2) license cleanliness; (3) fit to cinematic vertical 3D/explainer needs; (4) feasibility on Windows + RTX 3060 6 GB + 16 GB RAM + 9.8 GB free disk; (5) maintenance/activity.

### 3.1 HyperFrames — rank #1 (substrate)

**Repo:** [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes)  
**Facts (API, 2026-12-25):** **113,492★, 10,724 forks, 353 open issues+PRs**, created **2026-03-10**, last push **2026-12-25**, **Apache-2.0**, Node.js **≥22.19**, FFmpeg required. **Confidence: High.**

**What it is:** an open-source local HTML-to-video framework by HeyGen: write HTML/CSS/JS, mark timing/tracks with data attributes, define `window.__timelines`, and the renderer seeks each frame in headless Chrome and encodes with FFmpeg. It has a real **Three.js runtime adapter** at `packages/core/src/runtime/adapters/three.ts` with tests (`three.test.ts`), a custom frame-adapter API, shader transitions, a large registry/catalog including 3D blocks, and a path-traced-3D example with vendored three.js. It also ships an optional paid Studio/cloud/AI-editor layer; the **CLI/local renderer is free and does not require AI**. The README explicitly compares itself to Remotion on Apache-2.0 vs source-available license. **Confidence: High** (README/source tree).

**Why it matters:** it is the most mature, license-friendly substrate if we build our own engine or want to replace Remotion. It is actively maintained (commit today), has >10k forks and a company behind it, and explicitly supports Three.js and deterministic rendering. **Confidence: High** for metadata; **Medium** for fit until we run a 30 s spike.

**What to borrow / how to review:**
- Render/CLI contract: deterministic frame seeking, timeline/adapter concepts, local preview/render commands, lint/QA, no-React authoring.
- Three.js adapter patterns and registry examples (camera orbit, 3D cards, path-traced example) instead of building a renderer from scratch.
- Node 22.19+ requirement is satisfied (we have 22.23.2); Windows is supported; FFmpeg just needs installing.

**Caveats:**
- **Not a character/procedural-scene kit**: it gives you the renderer/composition layer, not Zack-style people, props, physics, or story beats.
- Large, fast-moving repo (12k+ files, 353 open issues+PRs) and heavy star count; it is ~9 months old, so all that adoption is recent. Pin a version for any prototype.
- Some docs/features push the paid Studio/cloud/AI path; stay on the local CLI path for our no-paid constraint.
- 240 MB Git LFS regression videos exist for repo development; not needed for CLI/npm use.

**Confidence:** High on stats/license/Three.js adapter; Medium on effort/Windows rendering until tested. **Verdict: review first as the substrate.**

### 3.2 mromidev/claude-animated-shorts — rank #2 (creative pipeline)

**Repo:** [mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts)  
**Facts (API, 2026-12-25):** **7,669★, 1,523 forks**, 25 open issues + 16 open PRs (41 total), created **2026-11-01 05:50 UTC**, last push **2026-11-01 05:57 UTC** (two commits total), **MIT code**, ~18 MB git size. **Confidence: High.**

**What it is:** a Claude skill ("Cartoon 3D story short") that produced a 67 s vertical short, *The Bridge That Fell for a Song*. It makes **55–70 s vertical cartoon stories** with **2D Canvas2D billboard characters inside a procedural Three.js 3D world**, rendered through **Remotion + `@remotion/three`** on the local machine, with no AI video generator. It includes:
- full bridge example source (`templates/bridge/`: `story.ts`, `world.ts`, `build.ts`, `paint.ts`, `lights.ts`, `toon.ts`, `cast.ts`, `ink.ts`, `lensblur.ts`, `grade.ts`, `Bridge.tsx`), using Canvas2D-painted textures, billboards, two-tone shading, GLSL ink/composer stack (`ink → lens pre → lens main → bloom → NEUTRAL tone map → grade`);
- a `STYLE_BIBLE.md` and **seven measured reports** (motion, depth, textures, characters, lighting, outlines, grade) built from 20 reference shorts, plus 38 full-size reference frames and 20 contact sheets (58 reference assets in `references/frames`/`references/sheets`, study-only);
- Python-synthesized audio (`templates/audio/`: SFX, music, instruments, DSP, mix, ducking, `-15 LUFS` target) and scripts for stills, side-by-side sheets, shot merge and frame-by-frame QA (`short_qa.py` checks black/white/frozen/pop frames, loudness);
- final render 1440×2560 at `--scale 1.3333` (2K vertical). **Confidence: High** (README/SKILL/file list read).

**Why it matters:** it is the most complete **local, hand-coded, no-paid-API vertical cartoon story pipeline** found, with a real measured style methodology and audio/QA stack. Its 7.7k★/1.5k forks show strong resonance. **Confidence: High** for content; **Medium** that it runs cleanly on Windows today (no tests, two commits, 41 open issues+PRs).

**What to borrow:**
- Style-measurement workflow and reports ("measure the reference first; numbers, not adjectives"; per-topic reports).
- Camera grammar: smootherstep glides 18–40 frames, every hold creeps 0.15–0.35%/frame, 4–4.6° rolls, impact flip-shakes decaying over 7 frames, DOF on ~1/3 of screen time with focus on eyes.
- Ink/lens/grade composer order, two-tone shading, painted-texture approach, billboard character sheets/expressions.
- Python audio synthesis/mix/ducking/loudness pipeline, shot QA, story beat formula (hook → setting → escalation → snap → deadpan double line → analogy/explanation → consequence → callback twist).

**Caveats:**
- **Remotion license:** code is MIT, but Remotion is free only for individuals / non-profits / ≤3-employee for-profit orgs / evaluators; otherwise a company license is needed. Not OSI open source. If the team entity grows beyond the free tier, budget for it or port the concepts to HyperFrames.
- **2D-in-3D, not full 3D:** characters are flat Canvas2D billboards in a 3D world; this is a different look from Zack's 3D clay people. Good for stylized story shorts, not anatomical cutaways.
- **Disk hazard:** README says Remotion bundles copy `public/` (~**1.3 GB**) into the temp folder on every bundle; set `REMOTION_TMP` to a big drive or prune `references/`. With **9.8 GB free on C:**, this is a real risk.
- **Reference asset licensing:** 38 frames + 20 contact sheets from another channel are "for style study only"; do not ship/redistribute them. Use the reports and code, replace references with our own study frames.
- **Maintenance risk:** no package.json in the repo, no tests, only 2 commits on launch day, 25 open issues/16 open PRs; requires an existing Remotion project and setup. You are adopting a launch artifact, not a maintained framework.
- No captions by design (SKILL explicitly says no captions/labels); that conflicts with a Zack-style caption look if copied literally.

**Confidence:** High on repo/content; Medium on clean setup; **Verdict: review for the creative pipeline and borrow selectively.**

### 3.3 Golden Temple — rank #3 (cinematic rendering/post reference)

**Repo:** [Leonxlnx/golden-temple](https://github.com/Leonxlnx/golden-temple)  
**Facts (API, 2026-12-25):** **161★, 26 forks, 0 open issues**, created **2026-10-15**, last push **2026-10-15**, **MIT**, Node ≥22, three.js 0.186.1, `puppeteer-core` 25.13.0 + Vite 8.3.4. **Confidence: High.**

**What it is:** a **70 s, 1080p60 film** (10 shots × 7 s) of a golden-hour Japanese temple complex, built **entirely in code** with Three.js — no models, textures, HDRIs or image assets. About **31,000 lines of JS**, **24.4M triangles**, seeded RNG, all procedural GLSL/materials. It is a single project, not a reusable framework. **Confidence: High** (README).

**Why it matters — the rendering/post pipeline is exactly what a "cinematic 2026 look" needs:**
- **Offline renderer:** headless Chrome on the GPU, frame-by-frame, **8 sub-frame accumulation** per frame for anti-aliasing, motion blur, soft sun shadows and noise-free ambient occlusion; HDR scene with 4× MSAA + SSAO; jittered camera/sun/shutter per subframe.
- **Post stack:** depth of field, bloom, ACES/AgX tone mapping, colour grade, vignette, grain, volumetric light pass; 8192² shadow map; physically based sky/fog; image-based lighting.
- **Quality tools:** `camcheck.mjs` (camera speed/turn/acceleration spikes), `lumaflicker.mjs` (regional brightness flicker), `mcflicker.mjs` (motion-compensated shimmer), `splice.mjs` (frame-accurate re-render replacement).
- **Efficient pipeline:** browser reads back pixels and POSTs raw RGBA to Node, which pipes directly into ffmpeg (`libx264`, CRF 14, slow preset, BT.709); no intermediate frame files on disk.
- **Windows support:** README names `CHROME` override and says **ANGLE backend defaults to `d3d11` on Windows**; Node 22+, Chrome/Edge auto-detected, ffmpeg on PATH. **Confidence: High** (README/source).

**Cost / performance:** on the author's AMD Radeon 780M integrated-GPU laptop, 1080p at 8 sub-frames took **~3.3 s/frame**; the full 4,200-frame film took ~4 hours. Draft mode `--spp 2 --w 960 --h 540` exists. No commits since 2026-10-15. **Confidence: High** for author numbers; **Unverified** on our RTX 3060 Laptop 6 GB. The 24.4M-triangle scene at 8192² shadows + 8 sub-frames is heavy for 6 GB VRAM; start at 720p/2 spp and simplify.

**What to borrow:** sub-frame accumulation/DOF/bloom/grade pipeline; seeded RNG/module `build(ctx)` pattern; camera/luma/motion-flicker checks; direct RGBA-to-ffmpeg pipe; shot/lens/focus key structure; docs/ARCHITECTURE approach. **Caveats:** not a character/explainer engine, not a reusable package, static since launch day, heavy scene; the CC-BY music is downloaded separately and not in the repo. **Confidence:** High on code/claims; Medium on runtime on our GPU. **Verdict: review as the look/post reference, not as a base framework.**

### 3.4 cinematic-3d-video — rank #4 (lightweight renderer/QA)

**Repo:** [cumalibilgic/cinematic-3d-video](https://github.com/cumalibilgic/cinematic-3d-video)  
**Facts (API, 2026-12-25):** **38★, 6 forks, 2 open issues+PRs**, created **2026-11-08**, last push **2026-12-24**, **MIT**, ~47 MB, 418 commits, 11 selftest/test files. **Confidence: High.**

**What it is:** a Claude skill + **zero-npm-dependency** Node renderer: `scene.html` (Three.js, `window.seek(t)`, `window.__ready`) → headless Chrome/Edge via DevTools → screenshots → ffmpeg MP4. Node 22+ (uses global WebSocket), FFmpeg, Chrome/Edge. It supports:
- `--stills` + contact sheet, `--check` WebGL/page/error/font checks, `--qa` (black/too dark/blown-out, frozen, flicker, text cut off/covered/low contrast; `--qa-strict`), `--qa-loop`;
- `--workers auto` (1–4 Chrome instances), `--scale 2` supersampling, `--blur 8 --shutter 0.5` sub-frame motion blur, `--start/--end`;
- `--audio`, `--sfx` JSON cues with **built-in synthesized sounds** (whoosh, riser, hit, click, pop, ping, boom, glitch, chime, drone), `--loudnorm -14`;
- captions from SRT/WebVTT with word highlight; alpha/WebM/ProRes, PNG sequence, GIF/poster/share copy;
- `--from-frames frames --fps 30` to turn **Blender PNG frames** (or any PNG sequence) into video with sound/QA/poster;
- Windows: Node 22+, FFmpeg, Chrome or Edge; optional Blender 4.x/5.x for the separate photoreal Cycles template. **Confidence: High** (README/guide/script header).

**Why it matters:** it is small, active, MIT, Windows-first, dependency-light, and its renderer/QA/SFX/Blender-frame bridge can be vendored or copied without pulling a whole framework. Good complement to Artem's engine: Artem has characters/props/story but bare-bones capture; this has robust capture, QA, SFX and format options. **Confidence: High** for code/docs; **Medium** for polish (small community, 38★).

**Caveats:** focus is product/title/motion-graphics/cinematic scenes, not character-led explainers; it has starter "looks" and captions but no human/prop kit; motion blur multiplies render time by the blur factor; `--workers` spawns multiple Chromes (memory/VRAM on 16 GB/6 GB); 2 open issues+PRs is tiny. Stars are low, so treat as early-stage code to vendor/test, not a community standard.

**Verdict:** **review for the renderer/QA/SFX layer and Blender-frame bridge; cheap to test.**

### 3.5 Watchlist (cheap spikes only, not deep-review yet)

| Project | What / why | Stars, forks, activity (2026-12-25) | License | Watch trigger / caveat |
|---|---|---|---|---|
| [dogukanerguner/vithree](https://github.com/dogukanerguner/vithree) | Three.js-native code-driven film engine: JSON **screenplay** with cast/actions/shots/sets/music, built-in **cartoon cast**, lip-sync, subtitles, local synthesized speech + WebAudio score, studio timeline, headless Chrome multi-tab `gl.readPixels` → binary WebSocket → ffmpeg; Windows CI in software GL; plugin/skill; tests in repo. | **10★, 0 forks**, created **2026-12-23**, pushed **2026-12-24**, v0.22.0, 270 files | **MIT** | **Only 2 days old**, one maintainer, Windows GPU mode untested (CI uses `VITHREE_GL=software`), no HTML/CSS layer, plain JS, comments Turkish, stateful effects don't seek; 0.22 is very early. Timebox to a 1-hour spike; do not depend on it yet. |
| [rcnsh/reel](https://github.com/rcnsh/reel) | Deterministic WebGL video engine/CLI: TypeScript + Three.js scenes, stacked tracks, transitions, motion blur, HTML/CSS text via Chrome HTML-in-Canvas, captions, local Kokoro narration / forced alignment, song analysis, MCP + skills, outputs including H.264/ProRes/VP9 alpha/EXR. | **0★, 0 forks**, created **2026-11-14**, last push **2026-11-29**, 511 files, 116 test-like files | **MIT** | Substantive but zero traction and no commits for ~4 weeks. Requires **Bun 1.4+**, uv, ffmpeg, pinned Chrome for Testing 157+. Only worth a look if we adopt Bun; otherwise not top. |
| [Leonxlnx/castle-cinematic](https://github.com/Leonxlnx/castle-cinematic) | 45 s 4K gothic castle film built entirely by Python in Blender 5.2 (no models/textures): ~9,000 lines, 9.5M triangles, 78 procedural materials; 7 shots; EEVEE on Radeon 780M, 16–20 s/frame 4K, ~5.5 h for 1080 frames; Windows + PowerShell 7 + Blender 5.2. | **13★, 5 forks**, created/pushed **2026-11-15** | **MIT** (music/SFX separate) | Best evidence that a **procedural Blender Python** pipeline is viable on a laptop GPU, but Blender 5.2 is not installed here, 6 GB VRAM/16 GB RAM + 9.8 GB free disk are tight, and it's a single environment project. Use as Blender look/architecture reference if we open that track. |
| [remotion-dev/template-three](https://github.com/remotion-dev/template-three) + [Remotion](https://github.com/remotion-dev/remotion) | Baseline React + React Three Fiber video stack; `@remotion/three` 3D template. | template **133★, 23 forks**, pushed 2026-12-21; Remotion **81,386★, 7,204 forks**, pushed 2026-12-24 | Template MIT; Remotion **Remotion License** (free only for individuals / ≤3-employee for-profit / non-profit / evaluator; company license otherwise) | Relevant because our workspace is already Remotion and mromidev uses it. Not license-friendly for a larger company without payment; HyperFrames is the Apache-2.0 alternative. |
| [Godot Movie Maker](https://docs.godotengine.org/en/stable/tutorials/animation/creating_movies.html) ([godotengine/godot](https://github.com/godotengine/godot)) | Built-in **non-real-time** recording for any 2D/3D Godot project: uses any graphics settings, perfect frame pacing, higher-than-screen resolution, CLI `godot --path <project> --write-movie out.avi [--fixed-fps 30]`; OGV/Avi/PNG+WAV, custom MovieWriter; shaders/particles/AnimationPlayer. | **122,757★, 28,098 forks**, pushed 2026-12-22 | **MIT** | Wildcard only: needs Godot/GDScript scene authoring; no procedural character/explainer kit; AVI/OGV needs ffmpeg transcode; 19k open issues. Not a drop-in for our pipeline. |
| [`bpy`](https://pypi.org/project/bpy/) / [oh-my-blender](https://github.com/Pandluto/oh-my-blender) | `bpy` = Blender as a Python module; `oh-my-blender` = GPL-3.0-or-later agent-driven 2D/3D motion framework for Blender 5.3 / Python 3.13 (editable `.blend`, CLI/MCP; 244 FX table, Remotion mapping). | `oh-my-blender` **42★, 5 forks**, created 2026-12-07, pushed 2026-12-24 | `bpy` GPL-3.0; oh-my-blender GPL-3.0-or-later | Latest `bpy` 5.3.1 requires **Python 3.13**; Python 3.11 can only use `bpy` 5.0.1/4.5.9 (cp311 Windows wheel 313–325 MB). `oh-my-blender` needs Python 3.13 + Blender 5.3 and is mostly 2D motion/AE-translation; skip unless we commit to Blender + a Python 3.13 toolchain. |

### 3.6 Screened out / noted, not recommended for deep review

- **[YASSERRMD/Cadra](https://github.com/YASSERRMD/Cadra)** — 13★, 3 forks, Apache-2.0, created 2026-07-05, last push **2026-07-13**; ambitious Three.js/WebGPU scene DSL, timeline, MCP, studio, Veo/Runway adapters. Stale for ~5 months and very low adoption; not worth review ahead of HyperFrames/Golden Temple. **Confidence: High** (metadata).
- **[kunalkushwaha/vsim](https://github.com/kunalkushwaha/vsim)** — 3★, 2 forks, MIT, created 2026-06-22, last push 2026-11-20, 34 open issues; pure-TypeScript CPU rasterizer (no GPU/headless Chrome), "Remotion for real 3D". Technically interesting determinism, but unproven and tiny; not a fit for cinematic WebGL/characters. **Confidence: High** (metadata/README).
- **[Iampattanayak/antigravity-animated-shorts](https://github.com/Iampattanayak/antigravity-animated-shorts)** — 6★, 0 forks, MIT, created 2026-12-03, pushed 2026-12-03; an Antigravity port of mromidev's `claude-animated-shorts`. Review upstream mromidev instead. **Confidence: High.**
- **[howardc38/motion-fx-lab](https://github.com/howardc38/motion-fx-lab)** — 20★, 2 forks, 0BSD code, created 2026-09-28, pushed 2026-12-23; 13 motion-graphics films, 71 effect families, Playwright/ffmpeg, voiced 3D character stories. README says GPU path requires **macOS on Apple silicon**; without Metal it falls back to SwiftShader (`--cpu --workers 2`), and WebGPU effects refuse CPU. Not Windows-friendly enough. **Confidence: High** (README).
- **[htekdev/explainer-3d](https://github.com/htekdev/explainer-3d)** — 2★, no license, Remotion + React Three Fiber component demo, created 2026-04-28, last push 2026-06-12. Name collision with Josh's repo; ignore. **Confidence: High.**
- **[z1fex/3D-Cartoon-Style-Animation-Claude-Skill](https://github.com/z1fex/3D-Cartoon-Style-Animation-Claude-Skill)** — 6★, 0 forks, created/pushed 2026-11-11, 186 files, Three.js engine + 14-step method, 30–60 s vertical big-headed toon films, captions/face swaps, sound synthesis, tested **Windows 11**. **No top-level LICENSE file found** (only bundled font/three licenses); without an explicit code license it is not usable under our license-friendly constraint. Worth watching only if the author adds a license. **Confidence: High** for no license file; **Medium** for quality.
- **[tahseen-javed/zack-d-films-blender](https://github.com/tahseen-javed/zack-d-films-blender)** — 7★, 5 forks, created 2026-11-28, pushed 2026-11-30, **no LICENSE file**; 100% Blender 5.x + Poly Haven CC0 + Kokoro + faster-whisper + FFmpeg, driven over MCP. All heavy work runs on **GitHub Actions** (public repo), with author-benchmarked CPU Cycles at ~25.5 s/frame (8 spp) to ~61 s/frame (32 spp) on a 4-vCPU runner for 1080×1920 — far too slow for 30 s at 60 fps, and no license. **Confidence: High** for README numbers; not recommended.
- **[arafat7435/explainer-3d-short](https://github.com/arafat7435/explainer-3d-short)** — 34★, 6 forks, created 2026-11-28, pushed 2026-12-16, GitHub license **NOASSERTION**; Blender 5.x + MPFB realistic people + **ElevenLabs** voice + ffmpeg; caption helper is a **Swift/macOS** script; includes reference frames for private study and cites CC-BY assets. No explicit license + paid voice + macOS caption helper; not in our track. **Confidence: High** (metadata/README).
- **[VG31OP/zack-d-3d-explainer-generator](https://github.com/VG31OP/zack-d-3d-explainer-generator)** — 9★, 2 forks, MIT, created 2026-10-04, pushed 2026-11-22; Three.js/WebGL + Playwright + Kokoro + FFmpeg + Instagram Reels auto-publishing; claims "Apple Fluid physics" and "algorithmic engagement boost". Low adoption and overlap with Artem; hype language. Not a priority. **Confidence: High** (metadata/README).
- **[makeviral-ai/zack-d-films-style-video-skill](https://github.com/makeviral-ai/zack-d-films-style-video-skill)** — 1★, 1 fork, MIT, created 2026-12-24, pushed 2026-12-25; local code-drawn 20 s animal-transformation cartoons, Node 20+, FFmpeg, Chrome/Edge, but **MakeViral MCP voices cost credits** (2–3 credits/video), README says built/tested on macOS only, Windows/Linux untested, and it is 1 day old. Not recommended. **Confidence: High.**
- **[J-StaR's zack-higgsfield](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite)** and **[Anil's zackd-director](https://github.com/Anil-matcha/zack-d-films-ai-video-generator)** — already covered; paid AI orchestration, not hand-coded. **Drop from engine track.**
- **[Theatre.js](https://github.com/theatre-js/theatre)** — 13,438★, Apache-2.0 core / AGPL-3.0 Studio, last push 2024-08-14; a motion-design editor/sequencer for Three.js, not a renderer or scene generator, and stale for 2+ years. Not a priority; can inspire timeline/editor UX. **Confidence: High** (API).
- **[BarakBurger/castfig](https://github.com/BarakBurger/castfig)** — 1★, MIT, created/pushed 2026-11-24; one-file add-on extending Artem's `/stick-figure` with more bodies/outfits/animals and a 3D version for `/zach-d-films`. Optional add-on only, not an engine. **Confidence: High.**
- **[Avi130805/webgl2video](https://github.com/Avi130805/webgl2video)** — 8★, MIT, created/pushed 2026-10-22; "render any WebGL/HTML animation to frame-exact 4K60 on GPU, locally or cloud". Tiny/one-day repo; watch as a utility, not priority. **Confidence: High** (metadata).

---

## 4. Local environment feasibility (Windows / RTX 3060 6 GB / 16 GB RAM)

### 4.1 Measured local state (2026-12-25, read-only checks)

| Component | Observed | Consequence |
|---|---|---|
| Node / npm | **v22.23.2**, npm 10.9.8 | Satisfies Artem (18+), HyperFrames (**≥22.19**), Golden Temple (≥22), cinematic-3d-video (22+), vithree (≥20), mromidev/Remotion (modern). Good. |
| Python | **3.11.9** (`py -0p` only 3.11) | Satisfies Artem voice (3.10–3.13), Josh (3.8+), NumPy audio; **cannot** run latest `bpy` 5.3.1 / 5.2.x (cp313 only) or `oh-my-blender` (Python 3.13). `bpy` 5.0.1 and 4.5.9 have cp311 Windows wheels. |
| FFmpeg / FFprobe | **Not on PATH**; no `ffmpeg*.exe` / `ffprobe*.exe` found under the current workspace | **Immediate shared blocker.** Artem's `render.mjs`, Golden Temple, HyperFrames, cinematic-3d-video, vithree and Josh's compose step all expect `ffmpeg` (some `ffprobe`) on PATH. Remotion's bundled binary (per owner) must be exposed or FFmpeg installed (`winget install Gyan.FFmpeg`). |
| Blender | **Not installed** (`Get-Command blender` empty) | Not a blocker for Three.js route. For Blender route: install via winget / Josh's `doctor.py --fix`; expect ~1 GB+ and extra cache/render disk. |
| Bun | **Not installed** | Only relevant to `rcnsh/reel` watchlist; not needed for shortlist top 4. |
| Chrome | **Installed:** `C:\Program Files\Google\Chrome\Application\chrome.exe`; Edge not found at standard paths | Good: Artem's Windows renderer, Golden Temple, Puppeteer/Playwright-based tools can use installed Chrome; avoid downloading another Chromium where possible. |
| GPU | **NVIDIA GeForce RTX 3060 Laptop GPU, 6144 MiB**, driver 610.47 | Strong for 720p–1080p WebGL/Three.js, EEVEE simple scenes, light Cycles. **6 GB VRAM** is the limit for Golden Temple's 24.4M-triangle 8-subframe final at 1080p and heavy Blender scenes; draft at 720p/2 spp. |
| RAM | **15.2 GB total, ~5.1 GB free** at check | 16 GB class. Fine for one headless Chrome; avoid `--workers 4` / multi-tab rendering while Chrome/Blender is open. Free memory before renders. |
| CPU / OS | Ryzen 7 6800H, 8C/16T; Windows 11 IoT Enterprise LTSC 10.0.26100 | Good CPU for x264 encode / software fallbacks; Windows path well supported by shortlist. |
| Disk | C: 466 GB used, **9.8 GB free** (only filesystem drive reported) | **Hardest constraint.** Voice models (~1 GB), FFmpeg, node_modules, Blender, render frames/temp, and mromidev's 1.3 GB `public/` copies can exhaust this quickly. Free 15–20 GB before installing; set temp/cache paths to a larger drive if one exists; delete old renders. |
| yt-dlp | 2026.12.12 | Available for reference capture/study only; do not ship third-party clips/frames. |

### 4.2 Does the macOS/Linux install-script issue block us?

**No, not for the recommended paths — with caveats:**

- **Artem `/zach-d-films`:** Top-level README says macOS/Linux, and `install.sh` is Bash, but the repo ships an explicit **Windows section** in the skill and **`kit/setup.ps1`**. Use `powershell -ExecutionPolicy Bypass -File "$KIT\setup.ps1"` (and `-Voice`), then `python`/`py` instead of `python3`, and a directory **junction** instead of `ln -s`. `setup.ps1` installs FFmpeg via winget if missing and uses installed Chrome. The **plugin install route is less-tested** and may still invoke Bash-oriented instructions; the safest Windows path is clone + run the PowerShell steps manually. **Confidence: High** for existence; **Medium** for friction (likely a few path/quoting fixes).
- **Josh `explainer-3d`:** README explicitly supports **Windows 11** (tested with Blender 5.2), gives a PowerShell one-liner and `doctor.py --fix` using winget. Mac is untested. Not blocked. **Confidence: High.**
- **HyperFrames:** Windows supported (CLI + Studio app); Node ≥22.19 satisfied; only FFmpeg/Chrome setup remains. **Confidence: High** (docs).
- **mromidev:** No OS-specific install scripts in the repo (it's a skill folder), but it assumes a working Remotion project, Node/Python/ffmpeg, and Bash-like shell commands may need translation in PowerShell. Not blocked, but **most setup work and highest disk risk**. **Confidence: Medium.**
- **Golden Temple:** Windows supported (`CHROME` env, ANGLE `d3d11` default on Windows); Node 22+, ffmpeg on PATH. No macOS/Linux blocker. **Confidence: High.**
- **cinematic-3d-video:** Windows first-class install table (winget), Node 22+, FFmpeg, Chrome/Edge. **Confidence: High.**
- **vithree:** Windows CI on every change in **software GL**; Windows GPU mode not yet tried by author. Node 22/ffmpeg/Chrome or Edge; uses `VITHREE_GL=software` fallback. Not blocked, but GPU path unverified on this machine. **Confidence: High** (docs).
- **Blender path:** Windows-specific scripts/PowerShell exist in `castle-cinematic` (Blender 5.2, PowerShell 7) and Josh's skill (winget/doctor). Not blocked, but requires installing Blender and managing low disk/VRAM. **Confidence: High** (docs).
- **Watchlist macOS/Linux-only caveats:** `rcnsh/reel` needs Bun 1.4 + uv; `oh-my-blender` needs Python 3.13; `motion-fx-lab` GPU path is Apple-silicon macOS-only; `arafat7435` caption helper is Swift/macOS-only; `makeviral` tested macOS only. Those are real blockers, but none are in the top 4.

### 4.3 Minimal Windows setup checklist (not executed)

1. **Free disk first.** Target at least 15–20 GB free on C: (or redirect caches/temp to another drive). Avoid cloning mromidev references into `public/` without pruning.
2. **Install FFmpeg + FFprobe on PATH** (`winget install Gyan.FFmpeg`) or expose Remotion's bundled binaries; verify `ffmpeg -version` and `ffprobe -version` in a **new** terminal.
3. **Set temp/cache dirs** to a larger drive where tools support it (`REMOTION_TMP`, Chrome user-data dirs); keep only 1–2 Chrome workers at a time while RAM free is ~5 GB.
4. **Artem spike:** clone repo → run `powershell -ExecutionPolicy Bypass -File "$KIT\setup.ps1" -Voice` → copy `engine` to a project + junction `node_modules` → render 2–3 stills at 720×1280 → time a 3 s clip → only then full 30 s. Add FFmpeg final mux/upscale.
5. **Top 4 spikes:** HyperFrames (`npx hyperframes init` + local render smoke test); Golden Temple (draft `--spp 2 --w 960 --h 540` first, then 1080×1920 draft); cinematic-3d-video (`node scripts/render.mjs --doctor` then `--hello` / smoke test). Do them one at a time to avoid disk/RAM contention.
6. **Blender only if needed:** install via winget/Blender 5.2 or 5.3; use full Blender subprocess rather than `pip install bpy` on Python 3.11 unless pinning `bpy==5.0.1`/`4.5.9`; test EEVEE on a simple scene before any long render; cap samples/resolution.

---

## 5. Final shortlist, ranked by usefulness under our constraints

**Ranking criteria:** hand-coded / no AI generation / no paid API > license cleanliness > close to cinematic vertical 3D > Windows + RTX 3060 6 GB feasibility > active maintenance.

| Rank | Candidate | Type | Why it is worth review | Main risk / caveat | Suggested review depth |
|---|---|---|---|---|---|
| **1** | **[HyperFrames](https://github.com/heygen-com/hyperframes)** | Local renderer / composition substrate (Apache-2.0) | Most mature, license-clean, active local renderer; tested Three.js adapter; could replace Remotion or power our own engine; Windows + Node 22.23.2 ready | Not a 3D/character kit; large young codebase; some paid Studio/cloud upsell; FFmpeg + Chrome setup | 2–3 h spike: local render + Three.js adapter + compare with Artem capture |
| **2** | **[mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts)** | Complete vertical cartoon story pipeline (Three.js + Remotion; MIT code) | 7.7k★; measured style bible + camera grammar + ink/lens/grade + synthesized audio + QA; closest complete hand-coded short-film workflow | Remotion license; 2D-in-3D; 1.3 GB reference material copied by bundles; only 2 commits/no tests; reference frames study-only; no captions by design | 0.5–1 day: read reports/SKILL, prune refs, test on one 5 s scene |
| **3** | **[Golden Temple](https://github.com/Leonxlnx/golden-temple)** | Cinematic Three.js render/post reference (MIT) | Best code-only "cinematic 2026" rendering toolkit to borrow: sub-frame accumulation, DOF/bloom/AgX-style grade, camera/luma/flicker QA, direct RGBA→ffmpeg, Windows D3D11 notes | Single project, not framework; heavy 24.4M triangles/8 spp; no updates since Oct 15; no characters/story kit; 6 GB VRAM warning | 3–4 h: read ARCHITECTURE/tools, render a draft, extract post/camera QA ideas |
| **4** | **[cinematic-3d-video](https://github.com/cumalibilgic/cinematic-3d-video)** | Lightweight zero-dep Chrome+ffmpeg renderer/QA (MIT) | Active, Windows-first, 11 tests, workers/motion blur/QA/captions/SFX/loudnorm/Blender-frame bridge; easy to vendor without dependency tree; complements Artem's engine | Small community (38★); motion-graphics/product focus; no character kit; motion blur/time cost; not locally tested | 2–3 h: run `--doctor`/smoke test; diff its QA/worker design against Artem's `render.mjs` |
| **Watch** | **[vithree](https://github.com/dogukanerguner/vithree)** | Native Three.js 3D cartoon/screenplay engine (MIT) | Built-in cast/lip-sync/local audio, JSON screenplay, Windows CI, tests — conceptually a strong 3D cartoon engine | **2 days old**, 10★, one maintainer, Windows GPU untested, thin docs/plain JS, API churn certain | 1-hour timeboxed spike only; re-check in 30 days |
| **Watch** | **[rcnsh/reel](https://github.com/rcnsh/reel)** | Deterministic WebGL/Three.js engine + CLI/MCP (MIT) | Very substantive (511 files, many tests), motion blur, captions, local Kokoro, ProRes/alpha outputs | **0★**, no commits since Nov 29, needs Bun 1.4 + uv + pinned Chrome 157+ | Only if we adopt Bun; otherwise skip |
| **Watch** | **Blender route:** [castle-cinematic](https://github.com/Leonxlnx/castle-cinematic), `bpy`, [oh-my-blender](https://github.com/Pandluto/oh-my-blender) | Procedural Blender Python references/tooling | Only credible path to full 3D realistic/PBR characters/lighting without paid AI; Windows examples exist | Blender not installed; 6 GB VRAM/16 GB RAM/9.8 GB disk; `bpy` 5.1+ needs Python 3.13; oh-my-blender GPL + Python 3.13; long renders | Defer until a realistic-3D requirement is explicit; then start with Blender 5.2 install + simple EEVEE test |
| **Not shortlisted** | Anil `zackd-director`, J-StaR `zack-higgsfield`/VibeCode, Josh `explainer-3d` as engine | Paid AI orchestration / two-route skill | — | Violate no-paid/no-AI or don't deliver realistic look/free engine; low adoption/stale | Use only as creative/edit-rule references |

### 5.1 How the supplied options place

- **Artem `/zach-d-films`:** **keep as the #1 supplied benchmark and primary hand-coded prototype candidate.** It is the only supplied local hand-coded Three.js character engine, it has a Windows path, and its character/prop/impact/caption kit is directly usable. Pair it with Golden Temple's post/camera QA and mromidev's audio/story-testing ideas to raise production value. Do not expect realistic Zack visuals or native 1080p from it.
- **Josh `explainer-3d`:** **rulebook, not engine.** Borrow its five measured rules, script formula, `compose.py`/`sound.py`/`review.py` ideas; skip the AI route; only consider its Blender route if we install Blender and accept toy-level geometry.
- **Anil `zackd-director` / J-StaR `zack-higgsfield` / VibeCode:** **out of the hand-coded, no-paid track.** Their code is real and MIT/ISC, but outputs depend on paid AI services; use only their beat/shot/annotation grammar as reference.
- **Star growth is not quality:** Artem 3.8k★ and mromidev 7.7k★ are real traction, but both are <2 months old; VibeCode 28★, Josh 1★, Anil 220★ static; judge on code/tests and a small local spike, not stars.

### 5.2 Recommended combined path (if we want a 30 s prototype soon)

1. **Near-term hand-coded pipeline:** Artem engine for character/prop/story template + **Golden Temple**'s sub-frame/post/camera-QA concepts + **mromidev**'s measured style/camera/audio/QA workflow + **cinematic-3d-video**'s QA/SFX/Blender-frame ingest ideas. Use **HyperFrames** if we outgrow Artem's simple renderer/need an Apache-2.0 substrate.
2. **Keep it no-paid:** local user voice or Kokoro + Parakeet; synthesized SFX/music (mromidev/cinematic-3d-video) or CC0/CC-BY assets with credits; no MuAPI/Higgsfield/MakeViral/ElevenLabs calls.
3. **Only open Blender** if "realistic clay humans/anatomy" is a hard requirement. Then budget disk first, install Blender 5.2, start from `castle-cinematic`/`explainer-3d` scene scripts for procedural lighting/rendering, and accept a much slower render loop.

---

## 6. Evidence ledger

### 6.1 Supplied tools

- Artem Novitckii, [`claude-animation-skills`](https://github.com/artemnovitckii/claude-animation-skills) — [README](https://github.com/artemnovitckii/claude-animation-skills/blob/main/README.md), [marketplace.json](https://github.com/artemnovitckii/claude-animation-skills/blob/main/.claude-plugin/marketplace.json), [zach-d-films/SKILL.md](https://github.com/artemnovitckii/claude-animation-skills/blob/main/skills/zach-d-films/SKILL.md), [zach-3d-films/SKILL.md](https://github.com/artemnovitckii/claude-animation-skills/blob/main/skills/zach-3d-films/SKILL.md), [engine/render.mjs](https://github.com/artemnovitckii/claude-animation-skills/blob/main/skills/zach-d-films/engine/render.mjs), [engine/src/main.js](https://github.com/artemnovitckii/claude-animation-skills/blob/main/skills/zach-d-films/engine/src/main.js), [engine/src/shots.js](https://github.com/artemnovitckii/claude-animation-skills/blob/main/skills/zach-d-films/engine/src/shots.js), [kit/setup.ps1](https://github.com/artemnovitckii/claude-animation-skills/blob/main/kit/setup.ps1). Metadata checked 2026-12-25 via GitHub API.
- Independent review: [stringers.io — "打一句话，Claude 在你电脑上渲染出一条竖屏 Reels 成片"](https://stringers.io/skills/reports/claude-animation-skills), test date 2026-12-09, Ubuntu VM 6 cores/no GPU, Claude Opus 5.5.
- Star snapshots: [ikangai (noticed 2026-12-12)](https://ai-news.ikangai.com/built/claude-animation-skills), [lehoangnnx trend (week through 2026-12-19)](https://lehoangnnx.com/en/trends/repo/artemnovitckii/claude-animation-skills), [ossradar (2026-12-20)](https://ossradar.net/repo/artemnovitckii/claude-animation-skills.md).
- Josh Pocock, [`explainer-3d`](https://github.com/joshpocock/explainer-3d) — [README](https://github.com/joshpocock/explainer-3d/blob/main/README.md), [SKILL.md](https://github.com/joshpocock/explainer-3d/blob/main/SKILL.md); [YouTube video](https://www.youtube.com/watch?v=Pu-XgczUtD8) (oEmbed checked 2026-12-25). Sibling: [joshpocock/blender-director](https://github.com/joshpocock/blender-director).
- Anil-matcha, [`zack-d-films-ai-video-generator`](https://github.com/Anil-matcha/zack-d-films-ai-video-generator) — [README](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/README.md), [package.json](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/package.json), [SKILL.md](https://github.com/Anil-matcha/zack-d-films-ai-video-generator/blob/main/SKILL.md). Metadata checked 2026-12-25 via GitHub API.
- J-StaR-Films, [`VibeCode-Protocol-Suite`](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite) — [README](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/README.md), [zack-d-films-production-suite/SKILL.md](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/SKILL.md), [zack-higgsfield/SKILL.md](https://github.com/J-StaR-Films-Studios/VibeCode-Protocol-Suite/blob/main/assets/.agent/skills/zack-d-films-production-suite/resources/skills/zack-higgsfield/SKILL.md). Metadata checked 2026-12-25 via GitHub API.

### 6.2 Alternatives / context

- [HyperFrames](https://github.com/heygen-com/hyperframes) — README, [Three.js adapter](https://github.com/heygen-com/hyperframes/blob/main/packages/core/src/runtime/adapters/three.ts), GitHub API 2026-12-25.
- [mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) — README, [SKILL.md](https://github.com/mromidev/claude-animated-shorts/blob/main/SKILL.md), [LICENSE](https://github.com/mromidev/claude-animated-shorts/blob/main/LICENSE), GitHub API/file listing 2026-12-25.
- [Remotion License](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md) and [remotion-dev/template-three](https://github.com/remotion-dev/template-three) (checked 2026-12-25).
- [Leonxlnx/golden-temple](https://github.com/Leonxlnx/golden-temple) — [README](https://github.com/Leonxlnx/golden-temple/blob/main/README.md), [package.json](https://github.com/Leonxlnx/golden-temple/blob/main/package.json), [tools/render.mjs](https://github.com/Leonxlnx/golden-temple/blob/main/tools/render.mjs); GitHub API 2026-12-25.
- [cumalibilgic/cinematic-3d-video](https://github.com/cumalibilgic/cinematic-3d-video) — [README](https://github.com/cumalibilgic/cinematic-3d-video/blob/main/README.md), [docs/guide.md](https://github.com/cumalibilgic/cinematic-3d-video/blob/main/docs/guide.md), [scripts/render.mjs](https://github.com/cumalibilgic/cinematic-3d-video/blob/main/scripts/render.mjs); GitHub API 2026-12-25.
- [dogukanerguner/vithree](https://github.com/dogukanerguner/vithree) — [README](https://github.com/dogukanerguner/vithree/blob/main/README.md), [docs/getting-started.md](https://github.com/dogukanerguner/vithree/blob/main/docs/getting-started.md), [package.json](https://github.com/dogukanerguner/vithree/blob/main/package.json); GitHub API 2026-12-25.
- [rcnsh/reel](https://github.com/rcnsh/reel) — README; GitHub API 2026-12-25.
- [Leonxlnx/castle-cinematic](https://github.com/Leonxlnx/castle-cinematic) — README; GitHub API 2026-12-25.
- [Godot — Creating movies](https://docs.godotengine.org/en/stable/tutorials/animation/creating_movies.html) ([source RST](https://github.com/godotengine/godot-docs/blob/master/tutorials/animation/creating_movies.rst)); [godotengine/godot](https://github.com/godotengine/godot) API 2026-12-25.
- [`bpy` on PyPI](https://pypi.org/project/bpy/) — JSON checked 2026-12-25: latest 5.3.1 requires Python `==3.13.*`; cp311 Windows wheels exist through 5.0.1 and 4.5.9 (313–325 MB).
- [Pandluto/oh-my-blender](https://github.com/Pandluto/oh-my-blender) — README; GitHub API 2026-12-25 (GPL-3.0, Blender 5.3, Python 3.13).
- Screened-out repos: [Cadra](https://github.com/YASSERRMD/Cadra), [vsim](https://github.com/kunalkushwaha/vsim), [antigravity-animated-shorts](https://github.com/Iampattanayak/antigravity-animated-shorts), [motion-fx-lab](https://github.com/howardc38/motion-fx-lab), [htekdev/explainer-3d](https://github.com/htekdev/explainer-3d), [z1fex 3D-Cartoon-Style-Animation](https://github.com/z1fex/3D-Cartoon-Style-Animation-Claude-Skill), [tahseen-javed/zack-d-films-blender](https://github.com/tahseen-javed/zack-d-films-blender), [arafat7435/explainer-3d-short](https://github.com/arafat7435/explainer-3d-short), [VG31OP/zack-d-3d-explainer-generator](https://github.com/VG31OP/zack-d-3d-explainer-generator), [makeviral-ai/zack-d-films-style-video-skill](https://github.com/makeviral-ai/zack-d-films-style-video-skill), [Theatre.js](https://github.com/theatre-js/theatre), [castfig](https://github.com/BarakBurger/castfig), [webgl2video](https://github.com/Avi130805/webgl2video); metadata checked 2026-12-25 via GitHub API or file listing.
- Context: [dev.to — I analyzed 40 Claude Code animation skills](https://dev.to/keyframes/i-analyzed-40-claude-code-animation-skills-39-make-the-agent-look-at-its-own-frames-5-run-tests-3b13), published 2026-12-22 (author sells paid video skills; directional evidence).

### 6.3 Local environment

Read-only checks on 2026-12-25: `node -v`, `npm -v`, `python --version`, `py -0p`, `ffmpeg -version`, `ffprobe -version`, `Get-Command blender`, `bun --version`, `yt-dlp --version`, Chrome/Edge path checks, `nvidia-smi`, `Get-CimInstance Win32_OperatingSystem` / `Win32_Processor`, `Get-PSDrive`, and a workspace glob for `ffmpeg*.exe` / `ffprobe*.exe` (none found). Values in §4.1 are direct observations from this session.

---

### Final one-paragraph recommendation

**Review HyperFrames first as the substrate, mromidev/claude-animated-shorts second for its complete vertical-short style/audio/QA pipeline, Golden Temple third for its cinematic Three.js rendering and post toolkit, and cinematic-3d-video fourth for its clean lightweight renderer/QA layer.** Keep **Artem's `/zach-d-films`** as the primary supplied benchmark and hands-on prototype because it is the only supplied local hand-coded Three.js character engine; use **Josh's `explainer-3d`** only as a rulebook; drop **Anil's `zackd-director`** and **J-StaR's `zack-higgsfield`/Takomi** from the no-paid track. Before any install, free disk above ~15 GB and put FFmpeg/FFprobe on PATH; defer Blender/vithree/reel until the top four have been spiked.
