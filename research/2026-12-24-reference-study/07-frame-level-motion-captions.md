# 07 — Frame-level motion, transitions and burned-in captions (2026 Zack refs vs Film 003)

**Scope (S7).** First-hand, frame-accurate (~30 fps native, 10 fps flow) measurements on **n = 12 recent 2026 Zack D. Films Shorts** selected from `data/zack/*.json` (upload_date in 2026, untranscribed / ASR-failed outlier `fRB508Qj3eQ` excluded — presenter on camera, narration unverified; views 0.19 M–13.1 M; topics medical/craft/game/crime/nature/sport/physics/holiday/internet/fable/airplane/low-view; dates 2026-03-14 to 2026-12-24), plus **old Film 003** (`power-bill/out/power-bill-1080.mp4`, 1080×1920, 30 fps, 85.63 s) run through the same scripts.

All claims are tagged **[measured]**, **[interpretation]** or **[unverified]**. "Measured" means produced by the scripts below on the named files; it does not mean the detector is infallible (see §1.4 validation and §9 gaps).

Files: `scripts/s7_download.py`, `s7_cuts.py`, `s7_captions.py`, `s7_flow.py`, `s7_summarize.py`, `s7_validate.py`; outputs `data/analysis/s7_manifest.json`, `s7_cuts.json`, `s7_captions.json`, `s7_flow.json`, `s7_summary.json`; validation sheets `data/raw_s7/sheets/*.jpg`. Raw videos (`data/raw_s7/<id>.mp4`) were deleted after feature extraction.

---

## 0. TL;DR

1. **The 2026 Zack template is not "hard cuts", it is wall-to-wall continuous camera reframing.** Across 12 clips (457.6 s, 238 composition changes) the pooled class split is **228 fast continuous reframes (95.8%), 6 brightness-extreme/dark-impact transitions (2.5%; stored under the class key `fade` in `s7_cuts.json`, but these are not fade ramps — all 6 coincide with black/impact spikes), 1 gradual dissolve (0.4%), and only 3 strict hard cuts (1.3%)**. Only 2 of 12 clips contain any hard cut (`XJdpCq0ZOLo` 1, `ltCg_3LlvkU` 2); the other 10 have zero. `[measured]`
2. **True setup/composition-change rate is ~32 changes/min (median 31.9, p10–p90 26.7–35.6, range 26.0–39.5), i.e. one new composition every ~1.1–1.9 s (per-clip median interval 1.1–1.9 s; pooled median 1.40 s).** Independent estimates agree: held-composition clustering 34.6/min (median; 27.2–46.8), motion-episode hysteresis 30.1/min (19.0–42.2), appearance change-points 31.9/min. `[measured]` / `[interpretation]`
3. **Audit F-B1 is confirmed and sharpened.** The 1 s tile-jump proxy on our 12 clips gives **51.5 jumps/min median** (p10–p90 46.7–56.2; mean hist jump 0.45), reproducing the audit's 47.6/min. But that is a 1 s alias of a 1.4 s reframing rhythm, not an edit count. Old 0.25 s JSON "cuts" total only **44 across the 12 clips (median 3/clip)** vs **238 true changes** (~5.4× undercount); only 63.6% of JSON cuts are within 0.45 s of any change point and **0% are hard cuts** — 43/44 sit on fast reframes (1 on a brightness-extreme/dark-impact transition). The old "new view every ~3.2 s / flat peaks" reading is doubly wrong: both local-maxima counting and 1 s sampling undercount a continuous-change grammar. `[measured]`
4. **Film 003 has the opposite grammar:** 6 composition changes in 85.6 s = **4.2/min**, all **6 are hard cuts** (100% hard, 0% continuous), median interval **8.43 s**, four of the six cuts wrapped in ~1 s fade ramps. `[measured]`
5. **Motion energy (DIS dense flow, 10 fps, normalised % frame-height/s, work grid 270×480):** 2026 refs **raw 28.3 %H/s median** (range 19.7–34.9; 13.57 px/step at 270×480), **21.7 %H/s excluding transition steps**, **21.1 %H/s 10%-trimmed**, local residual **18.3 %H/s**. Film 003 is **3.0 %H/s raw**, **2.45 excluding transitions**, **1.83 trimmed**, local residual **2.5 %H/s** → the refs carry **~9.4× the raw motion energy** (7.3–11.5× across residual, transition-excluded and 10%-trimmed measures). 2026 transition steps are only 19.1% of 0.1 s steps (median) but carry **37.6% of raw motion energy** (median; p10–p90 27.2–56.1%; up to 62%). `[measured]`
6. **Global camera motion accounts for ~61% on a custom affine-vs-residual magnitude index in 2026** (`camera_energy_share` = Σglobal/[Σglobal+Σtrimmed local]; excl. transitions median 0.609; this is a magnitude share, **not** a decomposition of raw flow energy; the stricter affine inlier fraction is 0.49 excl. transitions) vs **0.46 in Film 003** (inliers 0.85, i.e. Film 003 is static/affine-clean but tiny in absolute motion). The distinction "camera move vs subject/FX" is therefore mostly about **total motion + reframing transition share**, not camera share alone. `[measured]`
7. **Captions are present from frame 0–3 (0.0–0.1 s) in all 12 sampled 2026 clips**, not from 1–3 s. First onset: **4 clips at 0.000 s (frame 0), 7 at 0.033 s (frame 1), 1 at 0.100 s (68QZ)**; median **0.033 s**. Captions cover **98.9% of clip duration median** (98.2–100%) and **98.3% of the first 2 s** (95–100%). The old 1 fps-sheet notes overstate onset delay: for `8H_kI3jisUc` the 1 s tile already showed "gave her the test" (on screen 0.63–2.13 s), the first caption "The teacher" is on screen at 0.033 s, and the old "3 s" claim was a misread/mismatch of tile vs caption onset, not a 3 s delay or a tile-rounding artefact; `l6wc3` frame 0.033 already has "If you go into an", and 68QZ at 0.100 s has "The hawk lands". The frame-level ≤0.10 s onset supersedes the old 0–2 s tile claim. `[measured]` + `[interpretation]`
8. **Caption cadence:** 506 chunks across 12 clips, **66.7 chunks/min median** (min–max 59.1–70.5; p10–p90 62.2–70.4); pooled chunk duration **median 0.867 s, p10 0.533, p90 1.301** (per-clip medians 0.77–0.98 s); **median 2 words/chunk** (p10 1, p90 4, mean 2.50, max 5; per-clip medians 2–3). **99.8% of chunk boundaries are gap-less direct swaps** (pooled gap median 0, p90 0, max 0.266 s). Detected chunks map **1267/1267 JSON words** (100% midpoint assignment; because the chunks partition the spoken span this is a near-definitional consistency check on presence/continuity, not independent validation of segmentation — segmentation is evidenced by boundary alignment to Whisper word starts below and the caption sheets). Detected switches land **0.072 s median |error|** from the nearest Whisper word start (p90 0.206 s; 62.1% ≤0.10 s, 78.9% ≤0.15 s) — caption chunks are phrase-level (1–5 words), swapped on phrase timing, not strictly word-by-word. `[measured]`
9. **Caption typography (480×854 refs):** block centre **77.46–78.40% of frame height** (median 78.40%; per-clip medians); fill-only glyph height **2.22–2.58% H** (median 2.22%, clip medians; ~19–22 px at 854), **outline-inclusive envelope capped at ±3 px per side (fill + ≤6 px at 854) 2.93–3.16% H (median 2.93%)**; one line; median width 48.4% W (per-clip medians 42.5–55.2%); white fill **RGB ≥(255,253,255)** — clip median (255,254,255) for l6wc3, (255,255,253) for 8H, (255,255,255) for the other 10 — near-black outline (clip median dark-sample RGB ≈ (7–45, 5–37, 1–38), typically ≈(17,14,14)) + soft dark shadow/antialias, no box, no highlight colour. `[measured]`
10. **Film 003 captions are structurally different, not just smaller:** first onset **1.30 s**; present only **66.2%** of the clip; **36 chunks (25.2/min)**; chunk duration **median 1.53 s** (p10 1.20, p90 2.03, ~1.8× longer); **0% direct swaps**, gap median **0.233 s** (p90 1.53, max 1.67) and visible opacity fades (e.g. 4.8–5.2 s fade-out); **last lower-band caption ends 7.07 s before the end** (final two-line end title takes over); centre **77.2%**; fill height **1.17% H** (~1.9× smaller), envelope **1.76% H**; fill RGB **(221,223,204)** (warm off-white, low-contrast), dark (47,28,29). `[measured]`
11. **Lighting/exposure:** 2026 clip mean brightness median **100.2** (range 84.2–184.1); within-clip p95–p5 span **median 95.7** (p10 51.3, p90 110.5; range 29.7–128.2), CV median **0.25**. Film 003: mean **61.9**, span **125.5**, CV **0.81** — larger, blacker swings (cream paper ↔ navy dark). **White flash frames are rare** (3 clips, 1 spike each: ltCg 9.10 s +35 luma; 68QZ 13.38 s +43; rQ64 14.63 s +32; median 0/clip). **Brief black/impact frames are common** (16 spikes across 11/12 clips; 68QZ has 0; median 1/clip, mean 1.33/clip; duration 1–5 frames; often inside transitions: e.g. l6wc3 21.29/21.99 s, Gwg 9.48 s, 8H 27.36 s). Fade ramps are a separate measure: **12 ramps in 5/12 clips** (0–4 per clip), mostly to/from black — distinct from the 6 brightness-extreme/dark-impact transitions in TL;DR #1. Film 003 has 4 long (~1 s) fades coinciding with its first four hard cuts. `[measured]`
12. **Post/lens (bloom, halation, DOF, grain, vignette, distortion, motion-blur kernel) is `[unverified]` from these 480×854 references and is NOT claimed.** The 2026 refs are 480×854 captures (not 1080p); Film 003 is 1080p. Any 1080p caption/grade/post spec in 03/05 must remain a house-chosen starting value until a 1080p reference pass. `[unverified]`

