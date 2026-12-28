---
name: music-supervisor
description: "Use when choosing, licensing, editing and crediting the score for Film 004+ or legacy films. Default: licensed/recorded music, ambience and foley, licence ledger, human audition ≥7/10, ≈−14 LUFS / TP≤−1 dBTP. Historical −11 LUFS/wall-to-wall synth bed only for Film 003/Zack-format archives."
---

# Music supervisor

> **Film 004+ override (26 Dec 2026) — this block wins.** For new films use `docs/18-film004-shortform-playbook.md` and `skills/ordinary-mystery-short/SKILL.md`. Default is a **licensed/recorded** cue (Scott Buckley CC-BY / YouTube Audio Library / Pixabay / FMA / human composer) plus **licensed/recorded ambience and foley**, logged in `templates/film004-shortform/sound-licence-ledger.csv`. Master **≈−14 LUFS integrated / TP ≤ −1 dBTP**. Human audition ≥7/10 on phone speaker, earbuds and laptop is a blocking gate. The old −11±1 LUFS, "never dry" wall-to-wall synth bed, and bed-centroid rules below are **historical for Film 003/Zack-format archives only** and do not apply to Film 004+.
>
> **27 Dec 2026 music pack + sound-craft/audio-master defaults (docs/20, docs/21):** before scenes, prepare the Music Selection Pack (`audio/music-candidates/`) with 3–5 licensed candidates, candidate licence ledger, exact source timestamps, level-matched 25–35 s demos and recommendation; owner records the choice in `OWNER-CHOICE.md` before lock. After the mix, fill `audio/review/cues.json` and run `scripts/sound_craft.py --json audio/review/sound_craft.json`. Final delivery runs through `scripts/finish.py` (audio master gate by default) and must save `audio/review/audio_master.json` with `applied: true` (decoded −14 LUFS ±1, TP ≤−1 dBTP). `scripts/new_film.py` scaffolds the music pack; `validate_film004.py --project` checks it plus both reports.

Use this for a licensed cue; for an original theme, exact hit sync or stems, use `skills/film-scoring/SKILL.md` (Film 004+: only as an explicit exception with real samples/recorded sources).

1. **Shortlist 2-4 tracks** by mood + arc, from Scott Buckley's CC-BY 4.0 library (https://www.scottbuckley.com.au/library/). Verify the MP3 URL returns 200 before promising it. Record the listen links for the owner (YouTube / SoundCloud / Spotify).
2. **Download** to `<project>/public/music/` and note the exact title, composer, license, source URL.
3. **Analyse the energy arc**: per-second RMS of the track (numpy) → find quiet intro, builds, peak, resolution. Pick the section whose shape matches the beat sheet:
   - catch: low pulse
   - reveal: space / breath
   - idea + proof: steady build
   - scale: lift
   - payoff: emotional peak
   - landing: resolve and fade
4. **Edit**: assemble the film-length cue from 2–4 sections. Cut at phrase boundaries (not a forced beat grid); equal-power crossfades 0.6–1.5 s; for 2026 Zack-format films start the bed at 0.00 s under the first word with no intro sting, and end with a short **0.35–0.45 s fade** inside a **0.55–0.65 s** tail (last 150 ms ≤−50 dBFS), not a 2–3 s fade.
5. **Mix (Film 004+ default)**: keep the voice clearly on top; music/ambience around −16 to −20 dB under speech where continuous; duck only the speech band 2–4 dB in 1–4 kHz during speech; voice 8–11 dB over the ducked bed. Let the cue resolve on the last image and let ambience/music cross the loop seam. Default master **≈−14 LUFS integrated, TP ≤ −1 dBTP** on the decoded MP4; keep D/M/E stems. For a **historical Film 003/Zack-format** film only: continuous wall-to-wall low/mid bed from 0.00 s, never dry, master −11 ±1 LUFS, bed centroid ≈1.8–3.2 kHz, LRA 6–8 LU. Those historical numbers are not targets for new films.
6. **Credit**: put the exact attribution string in `publish.md` ("'Title' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au") and also in the file metadata comment.
7. **Audition gate**: export an audition clip (voice + music, 30-45 s around the payoff) for the owner when the track is chosen by ear.

