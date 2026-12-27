# Craft review -- airplane-window-002-preview-1080x1920.mp4

**Status:** automated measurements and advisory flags only. Human eye/ear verdict is required; thresholds are starting values from the 2026-12-27 craft rulebook, not calibrated hard gates.

- video: `C:\Users\Narwal\Desktop\projects\remotion\airplane-window-002\out\airplane-window-002-preview-1080x1920.mp4`
- 1080x1920 @ 30 fps, 1590 frames, 53.00 s; analysis at 320x568 px (phone-review width)

## Hook (frame 0 vs 2)

| lit | moving | readable | luma | flat | colour | motion | flags |
|---|---|---|---|---|---|---|---|
| True | True | True | 0.431 | 0.054 | 72.8 | 0.0084 | none |

## Loop seam

- first vs last frame mean luma diff: 0.00699
- median frame motion: 0.01109; p95: 0.02944
- within normal motion range (advisory): **True**

## Brightness outliers (local median window 2, threshold 0.08)

- dips: **0 / 1590** frames; flashes: **3**
- flashes: f326 (10.87s, +0.081), f1558 (51.93s, +0.147), f1559 (51.97s, +0.084)

## Per-shot metrics

| shot | window | frames | luma | flat | colour | motion | flags |
|---|---|---:|---:|---:|---:|---:|---|
| Window oddity / hook | 0.00-11.00 s | 330 | 0.425 | 0.048 | 84.2 | 0.0123 | none |
| Three panes cutaway | 11.00-18.10 s | 213 | 0.125 | 0.122 | 44.3 | 0.0194 | none |
| Imagine no hole / sealed-gap load problem | 18.10-39.90 s | 654 | 0.219 | 0.075 | 40.5 | 0.0125 | none |
| Breather-hole reveal / load transfer | 39.90-46.67 s | 203 | 0.354 | 0.055 | 43.5 | 0.0111 | none |
| Middle pane idle / outer fails / loop home | 46.67-53.00 s | 190 | 0.311 | 0.067 | 51.2 | 0.0165 | none |

## Audio onsets vs picture cues

- not run (no picture cue file supplied)

## Review packet

- `packet.png` (8 images, max 8): packet.png
- brief: Film 002 preview: five-stage window explanation; clean voice-less picture-lock preview
- camera note: Five animated stages, continuous camera moves (see timeline stages)
- frames: f0 @ 0.00s, f227 @ 7.57s, f454 @ 15.13s, f681 @ 22.70s, f908 @ 30.27s, f1135 @ 37.83s, f1362 @ 45.40s, f1589 @ 52.97s

## Not measured here

- motion in real playback, audio character, hook readability in the viewer's eye; run `scripts/audio_qa.py` for loudness/head/tail/bed and listen before sign-off.

