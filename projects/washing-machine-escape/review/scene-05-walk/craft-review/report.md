# Craft review -- scene-05.mp4

**Status:** automated measurements and advisory flags only. Human eye/ear verdict is required; thresholds are starting values from the 2026-12-27 craft rulebook, not calibrated hard gates.

- video: `D:\amit\filmcraft\projects\washing-machine-escape\review\scene-05-walk\scene-05.mp4`
- 540x960 @ 30 fps, 210 frames, 7.00 s; analysis at 320x568 px (phone-review width)

## Hook (frame 0 vs 2)

| lit | moving | readable | luma | flat | colour | motion | flags |
|---|---|---|---|---|---|---|---|
| True | True | True | 0.238 | 0.084 | 33.1 | 0.0774 | none |

## Loop seam

- first vs last frame mean luma diff: 0.10910
- median frame motion: 0.01081; p95: 0.03230
- within normal motion range (advisory): **False**

## Brightness outliers (local median window 2, threshold 0.08)

- dips: **0 / 210** frames; flashes: **0**

## Audio onsets vs picture cues

- not run (no picture cue file supplied)

## Review packet

- `packet.png` (8 images, max 8): packet.png
- brief: walk (36-43 s): the washer creeps, the owner leans in
- camera note: shot 8 TR-03 truck + AN-05 low, roll settles -10 to 0
- frames: f0 @ 0.00s, f30 @ 1.00s, f60 @ 2.00s, f90 @ 3.00s, f119 @ 3.97s, f149 @ 4.97s, f179 @ 5.97s, f209 @ 6.97s

## Not measured here

- motion in real playback, audio character, hook readability in the viewer's eye; run `scripts/audio_qa.py` for loudness/head/tail/bed and listen before sign-off.

