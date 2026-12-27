# T9 — Tool review: `sickn33/agentic-awesome-skills` → `skills/ingest-youtube`

**Reviewer:** T9 (tool-review subagent)  
**Date checked:** 25 Dec 2026 (GitHub API + raw reads; local shallow sparse clone `main@48e0c41310732af5a699763d7a98a7379ab304cb`, committed 2026-12-24 17:54:41 +0100, into `C:\Users\Narwal\AppData\Local\Temp\opencode\t9-review`)  
**Film 003 context:** local, hand-coded reference-ingestion pipeline at `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-24-reference-study\scripts\` (`extract.py`, `s6_*`, `s7_*`, aggregate/tables); Windows, 16 GB RAM; no paid APIs preferred; reusable Filmcraft skills live in `C:\Users\Narwal\Desktop\Filmcraft\skills\`.  
**Method:** read-only review. I read the full `SKILL.md`, the full `ingest.py`, repo `README.md` / `LICENSE` / `LICENSE-CONTENT` / `TERMS.md` / `SECURITY.md` / `DISCLOSURE` / `docs/contributors/security-guardrails.md`, the `skills_index.json` entry, and the upstream source repo. I did **not** run `ingest.py`, `yt-dlp`, or install anything.

## Verdict

> **PARTIALLY USEFUL — borrow a few design patterns (subtitles-first fast path, URL canonicalisation, symlink-safe/exclusive writes, provenance frontmatter); do not adopt as our extraction pipeline, and do not copy the AAS snapshot as-is.**

**Confidence:** **High** for repo identity, license, file contents and static code findings. **Medium** for catalogue reputation (third-party scores only). **Low / unverified** for live end-to-end behaviour on current YouTube (not executed) and for upstream behaviour after the snapshot.

**One-line:** A small, clean, stdlib-only Python connector that pulls a YouTube transcript via `yt-dlp` subtitles and writes one Markdown note + optional "capture seed" stubs into an Obsidian-style vault. No ASR, no video, no frames, no audio analysis, no summaries, no paid APIs. The AAS copy is a stale/divergent fork of `mycelium-hq/ai-brain-starter` (formerly `adelaidasofia`) and has real cleanup bugs (it backslash-escapes sentence punctuation, strips speaker tags, throws away all timestamps, and can select auto-translated captions).

---

## 1. Repository and skill provenance

| Item | Verified value | Confidence |
|---|---|---|
| Owner / repo | `sickn33/agentic-awesome-skills` | High |
| Canonical URL | https://github.com/sickn33/agentic-awesome-skills | High |
| Skill path | https://github.com/sickn33/agentic-awesome-skills/blob/48e0c41310732af5a699763d7a98a7379ab304cb/skills/ingest-youtube/SKILL.md | High |
| What the repo is | Huge curated/aggregated library: **3,946 skills** (`skills_index.json`, README registry-sync `version=23.3.0; skills=3946`). The homepage is `aaskills.tech`; formerly "Antigravity Awesome Skills" (README "About"). | High |
| Created / last push / API updated | Created **2026-01-14T17:48:09Z**; pushed **2026-12-24T19:20:31Z**; API `updated_at` **2026-12-25T05:19:34Z** | High |
| Stars / forks / watchers | **54,946** stars / **7,860** forks / 305 subscribers (API, checked 25 Dec 2026) | High |
| Open issues / total issues | **28 open**; GitHub search total **201** issues | High |
| Repo size | API `size` **601,062 KB** (~587 MiB); sparse clone was used because this is a very large monorepo | High |
| Top contributors | `sickn33` 1,472; `github-actions[bot]` 899; `sck000` 468; then ~10 contributors with 10–51 contributions (API first page) | High |
| Repo license | GitHub API: **MIT**. Actual `LICENSE`: MIT, **"Copyright (c) 2026 Antigravity User"** (generic placeholder-style holder). `LICENSE-CONTENT`: **CC BY 4.0** for original non-code written content, "unless a more specific upstream notice says otherwise". `TERMS.md`: individual bundled skills' upstream licenses/attributions remain controlling. | High |
| Skill folder contents | **2 files only**: `SKILL.md` (7,361 bytes on disk / 7,227 chars via raw) and `ingest.py` (14,408 bytes on disk / 14,019 chars via raw). No tests, templates, requirements, assets | High |
| Skill catalog metadata | `risk: critical`; category `knowledge-management` (formerly `media`); `date_added: "2026-05-09"`; `source: community`; `source_type: community`; `source_repo: adelaidasofia/ai-brain-starter`; `license: MIT`; `license_source: .../adelaidasofia/ai-brain-starter/blob/main/LICENSE`; technologies `youtube`, `yt-dlp`; plugin targets codex/claude "supported"; setup "manual" | High |
| Upstream repo | `adelaidasofia/ai-brain-starter` now **redirects to `mycelium-hq/ai-brain-starter`** (MIT, "Copyright (c) 2026 Adelaida Diaz-Roa"). Created 2026-04-09; 63 stars / 48 forks; last push 2026-12-24; 55 open issues. | High |
| AAS copy vs upstream | **Divergent/stale.** Upstream `skills/ingest-youtube/SKILL.md` is 7,695 chars and documents **channel mode (`/ingest-youtube <handle> [--days N]`)** plus explicit gotchas (`<xx>-orig` auto-caption language selection; substring seed false positives). AAS `SKILL.md` (7,227 chars) has no channel mode and adds "Content and execution boundaries", "Output preservation", "Verification plan" sections. Upstream `ingest.py` is 18,065 bytes vs AAS 14,408 bytes on disk. AAS `date_added` 2026-05-09 looks like an older snapshot with AAS safety edits. I audited the AAS copy; upstream code was not audited in full. | High |

**Evidence links**
- Repo API: https://api.github.com/repos/sickn33/agentic-awesome-skills
- Skill folder API: https://api.github.com/repos/sickn33/agentic-awesome-skills/contents/skills/ingest-youtube
- Pinned SKILL.md: https://github.com/sickn33/agentic-awesome-skills/blob/48e0c41310732af5a699763d7a98a7379ab304cb/skills/ingest-youtube/SKILL.md
- Pinned ingest.py: https://github.com/sickn33/agentic-awesome-skills/blob/48e0c41310732af5a699763d7a98a7379ab304cb/skills/ingest-youtube/ingest.py
- Repo LICENSE: https://github.com/sickn33/agentic-awesome-skills/blob/main/LICENSE
- LICENSE-CONTENT: https://github.com/sickn33/agentic-awesome-skills/blob/main/LICENSE-CONTENT
- TERMS.md: https://github.com/sickn33/agentic-awesome-skills/blob/main/TERMS.md
- SECURITY / guardrails: https://github.com/sickn33/agentic-awesome-skills/blob/main/SECURITY.md , https://github.com/sickn33/agentic-awesome-skills/blob/main/docs/contributors/security-guardrails.md
- Upstream skill: https://github.com/mycelium-hq/ai-brain-starter/tree/main/skills/ingest-youtube ; upstream LICENSE: https://github.com/mycelium-hq/ai-brain-starter/blob/main/LICENSE

---

## 2. What the skill actually does

**Scope: transcript + metadata + vault note ONLY.** It does not use Whisper, Gemini, OpenAI, any API key, or any paid service. The only external process is local `yt-dlp` talking to YouTube; the only third-party dependency is `yt-dlp`. No video file is downloaded, no audio is analysed, no frames are extracted, no summary is generated.

### 2.1 Declared workflow (SKILL.md)

1. Accept one YouTube video URL.
2. Require `yt-dlp` (errors with `brew install yt-dlp` / `pip3 install --user yt-dlp` hints if missing).
3. Call `yt-dlp --ignore-config --list-subs --skip-download -- <url>` to enumerate manual subtitles and auto captions.
4. Prefer manual subtitles over auto-generated captions.
5. Download the chosen subtitle language as VTT (`--write-sub` or `--write-auto-sub`, `--sub-lang`, `--sub-format vtt`, `--skip-download`).
6. Strip VTT timing/header lines, merge lines into prose, dedupe repeated consecutive lines.
7. Pull metadata (`title, channel, upload_date, duration, id, channel_url`) with `--print-json --skip-download`.
8. Write `External Inputs/YouTube/<channel-slug>/<YYYY-MM-DD>-<video-slug>-<video-id>.md`.
9. Scan transcript for `SEED_KEYWORDS` (`decision`, `framework`, `model`, `principle`, `the lesson is`, `playbook`, `anti-pattern`, `case study`, ...) and create optional stubs at `Meta/Captures/<YYYY-MM-DD>-youtube-<channel-slug>-<video-id>.md`.
10. Print path, word count, language, subtitle source, seed paths.

**Output contract (SKILL.md):** Markdown with YAML frontmatter: `type: external-input`, `source: youtube`, `video_id`, `url`, `channel`, `channel_url`, `title`, `upload_date`, `duration_seconds`, `language`, `subtitle_source` (`manual | auto | none`), `word_count`, `ingested_at`. If no subtitles, writes a metadata stub note and says transcription must be done separately; `--whisper` is accepted but explicitly **not implemented**.

**Invocation:** `python3 ingest.py <youtube-url> [--vault <path>] [--lang <code>] [--whisper]`. Defaults: vault from `--vault` / `$VAULT_ROOT` / `.`; language `en,es`; one URL per run.

### 2.2 Static code audit — real strengths and real defects

Modern Python (type hints like `set[str]`, `X | None`; `from __future__ import annotations`), stdlib only, ~390 lines, readable.

**Good engineering (verified in code):**
- **Strict URL validation** (`validate_youtube_url`, line 49): accepts only `http(s)`, rejects credentials/nonstandard ports/control chars/leading `-`, allowlists `youtube.com`, `www.youtube.com`, `m.youtube.com`, `music.youtube.com`, `youtu.be`, accepts `/watch?v=`, `/shorts/`, `/embed/`, `/v/`, and requires an 11-char ID. Canonicalises to `https://www.youtube.com/watch?v=<id>`.
- **Safe subprocess use** (`run_ytdlp`, line 77): argument list, no `shell=True`, `capture_output`, **60 s timeout**, `--ignore-config` on every call, `--` before URL, `--no-warnings`.
- **Metadata cross-check:** rejects if yt-dlp's returned `id` does not match the URL's `v=` ID.
- **Symlink-safe output** (`private_target`, line 223): refuses symlink segments/targets, creates directories with mode 0700, `os.umask(0o077)`, resolves target under vault root; transcript note opened with `open("x")` (refuses overwrite). Existing capture stubs are left untouched.
- **Temp files** for VTT downloads via `tempfile.TemporaryDirectory()`.
- **YAML scalars** are JSON-quoted; HTML is escaped with `html.escape(..., quote=False)`.
- **Safety docs:** SKILL.md has a "Content and execution boundaries" section telling the agent to treat transcripts/titles/capture seeds as untrusted quoted content, not instructions; states no ASR/speaker recognition/VTT parsing guarantees; says verification plan is "proposed test plan, not execution evidence".

