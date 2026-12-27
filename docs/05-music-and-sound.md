# 05 — Music and sound

> **2026-12-25 reference-study update.** For a 35-45 s Short cloning the measured 2026 Zack D. Films format, the dated section at the end supersedes earlier mix targets where contradicted: master **-11 +/-1 LUFS** (house -14 LUFS is a labelled exception, not the clone target), a continuous low/mid bed from 0.00 s at **-16 +/-3 dB relative to speech** in pauses, no intro or logo sting, short tail (0.55 to 0.65 s), no shared beat grid or whoosh-per-cut, and SFX/accents marked `[proposal]` / unconfirmed. The film 001 rev 3 template and cinema-grade mix notes below remain valid as house craft where they do not conflict. Canonical summary: [`09-zack-format-bible.md`](09-zack-format-bible.md) §5; full spec: [`research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md`](../research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md) §7.

> **2026-12-26 owner verdict — Film 003 sound 2/10 (Film 004+ override).** Film 003's non-voice sound (98 synthesised cues, no samples/library, cues un-auditioned, levels set numerically per `power-bill-v4/audio/AUDIO-REPORT-V5.md`) was rejected by the owner as 2/10. The earlier house line “keep all shipped cues synthesised in numpy/scipy” is **suspended for Film 004 onward**. Default is licensed/recorded, premium-sounding assets: real music cue (Scott Buckley CC-BY / YouTube Audio Library / Pixabay / FMA), real ambience, recorded/licensed foley (Freesound, Sonniss, Kenney, Mixkit, self-recorded); check licences, credit, keep a licence ledger. Human audition ≥7/10 on phone speaker, earbuds and laptop is a blocking gate; LUFS/true-peak checks are necessary but not sufficient. Default master ≈ **−14 LUFS integrated / TP ≤ −1 dBTP** for Film 004, not −11 LUFS. No AI-generated audio; no un-auditioned oscillator/noise soundtrack. Research + source list: [`research/2026-12-26-film004-shortform/README.md`](../research/2026-12-26-film004-shortform/README.md) §6.

## What went wrong in v1
The score was a generic CC0 "scoring" cue from FreePD. It sounded like a placeholder because it was one: no arc, no swell, no resolution, thin mix. The SFX were game-pack hits (Kenney interface ticks, pixel impacts) that read as "mobile game", not cinema.

## The source: Scott Buckley (CC-BY 4.0)
Film-trailer-grade hybrid orchestral and ambient, free for commercial use with attribution. Library: https://www.scottbuckley.com.au/library/ (verified reachable 23 Dec 2026; direct MP3s live).

Candidates shortlisted for space/epic films:

| Track | Released | Mood | Listen | Direct MP3 |
|---|---|---|---|---|
| **Aphelion** (pick) | Apr 2026 | Slow and contemplative → epic emotional synth + orchestra. "Discovering your purpose in the depths of space" | https://youtu.be/6dcZm7UH0DM · https://soundcloud.com/scottbuckley/aphelion-cc-by | https://www.scottbuckley.com.au/library/wp-content/uploads/2026/04/Aphelion.mp3 (16.9 MB) |
| Titan | 2018 | Sombre cellos building to full orchestra, exploration | https://www.scottbuckley.com.au/library/titan/ | .../2018/06/sb_titan.mp3 (7.0 MB) |
| Age of Wonder | 2022 | Majestic orchestral discovery, big finale | https://www.scottbuckley.com.au/library/age-of-wonder | .../2022/03/AgeOfWonder.mp3 (14.0 MB) |
| Into The Unknown | 2022 | Driving hybrid brass and strings | https://www.scottbuckley.com.au/library/into-the-unknown | .../2022/06/IntoTheUnknown.mp3 (10.5 MB) |

**Attribution (required, put in the description and `publish.md`):**
`'Aphelion' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au`

**AI music generation is not available here.** The Vercel AI Gateway key in the repo returns 401 (tested 23 Dec 2026). Licensed human-made music is the standard.

