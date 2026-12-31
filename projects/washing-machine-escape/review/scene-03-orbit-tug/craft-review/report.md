# Craft review -- scene-03.mp4

**Status:** automated measurements and advisory flags only. Human eye/ear verdict is required; thresholds are starting values from the 2026-12-27 craft rulebook, not calibrated hard gates.

- video: `D:\amit\filmcraft\projects\washing-machine-escape\review\scene-03-orbit-tug\scene-03.mp4`
- 540x960 @ 30 fps, 240 frames, 8.00 s; analysis at 320x568 px (phone-review width)

## Hook (frame 0 vs 2)

| lit | moving | readable | luma | flat | colour | motion | flags |
|---|---|---|---|---|---|---|---|
| True | True | True | 0.439 | 0.041 | 42.2 | 0.1216 | none |

## Loop seam

- first vs last frame mean luma diff: 0.21363
- median frame motion: 0.00995; p95: 0.07205
- within normal motion range (advisory): **False**

## Brightness outliers (local median window 2, threshold 0.08)

- dips: **0 / 240** frames; flashes: **0**

## Audio onsets vs picture cues

- not run (no picture cue file supplied)

## Review packet

- `packet.png` (8 images, max 8): packet.png
- brief: As the speed builds, the lopsided lump becomes a rotating off-centre weight, tugging the drum and the tub hanging around it off-centre with every turn.
- camera note: Shot 4 TR-07 parallax truck across the cutaway washer (20-24 s) then shot 5 AN-04 high-angle cheat (24-28 s); v5 real CC0 room + CC-BY cutaway washer + Cycles-baked light + Blender Cloth bake in the drum.
- frames: f0 @ 0.00s, f34 @ 1.13s, f68 @ 2.27s, f102 @ 3.40s, f137 @ 4.57s, f171 @ 5.70s, f205 @ 6.83s, f239 @ 7.97s

## Not measured here

- motion in real playback, audio character, hook readability in the viewer's eye; run `scripts/audio_qa.py` for loudness/head/tail/bed and listen before sign-off.

