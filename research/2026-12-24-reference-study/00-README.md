# Reference study: how Zack D. Films and Veritasium actually talk, open, move and look

*Research dossier for rebuilding Film 003 — "Your power bill is paying for AI."*
*Study dates: 24–25 Dec 2026. Verdict after three audit rounds: **PASS WITH MINOR RESIDUAL FIXES — ready to guide production** (0 unresolved High/Medium research defects; open items are production gates).*

## Question

What does the **current (2026) Zack D. Films short format** actually do — script, voice delivery, openings, camera, motion, lighting, captions, sound — and what explanatory craft can be borrowed from **Veritasium**? The answers must rebuild Film 003 as a **hand-coded** (Three.js/Remotion/Python/numpy), local, **VoxCPM2-only** clone of that format, replacing the failed v1 explainer.

## Method (first-hand, measured)

No third-party teardown numbers were trusted. Every figure comes from our own extraction pipeline:

| Source | n | How |
|---|---:|---|
| Zack D. Films Shorts | **56** (stratified: 18 latest, 26 random spread, 12 oldest) out of a 4,372-video census | Downloaded ≤480p, word-level ASR (faster-whisper small.en), librosa f0/RMS/pauses, OpenCV optical flow/cuts/brightness/colour/detail, 1 fps contact sheets |
| Veritasium | **30** (12 top-viewed, 8 newest, 10 low-viewed) out of 451 videos | First 150 s of each, same pipeline |
| Frame-accurate pass | **12** recent 2026 Zack clips + old Film 003 | 30 fps frame differences/change-point clustering, 10 fps DIS dense flow, caption detection/geometry, brightness time series |
| Film 003 v1 baseline | 1 | Same audio/video/frame-level measures on the old delivery (`data/ours/`) |
| Sound pass | 12 recent 2026 + 4 2022 | Original-English audio, gap-floor/bed spectrum, loudness, onset/SFX candidates, intro/tail |
| VoxCPM2 pilot | 16 outputs | Installed voxcpm 2.0.3, seed determinism, prompt cache, old vs clean-proxy anchor |

Caveats are stated in every document: non-random purposive sampling, ASR spelling/punctuation errors, 480×854 low-resolution references, delivered-track audio measures, no listening/audition (the agent cannot hear), 2026 sample skewed to 20–24 Dec 2026. All claims are tagged `[measured]` / `[seen]` / `[transcript]` / `[interpretation]` / `[proposal]` / `[unverified]`.

## Documents

| File | Contents |
|---|---|
| [01-zack-script-language.md](01-zack-script-language.md) | Openers (67.3% statement/action on n=55), turns, numbers, endings, spoken syntax, written-voice audit of old Film 003, rewrite principles |
| [02-zack-voice-delivery.md](02-zack-voice-delivery.md) | 2026 narrator envelope, pauses/endings/emphasis, old VoxCPM2 failure, calibrated anchor + tiered gates + session protocol (post-pilot addendum) |
| [03-zack-picture-motion.md](03-zack-picture-motion.md) | Evolution 2022→2026, template spec, lighting/colour/detail/captions, quantitative gap, hand-coded Three.js build priorities, capability ceiling, 16 GB render budget |
| [04-veritasium-openings-and-explanation.md](04-veritasium-openings-and-explanation.md) | Openings/explanation craft, delivery vs Zack, 12 borrow rules and 10 must-not-borrow rules |
| [05-synthesis-film003-rebuild-spec.md](05-synthesis-film003-rebuild-spec.md) | **The rebuild spec**: script draft (134 tokens, 44.9 s), claim-guard table, voice protocol/gates, 17-stage + 8-IR picture blueprint, caption/graphics/sound targets, production gates; **+ dated `Addendum (25 Dec 2026) — tool-review integration and character track`** (Rocketbox-first character decision, Beats A/B/C, Phase R look test, clean-room borrow list, owner decisions) |
| [06-zack-sound-music-sfx.md](06-zack-sound-music-sfx.md) | Wall-to-wall bed (~16 dB under speech in pauses), −10.8 LUFS, no intro/sting, tail, accent proposal, SFX uncertainty |
| [07-frame-level-motion-captions.md](07-frame-level-motion-captions.md) | ~31.9 composition changes/min, 95.8% fast continuous reframes (3 hard cuts in 238 changes), motion energy, frame-0 captions (2-word, 0.867 s), glyph geometry |
| [08-voxcpm2-capability-and-pilot.md](08-voxcpm2-capability-and-pilot.md) | Installed VoxCPM2 API facts, non-deterministic seeds, prompt cache, proxy-anchor pilot, calibrated protocol changes |
| `audit/round1-*.md` | First independent audit (3 critics): 36 findings — all majors fixed |
| `audit/round2-*.md` | Second independent audit: 0 majors, minor/medium fixes applied |
| `audit/round3-verification.md` | Final verification: 36/37 resolved, residual edits applied |
| `data/` | Per-video JSON, transcripts tables, aggregate, coverage, notes, batch lists, analysis outputs |
| `contact/` | 87 contact sheets (56 Zack, 30 Ver, Film 003) |
| `scripts/` | `extract.py`, `aggregate.py`, `make_tables.py`, `coverage.py`, `measure_ours.py`, `analyze_our_voice.py` + per-agent `s1_`–`s8_` scripts |