---

## 1. Sample, method, validation

### 1.1 Sample (n = 12, 457.6 s, total 1267 narration words, 506 detected caption chunks)

| id | upload | views (M) | dur (s) | topic | 480×854? | notes / why chosen |
|---|---|---:|---:|---|---|---|
| `l5sMyR89wBE` | 2026-03-14 | 7.02 | 37.67 | medical / choking on tooth | yes | early-2026 (age check) |
| `N0YLXIQ9wVI` | 2026-06-14 | 13.13 | 27.99 | craft / box cutter | yes | craft, high view, short |
| `XJdpCq0ZOLo` | 2026-08-12 | 10.49 | 38.43 | game / black hole | yes | 1 hard cut |
| `ltCg_3LlvkU` | 2026-10-07 | 9.42 | 34.93 | crime / tank | yes | 2 hard cuts, 1 dark-impact transition |
| `68QZgeWnMYo` | 2026-10-15 | 12.11 | 31.56 | nature / Harris's hawks | yes | high continuous motion, dissolve |
| `GwgYkoaKcGI` | 2026-11-14 | 12.16 | 39.21 | sport / NBA ball | yes | continuous camera moves; fade ramps |
| `mCQOfy300tw` | 2026-12-20 | 5.85 | 37.74 | physics / long pencil | yes | 4 fade ramps, largest brightness span |
| `ku7gilLtrM8` | 2026-12-21 | 9.01 | 52.59 | holiday / Santa | yes | long clip, 55 chunks |
| `zHEC3ojOCA0` | 2026-12-22 | 7.33 | 35.74 | internet / FNAF | yes | high-key |
| `8H_kI3jisUc` | 2026-12-23 | 8.10 | 50.78 | fable / student | yes | 1 fps note claimed first caption at 3 s — false |
| `l6wc3_g3phc` | 2026-12-23 | 9.80 | 30.20 | airplane bathroom | yes | densest caption/tempo validation clip |
| `rQ64SjmogKg` | 2026-12-24 | 0.19 | 40.73 | low-view / gamer | yes | low-view mix |

Selection: `data/zack/` has **25 2026 uploads** (56 total), of which **24 are narrated/eligible** and `fRB508Qj3eQ` is excluded as **untranscribed / ASR-failed** (presenter on camera; narration unverified). We picked 10 of the 24 eligible narrated clips plus an early and a low-view clip → **n = 12 of 24 eligible** (12 not selected). No random-sampling claim: this is a purposive mix, n = 12. `[measured]` selection; `[interpretation]` representativeness. Note `data/zack/*.json` picture stats (motion/cuts/brightness) are 0.25 s/1 fps values on 144×256/202×360 downloads; we used those JSONs only for word timings, views/metadata and as a comparison baseline for their 0.25 s cut lists.

### 1.2 Downloads and processing grids

- Video-only via `yt-dlp`, format width ≤ 480 AVC mp4 → **480×854, 29.97/30 fps, 1.2–4.9 MB per clip**; audio not needed. Raw mp4s deleted after features.
- Film 003: **1080×1920, 30.0 fps, 85.63 s** (`power-bill-1080.mp4`). For matching, cut/caption analyses resize frames to the reference grids (cuts/brightness **270×480**; captions **480×854**); flow is computed on **270×480** for both. This is a fair-ish comparison of *normalised* motion and layout, not of native-resolution encoding/post detail; see §3.4 and §6 for bias.
- Frame count actually decoded: 12 refs = 13,718 frames (29.97/30 fps check: JSON fps vs decoded 29.97–30.0; durations from decoded frames). Film 003 = 2,569 frames. `[measured]`

### 1.3 What each script does

| script | measurement |
|---|---|
| `s7_download.py` | downloads the 12 selected clips + writes `s7_manifest.json` (metadata, word timings, old JSON cuts) |
| `s7_cuts.py` | native-frame metrics on 270×480: upper-frame (0–64% H) gray MAD, changed-pixel fraction, 8×8×8 HSV hist L1, small SSIM; 24×12 thumbnail. Primary **composition change-points** = peaks of edge novelty `dist(mean thumb[t−0.3,t), mean thumb[t,t+0.3))` at 10 fps, threshold `max(0.09, 1.5×median)`, min spacing 0.45 s; classifies hard cut only if a single native frame has quiet/stable neighbours (strict test), labels a **brightness-extreme/dark-impact transition** (class key `fade` in the JSON) if brightness reaches an extreme within ±0.45 s (all 6 coincide with black/impact spikes, not the separate fade ramps), dissolve/gradual if gentle, else fast/long reframe. Secondary: motion-burst episodes (hysteresis), independent **held-composition clustering** (low-motion holds ≥5 frames, thumbnail distance ≥0.08 starts new composition), 1 s tile-jump replication, JSON-cut matching, brightness/flash/fade detection |
| `s7_captions.py` | native-frame caption detection at 480×854: white fill (V≥185, S≤60; Film 003 V≥175, S≤75) adjacent to dark outline (V≤90/100, 5×5 dilation), glyph-sized connected components only (area ≤520 px², h 6–36, w ≤52 for refs; scaled 4–260 px², h 4–30, w ≤40 for Film 003) to reject white shirts/paper; best 26-row (18 for Film 003) sliding-window mass in lower band y = 0.72–0.86 H. Chunk boundaries from 4-frame-AND mask IoU drop, localised by frame-to-frame mask IoU peak (threshold 0.55), plus presence onsets/offsets. Geometry/colour from detected line; chunks mapped to JSON word timings by word midpoint |
| `s7_flow.py` | 10 fps DIS dense optical flow (medium preset) on 270×480 gray; 6-px grid; OpenCV RANSAC affine (2.5 px threshold) = global camera model; per 0.1 s step raw/global/residual magnitudes (10% trimmed across grid), affine scale/rotation/translation at centre, inlier fraction; normalisation **%H/s = px/step ÷ 480 × 10 × 100** (`×2.0833`); transition-step flags from change-point intervals; cut-spike share, excluding-transition and 10%-trimmed robust motion, camera energy share |
| `s7_summarize.py` | merges all JSONs → per-clip rows, medians/p10/p90, pooled distributions, class totals → `s7_summary.json` |
| `s7_validate.py` | contact sheets around change points and caption chunks in `data/raw_s7/sheets/` |

### 1.4 Adversarial validation (and false starts)

- **Farneback rejected.** A dense-flow pass with Farneback returned near-zero flow over large low-texture blurred 3D surfaces at 270×480 (e.g. median 0.00 px in flat regions while DIS measured 9.4 px on the same step; it under-read l6wc3 motion by 2–6×). We switched to **DIS** and kept the DIS numbers; this is a real correction, not a cosmetic one. `[measured]` diagnostic.
- **Hard-cut detector tightened after false positives.** The first "isolated spike" test labelled 9/19 changes in `GwgYkoaKcGI` as hard cuts. Contact sheet `cuts_GwgYkoaKcGI.jpg` showed every one is a **continuous camera move / snap tilt** (e.g. 3.90 s slow push-in on the same man; 17.32 s ball→kids tilt; 25.53 s zoom into Wilson ball; 33.73 s follow ball down). We added a strict test (single native frame jump, ±1 frame quiet: `mad_u[f±1] ≤ 0.55×mad_u[f]`, adjacent thumbnails stable ≤0.045 before/after). Final Gwg hard cuts = **0**; all 22 changes are continuous. `[measured]`
- **Change points visually checked** on sheets `cuts_l6wc3_g3phc.jpg`, `cuts_8H_kI3jisUc.jpg`, `cuts_GwgYkoaKcGI.jpg`, `cuts_ltCg_3LlvkU.jpg`, `cuts_68QZgeWnMYo.jpg`, `cuts_film003.jpg`, `cuts_XJdpCq0ZOLo.jpg`, `cuts_l5sMyR89wBE.jpg` (plus, after round-2 audit, new sheets for `mCQ`, `ku7`, `zHEC`, and refreshed `ltCg`/`XJdp`/`8H`/`l6wc3`). Sheets show all hard cuts and all brightness-extreme/dark-impact change points of each clip plus a subsample of up to 14 evenly spaced other changes. Confirmed: ltCg 26.57 s and **31.17 s** and XJdp 27.07 s are clean hard cuts (both ltCg hard cuts are now rows on retained sheet `cuts_ltCg_3LlvkU.jpg`); ltCg 5.50 s is a dark-impact/black-spike transition; l5s 14.41 s is a real dissolved reframe; Film 003's six cuts are clean hard cuts; most ref changes are blurred snap-zoom/pan moves. `[measured]` + `[interpretation]`
- **False gaps fixed in captions.** Initial caption detection produced false gaps/false swaps in `8H` (white paper/text behind caption) and missed short 2-word captions (`Gwg` "a ball", peak 37 vs threshold 40). After component filtering + peak threshold 18 / mass 180: all 12 clips have near-continuous captions, Gwg's gap vanished, and every JSON word maps into the detected chunks (1267/1267). That 100% midpoint coverage is a near-definitional consistency check on presence/continuity, **not** independent validation of segmentation; segmentation is evidenced by boundary alignment (median 0.072 s, p90 0.206 s, 62.1% ≤0.10 s, 78.9% ≤0.15 s) and by sheets `captions_l6wc3_g3phc.jpg`, `captions_8H_kI3jisUc.jpg` showing start/mid/end of the first 14 chunks matching the detected boundaries. Remaining known miss: one 8H gap max 0.27 s is a detector drop-out, not a real blank (presence_10fps 1.0 around it in still frames); 99.8% direct-swap statement is robust. `[measured]`
- **Limits that remain:** gradual dissolves in high-continuous-motion clips are the weakest class. In `68QZgeWnMYo` the change-point detector finds 14 changes (26.6/min) while held-composition clustering finds 18 (34.2/min); the contact sheet shows at least one gentle dissolve (~3.0–3.3 s: two perched hawks → cactus scene) and a gradual wing/zoom move (~2.2–2.9 s) that the change-point threshold merges or misses. `68QZ` is the low-outlier in our triangulation; the "true" pooled rate is therefore a **range estimate**, not a single oracle. `[measured]` + `[interpretation]`