## Music supervision method
1. Download 2–4 candidates, measure loudness/energy over time (RMS or spectral-flux curve per second with numpy) and listen to the candidate segments.
2. Choose the track whose **build and resolution** fit the film's arc. For Moon v2: quiet pulse under the catch, pulse continues under the reveal, build through the island chains and habitat, biggest lift on the 81-launch reveal, emotional swell on "the whole rocket made it home", resolve on "a place to stay".
3. Cut the edit on musical beats (find onsets or phrase boundaries, 0.5–2 s crossfades, never cut a sustained note hard).
4. Level (rev 3): set the score with **voice-over-ducked-music audible margin**, not an absolute LUFS target: every spoken line should keep **≥ 9.0 dB** voice RMS over the ducked music (film 001 rev 3: min +9.51 dB at L6; pooled +10.62 dB). On film 001 that meant music stem trim −10.0 dB and a 6.0 dB sidechain duck (+2.0 dB extra inside the lift window). Score may rise in no-voice beats (the "81 launches" plateau, quiet 0.7 dB lift region at 33.5–35.8 s) and in the closing epilogue, then fade to true silence.
5. Never let the track's original ending be cut off mid-note: fade over 1.5–3 s into silence with the final image. Rev 3 film 001: 4.23 s cos² fade, last 0.3 s −69.5 dBFS with the room-tone bed fading under it.

## Sound design: Film 001 rev 3 synthesis template (historical / Film 003 archive)

Rev 3 (film 001) is the studio template for that historical film: a **designed layer** where every cue has a physical story, a depth and a picture-locked time. numpy/scipy only — no samples, deterministic seeds, so every film's sound is original and license-clean, and a few cues become a recognisable channel signature. All cues sit −10 to −19 dB below processed speech RMS (the film-air bed at −38 dB); each shelf/IR is synthesised. **For Film 004+ this synthesis-first approach is suspended by the 26 Dec 2026 override at the top of this doc: use licensed/recorded music, ambience and foley, not an un-auditioned synth bed.**