## Headline findings (what changes the build)

- **Opening:** cold open in world at 0.00 s, first sentence resolves at median 5.7 s; 67.3% statement/action (n=55), questions are rare (1.8%). No host, no logo card, no CTA.
- **Script:** 2026 Zack sentences are longer than old Film 003's (median 16 vs 7 words); 2.4 turns/video in 2026; ending lands ~81% in as a longer sentence. Old Film 003's failure was a contiguous 85-word written-voice block (L6–L9 + first L10), not its hook.
- **Voice:** 2026 target — f0 median 154.2 Hz (125.9–175.4), range ~15.6 st, std ~6.0 st, 2.84 wps, RMS dynamics ~14 dB, speech density 0.98, statements fall −2.2 st, number sentences fall −4.8 st. Old Film 003: only 3/10 chosen lines in band, 18.9 st spread, 76.7% of 33 takes outliers, weak 24.6%-voiced anchor, pitch-blind picker. VoxCPM2 seeds are **not reproducible**; the protocol is one anchor + one style + candidate pool + gates + human audition; a spliced proxy anchor produced in-band one-draw outputs where the old anchor failed.
- **Picture:** 2026 Zack changes composition ~31.9 times/min (one every ~1.4 s), **98.7% non-hard** (95.8% fast continuous reframes, 2.5% dark-impact, 0.4% dissolve, 1.3% hard cuts); motion ~28.3 %H/s raw vs old Film 003 3.0 (~9×); 24/25 viewed 2026 clips contain humans (no-character is a minority variant); captions from frame 0.0–0.1 s in 2-word chunks (0.867 s, 66.7/min), white fill 2.22–2.58% height, centre ~77.5–78.4%; sets are multi-location and detailed.
- **Sound:** wall-to-wall low/mid bed ~15.8 dB below speech even in pauses, −10.84 LUFS reference (house −14 is an exception), no intro/logo sting, short quiet tail (~0.68 s); discrete pause SFX unconfirmed (upper bound ~1.8/min).
- **Veritasium:** not question-led openings (27/30 statements), open on concrete things/expectation breaks; borrow label→myth→question, role-taking, physicalized numbers, replacement picture; do not borrow long-form withholding, late questions, low-motion lockoffs or first-person host persona.
- **Spec:** 134-token 10-sentence draft (44.63–44.91 s at 3.08–3.10 wps), claim-guarded against the power-bill ledger; 17 build stages + 8 named internal reframes = 25 changes (~33.4/min), 0–1 hard cut; gates calibrated to reference distributions; draft passes script gates 2–4 only.

## What is NOT a research defect (production gates still open)