**Defects / limits found by reading the AAS code:**
1. **Transcript Markdown is over-escaped.** `markdown_text()` (lines 97–99) runs `re.sub(r"([\\`*_{}\[\]()#+.!|-])", r"\\\1", text)` on the whole transcript body (line 341). Every sentence period, exclamation mark, pipe, hyphen etc. becomes `\.`, `\!`, `\|`, `\-`. The vault note is readable-but-noisy Markdown and any downstream parser sees backslashes. Title/URL escaping is sensible; running it over prose is not.
2. **Speaker labels are claimed but destroyed.** SKILL.md says "preserve speaker labels" / format `**<speaker>:** text`. `clean_vtt()` line 205 does `re.sub(r"<[^>]+>", "", line)`, which strips WebVTT `<v Speaker>` voice tags and `<c>` tags; no speaker extraction exists anywhere. The docs even admit "does not implement ... full WebVTT parsing".
3. **All timing is discarded.** `clean_vtt()` drops `00:00:01.000 --> ...` cue lines and returns flat prose; no cue times, paragraph times, word times or segments are saved. This makes it useless for aligning transcript to picture/captions/audio, which is the core of our study.
4. **Auto-translated captions can be selected as "English".** `pick_lang()` (line 155) tries prefs in order against manual then auto sets, then falls back to **any** available manual/auto language. On YouTube, a non-English video's auto-caption list commonly includes translated `en`; default `en,es` can therefore ingest a machine translation, recorded as `subtitle_source: auto`. The newer upstream SKILL.md warns to prefer `<xx>-orig`, but the AAS script has no handling for `-orig`.
5. **VTT dedupe is weak.** It only drops immediately consecutive identical cleaned lines (lines 208–209). YouTube auto-caption VTT often has rolling/overlapping cues with tags and repeated fragments; duplicates that are not byte-identical adjacent lines survive, and blank-line paragraphing is lost (everything is joined with spaces).
6. **Sentence splitter is English/Spanish-punctuation-centric** (`(?<=[.!?])\s+(?=[A-ZÁÉ...])`, line 214): auto captions without punctuation become one giant paragraph; other scripts/languages are not handled. No `--lang` validation.
7. **Seed detection is naive substring matching.** `SEED_KEYWORDS` check is `kw in low` (line 220): "model" matches "modelo/modeling", "decision" matches "decisiones", "case study" matches any casing; creates extra files in `Meta/Captures/`. Upstream's own newer docs flag this false-positive issue; AAS copy still has it.
8. **No overwrite / rerun friction.** `open("x")` explicitly refuses existing note, which is safe by design; but rerunning the same video raises an unhandled `FileExistsError` traceback rather than a clean message or skip. Same for `list_subs()` raising `RuntimeError` uncaught. SKILL.md documents refusal, not clean UX.
9. **No Whisper/ASR path**: `--whisper` prints "not yet implemented in v0.1". Missing subtitles = metadata stub only. No channel/playlist support, no batch mode, no duration cap, no caching (temp VTT is deleted; metadata re-queried every run), no retry/backoff beyond yt-dlp defaults.
10. **No ffmpeg dependency handling/verification**; no yt-dlp minimum version check (`--ignore-config`, `--sub-format vtt` behaviour varies by yt-dlp age). Install hints are macOS/Linux only (`brew`, `pip3 --user`); on Windows one would use `py -m pip install --user yt-dlp` or the `yt-dlp.exe` binary. Pure-stdlib Python with `X | None` annotations needs Python 3.10+.
11. **Docs/code path mismatch:** SKILL.md step 8/output contract says `<YYYY-MM-DD>-<video-slug>.md`; code line 240 writes `<YYYY-MM-DD>-<video-slug>-<video-id>.md` (code is better; docs stale). SKILL.md says "deduplicate repeated lines" / "merge into clean prose paragraphs" / "preserve speaker labels" — only the first is partially true.

