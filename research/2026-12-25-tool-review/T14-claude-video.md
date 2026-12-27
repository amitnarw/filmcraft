# T14 — Tool review: `bradautomates/claude-video` (`/watch` skill)

**Reviewer:** T14 (tool-review subagent)  
**Date checked:** 25 Dec 2026 (GitHub API + web/raw reads; shallow clone `main@03ceb42f7fa2c4439aca01752118044baabffb8f`, committed 2026-09-25 01:25:42Z, into `C:\Users\Narwal\AppData\Local\Temp\opencode\t14-review`)  
**Film 003 context:** hand-coded Three.js/Remotion films; local reference pipeline `research/2026-12-24-reference-study/scripts/` (`extract.py`, `s6_*`, `s7_*`, aggregate); Windows 16 GB; no AI image/video generation; no paid APIs preferred; VoxCPM2-only voice. Recent reviews T7/T8/T9 in this folder.  
**Method:** read-only static review. Read README, CHANGELOG, AGENTS.md, `skills/watch/SKILL.md` and all 10 scripts under `skills/watch/scripts/`, plugin/hook manifests, LICENSE, CI workflow, test names/conftest; checked metadata, contributors, releases, issues/PRs via API. I did **not** install, execute any script, call yt-dlp, or run pytest.

## Verdict

> **PARTIALLY USEFUL — borrow several concrete, MIT-licensed extraction/safety patterns (original-caption selection + provenance, real PTS timestamps, per-run download validation, VTT/Windows hardening, agent-skill boundaries); do not adopt the skill as our pipeline, and do not use its Gemini/Groq/OpenAI/WhisperX paths.**

**Confidence:** **High** for repo facts, license, code content and static behaviour. **Medium** for practical value to Filmcraft and long-term reliability (maintainer bottleneck). **Low / unverified** for runtime behaviour (not executed; live YouTube and Gemini endpoint drift untested).

**One-line:** A polished, stdlib-only "agent watches a video" skill: native captions → timestamped keyframe/scene/uniform frames → optional cloud Gemini answer or Groq/OpenAI/local-WhisperX transcript, emitted as a Markdown report for the agent to read. Good extraction hygiene and tests; no measurement/audio/OCR/JSON/manifest layer; optional paths add cloud uploads and heavy auto-installs.

---

## 1. Repository facts (25 Dec 2026)

