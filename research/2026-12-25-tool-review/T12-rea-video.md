# T12 — `JuneYaooo/rea-video` (tool review)

*Subagent T12. Reviewed 25 Dec 2026. Shallow clone `main@f5226aeb83968d03dc2f6a557e119accb34c44e9` (23 Dec 2026 19:30 −0800, "Tag English lines in H3 dialogue as English") into `C:\Users\Narwal\AppData\Local\Temp\opencode\t12-review`; read-only, nothing installed or executed.*

**Verdict: Partially useful.** It is a **video reverse-engineering / shot-forensics + AI-remake-planning CLI and agent skill** — not a video generator, editor, Remotion template, or renderer. Its offline CV/OCR/audio-analysis *ideas and a few modules* are worth borrowing as an independent QA cross-check on our own 44.9 s render; its AI-agent workflow, paid VLM review, capsule-cinema remake path and model-capability maps are rejected under Film 003 constraints. Not a primary pipeline.

---

## 1. Repo facts (verified via GitHub API + clone, 25 Dec 2026)

| Field | Value |
|---|---|
| Repo / owner | `JuneYaooo/rea-video` — user owner, not a fork; homepage `https://www.reavideo.ai/` |
| Licence | **Apache-2.0** (`LICENSE` + `NOTICE`: "Copyright 2026 JuneYaooo"); `pyproject.toml` also Apache-2.0; README states no crypto token |
| Stars / forks / watchers | **21,712★ / 3,040 forks / 46 subscribers**, 7 open issues |
| Dates | Created **29 Oct 2026**; last push **24 Dec 2026**; API `updated_at` 25 Dec 2026 06:42 UTC. ~2 months old |
| Releases | 1 tag/release: **v0.1.0**, 11 Nov 2026 (no assets) |
| Languages | **Python** 1,758,967 B (99.65%), Shell 6,171 B; repo size ~75.7 MB; ~25.4k lines Python under `rea_video/` |
| Contributors | ≈39 listed; one dominant author `JuneYaooo` (231 commits), then 15 / 7 / 6 / 5 / 4, remainder 1–3 (bus factor 1) |
| Tests / CI | No `tests/` or CI in repo (AGENTS.md L9 says tests and eval labels are git-ignored, only `eval/RESULTS.md` ships); no git tags beyond release |

## 2. What it actually is

- **Purpose (README L8–12, L35–43, L237–245):** "Reverse-engineer any video, shot by shot: filmed, AI-generated or coded, and how to remake it." Gives a human report (HTML/PDF/MD) + machine-readable **VIDEO.md** package, then remake recipes.
- **It does NOT render a video** (README FAQ L237: "rea-video doesn't render a video"). Rendering/remaking is handed to sibling **capsule-cinema** (AI video models, default MiniMax H3; `rea_video/integrations/capsule_cinema.py`) or sponsor **ChatCut**.
- **Core pipeline (docs/en/what-it-detects.md; docs/en/cli.md L103–150):**
  - `probe` metadata/AIGC tags; `survey` contact-sheet Q&A (agent or VLM) to find cuts/transitions/key frames.
  - `decompose`: frame-level shot-boundary detection (`rea_video/shots.py`: hist+thumb diff, jump cuts, min shot 0.12 s; `transitions.py`: fade/flash/dissolve/wipe/slide/whip/zoom/spin/blur/glitch/shake spans, L1–26), per-shot 11-way production-method label (live/AI/avatar/3D/2D/stop-motion/film/code/template/screen-rec/pan-zoom/held), camera/lighting/grade/editing aspects.
  - Packaging layer: OCR ~2 fps + dense 10 fps refinement (`packaging.py` L39–41 `OCR_FPS=2.0`, `DENSE_FPS=10.0`), tracks subtitles/styled text/stickers, exports `subtitle.srt`, `overlays.ass`, `timeline.json`, style colours/outline/line height (`line_h` as fraction of frame).
  - Audio: CPU ONNX stems via **UVR MDX-Net** (vocals/music ~67 MB) and **BandIt v2** (SFX ~149 MB), optional pyannote/3D-Speaker diarisation (~35 MB), optional SenseVoice ASR (~160 MB); BPM, key, sections, beat-synced-edit, SFX candidates. Docs admit SFX detection precision ≈0.2 in a mix (skills/references/audio.md L14). **No LUFS/loudness meter found** (grep `LUFS|loudness|integrated|true_peak` in `audio.py` empty).
  - Optional VLM review (`--vlm`): sends shot clips/frames to Gemini (`GEMINI_API_KEY`) or any OpenAI-compatible endpoint (`REA_VLM_*`), or user's `agy` CLI (Google sign-in). Optional `review`/`apply-review` lets a multimodal agent act as reviewer. No VLM = deterministic-only mode, still runs.
  - `plan` / `remake-plan` / `remake-run` / `assemble`: AI-model capability maps (`capabilities/models/*.yaml`: Seedance, MiniMax H3, Kling, Veo, etc.), billed AI generation via capsule-cinema.
  - `code-remake` (`code_remake.py` L1–8, L124–157; `redraw.py`): OpenCV/numpy particle/line-art/cut-out redraw of measured graphic scenes + ASS overlay; aimed at simple kinetic-type/particle code shots, not Three.js and not 3D explainers. `code-render.md` tells the agent to rebuild code shots in HyperFrames or Remotion by hand.