1. Claim-owner signature on wording/visual-only waivers (incl. C9 "made…pay", C4/C8 scope, derived ≈11.7×).
2. A clean consented human voice anchor; thresholds are provisional until calibrated.
3. Voice pilot proving ≥3.08 articulation wps + Tier 1–3 gates; mandatory human listen.
4. 5–8 person cold read/screening.
5. Stage 3 hardest-stage look test + 16 GB laptop benchmark (17-stage vs 11–12-stage fallback).
6. Frame-level verification of our render (25 changes, 0–1 hard cut, ≥95% continuous, captions).
7. Sound audition/mix decisions; certified loudness/true peak; under-speech music/SFX/key.
8. 1080p caption/post/lens validation; house exceptions (watermark, credit, 30 vs 29.7 fps, last-caption hold).

## Tool review (25 Dec 2026)

See `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-tool-review\` — consolidated map: **[T0-tool-borrow-map.md](../2026-12-25-tool-review/T0-tool-borrow-map.md)** (verified URLs/owners, licences, verdicts, borrow/reject, where each item lands, security/licence caveats, "nothing AI/paid is adopted", Remotion advisory reminder, environment notes).

| Tool (report) | Verdict |
|---|---|
| `artemnovitckii/claude-animation-skills` (`zach-d-films`) — T1 | Real (MIT, 3.8k★), but 720p starter + hard-cut recipe; **partially useful** — borrow ripple/energy FX, caption chunker/CSS, PMREM pattern |
| `joshpocock/explainer-3d` — T2 | Real but tiny (1★, MIT); author's own 3/10 Blender render; **reference/ideas only**, conflicts with measured format |
| `Anil-matcha/zack-d-films-ai-video-generator` (`zackd-director`) — T3 | Paid MuAPI/Veo/nano-banana AI pipeline with mock outputs and no LICENSE at HEAD — **not usable** |
| `VibeCode-Protocol-Suite` (`zack-higgsfield`) — T3 | Paid Higgsfield/Google Flow AI; ISC; only shot-plan schema/QC discipline ideas **borrowable as ideas** |
| `zack-history-short.skill` (local) — T5 | **Partially useful** — borrow Three.js post/tex/QA/mix patterns from `code3d/` (clean-room; no licence); ignore its old Zack rules, Gemini/ElevenLabs TTS, Modal cloud, Blender/mocap chain |
| Alternatives found — T4 | HyperFrames (Apache-2.0), claude-animated-shorts (MIT code; Remotion licence), Golden Temple (MIT), cinematic-3d-video (MIT) — **shortlist/reference only**, unspiked; post/QA ideas routed to the 05 addendum |
| **Adobe Mixamo** (Remy) — T6, T10 | Free with personal Adobe ID; rendered monetised film allowed, **no raw-file redistribution/commit, no AI/ML use**; body mocap strong, **static faces**, FBX→GLB needs owner-approved conversion-only Blender or `fbx2gltf`; site frozen/outages → download early; **runner-up / Beat-B fallback** |
| **Microsoft Rocketbox via `ch-bas/rocketbox-threejs@0.3.0`** — T10 | **MIT** (code + avatars/animations), 115 GLB avatars, 25 clips/skeleton, 67 ARKit+viseme shapes at `mid` / 7 named expressions, no login, redistributable with MIT notice; upstream `microsoft/Microsoft-Rocketbox` MIT archived but downloadable; **primary character candidate — conditional on owner sign-off + Phase R half-day look test** |
| **OpenMontage** (`OpenMontageInc/OpenMontage`) — T7 | Real, very active, 90.9k★, **AGPL-3.0**, agent-first paid-AI framework; **not usable as-is** — clean-room ideas only (determinism preflight, cue-to-landmark assertions, network-deny QA guard, transcript-vs-script gate); also flags Remotion advisories up to 4.0.550 vs our `^4.0.536` |
| **plan-critique-skills** (`serbanghita`) — T8 | MIT, 5 prompt-only skills, 17★; **partially useful** — refute-first `CONFIRMED`/`UNVERIFIED` log, decision/waiver log, two clean passes, stage gate-board template; don't install or use its software rubric |
| **ingest-youtube** (`sickn33/agentic-awesome-skills` → upstream `mycelium-hq/ai-brain-starter`) — T9 | MIT code/CC BY prose, stale divergent snapshot; **partially useful** — subtitles-first fast tier, provenance frontmatter, URL allowlist/symlink-safe writes; not a replacement for `extract.py`/`s7_*`/`s6_*` |
| **T10 character deep dive** — T10 | Screened alternatives: MPFB2 (Blender, PS3-era look, community infra risk), Quaternius (CC0 toy-like), VRoid/VRM anime (wrong style), Renderpeople (photoreal/no redistribution), Ready Player Me (dead), SMPL-X (paid), Cascadeur (non-commercial/AI), Bandai Namco (CC BY-NC), Blender Studio (Blender-only), ActorCore/AccuRIG (not better than Mixamo) — **not useful as primary** |
| `rany2/edge-tts` — T11 | Real, active (12.9k★), LGPL-3.0-only AND MIT (`srt.py` only); unofficial Microsoft Edge cloud TTS wrapper, text leaves machine, ToS ambiguity, not VoxCPM2 — **partially useful / do not adopt**; generate drafts with VoxCPM2 |
| `JuneYaooo/rea-video` — T12 | Real, young, 21.7k★, **Apache-2.0**; shot-forensics + AI-remake CLI, not a renderer; **partially useful** — borrow hard-cut/transition QA idea and measured/inferred schema; reject VLM/paid remake/installer, no LUFS |
| `CloudAI-X/threejs-skills` — T13 | Real, 5.6k★, **MIT**, docs-only 18 skills written for r188/WebGPU-TSL; **partially useful** — condense filtered r178 API card with Common Mistakes; reject TSL/r188-only APIs, no Remotion patterns |
| `bradautomates/claude-video` — T14 | Real, 24.3k★, **MIT**, stale 3 months/167 open PRs; **partially useful** — borrow caption provenance + PTS frame rules + download safety for `extract.py` future; reject Gemini auto-switch, cloud ASR, WhisperX installer |
| `AustinZ21/cinematic-skills` — T15 | Real, 455★, **MIT** (+NOTICE), single author, no tests; **partially useful** — sealed camera-move contract + look-alike pairs + failure checklist for director-pass, tuned `flash_check.py` for QA; reject AI prompt templates and 2.5D pipeline |
| `anthropics/skills` — T16 | Real, 212k★, **per-skill Apache-2.0** (no root licence; `doc-coauthoring` unlicensed); **useful selectively** — vendor subset `skill-creator`/`webapp-testing`/`frontend-design`/`pdf` with notice; Windows/OpenCode caveats on eval runner and Playwright |
| `ComposioHQ/awesome-claude-skills` → `webapp-testing` — T17 | Byte-identical re-host of T16's Anthropic skill (Apache-2.0 folder, no repo root licence); **partially useful** — use T16 official copy, borrow server-lifecycle + recon-then-action for custom-UI smoke only; no Remotion frame-QA value, Windows caveats |

**Character decision (conditional on owner sign-off D1; see T10 and the [05 spec addendum](05-synthesis-film003-rebuild-spec.md#addendum-25-dec-2026--tool-review-integration-and-character-track)):** **Rocketbox-first** (`rocketbox-threejs@0.3.0`, MIT, no login/Blender, ARKit facial shapes + 7 named expressions, three.js-native GLBs) → **Mixamo Remy fallback** (better mesh/mocap, clean rendered-film licence, static face, FBX→GLB conversion requires approval) → **implied-human safe fallback** (hands/pen + seated silhouette in the lit kitchen window, always valid). Beats: homeowner at kitchen table stage 2 (2.2–4.2 s), optional analyst at monitor desk stage 11 (25.6–28.4 s), landing silhouette stage 17 (41.8–44.9 s); total character screen time 4.2–7 s, keeping 17 stages / 25 changes / 0–1 hard cut. Phase R look test is half a day, no Blender; pass/fail gates and borrowable ideas from T1–T9 are in the addendum; Remotion dependency check and environment notes (ffmpeg not on PATH, ~8–10 GB free, Blender absent) are in T0 §4 and the addendum's owner decisions D1–D5.
