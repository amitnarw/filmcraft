---
name: film-finish
description: Take a clean 3D render through the Filmcraft finishing pass (halation, glow, print curve, grade, lens, grain, 2K + ProRes) and the audio post chain to a measured -14 LUFS master.
---

# Film finish

## Picture — `scripts/finish.py`
1. Render the clean film 1080×1920 at 30 fps (H.264, ~14–20 Mbps). Keep it as `out/raw/clean.mp4`.
2. Extract 3–5 stills: one with bright engine/sun, one dark space frame, one with titles, one with captions, one of Earth.
3. A/B each still:
   `python scripts/finish.py --ab qa/clean_s1.png qa/g1.png --preset presets/look-lunar-ink.json --split`
4. Tune with `--set section.key=value`:
   - muddy → lower `halation.strength`; too clean → raise `grain.strength`; clipped highlights → lower `halation.strength` / raise `glow.threshold`; crushed blacks → raise `curve.toe`.
   - Text must stay crisp: if captions soften, lower `glow.strength`.
5. Save tuned values into a project preset under `presets/` and run the pipe:
   ```
   python scripts/finish.py --in out/raw/clean.mp4 --audio public/mix.wav --out out/<film>-2k.mp4 \
     --scale 1440:2560 --preset presets/look-lunar-ink.json --prores out/<film>-master.mov
   ```
6. Verify: ffprobe format, loudness of the final file's audio, contact sheet from the final file.

## Audio — `scripts/base_audio.py`
1. Voice: `voice_chain()` on each line wav (or the assembled voice stem), place at timeline times in the 0.4–0.7 s gaps.
2. Music: edit the licensed track to length on beats (equal-power crossfades 0.5–2 s, fade tail 2–3 s).
3. Cues: synthesised only (sub boom, risers, wind bed, clanks, shimmer). Each −12 to −18 dB under voice.
4. Duck: `sidechain_duck(music, voice, sr, depth_db=4.5)` (4–5 dB, never more).
5. Master: `master(mix, sr, ffmpeg, target_lufs=-14.0, ceiling_db=-1.2)`; write `public/mix.wav` 48 kHz PCM24 and `audio/report.json`.
6. Measure the **decoded audio of the final mp4** with `loudnorm`; must be −14.0 ± 0.3 LUFS and ≤ −1.0 dBTP.

## Done when
- finished mp4 is 1440×2560 (or chosen 2K), H.264 High yuv420p bt709, AAC 48 kHz stereo, faststart;
- ProRes 422 HQ master exists;
- audio measured on the delivered file;
- contact sheet from the delivered file has been looked at.