---

## 2. Frame-level cuts, transitions and the true composition-change rate

### 2.1 Per-clip results (native 30 fps, change-points)

| id | dur s | changes | changes/min | hard cuts | fast reframe | dissolve | brightness-extreme / dark-impact* | hard share | hold-cluster/min | episode/min | 1 s tile jump/min | JSON 0.25 s cuts | JSON cut near a change |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `l5sMyR89wBE` | 37.7 | 20 | 31.9 | 0 | 19 | 1 | 0 | 0% | 35.0 | 30.3 | 50.3 | 6 | 67% |
| `N0YLXIQ9wVI` | 28.0 | 14 | 30.0 | 0 | 14 | 0 | 0 | 0% | 38.6 | 30.0 | 53.3 | 2 | 100% |
| `XJdpCq0ZOLo` | 38.4 | 19 | 29.7 | 1 | 18 | 0 | 0 | 5% | 46.8 | 42.1 | 49.0 | 4 | 100% |
| `ltCg_3LlvkU` | 34.9 | 23 | 39.5 | 2 | 20 | 0 | 1 | 9% | 39.5 | 36.1 | 51.2 | 3 | 67% |
| `68QZgeWnMYo` | 31.6 | 14 | 26.6 | 0 | 14 | 0 | 0 | 0% | 34.2 | 19.0 | 46.5 | 3 | 67% |
| `GwgYkoaKcGI` | 39.2 | 22 | 33.7 | 0 | 22 | 0 | 0 | 0% | 29.1 | 27.6 | 58.5 | 3 | 33% |
| `mCQOfy300tw` | 37.7 | 17 | 27.0 | 0 | 16 | 0 | 1 | 0% | 33.4 | 31.8 | 51.9 | 4 | 75% |
| `ku7gilLtrM8` | 52.6 | 28 | 31.9 | 0 | 27 | 0 | 1 | 0% | 31.9 | 29.7 | 45.0 | 7 | 43% |
| `zHEC3ojOCA0` | 35.7 | 19 | 31.9 | 0 | 18 | 0 | 1 | 0% | 45.3 | 42.0 | 56.6 | 3 | 33% |
| `8H_kI3jisUc` | 50.8 | 22 | 26.0 | 0 | 21 | 0 | 1 | 0% | 27.2 | 24.8 | 52.8 | 5 | 60% |
| `l6wc3_g3phc` | 30.2 | 18 | 35.8 | 0 | 17 | 0 | 1 | 0% | 39.7 | 37.8 | 50.0 | 2 | 50% |
| `rQ64SjmogKg` | 40.7 | 22 | 32.4 | 0 | 22 | 0 | 0 | 0% | 32.4 | 25.0 | 52.5 | 2 | 100% |
| **all 12 pooled** | **457.6** | **238** | **31.2 (mean of rates; median 31.9)** | **3** | **228** | **1** | **6** | **1.3% pooled; median 0%** | **median 34.6** | **median 30.1** | **median 51.5** | **44** | **63.6% pooled** |
| **Film 003** | **85.6** | **6** | **4.2** | **6** | **0** | **0** | **0** (4 fade ramps separate, §5) | **100%** | **4.9** | **4.2** | **7.1** | n/a | n/a |

\* The class key in `s7_cuts.json` is `fade`; it fires when brightness reaches an extreme within ±0.45 s of the change. All **6** such change points coincide with black/impact spikes — ltCg 5.50 s (spike 5.53 s), l6wc3 21.22 s (spikes 21.29/21.99 s), 8H 27.53 s (spike 27.36 s), ku7g 26.23 s (spike 26.29 s), mCQ 10.11 s (spike 10.04 s), zHEC 13.31 s (spike 13.21 s) — and are **not** the 12 brightness fade ramps in 5/12 clips reported separately in §5 (those occur at different times). `[measured]`

Class counts pooled: `hard_cut` 3, `fast_reframe` 228, `long_reframe` 0, `dissolve_or_gradual` 1, brightness-extreme/dark-impact (`fade` key) 6 → **hard 1.3%, non-hard continuous 98.7% (95.8% pure `fast_reframe` + 2.5% brightness-extreme/dark-impact + 0.4% dissolve)**. `[measured]`

### 2.2 Inter-change intervals and rhythm

Pooled inter-change intervals across the 12 refs (n = 250; includes start→first change and last change→end, so first/last boundaries pull the tails): **median 1.40 s, p10 0.70 s, p90 3.70 s, mean 1.83 s, min 0.30, max 7.91 s**; **25.7% < 1 s, 67.6% < 2 s, 16.2% > 3 s, 3.6% > 5 s**. Per-clip medians: 1.10 s (l6wc3, rQ64) to 1.90 s (68QZ), with p10–p90 per clip 0.52–0.89 to 2.06–5.03 s. `[measured]`

[Interpretation] The feel is **"new view every ~1.4 s, almost always via a snap camera move"**. In l6wc3 (30.2 s, 18 changes) frames show continuous snap zoom-outs/pans at ~0.4, 1.2, 2.1, 4.6, 6.3, 7.6, 9.8, 14.2 s … with the caption completely static across the camera move ("If you go into an", 0.03–0.83 s, while the camera pulls from the cabin door to the BATHROOM sign). In 8H the camera zooms from bag to girl to classroom board while the caption track continues; in Gwg the camera circles the ball/man (3.90, 4.80, 23.62, 25.53 s) and tilts ball→kids (17.32, 33.73 s); in ltCg/XJdp only the isolated 1-frame cuts survive the strict test. `[measured]` on sheets + `[interpretation]`

### 2.3 Answering audit F-B1 directly

