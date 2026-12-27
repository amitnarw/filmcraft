---
name: voice-direction
description: "Use when recording narration. Film 004+ default: one consistent human narrator, written consent/licence, no placeholder in final. VoxCPM2 local workflows are legacy/consented fallback only."
---

# Voice direction (Film 004+ human narrator default; VoxCPM2 legacy)

> **Film 004+ override (26 Dec 2026) — this block wins.** For every new film use `docs/18-film004-shortform-playbook.md` and `skills/ordinary-mystery-short/SKILL.md`. Record/approve **one consistent human narrator** with written consent/licence; same person across episodes; no TTS/proxy in a final new film; no placeholder-voice note. Use the human recording/timing chain for the timeline; never swap in VoxCPM2 to save time. VoxCPM2 is legacy for Film 001–003/prototypes or a later consented synthetic extension only with explicit owner approval. All VoxCPM2-specific policy, anchors and gates below are **historical/legacy** for Film 004+.

**Historical Film 001–003 engine policy (superseded for Film 004+): VoxCPM2 is the only voice engine.** No Qwen3-TTS, IndexTTS, Chatterbox, ZONOS3-Mini, KittenTTS2 or other TTS fallback. If it will not load, fix the environment or stop.

- Engine: `.tts/voxcpm2/.venv/Scripts/python.exe`, model `openbmb/VoxCPM2` cached locally (offline). **Reference voice (revised 25 Dec 2026): one clean consented human anchor** that passes the calibrated gate (6–30 s, voiced ≥30%, 2-s phrase-median IQR ≤5.0 st over ≥3 valid blocks, span ≤10 st, no internal gap >0.8 s, ASR ≥95%, consent/rights sidecar). Do **not** use `public/voice/references/narrator-discovery/reference.wav`: rejected (24.6% voiced, phrase f0 jumps ~99→226 Hz, dead gaps, unknown provenance). Optional ultimate cloning from a directed scratch read is in `skills/voice-performance/SKILL.md` §5.
- **Caller (revised):** `<project>/audio/tts.py <script.json> <outDir> <anchor.wav>`. One process, lines sequentially. Apply a **fixed seed list in the same order to every line** (e.g. 3 seeds → 3 takes/line); every call is an independent candidate; seeds are **not reproducible** (do not claim a fixed seed replays a take). For a 10-line script, 3 takes/line = 30 calls ≈ 8–20 min. Writes raw wavs + `summary.json` (seed, call index, hash, metrics).
- **Memory**: loading needs ~7+ GB free commit. If you see `OSError 1455 (paging file is too small)`, free disk on C: (npm cache, temp bundles) so the pagefile can grow, then retry. Never silently switch to another TTS.
- **Timing**: trim silence, write `<out>/pauses.json` with internal pause positions (gap ≥ 0.18 s below −38 dBFS, ≥ 0.22 s long). The middle of each pause is a sentence boundary; `build-timeline.mts` uses boundaries to split multi-sentence lines across shots. Keep pauses at sentence boundaries (and at written commas where intended); avoid spurious mid-clause pauses.
- **Quality gate per take (revised 25 Dec 2026 — tiered, see `voice-performance` §10):**
  - **Tier 1 hard (reject take):** no null f0; voiced ≥15% (warn <30%); f0 median 110–205 Hz; wps 2.4–3.8; max internal pause ≤0.90 s (warn >0.72 s; no unpunctuated pause >0.40 s); ASR content ≥95% after number-format normalisation (flag "PJM"/proper nouns for human).
  - **Tier 2 soft (ranking/diagnostic):** f0 121.6–200.2 Hz (stronger 125.9–175.4), range 7.83–16.11 st, std 3.80–6.28 st, wps 2.67–3.10, dynamics 12.6–16.5 dB, voiced ≥30%.
  - If a line has no Tier-1 pass: one **whole-session reroll** (all lines, next seed block), max **2**; then change only punctuation/text shaping or replace the anchor.
  - **Tier 3 film-level:** film median f0 125.9–175.4 Hz (reference ~154.2); line-median f0 spread **≤5.0 st hard / ≤3.0 st target**; range/std/wps/dynamics medians ≈15.6 st / 5.96 st / 2.84 wps / 14.2 dB; speech density ≥0.90 (target ≥0.95); falling sentence endings (statements −2.2 st median; number sentences −4.8 st); number and "you" emphasis lifted. Never write "cleared" from measurements alone — **human audition is mandatory**.
- **Pauses / assembly:** film-level word-gap pause rate 0.19–0.31/s soft target (hard 0.10–0.45/s); max internal gap ≤0.90 s hard (design ≤0.80 s; warn >0.72 s); spurious/unpunctuated pauses 0 target, ≤1/film warn, ≥2 fail; inter-line gaps ≤0.8 s except 1–2 storyboarded beats; speech density ≥0.90 (target ≥0.95). Do not gate pause rate per line. Compare word-gap definitions only with word-gap targets; report the energy detector as a secondary raw-take check. Old Film 003's 0.171/s rate was below band and its 1.17–1.42 s inter-line gaps / 0.753 density fail.
- Voice post: `base_audio.voice_chain()` (85 Hz HP, mud cut, presence, air, 2.6:1 comp, de-ess, −19 dBFS, 7 % room). One room, one chain for the whole film; re-measure the post stem.
- Report: line id, text, anchor hash, film style, duration, words/s, pauses, take seed/call/hash, gate results in `audio/tts-report.json`, plus the named human audition sign-off.