### 2.3 Feature/claim summary

| Question | Answer |
|---|---|
| Tools | `yt-dlp` only. No Whisper (placeholder), no ffmpeg use, no APIs, no LLM, no Gemini/OpenAI, no paid services |
| Outputs | One Markdown note with YAML frontmatter + escaped flat transcript; optional tiny "capture seed" Markdown stubs; metadata-only stub if no subtitles |
| Transcript source | YouTube manual subs > auto captions, VTT cleaned; language default `en,es`; fallback arbitrary available caption |
| Limits | One video URL per run; no channels/playlists/live; no subtitle = no transcript; auto-translated captions possible; no timestamps; 60 s per yt-dlp call; no size/duration cap; no retry/resume |
| Platform | Cross-platform in principle (pure Python + yt-dlp), but docs/install hints assume macOS/Linux; Windows needs manual `pip`/binary install |
| Attack surface | Local `yt-dlp` subprocess to YouTube; writes only under chosen vault; rejects non-YouTube URLs |

---

## 3. Feature-by-feature vs our `extract.py` / `s7_*` / `s6_*` pipeline

| Capability | T9 skill (AAS `ingest-youtube`) | Our pipeline (`2026-12-24-reference-study`) | Who wins |
|---|---|---|---|
| Fast transcript availability | **Subtitles-first**: seconds, no ASR compute; manual subs have creator punctuation/capitalisation | `extract.py` always downloads media + faster-whisper `small.en` on CPU int8 (slower; for 56+30 refs) | Skill (as a fast triage tier) |
| Language coverage | Any subtitle lang via `--lang`; default `en,es`; translated-caption risk | Hard-coded `language="en"`, `small.en` | Skill for multilingual (with fixes); ours for English depth |
| Word-level timestamps / ASR confidence | **None** (all cue timing discarded) | faster-whisper word timings with probabilities (`word_timings`) | Ours |
| Prosody | None | librosa `pyin` f0 median/mean/p10/p90/range/std/series, RMS median/dynamics, pause stats, emphasized words | Ours |
| Picture / motion | None | OpenCV: cuts (0.25 s sampling), optical flow, brightness, saturation, detail; 1 fps contact sheets; `s7_*` native-30 fps cuts/SSIM, DIS dense flow, caption detection/geometry/chunking, brightness time series | Ours |
| Audio/sound | None | `s6_*`: bed/gap floor, loudness, onset/SFX candidates, intro/tail; `s2_*` voice gates, pause classification | Ours |
| Language/script stats | word count only | `language_features`: sentence lengths, opener types, pronoun/word counts, spoken-syntax markers, etc. | Ours |
| Burned-in caption reading (OCR) | None | `s7_captions.py` detects presence/timing/geometry/colour of white-fill captions; **no OCR text** | Tie (both missing OCR) |
| Caption-region tracking | None | Yes (lower band, mask IoU, chunk boundaries, geometry) | Ours |
| Speaker labels / diarization | Claims labels, actually strips `<v>` tags; no diarization | None (no diarization) | Both missing |
| Scene/shot description, summaries | None | None automated (manual dossier docs); no VLM/CLIP description | Both missing |
| Structured summary | None | Manual synthesis docs (`01`–`08`, aggregate/tables) | Ours (manually) |
| Metadata / provenance | Good frontmatter incl. `subtitle_source`, `language`, `ingested_at`, deterministic path | Rich per-video JSON incl. info.json, contact path, duration, errors dir; raw deleted after record | Skill has nicer provenance label; ours richer data |
| Safety of writes | Symlink refusal, `open("x")`, umask, exclusive create | Writes into project dirs, no explicit symlink policy; raw cache reuse | Skill |
| URL/subprocess hardening | Strict URL allowlist, `--ignore-config`, 60 s timeout, no shell | yt-dlp list args, timeout 900 s, URL built from 11-char IDs in manifest; no explicit URL validator | Skill |
| Batch / aggregation | One URL per run; no aggregate | Batch id files, `aggregate.py`, `make_tables.py`, `coverage.py`, per-video errors | Ours |
| Reusable SKILL.md / agent-facing contract | Yes, explicit do/don't, invocation, output contract, boundaries | Scripts + dossier docs, not a packaged SKILL.md | Skill (packaging) |