- **Agent packaging:** Claude Code / Codex plugin manifests, skills in `skills/rea-video/`, `scripts/install_skill.sh`, `AGENTS.md` (Chinese).

## 3. Dependencies, paid services, security

- **Runtime deps (pyproject L12–32):** Python ≥3.10, `numpy`, `opencv-python-headless`, `Pillow`, `PyYAML`, `videomd`, `onnxruntime`; optional `[ocr]` RapidOCR, `[asr]` sherpa-onnx. External **ffmpeg + ffprobe on PATH** required (not bundled). No npm/Node, no postinstall hook in `pyproject.toml`.
- **Paid/external services:** VLM review (Gemini/Doubao/other endpoint or `agy`) is optional and paid/uploading; capsule-cinema generation and ChatCut are paid/external and rejected for us. Offline deterministic mode is free.
- **Network behaviour (grep of `rea_video/*.py`):**
  - First-use model downloads to `$REA_VIDEO_MODELS` (default `~/.cache/rea-video/models`) from GitHub releases (`TRvlvr/model_repo`, `k2-fsa/sherpa-onnx`, `opencv_zoo`, `xuankhanh/MediaDownloader`), ModelScope (RapidOCR), HuggingFace (`drive.py` optional Depth-Anything-V2); no checksum/hash verification of these downloads found in code. Disk adds ~216 MB minimum (vocals+SFX) up to ~400 MB with OCR/ASR.
  - VLM endpoints only when configured (`vlm.py` L57, L219–240); `gemini.py` `generativelanguage.googleapis.com`; optional `agy`/`claude` subprocess readers.
  - Local state in `~/.rea-video` (prefs/corrections/memory). No analytics/telemetry string found.
- **Installer (`scripts/install_skill.sh` L84–135):** runs `pip install -e ".[ocr]"` into system Python (or pipx/local `.venv`), may `pip uninstall -y opencv-python` + force-reinstall `opencv-python-headless --no-deps` (can perturb existing env), then symlinks/junctions `skills/rea-video` into `~/.claude/skills`, `~/.codex/skills`, `~/.agents/skills`, `~/.gemini/skills`. No `curl|bash`, no prebuilt binaries, no browser download. Still: **do not run it on our Film 003 env**; it mutates other projects' Python env and injects a large prompt/agent skill into agent directories.
- **Security assessment:** no malware-style behaviour found; Apache-2.0 is clean for reuse with NOTICE; main risks are supply-chain/download-without-hash (~hundreds of MB ONNX models from third-party repos), VLM data egress when enabled, broad agent-skill install, and fast-moving unvetted 2-month-old codebase. Model weights have their own licences (BandIt CC BY-SA 4.0 per README L297) — do not redistribute weights.

## 4. Maturity, quality, Windows

- **Young and single-maintainer-led**, extremely fast star growth (21.7k in ~8 weeks), README has sponsor/ad slots and a crypto-scam warning; docs are Chinese-first with partial English. Small self-reported eval: tuning 15 / holdout 9 / holdout2 7 clips, method labels 98–99% without VLM (README L199–213); README L69 itself notes the ReaVideo Bench reference answers "were written by AI and haven't been reviewed by a human". Useful signals, but claims are not independently validated.
- **Windows:** documented explicitly (skills/references/setup.md L11–23: `winget install Gyan.FFmpeg`, `py -3.12 -m pip install ".[ocr]"`, NTFS **Junction** instead of symlink, `py -3.12 -m rea_video`, Chrome/Edge path via `REA_CHROME`). `install_skill.sh` itself is bash (Git Bash) but manual PowerShell steps exist. Python 3.10–3.14 enforced for `onnxruntime`; ffmpeg not on our PATH today (T0 §0 item 4b), so it would need setup. Not tested by us.
- **No visible test suite** in repo; 25k lines written in weeks; “run on our exact 1080p 3D render” is unverified.

## 5. Film 003 fit

