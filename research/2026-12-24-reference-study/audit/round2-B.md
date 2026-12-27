# Round-2 Audit B — adversarial verification of revised visual / motion / caption research and its translation into `05`

*Independent auditor R2-B, 25 Dec 2026. I did not write or fix any study doc. No study docs, data or scripts were edited; only this file was added. Verification is from `03` (updated), new `07`, `05` (round-2 rewrite), `06`, the `s3_*`/`s7_*` JSONs, `data/ours/film003_video.json`, `scripts/s3_*`, `s5_draft_check.py`, `s7_*`, the contact sheets/crops and the S7 validation sheets.*

---

## Verdict

| Doc | Verdict | Severity counts |
|---|---|---|
| `03-zack-picture-motion.md` (updated) + new `07-frame-level-motion-captions.md` + `05` visual/motion/caption sections (§4 timing, §6.1–6.5) | **PASS WITH MINOR FIXES** | **0 High/Major unresolved · 3 Medium · 8 Low** across 11 findings (`R2-B1`–`R2-B11`) |
| `06-zack-sound-music-sfx.md` / `05` §7 sound | **sane — no errors in measured claims**; two minor proposal/gate issues only (in `R2-B11`) | — |

**All seven round-1-B High findings (F-B1…F-B7) and the central missed-topic issues are resolved in substance.** No blocking measurement or spec error remains. The remaining fixes are: two spec-arithmetic/label problems in `05` §6.2/§6.5 and transition-class labels (`R2-B1`–`R2-B3`, Medium), plus numeric/editorial slips and a documentation-reconciliation gap in `03` (`R2-B2`, Medium; the rest Low). Nothing in the final build spec is impossible once `R2-B1` is fixed.

---

## Chronology / evidence inspected

- **JSON recomputation:** `s7_summary.json` (aggregate, pooled, all 13 rows), `s7_cuts.json` (all change points/classes/labels/matches), `s7_captions.json` (all 12+1 summaries), `s7_flow.json` fields; `s3_picture_stats.json` (`by_era`, `ours_vs_zack`, `ours_robust_motion`, `q2026`, `gate_pass_2026`, `robust_motion_by_era`), `s3_sheet_changes.json` (`by_era`, `ours`, `zack_all`), `s3_setups.json`, `s3_caption_metrics.json`, `s3_transcode_bias.json`; `data/ours/film003_video.json`; `s6_loudness.json` / `s6_summary.json`; ran `scripts/s5_draft_check.py` (read-only).
- **Ran no downloads/transcodes.** Raw S7 MP4s and S6 WAVs are absent by design; validation relies on the retained sheets + JSON.
- **Validation sheets viewed (native):** `cuts_film003.jpg`, `cuts_l6wc3_g3phc.jpg`, `cuts_GwgYkoaKcGI.jpg`, `cuts_ltCg_3LlvkU.jpg`, `cuts_68QZgeWnMYo.jpg`, `cuts_rQ64SjmogKg.jpg`, `captions_l6wc3_g3phc.jpg`, `captions_8H_kI3jisUc.jpg`.
- **Contact sheets viewed (native):** `film003`; 2026: `l6wc3_g3phc`, `8H_kI3jisUc`, `bxVmMexAjII`, `Wan3zZ2efH0`, `ku7gilLtrM8`, `ltCg_3LlvkU`, `68QZgeWnMYo`, `l5sMyR89wBE`; 2023–25: `KpxhAYKfZFE`, `ghxXzW2A1E8`, `tZMSO9Im3f0`; 2022: `28tsWUtJP7U`, `dEkugqcKW50`, `KpB_yOJcsmg`, `qKP5dQVvCfA` (16 sheets, 11 of them 2026).
- **Crops viewed:** `28tsWUtJP7U_t4-7-34-51`, `dEkugqcKW50_t8-34`, `KpB_yOJcsmg_t3`, `aqI-PuWGJi0_t15-16-17`, `l6wc3_g3phc_t13`, `bxVmMexAjII_t3-5`, `8H_kI3jisUc_t0-1-2-8`.
- **Limits of this audit:** same as round 1 — validation sheets subsample to 14 change points per clip; raw S7/S6 media are deleted, so claims about events not present in a sheet cannot be re-inspected; caption stroke/shadow cannot be re-measured below 480×854.

---

## Round-1-B major resolution table