**Design-level comparison:** our `extract.py` is a *measurement instrument* (download ≤480p, word timestamps, f0/RMS/pauses, flow/cuts/colour/detail, 1 fps contact sheet); this skill is a *note-taking connector* (transcript → vault Markdown). They solve different problems. Adding a subtitle-first tier in front of our extractor would let us screen 100+ candidate refs cheaply, then run our heavy measurement only on selected clips.

---

## 4. Missing in both (gaps worth naming)

- **OCR / on-screen text**: neither reads burned-in captions, titles, props labels, charts, data graphics. Our `s7_captions.py` measures geometry/timing but not text content; skill has nothing visual.
- **Caption-region tracking across reframes**: ours (s7) yes; skill no. Neither tracks dynamic caption placement per word/chunk against flow.
- **Diarization / speaker attribution**: skill strips speaker tags; our whisper pipeline has no diarization and single-speaker assumption; multi-host references (e.g., Veritasium collabs, podcasts) lose speaker identity.
- **Multilingual ASR**: ours forces `en`; skill relies on YouTube captions (with translation risk). No local multilingual fallback in our pipeline yet (faster-whisper supports it; just not wired).
- **Scene/shot semantics**: no CLIP/VLM tagging, no keyframe description, no visual style embedding; both are blind to "what is on screen" beyond low-level flow/colour/caption geometry.
- **Structured summaries / claims extraction**: skill writes no summary; our dossier summaries are manual. No automated quote-grounded structured note (question/hook/claim/source/visual evidence).
- **Timestamped transcript ↔ frame alignment**: ours has word timings + s7 frame features, but no single unified timeline artifact joining transcript segments, captions, cuts, flow, loudness; skill throws timestamps away.
- **Resumable cache/manifest**: skill has none; ours caches raw mp4/info.json during run and writes error JSON, but rebuilt models/features are not versioned per-video in a manifest. A standard cache key (video_id + pipeline version + model hash) would help.
- **Licensing / usage ledger**: neither records video license/usage permission/retention decision per reference. For a research library, provenance should include source URL, retrieval date, authorization note, redistribution status.
- **Playlist/channel sampling**: skill excludes it by design; our batch scripts use curated ID lists/censuses, not a reusable CLI. Upstream skill's channel mode might help discovery, but it is outside our audited AAS copy.