| Film 003 need | rea-video capability | Fit |
|---|---|---|
| Hand-coded Three.js/Remotion/numpy 3D clone | Nothing; it analyses videos, renders at most cv2 particle/line-art redraws (`code_remake.py`) | **Reject** as pipeline/renderer |
| 17-stage / 25-change continuous reframe (~33.4/min, 0–1 hard cut) | `shots.py` + `transitions.py` detect hard cuts, jump cuts, fades, dissolves, wipes, whip/zoom transitions on frame thumbs; `aspects/editing.py` cuts/min, jump cuts, punch-ins. Designed for cut detection on live/AI footage; continuous reframes are "camera work" and can be missed (their own cut list ≠ change count logic) | **Borrow as QA idea only** (independent hard-cut / dissolve / wipe check on our final MP4); do **not** use its cuts/min or shot count as a target or as change counter |
| Frame-0 captions (≤0.10 s onset, 48–52 chunks, 66.7/min, 2.22–2.58% glyph fill, direct swaps) | OCR 2 fps + 10 fps refine → `packaging/subtitles.srt`, `overlays.ass`, colour/outline/line-box height (`packaging.py`) | **Partial QA only**: ±0.1 s timing is too coarse to certify frame-0 onset or 0%-gap direct swaps; `line_h` is OCR box height, not glyph-fill %; cannot replace our 07 scripts. Could sanity-check caption text/SRT alignment on the burned render |
| Sound bed (continuous −16±3 dB rel. speech, −11±1 LUFS, LRA 6–8, tail 150 ms ≤−50 dBFS, 2 LF accents) | Stems (vocals/music/SFX) + BPM/key/sections/beat sync/SFX transients; **no LUFS/LRA/true-peak measurement found**; SFX precision ~0.2 | **Reject as gate**; stems are interesting but 216 MB ONNX overkill vs our numpy/ffmpeg measurements |
| Script/shot planning, QA, review method | `VIDEO.md` layered schema; `seen` vs measured vs inferred labelling; `survey`/`review`/`apply-review` evidence-first loops; frame-strip `tiles`; `compare` layer metrics | **Borrow ideas only**: "measured / inferred / needs confirmation" separation and per-shot evidence cards; we already have stronger spec in 05/07 |
| No paid APIs / no AI generation | Offline mode is local, but product is built around AI agents, VLM review and paid AI remake (capsule-cinema default MiniMax H3, ChatCut sponsor) | Keep VLM off; treat capsule-cinema/plan/remake commands as nonexistent for us |

## 6. Borrow list (clean-room / small, optional)

1. **Hard-cut/transition QA cross-check idea** (`shots.py` `FrameTrack` hist+thumb+changed-fraction with local-activity adaptation; `transitions.py` fade/flash/dissolve/wipe span tests). Reimplement a tiny version in our QA scripts or, if ever run offline, use it only to confirm our render registers 0–1 hard cuts and no accidental dissolve/wipe; do not report its shot count as our 25 changes.
2. **"Measured vs inferred vs needs review" evidence schema** from VIDEO.md/VIDEO.md layering and `review_tasks.json` — useful wording for our QA reports and gate boards.
3. **Packaging SRT/ASS export + colour/outline/line-height readout** as a secondary caption audit target (after our own frame-level gates), not as primary check.
4. **Stems / BPM / beat-sync measurement** only if a future question needs vocal-vs-music separation (note CPU time ~1.5× duration for BandIt; models downloaded unverified-hash).

## 7. Reject list

- Whole CLI as Film 003 pipeline/renderer or Remotion template; no Remotion project generation exists (`cli.md` L140).
- `plan`/`remake-plan`/`remake-run`/`assemble`/`capsule-draft` and AI-model capability maps (Seedance, MiniMax H3, Kling, Veo); capsule-cinema; ChatCut sponsor flow.
- VLM modes (Gemini `GEMINI_API_KEY`, `REA_VLM_*`, `agy`, Claude reader) — paid/external uploads; also unnecessary since our reference studies are already measured.
- Installing `skills/rea-video` into `~/.claude/skills` / `~/.codex/skills` or running `scripts/install_skill.sh` on the Film 003 environment.
- First-use ONNX model downloads (~216–400 MB, no hash check found) on the 16 GB/limited-disk machine.
- `code-remake`/`redraw.py` ASS/particle renderer as replacement for Three.js/Remotion, and its caption/graphics style defaults as authority.
- Any of its reported pacing/accuracy numbers as a Zack D. Films target (training set is generic short-video/live/AI, tiny n, AI-written labels, Chinese-first; not our 2026 Zack frame-level 07 measurements).

## 8. Confidence

- **High:** repo identity, owner, stars/forks/dates, Apache-2.0 licence, Python/Shell breakdown, contributor concentration, dependencies, file/function purpose, optional VLM/capsule-cinema coupling, installer behaviour, absence of LUFS measurement and in-repo tests.
- **Medium:** practical usefulness of its cut/transition and caption modules for our exact render — judged from source/docs only, not executed; its detection thresholds are tuned for live/AI footage and may misclassify continuous reframes or fast 3D motion.
- **Low/unverified:** any claim about its accuracy or runtime on our RTX 3060/1080p render; whether its star count implies durable maintenance.
