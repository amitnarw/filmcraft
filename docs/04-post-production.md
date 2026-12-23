# 04 — Post-production: the high-budget finish

Two passes turn a clean render into a film print: **picture finish** (`scripts/finish.py`) and **audio post** (`scripts/base_audio.py` + each project's `audio/build-mix.py`).

Rev 3 (23 Dec 2026, film 001) upgraded both: shutter **motion blur** happens at render (`moon-film/src/components/Canvas3D.tsx`), the picture finish now runs at **native 2K** and adds a **Pro-Mist optical diffusion** stage and the **in-film watermark**, and the audio post gained a **film sound-design layer**, a quieter score and a glue/tape master bus.

## Motion blur (render stage, before the finish)

- `Canvas3D.tsx` averages `MOTION_BLUR.samples` (6) sub-frames spread across a centred open shutter: `t ± 0.5 × MOTION_BLUR.shutter / FPS`, with `shutter = 0.5` = 180°. Set `MOTION_BLUR` in `src/theme.ts`.
- Scenes are pure functions of `t`, so sub-frames are rendered into an offscreen WebGL canvas, read back with `gl.readPixels`, accumulated in **premultiplied integer math** (`Σ rgb·a`, `Σ a`) and written to the visible 2D canvas as a straight-alpha `ImageData`.
- **Do not accumulate with 2D canvas `globalCompositeOperation = "lighter"` and `globalAlpha = 1/N`:** at 8 bits each sub-frame rounds to 1/6 steps, the result is biased about +0.7 LSB brighter and dark sky gradients band into visible contours. Integer accumulation is exact and unbiased.
- The DOM layers (titles, captions, annotations, arcs) sit above the canvas and stay pixel-crisp, like titles composited over a live plate.
- Cost measured on film 001: clean render 92 s (v2, JPEG intermediates) → **234.6 s** (rev 3, 6 sub-frames, PNG intermediates, 4 workers). Still A/B without blur: `still.mts --no-blur` (composition prop `motionBlur: false`, `MotionBlurContext`).

## Picture finish pipeline

Order matters. Grade and light effects happen first, then lens, then the watermark, then film grain last.

| # | Stage | Space | What it does | lunar-ink-v2 (chosen look C) |
|---|---|---|---|---|
| 0 | Prescale | sRGB | Decode 1080×1920 raw, Lanczos to the finishing size (1440×2560) **per frame in Python** | native 2K; no ffmpeg prescale |
| 1 | Tone + grade LUT | display sRGB | Smoothstep S-curve, lifted toe, soft shoulder, 3-zone tint, saturation | toe 0.010, contrast 0.36, sat 1.06 |
| 2 | Halation | display | Highlight isolation, 1/4-res blur, warm red-orange tint added back | threshold 0.58, radius 38 px (2K), strength 0.56, warm [1.0, 0.36, 0.14], sharp 0.34 |
| 3 | Soft glow | display | Large-radius blur of bright sources, warm-white | threshold 0.55, radius 96, strength 0.15 |
| 4 | **Optical diffusion (Pro-Mist)** | display | Wide low gaussian (radius 92) of the mid/high range, screened over the frame: veils highlights and softens digital edge contrast | threshold 0.42, radius 92, strength 0.07, tint [1.0, 0.94, 0.86] |
| 5 | Highlight shoulder | display | 1 − exp roll-off above 0.86 | — |
| 6 | Lens: chromatic aberration | display | R scaled +0.15 %, B −0.15 % around centre | chroma 0.0015 |
| 7 | Lens: vignette | display | Smooth radial fall-off from r = 0.48 | 0.20 |
| 8 | **In-film watermark** | display | Contact Sheet `cs.` mark, tight RGBA layer resized premultiplied (`RGBa`) to 108 px at 2K, placed at (96, 200) top-left inside the Shorts safe area. **Before grain** so the grain passes over it. Opacity 0.68, 0.5 s fade-in from frame 0, held to the end. `adaptive`: mean luma under the mark (+18 px pad) picks paper/wax (luma < 0.40) or ink/burnt (luma > 0.62), cosine smoothstep, one-pole smoothed (0.22/frame) so it never flickers. `force: auto|paper|ink` for proofs. Film 001 max corner luma 0.03 → paper for every frame | width 108, x 96, y 200, opacity 0.68, adaptive |
| 9 | Film grain | display | Clumpy low-res gaussian resized, luma + weak chroma, strongest in shadows, animated per frame from a seed | strength 0.022, size 1.40, chroma 0.30 |
| 10 | Dither + quantise | display | ±0.5 LSB random dither | — |
| 11 | Encode | — | Frames already at 1440×2560 → **ProRes 422 HQ master in its own pass** (`-bits_per_mb 1500 -threads 4`, ~635 Mbps, 4.68 GB), then `encode_delivery.py` transcodes the master + mix to H.264 High yuv420p bt709 CRF 15 maxrate 20M + AAC 320k (87 s on film 001). `--out` alongside `--prores` still works for one-pass runs when memory allows | — |

**Why native 2K now:** the v2 finish processed at 1080×1920 and the 2K upscale at encode also upscaled the grain and halation blur radii. Rev 3 finishes at 1440×2560 so the grain is true 2K and the watermark/text are native. Cost measured on film 001: **about 1.2 s/frame, ~38–45 min** for all 1813 frames including both encodes (`--report` records the exact seconds). Proof stills run at ~1.0 s/frame on one core.

**Look selection (film 001, 23 Dec 2026).** Three looks were rendered from raw frames at 2K (`moon-film/scripts/build-finish-proofs.py` → `qa/finish-variants-1.jpg`, `-2.jpg`, `finish-variants-crops.jpg`): A control (v2 look ported to 2K, no diffusion), B softer print (diffusion 0.12/104, halation 0.50, contrast 0.27), C deeper contrast (diffusion 0.07/92, halation 0.56, contrast 0.36, toe 0.010, grain 0.022/1.40). C was chosen: deepest blacks, punchiest sun/plume highlights, title still crisp. B's parameters stay in `build-finish-proofs.py` if a softer print is wanted.

### Running it
```powershell
# A/B one still (before | after side by side)
python scripts/finish.py --ab qa/clean.png qa/graded.png --preset presets/look-lunar-ink.json --split
# tile style / grain live
python scripts/finish.py --ab qa/clean.png qa/g2.png --set grain.strength=0.026 --set diffusion.strength=0.10
# watermark proof still at frame 1500
python scripts/finish.py --ab qa/clean.png qa/wm.png --ab-frame 1500
# rev 3 full film on the studio machine: ONE ProRes-only pass (no x264 in-process, lowest memory),
# then the fast H.264 delivery encode from the master + mix (no temp frames on disk)
python scripts/finish.py --in out/raw/video-silent.mp4 --scale 1440:2560 \
    --preset presets/look-lunar-ink.json --prores out/moon-film-master.mov --report out/finish-report.json
python scripts/encode_delivery.py --master out/moon-film-master.mov --audio public/mix.wav \
    --out out/moon-film-2k.mp4 --title "The Moon Gets a Blueprint" --comment "..."
# (finish.py can still write both in one pass with --out + --audio when memory headroom allows)
# look proofs (reads out/raw/video-silent.mp4; crisp v2 raw for the motion-blur proof)
python moon-film/scripts/build-finish-proofs.py            # or --only sheets|wm|motion
```
Preset `watermark.paper` / `.ink` are resolved against the preset directory, CWD, the repo root and the Desktop (`Filmcraft/..`) — keep `projects/remotion/moon-film/out/channel/film-watermark-{paper,ink}.png` (built by `moon-film/scripts/build-channel-brand.py`: 432 px wide, 4×, transparent) where the preset points.

### Pitfalls found in the bundled Remotion ffmpeg (23 Dec 2026)
- It has **no rawvideo muxer/demuxer** (`-f rawvideo` fails), and it cannot parse `-vf` filter chains such as `fps=…,scale=…` ("Error parsing filterchain"). Instead: decode with `-f image2pipe -vcodec rawvideo -pix_fmt rgb24 -` and feed the encoder `-f image2pipe -vcodec png -r 30 -i -` (PNG frames from Pillow with `compress_level=1`). `finish.py` does this. For single frames at a time use `-ss T -i in -frames:v 1 -f image2pipe -vcodec png -` (no filters).
- The `select` filter expression does not parse; trim clips with `-ss <seconds> -i in -frames:v N` instead.
- Motion blur/ingest: render intermediates are now **PNG** (`render.mts imageFormat: "png"`) so the grade starts from clean frames; videoBitrate 18M / maxrate 24M / buffer 36M for the silent intermediate.
- Remotion's mux step with `-shortest` can drop the last few video frames if the audio is shorter; always finish from the silent video file (`out/raw/video-silent.mp4`, full frame count) and mux the final mix inside `finish.py`. Partial test runs (`--end 0.6`) produce a container whose duration follows the full audio; only full runs are meaningful.
- **System commit / pagefile is the real limit (23 Dec 2026).** With many apps open the machine sits at ~24 GB committed against a ~30–31 GB commit limit (15.2 GB RAM + auto pagefile). A pass running x264 + prores_ks together pushed Windows to grow the pagefile by ~8 GB mid-run; combined with the master writing, the system drive hit 0.15 GB free and numpy died with `ArrayMemoryError` at frame ~1,150. How to stay safe:
  - Check `Get-PSDrive C` free and `Get-CimInstance Win32_PageFileUsage` (`AllocatedBaseSize`); kill any old masters first (free ≥ 14 GB for a ~4.8 GB master).
  - `-bits_per_mb 1500` on ProRes profile 3 for this 2K film gives ~4.8 GB (~635 Mbps), comfortably above Apple's ~390 Mbps ProRes 422 HQ reference; `8000` produced an 8–9 GB file. `-bits_per_mb 2200` ≈ 7 GB, `1500` ≈ 4.8 GB (measured on 24 grainy 2K frames), `-threads 4` caps encoder memory.
  - Run the ProRes master in its own pass (omit `--out`), then encode the H.264 delivery from the master with `encode_delivery.py` (fast, one encoder). Steady state for the ProRes-only pass here: python ~1.3 GB + decode ffmpeg ~0.33 GB + prores ffmpeg ~0.3–0.5 GB; commit ~26.5 GB; pagefile stays put.
  - The pagefile shrinks back within ~1–2 minutes after the heavy processes exit (space returns), but during a pass it can eat all free disk before the master finishes. Monitor `free GB`, `pfAlloc MB` and master size while it runs; do not run other 2K Python jobs (proof sheets) concurrently.

### Tuning rules
- Look at a bright-source frame (engine plume, sunrise, Earth limb) for halation/diffusion; a dark space frame for grain/noise; a text frame for sharpness (grain and diffusion must not chew captions/titles).
- Diffusion lowers contrast and lifts mean luma (B +0.007..0.009, C −0.001..−0.005 vs control): if a look washes out, raise curve contrast or drop diffusion strength before touching saturation.
- Never add bloom inside the 3D scene AND heavy halation in post. One place owns glow.
- Watermark legibility: mark width 7.5 % of frame width (108 px at 1440), 68 % opacity, > 0.8 frame-widths clear of the top/left safe margins; it must stay out of the Shorts bottom UI (y > ~78 % of height) and the right action rail (x > ~88 %).

## Audio post pipeline (rev 3)

1. **Voice chain** (`base_audio.voice_chain`): high-pass 85 Hz → cut 260 Hz → +2.2 dB at 3.3 kHz → +1.2 dB shelf 10.5 kHz → 2.6:1 compression → de-esser → −19 dBFS RMS → 7 % room → 16.5 kHz low-pass. Peak guard limiter at −1.5 dBFS before summing. Unchanged in rev 3.
2. **Music edit**: licensed score cut to the film length in four phrases on beats, equal-power crossfades, phrase rides, editorial tucks/lifts and a plateau. **Rev 3: stem trim −10.0 dB (−8.0 in rev 2)**, so the score sits about 2 dB lower; rides/tucks/lifts/fade unchanged.
3. **Sound design** (synthesised in numpy/scipy, no samples): film air room tone; cut air on every hard cut; two **8-layer catch stacks** (sub boom, 11-mode modal steel body into an open-air convolution tail, clamp clank, hydraulic servo, stick-slip steel groan, steam + grit); descent beds; Moon-reveal sub bloom; arc draw air + lock ticks + pings panning L→R; sunrise additive pad; 81 individual micro-bells (one per light); reverse-air lift swell + boom; distant G3 date bell; re-entry plasma crackle; **title stamp = the Contact Sheet sonic ident** (click pair + low body + D-minor plate ring + paper thud into a 3.6 s hall); 3-layer moving wind bed. Cue scale: RMS of the cue's active window vs processed speech RMS, −10 to −19 dB for audible cues, −38 dB for the air bed.
4. **Ducking**: voice-keyed sidechain, **6.0 dB** global (5.5 in rev 2) + 2.0 dB extra inside the lift window (effective 8.0 dB under L6/L7), 90 ms / 420 ms. Every line keeps ≥ 9.0 dB voice over ducked music on film 001 (min +9.51 dB at L6).
5. **Master bus + master**: gentle glue compression (−15 dB, 1.5:1, 25 ms / 250 ms, 10 dB knee) and tanh tape saturation (k = 0.9) on the premix, then iterative loudnorm to **−14 LUFS integrated**, look-ahead limiter ceiling **−1.2 dBTP**, 4× oversampled true-peak guard. **Rev 3: guard at −1.70 dBFS (not −1.25)** because AAC encoding adds ~0.4 dB of intersample overshoot: the first delivery read −0.85 dBTP on the decoded MP4 and failed the ≤ −1.0 dBTP gate; with the WAV at −1.69 dBTP the MP4 reads −1.39 dBTP. 48 kHz stereo 24-bit WAV. Last 0.3 s must stay ≤ −65 dBFS RMS (check `fadeAndTailOk`).
6. **Proof**: `audio-map.png` (shot blocks, music 0.5 s RMS curve + voice 1 s RMS, final-mix envelope, five cue lanes on two sub-rows each), `audio/report.json` with per-line voice-over-music, per-cue pre/post-duck levels and music-curve checks.

## Verification (never skip)
- `ffprobe` on the delivered mp4: duration, resolution, fps, codecs, pix_fmt, audio rate/channels, bitrate (`npx tsx moon-film/scripts/qa.mts --video out/moon-film-2k.mp4 --expect-duration 60.43`; preserves the `production` block of the report).
- Loudness/true peak measured on the decoded audio track of the final file (not the wav). Remember AAC overshoot (~0.4 dB): keep the WAV ~0.5 dB under the ceiling; the rev 3 gate is −14 ± 0.5 LUFS and ≤ −1.0 dBTP on the MP4 (film 001: −14.05 LUFS, −1.39 dBTP).
- Delivery from the master: run `qa.mts` on the `encode_delivery.py` output; decode three frames from the delivered MP4 and crop the top-left watermark corner (`qa/delivered-watermark-check.jpg`) so the final encode is verified, not assumed.
- Frame-level QA: black/white/frozen/pop frame detection, first/last frame, both sides of every join, text legibility at 50 % scale.
- Contact sheet from the **delivered** file, looked at with your own eyes.
- Rev 3 proofs: motion blur (crisp vs shutter), finish look variants + 100 % crops, in-film watermark at 100 % on dark frames and forced ink/paper on a bright area, audio map.
- Subtitles: `npx tsx moon-film/scripts/build-srt.mts` → `out/moon-film-en.srt` from the same caption cards as the burned captions; check timing monotonic and within duration.
- Determinism: render one still twice, compare hashes.
