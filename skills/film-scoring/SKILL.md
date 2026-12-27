---
name: film-scoring
description: "Use when spotting, composing, rendering and mixing an original score or licensed cue for legacy films. Film 004+ default is licensed/recorded music + ambience + foley with human audition ≥7/10 and ≈−14 LUFS; code-driven synthesis is an explicit exception, not the default."
---

# Film scoring and sound stems

> **Film 004+ override (26 Dec 2026) — this block wins.** For every new film use `docs/18-film004-shortform-playbook.md` and `skills/ordinary-mystery-short/SKILL.md`. **Do not default to code-driven synthesis.** Use licensed/recorded music, ambience and foley (see `music-supervisor`, `templates/film004-shortform/sound-licence-ledger.csv`); human audition each stem/full mix **≥7/10** on phone/earbuds/laptop; default master **≈−14 LUFS / TP ≤−1 dBTP**. Code-driven scoring is allowed only as a dated owner-approved exception and must still use real samples/recorded sources where possible and pass the same audition. All −11±1 LUFS, wall-to-wall "never dry" bed and un-auditioned synth guidance below is **historical for Film 001–003/Zack-format archives only**.

Source for the historical lanes: `research/2026-12-24-cinema-grade/04-code-driven-score.md` and `05-sound-design-and-mix.md`; 2026 reference sound model: `research/2026-12-24-reference-study` (25 Dec 2026, 3 audit rounds pass), studies 06 and 05 §7. Use with `music-supervisor` (licensed Scott Buckley cues) and `film-finish` (final mix). **For Film 004+ the new playbook governs.**

## Decision: licensed track or code-driven score

**Film 004+ default:** licensed/recorded track edited to picture and credited; recorded/licensed ambience and foley; human narrator. Code-driven score is an exception, not the default.

For historical/legacy films:

- A licensed Scott Buckley CC-BY track, edited to picture and credited, is faster and usually more polished for a single emotional bed.
- A code-driven score wins when the film needs an original theme, exact hit sync on picture, or stems for dialogue-aware mixing.
- Code-driven is viable in **hybrid, electronic, ambient, tension and minimal-orchestral** lanes. It will not match a top orchestral, choral or exposed-lyric score. Do not fake a full orchestra with thin samples; choose a lane the tools can carry.
- No generative music models, no paid APIs.

## 1. Spotting and cue sheet

- Spot the locked edit first: where cues start and stop, emotion, intensity, perspective, and where music is silent. Plan at least one quiet or silent passage per film for slower house formats; for 2026 Zack-format films **never dry** — continuous wall-to-wall low/mid bed from 0.00 s, "quiet" means lower/calmer bed, not silence (see 25 Dec update).
- Cue sheet table: cue id | start-end (bar/beat + timecode) | hit points (picture frames) | instrument / perspective | intensity (1-5) | what changes | stem.
- Music enters after the hook has landed unless the music itself is the hook. For 2026 Zack format the bed starts at **0.00 s under the first word**; no intro sting or pre-roll.
- Keep the cue sheet in `audio/score-notes.md` and mirror times in the audio build script.

## 2. Motif

- Write one 3-5 note motif with rhythm. State it plainly once, then transform it: inversion, augmentation, half-time, new instrument, new register. For 2026 Zack format use a free-time ambient pad/score (no confirmed beat grid; no key claim).
- Add a second related idea only when the film has two poles (home vs work, wet vs dry). Each theme belongs to one side and they meet at the end.
- Record key, tempo, scale, chords and instrument map in `audio/score-notes.md`.

## 3. Code-driven score stack (local, free)

- `music21` for notes and theory; `pretty_midi` / `mido` for MIDI; numpy/scipy for synth textures and processing.
- `sfizz_render` with CC0 `assets/samples/VSCO-2-CE/` and `assets/samples/VCSL/`; optional Spitfire SSO / BBC SO Discover if the licence allows. Local check: sfizz 1.2.3, music21 10.5.3, VSCO-2-CE, VCSL.
- Reverb/delay/compression in numpy/scipy or `pedalboard`; keep rooms synthetic or from a licensed or self-recorded IR.
- Humanise timing and velocity slightly, vary dynamics with modulation not just volume automation, and spread instruments by register so they do not mask speech.
- Render each stem to 48 kHz 24-bit WAV; keep stems in `audio/stems/` and sum them into the master rather than rendering one glued file.