## Performance control (revised 25 Dec 2026)

VoxCPM2 keeps the reference timbre and accepts natural-language text in parentheses at the start of `text`; the tag is not spoken. **The parentheses are plain text tokens, not a parsed style channel.**

- **ONE style setting for the entire film** (default: none, or the identical short neutral tag on every line). The old recipe — different per-line style tags, 3–5 takes per line with variants of the tag, selected by measurement — is **retracted as the default for Zack-format films**. It coincided with the single-narrator illusion breaking (old Film 003: 18.9 st spread across chosen lines, only 3/10 in pitch band; 76.7% of 33 takes outliers).
- Do not put delivery notes in the spoken text. Keep optional `delivery` notes per line as brief/audition notes (`emphasis`, `pace`), not as different prefixes.
- A fixed seed list applied to all lines, every call a candidate; no per-line seed lottery, no fixed-seed reproducibility claims.
- **Prompt cache / experimental modes only:** `model.tts_model` has `build_prompt_cache()`, `generate_with_prompt_cache()`, `merge_prompt_cache()` and streaming variants; cache reuse is equivalent (saves ~0.3 s/call); merge chaining/combined/one-call are fallback experiments, not default.
- Results vary: happy/excited comes through more reliably than sad; the words and punctuation must carry the feeling first. Numbers are the top emphasized words (+3.28 st); "you/your" is next (+2.70 st); statements fall and number sentences fall harder.
- Non-verbal tags (breaths, laughs, sighs) only as a deliberate test; never default.
- Dialogue post after selection: clean edit, breaths kept where they mean something, one room tone under the film, `voice_chain()`, voice 8-11 dB over the ducked bed; assemble with short gaps and check film density.
- Full workflow: `skills/voice-performance/SKILL.md`. Direction prompts: `docs/02-human-voice-style-guide.md` ("Performance layer").

## 2026-12-25 update from reference study

Source: `research/2026-12-24-reference-study/02-zack-voice-delivery.md`, `05-synthesis-film003-rebuild-spec.md` §5, `08-voxcpm2-capability-and-pilot.md`.

- **Anchor:** record/select one clean consented adult human, unrelated neutral text ~30–45 words, 6–30 s (8–20 s recommended), dry mono, quiet room, natural steady pace, 3 takes, trim silence only, peak ~−3 dBFS. Pass **all**: voiced ≥30% (warn <50%); 2-s non-overlapping phrase-median f0 **IQR ≤5.0 st** over **≥3 valid blocks** (≥4 voiced frames/block; final partial <2 s ignored; if <3 blocks, record longer/re-record), span ≤10 st; no internal gap >0.8 s; ASR transcript ≥95%; `CONSENT.md`/licence + SHA-256; human listen. Reject old `narrator-discovery` reference (24.6% voiced, ~99→226 Hz, phrase IQR 7.15 st, dead gaps). Proxy splice is a numeric pass example only, not production.
- **Required baseline checks in 2026 target terms:** f0 median ~154 Hz (p10–p90 126–175), whole-clip range ~15.6 st, std ~6.0 st, pace ~2.84 wps, RMS dynamics ~14 dB, speech density ~0.98, statements fall (−2.2 st median) and number sentences fall more (−4.8 st; 83% fall ≥1 st), numbers lifted (+3.28 st; duration 0.427 s) and "you" lifted (+2.70 st), final-word lengthening ~1.40× (gate ≥1.25× when n≥6).
- **Pause/assembly details:** target word-gap rate 0.19–0.31/s soft (median 0.261; ~8–14 pauses in a ~44 s film), max pause ≤0.90 s hard (warn >0.72 s; target longest median 0.57 s, only 1/24 >0.8 s), spurious 0 target / ≤1 warn, align to sentence boundaries; inter-line gaps ≤0.8 s except 1–2 storyboarded beats; density ≥0.90 target ≥0.95. Old chosen takes: energy rate 0.171/s (below band), density 0.753, gaps 1.17–1.42 s — all fail.
- **Reference timing:** the rebuilt script is 10 sentences / 134 tokens ≈ 44.6–44.9 s at 3.08–3.10 wps; timing is coupled to token count (see `human-dialogue-pass` / `05` §4.1).
- **What still needs ears:** timbre/identity, naturalness, accent/breathiness, whether high-f0 takes sound like the same person, perceived octave, emotional tone. No speaker-embedding gate installed; MFCC similarity is not discriminative. **Mandatory human A/B per line against anchor + full-film listen before lock; the agent cannot hear; never claim "cleared" from measurements alone.**

*Source: research/2026-12-24-reference-study (25 Dec 2026, 3 audit rounds pass).*