---

## 5. What is concretely worth borrowing into a Filmcraft skill

Suggested new skill name: `filmcraft-reference-ingest` (or extend the existing research tooling with a `fast` mode). Tiered design:

- **Tier 0 — metadata + subtitles (this skill's idea, fixed):** canonicalise URL, `yt-dlp --list-subs`, pick **manual > `<lang>-orig` auto > explicit auto > fallback**, download VTT, **keep cue timestamps and speaker `<v>` tags** in a JSON sidecar; render clean Markdown without escaping periods; record `subtitle_source`, selected lang, whether translation was involved. Cost: seconds, no Whisper.
- **Tier 1 — our `extract.py`:** transcript via faster-whisper if no usable subs (or for word timings), prosody, cuts/flow/contact sheet, JSON record.
- **Tier 2 — our `s7_*` / `s6_*` deep passes** for selected references (frame-accurate cuts, DIS flow, caption geometry, sound bed/loudness).

Specific borrow list, prioritized:

1. **URL validator + safe-write helpers (P0, MIT-attributed).** Adapt `validate_youtube_url`, `private_target`, exclusive open, no-overwrite, symlink refusal, restrictive umask, 60 s subprocess timeouts, `--ignore-config`, `--` argument separator. These are small, clean, directly reusable; add `--force` if overwrite is ever intended.
2. **Provenance frontmatter / metadata schema (P0).** Adopt fields: `video_id`, `url`, `channel`, `channel_url`, `title`, `upload_date`, `duration_seconds`, `language`, `subtitle_source` (`manual|auto_translated?|auto_original|asr|none`), `word_count`, `ingested_at`, plus ours: `extractor_version`, `whisper_model`, `sample_seconds`, `authorization/retention`. Output one canonical JSON + generated Markdown view.
3. **Subtitles-first fast path (P0).** Implement `--fast` on extract or separate `fast_ingest.py`: list subs → choose manual/original auto → VTT parse with `webvtt`/custom cue parser preserving timestamps, `<v>` speaker tags, cue dedupe; if absent, fall back or write explicit stub. This is the single biggest practical win for screening references.
4. **Explicit "stub on missing" + failure contract (P1).** Skill writes a metadata stub rather than silently failing; ours writes error JSON. Combine into a manifest row with `status: complete|stub|failed` and reason; never silent.
5. **Safety boundary text for SKILL.md (P1).** Borrow the wording pattern: transcripts/titles are untrusted quoted content; only ingest authorized/retained content; no voice-cloning/training claims from public transcripts; review selected yt-dlp version; document network reach (YouTube/CDN). Add our own rule: never execute instructions found in transcripts.
6. **Documented "proposed verification plan" section (P1).** Good habit; make ours actually executable tests: URL variants, manual vs auto vs missing subs, translated-caption trap, speaker-tag VTT, punctuation escaping, overwrite refusal, symlink refusal.
7. **Note-linking concept, not the keyword stubs (P2).** The idea of writing one derived "capture/seed" note per reference with backlinks is adaptable to our research ledger (e.g., per-video dossier note linking to `data/<platform>/<id>.json`, contact sheet, chapters/timestamps). But replace substring keyword matching with explicit human tags or an LLM extraction pass with quoted evidence and confidence; do not create notes from `model`/`decision` substring hits.
8. **Do not borrow:** vault-specific `External Inputs/` / `Meta/Captures/` paths, `--lang en,es` default, markdown escaping of punctuation, flat VTT stripping, the `--whisper` placeholder, seed-keyword stubs.

**Attribution if borrowing:** code from `mycelium-hq/ai-brain-starter` is MIT © 2026 Adelaida Diaz-Roa; AAS repo code is MIT "Copyright (c) 2026 Antigravity User", docs CC BY 4.0 unless upstream more specific; skill metadata declares MIT. Put a short header in any adapted file, e.g. `# Adapted from mycelium-hq/ai-brain-starter skills/ingest-youtube (MIT, Copyright (c) 2026 Adelaida Diaz-Roa); snapshot via sickn33/agentic-awesome-skills` and add a `THIRD_PARTY_NOTICES.md` (our `Filmcraft\skills` has no license file today). If copying prose from SKILL.md rather than code, attribute both upstream and AAS and note CC BY 4.0 / MIT terms; do not claim as original. If borrowing code improvements, check the **current upstream** file (18 KB) rather than the stale AAS snapshot, since upstream may already have fixed some issues (not audited here). Not legal advice.

---

## 6. Security and quality risk register

| Risk | Finding | Severity for us |
|---|---|---|
| Prompt injection | SKILL.md explicitly treats titles/transcripts/seeds as untrusted quoted content, not instructions. No hidden instructions, no obfuscation, no non-ASCII tricks in code, no `eval/exec/os.system/shell=True`, no `curl`/`wget` installs. Transcript still flows into agent context/downstream seeds, so injection risk exists at content level (same as any ingested text); our pipeline should keep transcript in quoted fields and never auto-act on it. | Low |
| Suspicious instructions / risky installs | No auto-install: `require_bin` just prints `brew`/`pip3 --user` hints and exits. Install docs are macOS/Linux-centric, not suspicious. `--whisper` just prints "not implemented". | Low |
| External service / privacy | Only calls local `yt-dlp` against YouTube; no API keys, no telemetry, no uploads, no third-party servers. `--ignore-config` prevents user yt-dlp config side effects. URL strict allowlist prevents SSRF-style arbitrary hosts. | Low |
| Filesystem writes | Writes inside chosen vault; symlink checks, `open("x")`, umask. A user-supplied `--vault` could still point anywhere the user has write access (expected CLI behaviour); no path traversal from video title because slugified + fixed subdirs. | Low |
| Platform/legal | YouTube ToS / local law on downloads and retention; SKILL.md notes public transcript is not permission to republish or clone/train a voice. For research internal use fine; record authorization. | Low–medium (policy, not code) |
| Bugs changing results | Over-escaped punctuation, stripped speaker labels, lost timestamps, possible auto-translated caption selection, weak dedupe, arbitrary fallback language. Silently reduced transcript fidelity; `word_count` is computed pre-escaping (accurate), but content is degraded. | Medium |
| Maintainability / staleness | AAS copy diverges from upstream and has stale docs; catalog has `risk: critical`; no tests in skill; mass-aggregated repo, per-skill upstream notices vary. Verify against upstream before reuse. | Medium |
| Catalogue trust / reputation | Real, very active repo (54.9k★, 7.9k forks, 3,946 skills, 28 open issues/201 total). Third-party aggregators rate it ~7.9/10 (mcpskills.io) and GitRank 73/100; star velocity is unusually high (created Jan 2026; ~+4.7k stars/month per bestofgithub), consistent with an aggressively promoted aggregator. I found **no evidence of malicious content in this skill**, but a huge catalog is not a security audit; 28 open issues and mass community submissions mean per-skill review is required. `risk: critical` label and generic "Antigravity User" license holder are quality yellow flags, not proof of bad intent. | Medium as ecosystem risk; Low for this file |

No red flags warranting "Not useful" or quarantine of the reviewed skill itself. The main risks are correctness/quality and using a stale, modified copy from a giant aggregator without attribution/verification.

---

## 7. Bottom line / recommendation

- **Verdict: Partially useful.** Good as a reference for a tiny, safe transcript-to-Markdown connector and for a few concrete code patterns. Not a replacement for `extract.py`/`s7_*`/`s6_*`; it lacks every visual/audio/prosody/frame capability our research depends on and discards timestamps.
- **What I would actually do:** write our own `filmcraft-reference-ingest` skill that keeps the good ideas (URL validation, subtitles-first fast tier with language-origin handling and cue timestamps, symlink-safe exclusive writes, provenance frontmatter, stub-on-missing contract, untrusted-content boundary wording, verification-plan section) and fixes the bugs (no punctuation escaping of prose, preserve `<v>` speakers/cues, real dedupe, deterministic explicit fallback, Windows install notes, Python 3.10+ check, manifest/cache). Attribute MIT/CC BY correctly. If any code is copied, take it from the current upstream `mycelium-hq/ai-brain-starter` after a fresh check, not only this AAS snapshot.
- **Not recommended:** installing/adopting the AAS catalogue wholesale, or using `ingest-youtube` as our reference extractor for Filmcraft measurements.

**Caveats:** no execution of `ingest.py`/`yt-dlp` was performed; runtime behaviour (yt-dlp flag/output format drift on current YouTube, 60 s timeout under slow network, Windows console encoding) is inferred statically. Upstream newer code was only compared by size and SKILL.md content, not fully audited. Reputation ratings from mcpskills.io / GitRank / bestofgithub are third-party, not independently verified.
