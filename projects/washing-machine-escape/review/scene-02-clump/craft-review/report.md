# Craft review -- scene-02.mp4

**Status:** automated measurements and advisory flags only. Human eye/ear verdict is required; thresholds are starting values from the 2026-12-27 craft rulebook, not calibrated hard gates.

- video: `D:\amit\filmcraft\projects\washing-machine-escape\review\scene-02-clump\scene-02.mp4`
- 540x960 @ 30 fps, 270 frames, 9.00 s; analysis at 320x568 px (phone-review width)

## Hook (frame 0 vs 2)

| lit | moving | readable | luma | flat | colour | motion | flags |
|---|---|---|---|---|---|---|---|
| True | True | True | 0.401 | 0.073 | 42.1 | 0.0195 | none |

## Loop seam

- first vs last frame mean luma diff: 0.16279
- median frame motion: 0.01434; p95: 0.02900
- within normal motion range (advisory): **False**

## Brightness outliers (local median window 2, threshold 0.08)

- dips: **0 / 270** frames; flashes: **0**

## Audio onsets vs picture cues

- not run (no picture cue file supplied)

## Review packet

- `packet.png` (8 images, max 8): packet.png
- brief: Inside the glass door, one heavy wet blanket has clumped against one side of the drum while the rest of the laundry tumbles around it.
- camera note: ShotComposer CM-03 frame-in-frame dolly onto the topfrank washer porthole, focus racks from glass to laundry; v5 real CC0 room + CC-BY cutaway washer + Cycles-baked window light + Blender Cloth bake inside the drum.
- frames: f0 @ 0.00s, f38 @ 1.27s, f77 @ 2.57s, f115 @ 3.83s, f154 @ 5.13s, f192 @ 6.40s, f231 @ 7.70s, f269 @ 8.97s

## Not measured here

- motion in real playback, audio character, hook readability in the viewer's eye; run `scripts/audio_qa.py` for loudness/head/tail/bed and listen before sign-off.

