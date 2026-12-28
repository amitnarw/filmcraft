---
name: film-finish
description: "Use when taking a clean 3D render through the Filmcraft finishing pass and audio post to a measured master. Film 004+: licensed/recorded sound, human narrator, human audition, ≈−14 LUFS / TP≤−1 dBTP (docs/18). Historical −11±1 LUFS only for Film 003/Zack-clone archives."
---

# Film finish

> **Film 004+ override (26 Dec 2026) — this block wins.** For every new film, use `docs/18-film004-shortform-playbook.md` and `skills/ordinary-mystery-short/SKILL.md`. Use a **human narrator** (no TTS placeholder in final). Use **licensed/recorded music, ambience and foley**, not synth-only cues; fill `templates/film004-shortform/sound-licence-ledger.csv`. Human audition each stem + full mix **≥7/10** on phone speaker, earbuds and laptop is a blocking gate; numeric checks do not clear a film. Default decoded master **≈−14 LUFS integrated / TP ≤ −1 dBTP**; the older −11±1 LUFS, "never dry" wall-to-wall synth bed, and "synthesised cues only" rules below are **historical for Film 001–003 archives only** and do not apply to Film 004+.
>
> **27 Dec 2026 craft/audio gate default (docs/21):** on new-standard films `scripts/finish.py --audio ...` now runs `scripts/audio_master.py` **by default** (bounded temp AAC candidates; delivery replaced only when decoded ≈−14 LUFS ±1 and TP ≤−1 dBTP). Save the result to `audio/review/audio_master.json` (the `audioMaster` block of `--report` or `audio_master.py --json`). The legacy direct-AAC path is `--no-audio-master` / `--legacy-audio` for archives only. Before finish, run `python scripts/sound_craft.py --cues audio/review/cues.json --json audio/review/sound_craft.json` (onset 0..+1 frame late, repeated takes rotate, hit 3–6 dB over bed; advisory). Preflight with `--project` checks both reports.

## Picture — `scripts/finish.py`
1. Render the clean film 1080×1920 at 30 fps (H.264, ~14–20 Mbps). Keep it as `out/raw/clean.mp4`.
2. Extract 3–5 stills: one with bright engine/sun, one dark space frame, one with titles, one with captions, one of Earth.
3. A/B each still:
   `python scripts/finish.py --ab qa/clean_s1.png qa/g1.png --preset presets/look-lunar-ink.json --split`
4. Tune with `--set section.key=value`:
   - muddy → lower `halation.strength`; too clean → raise `grain.strength`; clipped highlights → lower `halation.strength` / raise `glow.threshold`; crushed blacks → raise `curve.toe`.
   - Text must stay crisp: if captions soften, lower `glow.strength`.
5. Save tuned values into a project preset under `presets/` and run the pipe (audio master gate runs by default for new films — legacy archives only add `--no-audio-master`):
   ```
   python scripts/finish.py --in out/raw/clean.mp4 --audio public/mix.wav --out out/<film>-2k.mp4 \
     --scale 1440:2560 --preset presets/look-lunar-ink.json --prores out/<film>-master.mov \
     --report audio/review/finish-report.json
   ```
   Save the master result as `audio/review/audio_master.json`; it must report `applied: true` (decoded ≈−14 LUFS ±1, TP ≤−1 dBTP).
6. Verify: ffprobe format, loudness of the final file's audio, contact sheet from the final file. Also run `scripts/craft_review.py` on the finished film if not already done at scene/full-film review, and include the craft review + master + sound-craft reports in `validate_film004.py --project`.

## Audio — `scripts/base_audio.py`
**Film 004+:** one consistent **human narrator** with written consent/licence; no VoxCPM2/TTS in a final new film. (Historical Film 001–003: VoxCPM2 was the voice engine.) Keep D/M/E stems (dialogue / music / effects) in `audio/stems/`. See `docs/18-film004-shortform-playbook.md` §6, `skills/ordinary-mystery-short/SKILL.md`, `skills/film-scoring/SKILL.md` and `docs/05-music-and-sound.md`.