No AI music generation (gateway key is dead: 401). No placeholder cues in the final cut; CC0 instrument libraries (VSCO-2-CE, VCSL) are instruments for an original cue, not stand-in music. See `skills/film-scoring/SKILL.md` for the code-driven score lane.

## 2026-12-25 update from reference study (measured reference sound model)

Source: research/2026-12-24-reference-study (25 Dec 2026, 3 audit rounds pass). Measured in `06-zack-sound-music-sfx.md`; build summary `docs/09-zack-format-bible.md` and `research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md` §7 (delivered-track proxies from 12 recent 2026 voiced clips + 4 2022; no listening/stems, not a certified meter).

- **No beat grid confirmed:** onset-envelope autocorrelation peak ~0.064 (50–200 BPM); BPM tracker values are speech artefacts. Do not pick or cut a 2026 Zack-format bed to a beat grid; use free-time ambient/low-mid texture. Music major/minor key, chords, melody, instrumentation and mood are **not measured** — make no key claim; modal/open-fifth pad is a house choice, not a reference fact.
- **Continuous wall-to-wall pad:** pause floor median **−30.8 dBFS**, **15.8 dB below speech RMS** (p10–p90 13.0–21.7); 78/78 long gaps >−45 dBFS; floor spectral centroid ≈**2.2 kHz** vs speech 3.65 kHz; floor bass/mid/high/sub-60 medians −37.6/−36.3/−45.9/−46.6 dBFS. Bed is low/mid weighted (energy mostly 80–1500 Hz, gentle roll-off above 4–6 kHz; house centroid ≈1.8–3.2 kHz; optional 40–55 Hz drone ~−46 dBFS, not louder). **Never dry, no silent passage.** House pause-floor target −16±3 dB rel speech, hard corridor −13…−22; every long gap >−45 dBFS, ≥95% > speech−30 dB.
- **No intro/logo sting:** speech and audio start at **0.00 s** (all refs lead 0.000 s; first 300 ms +0.17 dB vs speech). No pre-roll, riser, logo sting or bed-only intro.
- **Tail:** ref tail after last word median **0.68 s** (0.45–0.98), <−45 dBFS by 0.325 s, last 150 ms **−58 dBFS**; no logo chime/CTA. House: fade **0.35–0.45 s**, total tail **0.55–0.65 s**, last 150 ms **≤−50 dBFS**; no post-speech content > speech−12 dB after +0.25 s.
- **Two LF accents optional [proposal, not measured]:** 0 confirmed discrete pause SFX in the reference; low-frequency candidates 1.77/min (upper bound ~1.8/min). Plan at most a baseline low-frequency turn accent + optional second accent + optional soft low sweep at turns/landing (each 48–65 Hz body + LP noise, peak −5 to −4 dB rel speech, decay 0.35–0.7 s, may ring into next word under voice); 0–1 clear cue/40 s is the evidence-conservative figure; audition decides. No high-frequency whoosh/sizzle under sibilants (collides with 6–8 kHz; any whoosh ≤2 kHz, 0.12–0.20 s, ≥14 dB below speech). SFX count/sync remains unverified.
- **Loudness targets:** master **−11 ±1 LUFS integrated** (ref −10.84; p10–p90 −11.62…−9.55), LRA **6–8 LU**, true peak **≤−1 dBTP** on decoded MP4. House **−14 LUFS** is an **exception if chosen**, logged as a house deviation; preserve bed/voice ratio and tail.
- **Old "19 LU under voice" is unverified** — not a measured LUFS/stem number. Revised: **~16 dB (15.8 dB) pause-floor RMS below speech median**, a delivered-track proxy, not stems; under-word music level is unknown.
- **Audition/listen gate:** mandatory human listen on phone speaker, earbuds, monitors: bed must not mask "$28.92", "$337.83", "$29.4B", "PJM", "13 states"; accents read as punctuation, not stingers; tail lands cleanly. Spec checks alone cannot clear.