## 4. Hit sync

- Place hit points to the frame; allow 0 to +1 frame late rather than early.
- Leave pre-laps and tails: start ambience or music slightly before a cut and let reverb tails cross it.
- Cap simultaneous layers (glue, not pile-up). Reserve deep sub for a few moments.

## 5. Dialogue-aware mix

- Voice **8-11 dB over the ducked bed** during speech (house guard); for 2026 Zack format the bed never drops out in pauses: reference pause floor is ~15.8 dB below speech RMS (house target −16±3 dB rel speech, hard corridor −13…−22; see 25 Dec update). Never dry.
- Duck music/FX only **2-4 dB in 1-4 kHz** during speech, keyed from the voice stem. Never duck the whole spectrum or pump the bass.
- Keep speech 300 Hz-3.4 kHz clear. Keep bass mono below ~100-120 Hz. Avoid bass-heavy cues under speech; shape bed low/mid (centroid ≈1.8–3.2 kHz).
- Master lightly: glue compression and gentle saturation on buses, not on the sum. Keep WAV true peak <= -1.6 dBTP.
- Deliver **-11 ±1 LUFS integrated** (2026 reference −10.84; p10–p90 −11.62…−9.55), LRA 6–8 LU, and **<= -1.0 dBTP** measured on the decoded MP4. The old **−14 LUFS** house target is an exception only if chosen and logged.
- Keep **D/M/E stems** (dialogue / music / effects) for remixes and QA.

## 6. Check

- Listen on phone speaker, earbuds and monitors.
- Read `audio/audio-map.png` and `audio/report.json` (per-line voice-over-music, cue pre/post-duck levels, arc).
- Confirm the motif resolves on the last image, silence is real (room tone fades, no digital black cut), cue onsets are 0 to +1 frame, and loudness is measured on the delivered MP4. For 2026 Zack format: no silence/dry pauses, tail fade 0.35–0.45 s, tail 0.55–0.65 s, last 150 ms ≤−50 dBFS, no end sting; human listen mandatory.

## 2026-12-25 update from reference study

Source: research/2026-12-24-reference-study (25 Dec 2026, 3 audit rounds pass). Build against `docs/09-zack-format-bible.md` and `research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md` §7; measurements in `06-zack-sound-music-sfx.md` (12 recent 2026 voiced clips + 4 2022, original-English Opus, no listening/stems). All reference figures are **delivered-track proxies** from mixed audio, not stems and not a certified loudness meter.