- **Replicated audit number:** our 12-clip 1 s thumbnail-histogram jump rate is **median 51.5/min** (p10–p90 46.7–56.2; mean hist jump 0.45; 45–58/min across clips), consistent with the audit's 47.6/min (p10–p90 40.3–51.9) on 56 sheets. So the raw 1 s jump rate is real as a *proxy*, not an edit count.
- **Why it overstates edits:** 1 s sampling aliases a ~1.4 s reframing rhythm (some seconds contain no boundary, some contain two), and the full-frame HSV jump also responds to fast camera-motion blur and lighting changes between tiles.
- **Why local-maxima counting undercounts:** high consecutive jumps suppress neighbouring peaks (audit's own point); our per-clip small count of local peaks would be ~19/min by construction. We report raw tile jumps and local peaks only as proxies, never as setup count.
- **Triangulated true rate:** appearance change-points **31.9/min median** (238 events), held-composition clustering **34.6/min median** (27.2–46.8), motion-episode hysteresis **30.1/min median** (19.0–42.2). All three converge on **≈30–35 changes/min**, i.e. **one composition change every ~1.7–2.0 s on average** (pooled median interval 1.40 s because gaps at clip ends inflate the mean). Best single figure for the sample: **32 ± 4 changes/min** (per-clip 26–40; note the 68QZ lower bound 26.6 from change points vs 34.2 from holds — gentle dissolves are the residual uncertainty). `[measured]` three estimators + `[interpretation]` synthesis.
- **Old JSON 0.25 s cuts vs our changes:** 44 JSON cuts total (2–7/clip, median 3) vs 238 true changes (**median 19.5/clip**; range 14–28; sorted 14, 14, 17, 18, 19, 19, 20, 22, 22, 22, 23, 28) → **5.4× undercount**. 28/44 (63.6%) fall within 0.45 s of a true change; **0/44** are within 0.30 s of a hard cut; nearest event class is fast_reframe for 43/44 (brightness-extreme/dark-impact for 1). The JSON cut lists were therefore detecting motion spikes inside continuous reframes, not cut boundaries. `[measured]`
- **The audit's "16 setups in 40 s = 21.4/min" claim** should be dropped as a match to the reference; the measured 2026 rate is ~30–35 changes/min, so a 40–45 s film needs **~21–26 composition changes** (at 32/min: 40 s → 21; 44.8 s → 24), or an explicit statement that 16 setups is a deliberate slower-than-reference choice. Bigger issue than count: **~99% of those changes should be continuous snap camera reframes, not hard cuts** (§8). `[interpretation]`

### 2.4 Film 003 frame-level

6 hard cuts at **5.87, 29.17, 31.33, 54.60, 63.03, 68.33 s**; all are single-frame jumps with quiet neighbours and endpoint thumbnail distance 0.18–0.39 (validated on `cuts_film003.jpg`). Intervals: 5.87, 23.30, 2.17, 23.27, 8.43, 5.30, 17.30 s → **median 8.43 s, p10 4.05, p90 23.28**; a 23.3 s stretch between cuts at 5.87→29.17 and 31.33→54.60. Four additional single-frame transitions (11.93, 16.87, 21.83, 26.60 s) are dark-scene brightness/light changes inside the same composition (endpoint dist 0.04–0.06), not cuts. Held-composition rate 4.9/min, tile 1 s jump 7.06/min — all methods agree Film 003 is ~7× sparser than the 2026 sample. `[measured]`

---

## 3. Camera motion vs subject/FX motion (dense optical flow)

### 3.1 Method and normalisation

- **DIS medium dense flow** at **10 fps** (every 3rd native frame; dt ≈ 0.100 s) on **270×480** gray frames for all 12 refs and Film 003. Flow is computed from native 30 fps frames sampled at 10 fps; it does not average over intermediate frames, so fast transitions are captured at 0.1 s step granularity (Peak snap motion can fall between samples; native 30 fps cut metrics cover that).
- **Global camera model:** OpenCV RANSAC affine `p1→p2` with 2.5 px threshold on the 6-px grid flow vectors; predicted flow from `A−I` and translation at frame centre; **global magnitude** = mean affine displacement over grid, **local residual** = mean `|flow − affine|` after dropping the top 10% of grid vectors within each step (Farneback-free DIS still has occasional outliers at motion blur/occluded edges). All per-step stats are 10%-trimmed means unless noted.
- **Normalisation:** `%H/s = px_per_step ÷ 480 × (1/dt) × 100` ≈ `px/step × 2.083` (10 fps). This removes resolution and fps step differences; raw work-grid px/step are also given. On a 1080×1920 original, 1 work-grid px ≈ 4 native px; we do **not** compare native-pixel values across the two sources.
- **Transition steps** = any 0.1 s step interval overlapping a detected change-point window (±0.06 s). Median fraction of steps: **19.1%** (range 15.0–32.1%) for 2026; Film 003 **2.0%** (its 6 cuts are 1-frame events).
- **Cut-spike share** = share of total raw flow energy (sum over steps) contributed by transition steps. **Camera-share index** (`camera_energy_share`) is a custom magnitude share, `Σ(global mean)/[Σ(global mean)+Σ(within-step 10%-trimmed local mean)]` over steps — not an orthogonal decomposition of raw flow energy (global ≈ raw, residual is nearly orthogonal); the affine **inlier fraction** is the stricter measure of how affine the flow field is. `[measured]`

### 3.2 Per-clip flow results

| id | raw px/step (trim) | raw %H/s | excl-transition %H/s | trimmed-10% %H/s | local residual px/step | global px/step | camera-share index* | camera-share index excl. trans. | affine inliers excl. trans. | transition steps % | cut-spike share |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `l5sMyR89wBE` | 12.40 | 25.8 | 20.7 | 20.5 | 8.79 | 11.88 | 0.57 | 0.59 | 0.46 | 17% | 0.43 |
| `N0YLXIQ9wVI` | 9.46 | 19.7 | 15.0 | 14.0 | 8.76 | 5.46 | 0.38 | 0.34 | 0.52 | 15% | 0.38 |
| `XJdpCq0ZOLo` | 13.79 | 28.7 | 22.8 | 21.9 | 8.77 | 13.53 | 0.61 | 0.61 | 0.52 | 15% | 0.36 |
| `ltCg_3LlvkU` | 12.69 | 26.4 | 14.8 | 18.8 | 8.80 | 13.47 | 0.60 | 0.63 | 0.63 | 32% | 0.62 |
| `68QZgeWnMYo` | 13.56 | 28.2 | 24.8 | 22.8 | 9.35 | 15.44 | 0.62 | 0.63 | 0.45 | 21% | 0.27 |
| `GwgYkoaKcGI` | 13.98 | 29.1 | 24.1 | 23.0 | 9.54 | 15.62 | 0.62 | 0.65 | 0.49 | 17% | 0.31 |
| `mCQOfy300tw` | 13.76 | 28.6 | 22.0 | 20.8 | 9.51 | 11.29 | 0.54 | 0.54 | 0.47 | 22% | 0.37 |
| `ku7gilLtrM8` | 10.53 | 21.9 | 12.7 | 14.6 | 6.85 | 10.03 | 0.59 | 0.60 | 0.64 | 28% | 0.56 |
| `zHEC3ojOCA0` | 12.91 | 26.9 | 21.3 | 21.1 | 9.35 | 12.67 | 0.58 | 0.56 | 0.45 | 20% | 0.39 |
| `8H_kI3jisUc` | 14.44 | 30.0 | 26.0 | 24.3 | 8.48 | 15.01 | 0.64 | 0.66 | 0.48 | 22% | 0.27 |
| `l6wc3_g3phc` | 16.79 | 34.9 | 21.5 | 24.9 | 11.17 | 17.32 | 0.61 | 0.59 | 0.46 | 25% | 0.56 |
| `rQ64SjmogKg` | 13.59 | 28.3 | 23.9 | 21.2 | 7.20 | 14.55 | 0.67 | 0.67 | 0.51 | 17% | 0.31 |
| **Zack median** | **13.57** | **28.3** | **21.7** | **21.1** | **8.80** | **13.50** | **0.606** | **0.609** | **0.485** | **19.1%** | **0.376** |
| **Zack p10–p90** | 10.71–14.39 | 22.3–29.9 | 14.8–24.7 | 15.0–24.2 | 7.33–9.54 | 10.2–15.6 | 0.546–0.637 | 0.539–0.655 | 0.454–0.620 | 16.6–28.6% | 0.272–0.561 |
| **Film 003** | **1.45** | **3.02** | **2.45** | **1.83** | **1.21** | **1.05** | **0.465** | **0.460** | **0.846** | **2.0%** | **0.204** |

\* `camera_energy_share` is a custom magnitude share `Σglobal/[Σglobal+Σtrimmed local]`, not an orthogonal decomposition of raw flow energy; affine inlier fraction is reported separately. `[measured]`

Other aggregates (Zack median unless stated): raw median-over-steps 17.1 %H/s (film 003 1.81); `global` 28.1 %H/s (film 003 2.19); `local` 18.3 %H/s (film 003 2.53); fraction of steps with global > local 0.71 (film 003 0.22); **excluding transitions**: raw 21.7 %H/s, raw+10%-trimmed 16.2 %H/s, global 20.2 %H/s, local 13.8 %H/s; camera share excl. 0.609. Mean affine components across clips: zoom 37.7 %scale/s, centre translation 20.5 %H/s, rotation 9.1 °/s (these are means over all steps including holds; they are non-zero because of frequent snap zooms). `[measured]`

### 3.3 Reading the numbers

- **Absolute motion gap is the headline, not camera-share:** 2026 clips have **9.4×** the raw motion energy of Film 003 (28.3 vs 3.0 %H/s), **8.9×** excluding transition steps (21.7 vs 2.45), **11.5×** 10%-trimmed (21.1 vs 1.83). On the same 270×480 work grid, local residual is 8.80 px/step vs 1.21 → **7.3× more residual local motion** (subject/FX/hair/cloth/parallax) even outside transition steps. `[measured]`
- **Transition steps are short but carry ~38% of motion energy:** median 19.1% of 0.1 s steps overlap a change point, yet contribute 37.6% of summed raw flow energy (range 26.5–62.0%). So the 2026 "feel" is a high-energy base of continuous camera drift/push plus periodic snap-reframe bursts; Film 003 puts 20.4% of its tiny energy on its six cuts and holds are nearly dead (local 1.21 px/step, much of it DIS noise floor). `[measured]`
- **Camera-share index ~0.61 vs 0.46 (custom magnitude share, not raw-energy decomposition):** on non-transition steps the RANSAC affine predicts a global mean of 13.50 px/step vs raw 13.57 px/step and trimmed residual 8.80 px/step in 2026 (global>local on 71% of steps). Because the residual is nearly orthogonal to the global vector, the custom index `Σglobal/[Σglobal+Σtrimmed local]` is 0.609 in refs vs 0.460 in Film 003; it should **not** be read as "61% of raw flow energy is camera motion". The **affine inlier fraction** — 0.485 excl. transitions in 2026 vs 0.846 in Film 003 — is the more honest "how affine is it" number: about half of 2026 flow vectors are consistent with one affine camera model (complex 3D parallax/local motion in the rest), while Film 003's static/clean camera gives 85% inliers but at tiny absolute magnitude. `[measured]` + `[interpretation]`

### 3.4 Bias, resolution and step caveats (honest accounting)

- **Resolution/fps:** refs are 480×854 natively, Film 003 1080×1920 natively; both are resized to 270×480 before flow, so **%H/s is scale-free** and work-px/step are on the same grid. Native Film 003 has 4× the linear pixel count and higher bitrate, so its flow on small holds may be cleaner/less compressed; if anything this works *against* the observed gap (cleaner flow would show more, not less, motion).
- **Flow at transitions:** snap zooms/whips with motion blur violate the affine/rigid model and produce large non-affine fields (inlier fraction falls to 0.03–0.2 on the strongest l6wc3 steps). That is real 3D zoom/parallax, not a reason to discard them; we therefore report raw + transition-excluded + trimmed values side by side. DIS still has occasional outlier vectors at motion-blurred edges; within-step 10% trimming and the 10%-trimmed step mean are our safeguards.
- **10 fps sampling** misses sub-0.1 s dynamics; native cut/caption passes cover frame-level timing separately. Dense flow on further-downscaled frames can smooth very fine texture; 270×480 is the common grid chosen so refs were not upscaled and Film 003 was downscaled 4×.
- **DIS chosen over Farneback:** the Farneback attempt under-read low-texture blurred surfaces drastically (see §1.4); cross-method absolute px values are not comparable, only our final DIS values are used. `[measured]` method note.

---

## 4. Burned-in captions: timing, chunks, typography, colour

### 4.1 Per-clip timing (native 30 fps, 480×854)

| id | first onset s | present 0–2 s | present whole clip | chunks | chunks/min | chunk dur median s | p10–p90 s | gap median s | word-chunk median | words mapped | clears before end s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `l5sMyR89wBE` | 0.033 | 0.98 | 0.990 | 42 | 66.9 | 0.87 | 0.50–1.29 | 0.00 | 2 | 101/101 | 0.33 |
| `N0YLXIQ9wVI` | 0.033 | 0.98 | 0.986 | 29 | 62.1 | 0.93 | 0.60–1.32 | 0.00 | 3 | 82/82 | 0.37 |
| `XJdpCq0ZOLo` | 0.000 | 1.00 | 1.000 | 45 | 70.2 | 0.80 | 0.53–1.20 | 0.00 | 2 | 102/102 | 0.00 |
| `ltCg_3LlvkU` | 0.000 | 1.00 | 1.000 | 41 | 70.4 | 0.87 | 0.53–1.20 | 0.00 | 2 | 95/95 | 0.00 |
| `68QZgeWnMYo` | 0.100 | 0.95 | 0.983 | 35 | 66.5 | 0.87 | 0.58–1.24 | 0.00 | 3 | 105/105 | 0.43 |
| `GwgYkoaKcGI` | 0.033 | 0.98 | 0.988 | 43 | 65.8 | 0.90 | 0.57–1.25 | 0.00 | 2 | 107/107 | 0.43 |
| `mCQOfy300tw` | 0.033 | 0.98 | 0.983 | 44 | 70.0 | 0.77 | 0.50–1.32 | 0.00 | 2 | 111/111 | 0.60 |
| `ku7gilLtrM8` | 0.033 | 0.98 | 0.984 | 55 | 62.8 | 0.87 | 0.53–1.46 | 0.00 | 2 | 137/137 | 0.80 |
| `zHEC3ojOCA0` | 0.000 | 1.00 | 0.990 | 42 | 70.5 | 0.82 | 0.51–1.13 | 0.00 | 2 | 96/96 | 0.37 |
| `8H_kI3jisUc` | 0.033 | 0.98 | 0.994 | 50 | 59.1 | 0.98 | 0.60–1.52 | 0.00 | 3 | 134/134 | 0.00 |
| `l6wc3_g3phc` | 0.033 | 0.98 | 0.982 | 33 | 65.6 | 0.83 | 0.51–1.25 | 0.00 | 2 | 87/87 | 0.50 |
| `rQ64SjmogKg` | 0.000 | 1.00 | 1.000 | 47 | 69.2 | 0.80 | 0.52–1.28 | 0.00 | 2 | 110/110 | 0.00 |
| **Zack median** | **0.033** | **0.983** | **0.989** | **42.5** | **66.7** | **0.867** | **0.53–1.30** | **0.00** | **2** | **1267/1267** | **0.37** |
| **Film 003** | **1.300** | **0.36** | **0.662** | **36** | **25.2** | **1.533** | **1.20–2.03** | **0.233** | *(≈5.1 derived)* | n/a | **7.07** |

Pooled over all 506 ref chunks: duration **median 0.867 s, p10 0.533, p90 1.301, mean 0.896, min 0.234, max 2.133**; pooled word-chunk count **median 2, p10 1, p90 4, mean 2.50, max 5**; pooled gaps (n = 494) **median 0, p90 0, max 0.266**; direct-swap boundary fraction 99.8%. `[measured]`

### 4.2 Findings and old-claim corrections

- **Onset:** all 12 sampled refs have captions on screen **by 0.10 s** (median 0.033 s; 4 at frame 0, 7 at frame 1 [0.033 s], 68QZ at frame 3 [0.100 s]). No 1–3 s delayed first caption exists in this sample. This corrects the old 1 fps-sheet onset claims ("first caption at 1–3 s in some: `l6wc3` 1 s, `8H` 3 s, `ku7` 2 s"): `8H` frame 0.033 has "The teacher", 0.634 "gave her", 1.201 "the test" (visible 0.63–2.13 s as the four-word line "gave her the test" until 2.13 s "telling the class"); its 1 s tile already showed "gave her the test", so the old "3 s" was a misread/mismatch of tile vs caption onset, not a tile-rounding artefact (round-1-B already corrected 8H to 1 s). `l6wc3` frame 0.033 already has "If you go into an" (its 1 s tile showed it); `68QZ` at 0.1 s has "The hawk lands". The frame-level ≤0.10 s onset is the value that supersedes the old 0–2 s tile claim. `[measured]` + `[interpretation]`
- **Continuity:** captions are a continuous burn-in track from onset to within 0–0.8 s of the end: presence fraction 98.2–100%, direct swaps 99.8%, no true blank between chunks (the single 0.27 s 8H gap is a detector drop-out, see §1.4). 8/12 clips clear the caption 0.33–0.80 s before the final frame (median 0.37 s); 4/12 (`XJdp`, `ltCg`, `8H`, `rQ64`) hold the last caption through the final frame (clear = 0.00 s). No clip has an end card after a long caption-free tail. `[measured]`
- **Chunks vs words:** 506 detected chunks over 1267 words; all 1267 JSON words map into the detected chunks by midpoint (100% coverage — near-definitional because the chunks partition the spoken span, so this is a consistency check on presence/continuity, not independent validation of segmentation). Word-chunk median 2 (mean 2.50, p90 4, max 5), chunk durations median 0.87 s. Segmentation validation rests on boundary alignment to Whisper word starts (62.1% within 0.10 s, 78.9% within 0.15 s, median |err| 0.072 s, p90 0.206 s) and the two caption sheets; because ASR word starts are themselves ±0.05–0.15 s uncertain, this is consistent with **phrase-level chunking** (1–5 words, 2–3 typical) that is re-timed to speech, not strict per-word single-word captions and not Whisper clause segments. The old 03/05 "2–4 words, 0.65–1.15 s, 36–42 chunks for 40 s" is close on words per chunk but too long on chunks and too few chunks/min (measured 66.7 chunks/min median; min–max 59.1–70.5, p10–p90 62.2–70.4; 36–42 chunks over 44.8 s = 48–56/min). Updated implied targets: for 134 words at 2.5 words/chunk → **~50–54 chunks**, each ~0.8–0.95 s; at 40 s duration → **~42–45 chunks**. `[measured]` + `[interpretation]`
- **Why captions look "word-by-word" on old tiles:** old contact sheets sampled 1 s and caption chunks last ~0.87 s, so nearly every tile catches a different chunk; frame-level tracking shows phrase chunks that swap instantly and can remain on screen across a full camera reframe.

### 4.3 Typography, geometry, colours (480×854 refs)

| property | 2026 refs measured | Film 003 measured |
|---|---|---|
| lines per chunk | 1 line in all 506 detected chunks (component rows single group; no two-line detection in band) | 1 line lower-band; final 2-line end title excluded |
| block centre y | **0.7746–0.7840 H** per-clip medians; overall median **0.7840** (77.46–78.40% H); per-frame centre stable within ~0.004 H of the clip median | **0.7722** (77.2% H); p10–p90 0.7699–0.7722 |
| fill-only glyph height | **2.22–2.58% H** clip medians (median 2.22%; ~19–22 px at 854); row-thresholded white-fill extent, conservative for ascenders/descenders | **1.17% H** (~10 px at 854) |
| outline-inclusive envelope (capped ±3 px/side) | **2.93–3.16% H** clip medians (**median 2.93%**; ~25–27 px at 854); detector extends the fill extent by up to 3 px above and below (fill + ≤6 px at 854 ≈ ≤0.7% H), so soft shadow beyond 3 px is not captured | **1.76% H** (~15 px at 854; same ±3 px cap) |
| width | clip median **42.5–55.2% W** (median 48.4%); per-frame p10–p90 varies with word length (l6wc3 35–65% W; 8H 36–72% W) | clip median **45.4% W**; p10–p90 29–63% W |
| horizontal alignment | centred | centred |
| fill colour (median RGB) | white: **(255,254,255)** l6wc3, **(255,255,253)** 8H, **(255,255,255)** other 10 clips — i.e. ≥253 per channel / pure white except 1–2 levels at 854 | **(221,223,204)** — warm off-white, low-contrast over cream paper; p10 (170,184,171) |
| outline/shadow colour | near-black outline; clip median dark-sample RGB 7–45 / 5–37 / 1–38, typical **≈(17,14,14)**; p90 up to ~80 (soft shadow/antialias); no box, no highlight | dark sample median **(47,28,29)**, p10 (14,9,8), p90 (95,70,72); soft blur/shadow rather than crisp black stroke; opacity fades observed at chunk edges |
| style | white extra-bold/condensed grotesque sans, black outline + soft shadow, no box/highlight/karaoke; instant swap (no per-chunk opacity ramp detected) | same broad lower-third grammar but smaller, softer/low-contrast, 1.53 s chunks with fades |

Note: the outline-inclusive envelope is capped at 3 px per side at 854, so "stroke" and "soft shadow" cannot be cleanly separated at this resolution; the reliable number is **glyph height including the outline-inclusive (capped ±3 px) envelope = 2.9–3.2% H (median 2.93%)**. This reconciles audit F-B2 (2026 target ≈3.0–3.4% incl. stroke, ~2.66% white fill from 14 tiles) and does **not** support the 4.5–6% spec in 03/05. `[measured]` + `[interpretation]`

Film 003 caption fade: at 4.8–5.2 s ("AI is part of why.") the caption drops to near-background contrast before vanishing; our white-threshold detector records the offset at 4.93 s and misses the ~0.2 s opacity tail (so Film 003 effective display is slightly longer than measured 1.53 s median). Film 003 gaps (median 0.233 s, p90 1.53 s) and 0% direct swaps are real; lower-band captions are absent for the final 7.07 s while the two-line end title occupies the tail. `[measured]`

---

## 5. Lighting / exposure over time

| id | mean brightness | p10–p90 (10 fps) | span p95–p5 | min–max | CV | white-flash spikes (t, luma dev, frames) | black spikes (count, durations) | fade ramps (n / times, kind) |
|---|---:|---|---:|---|---:|---|---|---:|
| `l5sMyR89wBE` | 87.2 | 50–138 | 111.2 | 23.8–166.2 | 0.40 | 0 | 1 (2 fr, 25.63 s, −32) | 0 |
| `N0YLXIQ9wVI` | 140.8 | 116–161 | 50.5 | 86.2–165.4 | 0.11 | 0 | 1 (2 fr, 13.98 s, −32) | 0 |
| `XJdpCq0ZOLo` | 184.1 | 133–224 | 103.8 | 9.1–239.1 | 0.22 | 0 | 4 (1–5 fr; 10.87, 11.33, 12.33, 27.07) | 3 (15.50–16.50 out, 16.53–17.13 in, 31.40–32.40 from white) |
| `ltCg_3LlvkU` | 93.4 | 54–128 | 94.6 | 31.1–170.4 | 0.30 | 1 (9.10 s, +35, 1 fr) | 1 (2 fr, 5.53 s, −54) | 0 |
| `68QZgeWnMYo` | 125.0 | 113–139 | 29.7 | 102.4–181.6 | 0.08 | 1 (13.38 s, +43, 3 fr) | 0 | 0 |
| `GwgYkoaKcGI` | 89.5 | 62–122 | 73.2 | 2.0–167.6 | 0.28 | 0 | 1 (2 fr, 9.48 s, −53) | 2 (32.30–33.30 out, 33.30–34.10 in) |
| `mCQOfy300tw` | 99.3 | 37–155 | 128.2 | 18.1–162.4 | 0.37 | 0 | 1 (4 fr, 10.04 s, −97) | 4 (0.43–1.44 out, 1.54–2.54 in, 3.24–4.24 out, 7.64–8.24 in) |
| `ku7gilLtrM8` | 84.2 | 40–128 | 97.9 | 21.4–169.2 | 0.40 | 0 | 1 (2 fr, 26.29 s, −43) | 2 (25.33–26.33 out, 26.33–26.63 in) |
| `zHEC3ojOCA0` | 85.6 | 43–130 | 96.8 | 4.4–169.0 | 0.33 | 0 | 2 (3 fr 13.21 s, 1 fr 24.36 s) | 1 (33.57–34.57 in) |
| `8H_kI3jisUc` | 139.4 | 105–179 | 100.3 | 11.4–207.3 | 0.22 | 0 | 1 (3 fr, 27.36 s, −71) | 0 |
| `l6wc3_g3phc` | 143.4 | 105–172 | 81.4 | 45.0–192.5 | 0.19 | 0 | 2 (3 fr 21.29 s, 3 fr 21.99 s) | 0 |
| `rQ64SjmogKg` | 101.1 | 81–124 | 58.5 | 56.6–197.0 | 0.17 | 1 (14.63 s, +32, 1 fr) | 1 (2 fr, 16.33 s, −61) | 0 |
| **Zack median / total** | **100.2** | — | **95.7** | — | **0.25** | **0/clip; 3 total** | **1/clip (mean 1.33); 16 total in 11/12 clips** | **0 median; 12 fade ramps in 5 clips** |
| **Film 003** | **61.9** | 10 fps p10–p90 env. | **125.5** | — | **0.81** | 0 | 0 | **4** (4.90–5.90 out, 28.17–29.17 in, 30.37–31.37 out, 53.60–54.60 in) |

`[measured]` Note: "black spikes" are luma drops >25 below a ±5-frame local median for 1–5 frames (16 total across 11/12 clips; 68QZ has none); white flashes are +25 excursions for 1–3 frames; both are measured at native 30 fps brightness and listed with peak deviation at 10 fps-scale luma. **Fade ramps** are brightness ramps ≥45 luma over 0.2–1.0 s reaching <22 or >235; they are distinct from the 6 brightness-extreme/dark-impact change points in §2.1 (all 6 coincide with black spikes, not with these ramps).

- **2026 pattern:** brightness is **state-switched between setups**, not faded: within-clip p95–p5 spans are large (median 95.7, up to 128.2) because high-key bright rooms alternate with dark/night setups at reframe boundaries, while CV stays moderate (median 0.25) and clips stay individually keyed (means 84–184). `[measured]`
- **White flashes are not a per-cut template:** only 3 clips have a single white flash spike (+32 to +43 luma, 1–3 frames); 9/12 have none. `[measured]`
- **Brief black/impact frames are a recurrent 2026 device:** 16 across **11/12 clips** (68QZ has 0; median 1/clip, mean 1.33/clip; 1–5 frames), often embedded inside a snap reframe (e.g. l6wc3 21.29/21.99 s inside the 21.2–22.1 snap — where the change-point class is `fade`/brightness-extreme; Gwg 9.48 s inside 9.6 zoom; 8H 27.36 s during the 27.53 change; mCQ 10.04 s 4-frame dark; XJdp 12.33 s 5-frame dark) — impact punctuation, not hard cuts. `[measured]` + `[interpretation]`
- **Fade ramps are occasional, not structural:** 5/12 clips have any brightness fade ramp (12 ramps total, 0–4/clip, 0.3–1.0 s to/from black); 7/12 have none. These ramps are separate from the 6 brightness-extreme/dark-impact transitions in §2.1 (different timestamps; only ku7g has both, and its fade ramp 25.33–26.63 s is adjacent to, not identical with, the 26.23 s dark-impact change). Film 003 has 4 ~1 s fade ramps in 4/6 transitions, coinciding with the first four hard cuts, and a much higher CV (0.81) — its "exposure rhythm" is dark-navy ↔ cream paper with black fade ramps; the 2026 refs get contrast from reframing into differently lit sets with rare 1–3 frame black/white hits. `[measured]` + `[interpretation]`

---

## 6. 1080p vignette / lens / post — what this pass does **not** measure

`[unverified]` for all 12 sampled 2026 reference clips: **bloom/halation, depth of field/bokeh, film grain/noise, vignette, chromatic aberration, lens distortion, lens flare, exact motion-blur shutter/kernel, grade/LUT curves, supersampling/AA quality**. Reasons: the refs downloaded for this pass are **480×854, ~30 fps, compressed video-only**; at that resolution the caption outline is 1–3 px and fine grain/DoF blur cannot be separated from compression and upscaling. Film 003 is 1080×1920 so its own fine post can be inspected elsewhere, but it cannot be compared against 480×854 refs on those dimensions. Motion blur is visibly present inside snap reframes on contact sheets (`[interpretation]`), but its shutter angle is not measured. Any bloom/DoF/grain/vignette/outline-thickness numbers in 03 §3.6 / 05 §6.3–6.4 remain house-selected starting values, not measured grammar; a separate 1080p (or creator-supplied) pass is required to validate them. Do not cite this report as evidence for or against those specs. `[unverified]`

---

## 7. Comparison table — old Film 003 vs 2026 Zack sample

| metric | old Film 003 **measured** | 2026 Zack n = 12 **measured** (median; range) | note |
|---|---:|---|---|
| source | 1080×1920, 30 fps, 85.63 s | 480×854, 29.97/30 fps, 12 clips, 28.0–52.6 s, total 457.6 s | resolution/fps differ |
| all setup/composition changes / min | **4.2** (6 changes) | **31.9** median (p10–p90 26.7–35.6; range 26.0–39.5) | triangulated 30–35; one change per ~1.1–1.9 s per clip |
| hard cuts / min | **4.2** (6 cuts) | **0.0** median (mean 0.42; max 3.4; 3 total across 12 clips) | pooled hard cut rate 0.39/min over 457.6 s |
| hard-cut share of changes | **100%** | **1.3% pooled** (median 0%; only 2/12 clips have any) | non-hard continuous share 0% vs 98.7% pooled |
| continuous camera-reframe share | **0%** | **98.7% pooled** (median 100%; 95.8% pure `fast_reframe` + 2.5% brightness-extreme/dark-impact + 0.4% dissolve) | 2026 transitions are blurred snap zoom/pan, not cuts; the 6 brightness-extreme/dark-impact transitions are not fade ramps |
| inter-change interval | median **8.43 s** (p10–p90 4.05–23.28) | pooled median **1.40 s** (p10–p90 0.70–3.70); per-clip medians 1.10–1.90 s | 25.7% intervals <1 s; 16.2% >3 s |
| camera-move share of transitions (type) | 0% | 98.7% non-hard continuous | same row as above, requested label; 95.8% pure fast reframe |
| optical-flow camera-share index (custom Σglobal/[Σglobal+Σtrimmed local], not raw-energy decomposition) | 0.465 (excl. trans. 0.460) | **0.606** median (excl. trans. 0.609; p10–p90 0.546–0.637) | affine inliers 0.85 vs 0.49 |
| raw motion | **3.0 %H/s** (1.45 work-px/step) | **28.3 %H/s** median (22.3–29.9; 13.57 work-px/step; range 19.7–34.9) | 9.4× gap |
| robust motion excl. transitions | **2.45 %H/s** | **21.7 %H/s** median (14.8–24.7) | 8.9× gap |
| robust motion 10%-trimmed | **1.83 %H/s** | **21.1 %H/s** median (15.0–24.2) | 11.5× gap |
| local residual motion | **1.21 work-px/step** (2.5 %H/s) | **8.80 work-px/step** median (18.3 %H/s; 7.3–9.5 px) | 7.3× gap |
| cut/transition spike share of motion energy | 0.204 | **0.376** median (0.272–0.561) | transitions = 2.0% vs 19.1% of steps |
| first caption delay | **1.30 s** (0.36 of 0–2 s covered) | **0.033 s** (0.000–0.100; 0.983 of 0–2 s covered) | 4 refs onset at frame 0, 7 at 0.033 s, 1 at 0.10 s |
| caption present fraction / tail | 66.2%; clears **7.07 s** before end | 98.9% median; clears 0.37 s median (0–0.80 s; 4/12 to final frame) | no 7 s caption-free end card in refs |
| caption chunks / min | 25.2 (36 chunks) | **66.7** median (min–max 59.1–70.5; p10–p90 62.2–70.4); 506 chunks total | ~2.6× faster |
| chunk duration | median **1.53 s** (p10–p90 1.20–2.03) | **0.867 s** pooled median (p10–p90 0.53–1.30; per-clip medians 0.77–0.98) | ~1.8× shorter |
| gap between chunks / direct swaps | 0.233 s median (p90 1.53, max 1.67); 0% direct | 0.00 s median (p90 0; max 0.266); 99.8% direct | refs are a continuous track |
| words per chunk | ≈5.1 derived (185 script words / 36 chunks; no word timings) | **2 words** pooled median (p10 1, p90 4, mean 2.50, max 5); per-clip median 2–3 | 1267/1267 midpoint mapping (consistency check on continuity, not independent segmentation validation); segmentation rests on boundary alignment + sheets |
| caption centre y | 77.2% H | **78.4% H** median (per-clip 77.46–78.40%) | 1 line |
| caption fill height | **1.17% H** | **2.22% H** median (per-clip 2.22–2.58%) | ~1.9× smaller in Film 003 |
| outline-inclusive caption height (capped ±3 px/side at 854) | **1.76% H** | **2.93% H** median (per-clip 2.93–3.16%) | matches audit ~3.0–3.4% target, not 4.5–6% |
| caption fill / dark colours | (221,223,204) warm off-white / (47,28,29) soft dark | white **≥(255,253,255)** (pure white 10/12; l6wc3 (255,254,255), 8H (255,255,253)) / near-black outline ≈(17,14,14) + soft shadow | Film 003 low-contrast, fades at chunk edges |
| brightness mean / span p95–p5 / CV | 61.9 / **125.5** / **0.81** | 100.2 / **95.7** / **0.25** (span range 29.7–128.2) | Film 003 darker with larger swing relative to its mean |
| white flashes | 0 | 3 spikes across 3 clips (median 0/clip; +32–+43 luma, 1–3 fr) | not a per-cut template |
| black/impact spikes | 0 (dark holds are sustained) | 16 across 11/12 clips (median 1/clip, mean 1.33/clip; 1–5 fr; ~2.1/min) | often inside snap reframes; all 6 brightness-extreme/dark-impact transitions of §2.1 coincide with these |
| fade ramps | 4 in 85.6 s (2.8/min), ~1 s each, at 4 first cuts | 12 across 5/12 clips (median 0/clip, mean 1.0/clip; ~1.6/min), 0.3–1.0 s | separate from the 6 brightness-extreme/dark-impact transitions; refs use fade ramps sparingly |
| post/lens (bloom, DOF, grain, vignette) | not compared | not measured | §6 `[unverified]` |

---

## 8. What Film 003 must change (implication list for 05; S5 integrates)

Priority-ordered, each with a target derived from the measured 2026 sample. Numbers assume a 40–45 s film at ~2.9–3.1 wps (~120–135 words); "refs" = this 12-clip sample. All targets are `[interpretation]` from `[measured]` data.

1. **Rebuild the edit grammar around continuous snap reframing, not hard cuts.** Target **~30–35 composition changes/min** (40 s → **20–23**; 44.8 s → **22–26**), with **≥95% of changes as continuous camera moves** (0.1–0.4 s snap zoom/pan/whip with motion blur inside the 3D set) and **hard cuts ≤1–2 per 40 s (0–9%, ideally 0–1)**. Current Film 003: 4.2/min, 6/6 hard cuts (100%), 8.4 s median hold. The old blueprint's 16 setups/40 s (24/min) is too sparse and its "0 hard cuts required, 2–3 optional" is directionally right on cuts but misses that virtually *every* setup change is a camera move; raise to 21–25 setups/changes over 40–45 s, each transition a designed snap move (not a crossfade/cut). `[interpretation]`
2. **Kill the 1 s black fade ramps at cuts.** Only 5/12 refs use any brightness fade ramp and 0/12 fade at most changes; refs cut/reframe into differently lit sets directly. (The 6 brightness-extreme/dark-impact transitions in §2.1 are separate: 1–5 frame black spikes inside snap reframes, not 1 s fades.) Film 003's four 1 s fades (4.9–5.9, 28.2–29.2, 30.4–31.4, 53.6–54.6 s) at its first four hard cuts are the exact opposite of the 2026 pattern. Shorten/remove fades (if used at all: ≤0.3–0.5 s, 0–1 per film). `[interpretation]`
3. **Break the 22–23 s quiet stretches into ~1.1–1.9 s composition beats.** Current inter-cut intervals include 22.0 s and 21.75 s stretches (detected shot segments 5.5, 22.0, 2.0, 21.75, 8.0, 5.0, 21.38 s; 3/7 segments ≥10 s = 43%, 76% of runtime; p90 23.28 s; 6 changes in 85.6 s). Refs: 26% of intervals <1 s, 68% <2 s, only 16% >3 s. Every setup should have an active camera move (push/orbit/snap) and 1–2 changing props/FX, then a 0.15–0.4 s snap to the next setup; avoid locked holds longer than ~2 s. `[interpretation]`
4. **Make captions a continuous, instantly swapped, phrase-level track from frame 0–1.** Targets: first caption by **≤0.1 s** (refs: 0.000–0.100 s; Film 003 1.30 s); caption present **≈98–100%** of duration from onset (Film 003 66.2%); **0 gaps/fades** between chunks (Film 003 gap median 0.23 s, p90 1.53 s, 0% direct swaps); last caption clears **0–0.8 s** before end or holds to final frame (Film 003 7.07 s tail with end title). Drop the 1.3 s cold-open without caption and the fade-in/out opacity of captions. `[interpretation]`
5. **Retune chunk cadence and word grouping.** Targets: **~65–67 chunks/min** (Film 003 25.2); chunk duration **median ≈0.85–0.90 s, p10–p90 0.5–1.3 s** (Film 003 1.53 s, 1.2–2.0 s); **1–5 words per chunk, median 2, mean 2.5, p90 4** (Film 003 ~5.1 derived). For 134 words → **~50–54 chunks** over 44–46 s (not 36–42 chunks of 3–4 words); for 40 s → ~42–45 chunks. Swap instantly on phrase boundaries aligned to spoken word onsets (allow phrase starts 0–0.1 s before/after the word; do not fade). Update 05 §6.4 / audit F-C11 chunk arithmetic to ~48–54 chunks for 134 words (this exceeds their 45 s hard cap unless chunk duration is 0.83–0.9 s; expected duration = 134/2.5 × 0.87 ≈ 46.6 s; if 45 s is fixed, average 2.9 words/chunk = ~46 chunks, still above 36–42). `[interpretation]`
6. **Increase caption glyph size ~1.9× and keep white + black outline + soft shadow.** Targets: fill glyph height **2.2–2.6% H** (e.g. at 1920 H: 43–50 px fill, ~57–61 px incl. envelope); outline-inclusive envelope capped ±3 px/side at 854 **2.9–3.2% H (median 2.93%)**; centre y **77.46–78.40% H** (current 77.2% is fine); one line; centred; white **≥(255,253,255)** fill (pure white), near-black outline plus soft shadow; no box/highlight. Current Film 003 1.17%/1.76% fill/envelope, warm off-white (221,223,204), soft contrast, fading — all need changing. Update 03/05 from "4.5–6% glyph height" to the measured ~2.2–2.6% fill / ~2.9–3.2% incl. outline; old caption "3–4%" line should be corrected too. `[interpretation]`
7. **Raise motion energy ~9× and build camera motion into every setup.** Targets: raw dense flow **~28 %H/s** median (robust excl. transitions **~22 %H/s**; 10%-trimmed **~21 %H/s**) vs Film 003 3.0 / 2.45 / 1.83; local residual **~8–9 work-px/step** at 270×480 vs 1.2; custom camera-share index **~0.60** vs 0.46 (affine inliers 0.49 vs 0.85 — report both, do not treat camera-share as raw-energy share); **~19% of 0.1 s steps** should be transition motion carrying **~38% of transition-step raw flow energy** (Film 003 2% / 20%). Practically: give each setup a continuous slow push/orbit/drift (not locked-off) and make ~every 1.4 s a 0.2–0.4 s snap zoom/pan/whip (scale change/translation, not just cut). `[interpretation]`
8. **Re-key lighting like a state-switched 3D set, not a fade sequence.** Refs: brightness mean median **100** (84–184), p95–p5 span **~96** (30–128), CV **~0.25**; Film 003 mean 62, span 126, CV 0.81. Avoid whole-clip darkness/low-key monotony; use bright/clean sets contrasted with 1–2 dark/night setups at reframe boundaries; keep the measured span by alternating high-key and low-key setups rather than ramps. Add **~1 brief black/impact frame per clip (1–5 frames, inside a snap transition)** and **0–1 white flash spike per clip** (refs: 16 black spikes across 11/12 clips, 3 white flashes across 3/12 clips); do not flash white on every cut. `[interpretation]`
9. **End on the final image + caption, not a 7 s caption-free end card.** 2026 refs have no logo/end card; 8/12 clear the caption 0.33–0.80 s before the final frame, 4/12 hold it to the last frame. Film 003's 7.07 s lower-band-caption-free tail (two-line end title) is 8–20× longer than the refs' caption clearing. Trim the tail to ≤0.8 s, hold the final caption through the last image or clear ~0.4 s before; remove the separate end-title hold unless deliberately kept as a house exception. `[interpretation]`
10. **Do not claim 1080p bloom/DOF/grain/vignette from this pass.** Keep those as house-selected starting values; only the motion/caption/brightness targets above are measured. `[unverified]`

---

## 9. Gaps, uncertainties and what to do next

- **Sample:** n = 12 of **24 eligible narrated 2026 clips** (25 2026 uploads in `data/zack`, including untranscribed/ASR-failed `fRB508Qj3eQ`; 56 total in `data/zack`); purposive mix skewed to Dec 2026 and includes one 0.19 M-view clip. Per-clip values are tight (changes/min 26–40, caption durations 0.77–0.98 s, centre 77.46–78.40%), so the medians are likely stable, but a full 24-narrated-clip 2026 pass would tighten tails and catch exceptions. `[interpretation]`
- **True change rate uncertainty:** appearance change-points miss gentle dissolves in continuous-motion clips (68QZ: 26.6 vs hold 34.2/min); held-composition clustering can overcount fast back-to-back reframes that still have a brief hold. Treat **32 ± 4 changes/min** as the bracket; report method range alongside the headline if S5 needs a single number.
- **Hard-cut classification:** strict test deliberately avoids calling blurred single-frame spikes hard cuts; if any 2026 snap move has a one-frame cut-like jump with quiet neighbours it would be counted hard (only XJdp 27.07 s and ltCg 26.57 s / 31.17 s passed; **all three are rows on retained sheets** — `cuts_XJdpCq0ZOLo.jpg` and the refreshed `cuts_ltCg_3LlvkU.jpg`, whose rows force-include every hard cut and every brightness-extreme/dark-impact change point, with remaining rows an evenly spaced subsample up to 14). Sheets also produced for the other brightness-extreme clips (`mCQ`, `ku7`, `zHEC`, `8H`, `l6wc3`); Film 003 has all 6 cuts (6 ≤ 14). A human frame-by-frame audit of all 238 change points was not done. `[measured]` + `[interpretation]`
- **Word timing alignment:** boundaries are compared to Whisper `word_timings` (small.en) from `data/zack`; 62.1% within 0.10 s / 78.9% within 0.15 s, median error 0.072 s. This does not prove caption-vs-audio sync (ASR word starts have their own jitter and captions may lead/lag). Text content was not OCR'd; chunk word counts rely on midpoint mapping (100% coverage, a near-definitional continuity check). `[measured]` / `[unverified]` for sub-0.1 s caption lead.
- **Caption detector blind spots:** 480×854 compression, low-contrast/white-on-white scenes (mitigated with component filtering), short 1-word captions near threshold, and Film 003's low-opacity fade tails. One 8H gap of 0.27 s is a false dropout; no other gaps. Film 003 fade tails add ~0.2–0.3 s to its effective caption display, not reflected in median 1.53 s. `[measured]` + `[unverified]` exact fade curves.
- **Flow:** 10 fps DIS at 270×480; transition-window flagging uses change-point intervals (±0.06 s), so step flags can include neighbouring hold steps; robust-excluding-transitions numbers are therefore slightly conservative (removing a bit of hold energy too). Affine camera model cannot represent 3D parallax/zoom; inlier fraction captures this only crudely. No 1080p-native flow pass on refs (not available without full-res download). `[measured]` + `[interpretation]`
- **Not measured at all:** bloom/halation, DOF/bokeh, grain, vignette, distortion, lens flare, motion-blur shutter angle, exact font family/weight/tracking, colour grade, music/SFX, on-screen in-world text timing, end-card presence beyond lower-band caption clearing. These remain `[unverified]`; a 1080p (ideally 1080p+) reference pass on a few clips + 1080p caption-crop calibration is the next step if 05 needs post specs. `[unverified]`

---

### Evidence map

- `scripts/s7_cuts.py` → `data/analysis/s7_cuts.json` (change-points, classes, intervals, holds, episodes, tile jumps, JSON match, brightness/flashes/fades, 10 fps series).
- `scripts/s7_captions.py` → `data/analysis/s7_captions.json` (per-clip summaries, chunks, events, geometry/colour, presence series).
- `scripts/s7_flow.py` → `data/analysis/s7_flow.json` (per-clip optical-flow summaries + per-step series/flags).
- `scripts/s7_summarize.py` → `data/analysis/s7_summary.json` + `data/analysis/s7_manifest.json` (per-clip merged rows, Zack aggregates, pooled stats).
- `scripts/s7_validate.py` → `data/raw_s7/sheets/cuts_{l6wc3_g3phc,8H_kI3jisUc,GwgYkoaKcGI,ltCg_3LlvkU,68QZgeWnMYo,film003,XJdpCq0ZOLo,l5sMyR89wBE,rQ64SjmogKg,mCQOfy300tw,ku7gilLtrM8,zHEC3ojOCA0}.jpg` and `captions_{l6wc3_g3phc,8H_kI3jisUc}.jpg` (manually inspected for §1.4; sheets force-include all hard cuts and all brightness-extreme/dark-impact change points, then fill up to 14 rows with evenly spaced other changes).
- `scripts/s7_download.py` → `data/analysis/s7_manifest.json`; raw mp4s in `data/raw_s7/` deleted after extraction.

---

## Revision log

**25 Dec 2026 — Round-2 audit fixes (this pass; only this document, the three S7 script docstrings/validation-sheet selector below, and refreshed validation sheets were changed; no other study docs edited).**

- **R2-A1 (fRB508Qj3eQ mislabelled silent):** Scope and §1.1 now call `fRB508Qj3eQ` **untranscribed / ASR-failed, presenter on camera, narration unverified** (not a "silent outlier"). Sample counts corrected per R2-A4: **25 2026 uploads, 24 narrated/eligible**; n = 12 of 24 eligible (12 not selected). §9 updated to 24 eligible / 25 uploads.
- **R2-A4 (sample counts):** fixed "24 2026 clips / 23 eligible" → "25 2026 uploads / 24 narrated eligible" in §1.1 and §9; also corrected Film 003 quiet-stretch wording in §8 #3 to the measured 3/7 ≥10 s (43%, 76% runtime; segments 5.5/22.0/2.0/21.75/8.0/5.0/21.38 s).
- **R2-B3 (transition class label & black-spike counts):** renamed the 6 `fade`-class change points throughout TL;DR #1/#3, §1.3, §2.1 table/class counts, §5 note/bullets, §7 and §8 #2 as **brightness-extreme / dark-impact transitions** (class key `fade` in JSON noted explicitly); documented that all 6 coincide with black/impact spikes (ltCg 5.50/5.53; l6wc3 21.22/21.29,21.99; 8H 27.53/27.36; ku7g 26.23/26.29; mCQ 10.11/10.04; zHEC 13.31/13.21) and are distinct from the **12 fade ramps in 5/12 clips** reported in §5. Pooled split now stated as 98.7% non-hard continuous = 95.8% pure fast reframe + 2.5% brightness-extreme/dark-impact + 0.4% dissolve. Black spikes corrected to **16 across 11/12 clips** (68QZ=0); median verified against `s7_summary.json` = **1.0/clip** (mean 1.33/clip, p10 1, p90 2, range 0–4; not 1.5).
- **R2-B5 (caption cadence range & envelope median):** chunks/min ranges now labelled **min–max 59.1–70.5, p10–p90 62.2–70.4** in TL;DR #8, §4.2 and §7; outline-inclusive envelope median corrected **2.95% → 2.93%** in TL;DR #9, §4.3 table/note, §7 and §8 #6 (range 2.93–3.16%; fill median 2.22%).
- **R2-B8 (numeric/wording hygiene, items 1–10):**
  1. "every 2026 clip" → **all 12 sampled 2026 clips** (TL;DR #7; §6 "all 12 sampled 2026 reference clips").
  2. Motion multiple → **~9.4× raw; 7.3–11.5× robustly** (residual 7.3×, excl-trans 8.9×, 10%-trimmed 11.5×).
  3. JSON cuts per clip → **median 19.5/clip** (sorted 14,14,17,18,19,19,20,22,22,22,23,28).
  4. 1 fps onset explanation corrected: 8H's 1 s tile already showed "gave her the test" (on screen 0.63–2.13 s) while "The teacher" is at 0.033 s — old "3 s" was a misread/mismatch, not tile-rounding; frame-level ≤0.10 s onset supersedes the old claim.
  5. 1267/1267 word mapping re-labelled a near-definitional **consistency check** on presence/continuity, not independent segmentation validation; segmentation evidence = boundary alignment (median 0.072 s, p90 0.206 s, 62.1% ≤0.10 s, 78.9% ≤0.15 s) + caption sheets.
  6. Camera-share wording: `camera_energy_share` is a **custom Σglobal/[Σglobal+Σtrimmed local] magnitude index**, not a decomposition of raw flow energy; affine inlier fraction (0.485 vs 0.846) is the stricter affine-fit measure. Renamed table columns and added §3.1/§3.2/§3.3 notes.
  7. Validation traceability: `s7_validate.py` now force-includes **all hard cuts and all brightness-extreme/dark-impact change points** in every sheet; ltCg raw re-downloaded, sheet `cuts_ltCg_3LlvkU.jpg` regenerated with **26.57 s and 31.17 s** hard cuts (plus 5.50 s dark-impact) as rows; refreshed sheets for XJdp, mCQ, ku7g, zHEC, 8H, l6wc3; Film 003 sheet already has all 6 cuts; updated §1.4, §9 and evidence map; raw mp4s deleted again.
  8. Code hygiene: `s7_flow.py` docstring corrected to **DIS (PRESET_MEDIUM) + RANSAC estimateAffine2D** (was stale Farneback/IRLS/Cauchy); `s7_captions.py` docstring states the **±3 px/side capped outline-inclusive envelope (fill + ≤6 px at 854)**; all `07` envelope mentions now say "outlined-inclusive envelope capped ±3 px/side" as the measured quantity (soft shadow beyond 3 px not captured).
  9. F-A1 regression fixed (see R2-A1 above).
  10. Fill colour no longer "pure white in every clip": clip medians are (255,254,255) for l6wc3, (255,255,253) for 8H, (255,255,255) for the other 10 — now stated as **≥(255,253,255) / pure white 10/12** in TL;DR #9, §4.3, §7 and §8 #6.
- **Figure check unchanged:** all headline numbers otherwise reproduce `s7_summary.json`/`s7_cuts.json`/`s7_captions.json`/`s7_flow.json`; no measurement JSON was regenerated in this text-only fix pass (only the ltCg/other validation sheets were redrawn from raw frames re-downloaded briefly and deleted).