1. Voice: `voice_chain()` on the assembled voice stem (or consistently per line), place at timeline times. One room tone under the whole film; breaths kept where they mean something; never a cut to digital black.
2. Music/bed: edit the licensed/recorded track or render the original score to length; cue-sheet hit points land 0 to +1 frame late, never early. Pre-laps and reverb tails cross cuts; music resolves on the last image. For Film 004+ follow `docs/18`: music/ambience can breathe and may resolve over the loop seam; the old 2026 Zack-format "wall-to-wall, never dry" rule is historical for Film 003 only.
3. Cues: **Film 004+ default is recorded/licensed foley + real ambience** (licence ledger required), not numpy/scipy-only synthesis. Cap simultaneous layers; reserve deep sub for a few moments. Historical Film 001–003: synthesised cues only.
4. Duck: only the speech band: 2–4 dB in 1–4 kHz during speech, keyed from the voice stem. Voice 8–11 dB over the ducked bed. Never duck the whole spectrum or pump the bass. (Film 001's `sidechain_duck(depth_db=4.5)` is legacy, not the target.)
5. Master: glue compression and gentle saturation on buses, not on the sum. **Film 004+ default:** `master(..., target_lufs=-14.0, ceiling_db=-1.0)`; decoded true peak ≤ −1 dBTP. Historical 2026 Zack/Film 003: `master(..., target_lufs=-11.0, ceiling_db=-1.6)`. Write `public/mix.wav` 48 kHz PCM24, and write `audio/report.json` + `audio/audio-map.png`.
6. Measure the **decoded audio of the final mp4** with `loudnorm`: **Film 004+ ≈−14 LUFS integrated (±1), true peak ≤ −1 dBTP**. Check speech clarity (300 Hz–3.4 kHz), gaps/ambience, loop seam and tail. Historical Film 003 target was −11.0 ±1.0 LUFS. Audition on phone speaker, earbuds and laptop.
7. Listen on phone speaker, earbuds and monitors. QA always on the decoded MP4, never only the WAV. Spec checks do not clear a film: the human watching/listening gate (and Film 004+ sound audition ≥7/10 each) is mandatory before final/publish.

## 2026-12-25 update from reference study (audio master / finish) — HISTORICAL for Film 003/Zack-format only; superseded by Film 004+ override above

Source: research/2026-12-24-reference-study (25 Dec 2026, 3 audit rounds pass). Reference targets from `06-zack-sound-music-sfx.md` and `05-synthesis-film003-rebuild-spec.md` §7; build summary in `docs/09-zack-format-bible.md`. All reference sound figures are delivered-track proxies (voice + bed), not stems and not a certified meter.

- **Loudness:** target **−11 ±1 LUFS integrated** (measured reference −10.84; p10–p90 −11.62…−9.55), LRA **6–8 LU**, **true peak ≤ −1 dBTP** on the decoded final MP4. The earlier −14.0 LUFS house target is an **exception if chosen**, not the 2026 clone target; log it as a house deviation and preserve bed/voice ratio and tail.
- **Bed:** continuous **wall-to-wall low/mid bed** from 0.00 s, **never dry**. Reference pause floor is **15.8 dB below speech RMS** (median −30.8 dBFS; p10–p90 −35.5…−27.4; 78/78 long gaps > −45 dBFS). House target: **−16 ±3 dB relative to speech** in pauses (hard corridor −13…−22 dB), every long gap > −45 dBFS, ≥95% > speech−30 dB. Bed spectral centroid ≈1.8–3.2 kHz (ref 2.2 vs speech 3.65); energy mostly 80–1500 Hz, gentle roll-off above 4–6 kHz; optional 40–55 Hz drone at ~−46 dBFS, not louder. No beat-grid assumption; music identity/key not measured. Keep D/M/E stems; whole-gap RMS is not a gate (ASR edges leak ~5.5 dB).
- **No intro/logo sting:** speech and bed start at **0.00 s** (ref lead 0.000 s; first 300 ms +0.17 dB vs speech, within −2…+2 dB of speech median). No pre-roll riser, logo sting or bed-only intro.
- **Tail:** reference tail after last word median **0.68 s** (0.45–0.98), below −45 dBFS by 0.325 s, last 150 ms **−58 dBFS**. House/05 target: last word ~44.3 s of 44.9 s; **fade 0.35–0.45 s** (05 allows 0.35–0.50), total tail **0.55–0.65 s**, last 150 ms **≤ −50 dBFS**; no post-speech content louder than speech−12 dB after +0.25 s; no end sting/chime/CTA.
- **Accents / SFX:** 0 confirmed pause-centred discrete SFX in the 2026 reference; low-frequency candidates ~1.77/min (upper bound ≈1.8/min). **1 baseline low-frequency turn accent + optional second accent + optional soft low sweep is a [proposal, not measured]**; 0–1 clear cue per 40 s is the evidence-conservative figure. Onset at turn/landing, low-frequency (48–65 Hz body + LP noise, decay 0.35–0.7 s, may ring into next word under voice), peak −5±2 dB rel speech for accent 1 / −4 dB for optional accent 2; optional sweep LP 200→1200 Hz at −11 dB rel speech, no peak. No high-frequency whoosh/sizzle in 6–8 kHz (collides with sibilants); any whoosh ≤2 kHz, 0.12–0.20 s, ≥14 dB below speech. Audition decides; SFX identity/sync remains unverified.
- **Old "19 LU under voice" claim is unverified** — it is not a LUFS/stem measurement. Cite the **15.8 dB (~16 dB) pause-floor RMS difference** as delivered-track proxy only; under-word music level and true stems are unmeasured.
- **Caption typography / finish verification:** captions are rendered in the picture finish and **must be verified on actual 1080p frames**, not assumed from spec. Targets: fill 2.2–2.8% H, envelope 2.9–3.2% H, block centre 77.5–78.4% H, white fill + near-black outline + soft shadow, one line, no box/highlight, width ~42–55%; check at 100% and 360-px phone width. Reference caption geometry was measured at 480×854; exact font/stroke/shadow/width at 1080p is unverified until inspected. No caption fade; direct swaps; last caption clears 0.30–0.45 s before end or holds (house choice).
- **Delivery resolution:** **1080p native delivery is valid** (1080×1920 30 fps) — reference masters are 1080p; 1440×2560 2K ProRes is optional house policy, not a clone requirement. H.264 High yuv420p bt709, AAC 48 kHz stereo, faststart; D/M/E stems and report retained.
- **Remotion advisory check (note only):** before any rebuild render, run a dependency/advisory check on the installed Remotion/`@remotion/cli` (the 25 Dec tool review noted advisories reported against `@remotion/cli` ≤4.0.550 while the workspace declares `^4.0.536`). Record the result for the owner. Do **not** change dependencies as part of finish/rebuild work and do not adopt another renderer; this is an advisory note only.
- **Human gate:** audio/visual finish is cleared only after a human watches and listens to the decoded delivery on phone speaker, earbuds and monitors; confirm bed does not mask "$28.92", "$337.83", "$29.4B", "PJM", "13 states", accents read as punctuation, and the tail lands cleanly.

## Done when
- finished mp4 is 1440×2560 (or the chosen native resolution — 1080p native delivery is valid for 2026 Zack-format films), H.264 High yuv420p bt709, AAC 48 kHz stereo, faststart;
- ProRes 422 HQ master exists (or the project preset says native 1080p, no 2K);
- D/M/E stems exist and audio is measured on the delivered file (2026 reference target −11±1 LUFS, true peak ≤−1 dBTP, LRA 6–8; house −14 only by logged exception), with bed never dry, speech at 0.00 s, tail/last 150 ms checked;
- caption typography verified on rendered 1080p frames (not assumed), and the human watching/listening gate signed;
- contact sheet from the delivered file has been looked at.