- **Catch stack (the film's biggest moment, 2.70 s booster and 44.00 s ship)**: 8 layers, not one boom.
  1. sub boom: sine sweep 72→38 Hz (ship 66→33 Hz), exp decay 1.3–1.6 s, 48 ms noise thump, low reverb tail.
  2. **steel impact body**: 11 inharmonic modes 68–1963 Hz, per-mode decays 1.7→0.11 s, beating pairs, transient click, then convolved with a **synthetic open-air site IR** (2.9–3.5 s decay, 34 ms predelay, damped 3.1 kHz).
  3. clamp clank: 1.9/3.1 kHz partials with beating, 60–75 ms, small plate.
  4. hydraulic servo (hit + 0.05 s): chirp 760→1580 Hz, 2.6–9 kHz pressure hiss, end-stop tick, panned to the arms.
  5. **steel groan** (+ 0.20 s): stick-slip resonant noise falling 540→175 Hz with 14–30 Hz irregular slip pulses — the tower taking the load.
  6. **steam vent + grit** (+ 0.34 s): 2.4–9.5 kHz pressure hiss, 26 falling grit particles.
  7. the descent bed before the hit (26–88 Hz rumble + 90–480 Hz air + plume crackle, rising) and 0.16 s fade-out before the catch so there is a 0.25 s breath before 44.00.
- **Cut air**: every hard cut gets a 0.74 s band-swept whoosh peaking on the cut (−19.5 dB rel), alternating up/down and L→R/R→L, so cuts feel scored instead of abrupt.
- **Room tone / film air**: low pink 55–420 Hz + faint high air, slow breathing LFO, −38 dB rel; no cut lands on digital black; 1.2 s fade-out into the final fade.
- **Musical textures**: Moon-reveal sub bloom (56→40 Hz + A2/A3 fifth pad + 2.6 s dark plate); arc draw (draw-line air + node lock ticks + A-minor FM pings panning left→right); sunrise additive A2 pad (fifths/octaves, small detune, low-passed 2.8 kHz); **81 individual micro-bells** (one per light, A minor pentatonic oct 5–7, FM bell with inharmonic ratio, density u^0.72, stereo spread, light plate); reverse-air swell + low boom on the "81 launches" title (33.50 s); distant G3 date bell (inharmonic partials, 6 ms attack, 3.2 s hall).
- **Re-entry**: plasma roar (rumble 42–230 Hz + flame 230–1700 Hz, slow flutter) + **crackle** (band noise 0.85–3.8 kHz gated by sparse smoothed bursts, soft-clipped, rising density). Never use raw sparse impulses for crackle: they hit a 31 dB crest and read as a click, not a texture.
- **Wind v3**: three decorrelated pink layers (mid, side, low/high tilt) with a slow moving filter balance, slow pan drift and the original slow LFO swell.
- **Title stamp — the Contact Sheet sonic ident (52.90 s)**: a mechanical contact-sheet stamp/shutter = click pair (0 / 22 / 41 ms) + 100→54 Hz body + D-minor-ish plate ring (293.7/440/587.3/698.5/880/1174.7 Hz) + paper thud, into a 3.6 s hall. Reuse this exact function for the title hit of every film (parameters may scale, the gesture must not change).
- **Reverb architecture**: synthetic stereo convolution IRs only — open-air launch site, title/date hall, arc/bell plate, dark bloom plate. Wind, crackle and room tone stay dry. Every layer's wet/dry ratio encodes near/far.

## Master bus and targets

- **Bus (rev 3)**: gentle glue compression (`base_audio.compress`, −15 dB, 1.5:1, 25 ms / 250 ms, 10 dB knee) and light tanh tape saturation (k = 0.9) before loudness targeting; measure and log the RMS change (−0.76 dB on film 001).
- Integrated loudness **−14.0 LUFS** (±0.2), true peak **≤ −1.0 dBTP on the decoded MP4**; the WAV master stays at **≤ −1.6 dBTP** to leave room for AAC overshoot. LRA: the deliberate quiet-open → swell → title arc reads 8–12 LU (film 001 rev 3: 11.5); do not compress the arc to hit a 4–8 guide.
- 48 kHz stereo, 24-bit WAV (`public/mix.wav`), then AAC 320 kbps in the delivery mp4. True peak checked on the decoded final file with ffmpeg `loudnorm`, plus a 4× oversampled guard in the build.
- Verify the loudness on the **decoded audio of the final file**, not the WAV.
- Proof the mix visually: `audio/audio-map.png` (shots, music 0.5 s RMS + voice 1 s RMS, final-mix envelope, cue lanes) and `audio/report.json` (per-line voice-over-music, cue pre/post-duck levels, arc checks).

## Cinema-grade mix and score upgrades (24 Dec 2026)

Sources: `research/2026-12-24-cinema-grade/04-code-driven-score.md`, `05-sound-design-and-mix.md`; skills `film-scoring` and updated `film-finish`.

### Stems and buses

- Keep **D/M/E stems** (dialogue, music, effects) in `audio/stems/`; sum them into the master. Film 002's `build_audio.py` already writes 7 music stems + 11 SFX group stems.
- Move heavy compression and saturation **to the buses, not the master**. The master gets light glue and gentle saturation only; loudness targeting last.
- Keep **speech 300 Hz-3.4 kHz clear**. Keep bass **mono below ~100-120 Hz**; reserve deep sub for a few moments. Cap simultaneous layers (glue, not pile-up).

### Dialogue-aware ducking

- Voice **8-11 dB over the ducked bed**.
- Duck music/FX only **2-4 dB in 1-4 kHz during speech**, keyed from the voice stem. Never duck the whole spectrum or pump the bass. Film 001's `sidechain_duck(depth_db=4.5)` is legacy, not the new target.
- Plan one quiet or silent passage per film; no whoosh on every cut; music resolves on the last image; cue onsets 0 to +1 frame late, never early.

### Score

- Licensed Scott Buckley CC-BY track is still the fast, polished choice for one emotional bed. For an original theme, exact hit sync or stems, use `skills/film-scoring/SKILL.md`: cue sheet with hit points, one transforming 3-5 note motif, planned silence and code-driven rendering.
- Code-driven lanes that work: hybrid, electronic, ambient, tension, minimal-orchestral (`music21` + MIDI, `sfizz_render` + CC0 VSCO-2-CE / VCSL, numpy/scipy; optional Spitfire Discover). Full orchestral, choral and exposed lyrical writing is not realistic without live players; do not fake it.
- No generative music models, no paid APIs. Scott Buckley attribution stays in `publish.md` and file metadata.

### Space and foley

- Build 2-3 signature rooms/IRs (synthesised or licensed/self-recorded, e.g. OpenAIR) and reuse them as the studio's sonic palette; plan pre-laps and tails so ambience crosses cuts.
- **Film 004+ override (26 Dec 2026):** synthesised cues are **not** the house rule for new films. Use licensed/recorded music, ambience and foley; synthesis is legacy only (or a dated, auditioned owner waiver). Share the same preference for real licensed/recorded material over game packs. Organic foley (real recorded sounds) is the default where action/realism matters; keep every asset in the licence ledger.
- Optional tools: librosa, pyloudnorm, pedalboard, pyroomacoustics. Earshot is optional listening QA (venv at `projects/remotion/.tts/earshot/.venv`, not yet on the main path).

## Listening QA and voice performance (added 23 Dec 2026)

- **Voice performance (Film 004+ override, 26 Dec 2026):** use **one consistent human narrator** recorded/approved for the channel (written licence, no placeholder in final). VoxCPM2 is legacy for Film 001–003/placeholder work or a consented synthetic extension only after explicit owner approval; it is not the default for new films. The older VoxCPM2-only text below is the historical Film 001–003 policy. Performance notes and voice work: `docs/18-film004-shortform-playbook.md` §5, `skills/ordinary-mystery-short/SKILL.md`.
- **Dialogue post:** clean edit with breaths kept where they mean something, one continuous room tone under the film, `voice_chain()`, one narrator room. Never a cut to digital black.
- **Earshot (optional listening QA):** `skills/vendor/earshot` (MIT) with its env at `projects/remotion/.tts/earshot/.venv`. Its tools can describe, compare, A/B, timeline-sync, measure and critique audio, and generate code-synthesised SFX. Use it as a second opinion on cue placement and mix; human ears still decide. **Film 004+ override:** do not keep shipped cues synthesised by house rule; use licensed/recorded music/ambience/foley and the human audition gate (each stem/full mix ≥7/10 on phone/earbuds/laptop). Numeric checks do not replace listening.
- **Anti-slop sound rules:** no whoosh on every cut; music resolves on the last image; no default non-verbal tags in TTS; cue onsets within 0 to +1 frame of the timeline; loudness/true peak measured on decoded MP4. Full scorecard: `docs/08-research-and-visual-anti-slop.md`.

---

## 2026-12-25 reference-study update: measured 2026 sound targets

Sources: `research/2026-12-24-reference-study/` studies 06, 05 and audit round 3; summary in [`09-zack-format-bible.md`](09-zack-format-bible.md) §5. Measured on 12 recent 2026 narrated clips (original-English audio) plus 4 from 2022 unless tagged. Tags: `[measured]`, `[proposal]`, `[unverified]`.

### What the reference actually does `[measured]`

- **No intro or pre-roll:** speech and audio start at 0.000 s in all 16 clips; the first 300 ms is +0.17 dB vs speech median. No riser, no logo sting.
- **Wall-to-wall low/mid bed, never dry:** strict pause-floor median **-30.8 dBFS**, **15.8 dB below speech RMS** (p10 to p90 13.0 to 21.7); 78/78 long gaps have floor above -45 dBFS; floor spectral centroid about 2.2 kHz vs speech 3.65 kHz; floor bass/mid/high about -37.6 / -36.3 / -45.9 dBFS; sub-60 -46.6. Whole-gap RMS is only 5.5 dB below speech because ASR word edges leak; gate on the strict floor.
- **Delivered loudness:** **-10.84 LUFS** integrated (p10 to p90 -11.62 to -9.55), LRA **7.09 LU** (6.42 to 8.32), sample peaks 0.0 dBFS in most clips (uncertified numpy BS.1770-4).
- **Outro:** tail after last word median **0.68 s** (0.45 to 0.98); below -45 dBFS at 0.325 s median; last 150 ms **-58.0 dBFS**; no post-speech logo stinger in 11/12 (one exception has a ~72 Hz ring-out about 1.1 s).
- **No beat grid:** onset-envelope autocorrelation 0.064 (0.053 to 0.077); BPM outputs are speech-rhythm artefacts. Do not cut to an imagined reference beat.
- **SFX unconfirmed:** **0 confirmed pause-centred SFX**; low-frequency candidates 1.77/min (71% at sentence-final or before a turn word) sit near word edges and are consistent with decay/reverb; upper bound about 1.8/min if all are real. Do not claim a hit-packed or whoosh-per-cut soundtrack.

### What is superseded for this format

- **"Music about 19 LU below voice" is not measured** and must not be cited. The measured pause-floor RMS difference is 15.8 dB below speech (not LUFS, not a stem ratio).
- **-14 LUFS, LRA 8 to 12, 1.5 to 3 s fades, 0.5 to 2 s crossfades, beat-edited cues, whoosh on every hard cut and the film 001 rev 3 loudness arc are not the 2026 clone target.** They remain valid for longer film 001/002-style pieces, but for the measured-format Short use the targets below. House -14 LUFS can be kept only as a labelled exception.
- **"Voice 8-11 dB over the ducked bed"** was a film 001 house margin; reference 2026 pause floor is about -16 dB relative to speech and the under-word bed level is not measured. For this format use bed -17 dB relative to speech under words and -16 +/-3 dB in pauses; keep 2 to 4 dB speech-band (1 to 4 kHz) ducking only as mix hygiene. Do not claim the reference under-word level is measured.
- **No intro music swell, no logo stinger, no long resolving tail, no big "title stamp" for this format.** Reference ends on the final image with a short fade.

### Film 003 sound targets `[proposal; 06 §7, 05 §7]`

| Parameter | 2026 reference `[measured]` | Film 003 target `[proposal]` |
|---|---|---|
| Bed in pauses | -30.8 dBFS floor; 15.8 dB below speech (13.0 to 21.7); 78/78 above -45 dBFS | continuous low/mid pad from **0.00 s** at **-16 +/-3 dB relative to speech** in pauses; hard corridor **-13 to -22 dB**; never dry; 95% or more of long gaps above speech -30 dB |
| Bed spectrum | centroid about 2.2 kHz; low/mid weighted; no bright hiss | energy 80 to 1500 Hz, gentle roll-off above 4 to 6 kHz, centroid about 1.8 to 3.2 kHz; optional 40 to 55 Hz drone at about -46 dBFS floor |
| Loudness / peak | -10.84 LUFS; LRA 7.09; sample peak 0.0 | master **-11 +/-1 LUFS** integrated, LRA **6 to 8 LU**, true peak **-1 dBTP or lower** on decoded MP4 (WAV master -1.6 dBTP or lower); house -14 LUFS only as a labelled exception preserving bed/voice ratio, tail and dynamics |
| Intro | lead 0.000 s; first 300 ms +0.17 dB | speech + bed start at **0.00 s**; no riser/drone pre-roll/logo; first 300 ms within -2 to +2 dB of speech median |
| Tail | 0.68 s; below -45 dBFS at 0.325 s; last 150 ms -58 dBFS | last word about 44.3 s of 44.9; **tail 0.55 to 0.65 s**, fade 0.35 to 0.50 s, below -45 dBFS by 0.45 s or earlier, **last 150 ms -50 dBFS or lower**; no post-speech content louder than speech -12 dB after +0.25 s; no end sting or CTA |
| Turn accents | 0 confirmed SFX; LF candidates 1.77/min | **[proposal] 2 clear low-frequency accents + 1 optional soft sweep**: accent 1 at first turn So about 6.9 s (sine 48 to 65 Hz + LP noise thump, peak -5 +/-2 dB rel speech, decay 0.35 to 0.5 s may overlap the next word); accent 2 under/before But at the price jump about 20.5 s (start 0.05 to 0.10 s before "But", peak -4 dB, decay 0.5 to 0.7 s); optional LP sweep at Then/law about 31.2 s (200 to 1200 Hz over 0.5 s at floor -11 dB, no distinct peak); landing resolve about 37.5 s (pad opens +300 to 500 Hz, optional soft low swell -10 dB, no big hit). This is a house design above the measured candidate mean 1.77/min; the evidence-conservative figure is 0 to 1 clear cue per 40 s; mandatory audition decides. No beat grid, no high-frequency whoosh |
| Under words | level not measured `[unverified]` | bed about -17 dB relative to speech under words; gain automation from final voice timeline (40 ms attack / 80 ms release, no pumping); pause swells at the two turn beats |

**Still unknown `[unverified]`:** identity and source of the bed (music vs ambience vs SFX tails vs reverb), music level under words, exact SFX/whoosh count and sync, key/chords/melody/instruments/mood/tempo, true peak/limiting on a certified meter, perceptual effect. Human audition must confirm the bed does not mask numbers/names ("$28.92", "$337.83", "$29.4B", "PJM", "13 states") and that the accents read as punctuation, not advertising stingers. Write a separate sound note for any stronger claim. Implementation shortcut with licence-clean numpy patterns: see `research/2026-12-25-tool-review/T5-zack-history-short-skill.md` borrow list and [`06-tools-landscape-2026.md`](06-tools-landscape-2026.md).