| Item | Verified value | Confidence |
|---|---|---|
| Repo / owner | `bradautomates/claude-video` — https://github.com/bradautomates/claude-video (owner: Bradley Bonanno) | High |
| Created / last push / HEAD | 2026-04-24T04:40:43Z / 2026-09-25T01:25:54Z / `03ceb42f…` "chore: release 0.3.2" (25 Sep 2026) | High |
| Stars / forks / subscribers | **24,327** / **2,712** / 89 (API, checked 25 Dec) | High |
| Issues / PRs | **74 open issues**, 19 closed; **167 open PRs**, 38 closed; tracker includes spam (#297, #299) and unmerged caption/original-audio fixes (#292, #296, #298) | High |
| Contributors / commits | Contributor API lists only **`bradautomates`** (33 contributions); 33 commits total, oldest 2026-04-24; oldest open PRs date to Apr–May 2026 | High |
| License | **MIT**, "Copyright (c) 2026 Bradley Bonanno"; skill/manifests also declare MIT | High |
| Languages / size | Python 216,504 bytes, Shell 4,762 bytes; repo 366 KB (~40 tracked files, ~240 KB of it scripts+tests) | High |
| Releases / version | v0.1.0 (24 Apr) → v0.1.1, v0.1.2, v0.1.3 (8 May), v0.2.0 (29 Jun/1 Jul), v0.3.0–v0.3.2 (24–25 Sep); skill version **0.3.2** | High |
| Layout | `skills/watch/SKILL.md` + `scripts/{watch,download,frames,transcribe,whisper,local_whisperx,gemini,setup,config,runtime}.py`; plugin manifests for Claude/Codex; `hooks/` SessionStart check; 16 pytest files | High |
| Maintenance signal | **No commits for 3 months**, 167 unmerged PRs, one maintainer, star count (24k) far out of proportion to 33 commits/9 months. Star velocity may be viral/promotional; treat as unvalidated. Issue #293 (4 Dec) reports dependency advisories. | High |

**Evidence links:** repo/API above; `README.md`, `CHANGELOG.md`, `AGENTS.md`, `LICENSE`, `skills/watch/SKILL.md`, `skills/watch/scripts/*`, `tests/*`, `.github/workflows/tests.yml` at the pinned commit. Issue #293: https://github.com/bradautomates/claude-video/issues/293

---

## 2. What it actually does

**Product:** an Agent Skill (`/watch <URL-or-local-file> [question]`) for Claude Code/Codex/Cursor/etc., not a batch CLI. `watch.py` downloads media, selects frames, gets a transcript, and prints a **Markdown report** (metadata, frame paths + source timestamps, timestamped transcript in a code fence, "Unavailable evidence" section). The agent must then Read each JPEG itself. Temp work dir is left for follow-ups and must be deleted manually.

**Two engines** (`WATCH_ENGINE`/`--engine`, default `auto`):
- **`gemini`** — auto-selected whenever `GEMINI_API_KEY` resolves (env → `~/.config/watch/.env` → cwd `.env`). Sends YouTube URLs to Google, or uploads other media via Files API, then asks `gemini-3.7-flash` with a timestamp-citing prompt; deletes upload after answer (best effort; 48 h expiry otherwise). No local frames/transcript, no local fallback on failure. `--question`, `--start/--end` only.
- **`local`** — no keys/cloud. Steps: yt-dlp metadata + one caption track (`download.py`); if no captions, optional ASR fallback (`whisper.py`): **Groq** (`whisper-large-v3`, needs `GROQ_API_KEY`), **OpenAI** (`whisper-1`, needs `OPENAI_API_KEY`), **local WhisperX 3.8.6** (managed Python 3.12 venv via uv, small/int8/cpu defaults), or `none`. Extract audio as 16 kHz mono 64 kbps MP3; audio >24 MB is split into chunks with segment timestamps shifted back; failed chunks are recorded as gaps. Segment timestamps only — no word-level timing, no alignment, no diarization for any backend.

**Frames (`frames.py`, local engine only):**
- Detail tiers: `transcript` (0 frames; no media download if captions exist), `efficient` (keyframes, cap 50), `balanced` (scene changes, cap 100), `token-burner` (scene, uncapped).
- Uniform sampling ≤2 fps with duration-aware budget; scene detection via ffmpeg `gt(scene,0.20)`; keyframes via `-skip_frame nokey`; fallback to uniform on static clips (<8 scenes / <4 keyframes).
- 16×16 RGB thumbnail pass removes near-duplicates (mean channel diff ≤2.0); even-subsample to cap (first+last kept); `--timestamps` pin cue frames ("look here" moments), `--start/--end` focus windows, `--resolution` (default 512, max height 1998).
- Uses ffmpeg `showinfo` `pts_time` to label actual emitted source timestamps and refuses to label on missing/non-monotonic stamps; detects `-fps_mode` vs `-vsync`.

**Captions:** picks at most one track; prefers manual then automatic; prefers `*-orig` original-language auto-caption and English when source language unknown; labels provenance (`original | unknown | requested translation`) in the report; `--sub-lang` explicit override; optional `--cookies/--cookies-from-browser` (opt-in). `parse_vtt` handles optional hours, entities, NOTE/STYLE/REGION blocks, missing blank lines, and only dedupes overlapping cues with identical display text; strips `<v>`/`<c>` tags (speaker labels lost).

**What it does NOT do:** no word timestamps/prosody/audio features, no cut/motion/colour/brightness metrics, no contact sheets, no OCR/caption geometry, no summaries (only Gemini's answer), no caption QA, no clip cutting/editing, no JSON output/manifest/batch/aggregation, no diarization, no local faster-whisper option. Download is default up to 720p with no duration/size cap.

---

## 3. Quality, tests and risk

**Strengths:** small readable stdlib-only scripts; subprocess argv lists, no `shell=True`/`eval`; `--` and `--no-playlist`; `-N 8` downloads; per-run mkdtemp dirs; final-path verification (rejects `.part/.ytdl/.json/.vtt`, `.\fN.` fragments, paths outside run dir); `%` escaping in output templates; Windows UTF-8/BOM/UTF-16 config handling; atomic config writes; `diagnostic()` truncation and key redaction in Gemini errors; tests/CI matrix (Ubuntu 22.04 py3.10, Ubuntu/macOS/Windows py3.12) with **188 tests in 16 files**, ffmpeg-synthesized fixtures, isolated HOME/env, `urlopen` monkeypatched to raise if tests attempt cloud calls, one offline yt-dlp CLI acceptance test (skipped if absent). No network/keys needed in CI.

**Risks / defects:**

| Risk | Finding | Severity for us |
|---|---|---|
| Cloud upload default | `auto` engine silently switches to Gemini if any `GEMINI_API_KEY` sits in env, `~/.config/watch/.env`, or **project cwd `.env`** — sends YouTube URL or uploaded video/audio to Google; `--question` also sent. Contradicts no-paid-API/privacy preference. | High if installed unfiltered |
| Cloud ASR | Groq/OpenAI keys read from env/config/cwd `.env`; audio uploaded in chunks; paid API quotas. Explicit `--whisper` or saved backend `auto` with keys. | Medium–High |
| Auto-install / remote code | macOS `setup.py` auto-runs `brew install ffmpeg yt-dlp`. `--install-whisperx` downloads uv via `powershell … irm https://astral.sh/uv/install.ps1 \| iex` (Windows) or `curl … \| sh` (Linux), pip-installs `torch==2.8.0`, `torchaudio==2.8.0`, `whisperx==3.8.6`, then downloads models (~1.5 GB, needs ≥3 GB disk/8 GB RAM). Issue #293 reports **9 advisories on torch 2.8.0** (fix 2.13.0); Windows/Linux installs self-described **untested**; #300 reports install failure behind restricted networks. SessionStart hook runs `check-setup.sh` (advisory, 5 s timeout) each session. | High if `--install-whisperx` run |
| Maintenance / supply chain | Single maintainer, no commits since 25 Sep 2026, 167 unreviewed PRs, no lockfile/dependency manifest, version pinning only for WhisperX install; 24k stars vs 33 commits is unusual and not an audit. | Medium–High |
| Network / auth surface | Local `is_url` accepts **any http(s) URL** (not YouTube-only) and passes it to yt-dlp; inherits user's yt-dlp config unless auth flags set (no `--ignore-config`); explicit cookie jar is read/write; yt-dlp latest release required. | Low–Medium |
| Transcript fidelity | `<v>` speaker tags stripped; segment-only timing; no word alignment even with WhisperX (`--no-align`); 16×16 dedupe can drop subtle code/text/fine-motion changes (acknowledged in docs); report is Markdown not machine-readable JSON; full work dir/media retained until manual clean. | Medium for measurements; low for casual viewing |
| Prompt/content injection | SKILL.md explicitly frames frames/captions/transcripts as untrusted evidence, never instructions. Transcript printed inside triple-backtick fence (caption text could contain backticks) but skill contract warns. No prompt injection found in repo docs. | Low |
| Docs drift | README says dedup is RGB; 0.2.0 changelog says grayscale; `frames.py` uses RGB. Tests mention stable yt-dlp while README demands latest. Minor. | Low |

No hidden downloads, obfuscation, telemetry or malicious code found in the scripts reviewed.

---

## 4. vs our `extract.py` / `s7_*` / `s6_*` and T9 `ingest-youtube`

| Capability | claude-video `/watch` | Ours / T9 | Winner |
|---|---|---|---|
| Fast captions-first path | One selected track, original-language preference, provenance label, cue timestamps kept | Ours: none (always media+ASR); T9: subtitles-first but drops times, can pick translated captions | **claude-video** (pattern) |
| Word timestamps / prosody / sound | None / none / none | Ours: extract.py word timings, librosa f0/RMS/pauses; `s6_*` sound | **Ours** |
| Picture measurement | Frame selection for viewing only; no metrics | extract.py flow/colour/cuts/contact sheet; `s7_*` native-fps cuts, caption geometry | **Ours** |
| Scene/keyframe sampling | Tiered keyframe/scene/uniform, dedupe, even-subsample, cue pinning, focus range | extract.py fixed 0.25 s motion + 1 fps sheet; s7 full 30 fps but no selective sampler | **claude-video** (pattern) |
| Frame timestamp integrity | ffmpeg `showinfo` actual PTS, refuses bad labels | extract.py assumes `idx/fps` | **claude-video** |
| Download safety | Per-run dir, final-path validation, validates partial/fragment names | extract.py checks mp4 exists then remuxes; no partial check | **claude-video** |
| Structured output / batch / manifest | Markdown report, one clip, no JSON/batch | Ours: per-video JSON, batch IDs, aggregate, errors dir; T9: frontmatter note | **Ours** |
| OCR / caption text QA / summaries / clip cutting | None (except Gemini answer) | None automated (manual dossier) | Neither |
| Transcript fidelity | VTT parsed with times; `<v>` speakers lost; no alignment | Ours: whisper words; T9: flat escaped prose | **Ours / claude-video** partially |
| Tests / packaging | 188 offline tests, cross-OS CI, self-contained skill folder | Ours: research scripts, no tests/CI; T9: skill doc only, no tests | **claude-video** |

They solve different problems: ours is a **measurement instrument**; claude-video is an **agent viewing/summarising helper** (with Gemini doing the summarising in its default cloud mode). It adds no measurement, OCR, audio, editing or caption QA capability we lack; it adds better sampling/safety/caption-selection mechanics and a clean skill shell.

---

## 5. Borrow list (all MIT, attribute "bradautomates/claude-video, MIT © 2026 Bradley Bonanno")

**Worth borrowing / adapting:**
1. **Original-caption selection + provenance** (`download.py:96-131`): `*-orig` priority, manual > auto, English-if-unknown, provenance label; fixes T9's translated-caption trap. Keep cue timestamps and `<v>` speaker tags (unlike their `parse_vtt`).
2. **PTS-verified frame extraction** (`frames.py:144-155`, `_sync_option` 115-130): read emitted `pts_time`; fail rather than mislabel; `-fps_mode vfr` vs `-vsync` detection. Upgrade `extract.py` contact-sheet/feature timestamps and any VFR refs.
3. **Selective frame sampler** (`frames.py`: keyframe/scene/uniform tiers, 16×16 dedupe, even-subsample, `--timestamps` cue pins, `--start/--end`): useful as a *local-only* "view reference range" / storyboard-spot-check helper for long refs or our own Remotion drafts; not a replacement for s7 measurement.
4. **Download hardening** (`download.py:165-196`): per-run mkdtemp, `--print-to-file after_move:%(filepath)j`, one-file path validation, reject partial/fragment/outside paths, `--`/`--no-playlist`, resolve paths before ffmpeg.
5. **VTT parser robustness** (`transcribe.py`): optional hours, entities, NOTE/STYLE/REGION, missing blank lines, overlap-scoped dedupe.
6. **Config/runtime helpers** (`config.py`, `runtime.py`): BOM-aware UTF-8/UTF-16 reads, literal dotenv parse last-wins, atomic writes, `configure_stdio()` UTF-8/backslashreplace (solves Windows cp1252 issues).
7. **Skill shell + contract**: one self-contained folder, harness-agnostic `SKILL_DIR`, untrusted-video-evidence boundary, explicit "unavailable/partial evidence" and "no silent fallback" reporting, fast `--check` preflight. Good template for a stripped Filmcraft local-only skill.
8. **Test approach**: ffmpeg-synthesized clips, isolated HOME/env, monkeypatched network that fails loudly, cross-OS CI — cheap to replicate for our scripts.

**Do not adopt:** Gemini engine / `auto` switching; Groq/OpenAI ASR; WhisperX managed installer (torch advisories, uv bootstrapper, untested Windows path, our faster-whisper already fits); macOS auto-`brew install`; SessionStart hook; capacity for uncapped 720p downloads and retained media dirs; Markdown-only report; segment-only transcripts.

**If a local-only helper is wanted:** vendor/adapt `frames.py` + `transcribe.py` + `download.py` + `runtime.py` under `Filmcraft/skills/…` with Gemini/cloud/WhisperX code removed, faster-whisper wired in, explicit `--engine local` hard-coded, and MIT attribution + THIRD_PARTY_NOTICES; or simply port the 4 patterns into our existing scripts (less new surface).

---

## 6. Bottom line

- **Verdict: Partially useful.** Strong as a reference implementation of captions-first frame extraction, timestamp integrity, safe per-run downloads, and Agent Skill packaging; weak for Filmcraft's actual measurement/audio/caption-research needs, and its optional cloud/auto-install paths conflict with our constraints.
- **Action:** borrow the ~6 patterns above (esp. original-caption provenance, PTS-labelled frames, download final-path validation, VFR sync-option detection, VTT overlap dedupe) with MIT attribution; do not install `/watch` as-is, do not run `setup.py --install-whisperx`, and do not rely on its unmaintained main branch without pinning `03ceb42f`.
- **Red flags:** auto-Gemini when key exists (incl. cwd `.env`), cloud ASR, `irm … | iex` / `curl | sh` uv bootstrap, torch 2.8.0 advisories, 3-month-stale single-maintainer repo with 167 open PRs, star count not credible as a quality signal.
- **Caveats:** no execution; runtime yt-dlp/YouTube and Gemini API claims are inferred from code/docs; issue #293 advisory list taken from the issue report, not independently re-queried against OSV.