### Measured reference sound model (2026)
- **No beat grid confirmed:** onset-envelope autocorrelation peak at 50–200 BPM is only 0.064 (p10–p90 0.053–0.077); `beat_track` BPM values are speech-rhythm artefacts. Do not assume a tempo or write a beat-locked score for a clone; a free-time ambient pad/texture is the evidence-compatible choice.
- **Continuous wall-to-wall bed, never dry:** in 12 recent 2026 clips the quietest frames of long pauses sit at median **−30.8 dBFS** (p10–p90 −35.5…−27.4), **15.8 dB below speech RMS median** (13.0–21.7); 78/78 long gaps > −45 dBFS. The bed is low/mid weighted: floor spectral centroid ≈**2.2 kHz** vs speech ≈**3.65 kHz**; floor band medians bass −37.6, mid −36.3, high −45.9, sub-60 −46.6 dBFS. Shape the bed mostly 80–1500 Hz, gentle roll-off above 4–6 kHz, centroid ≈1.8–3.2 kHz, optional 40–55 Hz drone ≤−46 dBFS (not louder than speech sub-60). Use clean voice/stem levels only as a mix guide: pause floor target **−16 ±3 dB relative to speech** (hard corridor −13…−22), every long gap > −45 dBFS, ≥95% > speech−30 dB. Not room tone (final 150 ms of ref is −58 dBFS); never drop to silence in pauses.
- **No intro/logo sting:** speech and audio both start at **0.00 s** in all refs (lead 0.000 s; first 300 ms +0.17 dB vs speech). Any bed starts under the first word; no riser, logo sting or pre-roll.
- **Tail:** last word → end median **0.68 s** (0.45–0.98); level falls below −45 dBFS at ~0.325 s; last 150 ms median **−58.0 dBFS**; no melodic logo/stinger (one outlier rings a ~72 Hz tone ~1.1 s). House target: fade **0.35–0.45 s** (05 allows 0.35–0.50), total tail **0.55–0.65 s**, last 150 ms **≤−50 dBFS**, no end sting/CTA, no post-speech content louder than speech−12 dB after +0.25 s.
- **Turn accents / SFX:** **0 confirmed** discrete pause-centred SFX in 2026 mixed audio; low-frequency candidates 1.77/min (7/12 clips; mostly 0.12–0.17 s from a word edge, 71% at sentence-final/before a turn word), plausible upper bound ~1.8/min. **1 baseline low-frequency turn accent + optional second accent + optional soft sweep is a [proposal, not measured]** (2–3 cues / 44.9 s = 2.7–4.0/min is above the measured candidate mean; 0–1 clear cue/40 s is the evidence-conservative figure; mandatory audition decides). Accent 1 at first turn ~6.9 s: 48–65 Hz sine + low-passed noise thump, peak −5±2 dB rel speech, decay 0.35–0.5 s may ring into early next word. Accent 2 at But ~20.5 s: peak −4 dB rel speech, decay 0.5–0.7 s, starts 0.05–0.10 s before/under "But". Optional sweep at Then ~31.2 s: filtered-noise rise 200→1200 Hz over 0.5 s, floor −11 dB rel speech, no peak. No high-frequency whoosh (6–8 kHz collides with sibilants; if needed ≤2 kHz, 0.12–0.20 s, ≥14 dB below speech).
- **Loudness / dynamics:** measured reference delivered loudness **−10.84 LUFS** (p10–p90 −11.62…−9.55), LRA **7.09 LU** (6.42–8.32), sample peaks at 0.0 dBFS in most clips. Target master **−11 ±1 LUFS integrated**, LRA **6–8 LU**, **true peak ≤−1 dBTP** (do not copy 0 dBFS sample clipping). House **−14 LUFS** is an **exception if chosen**, logged as a house deviation; preserve bed/voice ratio and tail.
- **Old "19 LU under voice" claim is unverified:** it was never a LUFS or stem measurement. The measured figure is a **pause-floor RMS difference of 15.8 dB** below speech median (p10–p90 13.0–21.7; ~16 dB across all 16 clips with 2022), a **delivered-track proxy, not stems** and not LUFS. Do not cite "19 LU" as measured.
- **What is not measured:** music identity/instrumentation, major/minor key, chords, melody, mood, tempo (no key claim made), music level specifically *under words* (ducked/absent bed unknown), exact SFX count/sync, true peak on a certified meter, perceptual causality. State these as unverified; do not fake certainty.

### Superseded for 2026 Zack-format films
- "At least one quiet or silent passage" → wall-to-wall bed, never dry; quiet means lower bed only.
- "Music enters after the hook" / "opens on sound design alone" → bed under first word at 0.00 s, no intro sting.
- "Music −20 LUFS under voice, rising to −16 in no-voice beats, 2–3 s fade to true silence" → pause-floor bed ~15.8 dB below speech RMS (house −16±3 dB rel speech), no silent beat, short fade 0.35–0.45 s and tail 0.55–0.65 s, last 150 ms ≤−50 dBFS.
- "Deliver −14 LUFS ±0.3" → −11 ±1 LUFS reference target; −14 only as a logged house exception.
- "Beat-aligned edit / motif with rhythm" → free-time ambient score is the reference-compatible lane; any motif must not impose a beat grid the reference does not show.
