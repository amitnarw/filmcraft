# Craft review -- scene-01.mp4

**Status:** automated measurements and advisory flags only. Human eye/ear verdict is required; thresholds are starting values from the 2026-12-27 craft rulebook, not calibrated hard gates.

- video: `D:\amit\filmcraft\projects\washing-machine-escape\review\scene-01-escape-hook\scene-01.mp4`
- 540x960 @ 30 fps, 330 frames, 11.00 s; analysis at 320x568 px (phone-review width)

## Hook (frame 0 vs 2)

| lit | moving | readable | luma | flat | colour | motion | flags |
|---|---|---|---|---|---|---|---|
| True | True | True | 0.336 | 0.087 | 39.1 | 0.0084 | none |

## Loop seam

- first vs last frame mean luma diff: 0.18082
- median frame motion: 0.00860; p95: 0.02378
- within normal motion range (advisory): **False**

## Brightness outliers (local median window 2, threshold 0.08)

- dips: **0 / 330** frames; flashes: **0**

## Per-shot metrics

| shot | window | frames | luma | flat | colour | motion | flags |
|---|---|---:|---:|---:|---:|---:|---|
| 1A TR-06 Leading + AN-05 Worm's Eye (18mm) | 0.00-4.00 s | 120 | 0.308 | 0.103 | 37.1 | 0.0071 | none |
| 1B TR-01 Dolly In + rack focus hose to feet (35mm) | 4.00-11.00 s | 210 | 0.338 | 0.094 | 37.9 | 0.0115 | none |

## Audio onsets vs picture cues

- not run (no picture cue file supplied)

## Review packet

- `packet.png` (8 images, max 8): packet.png
- brief: A washing machine inches away from the wall, rocking and tugging its hoses.
- camera note: ShotComposer TR-06 leading reverse track at worm's-eye height, then TR-01 dolly-in; continuous push, 9:16, real sourced laundry room with Cycles-baked window sun and muntin shadows; v5 real CC0 room kit + topfrank2013 washer (CC-BY).
- frames: f0 @ 0.00s, f47 @ 1.57s, f94 @ 3.13s, f141 @ 4.70s, f188 @ 6.27s, f235 @ 7.83s, f282 @ 9.40s, f329 @ 10.97s

## Not measured here

- motion in real playback, audio character, hook readability in the viewer's eye; run `scripts/audio_qa.py` for loudness/head/tail/bed and listen before sign-off.