| Round-1-B finding | Status in `03`/`05`/`07` | Evidence / residual |
|---|---|---|
| **F-B1** sheet-peak artifact; "new view every 3.2 s"; "peaks flat"; "16 setups inside peak band" | **Resolved** | `03` §2.1/§1.3/§4.2/P0.1 now report raw 1 s tile jumps **47.65/min** (p10–p90 40.3–51.9; 81.6% of seconds; upper-85% 47.37/min; 2022 21.43 → 2023-24 28.2 → 2025 37.8), label local peaks (18.82/min; 19.32/18.82/17.37 at 0.10/0.20/0.30) as saturating/non-edit-rate, and **07** supplies direct frame-level change points: **31.875/min median** (p10–p90 26.65–35.56; 238 changes; 3 independent estimators 31.9/34.6/30.1). "16 = peak band" is explicitly withdrawn (`05` §3.2). `s3_sheet_changes.json`, `s7_summary.json` reproduce. Residual only `R2-B1` (counts in the 17-stage plan). |
| **F-B2** caption glyph 4–6% too large | **Resolved** | `07` frame-level: fill **2.22–2.58% H** (clip medians; median 2.22), envelope **2.93–3.16% H** (median **2.93**, see `R2-B5`), centre **77.46–78.40% H**. `05` §6.1/6.4/6.5 gate fill 2.2–2.8%, envelope 2.9–3.2%, centre 77.5–78.4%; old 1.17%/1.76% / 77.2%; 4–6% removed from `03` §3.6/P0.4. Residual: `03` P0.4 house target still says 2.5–3.5% fill/3.5–4% line box (`R2-B2`). |
| **F-B3** 2022 misread (split-screen, mid/seam captions, meme/title text) | **Resolved** | `03` §2.2/§3.6/§7 row 9 rewritten; crops `28ts`, `dEk`, `KpB`, `qKP` confirm two-panel split (28ts 4/7 s), seam caption ~49% (dEk 8/34 s), mid caption ~50.6% (KpB 3 s), puffy "2003" + "The Titanic…" cards, top-meme text. Residual minor tile slips in `R2-B9`. |
| **F-B4** 05 gates reject 25/25 refs | **Resolved** | `03` §4.2 / `05` §6.1/§6.5 publish point-gate pass counts (0/25 all-10 look, 0/25 all-12), per-metric p10–p90 bands (19/25 each), all-10-band conjunctive 5/25, and replace hard box with **≥7/10 + none below p10 on motion/edge/brightness/raw tile change**; duration excluded as clone gate. Verified in `gate_pass_2026`. Residual: 07-derived gates in §6.5 are not validated this way (`R2-B4`). |
| **F-B5** garbled-text misreads | **Resolved** | "ZACK ON FILMS"/"Bagshew" withdrawn in `03` §2.5/§3.5/§7 row 1/Appendix/§3.4 and `05` row 8; crops show **"ZACK D FILMS"** (`l6wc3` 13 s) and **"TAXI LICENSE AB 12345-005 Bagshaw"** (`bxVm` 3 s); `8H` 8–18 s maths labelled ambiguous; production method unverified. |
| **F-B6** first-caption facts/gate | **Resolved** (in 05/07) | `07` all 12 refs onset ≤0.100 s (4 frame 0, 7 frame 1/0.033, 1 at 0.100; median 0.033); captions_8H sheet shows "The teacher" at 0.03 s and "gave her the test" 0.63–2.13 s; `05` gate **≤0.10 s** (not ≤0.5 s); `03` corrected list (8H 1 s, ku7g 1 s, f4maj 2 s). Residual: `03` still states reference 0–2 s/≤0.5 s house (`R2-B2`). |
| **F-B7** "camera does the editing / never rests"; cut spikes in flow | **Resolved** | `03` §3.2/§4.1 + `05` §6.1 now call flow **gross displacement**; 07: raw 28.26 %H/s, excl-trans 21.74, 10%-trimmed 21.13, local residual 8.80 px/step (18.32 %H/s), camera share 0.609 excl. trans, affine inliers 0.485 (vs old 3.02/2.45/1.83/1.21 px, 0.460, 0.846); transitions = 19.1% steps carrying 37.6% raw motion energy; "camera never rests" moved to `[proposal]`. Residual: `03` still says "no 30 fps pass yet" (`R2-B2`); "camera share" definition wording (`R2-B8`). |
| **F-B8** low-res/compression bias | **Resolved** | `s3_transcode_bias.json`: edge −7.27%, contrast −1.43%, colourfulness −1.67%, motion mean −4.76%, p90 −1.96%, hist_diff +16.3%; `03` §1.3-4/§4/§8-4 and `05` §6.1/6.5 use these and drop "<5% noise". |
| **F-B9** old-film robust motion / percentile | **Resolved** (minor label slip) | `03` §4 + `05` §6.1 add median 0.43, trimmed-98 0.54, excl-cut 0.63; cut-sample share 41.4% (highest of 57; 2026 median 2.6%, max 20.3%). `ours_robust_motion` matches. Label issue: median is 1.8th pctile, not 0th → `R2-B7`. |
| **F-B10** 134-token timing impossible | **Resolved** | New draft verified by `s5_draft_check.py`: 134 tokens, two 0.4 s pauses, 0.6 s tail → 44.63 s at 3.10 wps / 44.91 s at 3.08; hard band 44.4–45.0; 17-stage table ends 44.9; s10 starts 37.5 (83.5%), 21 words unique longest; pace-at-p90 risk is an explicit open question (§10 #2). |
| **F-B11** 16-setup under-specified/over-scoped | **Resolved in substance** | `05` §6.2: **17 stages across ~8 world families**, explicit transition-in per boundary, 0–2 hard cuts ideal/≤5 documented fallback, 11–12-stage fallback, §6.7 laptop budget + hardest-stage look test. Residual arithmetic/gate (`R2-B1`) and a minor count fix (`R2-B6`). |
| **F-B12** last-caption hold house choice | **Resolved** | `07` 8/12 clear 0.33–0.80 s, 4/12 hold; `05` §4.5/6.2/6.4/6.5 allow hold OR clear 0.30–0.45 s; no end card 25/25; `03` §2.5-10/§7 row 20 corrected. |
| **F-B13** multi-set structure, 03/05 contradiction | **Resolved** (one count wrong) | `s3_setups.json`: 8–20 setups (median 13, p10–p90 9.8–15.6), 1–12 locations (median 4, p10–p90 1.4–8); 5 clips ≥15 setups; 3 single-location. `05` §6.1/§6.2 multi-set 17 stages. Error: **15/25** visit ≥3 locations, not 12/25 → `R2-B6`. |
| **F-B14** capability ceiling / hero-mode | **Resolved** | `03` §6 / `05` §6.6: 23/25 viewed 2026 sheets contain human-like characters; only 68QZ (animals) and fRB (hands) none; DCfI/mCQ human claims withdrawn; no-character = minority variant (~2–4/25); all ceilings `[interpretation, untested]`; "verified by optical flow" removed. |
| **F-B15** per-setup lighting unmeasured | **Resolved** | `03` §4.2/P0.3 / `05` §6.3: per-stage bands, coverage shares, warm/cool swing marked `[proposal]` unmeasured; measured anchors clip-level only; weighted stage budget recomputed (I verified **112.1** mean, **58.4%** ≥115, **12.2%** <90, 0% <65). |
| **F-B16** sheet-description errors | **Resolved** (minor residue) | aqI 16 s gold "ZACK D FILMS" title mid-film; 8H 0/1/2/8/16–17 s corrected; Appendix caveat added. Minor residues in `R2-B9` (28ts 51 s is host not map; dEk 18 s not a split). |
| **F-B17** 05 chunk arithmetic at low end | **Resolved (superseded)** | `07` measured 66.7 chunks/min, 2-word median, 0.867 s; `05` gate **48–52 chunks** for 134 tokens/44.9 s = 64.1–69.5 chunks/min, median 0.863–0.935 s, 2.58–2.79 words/chunk — arithmetic checks out. `05` §1 #10/§3.6 explicitly supersede `03`'s 38–42. Residual: `03` still carries 38–42 (`R2-B2`); range mislabel (`R2-B5`). |

### Central "what the study missed" items

| Topic | Status | Note |
|---|---|---|
| 2022 split-screen/PiP + caption placement | **Resolved** | `03` §2.2/§3.6 + crops. |
| Camera-vs-subject attribution; transition mechanics | **Resolved** | `07` §2–§3 (global affine + residual; classes; hard-cut strict test documented, false positives fixed). |
| Character-drama dominance / acting grammar | **Resolved as a documented variant** | `03` §3.1/§6, `05` §1 #6/#14, §6.6, §10 #5; Film 003 explicitly chooses no-character variant. |
| Screen/UI/document-as-set & typography | **Resolved in 03** | `03` §3.1 (screen/UI/document-as-set, UI conventions, readable-text density), §3.6; `05` §6.2 stage 11 monitor UI / stage 8 map, §6.4 typography + in-world chips. |
| Frame-level caption typography/timing | **Resolved** | `07` §4; `05` §6.4/6.5. |
| Set/location count & time jumps | **Resolved** | `s3_setups.json`; one count error R2-B6. |
| Graphic/overlay kinetics & narration sync | **Partially resolved, acceptable open** | Still qualitative (`03` §3.6); `05` makes 7–10 graphic beats a house `[proposal]`, no sync claim. |
| Optical/lens/post (bloom, DOF, grain, vignette) | **Unresolved by design, acceptable open** | `07` §6 explicitly `[unverified]` at 480×854; `05` §6.3 house defaults only. |
| Topic-class grammar beyond palette | **Resolved** | `03` §3.1 six classes. |
| Safe-area / framing specifics | **Resolved** | `03` §3.1; `05` §6.1/6.4 centre 77.5–78.4, widths. |
| Start/end variety; AV sync | **Resolved / mostly** | `03` §2.5-3/§2.5-10; `05`; `06` covers bed/loudness, no confirmed SFX sync (honestly). |

---

## Findings

### R2-B1 — MEDIUM — `05` §6.2/§6.5 composition-change arithmetic and hard-cut/continuous-share gates are mutually inconsistent
- **Doc/section:** `05` §1 #8, §3.2, §6.2 (shared grammar + budget totals), §6.5 "Frame-level composition changes".
- **Claim:** 17 build stages + 7–9 internal reframes/graphics = **24–26 composition changes** over 44.9 s (32–35/min); "every stage carries … ≥1 internal picture change (reframe, snap zoom, graphic pop/draw-on, prop action)" (§1 #8/§6.2); "hard cuts **0–2** ideal … continuous reframes **≥95%**" (§6.5).
- **Found:**
  1. The §6.2 **budget totals enumerate 12 internal changes** (stages 3, 5, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17: "stage 3 whip, 5 flow, 7 pulse/bill inset, 8 pin stagger/labels, 9 count-up/calendar flip, 10 snap reframe at 23.2 s, 12 stack growth, 13 seal, 14 glow, 15 circle/stamp, 16 reflection, 17 bloom"). 17 + 12 = **29 changes = 38.8/min**, above the 2026 p90 35.6/min and outside the 24–26 target. The doc never says which 7–9 of those count.
  2. If every one of the 17 stages really carries a counted internal picture change (as §1 #8/§6.2 require), the total is 17 + 17 = **34 = 45.4/min**, not 24–26. Most stage changes listed (red line draws, disc spin, LED flicker, pin stagger, count-up, calendar flip, seal stamp, glow, reflection, bloom) are overlays/prop actions that **07's change-point detector would not count as composition changes** (24×12 thumbnail edge novelty between 0.3 s windows, min spacing 0.45 s, endpoint dist ≥0.075). Only actual reframes/zooms/whips/large scene changes will register; conversely graphics/prop action is what will drive the `≥40 raw 1 s tile jumps/min` gate. The two gate targets are being fed by the same words ("internal picture change") without distinguishing them.
  3. **"0–2 hard cuts" + "continuous reframes ≥95%" is arithmetically impossible for 2 hard cuts at 24–26 changes**: 2 hard cuts → 22/24–24/26 continuous = **92.0–92.3% < 95%**; only 0–1 hard cut satisfies ≥95% (23/24 = 95.8%, 25/26 = 96.2%). Reference: 3/238 = 1.3% hard; even 1 hard cut at 24–26 changes is 3.8–4.2% (≈3× reference share) — worth recording as a deliberate deviation.
- **Evidence:** `05` §1 #8, §6.2 lines 354/356–376, §6.5 line 402; `07` §2.1 (`n_hard_cuts` 3/238; `class_counts_zack`); `data/analysis/s7_cuts.json` threshold/min-spacing logic (`scripts/s7_cuts.py` lines 280–310, 322–332); arithmetic.
- **Required fix:**
  - In §6.2, name exactly the **7–9 internal *reframes*** (stage + timestamp) that count as composition changes for the 07 detector; move graphic pops/prop actions to a separate "micro-change" column tied to the 1 s tile-jump/quiet-stretch targets (e.g., 1–2 per stage). Recompute the total (17 + N) and state the expected 07 change count/rate.
  - In §6.5 either set hard cuts to **0–1** with ≥95% continuous, or keep 0–2 and restate continuous share as **≥92%**; log any ≥2-hard-cut plan as a documented deviation vs reference 1.3%.

---

### R2-B2 — MEDIUM — `03` is not reconciled with new `07`: its headline "no 30 fps pass yet" and its "Corrected numbers S5 must use" / P0.4 block still prescribe superseded caption/timing/hard-cut targets
- **Doc/section:** `03` §1.3 item 8, §3.2 ("classification needs the 30 fps pass"), §8 item 1, P0.1 ("3–5 hard cuts", "12–16 set-ups … 16/44.8 s"), P0.4 (caption target fill 2.5–3.5%, "line box ≈3.5–4%", "First caption by ≤1.0 s (target ≤0.5 s … 2026 reference observed 0–2 s)", "≈34–42 chunks … 38–42 for ~130-word/44 s … keep ≥38"), and the closing "Corrected numbers S5 must use in 05" block (caption 1.9–2.8%/≈3.0–3.4%, first caption 0–2 s, chunks 38–42 at 0.65–1.20 s, 16 setups/44.8 s = 21.4/min acceptable).
- **Claim / issue:** these numbers were correct against the 1 fps/0.25 s evidence on 24 Dec, but `07` (12 clips, 30 fps) now measures: first caption ≤0.10 s in all 12 refs; 66.7 chunks/min, 2-word median, 0.867 s chunks; fill 2.22–2.58%, envelope 2.93–3.16%; 98.7% continuous reframes / 1.3% hard cuts, 31.9 changes/min; and `05` builds on `07` (≤0.10 s onset, 48–52 chunks, fill 2.2–2.8%, envelope 2.9–3.2%, 0–2 hard cuts, 17 stages). `05` §1 #10/§3.6/§6.4 does say the 03 interim numbers are superseded, but `03` itself still asserts the old ones as "numbers S5 must use", still says "No 24/30 fps frame-level analysis yet… A 30 fps pass over 10–12 representative 2026 clips is the single highest-value follow-up", and still calls the 0–2 s first-caption range the reference observation. A reader building from `03` (§5/P0.4 is the "MUST implement" section) would get captions ~1.7× too large relative to the frame-level range and far too few chunks (38–42 chunks/44.9 s = 51–56/min, below the 2026 p10 62.2/min).
- **Evidence:** `03` lines 67, 190, 356–380, 495, 628–638 vs `07` §0/§4/§2 and `05` §6.1/§6.4/§6.5; `s7_summary.json`; `s3_caption_metrics.json`.
- **Required fix:** add a top-of-doc + P0.1/P0.4/§5.2 + "Corrected numbers" note: *"Frame-level pass S7/`07` (25 Dec) supersedes the caption timing/size/chunk and tempo numbers below; for the build use `05` §6.1/§6.4/§6.5."* Update §1.3-8/§8-1 to state that the 12-clip 30 fps pass has now been done (`07`) and list what remains unmeasured (post/lens, 1080p font, camera-vs-subject at 30 fps beyond affine). Align P0.4 house target to 2.2–2.8% fill / 2.9–3.2% envelope and 48–52 chunks (or explicitly mark them old values); align P0.1 hard-cut guidance to 0–1/≤2.

---

### R2-B3 — MEDIUM — "6 fades (2.5%)" are not fade ramps (they are brightness-extreme/black-impact transitions), and 98.7% is mislabelled "fast continuous" in `05` §6.1
- **Doc/section:** `07` §0 #1, §2.1 table/class counts, §7; `05` §1 #8, §6.1 rows "Composition changes" and "Old fades / flashes".
- **Claim:** pooled class split = 228 fast continuous reframes (95.8%), **6 fades (2.5%)**, 1 gradual dissolve (0.4%), 3 strict hard cuts (1.3%); `05` §6.1: "98.7% fast continuous reframes"; §0 #1/"§5 black spikes 16 in 12 clips".
- **Found:**
  - In `s7_cuts.py`, the change-point class `fade` fires when brightness reaches an extreme (`bri_min < 24` / `bri_max > 235`) within ±0.45 s of the change. All **6** such change points coincide with black/impact spikes, **not** with the `s7_cuts.find_fades()` ramps that `07` §5 reports separately (`n_fades` = **12 ramps in 5/12 clips**, 0–4/clip, with different timestamps):
    - ltCg 5.50 (black spike 5.53 s, −54)
    - l6wc3 21.22 (black spikes 21.29/21.99; fade ramps 0)
    - 8H 27.53 (black spike 27.36 s, −71; fade ramps 0)
    - ku7g 26.23 (black spike 26.29; fade ramps 25.33–26.33 & 26.33–26.63)
    - mCQ 10.11 (black spike 10.04 s 4 fr, −97; its 4 fade ramps are elsewhere: 0.43–1.44, 1.54–2.54, 3.24–4.24, 7.64–8.24)
    - zHEC 13.31 (black spike 13.21; its 1 fade ramp is 33.57–34.57)
  - So "6 fades (2.5%)" in the headline transition split and "fades only 5/12 clips (12 ramps)" in §5/§6.1 are two unrelated measures using the same word; a reader naturally reads "2.5% fades" + "5/12 clips fade" as the same phenomenon. What the 6 actually are: **brief dark/impact-frame transitions inside a snap reframe** (consistent with §5's "black/impact frames are common, 16 in 11/12 clips"), not brightness fade ramps.
  - "16 black spikes in 12 clips" (`07` §0 #11, §5 bullet; `05` §6.1) vs "16 across **11/12** clips" (`07` §7): summed `n_black_spikes` = 16 with **68QZ = 0**, so 11/12 clips.
  - `05` §6.1 says "98.7% fast continuous reframes"; `07` §7 correctly says 98.7% includes 6 fade-class + 1 dissolve, **95.8% pure `fast_reframe`**.
- **Evidence:** `data/analysis/s7_cuts.json` `change_points` types/frames and `fades`/`flash_black_spikes` for each clip; `s7_summary.json` rows (`n_black_spikes`, `n_fades`); `scripts/s7_cuts.py` lines 374–386, 470–507; `07` §7 table; `05` lines 40, 330, 347.
- **Required fix:** rename the change-point class to e.g. `brightness_extreme / dark-impact transition` (not `fade`) in `07` TL;DR #1, §2.1, §7, and `05` §1 #8 / §6.1; say "6 brightness-extreme/dark transitions (2.5%)" and keep fade ramps as the separate 12-in-5-clips measure. Fix "16 in 11/12". Change `05` §6.1 to "98.7% non-hard continuous (95.8% fast reframes + 2.5% brightness-extreme + 0.4% dissolve)". `05` §6.2 "no dissolves / ≤1 short fade" target is unaffected.

---

### R2-B4 — LOW — 07-derived gates in `05` §6.5 are unvalidated house thresholds (reject 1–3/12 refs each), and the edge gate contradicts the "none below p10" rule
- **Doc/section:** `05` §6.1 (Edge density, Raw flow, 10-look count), §6.5 "Measured gates on the rendered picture" rows "Raw flow", "Edge density", "10-look-metric count".
- **Found (applying §6.5 numeric criteria to `07`'s 12 rows):**
  - raw flow 20–30 %H/s: **10/12** pass (N0YL 19.7, l6wc3 34.9 fail; 07 p10–p90 = 22.3–29.9);
  - excl-transition ≥18: **9/12** (N0YL 15.0, ku7g 12.7, ltCg 14.8 fail; p10 14.8);
  - 10%-trimmed ≥16: **10/12** (N0YL 14.0, ku7g 14.6 fail; p10 15.0);
  - local residual ≥7 px: 12/12;
  - camera share 0.55–0.65: **9/12** (N0YL 0.38, mCQ 0.54, rQ64 0.67 fail; p10–p90 0.54–0.66);
  - transition steps 15–29%: **11/12** (ltCg 32% fails); transition energy 27–56%: **11/12** (ltCg 62% fails).
  - Caption 48–52 chunks over 44.9 s is within 07 p10–p90 62.2–70.4/min and is fine.
  - Edge gate "raw ≥0.075" equals the 2026 raw **median** (0.0755), so by construction only ~half the reference clips pass; it is stricter than the "none below p10 (0.0536)" criterion used for the other load-bearing metrics, and the "(upper half of band after accounting for 144p reference bias)" phrase is off because the bias-corrected reference median is ≈0.081, above 0.075.
  - These gates are not validated against the 12 refs the way F-B4 required for the 25-clip look gates, even though §6.1 labels the build targets `[proposal]`.
- **Evidence:** `s7_summary.json` rows/aggregate (raw/excl/trim/local/camera share/trans steps/energy); `03` §4.2; `05` §6.1 lines 332–346, §6.5 lines 404, 408, 406.
- **Required fix:** in §6.5, mark the 07-derived flow/caption rows as **[proposal] house targets derived from 07 medians/ranges**, publish the reference pass counts (10/12, 9/12, …), or set them to the 12-clip p10–p90 (raw 22.3–29.9, excl 14.8–24.7, trimmed 15.0–24.2, camera 0.54–0.66, trans steps 16.6–28.6%, energy 27.2–56.1%). Reconcile edge density: either keep ≥0.075 as an explicit art-direction goal (not p10-based) and say so, or use the p10–p90/count rule (0.054–0.098 raw, bias-corrected median ≈0.081).

---

### R2-B5 — LOW — Caption cadence range mislabelled p10–p90; envelope median is 2.93%, not 2.95%
- **Doc/section:** `05` §1 #10, §3.6 (p10–p90 59.1–70.5); `07` §0 #9, §4.3 table/note, §7, §8 #6 and `05` §1 #10, §6.1/6.4 ("median 2.95%").
- **Found:** `s7_summary.json` `chunks_per_min`: median 66.715, **p10 62.21, p90 70.40**, min 59.07 (8H), max 70.52. So 59.1–70.5 is **min–max**, not p10–p90 (`07` states the range correctly as min–max; `05` adds "(p10–p90 …)"). Glyph envelope clip medians: ten clips 0.0293, XJdp 0.0316, 8H 0.0304 → **median = 2.93%**, not 2.95% (`s7_captions.json`; summary rounds to 0.029/0.03). The range 2.93–3.16% and fill median 2.22% are correct, as are centre (77.46–78.40, median 78.40) and width (42.5–55.2, median 48.4).
- **Required fix:** change `05` §1 #10/§3.6 to "range 59.1–70.5; p10–p90 62.2–70.4"; change "median 2.95%" to "median 2.93%" everywhere (or delete the median; range is the operative number).

---

### R2-B6 — LOW — "12/25 visit ≥3 locations" should be 15/25 (contradicts `s3_setups.json`)
- **Doc/section:** `03` TL;DR line 23, §2.5-4, revision log F-B13; `05` §2 row 6, §6.1 "Setup / location count", revision log.
- **Found:** `data/analysis/s3_setups.json → multi_set_clips_ge3_locations` lists **15** clips (l6wc3, bxVm, HPz6, zHEC, Wan, mCQ, ku7g, aMG, aqI, ltCg, IqXz, 5hmh, l5s, ubVM, rQ64); computing from the `clips` dict gives 15 locations ≥3, 7 with 2, 3 single-location (f4maj, 68QZ, N0YL). Other setup stats (8–20, median 13, mean 12.9, p10–p90 10–16; locations median 4, p10–p90 1–8; 5 clips ≥15 setups) match.
- **Required fix:** "15 of 25 visit ≥3 locations" in both docs; the multi-set conclusion is only strengthened.

---

### R2-B7 — LOW — Robust-motion "0th percentile" overstates the median estimator (it is 1.8th)
- **Doc/section:** `03` TL;DR line 25 ("robust motion is median 0.43 px, trimmed-98 0.54, mean excluding cut samples 0.63 → 0th percentile … (1.8th on raw mean)"); `05` §6.1 row "Old robust motion median / trimmed-98 / excl-cut **0.43 / 0.54 / 0.63 px** → 0th pctile".
- **Found:** `s3_picture_stats.json → ours_robust_motion`: `median_of_series_pctile` = **1.8** (0.433 > only one clip, min 0.372); `trimmed98_mean_pctile` = 0.0 (min 0.88); `mean_excl_cut_pctile` = 0.0 (min 0.952). `03` §4 table itself correctly shows 1.8 for the median row; §4.1 text wisely cites only trimmed/excl-cut for 0th.
- **Required fix:** say "trimmed-98 and excl-cut at 0th percentile; median and raw mean at 1.8th (bottom 2%)". Direction/severity of gap unchanged.

---

### R2-B8 — LOW — `07` minor numeric/wording overclaims and evidence-traceability slips
- **Doc/section:** `07` §0 #5/#7, §1.1 scope, §1.4, §2.3, §4.2, §3.1, §5/§7, `s7_flow.py` docstring; `06` §1.1.
- **Items:**
  1. **"in every 2026 clip"** (onset ≤0.1 s, TL;DR #7) is a sample of **12** of 23 eligible 2026 clips (purposive, skewed to 20–24 Dec). Say "in all 12 sampled 2026 clips".
  2. **"~9× … (7–9× robustly)"** (TL;DR #5) vs §3.3: residual **7.3×**, excl-trans **8.9×**, 10%-trimmed **11.5×**; say 7–12× (or 7.3–11.5×).
  3. **"median 19/clip"** (§2.3, and 05 §3.2 ≈19): 12 per-clip changes sorted 14,14,17,18,19,19,20,22,22,22,23,28 → median **19.5**.
  4. **"old 1 fps notes … are sampling artefacts"** (§0 #7 / §4.2): the 1 s tile for 8H already shows "gave her the test" (and `captions_8H` shows it at 0.63–2.1 s), so the old "3 s" was a misread (round-1-B showed 8H at 1 s; `03` now says 1 s), not tile rounding; the frame-level result (≤0.10 s onset) is still correct and is the part that supersedes the 0–2 s claim. Similarly `05` §1 #10 "tile rounding" is a benign shorthand but not the actual cause for 8H.
  5. **"1267/1267 JSON words mapped … a strong end-to-end check"**: words are assigned by midpoint to contiguous chunks covering each spoken span; 100% coverage is near-definitional (validates presence/continuity, not segmentation). Segmentation rests on the boundary alignment error (median 0.072 s, p90 0.206 s, 62.1% ≤0.10 s, 78.9% ≤0.15 s) and the two caption sheets — cite those as the validation.
  6. **"Global camera motion explains ~61% of flow energy"** (TL;DR #6, §3.3): the implemented index is `sum(global_mean)/[sum(global_mean)+sum(trimmed local_mean)]`; with 2026 medians global 13.50, local 8.80, raw 13.57 px/step, global ≈ raw and the residual is nearly orthogonal. It is an affine-vs-residual magnitude share, not a decomposition of raw flow energy; the inlier fraction (~0.48) is the more honest "how affine is it" number. Rename/clarify before treating "camera energy share 0.55–0.65" as a gate.
  7. **Validation traceability:** §1.4 says "Confirmed: ltCg 26.57/**31.17** s … clean hard cuts", but `s7_validate.py` plots at most **14 evenly spaced** change points per sheet (ltCg has 23; 31.17 is not among the 14 rows of `cuts_ltCg_3LlvkU.jpg`), and raw MP4s are deleted, so 31.17 is not checkable from retained evidence. Film003 (6), XJdp (27.07, included in its 14) and l5s (14.41, included) are checkable. Fix: regenerate sheets that always include all hard cuts/classes of interest, or state exactly which events were inspected on raw frames.
  8. **Code hygiene:** `scripts/s7_flow.py` docstring still says Farneback/IRLS/Cauchy; code uses `DISOpticalFlow_create(PRESET_MEDIUM)` + RANSAC `estimateAffine2D`. `s7_captions.py` caps stroke extension at 3 px/side, so "envelope incl. outline/shadow" is capped (a soft shadow beyond 3 px is not captured) — say "outline-inclusive envelope capped at ±3 px (fill+≤6 px at 854)".
  9. **F-A1 regression:** `07` scope calls fRB508Qj3eQ the "silent outlier"; `06` §1.1 says "excluding fRB508Qj3eQ, which has no narration". Both docs elsewhere correct to untranscribed/ASR-failed (`03`/`05`); change to "untranscribed/ASR-failed (narration unverified)".
  10. **"pure white (255,255,255) in every clip"**: clip median fill RGB is (255,254,255) for l6wc3 and (255,255,253) for 8H (rest 255,255,255); say "≥253 white / pure white".
- **Severity:** Low (none affects headline direction or the 05 gates except wording).
- **Required fix:** as listed; prioritise items 1, 2, 7, 9 (citations), items 5–6 (interpretation), 8 (code/doc).

---

### R2-B9 — LOW — `03` residual sheet-description slips (2022 details, Kpxh "human-free")
- **Doc/section:** `03` §2.2, Appendix A (28ts, dEk, qKP), §6.
- **Found:**
  - §2.2: "only a few tiles are full-frame host (34 s) or **full-frame map (51 s)**" — `28ts` crop at **51 s is full-frame host** ("plus of these stores"); full-frame maps are 49–50 s (contact sheet). Appendix A itself says 51 s host.
  - §2.2: dEk "split on wreck beats (7–8 s, **18 s**)" — 18 s tile is a full-frame wreck shot with caption around 50%; split beats are 7–8 s and 21–22 s (contact sheet).
  - qKP "captions mid-frame (**~45%** of height)": kinetic words actually sit at ~49% ("Thousand"), ~31–34% ("Equals / Net Worth / 186B") and ~18% ("(you)"); "mid/upper-frame large outline type ≈18–50% H" is accurate; the "not bottom-centre" conclusion stands.
  - §6/`05` §6.6: `KpxhAYKfZFE` "human-free (plus live-action road clip 24–27 s)" — the road tile at 24–27 s shows a distant roadside pedestrian; say "no character-led shots (distant live-action figure in road insert)".
- **Required fix:** correct these four descriptions; mark them as sheet-reading aids (Appendix caveat already says so).

---

### R2-B10 — LOW — `05` editorial leftovers and a few label slips
- **Doc/section:** `05` §4.2, §6.1, §6.2, §6.5.
- **Found:**
  - Dangling "?" placeholders in the build spec: §6.2 stage 2 "small 3D 'AI' tag on meter label? keep diegetic; LED"; §4.2 "inside the 2026 p10 4.07? just below p10"; §6.5 "07 1-s max quiet?" in the 1-s tile-jump row. Decide/remove.
  - §6.1 "the 25 2026 reference clips pass 0/25 of v1's **all-10 look point gates** (duration …; motion …; p90; strong; cuts; brightness … )" lists **12** metrics (duration + cuts are outside the 10 "look" gates). `03` §4.2 distinguishes 10 look gates vs 12 total; repeat that.
  - §6.1 "Old fades / flashes" row says black spikes "16 in 12 clips" (see R2-B3; 11/12).
  - §6.1 "98.7% fast continuous reframes" (see R2-B3).
  - §6.1 "Old robust … 0th pctile" (see R2-B7).
- **Required fix:** editorial clean-up before build lock.

---

### R2-B11 — LOW — `06`/`05` sound gate arithmetic vs design; `06` §7.2 turn map still v1 timings
- **Doc/section:** `06` §7.1/§7.2/§7.3 gate 3; `05` §8 stage 5 ("≤2 gaps > speech−10 dB").
- **Found:**
  - `06` §7.3 gate 3: "at most **2** gaps > speech−10 dB (matching measured **11.5%**)". 11.5% of 78 long gaps ≈ **9 gaps**, not 2; for the rebuild with only two 0.4 s storyboarded pauses the "≤2" gate is vacuous, and `06` §7.1 itself allows "+4…+7 dB swell at 2–3 turn/landing gaps (to speech−9…−11 dB)", which can exceed speech−10 dB at up to 3 gaps. `05` §8 stage 5 repeats "≤2 gaps > speech−10 dB".
  - `06` §7.2 still uses the v1 turn map (So 6.5–7.5 s; Because ~8.5; **But ~23 s**; Then ~32; landing ~39–40; last word ≈43.4 of 44 s). `05` §7 has already correctly retimed the accents to **6.9 / 20.5 / 31.2 / 37.5 s** and last word 44.3/44.9 s; a producer following `06` §7.2 directly would place Accent 2 ~2.5 s late. `06` should point to the current `05` §4.3/§7 times.
- **Measured sound claims checked and sane:** −10.84 LUFS median (s6_loudness 12 clips; p10 −11.62, p90 −9.55; outlier rQ64 −15.13), LRA 7.09; strict pause floor −30.8 dBFS, 15.8 dB below speech (paired per-clip median difference; diff of medians 17.2 dB, correctly explained); 78/78 long-gap floors > −45 dBFS; lead 0.000 all 16; tail 0.68 s (0.45–0.98), <−45 dBFS at 0.325 s, last 150 ms −58.0 dBFS (11/12; HPz ring-out), 0 confirmed pause SFX, LF candidates 1.77/min, 71% at sentence-final/before turn; no beat (autocorr 0.064); 05 §7 reflects these and keeps unknowns `[unverified]`. Only the two items above need fixing.

---

## Specific questions answered

### 1. `07` frame-accurate measurements vs `s7_summary.json` (recomputed)
| Claim in `07` | JSON value | Verdict |
|---|---|---|
| changes/min 31.9 median (p10–p90 26.7–35.6; range 26.0–39.5); 238 changes | 31.875 / 26.652–35.560 / 25.99–39.5; 238 | ✓ |
| 228 fast (95.8%), 6 fade (2.5%), 1 dissolve (0.4%), 3 hard (1.3%); non-hard 98.7% | class_counts 3/228/0/1/6; 95.8/98.7% | ✓ counts; "fade" label wrong → R2-B3 |
| hard cuts only XJdp 1, ltCg 2; 10/12 zero | rows match | ✓ |
| Film003 4.2/min, 6/6 hard, median interval 8.43 s, 4 fades ~1 s | 4.2, 1.0, 8.433, 4 ramps 4.90/28.17/30.37/53.60 | ✓ |
| 1 s tile proxy 51.5/min (46.7–56.2); 44 JSON cuts vs 238; 63.6% within 0.45 s; 0/44 hard; 43 fast/1 fade | 51.535; 44; 0.636; 0; 43/1 | ✓ |
| flow 28.3 %H/s raw (22.3–29.9; 13.57 px), 21.7 excl, 21.1 trim, local 18.3 %H/s (8.80 px), camera share 0.609 excl, inliers 0.485, transitions 19.1%/37.6% | all match (28.26, 22.30–29.95, 21.74, 21.13, 18.32, 8.796, 0.609, 0.485, 0.191, 0.376) | ✓ |
| Film003 3.0 / 2.45 / 1.83 %H/s, local 1.21 px; camera share 0.460; inliers 0.846; transitions 2.0%/20.4% | 3.02/2.45/1.83; 1.213; 0.460; 0.846; 0.020/0.2038 | ✓ |
| caption first onset 4×0.000, 7×0.033, 1×0.100 (68QZ), median 0.033 | 0.0,0.033,0.1; median 0.033 | ✓ |
| present 98.9% median (98.2–100); first 2 s 98.3% (95–100); 506 chunks; 66.7/min (59.1–70.5); 0.867 s (0.533–1.301); 2 words (mean 2.50, p90 4, max 5); 99.8% direct; gap median 0/p90 0/max 0.266; 1267/1267; align median 0.072 s / p90 0.206 / 62%/79% | all match (p10–p90 of chunks/min is 62.2–70.4; 59.1–70.5 is min–max → R2-B5) | ✓ except label |
| glyph fill 2.22–2.58 (median 2.22); envelope 2.93–3.16 (**median 2.95**); centre 77.5–78.4 (median 78.4); width 42.5–55.2 (median 48.4); white (255,255,255); outline ~(17,14,14) | fill/centre/width ✓; envelope median **2.93**; two fills 253–254 | range ✓; median typo → R2-B5/R2-B8 |
| Film003 onset 1.30 s; present 66.2%; 36 chunks/25.2/min; 1.533 s; gap 0.233/1.534/1.666; 0% direct; clears 7.066 s; centre 77.22; fill 1.17/envelope 1.76; RGB (221,223,204)/(47,28,29) | all match | ✓ |
| lighting 2026 mean 100.2 (84.2–184.1), span 95.7 (51.3–110.5), CV 0.25; white flashes 3 clips; black spikes 16 (median 1/clip, 1–5 fr); fades 12 in 5/12 | match; black spikes 16 across **11/12** (68QZ 0) | ✓ except 11/12 |
| Film003 brightness 61.9, span 125.5, CV 0.81 | match | ✓ |

**Methods are defensible with the stated limits.** The change detector is a thumbnail edge-novelty peak picker (threshold max(0.09, 1.5×median), 0.45 s min spacing) triangulated against two independent estimators (hold-clustering 34.6, motion episodes 30.1); the hard-cut strict test requires a single-frame jump with quiet ±1 neighbours and was tightened after the Gwg false positives (documented and visible in `cuts_Gwg`: all continuous snaps); caption detection combines white-fill + dark-outline adjacency + glyph-sized component filtering and was fixed after 8H/`Gwg` false gaps (captions sheets show clean direct swaps at 0.03–13 s); DIS flow is computed at the same 270×480 grid for both sources, normalised to %H/s, with transition-step exclusion and 10% trimming; uncertainty (68QZ 26.6 vs 34.2; strict cut lower bound; 480×854 caption resolution) is stated up front. The only caveats beyond those already declared are R2-B3/B4/B8.

### 2. Cut-spike share 41.4% vs round-1-B 14.3%; 1 s jumps vs change points
- **41.4% is correct and reproducible** from `data/ours/film003_video.json` with the rule documented in `03` §1.2 (cut sample index = round(cut_t/0.25)−1): cut times 5.5/27.5/29.5/51.25/59.25/64.25 → indices 21/109/117/204/236/256 → motion 34.642, 7.358, 53.693, 8.744, 29.220, 5.951 = 139.608 of total 337.048 = **41.42%**. My round-1-B 14.3% was an arithmetic/indexing error (the four spikes I listed alone sum to 144.8 = 43%); it should be disregarded. `03` §4/§5/`05` §6.1 use 41.4% correctly.
- The other "cut share" numbers are **different definitions**, all internally correct: `03` 0.25 s JSON histogram-cut sample share = 41.4% old / 2.6% 2026 (1.1–4.0%) / 10.6% 2022; `07` 10 fps transition-window step share of trimmed flow = **20.4%** old / **37.6%** 2026 (27.2–56.1%). `05` §6.1 lists them in separate rows (not contradictory) but a one-sentence footnote defining "cut-sample share (0.25 s histogram cut)" vs "transition-step energy share (07 change-point windows)" would prevent readers seeing 41% vs 20% (old) or 2.6% vs 37.6% (2026) as conflicting. Low-priority clarity note (fold into R2-B4 or editorial).
- **1 s jump proxy vs true change points is handled correctly** everywhere after the fixes: 2026 raw 1 s jumps 47.65/min (81.6% of seconds, upper-85% 47.37) ≠ 31.9 true changes/min (07 subset 51.5/min); old Film003 6.28–7.06/min tile jumps vs 4.2 true changes/min (6 hard cuts); local peaks 18.82/min explicitly labelled saturating; "new view every 3.2 s" and "16 setups = peak band" withdrawn. The only residual is `03` P0.1 still phrases 16/44.8 = 21.4/min "at the 2026 mean 21.4 and slightly above median 20.8" — that is now a sheet-read setup density (legitimate, `s3_setups`), not peaks; but `05` replaced 16 with 17 stages and 24–26 changes. Fine.

### 3. Does `05` correctly reflect `07`?
- **Caption gate 48–52 chunks / 134 tokens / 44.9 s:** correct arithmetic: 48→64.1/min, 52→69.5/min (inside ref p10–p90 62.2–70.4); mean 2.58–2.79 words/chunk (between ref median 2 and mean 2.50, p90 4); median chunk 0.863–0.935 s (gate 0.85–0.95; ref 0.867). Feasible with 2–3-word chunks. The `03` 38–42 gate is arithmetically superseded; `05` explicitly withdraws it. ✓
- **Caption timing/size:** ≤0.10 s onset (= ref max 0.10; 10/12 are ≤0.033); present ≥98% (= ref min 98.2%); 100% direct swaps/no fades (= ref 99.8%); last hold or clear 0.30–0.45 s (= ref 0.33–0.80 clear in 8/12, hold 4/12; narrower house range inside observed); fill 2.2–2.8% (ref clip medians 2.22–2.58), envelope 2.9–3.2% (ref 2.93–3.16), centre 77.5–78.4 (ref 77.46–78.40). ✓ Minor: "100% words mapped" is trivially true for generated chunks and shouldn't be a gate; "median 2.95%" typo.
- **Motion targets (05 §6.1/§6.5):** raw 20–30 vs ref 22.3–29.9 (median 28.3); excl ≥18 vs ref 14.8–24.7; trimmed ≥16 vs 15.0–24.2; local ≥7 vs 7.3–9.5; camera 0.55–0.65 vs 0.54–0.66; trans steps 15–29% vs 16.6–28.6; energy 27–56% vs 27.2–56.1. Sensible house targets; not pre-validated and camera-share definition needs tightening (`R2-B4`/`R2-B8`). ✓
- **17 stages / 24–26 changes / 32–35 min:** arithmetic right (24/44.9 = 32.1; 26/44.9 = 34.7), near ref median→p90; but the stage/internal count and 0–2 hard-cut vs ≥95% contradiction need fixing (`R2-B1`). **"0–2 hard cuts" is not compatible with "continuous ≥95%" at 24–26 changes unless at most 1 is used.**
- **Timing:** 134 tokens, 3.08–3.10 wps, 0.8 pauses, 0.6 tail = 44.63–44.91; 17-stage table sums 0.0→44.9 (verified every row); s10 37.5, last word ~44.3, stage 15/16/17 beat mapping coherent. Tight p90 pace risk explicitly open (§10 #2). ✓
- **Lighting/tone:** bands match `03` §4.2 (verified), weighted stage mean 112.1/58.4%/12.2%/0% (verified). ✓

### 4. Sound (`06`/`05` §7) sanity check
Measured numbers trace cleanly to `s6_loudness.json`/`s6_summary.json` and `06` text: −10.84 LUFS median (p10–p90 −11.62…−9.55), LRA 7.09; pause floor −30.8 dBFS / 15.8 dB below speech, 78/78 > −45 dBFS; no intro (lead 0, first 300 ms +0.17 dB); tail 0.68 s / <−45 at 0.325 s / last 150 ms −58 dBFS (11/12; HPz exception); no shared beat (0.064); 0 confirmed pause SFX with ~1.77/min LF candidates, 71% at sentence-final/before turn; caveats and unverified list are honest. Only minor issues: gate 3 "≤2 gaps > speech−10 dB (matching 11.5%)" is not what 11.5% means and conflicts with the 2–3 turn swells; `06` §7.2 still uses v1 turn times (But ~23 s vs 20.5 s in `05`); `06` §1.1 "no narration" for fRB (F-A1 wording). No change needed to measured sound claims.

---

## Solid parts (verified, keep)

- **Round-1-B numeric fixes in `03`:** raw tile-jump rates and era trend (21.43/28.2/37.8/47.65; 0.37/0.49/0.65/0.82; jump mean 0.287/0.282/0.325/0.407), transcode bias, robust-motion rows, gate pass counts, 2022 rewrite, text misreads withdrawn, old-film shot list/percentiles, caption tile geometry — all recomputed and matching `s3_*` JSONs except the specific items above.
- **`07` measurement core:** 238 changes, 3 strict hard cuts, 31.9/min triangulated; change-point sheets for film003 (6 clean hard cuts at 5.87/29.17/31.33/54.60/63.03/68.33), l6wc3/Gwg/68QZ/rQ64 (continuous snaps, no spurious hard cuts), caption sheets for l6wc3 ("If you go into an" 0.03 s → "airplane bathroom" 0.87 → "you might notice" 1.80 … direct swaps) and 8H ("The teacher" 0.03, "gave her the test" 0.63); all summary numbers matched (with the two typos noted).
- **`07` honest accounting:** Farneback rejected and documented; Gwg false-positive hard cuts fixed; 8H/Gwg caption false gaps fixed; 68QZ dissolve limitation disclosed; 480×854 post/lens declared unverified; transition-window conservatism disclosed; word-timing ±0.05–0.15 s caveat.
- **`05` integration:** executive findings #8–#11, §3.2/§3.6, §4 timing (all rows sum; draft script check 134 tokens/10 sentences/4 turns/1 question/3 contractions/21-word longest), §6.1 measured-vs-proposal split, §6.2 explicit transition column per boundary, §6.3 labels, §6.4 caption spec, §6.5 population-consistent grading, §6.6 untested ceilings, §6.7 laptop budget; labels/supersession notes for old 03/05 numbers; open questions §10 are honest.
- **Sound `06`:** careful definitions (strict floor vs whole-gap RMS vs ASR edge leakage), negative results (no beat, no key), explicit non-identification of bed, correct caution on "0 confirmed SFX"; `05` §7 reproduces the anchors with correct retimed accents.

---

## Remaining acceptable open items (not defects)

1. **1080p post/lens/font/stroke** — unverified at 480×854 (`07` §6); `05` house defaults correctly labelled.
2. **n=12 purposive 2026 sample** skew (12 of 23 eligible; 10 Dec 20–24; one low-view clip) — medians tight across clips; a 23-clip pass would tighten tails.
3. **True change-rate uncertainty 32 ± 4** (68QZ 26.6 vs 34.2; gentle dissolves) — reported as a range; acceptable.
4. **Graphic/overlay timing and AV sync** — still qualitative/unmeasured; `05` treats graphics as house `[proposal]` 7–10 beats; no sync claim.
5. **Pilot pace feasibility 3.08–3.10 wps** (p90 of 2026 distribution) and 46 s exception — explicitly open (§10 #2), not hidden.
6. **0–2 hard cuts vs reference 1.3%** — flagged open (05 §10 #7); reference 3/238 is itself a strict-detector lower bound.
7. **No-character minority variant** — accepted deviation (§10 #5); 23/25 have human-like characters.
8. **17-stage hand-coded scope/render benchmark** — §6.7 budget + Stage 3 hardest-stage test; fallback defined.
9. **Pause-floor bed identity / music under words / exact SFX** — `[unverified]` in `06`/`05` §7; 06's "0 confirmed SFX" limit correctly stated.
10. **`fRB508Qj3eQ`** — untranscribed/ASR-failed, not proven silent; `03`/`05` correct (minor wording regressions in `06`/`07`, R2-B8).

---

*End of Round-2 Audit B. Files read only; the sole file written is `audit/round2-B.md`.*
