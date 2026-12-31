# Craft review -- scene-06.mp4

**Status:** automated measurements and advisory flags only. Human eye/ear verdict is required; thresholds are starting values from the 2026-12-27 craft rulebook, not calibrated hard gates.

- video: `D:\amit\filmcraft\projects\washing-machine-escape\review\scene-06-reveal-loop\scene-06.mp4`
- 540x960 @ 30 fps, 270 frames, 9.00 s; analysis at 320x568 px (phone-review width)

## Hook (frame 0 vs 2)

| lit | moving | readable | luma | flat | colour | motion | flags |
|---|---|---|---|---|---|---|---|
| True | True | True | 0.265 | 0.129 | 35.0 | 0.0884 | none |

## Loop seam

- first vs last frame mean luma diff: 0.17318
- median frame motion: 0.01009; p95: 0.05321
- within normal motion range (advisory): **False**

## Brightness outliers (local median window 2, threshold 0.08)

- dips: **0 / 270** frames; flashes: **0**

## Audio onsets vs picture cues

- not run (no picture cue file supplied)

## Review packet

- `packet.png` (8 images, max 8): packet.png
- brief: Why Your Washing Machine Tries To Escape - Scene 06 reveal-loop (43-52 s): washers creep across the floor when the load clumps unevenly; the fix is distributing the load, not the machine.
- camera note: shots 9-11: SC-06 OTS 43-47, TR-04 pedestal up 47-51, RG-03 settle to Scene 1 loop
- frames: f0 @ 0.00s, f38 @ 1.27s, f77 @ 2.57s, f115 @ 3.83s, f154 @ 5.13s, f192 @ 6.40s, f231 @ 7.70s, f269 @ 8.97s

## Not measured here

- motion in real playback, audio character, hook readability in the viewer's eye; run `scripts/audio_qa.py` for loudness/head/tail/bed and listen before sign-off.

