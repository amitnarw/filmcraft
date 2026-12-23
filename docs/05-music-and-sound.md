# 05 — Music and sound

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

## Sound design: synthesize, don't borrow game packs

Rev 3 (film 001) is the studio template: a **designed layer** where every cue has a physical story, a depth and a picture-locked time. numpy/scipy only — no samples, deterministic seeds, so every film's sound is original and license-clean, and a few cues become a recognisable channel signature. All cues sit −10 to −19 dB below processed speech RMS (the film-air bed at −38 dB); each shelf/IR is synthesised.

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
- Integrated loudness **−14.0 LUFS** (±0.2), true peak **≤ −1.0 dBTP**. LRA: the deliberate quiet-open → swell → title arc reads 8–12 LU (film 001 rev 3: 11.5); do not compress the arc to hit a 4–8 guide.
- 48 kHz stereo, 24-bit WAV (`public/mix.wav`), then AAC 320 kbps in the delivery mp4. True peak checked on the decoded final file with ffmpeg `loudnorm`, plus a 4× oversampled guard in the build.
- Verify the loudness on the **decoded audio of the final file**, not the WAV.
- Proof the mix visually: `audio/audio-map.png` (shots, music 0.5 s RMS + voice 1 s RMS, final-mix envelope, cue lanes) and `audio/report.json` (per-line voice-over-music, cue pre/post-duck levels, arc checks).

## Listening QA and voice performance (added 23 Dec 2026)

- **Voice performance:** VoxCPM2 controllable style tags, per-line `delivery` notes and 2-3 takes for key lines are specified in `skills/voice-performance/SKILL.md` and `docs/02-human-voice-style-guide.md`. Voice emotion is written in the words first, then nudged with the tag.
- **Earshot (optional listening QA):** `skills/vendor/earshot` (MIT) with its env at `projects/remotion/.tts/earshot/.venv`. Its tools can describe, compare, A/B, timeline-sync, measure and critique audio, and generate code-synthesised SFX. Use it as a second opinion on cue placement and mix; human ears still decide. Keep all shipped cues synthesised in numpy/scipy (house rule).
- **Anti-slop sound rules:** no whoosh on every cut; music resolves on the last image; no default non-verbal tags in TTS; cue onsets within 0 to +1 frame of the timeline; loudness/true peak measured on decoded MP4. Full scorecard: `docs/08-research-and-visual-anti-slop.md`.
