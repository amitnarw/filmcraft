# 04 — Veritasium: openings and explanation craft

**Subagent S4 · Filmcraft reference study · 2026-12-24 · round-1 and round-2 audit fixes applied 2026-12-25 (see Revision log at the end)**
Input: 30 Veritasium videos (first 150 s of each) + the 56-Shorts Zack D. Films aggregate, both extracted with the same pipeline (`scripts/extract.py`, `scripts/aggregate.py`). Purpose: what can Film 003 — a 35–45 s Zack-format Short, no host, current script in `data/ours/script_ours.json` (185 words, 20 sentences) — borrow from how Veritasium opens and explains, and what it must not borrow.

**Evidence tags used throughout**

| Tag | Meaning |
|---|---|
| **[measured]** | Computed from `data/ver/*.json`, `data/aggregate.json`, `s4/s4_stats.json`, `s4/s4_pauses.json`, `s4/s4_families.json` or `s4/openings_coded_full.json`; the source file is named in the text or appendix. |
| **[transcript]** | Verbatim ASR text + segment timestamps from the first 150 s (`data/ver/<id>.json`, `audio.segments`). Spelling is ASR spelling; obvious mis-hearings are corrected in brackets. |
| **[seen]** | My own reading of the 1 fps contact-sheet crops (tiles 0–23 s, `s4/crops/<id>_24s.jpg`); all 30 were viewed. |
| **[interpretation]** | My explanation of why a move works, or advice derived from it — not a measured effect. |
| **[unverified]** | Claimed or derived fact that the study did not check against an outside source. |

---

## TL;DR — key findings

1. **Veritasium does not open with a question.** 27/30 first spoken utterances are statements, 2 are questions ("Can I hold it?"; "So, Dr. Phil, what's going on here?"), 1 is an imperative ("Imagine there's a hotel with infinite rooms."). Only **4/30** clips reach any question mark in the first 15 s; among the 24 clips that ask any question at all, the first one arrives at a **median of 44.1 s** [measured]. The ASR itself puts a "?" at the end of only 1/30 first sentences — punctuation is the model's, not ground truth (see §3.4).
2. **He opens on a concrete thing, person or event, not on an abstraction.** 7/30 first sentences literally begin "This is… / These are…" (10/30 begin with "This" or "These"); the rest open on named dates, places and people ("In 1887, a young physics teacher…", "On October the 4th, 1957, the first satellite, Sputnik 1…", "At the Lumiere Place Casino in St. Louis…", "The Drobner [Draupner] gas platform…", "This is the most dangerous problem in mathematics…"). No clip opens with "Have you ever wondered…" [measured/transcript].
3. **Half the openings do not show a face in the first 5 s.** A human face or speaking figure is on screen at some point in 0–5 s in **16/30** clips; **14/30** open on an object, animation, CG, archival image or a landscape [seen]. Burned-in or diegetic text in 0–5 s appears in **8/30**, and the big kinetic caption is saved as a punchline (aerogel: "9" → "99.8" → "99.8% AIR" at 16–21 s) [seen].
4. **The opening's engine (my reading) is an expectation break, not a mystery.** Label → "contrary to what you may have heard, their main purpose is not to reduce evaporation" → "So what are they really for?" (shade balls, 11.1 s → 17.7 s); "LEDs don't get their color from their plastic covers" and a clear LED glowing red on camera 3.5 s later; "you'd expect him to speed up. **But that is not what you see.**" (black hole, 14.2 s → 19.4 s); "you might think spikes would be the downfall… but…" (72.3 s); "you might be thinking, maybe these massive waves are just tsunamis… Except…" (113.3 s → 126.2 s) [transcript; the "engine" framing is interpretation].
5. **Delivery is not faster than Zack's Shorts — it is more dynamic and more paused.** Median speaking rate is 2.71 wps (Ver all 30) vs 2.81 (Zack all 56); Flesch–Kincaid grade 7.0 vs 7.2; the median **per-clip average** sentence length is 15.6 words in both (modern Ver 20 clips: 14.1) — the pooled sentence mean is lower in Ver (14.49 over 838 ASR sentences; modern 13.40 over 584) than in Zack (15.25 raw over 382; 15.69 on a 55-clip merged-sentence set, audit A) [measured]. Veritasium's track loudness range (RMS p90−p10 over speech-active frames) is **19.9 dB vs 13.4 dB** (modern Ver 20.2 dB; 2026 Zack 14.2 dB), and its pitch range p10–p90 is **16.65 st vs 14.97 st** (modern 17.2 st) — those are measured, not opinions. Pitch *dispersion* (f0 std) is almost identical (5.82 vs 5.70 st): the difference is in the extremes and, much more strongly, in loudness [measured].
6. **Longer stops are the rhythmic signature — not "the longest pause".** Pauses ≥0.5 s occur **0.131 per speaking second** in Ver (all 30, after excluding non-speech gaps >5 s; modern 0.155; all-gap value 0.128) vs **0.029/s** in Zack; pauses ≥0.8 s occur 0.058/s (modern 0.064) vs 0.000/s (medians); every Ver clip contains at least one pause ≥0.5 s (30/30, 549 in total after the exclusion) vs 37/56 Zack clips (66%). The rate of *short* pauses (≥0.25 s) is nearly identical (0.245 vs 0.226/s) — so Veritasium adds deliberate longer stops on top of normal speech [measured]. The **longest word gap** in a clip is a different, easily misread statistic: median 3.58 s (p10 1.21, p90 10.18), and 12/30 Ver clips contain a gap >5 s — up to **40.18 s** (`xmYss_hNF4Q`), 23.72 s (`og1CzUmnSlE`), 12.34 s (`uxPdPpi5W4o`) — which are music/montage/non-speech stretches, not rhetorical pauses. After excluding gaps >5 s, the longest remaining gap is still longer than Zack's (median 2.16 s, p10 1.21, p90 3.83 vs 0.57 s, p10 0.44, p90 0.82; with a 2 s cap: 1.58 vs 0.57 s).
7. **Sentences are bimodal, not merely short.** Pooled sentence lengths (Ver modern, 584 ASR sentences): p10 = 3 words, median 11, p90 24.7, p99 50.5; Zack raw (382 sentences): p10 = 7, median 14, p90 24, p99 39.2. Per clip, a median 27.9% of modern Ver sentences are ≤8 words and 10.3% are ≥25 words (Zack: 12.7% and 0%; all-30 Ver: 25.9% and 12.5%). "Short sentences mixed with longer ones" is literally measured here [measured].
8. **Picture tempo is the opposite of what "faster" suggests.** Modern Veritasium cuts *more* often than the Zack sample (8.2 vs 6.6 cuts/min; median shot 4.25 vs 5.50 s) but moves pixels *far* less (optical-flow motion 1.43 vs 4.51 px; strong-motion frame share 3.8% vs 39.4%) [measured]. Low-motion, information-dense shots with many cuts; not a template for a Zack-format Short's visual energy.
9. **"You" is not the differentiator.** Pooled "you/your" is actually higher in Zack (20.3 vs 13.9 per 1,000 words; modern Ver), though per-clip medians are almost equal (9.1 vs 9.7); only 12/30 Ver clips say "you/your" in the first 15 s [measured]. What Ver has far more of is **first-person presence** ("I/me/my" 7.0/1k modern, 24.8/1k in the old interview-heavy group, vs 1.7/1k in Zack; "we/our" 12.1 vs 1.0) and **discourse machinery**: "so" 10.5 vs 4.6/1k, "now" 3.3 vs 2.2/1k, "?" marks 7.9 vs 2.1/1k, digit characters 50.7 vs 33.3/1k [measured].
10. **Payoffs inside the first 150 s are short and physical** — "About 14 metres apart." → "That is shocking."; "But 4 goes to 2, goes to 1, so we're in a loop, and the lowest number is 1."; "Instead, they seem to stop, frozen in time."; "99.8% AIR" — while several of the biggest clips only *pose* their question in the window (shade balls, asteroids, relativity) [transcript/seen]. The long-form withholding is exactly what Film 003 cannot copy.

---

## 1. Method and limits

### 1.1 Sample and how it was built

The 30 Veritasium clips come from three batches (`data/batches/ver-01…03.txt`), each extracted with the same pipeline: a ≤640 px-wide, ≤480p download capped at **150 s**; faster-whisper `small.en` word-level ASR; librosa f0 and frame RMS; OpenCV/optical-flow picture metrics sampled every 0.25 s; cuts from histogram-difference peaks; a 1 fps contact sheet covering **0–90 s only** (tiles resized to 180×320, i.e. aspect-stretched); raw media deleted after the record is written.

| Stratum | n | Views (as recorded) | Upload years | Full duration (s) | 150 s clip covers |
|---|---|---|---|---|---|
| Top-viewed | 12 | 35.9M – 113.6M | 2013–2024 | 366–2,222 (median 1,038) | 7–41% (median 15%) |
| Newest | 8 | 1.5M – 23.1M (7 known; `KfODG5REyss` metadata missing) | Sep–Dec 2026 (7 known) | 307–2,861 (median 2,072, n=7) | 5–49% (median 7%) |
| Low-viewed | 10 | 0.08M – 0.48M | 2011–2013 | 242–469 (median 362) | 32–62% (median 41%) |

[measured from `data/ver/*.json` + `s4/s4_stats.json` → `ver_by_group`]

Analyses in this report:

* **Delivery metrics** — main table copied from `data/aggregate.json` (so it matches the channel-level summary exactly); extra metrics (long pauses, sentence-length shares, strong-motion share, per-stratum medians, pooled sentence means) recomputed with identical definitions in `s4/s4_stats.py` → `s4/s4_stats.json`. Pause rates after excluding non-speech gaps >5 s (and a 2 s-cap sensitivity check) are recomputed in `s4/s4_pauses.py` → `s4/s4_pauses.json`. Zack's numbers are from `data/aggregate.json` (n=56) and the same recomputation over `data/zack/*.json`; **no new Zack videos were downloaded or viewed for this memo**. The "2026 Zack" reference values quoted in §2 are from audit C and reproduce from `data/zack`: RMS dynamic 14.2 dB (narrated n=24) and motion 5.12 px (n=25).
* **Text** — all 30 Ver transcripts were read in full (the first 150 s each; 12,143 words total). Discourse token rates use the `language.counts` fields already present in the JSON (regex definitions in `scripts/extract.py` lines 397–414); phrase-family counts use `s4/s4_families.py` (output saved in `s4/s4_families.json`), and `s4/quotes.py` locates the timestamped quote for each hit.
* **Opening coding** — for every clip I read the 0–23 s contact-sheet crop (`s4/crops/`, generated from the 0–90 s sheets; all 30 viewed) and coded: primary hook class, form of the first spoken utterance, whether a human face/speaker is visible in 0–5 s, whether burned-in/diegetic text is visible in 0–5 s, speech-onset time. Hand-coded file: `s4/openings_coding.json`; merged view: `s4/openings_coded_full.json`.
* **Film 003 script** — only its JSON (`data/ours/script_ours.json`) was consulted; its VO audio was not analysed here.

### 1.2 Definitions that matter for reading the numbers

* **wps** = words ÷ (last word end − first word start) within the 150 s clip, so it includes any pauses between the first and last word [measured from script].
* **f0 range (st)** = semitone ratio between the 10th and 90th percentiles of voiced f0 across the clip; **f0 std (st)** = std of semitone f0 deviations from the clip's median.
* **rms dynamic (dB)** = 90th − 10th percentile of frame RMS over "speech-active" frames (frames above the clip's overall 90th percentile minus 30 dB). It is the **delivered audio track**, so music, room tone, field noise and mixing are inside it; it is not an isolated-voice measure.
* **Pause rate, aggregate definition** (`pause_rate_per_s` in `aggregate.json`) = (count of word gaps ≥0.25 s + count of gaps ≥0.50 s) ÷ speech span. A 0.6 s gap is counted twice. I therefore also report the simple **pauses ≥0.25 s per speaking second** and **pauses ≥0.5 s / ≥0.8 s per speaking second**, which are easier to interpret.
* **Pauses / word gaps** are gaps between consecutive ASR word timings ≥0.12 s. They include gaps across scene changes, music/montage stretches and, in interview clips, speaker turns. In the 150 s Ver clips, **12/30 contain a gap >5 s** — up to 40.18 s (`xmYss_hNF4Q`, which also has a 7.42 s gap; active speaking span 96.0 s of 143.6 s), 23.72 s (`og1CzUmnSlE`), 12.34 s plus 6.34 s (`uxPdPpi5W4o`), then 9.94, 8.70, 8.16, 8.16, 7.48, 6.86, 6.40, 6.20 and 5.16 s in nine more clips — while Zack has 1/56 (`u0SlTUkF8bs`, 6.52 s). Such gaps are not pauses. The round-1 audit therefore requires reporting **both**: (a) all word gaps, as in `aggregate.json`, and (b) **gaps capped at 5 s** — gaps >5 s are dropped from the pause counts and subtracted from the speaking-span denominator (`s4/s4_pauses.py` → `s4/s4_pauses.json`; a 2 s cap is included there as a stricter sensitivity check).
* **cuts/min and median shot** come from histogram-change peaks on 0.25 s-sampled frames; **motion mean (px)** is mean dense optical-flow magnitude; **strong-motion share** = fraction of sampled frames above 5 px motion.
* **Sentence** = ASR text split after `.`, `!` or `?`. That makes sentence statistics sensitive to Whisper's punctuation (a real issue in the old low-view clips, where run-on ASR "sentences" of 70–168 words exist).

### 1.3 Limits in brief (full list in §7)

First 150 s only (as little as 5% of a new long-form video); contact sheets only 0–90 s at 1 fps; ASR is `small.en` with proper-noun errors and model punctuation; views are confounded by age, subscriber base, title/thumbnail and recommendations; the "low-view" group is 2011–2013, short-form, interview/vlog-era Veritasium and is **not** a set of modern flops; one clip (`KfODG5REyss`) has no title/views/upload metadata; f0 and RMS combine host, guests, archival clips and music; ASR word gaps up to 40.18 s (music/montage/no-speech) are counted as "pauses" in the raw JSON and are excluded in the capped pause metrics (§2.2); the opening taxonomy and "why it works" claims are single-coder judgment + interpretation, not tested against retention data.

---

## 2. Measured delivery profile vs Zack

### 2.1 Main table (p10 / median / p90)

Columns 2–4 are the Zack D. Films Shorts aggregate (all 56, median clip 34.7 s); columns 5–7 are all 30 Veritasium clips (150 s each); column 8 is the "modern Veritasium" subset — the 20 top-viewed + newest clips (2013–2026), mostly studio/host-led but not uniformly single-host (the 2019 field segment `uxPdPpi5W4o` includes interviewer/crew lines; the newest group is 8 clips) — given as a sensitivity check because the other 10 clips contain guests, dialogue or vlog framing [measured; Zack and Ver columns from `data/aggregate.json`, modern column from `s4/s4_stats.json`]. The Zack columns are all-era 56; for the 2026 Zack subset (the clone target used elsewhere in the study) the medians are RMS dynamic 14.2 dB (narrated n=24) and motion 5.12 px (n=25) — audit C; both reproduce from `data/zack` — so the loudness gap against 2026 Zack is ~5.8 dB rather than 6.5 dB.

| Metric | Zack p10 | Zack med | Zack p90 | Ver (30) p10 | Ver (30) med | Ver (30) p90 | Ver modern (20) med |
|---|---|---|---|---|---|---|---|
| wps | 2.46 | 2.81 | 3.37 | 2.34 | 2.71 | 3.11 | 2.67 |
| f0 median (Hz) | 102.9 | 149.6 | 192.0 | 118.4 | 132.7 | 155.7 | 132.3 |
| f0 range, p10–p90 (st) | 8.28 | 14.97 | 18.35 | 11.09 | 16.65 | 19.62 | 17.20 |
| f0 std (st) | 4.20 | 5.70 | 7.10 | 4.75 | 5.82 | 7.32 | 5.82 |
| RMS dynamic, p90−p10 (dB) | 11.4 | 13.4 | 16.5 | 15.8 | 19.9 | 22.9 | 20.2 |
| Pause rate, aggregate def. (/s) | 0.150 | 0.254 | 0.387 | 0.236 | 0.374 | 0.465 | 0.406 |
| Median per-clip average sentence length (words) | 11.6 | 15.6 | 21.4 | 10.3 | 15.6 | 22.3 | 14.1 |
| Flesch–Kincaid grade | 4.5 | 7.2 | 9.9 | 5.5 | 7.0 | 9.2 | 6.8 |
| Cuts per min | 3.1 | 6.6 | 11.0 | 5.5 | 7.6 | 10.1 | 8.2 |
| Median shot (s) | 3.12 | 5.50 | 12.07 | 2.75 | 4.75 | 7.01 | 4.25 |
| Motion mean (px) | 1.71 | 4.51 | 5.81 | 0.67 | 1.27 | 2.46 | 1.43 |

Note on the sentence-length row: it is the **median of per-clip mean sentence lengths** (`aggregate.json` → `avg_sentence_words`), not a pooled mean. Pooled means over all ASR sentences are: Ver all 30 **14.49** (838 sentences), Ver modern **13.40** (584), Ver low-view 16.99 (254; inflated by ASR run-ons), Zack raw **15.25** (382; audit A reports 15.69 on its 55 narrated clips after merging ASR sentence fragments).

### 2.2 Extra measures (same data, cleaner pause/sentence splits)

| Extra metric | Zack p10 | Zack med | Zack p90 | Ver (30) p10 | Ver (30) med | Ver (30) p90 |
|---|---|---|---|---|---|---|
| Pauses ≥0.25 s (/speaking s), gaps >5 s excluded | 0.145 | 0.226 | 0.302 | 0.142 | 0.245 | 0.294 |
| Pauses ≥0.50 s (/speaking s), gaps >5 s excluded | 0.000 | 0.029 | 0.103 | 0.078 | 0.131 | 0.168 |
| Pauses ≥0.80 s (/speaking s), gaps >5 s excluded | 0.000 | 0.000 | 0.009 | 0.020 | 0.058 | 0.082 |
| Longest word gap in clip, ALL gaps (s) | 0.44 | 0.57 | 0.82 | 1.21 | 3.58 | 10.18 |
| Longest remaining gap, >5 s excluded (s) | 0.44 | 0.57 | 0.82 | 1.21 | 2.16 | 3.83 |
| Longest remaining gap, >2 s excluded (s) | 0.44 | 0.57 | 0.82 | 1.14 | 1.58 | 1.96 |
| Clips with any word gap >5 s | – | – | – | – | 12/30 | – |
| Clips with any pause ≥0.5 s (>5 s excluded) | – | 37/56 (66%) | – | – | 30/30 (100%) | – |
| Sentences ≤8 words (% of clip's sentences) | 0.0 | 12.7 | 33.3 | 7.1 | 25.9 | 54.5 |
| Sentences ≥25 words (% of clip's sentences) | 0.0 | 0.0 | 26.8 | 5.0 | 12.5 | 28.6 |
| Strong-motion frame share | 0.099 | 0.394 | 0.621 | 0.005 | 0.028 | 0.130 |

Pause rows in this table are the **capped (gaps >5 s excluded)** version; the all-gap equivalents from `aggregate.json` are: pauses ≥0.25 s 0.245 (Zack 0.226), ≥0.5 s **0.128** (0.029), ≥0.8 s **0.060** (0.000); the aggregate-definition double-count rates are in Table 2.1. Full details in `s4/s4_pauses.json`. [measured]

Pooled sentence lengths (all sentences in the stratum, not per-clip medians): Ver modern — p10 **3**, p25 6, p50 **11**, p75 17, p90 **24.7**, p99 **50.5** words (584 ASR sentences; pooled mean **13.40**); Ver all 30 — 838 sentences, pooled mean **14.49**, median 12, p10 4, p90 26, p99 64.1 (mean 16.99 in the old low-view 10); Zack raw — p10 **7**, p25 11, p50 **14**, p75 19, p90 **24**, p99 **39.2** words (382 sentences; pooled mean **15.25**). Modern Ver pauses after the >5 s exclusion: ≥0.5 s median 0.155/s (p10 0.099, p90 0.171); ≥0.25 s 0.255/s; ≥0.8 s 0.064/s (all-gap values: 0.154, 0.252, 0.060). [measured; `s4/s4_stats.json` → `delivery.computed_extras`, `ver_by_group.modern_top_plus_new`; `s4/s4_pauses.json`]

Pause exclusion detail [measured; `s4/s4_pauses.py` → `s4/s4_pauses.json`]: the 12 Ver clips with a gap >5 s are `xmYss_hNF4Q` (40.18 s + 7.42 s), `og1CzUmnSlE` (23.72), `uxPdPpi5W4o` (12.34 + 6.34), `JsBZOcqZerk` (9.94), `NiCgcUTL9_Q` (8.70 + 8.02), `A_5xGnBny0k` (8.16), `knwiWm4DpvQ` (8.16), `KfODG5REyss` (7.48), `akIBlq5xAec` (6.86), `_xU3IRbCbyQ` (6.40), `IV3dnLzthDA` (6.20), `1ZcOusmB4Ls` (5.16); excluded time is 5.2–47.6 s per clip. Dropping them and subtracting them from the speaking span changes Ver's median rates by ≤0.01/s (≥0.25 s: 0.245→0.245; ≥0.5 s: 0.128→0.131; ≥0.8 s: 0.060→0.058; modern: 0.252→0.255, 0.154→0.155, 0.060→0.064). The "longest word gap" rows show why the uncapped statistic must not be read as a pause: all gaps median 3.58 s (p10 1.21, p90 10.18, **max 40.18 s**); capped at 5 s, median 2.16 s (p10 1.21, p90 3.83); capped at 2 s, median 1.58 s (p10 1.14, p90 1.96). Zack is unaffected by the 5 s cap except one clip (`u0SlTUkF8bs`, 6.52 s).

### 2.3 Sensitivity: Veritasium by stratum (medians)

| Group | wps | f0 med Hz | f0 range st | f0 std st | RMS dB | Pauses ≥0.25/s* | Pauses ≥0.5/s* | Median per-clip avg sent words | FK grade | Cuts/min | Shot s | Motion px | Full dur med s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Top-viewed (12) | 2.62 | 132.3 | 15.3 | 5.42 | 21.2 | 0.257 | 0.151 | 15.6 | 7.0 | 7.0 | 4.50 | 1.55 | 1,038 |
| Newest (8) | 2.69 | 129.7 | 17.6 | 6.44 | 19.9 | 0.247 | 0.159 | 12.9 | 6.8 | 9.4 | 2.94 | 1.39 | 2,072 |
| Low-viewed (10) | 2.83 | 134.2 | 14.3 | 5.81 | 18.9 | 0.183 | 0.094 | 17.6 | 7.5 | 7.0 | 5.75 | 1.00 | 362 |
| Modern top+new (20) | 2.67 | 132.3 | 17.2 | 5.82 | 20.2 | 0.255 | 0.155 | 14.1 | 6.8 | 8.2 | 4.25 | 1.43 | 1,329 |

\* Pause rates per speaking second with word gaps >5 s excluded and subtracted from the span (`s4/s4_pauses.json`). The "median per-clip avg sent words" column is the median of each clip's mean sentence length (`s4/s4_stats.json`), not a pooled mean (pooled means: top+new 13.40, all 30 14.49).

### 2.4 What the numbers say — and don't

* **Tempo is the same.** The distributions overlap heavily (Ver p10–p90 2.34–3.11; Zack 2.46–3.37 wps). "Veritasium is faster" is not supported in this sample; he is not a fast-talker, he is a dynamic one.
* **Loudness dynamics are the big, robust gap.** Ver's median RMS dynamic is 6.5 dB wider than Zack's all-56 median (19.9 vs 13.4; vs the 2026 Zack median of 14.2 dB it is ~5.8 dB), and Ver's p10 (15.8) is just below Zack's p90 (16.5): nearly all Ver clips are more dynamic than nearly all Zack clips. Modern Ver is 20.2 dB. Treat as a measured property of the **delivered track** (voice + music + SFX + room), not proof that the voice alone is 6 dB more expressive.
* **Pitch range is moderately wider, pitch spread is not.** f0 range is +1.7 st (16.65 vs 14.97; modern +2.2 st), but f0 std is 5.82 vs 5.70 st — Ver's typical excursion around his median is the same; what differs is the tails (p90 19.62 vs 18.35 st). f0 median (132.7 vs 149.6 Hz) mostly reflects one male host versus a mixed-voice Zack sample and should not be read as a craft target.
* **Stops, not micro-gaps — and mind the >5 s non-speech gaps.** Short pauses (≥0.25 s) are equally frequent; pauses ≥0.5 s (gaps >5 s excluded) are ~4.5× more frequent in all Ver clips and ~5.3× in modern ones (0.131 and 0.155 vs 0.029/s; all-gap values 0.128 and 0.154); pauses ≥0.8 s exist in Ver (median 0.058/s, about one every 17 s; all-gap 0.060) and essentially not in Zack (0.000/s). Every Ver clip has at least one pause ≥0.5 s (549 in total) vs 66% of Zack clips (110 in total). The **longest word gap** is not a pause: 12/30 Ver clips contain a >5 s gap up to 40.18 s (music/montage), which `aggregate.json`'s `max_s` reports as a "pause"; capped at 5 s, the longest remaining gap is 2.16 s median (p10 1.21, p90 3.83) vs 0.57 s in Zack, and with a 2 s cap 1.58 s vs 0.57 s. This is the rhythmic signature a Short could borrow selectively (see B11).
* **Sentence mix beats average length.** The **median per-clip average** sentence length is identical (15.6 words; modern Ver 14.1) and FK grade is essentially identical (7.0 vs 7.2), but the pooled sentence mean is lower in Ver (14.49 all 30; 13.40 modern) than in Zack (15.25 raw; 15.69 merged, audit A), and Ver's pooled distribution is much wider at both ends: 3-word punches and 25–50-word explanatory sentences (modern p10 3 / p90 24.7 / p99 50.5 vs Zack 7 / 24 / 39.2). Modern Ver clips have a median 27.9% of sentences ≤8 words (Zack 12.7%) and 10.3% ≥25 words (Zack 0%); the all-30 Ver medians are 25.9% and 12.5% (Table 2.2). Ver is not "simpler"; he is **more varied**.
* **Cuts ≠ movement.** Modern Ver cuts more (8.2 vs 6.6/min, shot 4.25 vs 5.50 s) and still has 3× less optical-flow motion (1.43 vs 4.51 px all-era Zack; 2026 Zack 5.12 px, so the gap is larger against the modern target) and ~10× fewer strong-motion frames (3.8% vs 39.4%). Do not use "Veritasium cuts fast" as a reason to add cuts to a Zack-format Short; the Zack sample's motion is the native grammar, the Ver sample's is calm shot composition with lots of editorial and graphic change.
* **Sentence-length statistics for the old low-view group are inflated by ASR**: 70–168-word "sentences" in `1ZcOusmB4Ls`, `8EGXqZRwbzw`, `_xU3IRbCbyQ`, `xmYss_hNF4Q` are dialogue/run-on artefacts. That is why the modern subset matters.

---

## 3. Opening taxonomy (first 15 s)

### 3.1 The seven hook classes

One primary class per clip, assigned from what carries the first 15 s (video tiles + transcript). Borderline cases are flagged in the coding file (`alt_class`).

| Class | What carries the first 15 s | n | Clips | Median views* |
|---|---|---|---|---|
| **Object reveal** | A physical thing is shown and named ("This is X"), with a demo or close-up | 7 | `uxPdPpi5W4o`, `AeJ9q45PfD0`, `GcdB5bFwio4`, `qevIIQHrJZg`, `JsBZOcqZerk`, `KfODG5REyss`, `akIBlq5xAec` | 38.3M |
| **Claim / refutation / stakes promise** | A bold thesis, myth correction or superlative delivered to camera or voice-over | 7 | `AF8d72mA41M`, `094y1Z2wpJg`, `IV3dnLzthDA`, `6akmv1bsz1M`, `eyZEqSPeMwg`, `ONAuUyml0yI`, `YHBvOOX3RJQ` | 39.1M |
| **Human story / callback** | A person's stake, a negotiation, a previous video, a personal why | 5 | `ZMByI4s-D-Y`, `_xU3IRbCbyQ`, `qiiFMRYUEQM`, `og1CzUmnSlE`, `8EGXqZRwbzw` | 0.31M |
| **Spectacle cold open** | Image/sound/event carries the first seconds: a CG or physical spectacle sets the scene; content speech is delayed in three of the four (6.1 s, 6.3 s, 15.24 s) and `WbM7GP7QoEM` voices its CG scene from 0 s | 4 | `4Wrc4fHSCpw`, `WbM7GP7QoEM`, `xmYss_hNF4Q`, `1ZcOusmB4Ls` | 8.2M |
| **Staged story / history** | A dated historical or narrative re-enactment in VO over staged footage or animation | 4 | `NiCgcUTL9_Q`, `A_5xGnBny0k`, `uXuQF_PPg5U`, `6wr_Zw1uGY8` | 8.5M |
| **Place-first awe** | "I'm here at…" / "Welcome to Alaska." — location is the hook | 2 | `pir_muTzYM8`, `knwiWm4DpvQ` | 23.8M |
| **Thought experiment** | "Imagine…" builds a hypothetical world before any claim about reality | 1 | `OxGsU8oIWjY` | 38.7M |

\* Median views are **not** a performance ranking: class is confounded with sampling stratum (below). [measured/coded: `s4/openings_coded_full.json`; n=29 for views — `KfODG5REyss` has no view count.]

Class × stratum (exploratory):

| Class | Top (12) | New (8) | Low (10) |
|---|---|---|---|
| Object reveal | 4 | 2 | 1 |
| Claim / refutation | 4 | 2 | 1 |
| Human story / callback | 1 | 0 | 4 |
| Spectacle cold open | 1 | 1 | 2 |
| Staged story / history | 0 | 3 | 1 |
| Place-first awe | 1 | 0 | 1 |
| Thought experiment | 1 | 0 | 0 |

Reading: the top-viewed and newest clips (the ones that define "modern Veritasium") are overwhelmingly **object reveal or claim/refutation** (12/20); the old low-view group supplies most of the human-story, vlog and dialogue openings. The class medians should not be quoted as evidence that object reveals "get 100× more views".

### 3.2 First spoken utterances, verbatim

Verbatim ASR (`language.first_sentence`, i.e. the first segment/sentence in the first 150 s); speech onset = first word start of content speech (4Wrc's sponsor line starts at 7.98 s, its content at 15.24 s). Words in [brackets] flag an ASR mis-hearing or split.

| ID (stratum, views) | Hook class | First spoken utterance (verbatim ASR) | Form | Onset (s) |
|---|---|---|---|---|
| `uxPdPpi5W4o` (top, 113.6M) | object_reveal | "These are shade balls." | statement | 4.0 |
| `4Wrc4fHSCpw` (top, 81.1M) | spectacle_cold_open | "This video was sponsored by KiwiCo, more about them at the end of the show." (content at 15.24 s: "On February 15, 2013, over Chelyabinsk, Russia, an asteroid heavier than the Eiffel Tower slammed into the atmosphere, and then 30 kilometers above the ground, it exploded.") | statement | 7.98 sponsor / 15.24 content |
| `AeJ9q45PfD0` (top, 63.7M) | object_reveal | "This is aerogel, the world's lightest, that is least dense solid." | statement | 0.0 |
| `AF8d72mA41M` (top, 58.1M) | claim_or_refutation | "LEDs don't get their color from their plastic covers." | statement | 0.0 |
| `pir_muTzYM8` (top, 47.0M) | place_first_awe | "I'm here at the Navy's Indoor Ocean at Carderock." | statement | 0.0 |
| `094y1Z2wpJg` (top, 47.0M) | claim_or_refutation | "This is the most dangerous problem in mathematics, one that young mathematicians are warned not to waste their time on." | statement | 0.0 |
| `IV3dnLzthDA` (top, 43.7M) | claim_or_refutation | "One single scientist created three inventions that accidentally caused the deaths of millions of people, including himself." | statement | 0.0 |
| `GcdB5bFwio4` (top, 40.7M) | object_reveal | "This is..." [ASR fragment; next utterance is the question "You're confident that I am not gonna be damaged?" at 0.88–4.02 s] | statement fragment | 0.0 |
| `6akmv1bsz1M` (top, 39.1M) | claim_or_refutation | "You can never see anything enter a black hole." | statement | 0.0 |
| `OxGsU8oIWjY` (top, 38.7M) | thought_experiment | "Imagine there's a hotel with infinite rooms." | imperative | 2.18 |
| `ZMByI4s-D-Y` (top, 38.5M) | human_story_or_callback | "Can I hold it?" | question | 1.38 |
| `qevIIQHrJZg` (top, 35.9M) | object_reveal | "This is a robot that can grow to hundreds of times its size, and it can't be stopped by adhesives or spikes." | statement | 0.0 |
| `JsBZOcqZerk` (new, 23.1M) | object_reveal | "This is the Enigma, the encryption machine used by the Nazis in World War II." | statement | 0.0 |
| `NiCgcUTL9_Q` (new, 18.3M) | staged_story_or_history | "In 1887, a young physics teacher attached a thin glass rod to the end of an era [arrow] and loaded it into his homemade crossbow." | statement | 0.0 |
| `WbM7GP7QoEM` (new, 16.0M) | spectacle_cold_open | "The Drobner [Draupner] gas platform was caught between two storms in the North Sea." | statement | 0.0 |
| `A_5xGnBny0k` (new, 10.6M) | staged_story_or_history | "Surface-to-air missiles pointed at the mountain a group of us Marines sat inside a windowless van staring at an empty radar screen Their mission was to detect a secret test aircraft..." [ASR run-on; first "sentence" = 92 words] | statement | 0.0 |
| `eyZEqSPeMwg` (new, 9.0M) | claim_or_refutation | "This might be the most ambitious long shot precision experiment that I've ever seen." | statement | 0.0 |
| `uXuQF_PPg5U` (new, 6.4M) | staged_story_or_history | "At the Lumiere Place Casino in St. Louis, a man holds his phone up to a slot machine and he records the spins on the screen." [ASR splits after "St."] | statement | 0.0 |
| `ONAuUyml0yI` (new, 1.5M) | claim_or_refutation | "We are launching a whole new channel." | statement | 0.0 |
| `KfODG5REyss` (new, views n/a) | object_reveal | "This is liquid helium." | statement | 0.0 |
| `knwiWm4DpvQ` (low, 0.5M) | place_first_awe | "Welcome to Alaska." | statement | 1.18 |
| `6wr_Zw1uGY8` (low, 0.5M) | staged_story_or_history | "On October the 4th, 1957, the first satellite, Sputnik 1, was launched into space." | statement | 2.98 |
| `xmYss_hNF4Q` (low, 0.4M) | spectacle_cold_open | "So a while back I did an imploding drum experiment, but at the time I didn't have a very good high speed camera..." [ASR first "sentence" = 70 words] | statement | 6.3 |
| `1ZcOusmB4Ls` (low, 0.4M) | spectacle_cold_open | "So, Dr. Phil, what's going on here?" [ASR splits "So, Dr."] | question | 6.1 |
| `_xU3IRbCbyQ` (low, 0.4M) | human_story_or_callback | "A lot of people would say you've got reason more than most to hate sharks, and yet you don't." | statement | 0.88 |
| `qiiFMRYUEQM` (low, 0.3M) | human_story_or_callback | "Now, in a previous video, I showed you that you can only suck up a straw that's 10.3 meters long, and that's even if you can create a perfect vacuum inside your mouth." | statement | 1.1 |
| `akIBlq5xAec` (low, 0.3M) | object_reveal | "This bike [pinger] we placed right in next to the dorsal fin, that's the pinger." | statement | 0.0 |
| `YHBvOOX3RJQ` (low, 0.2M) | claim_or_refutation | "There are few things in the world that seem more constant than the stars in the night sky." | statement | 1.62 |
| `og1CzUmnSlE` (low, 0.14M) | human_story_or_callback | "Now, there are very few things that will get me out of bed in the morning before 8 o'clock." | statement | 1.16 |
| `8EGXqZRwbzw` (low, 0.08M) | human_story_or_callback | "I'm just packing my bag for Alaska, and if you want to know why I'm going to Alaska, well, you're not the only one." | statement | 2.02 |

### 3.3 What is on screen at 0–5 s (all 30, from contact-sheet crops)

[seen; 1 fps tiles at 0, 1, 2, 3, 4, 5 s in `s4/crops/<id>_24s.jpg`; "face" = a human face or speaking figure is visible at some point in 0–5 s; "text" = burned-in or diegetic text visible in 0–5 s. Sub-second events between tiles are missed.]

| ID | 0–5 s on screen | Face 0–5 s | Text 0–5 s |
|---|---|---|---|
| `uxPdPpi5W4o` | Locked wide shot: black dump truck at a concrete reservoir channel, a stream of black plastic balls pouring out (0–4 s); 5 s truck rear with balls piled below. No voice until 4.0 s. | no | no |
| `4Wrc4fHSCpw` | CG Earth limb from orbit with a bright impact plume (0–2 s); 3–4 s blue sky, smoke trail over house roofs; 5 s rising smoke column. | no | no |
| `AeJ9q45PfD0` | Macro: two hands holding a pale-blue translucent aerogel block against a bright sunlit window (0–5 s). | no (hands only) | no |
| `AF8d72mA41M` | Presenter in a dim room, warm lamp behind, talking to camera (0–2 s); 2–3 s cut to fingers holding a glowing red LED in the dark; 4–5 s back to presenter. | yes | no |
| `pir_muTzYM8` | Handheld selfie-style mid-shot of presenter in dark tee beside churning teal water in a dark industrial basin strung with lights (0–3 s); 4–5 s high-angle wide of the wave basin with white water. | yes | no |
| `094y1Z2wpJg` | Dark-blue screen with an animated dotted branching diagram (0–2 s); 3–5 s white/ice backdrop, blue zig-zag line graph rising, numbers in boxes. | no | no |
| `IV3dnLzthDA` | Stylised illustration: man in a suit holding up a blue test tube (0–1 s); 2–5 s the same illustrated man seated on a bench reading an orange book (courtroom-like); 6–7 s dark silhouettes facing a lit stage. | no | no |
| `GcdB5bFwio4` | Two men at a cluttered workshop bench: older man in a dark jacket holding a glass tube, younger man holding a white aerogel sample and gesturing (0–5 s). | yes | no |
| `6akmv1bsz1M` | CG: small spacecraft beside a black hole's dark disc against a starfield (0–2 s); 3–4 s big red prohibition sign over the black hole; 5–7 s a tiny rocket/astronaut falling toward the disc. | no | no |
| `OxGsU8oIWjY` | 0 s black; 1–4 s animated night-time city street with a lit "HILBERT HOTEL" sign; 5 s motion-blur push toward the hotel. | no | diegetic hotel sign |
| `ZMByI4s-D-Y` | 0–1 s black; 2–5 s two-shot in a metrology lab: older scientist in white lab coat and younger man in a blue polo laughing beside equipment; soft lower-third caption around 4 s. | yes | small lower-third |
| `qevIIQHrJZg` | Rapid macro montage: yellow ribbed "vine" robot bending in a wooden box (0–1 s); white ribbon robot extending on a bench (2–4 s); close-up of a tendril beside a grub (5–7 s). | no | no |
| `JsBZOcqZerk` | Close-up of a hand pressing keys on an Enigma machine with an "ENIGMA" title chip (0–2 s); 3–5 s B&W archival footage of men carrying a machine; 5–7 s sepia machine detail. | no | "ENIGMA" chip |
| `NiCgcUTL9_Q` | Dark period workshop: silhouetted figure at a bright yellow-paned window (0–2 s); close-up hands fitting a thin glass rod into a crossbow (3–5 s); firing at 6–7 s. | no | no |
| `WbM7GP7QoEM` | CG night storm at sea: two lit offshore gas platforms against blue-black waves (0–6 s); caption lower-left "New Year's Day 1995 - 15:00, North Sea"; 7–9 s a hooded figure looking out. | no | caption |
| `A_5xGnBny0k` | Flat bright cartoon desert/field (0 s); 1–3 s stylised orange/purple dusk desert with a radar antenna truck and "1979, NEVADA" caption; 4–7 s a purple stylised figure in a cap watching a green radar screen. | no | "1979, NEVADA" |
| `eyZEqSPeMwg` | Telescope dome on a rocky summit with a man in a dark coat (0–1 s); rapid montage of lab optics and equipment (2–4 s); observer at an instrument (5 s); dome again (6 s). | yes | no |
| `uXuQF_PPg5U` | Presenter in a dark suit behind a green-baize table in front of a red curtain, gesturing (0–2 s); 2–5 s warm, dark casino row of slot machines with caption lower-left "LUMIERE PLACE CASINO / ST. LOUIS, MISSOURI". | yes | caption |
| `ONAuUyml0yI` | Handheld selfie of a young man in a striped shirt on a tree-lined street (0–2 s); 3–5 s two men at a desk with wooden shelves behind (second man is Derek); 6 s a graphic grid. | yes | no |
| `KfODG5REyss` | Close-up of a glass cryostat/vacuum column with condensation (0–2 s); 3–7 s vertical tube with a pink/magenta light line; blue-lit column from 8 s; presenter at the apparatus 16–18 s. | no | no |
| `knwiWm4DpvQ` | 0–1 s black; 2–3 s presenter's face in darkness (red jacket collar lit); 4–6 s green topographic map of Alaska with "Fairbanks" marked; 7–9 s green aurora over spruce silhouettes. | yes | map label |
| `6wr_Zw1uGY8` | 0–1 s black; 2–3 s presenter on a rooftop terrace above terracotta roofs, looking up; 3–4 s pale blue sky with a contrail; 5–6 s presenter talking; 7 s dark CG satellite/streak. | yes | no |
| `xmYss_hNF4Q` | Man in a grey tee beside a tall red drum/cylinder in front of a large glass-walled building or atrium (0–6 s; tiled ground, red railing, cardboard pieces); 7–14 s presenter in a grey "V" tee and yellow gloves in front of a dark navy backdrop, drum implosion at 10 s; 15–18 s implosion close-ups; 20–23 s comparison clips labelled "With Optical Flow". | yes | no |
| `1ZcOusmB4Ls` | 0–1 s black; 1–2 s a hand ignites gas jets on a metal pipe, flames jumping up one by one; 3–8 s row of tall flickering flames; 9–15 s two men at a lab bench behind the burning tube. | no | no |
| `_xU3IRbCbyQ` | Man with glasses in a black jacket seated in a boat cabin, talking to someone off-camera (0–8 s); 9–11 s green seawater; 12–15 s man in the cabin; 16–17 s B&W photo. | yes | no |
| `qiiFMRYUEQM` | 0 s black; 1 s light-grey studio wall; 2–3 s presenter in a black tee holding a blue straw in front of a large red/white sign; 4–7 s cutaways (man bending over a tube on coastal rocks, rocky canyon); 8–17 s presenter gesturing with the straw. | yes | no |
| `akIBlq5xAec` | Handheld on a boat deck: presenter in a grey/blue jacket against a bright overexposed sea, handling a small device (0–5 s); 6–9 s close-up hands over an orange/black case; 10–15 s a woman in a cabin holding a white device to her ear. | yes | lower-third from ~2 s |
| `YHBvOOX3RJQ` | 0–1 s black; 2–9 s presenter in a white tee in a near-dark room lit by a single candle flame at bottom-centre, speaking to camera; 10–16 s Milky Way star-field over silhouetted trees; 17–19 s presenter; 20 s Prof. Brian Schmidt in a bright room with lower-third. | yes | no |
| `og1CzUmnSlE` | 0–1 s black; 2–13 s handheld wide-angle selfie of the presenter in a blue shirt in a bright hallway/room; 14–16 s at a steering wheel in a car; 17+ s sunlit Sydney street. | yes | no |
| `8EGXqZRwbzw` | 0–1 s black; 2–9 s static side-on shot of the presenter in a black tee in a dim, cluttered room with coat rack/mirror (packing); 10–11 s whiteboard covered in a hand-written "why" cloud; 12–13 s back to presenter; 14+ s TV interview clip with lower-third. | yes | no (whiteboard at 10 s, lower-third at 14 s) |

### 3.4 Counts: question vs statement vs action, and the ASR question-mark problem

**First spoken utterance (manual read of transcripts + audio punctuation):**

| Form | n | Clips |
|---|---|---|
| Statement (incl. "This is X" labels, fragments) | **27** | all except the three below |
| Question | **2** | `ZMByI4s-D-Y` "Can I hold it?"; `1ZcOusmB4Ls` "So, Dr. Phil, what's going on here?" |
| Imperative ("Imagine…") | **1** | `OxGsU8oIWjY` |
| No speech at all in first 2 s (action/visual first) | 7 | `uxPd` (4.0 s), `4Wrc` (7.98 s), `xmYss` (6.3 s), `1ZcOusmB4Ls` (6.1 s), `6wr` (2.98 s), `OxGs` (2.18 s), `8EGX` (2.02 s) |

* **ASR-punctuation cross-check:** `language.first_sentence` ends with "?" in only **1/30** (`ZMBy`), and `aggregate.json.openers` therefore labels 27 statement, 1 "you", 1 "imagine", 1 question_word. The second spoken question (`1ZcOusmB4Ls`) is invisible to that classifier because Whisper wrote the opening question as two "sentences" ("So, Dr." / next segment starts "Phil, what's going on here?"). Counting the first *complete* sentence would also turn `GcdB5bFwio4` into a question ("You're confident that I am not gonna be damaged?"), i.e. 3/30.
* **Question marks in the first 15 s:** 4/30 clips have any "?" token before 15 s — `GcdB5bFwio4` (1), `ZMByI4s-D-Y` (2), `1ZcOusmB4Ls` (1), `_xU3IRbCbyQ` (1); 5 tokens in total. By 30 s: 10/30; by 60 s: 16/30; by 90 s: 20/30; by 150 s: 24/30. Among the 24 clips with any question, the first "?" arrives at a median **44.1 s** (p10 7.8 s, p90 107.3 s). Total "?" across the 30 clips: **104** [measured from `audio.word_timings` / `language.counts`; `s4/s4_stats.json`].
* **ASR question marks are the transcription model's punctuation, not phonetic evidence.** Example: at 32.48–39.98 s in `uxPdPpi5W4o` the ASR gives "96 million shade balls that's correct 96 million it's it's very rare for you to be seeing 96 million of anything" — in context the first "96 million shade balls" is almost certainly an interviewer's confirmation question, unmarked by ASR [interpretation from transcript + [seen] presenter/interviewer tiles at 23–41 s]. Conversely, rising intonation in unclear audio may or may not receive a "?". Treat all question counts as ±1 per clip and do not use the automated opener classifier as a question-rate measure.
* **Speech onset:** 17/30 clips have speech underway within 0.5 s of the clip start; 23/30 by 1.7 s; 7/30 wait ≥2 s; 4/30 wait ≥3 s (`uxPd` 4.0, `1ZcOusmB4Ls` 6.1, `xmYss` 6.3, `4Wrc` 7.98 sponsor / 15.24 content); 3/30 have no speech in the first 5 s. **Veritasium usually speaks immediately — but usually about a thing already on screen.**
* **Face and text:** face/speaker visible in 0–5 s: 16/30; no face: 14/30; burned-in/diegetic text in 0–5 s: 8/30. No clip has the big kinetic caption in the first 5 s; the celebrated "99.8% AIR" build on aerogel arrives at 16–21 s [seen].

---

## 4. Explanation craft

**Sourcing note.** Every quote and timestamp in Table 4.1 is from the **first 150 s transcript** (`data/ver/<id>.json` → `audio.segments`), so all of these moves are things he actually does in the window we sampled. The "why it works" and "move" labels are **[interpretation]**, not measured effects; nothing here was tested against retention curves. Moves that I know from general knowledge of Veritasium but did not find in these 150 s are marked "general inference" and kept out of the table.

### 4.1 Fifteen techniques, with verbatim evidence

| # | Move | Verbatim evidence in the first 150 s (ID, start–end s) | Why it works [interpretation] |
|---|---|---|---|
| 1 | **Name the thing before the idea** ("This is X") | `uxPdPpi5W4o` 4.00–6.06 "These are shade balls." · `AeJ9q45PfD0` 0.00–5.32 "This is aerogel, the world's lightest, that is least dense solid." · `JsBZOcqZerk` 0.00–4.44 "This is the Enigma, the encryption machine used by the Nazis in World War II." · `KfODG5REyss` 0.00–1.36 "This is liquid helium." | A concrete referent to hang the explanation on; the title's question can wait. 7/30 first sentences are "This is/These are" labels (10/30 start with "This/These"). |
| 2 | **Label → myth correction → open question** | `uxPdPpi5W4o` 11.12–16.26 "And contrary to what you may have heard, their main purpose is not to reduce evaporation." → 17.68–19.26 "So what are they really for?" | Names a belief the viewer may already hold, denies it, then converts the denial into a question that demands the rest of the video. |
| 3 | **Disprove the false assumption on camera within 4 s** | `AF8d72mA41M` 0.00–3.16 "LEDs don't get their color from their plastic covers." → 3.54–8.70 "And you can see that because here is a transparent LED that also glows the same red color." [seen: clear LED glowing red at 2–3 s and 8–11 s] | The claim is immediately cashed out by an object on screen; the viewer doesn't have to take it on trust. |
| 4 | **Expectation → "But that is not what you see."** | `6akmv1bsz1M` 14.18–18.90 "As he zooms in, gravity gets stronger, so you'd expect him to speed up." → 19.38–21.14 "But that is not what you see." → 21.66–24.82 "Instead, the rocket ship appears to be slowing down." | The viewer's own intuition is made the setup; the short "But…" sentence does the turn. |
| 5 | **"Imagine you…" thought experiment with a character and a stake** | `6akmv1bsz1M` 4.76–9.26 "Imagine you trap your nemesis in a rocket ship and blast him off towards a black hole." → 10.14–13.64 "He looks back at you, shaking his fist at a constant rate." · `OxGsU8oIWjY` 11.96–15.04 "This is the Hilbert Hotel, and you are the manager." | An abstract rule becomes a situation with a protagonist, a viewpoint and a consequence in seconds; the audience is inside the system, not watching it. |
| 6 | **Stack stakes with "Not only that"** | `IV3dnLzthDA` 0.00–9.22 "One single scientist created three inventions that accidentally caused the deaths of millions of people, including himself." → 10.08–15.50 "Not only that, they decreased the average intelligence of people all around the world, increased crime rates, and caused two completely separate environmental disasters that we are still dealing with today." | Escalation ("deadly" → "global intelligence, crime, environment") turns a biography into a stakes promise in two sentences. Note the personal kicker: "including himself". |
| 7 | **"If only…" → "But…" → "worth billions"** | `AF8d72mA41M` 38.56–44.52 "If only we could make blue, then we could mix red, green, and blue to make white and every other color, unlocking LEDs for every type of lighting in the world, from light bulbs to phones to computers to TVs to billboards." → 52.80–57.50 "But blue was almost impossible to make." → 70.08–72.16 "They knew it would be worth billions." | Desire (what blue would unlock) → obstacle ("almost impossible") → price ("worth billions"): the stakes are constructed before the obstacle story starts. |
| 8 | **Anchor a number to a familiar scale** | `WbM7GP7QoEM` 34.30–38.02 "From trough to peak, it stood over 25.5 meters tall." → 45.56–52.94 "If you'd been sitting in a rowboat in front of it, it would have loomed over you as tall as a nine-story building, a rogue wave." · `A_5xGnBny0k` 74.34–77.96 "Yet to radar, it can look no bigger than this ball bearing." · `6wr_Zw1uGY8` 63.46–68.46 "has about the same impact as a mid-sized car going nearly 200 km per hour." · `ZMByI4s-D-Y` 69.94–75.24 "If this were the earth, then the highest mountain in the lowest valley would be... About 14 metres apart." | A number in metres or megawatts is not felt; a nine-storey building, a ball bearing, a car at 200 km/h, a 14-metre mountain-to-valley gap are. "as tall as / the size of / about the same" occurs in 5/30 clips vs 0/56 Zack Shorts. |
| 9 | **One counter-intuitive number plus a build-up caption** | `AeJ9q45PfD0` 6.00–10.26 "This piece has a mass of just 1.22 grams." → 16.42–21.08 "which kind of makes sense because it is 99.8% air." [seen: bold black "9" → "99.8" → "99.8% AIR" builds over the presenter, tiles 19–23 s] | The caption arrives with the payoff, not with the intro; the figure is tiny (1.22 g) then impossible (99.8% air). |
| 10 | **Put the viewer to work: a tiny calculation or a decision** | `094y1Z2wpJg` 21.14–22.38 "Here's how it works." → 23.04–24.54 "Pick a number, any number." → 25.34–25.64 "Seven?" → 26.22–26.72 "Good choice." → 29.72–32.82 "If the number is odd, we multiply by 3 and add 1. So 3 times 7 is 21, plus 1 is 22." · `OxGsU8oIWjY` 37.64–43.30 "Then someone new shows up and they want a room. ... But all the rooms are occupied, so what should you do?" | The viewer performs the first step themselves, so the later surprise happens to *their* number / *their* decision. "Seven? Good choice." is a scripted reply that makes it feel live. |
| 11 | **Withhold with an explicit promise (or a named unknown)** | `uxPdPpi5W4o` 17.68–19.26 "So what are they really for?" → 20.06–26.14 "To find out, I'm visiting the largest collection of these balls anywhere on Earth at LA Reservoir." · `eyZEqSPeMwg` 101.56–113.46 "So what happens to space-time if a particle with mass is in two places at once? We don't have an answer to that question." · `4Wrc4fHSCpw` 123.46–145.06 three escalating questions ending "And if we saw one coming, what could we do about it?" | The unpaid question is stated out loud, so the viewer knows there is a debt to be paid; "we don't have an answer" is a withholding move that also signals honesty. |
| 12 | **Pay off with the shortest sentence in the scene** | `094y1Z2wpJg` 86.50–92.34 "But 4 goes to 2, goes to 1, so we're in a loop, and the lowest number is 1." · `6akmv1bsz1M` 45.24–48.78 "Instead, they seem to stop, frozen in time." · `ZMByI4s-D-Y` 74.16–75.24 "About 14 metres apart." → 78.16–81.82 "That is shocking. That is shockingly round." | After a long setup, a short declarative lands as the answer; the reaction line ("That is shocking.") tells the viewer how to feel about it. |
| 13 | **"You might think X — but / except" strawman pivot** | `qevIIQHrJZg` 72.34–82.66 "Now you might think spikes would be the downfall of an inflatable robot, but even if it's punctured, as long as you have sufficient air pressure, the robot keeps going." · `WbM7GP7QoEM` 113.32–116.64 "Now, you might be thinking, maybe these massive waves are just tsunamis." → 126.16–130.62 "Except, if one passed by you in the open ocean, you probably wouldn't notice it." · `6akmv1bsz1M` 14.18 "so you'd expect him to speed up" | The objection is voiced before the viewer can voice it, so the correction feels like a conversation. Expectation-break phrasing appears 11 times in 9/30 clips (0.91/1k words; Zack 3 hits in 3/56, 0.51/1k — not unique to Ver, but executed with a demo). |
| 14 | **Replace the picture, don't just negate it** | `eyZEqSPeMwg` 37.12–42.50 "But that's not actually what happens. It's not as much that space is curving as that time is stretching." · `qevIIQHrJZg` 33.54–42.58 "These robots can be made out of almost any material, but they all follow the same basic principle. Powered by compressed air, they grow from the tip." | A correction alone leaves a hole; the replacement ("time is stretching"; "they grow from the tip") is short, concrete and visual, so the viewer leaves with a new picture. |
| 15 | **Hedged superlative / candid aside lowers the lecture tone** | `eyZEqSPeMwg` 0.00–5.70 "This might be the most ambitious long shot precision experiment that I've ever seen." · `NiCgcUTL9_Q` 32.54–36.86 "Now, legally, we cannot shoot a crossbow indoors. Luckily, I am pretty quick." · `qevIIQHrJZg` 8.96–13.38 "Although it looks kind of simple and cheap, it has dozens of potential applications, including one day maybe saving your life." · `GcdB5bFwio4` 140.50–141.10 "You might think we're gross." | Hedges and jokes make the narrator sound like a person, not a press release; they also create a small drop in intensity before the next claim. |

### 4.2 How the opening usually runs (synthesis of §3 + Table 4.1)

A compact description of the 15-s logic in the modern clips [interpretation built from transcript + seen]:

1. **Something is on screen before anything is claimed**: a truck dumping balls, aerogel in fingers, a red LED in the dark, an Enigma keyboard, a black hole with a red prohibition sign, a storm over two gas platforms, a crossbow in a dark workshop. Speech either begins at 0 s *about the thing* or is held for 2–15 s.
2. **A claim or a naming sentence fixes what the thing is** — usually a statement ("These are shade balls", "This is the most dangerous problem in mathematics", "You can never see anything enter a black hole").
3. **The claim is complicated by an expectation break**: "contrary to what you may have heard… not X", "You'd expect… But that is not what you see", "But blue was almost impossible to make", "They pay for their power" in a Short's logic. The pivot word is nearly always a short **But / Except / Instead / Contrary to**.
4. **The opening ends by putting a question or a promise on the table**: "So what are they really for?", "Here's how it works. Pick a number, any number.", "so what should you do?", "What makes the Chelyabinsk incident kind of embarrassing is…", "why do we struggle to detect…?" (at 123–133 s, so the "opening" can run long).
5. **Then the mechanism starts with something the viewer can hold**: a number (7 → 22 → 11 …), a prop (a straw, a softball, a marble, a ball bearing), a rule ("If the number is odd…"), a role ("you are the manager").

### 4.3 How the payoff is built — and what the first 150 s does *not* show

* **Payoffs inside the window are short and concrete**: `094y` loop at 86.5 s; `AeJ9` "99.8% air" at 16.4 s and the bunny-melting demo at 61.7–117 s [transcript + seen]; `ZMBy` "About 14 metres apart." at 74 s; `6akm` "frozen in time" at 45.2 s; `AF8` red LED at 3.5 s; `KfOD` superfluid transition at 28.8–33.3 s and the aerogel leak demo at 37.5–50 s [transcript/seen].
* **Many openings are still unpaid at 150 s**: `uxPd` asks "So what are they really for?" at 17.7 s and the answer is not in the 150 s window; `4Wrc` ends the window on three questions; `eyZ` ends the window with "We don't have an answer to that question" and challenges ("three massive challenges"); `qev` reaches the robot's origin at 105.8 s but not the payoff of "save your life"; `WbM7` at 150 s is still explaining what a tsunami is. **Withholding for minutes is a long-form privilege**; what transfers to a 35–45 s Short is the *shape* of the debt (ask → delay by one concrete beat → pay with a short line), not the duration.
* **"Aha" is usually a reframe**: "It's not as much that space is curving as that time is stretching." (`eyZ` 37.1–42.5); "But 4 goes to 2, goes to 1, so we're in a loop" (`094y` 86.5–92.3); "Instead, they seem to stop, frozen in time." (`6akm` 45.2–48.8). The new picture is stated in a clause short enough to remember.
* **Stakes language is saved for the frame, not sprinkled**: "deaths of millions of people, including himself" (`IV3d` 0–9.2), "wiping out most, if not all, life on Earth" (`4Wrc` 134.1–140.0), "every vessel was at risk" (`WbM7` 89.8–94.0), "worth billions" (`AF8` 70.1–72.2), "this airplane changed the nature of warfare" (`A_5xG` 102.2–105.9), "we don't have an answer to that question" (`eyZ` 106.8–113.5). The rest of the time the register is ordinary and specific.

### 4.4 What is *not* in the first 150 s (so any claim about it is general inference)

* No ending/CTA, no full resolve for most clips, no "sponsor break at the end" (three clips have sponsor reads *inside* the first 30 s: `4Wrc`, `qev`, `IV3d`).
* No evidence about retention, comments or re-watches; no A/B tests. View rank cannot validate a hook because of age and channel trust (§7).
* Claims like "open loops raise retention" or "the average viewer decides in 3 seconds" are **general inference from outside this dataset** and are not used as evidence here. Likewise, general-knowledge Veritasium habits not seen in these 30 clips (e.g. "the curious part is…", "but here's the thing") are not treated as measured; "but here's the thing" in fact returns **0 hits** in the 30 clips.

---

## 5. How Veritasium talks

### 5.1 Measured token rates (per 1,000 words, pooled over the 150 s clips)

Source: `language.counts` in the JSON (`scripts/extract.py` lines 397–414; the regex for "you" catches you/your/you're/you'll/you've; "we" catches we/our/us; "negation" catches not/never/no/nothing/nobody/none). Counts are ASR-text counts; punctuation-dependent rows ("question_marks") and digit characters ("numbers_digits") carry ASR caveats. Pooled words: Ver all 12,143; Ver modern 7,827; Zack 5,826.

| Token (JSON field) | Ver all (30) | Ver modern (20) | Zack (56) |
|---|---|---|---|
| you / your (`you_your`) | 15.6 | 13.9 | 20.3 |
| I / me / my (`i_me_my`) | 13.3 | 7.0 | 1.7 |
| we / our / us (`we_our`) | 14.0 | 12.1 | 1.0 |
| they / their / them (`they_their`) | 11.7 | 14.1 | 18.0 |
| but | 8.7 | 8.4 | 11.7 |
| so | 11.7 | 10.5 | 4.6 |
| now | 4.0 | 3.3 | 2.2 |
| if | 4.9 | 5.4 | 4.5 |
| ? marks (`question_marks`) | 8.6 | 7.9 | 2.1 |
| digit characters (`numbers_digits`) | 39.3 | 50.7 | 33.3 |
| negation | 5.2 | 5.9 | 3.9 |
| here's / here is / here are (`here_is`) | 0.3 | 0.4 | 0.2 |
| imagine | 0.2 | 0.3 | 0.5 |

Per-clip spread matters: for "you/your" the per-clip medians are almost identical (Ver modern 9.7 vs Zack 9.1 per 1k; Ver p10–p90 2.6–30.5, Zack 0.0–66.3) — Zack's pooled mean is pulled up by a handful of very "you"-heavy Shorts. Full per-video distributions: `s4/s4_stats.json` → `discourse.*.per_video_per_1000w` [measured].

Phrase-family counts over the same transcripts (`s4/s4_families.py` → `s4/s4_families.json`; "hits" = regex matches, "clips" = clips with ≥1; Zack's 56 clips are full Shorts, Ver's are 150 s windows):

| Pattern (regex family) | Ver hits | Ver clips | Ver /1k words | Zack hits | Zack clips | Zack /1k words |
|---|---|---|---|---|---|---|
| Expectation-break family (`you might think`, `you might be thinking`, `you'd expect`, `you may have heard`, `contrary to`, `might seem`, `a lot of people think/would say`, `you'd think`, `you probably`, `you'd never guess`) | 11 | 9/30 | 0.91 | 3 | 3/56 | 0.51 |
| `this is a video about` / `in this video` | 3 | 3/30 | 0.25 | 0 | 0/56 | 0.00 |
| `here's how` / `here's why` | 1 | 1/30 | 0.08 | 0 | 0/56 | 0.00 |
| `imagine` / `picture this` | 3 | 3/30 | 0.25 | 3 | 3/56 | 0.51 |
| `what if` | 1 | 1/30 | 0.08 | 0 | 0/56 | 0.00 |
| `so what` / `what if` / `what about` | 9 | 7/30 | 0.74 | 0 | 0/56 | 0.00 |
| `like a` / `kind of like` / `sort of like` | 11 | 6/30 | 0.91 | 1 | 1/56 | 0.17 |
| `as tall as` / `the size of` / `about the same` | 5 | 5/30 | 0.41 | 0 | 0/56 | 0.00 |
| `not just` / `not only` | 7 | 6/30 | 0.58 | 1 | 1/56 | 0.17 |
| `actually` | 31 | 16/30 | 2.55 | 8 | 8/56 | 1.37 |
| `just` / `simply` / `basically` | 74 | 26/30 | 6.09 | 29 | 21/56 | 4.98 |
| sentence-initial `okay` / `well` / `so` | 98 | 26/30 | 8.07 | 25 | 20/56 | 4.29 |
| `probably` / `maybe` / `might` | 19 | 10/30 | 1.56 | 10 | 7/56 | 1.72 |
| `let's` / `we're going to` / `I'm going to` | 22 | 11/30 | 1.81 | 2 | 2/56 | 0.34 |
| `you might think` (literal) | 2 | 2/30 | 0.16 | 3 | 3/56 | 0.51 |
| `kind of` / `sort of` | 19 | 9/30 | 1.56 | 4 | 3/56 | 0.69 |
| `I mean` | 6 | 6/30 | 0.49 | 1 | 1/56 | 0.17 |
| `but here's the thing` / `here's the thing` | 0 | 0/30 | 0.00 | 0 | 0/56 | 0.00 |

[measured; `s4/s4_families.json`. Note: Ver windows are 150 s and Zack Shorts are ~35 s, so compare the **per-1,000-word** rates, not the clip counts. The "you/your" splits in §5.2 come from the same file (word start < 15.0 s / < 30.0 s): Ver has you/your in the first sentence in 5/30, in the first 15 s in 12/30 and in the first 30 s in 19/30 (I/me/my in the first sentence: 7/30) — the 19/30 includes the contraction "You'd" (`JsBZOcqZerk` at 24.66 s); on the five forms you/your/you're/you'll/you've alone it is 18/30 (audit round2-A); Zack has you/your in the first 15 s in 25/56 clips and in the first 30 s in 28/56, but that includes the ASR-failed `fRB508Qj3eQ` (hallucinated "I'll see you next time." at 2.76 s) — on the 55 narrated clips the counts are **24/55** and **27/55** (audit A independently reports 24/56 and 27/56).]

### 5.2 What that sounds like

* **Conversational, with "so/now/well" as hinges rather than decoration.** "So what are they really for?" (`uxPd` 17.68); "So, Dr. Phil, what's going on here?" (`1ZcOusmB4Ls` 6.10); "Okay, we're going to apply two rules." (`094y` 26.72); "Well, to start, let's say only one person is allowed in each room…" (`OxGs` 26.00); "So where did the idea for this device come from?" (`qev` 105.80). Measured: sentence-initial So/Well/Okay 8.07/1k in 26/30 clips vs 4.29/1k in Zack; "so" 10.5/1k modern vs 4.6. Caveat: the 10 low-view clips are largely vlog/interview/dialogue, which inflates the conversational markers; the modern-only "so" rate is still 10.5/1k.
* **Direct address arrives after the setup, not as the opener.** "you/your" in the first sentence: 5/30; anywhere in the first 15 s: 12/30; in the first 30 s: 19/30 counting "You'd" (`JsBZOcqZerk` 24.66 s), or 18/30 on you/your/you're/you'll/you've alone (Zack: 24/55 narrated clips in the first 15 s and 27/55 in the first 30 s; 25/56 and 28/56 if the ASR-failed `fRB508Qj3eQ`, whose hallucinated line contains "you", is included). When it arrives it is doing work: "He looks back at **you**, shaking his fist at a constant rate" (`6akm` 10.14–13.64); "the point beyond which not even light can escape" is defined for you; "you are the manager" (`OxGs` 11.96–15.04); "if one passed by **you** in the open ocean, **you** probably wouldn't notice it" (`WbM7` 126.16–130.62); "a correction term needed in the equations that might completely change **your** understanding of the universe" (`eyZ` 132.74–139.04, transcript).
* **Short punches mixed with long carriers.** `094y`: "Seven?" (1 word) / "Good choice." (2) inside a 32-word worked example; `AF8`: 9-word opener "LEDs don't get their color from their plastic covers." followed later by 42-word "If only we could make blue…" sentence; `ZMBy`: "About 14 metres apart." (4 words) right after the "highest mountain in the lowest valley" setup. Pooled p10 3 / p90 24.7 words (modern) vs Zack 7 / 24; per-clip share ≤8 words: modern median 27.9% vs 12.7% [measured].
* **Signposting is plain, not theatrical.** "Here's how it works." (`094y` 21.14–22.38); "Now the conjecture is this." (`094y` 93.24–94.62); "This is a video about the real science of black holes, white holes, and wormholes." (`6akm` 107.02–115.12); "So are those numbers actually random? Well, that seemingly simple question turns out to connect finding diamonds in Minecraft to the development of the first nuclear weapons to the security of the entire digital world. This is a video about the near impossibility of creating true randomness." (`uXuQ` 87.98–105.44); "Now, you might be thinking…" (`WbM7` 113.32); "you'd expect" (`6akm` 14.18); "And the truth is, this happens all the time." (`4Wrc` 101.80–104.14). **"but here's the thing" = 0 hits; "here's the thing" = 0 hits** — the cliché is not his actual tic; "so", "now", "here's how it works" and "you might think" are.
* **Hedging, self-correction, candid asides.** "This might be the most ambitious long shot precision experiment that I've ever seen." (`eyZ` 0.00); "which kind of makes sense because it is 99.8% air" (`AeJ9` 16.42); "Now, legally, we cannot shoot a crossbow indoors. Luckily, I am pretty quick." (`NiCgc` 32.54–36.86); "Although it looks kind of simple and cheap…" (`qev` 8.96); "maybe these massive waves are just tsunamis" (`WbM7` 113.32); "I mean, what's the big deal?" (`og1Cz` 70.88); "I mean, they're mostly liquid" (`AeJ9` 137.92). Counts in 150 s (`s4/s4_families.json`): "kind of/sort of" 19 hits in 9/30 clips (1.56/1k; Zack 0.69/1k); "I mean" 6 hits in 6/30 (Zack 1 hit in 1/56); "probably/maybe/might" 19 hits in 10/30 (1.56/1k; Zack 1.72/1k); "actually" 31 hits in 16/30 (2.55/1k; Zack 1.37/1k). Possible repairs visible in the ASR — "the rocket ship appears to be slowing down. one." (`6akm` 24.82–24.98), "fallen fallen" (`6akm` around 73.14), "That's much." (`WbM7` 110.84–111.36) — may be speech disfluency or ASR error; either way the transcript stays casual rather than polished-scripted [transcript; cause unverified].
* **Stakes language is concrete and rare.** "deaths of millions of people, including himself" (`IV3d` 0.00–9.22); "wiping out most, if not all, life on Earth" (`4Wrc` 134.12–140.0); "every vessel was at risk" (`WbM7` 89.78–93.96); "changed the nature of warfare" (`A_5xG` 102.24–105.94); "including one day maybe saving your life" (`qev` 13.88–16.74); "They knew it would be worth billions." (`AF8` 70.08–72.16). Negation density 5.9/1k (modern) vs 3.9 Zack.
* **Numbers in speech are frequent but always attached.** Modern Ver clips carry 50.7 digit characters per 1,000 words (Zack 33.3), i.e. roughly 20 digit characters per 150-s clip (median 402 words). The figures come in clusters attached to a visible or visualisable thing: 1.22 g / 99.8% (`AeJ9`), 10.3 m / 100 m / 33 ft / 10 m (`qiiF`), 96 million (`uxPd`), 8 m / 18.5 m / 25.5 m / three weeks / 25 m (`WbM7`), 20 m / 13 m / 24 tons / 80 km / 109 aircraft / 17 days (`A_5xG`). The numbers are spoken *with* something to look at (hands, props, graph, CG), not read as a list.

---

## 6. What Film 003 should borrow — and what it must not

Context reminder: Film 003 is a **35–45 s Zack-format Short**, no host, about why US power bills are rising with AI data-center demand (PJM capacity auction, ~$29 → cap $337.83 per MW-day, $29B estimate, a new cost-allocation law). Current script (`data/ours/script_ours.json`): 185 words, 20 sentences, avg sentence 9.2 words, max 19, FK grade 5.0, "you/your" 6, "I/me/my" 0, "we/our" 0, "?": 2, "but": 1, "so": 1; one "so why" question at sentence 5, a "but" turn at sentence 19, and a short closer ("And you're paying for it every month."). The rules below are **[interpretation]** built on the measurements above; "derived" figures from the script's own numbers are marked **[unverified]** until someone checks the underlying PJM data.

### 6.1 Borrow list (12 rules)

| # | Rule | Evidence | For Film 003 |
|---|---|---|---|
| **B1** | **Open on a concrete thing, person or event — not on the topic.** | First sentences name a thing, date, place or person: "These are shade balls.", "This is aerogel…", "In 1887, a young physics teacher…", "On October the 4th, 1957, the first satellite, Sputnik 1…", "The Drobner gas platform was caught between two storms in the North Sea." 7/30 begin "This is/These are" (10/30 begin "This/These"); 14/30 have no face on screen in the first 5 s [measured/seen]. | Frame 0 should be a thing: the bill with its line item highlighted, or the auction number. Say the thing's name in the first 4–6 words ("This is a capacity charge." / "This is the auction that sets your power bill."), then "Your power bill is going up." works as the second beat. Don't open on an abstract noun ("AI demand") or a talking head. |
| **B2** | **Use the label → myth → open-question triple inside the first ~10 s.** | `uxPd`: "These are shade balls." (4.0) → "contrary to what you may have heard, their main purpose is not to reduce evaporation" (11.1) → "So what are they really for?" (17.7). `AF8`: "LEDs don't get their color from their plastic covers." → on-camera red LED proof (3.5). [transcript] | Film 003 already has "They pay for their power." (L4) and "So why does your bill go up?" (L5). Add the missing myth sentence **before** L4/L5: "You might think you're paying for the data center's electricity." Then L4, then the question. The viewer's own assumption is the thing you get to break. |
| **B3** | **Do not open with a question, a "have you ever wondered", or a "what if".** | 27/30 statement first; 2/30 question first (`ZMBy`, `1ZcOusmB4Ls`); 1 imperative; only 4/30 have any "?" in the first 15 s; first "?" median 44.1 s among clips that ask [measured/coded]. Zack Shorts' automated first-sentence classes are also mostly statement/action: 38/56 (67.9%) "statement" — a bucket that includes two imperative instructions and the one ASR-failed clip `fRB508Qj3eQ` (whose hallucinated line was classified statement; 37/55 on narrated clips) — plus 9 If/When, 4 You/Your, 3 Have-you-ever, 1 question-word, 1 "Imagine" (`aggregate.json.openers`). | Keep "Your power bill is going up." as a declarative (6 words, strong). Do not rewrite it as "Have you ever wondered why your power bill keeps going up?" — that is neither Veritasium's pattern nor Zack's majority pattern. |
| **B4** | **Put the viewer inside the mechanism in one sentence.** | `6akm` "Imagine you trap your nemesis in a rocket ship and blast him off towards a black hole."; `OxGs` "This is the Hilbert Hotel, and you are the manager."; `WbM7` "if one passed by you in the open ocean, you probably wouldn't notice it." [transcript] | One role sentence at the mechanism: "You're the grid operator. You have to keep a power plant ready for a spike that may never come." That is the script's own claim ("the grid has to be ready for them all the time") turned into a position the viewer can stand in. Keep it to ~12–14 words. |
| **B5** | **Set up the expectation, then break it with a short "but/except" sentence.** | "you'd expect him to speed up. But that is not what you see." (`6akm` 14.2 → 19.4); "you might think spikes would be the downfall… but…" (`qev` 72.3); "you might be thinking, maybe… tsunamis… Except…" (`WbM7` 113.3 → 126.2). Expectation-break family 11 hits in 9/30 Ver clips (0.91/1k words) vs 3 hits in 3/56 Zack (0.51/1k); modern "but" 8.4/1k [measured]. | "They pay for their power. **But** the grid still has to be ready for them all the time." Or: "You'd expect the data center to pay for its own power. It does — for what it uses." [uses script's own claim] Then the turn. Only one "but" turn needed before the end; the script's current "But it's part of it now." keeps the last one. |
| **B6** | **Physicalize the numbers: 2–4 hard numbers, each on a visible anchor, with one "times / as X as" comparison.** | Modern Ver: 50.7 digit chars per 1k words (Zack 33.3); "as tall as / the size of / about the same" 5 clips vs 0/56 Zack; "like a / kind of like" 0.91 vs 0.17/1k. `WbM7`: "25.5 meters tall… as tall as a nine-story building." `A_5xG`: "no bigger than this ball bearing." `6wr`: "about the same impact as a mid-sized car going nearly 200 km per hour." `AeJ9`: "1.22 grams… 99.8% air." [transcript/measured] | The script's numbers are $29 → $337.83 per MW-day and $29B. Using the ledger-exact reserve price behind the script's spoken "twenty-nine dollars" ($28.92; 05 §4.4): $337.83 ÷ $28.92 = **11.68×**, ≈11.7× ("more than eleven times higher"; [unverified derived]; harmonised with 05 §4.4) — put both bars on screen and say the multiple; put $29B on a per-household or per-state shape only if verified [unverified], otherwise show it as a stack/ledger rather than a naked 18-word sentence. Keep "Including your bill." (3 words) as the anchor line after the mechanism, not after the numbers. |
| **B7** | **Ask, withhold for one concrete beat, then pay off with the shortest sentence in the script.** | `uxPd`: question at 17.7 → "To find out, I'm visiting…" → answer withheld for minutes (don't copy the duration). `094y`: 60+ s of "Pick a number… 3 times 7 is 21" → "so we're in a loop, and the lowest number is 1." `ZMBy`: "About 14 metres apart." → "That is shocking." `AeJ9`: "99.8% air" → "99.8% AIR" caption at 16–21 s. [transcript/seen] | After "So why does your bill go up?" do **not** answer immediately as L6 currently does. Insert one picture: the auction clearing price line jumping (29 → 337.83), or a power plant sitting idle. Hold ~0.5 s. Then answer in 3–5 words as its own sentence ("Because the grid pays it to wait." / "Standby."), and only then let L7–L9 explain. Save the on-screen punch caption ("STILL THERE." / "11×") for that turn, as Ver saves "99.8% AIR" for 16 s. |
| **B8** | **Mix 3–6-word punches with one or two 22–28-word "carrier" sentences; don't be uniformly short.** | Ver modern pooled sentence words p10 3 / p50 11 / p90 24.7 / p99 50.5 (mean 13.40; all-30 mean 14.49); the median modern clip has 27.9% of sentences ≤8 words (p10 13.6, p90 56.8) and 10.3% ≥25 words (p10 3.4, p90 16.9); Zack pooled mean 15.25, 12.7% / 0%. [measured] | Film 003 is currently 20 sentences, avg 9.2, max 19: plenty of punches, no carrier sentence. Add **one** longer sentence at the mechanism or numbers (e.g., a 22–26-word sentence explaining why a capacity auction exists), then snap back to "Including your bill." (3). Keep "The costs already in your bill? Still there." as a 2-sentence beat. |
| **B9** | **Use "so" as the causal hinge and 1–2 plain signposts; skip "but here's the thing".** | Modern Ver: "so" 10.5/1k vs Zack 4.6; "?" 7.9 vs 2.1/1k; sentence-initial So/Well/Okay 8.07 vs 4.29/1k; "here's how it works" (`094y` 21.14), "Now the conjecture is this." (`094y` 93.24). "but here's the thing" 0 hits in 30 clips. [measured/transcript] | The script's "So why does your bill go up?" is right. Add at most one more signpost — "Here's how it works." after the question — and let the one "?" carry the curiosity. No rhetorical-question pile-up (2 question marks in 185 words is already ≈10.8/1k, above Ver's 7.9/1k; don't add more unless you cut words elsewhere). |
| **B10** | **Keep one human hedge and one conversational aside; not three.** | "actually" 31 hits in 16/30; "kind of/sort of" 19 hits in 9/30; "probably/maybe/might" 19 hits in 10/30; "I mean" 6 hits in 6/30 (150 s). Examples: "which kind of makes sense because…" (`AeJ9`), "maybe these massive waves are just tsunamis" (`WbM7`), "Although it looks kind of simple and cheap…" (`qev`). [measured/transcript] | Keep L18–L19 ("AI isn't the only reason your bill is rising. But it's part of it now.") — that is the Ver hedge-plus-pivot move in seven words. Do not add "kind of", "actually", "basically" elsewhere; at 110–130 words, two hedges is the ceiling. |
| **B11** | **Borrow vocal dynamics and two or three placed silences — not a slower or faster rate.** | wps identical (2.71 vs 2.81; modern 2.67); RMS dynamic 19.9 dB (modern 20.2) vs 13.4 dB all-era Zack (14.2 dB 2026 Zack); pauses ≥0.5 s with non-speech gaps >5 s excluded: 0.131/s all, 0.155/s modern vs 0.029/s Zack (all-gap values 0.128 and 0.154); pauses ≥0.8 s 0.058/s all, 0.064/s modern vs 0.000/s; every Ver clip has ≥1 pause ≥0.5 s (30/30) vs 37/56 Zack clips; in-speech longest gap median 2.16 s (>5 s excluded) vs 0.57 s (the 3.58 s / 40.18 s "longest gap" figures are all-gap/non-speech contaminated and are not used as targets); f0 range +1.7 st (modern +2.2) with f0 std equal (5.82 vs 5.70). [measured; `s4/s4_pauses.json`] | In the VO/TTS: keep 2.7–2.9 wps. Pull level down on "They pay for their power."; push on "But it's part of it now."; widen pitch on the contrast word ("**eleven** times" / "**Still** there."). Place two or three real stops of 0.4–0.7 s: one before the answer sentence, one before "Still there.", one before "And you're paying for it every month." Even the gaps-excluded median rate of ≥0.5 s pauses (0.13–0.16/s) would be ~5–6 pauses in 40 s, which is too many for a Short; borrow the presence of deliberate stops and dynamics, not the dose. |
| **B12** | **Make the "aha" a replacement picture, and end on the viewer's stake.** | `eyZ`: "It's not as much that space is curving as that time is stretching."; `6akm`: "Instead, they seem to stop, frozen in time."; `IV3d`: "including himself." `4Wrc`: "wiping out most, if not all, life on Earth." [transcript] | The replacement picture for Film 003: "the grid pays power plants to sit ready — and you pay for that readiness." Say it as a short sentence and show it (plant idling + bill line). The existing closer "And you're paying for it every month." is the right register — personal, not apocalyptic; put the bill visual back on screen and hold it for ~1 s after the line. Don't add a new fact after it. |

### 6.2 What Film 003 must NOT borrow

| # | Do not borrow | Evidence / reason |
|---|---|---|
| **N1** | **The long-form clock: silent or content-free openings.** | `4Wrc` has no content speech until **15.24 s** (sponsor at 7.98 s); `1ZcOu` 6.1 s, `xmYss` 6.3 s, `uxPd` 4.0 s before first speech; 7/30 wait ≥2 s; first "?" median 44.1 s. In a 40 s Short, 15 s is 38% of the runtime. If Film 003 uses a visual cold open, cap it at ~1–1.5 s and keep speech or a strong sound cue under it. |
| **N2** | **Multi-minute withholding and multi-question agendas.** | `uxPd` asks "So what are they really for?" at 17.7 s and answers it minutes later; `4Wrc` ends the 150 s window with three questions (123.5–145.1 s); `6akm` says "This is a video about…" at 107–115 s after a whole thought experiment; `eyZ` has "three massive challenges". In 35–45 s, one question → one answer → one turn is the whole budget. |
| **N3** | **Host persona, field-trip authority and "I" stories.** | `pir_muTzYM8` "I'm here at the Navy's Indoor Ocean at Carderock." → "I came in and I'd seen some pictures, but I just walked in here, and it's just, it's insane."; `AeJ9` "I have long been fascinated by aerogel so actually flew out to aerogel technologies in Boston to find out"; `8EGX` "I'm just packing my bag for Alaska". Ver "I/me/my" 7.0/1k modern, 24.8/1k low-view (vs Zack 1.7/1k). Film 003 has 0 "I/me/my" — keep it that way; there is no host to be charming. |
| **N4** | **Interview / multi-speaker dialogue openings.** | Low-view group: `1ZcOu` ("So, Dr. Phil, what's going on here?"), `8EGX` (TV interview clip), `_xU3` (survivor interview), `akIB`, `qiiF` — 40–90-word ASR sentences, two speakers, slow setups. Not buildable in ~100–130 words of VO. |
| **N5** | **Sponsor reads inside the opening.** | `4Wrc`'s literal first sentence is a sponsor line at 7.98 s; `qev` 18.36–22.58 s ("This video is sponsored by Morning Brew"); `IV3d` 24.10–28.14 s. A 40 s Short has no spare 4 s for a sponsor read. |
| **N6** | **Ver's low-motion, lock-off visual grammar.** | Modern Ver: 1.43 px mean motion, 3.8% strong-motion frames, 4.25 s median shot. Zack: 4.51 px, 39.4%, 5.50 s. A Zack-format Short is a moving graphic; do not adopt 4–6 s static shots or slow-motion "calm" because Veritasium does. Borrow the voice rhythm, not the frame. |
| **N7** | **Chasing Ver's cuts/min as a number.** | Modern Ver cuts 8.2/min vs Zack 6.6/min, but with ~10× fewer high-motion frames (3.8% vs 39.4%). The higher cut count comes from studio multi-cam, graphics and inserts; copying cuts into a 40 s Short just to match 8.2/min would fight the Short's existing visual grammar. |
| **N8** | **Scaling hedges, fillers and "so/well/okay" to 40 s at Ver's rate.** | In 150 s: "actually" 31 hits/16 clips, "kind of/sort of" 19/9, "probably/maybe/might" 19/10, "I mean" 6/6, sentence-initial So/Well/Okay 98/26 (8.07/1k). At 110–130 words, that rate would be ~1 hedge and ~1 filler — enough; Ver's density only works because there are 150 s to absorb it. |
| **N9** | **The "no on-screen text / no title needed" luxury.** | Only 8/30 clips show burned-in text in the first 5 s; 14/30 show no face. That works because the title, thumbnail, channel name and subscriber intent already frame the clip. A Short is discovered cold in-feed: keep the subject legible in frame 1 and on-screen numbers on; use Ver's trick of saving a *punch caption* (e.g. "STILL THERE." / "11×") for the turn, not of going caption-free. |
| **N10** | **Promising an answer and not paying it inside the Short.** | uxPd, 4Wrc and eyZ have not paid off their opening question by 150 s. In 35–45 s, the "So why does your bill go up?" debt must be paid within ~10–15 s, and the last line must be earned by the mechanism, not by a new promise. |

### 6.3 A 40-second beat budget (illustrative, [interpretation])

Derived only from the moves above and Film 003's current sentence inventory; not a mandate for the script owner.

| Time | Beat | Borrowed from |
|---|---|---|
| 0–3 s | Frame 1 = bill/auction number; first line names the concrete thing ("This is a capacity charge." / "Your power bill is going up.") | B1, B3 |
| 3–7 s | Viewer's assumption + label: "You might think…"; "They pay for their power." | B2, B5 |
| 7–10 s | "So why does your bill go up?" + hold ~0.5 s on a price graph or bill | B7, B9 |
| 10–20 s | Mechanism: "You're the grid operator…" + "It pays power plants to sit ready…" + "Including your bill." | B4, B8, B12 |
| 20–33 s | Numbers in visuals: $29 → $337.83 ("more than eleven times", [unverified derived]); $29B as a stack/ledger only if verified | B6 |
| 33–38 s | The turn: the auction just cleared at the cap; "The costs already in your bill? Still there." (use the new-law sentence here only if the runtime holds 45 s) | B2, B7 |
| 38–43 s | Hedge + final pivot + button: "AI isn't the only reason your bill is rising. But it's part of it now." … "And you're paying for it every month." Held pause before the last line; bill visual returns. | B10, B11, B12 |

---

## 7. Gaps and caveats

1. **150 s window only.** For the newest group it is 5–9% of the video for six of the seven clips with duration data (the seventh, `ONAuUyml0yI`, is 49%; `KfODG5REyss` has no duration); for the top 12 it is 7–41%; for the old low-view 10 it is 32–62%. Endings, act structure, payoffs after 150 s, and the real "aha" placement are unseen for most of the long-form sample. Statements like "Veritasium withholds for minutes" are based on the opening window only.
2. **Contact sheets cover 0–90 s at 1 fps** (not 150 s), with 180×320 stretched tiles. Cuts, gestures, text flashes or motion that happen between whole seconds are missed; the 0–5 s descriptions are therefore at 1-s resolution, and aspect ratio cannot be judged from the sheets. The 0–23 s crops are in `s4/crops/`.
3. **ASR limits.** `small.en` produced proper-noun errors (`Drobner`/Draupner, `Hollanyack`/Holonyak, `Claire`/Clair Patterson, `Erdosz`/Erdős, `Nishia`/Nichia) and recognition slips (`era`/arrow, `bike`/pinger, `stale`/still, "shade valves" for shade balls, "That's much."), run-on "sentences" of 70–168 words in dialogue clips, and wrong sentence splits (`So, Dr.`; `At the Lumiere Place Casino in St.`). Sentence length, FK grade, and all punctuation-based counts are ASR-dependent.
4. **Question marks are model punctuation, not phonetics.** Machine reading: 1/30 first sentences end in "?", 4/30 clips have a "?" in the first 15 s, 104 "?" total, first "?" median 44.1 s among the 24 clips that ask. Manual reading raises questions-first to 2/30 (adds `1ZcOusmB4Ls`), and `GcdB5bFwio4`'s first complete sentence is also a question. `uxPd`'s unmarked "96 million shade balls" is likely a spoken confirmation question. Treat counts as approximate (±1 per clip); the qualitative claim (questions are rare in the first 15 s and usually arrive later) is robust.
5. **Voice metrics are not voice-only, and "pauses" in the raw JSON include non-speech gaps.** f0 and RMS come from the delivered audio track; music beds, SFX, room tone and field recording are included. Pause detection uses gaps between ASR word timings, so scene-change silences, music/montage stretches and speaker turns count as "pauses" in `aggregate.json`: 12/30 Ver clips contain a gap >5 s (max **40.18 s** in `xmYss_hNF4Q`; 23.72 s `og1CzUmnSlE`; 12.34 s `uxPdPpi5W4o`; 1 clip in Zack, 6.52 s). §2.2 therefore reports both all-gap and gaps-excluded (>5 s) versions; excluding the >5 s gaps and subtracting them from the speaking span leaves the ≥0.5 s and ≥0.8 s rates essentially unchanged (0.128→0.131 and 0.060→0.058/s), so the "longer stops in Ver" finding is robust, but **`aggregate.json`'s "longest pause" (`max_s`) is a longest word gap, not a speech pause**: median 3.58 s (p10 1.21, p90 10.18) for Ver vs 0.57 s Zack; with >5 s gaps excluded the longest remaining gap is 2.16 s median (p10 1.21, p90 3.83) vs 0.57 s. Even the ≤5 s gaps can include music/transition stretches. The RMS gap (Ver 19.9 vs all-era Zack 13.4 dB; 2026 Zack 14.2 dB) is large and consistent, but should be described as "delivered-track dynamics", not "the voice is 6 dB more expressive".
6. **Pooled Ver f0 mixes voices.** The low-view group includes two-speaker dialogue (`1ZcOusmB4Ls` f0 median 191 Hz; `xmYss_hNF4Q` 194 Hz) and an interviewee (`_xU3IRbCbyQ` 80.5 Hz), and `ZMByI4s-D-Y` includes an older scientist's voice (165.7 Hz). The "modern top+new" subset (n=20) is the fairer host-led comparison and is reported alongside every table, but it is not purely single-host either (`uxPdPpi5W4o` includes interviewer/crew lines, and the newest group is 8 clips).
7. **Zack sample is aggregate-only here.** I did not re-view or re-code Zack Shorts; I used the JSONs and `aggregate.json`. I cannot describe their visuals, script structure, or voice production here, and I did not verify how the Zack voices were produced. The opening-form Zack numbers are the automated first-word classifier from `aggregate.json.openers`, not a manual reading; its 38/56 "statement" bucket (67.9%) includes two imperative instructions and the ASR-failed clip `fRB508Qj3eQ` (37/55 narrated clips), so "statement/action" is the accurate label.
8. **Views are not causal.** Top-viewed clips are 2013–2024 with years of accumulation; newest clips are 2–3 months old (as recorded); the "low-view" 10 are 2011–2013 videos with a different format (vlogs, interviews, field trips, shorter runtimes 242–469 s), a different subscriber base, and a different era of the channel — they are **not** a set of modern flops. Opening-class median views are confounded with stratum and must not be quoted as performance evidence. `KfODG5REyss` lacks title/views/upload because its direct rerun lost `.info.json`, so view analyses use n=29.
9. **Coding is judgment (single coder, no agreement statistic).** The seven hook classes, first-utterance forms, face/text counts and 0–5 s descriptions are mine; no second coder or inter-coder agreement statistic (κ) was computed, and there was no pre-tested codebook. About 6 clips fit more than one class (`uxPd` spectacle vs object; `4Wrc` spectacle vs claim; `GcdB` object vs banter; `akIB` object vs place; `A_5xG` staged story vs animation; `NiCgc` staged history vs spectacle; `qiiF` callback vs paradox). The coding file records alternatives (`alt_class`), and the class counts should be read as "roughly 7 object, 7 claim, 5 human story, 4 spectacle, 4 staged story, 2 place, 1 thought experiment" rather than as a precise partition.
10. **Explanation craft is descriptive, not tested.** No retention curves, no comment analysis, no A/B tests. "Why it works" and the Film 003 borrow rules are interpretation from the transcript and contact sheets. The PJM arithmetic in §6 ("11.68×" = $337.83 ÷ $28.92) uses the ledger-exact prices cited in 05 §4.4 (the script's spoken "twenty-nine dollars" / "three hundred and thirty-seven dollars, eighty-three cents"); it was not independently re-verified against PJM's auction data here and is marked [unverified].
11. **Coverage gaps inside the window.** The first 150 s rarely includes the full explanation (see §4.3); techniques that Veritasium may use later (long analogy chains, historical act structure, "but here's the thing"-style signposts — 0 hits here) are outside the data. The general-knowledge Veritasium clichés should not be quoted as findings from this sample.
12. **Film 003 scope.** Only the script JSON was checked; the VO's current measured prosody (in `data/ours/voice_ours.json`) and the current cut/visual plan were not re-analysed here. The 40-second beat budget in §6.3 is a demonstration of the borrowed moves, not a rewrite of Film 003.

---

## Appendix A — per-video Veritasium metrics (150 s clip each)

[measured; `data/ver/<id>.json`; rows ordered by stratum then views; `clip %` = 150 s ÷ full duration; `motion px` = mean optical-flow magnitude; `FK` = Flesch–Kincaid grade of the ASR transcript; `KfODG5REyss` has no title/views/upload metadata. Note: each JSON's `audio.pauses.max_s` is a longest ASR word gap, not a pause — 12/30 Ver clips contain a gap >5 s (max 40.18 s); capped pause statistics are in §2.2 and `s4/s4_pauses.json`.]

| ID | Grp | Views | Full s | Clip % | wps | f0 Hz | f0 rng st | f0 std | RMS dB | Cuts/min | Shot s | Motion px | FK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `uxPdPpi5W4o` | top | 113.6M | 727 | 21% | 2.31 | 117.8 | 19.8 | 7.60 | 17.4 | 8.0 | 6.38 | 2.59 | 8.4 |
| `4Wrc4fHSCpw` | top | 81.1M | 1206 | 12% | 2.44 | 132.3 | 18.0 | 5.79 | 20.9 | 6.8 | 4.25 | 0.75 | 8.7 |
| `AeJ9q45PfD0` | top | 63.7M | 721 | 21% | 2.71 | 140.9 | 11.0 | 4.29 | 22.8 | 9.2 | 4.25 | 1.73 | 5.2 |
| `AF8d72mA41M` | top | 58.1M | 2024 | 7% | 2.44 | 118.5 | 16.9 | 5.50 | 19.1 | 8.0 | 3.00 | 0.86 | 7.9 |
| `pir_muTzYM8` | top | 47.0M | 1225 | 12% | 2.81 | 139.3 | 11.1 | 4.61 | 22.5 | 6.0 | 6.38 | 1.85 | 5.9 |
| `094y1Z2wpJg` | top | 47.0M | 1329 | 11% | 2.54 | 126.3 | 11.9 | 4.83 | 23.4 | 2.4 | 11.25 | 0.67 | 6.1 |
| `IV3dnLzthDA` | top | 43.7M | 1497 | 10% | 2.27 | 132.3 | 17.5 | 5.77 | 24.7 | 9.6 | 3.50 | 0.91 | 9.2 |
| `GcdB5bFwio4` | top | 40.7M | 741 | 20% | 2.97 | 124.8 | 18.1 | 6.89 | 15.9 | 4.8 | 7.12 | 2.54 | 3.6 |
| `6akmv1bsz1M` | top | 39.1M | 2222 | 7% | 2.70 | 127.8 | 13.8 | 5.27 | 19.9 | 6.0 | 4.00 | 0.61 | 8.2 |
| `OxGsU8oIWjY` | top | 38.7M | 366 | 41% | 3.09 | 136.9 | 12.8 | 5.35 | 21.6 | 7.2 | 6.75 | 1.99 | 6.0 |
| `ZMByI4s-D-Y` | top | 38.5M | 703 | 21% | 2.44 | 165.7 | 23.3 | 7.84 | 19.3 | 6.4 | 4.75 | 1.38 | 6.0 |
| `qevIIQHrJZg` | top | 35.9M | 870 | 17% | 2.87 | 139.3 | 10.5 | 4.82 | 21.7 | 11.2 | 4.00 | 2.45 | 8.6 |
| `JsBZOcqZerk` | new | 23.1M | 2861 | 5% | 2.83 | 125.6 | 16.4 | 5.79 | 20.7 | 11.2 | 2.75 | 1.79 | 6.7 |
| `NiCgcUTL9_Q` | new | 18.3M | 2072 | 7% | 2.57 | 147.6 | 19.6 | 6.71 | 18.8 | 10.0 | 2.88 | 1.83 | 6.5 |
| `WbM7GP7QoEM` | new | 16.0M | 1684 | 9% | 2.80 | 154.6 | 20.1 | 7.10 | 19.8 | 8.4 | 5.50 | 1.26 | 6.2 |
| `A_5xGnBny0k` | new | 10.6M | 2247 | 7% | 2.73 | 124.1 | 18.8 | 6.92 | 17.9 | 10.8 | 2.75 | 1.49 | 7.4 |
| `eyZEqSPeMwg` | new | 9.0M | 2067 | 7% | 2.97 | 94.6 | 17.7 | 6.60 | 18.0 | 9.6 | 4.25 | 1.29 | 8.7 |
| `uXuQF_PPg5U` | new | 6.4M | 2328 | 6% | 2.65 | 133.0 | 15.6 | 5.85 | 19.9 | 8.4 | 3.00 | 1.21 | 7.3 |
| `ONAuUyml0yI` | new | 1.5M | 307 | 49% | 2.50 | 141.8 | 17.6 | 6.28 | 21.0 | 6.0 | 5.88 | 1.71 | 6.8 |
| `KfODG5REyss` | new | n/a | n/a | n/a | 2.24 | 126.3 | 16.1 | 6.17 | 20.5 | 9.2 | 2.75 | 1.12 | 6.3 |
| `knwiWm4DpvQ` | low | 0.48M | 296 | 51% | 2.75 | 133.8 | 18.4 | 6.17 | 20.5 | 7.6 | 2.75 | 0.63 | 7.6 |
| `6wr_Zw1uGY8` | low | 0.46M | 367 | 41% | 2.66 | 137.7 | 13.5 | 5.60 | 15.2 | 8.4 | 4.88 | 1.09 | 9.1 |
| `xmYss_hNF4Q` | low | 0.43M | 412 | 36% | 2.34 | 193.7 | 12.1 | 6.03 | 18.9 | 6.8 | 4.75 | 0.91 | 10.6 |
| `1ZcOusmB4Ls` | low | 0.43M | 242 | 62% | 3.05 | 191.4 | 18.1 | 6.98 | 19.7 | 4.8 | 6.38 | 0.72 | 5.3 |
| `_xU3IRbCbyQ` | low | 0.43M | 377 | 40% | 2.57 | 80.5 | 8.2 | 3.67 | 14.9 | 8.8 | 3.88 | 1.74 | 9.2 |
| `qiiFMRYUEQM` | low | 0.31M | 255 | 59% | 3.33 | 127.8 | 11.9 | 4.76 | 24.8 | 6.3 | 7.00 | 1.24 | 9.2 |
| `akIBlq5xAec` | low | 0.31M | 469 | 32% | 2.92 | 134.6 | 19.6 | 7.30 | 10.6 | 7.6 | 5.88 | 3.04 | 7.4 |
| `YHBvOOX3RJQ` | low | 0.24M | 433 | 35% | 3.25 | 122.0 | 15.1 | 5.49 | 22.6 | 7.2 | 6.25 | 0.78 | 6.7 |
| `og1CzUmnSlE` | low | 0.14M | 357 | 42% | 2.67 | 132.3 | 19.3 | 7.45 | 17.6 | 6.8 | 5.62 | 1.38 | 6.2 |
| `8EGXqZRwbzw` | low | 0.08M | 248 | 60% | 3.81 | 140.1 | 12.0 | 4.90 | 18.9 | 5.6 | 8.00 | 0.66 | 5.5 |

Check values against `data/ver/<id>.json` directly for any single row; aggregate medians in §2 come from `data/aggregate.json`.

## Appendix B — files written by S4 and how to reproduce

Everything except this memo lives under `s4/`:

| File | What it is |
|---|---|
| `s4/s4_stats.py` → `s4/s4_stats.json`, `s4/s4_stats_print.txt` | Delivery comparison (pulled from `aggregate.json`), computed extras, per-stratum summaries (with pooled sentence means and counts), opening timings, discourse token rates, phrase counts, per-video counts. Run: `python s4/s4_stats.py`. |
| `s4/s4_pauses.py` → `s4/s4_pauses.json`, `s4/s4_pauses_print.txt` | Round-2 audit fix F-A10: recomputes pause counts and rates with word gaps >5 s excluded as non-speech and subtracted from the speaking span (plus a 2 s cap), for Ver all/top/new/low/modern and Zack; lists the excluded gaps per clip. Run: `python s4/s4_pauses.py`. |
| `s4/openings_coding.json` | Hand coding of all 30 openings (hook class, form, face, text, 0–5 s visual description, content speech onset). |
| `s4/s4_coding.py` → `s4/openings_coded_full.json`, `s4/s4_coding_print.txt` | Merges the hand coding with the measured opening fields; prints class counts, class × stratum, form counts. Run: `python s4/s4_coding.py`. |
| `s4/crops/<id>_24s.jpg` (30 files) | 0–23 s contact-sheet crops (top 3 rows of each 1 fps 0–90 s sheet) used for the [seen] observations. Generated by `s4/crop.py`. |
| `s4/condense.py` → `s4/condensed.txt` | All 30 Ver transcripts with metrics and opening fields, grouped by stratum. |
| `s4/s4_families.py` → `s4/s4_families.json`, `s4/s4_families_print.txt` | Regex phrase-family counts for Ver (150 s) and Zack (full Shorts), the basis of the §5.1 phrase table and the /1k comparisons. Run: `python s4/s4_families.py`. |
| `s4/quotes.py` → `s4/quotes.txt` | Regex search over `audio.segments` used to locate verbatim technique quotes and repair/hedge examples. |
| `s4/inventory.py` | Sorted inventory of the 30 Ver records. |

Reproduce from the study root:

```
python s4/s4_stats.py
python s4/s4_coding.py
python s4/s4_families.py
python s4/s4_pauses.py
```

**Evidence summary for the borrow list:** every B-rule cites either a measured number (Tables 2.1–2.3, 5.1, phrase families), a verbatim timestamped quote in Table 4.1/§5.2, or a [seen] contact-sheet observation (§3.3). The interpretive layer is the mapping from those observations to Film 003's 35–45 s format; it has not been tested on an audience and should be treated as a design hypothesis for the Film 003 owner.

---

## Revision log (round-1 and round-2 audit fixes)

Applied 2026-12-25 from `audit/round1-A.md`, `audit/round1-B.md` and `audit/round1-C.md`. Only this document and files under `s4/` were changed. No other study doc was edited.

| Finding | Severity | What was wrong | Change made | Where |
|---|---|---|---|---|
| **F-A10** | Major | "The longest pause in a clip is 3.58 s vs 0.57 s" — 3.58 s is the **median** of per-clip longest word gaps; real maxima are 40.18 s (`xmYss_hNF4Q`), 23.72 s (`og1CzUmnSlE`), 12.34 s (`uxPdPpi5W4o`); these are non-speech music/montage gaps counted as pauses and they also inflate the speaking-span denominator. | Rewrote TL;DR #6, §1.2, §1.3, §2.2 (new capped rows + two explanatory paragraphs), §2.3, §2.4, B11 and §7 item 5. New script `s4/s4_pauses.py` → `s4/s4_pauses.json` recomputes pause rates with word gaps >5 s excluded from counts and subtracted from the speaking span (plus a 2 s-cap sensitivity check), for Ver all/top/new/low/modern and Zack. Corrected story: 12/30 Ver clips contain a gap >5 s (lists all 12; Zack 1/56, 6.52 s); capped pause rates are almost unchanged (≥0.5 s median 0.128→0.131/s all, 0.154→0.155 modern, vs Zack 0.029/s; ≥0.8 s 0.060→0.058/s all, 0.060→0.064 modern, vs Zack 0.000/s; all-gap values kept alongside). Longest **word gap** now reported on three rows: all gaps median 3.58 s (p10 1.21, p90 10.18, max 40.18), capped at 5 s 2.16 s (1.21–3.83), capped at 2 s 1.58 s (1.14–1.96), vs Zack 0.57 s (0.44–0.82). "Deliberate stops" framing softened to "longer stops"; B11 action now says the gaps-excluded median rate (0.13–0.16/s) would be ~5–6 pauses in 40 s — too many; borrow the presence, not the dose. | TL;DR #6; §1.2; §2.2; §2.3; §2.4; B11; §7 #5; Appendix A note; Appendix B |
| **F-A11** | Minor | "Mean sentence length is identical (15.6 words)" — 15.6 is the median of per-clip mean sentence lengths, not a pooled mean; pooled means are 14.49 (Ver all, 838 sentences; modern 13.40, 584), 16.99 low-view, 15.25 Zack raw (15.69 merged, audit A). Also Ver modern pooled p90/p99 are 24.7 / 50.5, not 24 / 50. | Relabelled the row "Median per-clip average sentence length (words)" in Table 2.1 and Table 2.3, added a footnote with pooled means/counts, rewrote TL;DR #5, TL;DR #7, §2.2 pooled paragraph and §2.4 bullet, updated B8 and §5.2. `s4/s4_stats.py` now stores pooled means/counts and one-decimal pooled percentiles. | TL;DR #5/#7; Table 2.1 + note; §2.2; §2.4; §5.2; B8 |
| **F-A12** | Nit | Zack "you/your in first 15 s 25/56, first 30 s 28/56" — the 25th clip is the ASR-failed `fRB508Qj3eQ` (hallucinated "I'll see you next time." with "you" at 2.76 s). Audit's direct scan: 24/56 and 27/56. | Reported the rule (word start < 15.0 / < 30.0 s) and both versions: 24/55 narrated (25/56 including the ASR-failed clip) and 27/55 narrated (28/56 including). `s4/s4_families.py` now stores narrated-only counts. | §5.1 note; §5.2 |
| **F-A13** | Nit | `xmYss_hNF4Q` 0–5 s description ("outdoor plaza … dark studio") did not match the contact sheet. | Re-viewed the 0–23 s crop and rewrote the row neutrally: man in a grey tee beside a tall red drum/cylinder in front of a large glass-walled building or atrium (0–6 s); presenter in a grey "V" tee and yellow gloves in front of a dark navy backdrop with a drum implosion at 10 s; implosion close-ups 15–18 s; "With Optical Flow" comparison clips from 20 s. Also updated `s4/openings_coding.json` and re-ran `s4/s4_coding.py`. | §3.3 row `xmYss_hNF4Q`; `s4/openings_coding.json` |
| **F-A19** | Nit | "modern Veritasium = scripted, single-host pieces" over-generalised (the 20 = top-12 + newest-8; includes `uxPdPpi5W4o` field segment with interviewer/crew lines; newest n=8). | Relabelled in §2.1 ("mostly studio/host-led but not uniformly single-host…") and §7 #6; Appendix B wording adjusted. | §2.1 intro; §7 #6 |
| **F-C14** | Low | 04 TL;DR #5 mixed all-30 vs modern-20 sentence length (fixed under F-A11); B3 said "Zack Shorts are also 68% statement-first", but the 38/56 bucket is statement/action, includes two imperatives and the ASR-failed clip; 05 contrast with all-era Zack — 04 uses all-56 by design. | B3 now says "statement/action 38/56 (67.9%), including two imperatives and the ASR-failed `fRB508Qj3eQ` (37/55 narrated); 9 If/When, 4 You/Your, 3 Have-you-ever, 1 question-word, 1 Imagine". §2.1 now states the Zack columns are all-56 and gives the 2026-Zack reference values (RMS 14.2 dB, motion 5.12 px) so the gap is not overstated; TL;DR #5, §2.4 and B11 mention the 2026 values too. All-30 vs modern-20 labels added in §2.1, §2.2, §2.3, §2.4 and B8. | B3; §2.1; §2.4; B11; §7 #7 |
| **F-A20** | Minor (over-tagging) | TL;DR #4's "[transcript]" tag wrapped the interpretive "engine is an expectation break" claim. | Reworded to "The opening's engine (my reading) is an expectation break…" with tag "[transcript; the 'engine' framing is interpretation]". | TL;DR #4 |
| **F-A1 cross-check** | — | B3's "Zack Shorts are 68% statement-first" inherited the audit's caution about `fRB508Qj3eQ`. | Handled under F-C14 above (statement/action label; 37/55 narrated). | B3; §7 #7 |
| **Already compliant, no change** | — | `KfODG5REyss` metadata missing (n=29 for views); ASR question-mark punctuation caveat; taxonomy and first-utterance counts; class-median confounding with the old low-view stratum; first-utterance "27 statement / 2 question / 1 imperative". | Verified present in §1.1 (table), §3.1 note, §3.4, §7 #4/#8/#9; audit C independently reproduced taxonomy counts 7/7/5/4/4/2/1, forms 27/2/1, face 16/30, text 8/30, `?` 104 in 24/30, first `?` median 44.13 s. §7 #9 now explicitly says "single coder, no inter-coder agreement statistic (κ)". | §1.1; §3.4; §7 #4, #8, #9 |
| **Second-pass additions (round-1 fixes)** | — | Traceability for the fixes. | New `s4/s4_pauses.py` → `s4/s4_pauses.json`, `s4/s4_pauses_print.txt`; `s4/s4_families.json` now carries narrated-only Zack counts; `s4/s4_stats.json` carries pooled means/counts and one-decimal pooled percentiles; Appendix B updated with the new script and reproduce command. | Appendix B; `s4/` |

**Resolved elsewhere since round 1 (was "not changed"):** the two 05 items flagged in the round-1 log — 05's contrast of Ver 19.9 dB / 1.43 px against all-era Zack 13.4 dB / 4.51 px rather than 2026 Zack 14.2 dB / 5.12 px (F-C14), and 05's §3.3 "longest pauses up to 3.58 s" (F-A10) — have both been fixed in 05's round-2 rewrite (audit round2-A, R2-A11). There is no remaining open cross-document item for 04.

### Round 2 audit fixes (2026-12-25)

Source: `audit/round2-A.md`, `audit/round2-B.md`, `audit/round2-C.md`. Round 2 gave 04 **PASS (0 Major / 0 Minor / 0 Nit)** in Auditor C's spot check; Auditor B raised nothing on 04; Auditor A raised **R2-A11 (Nit)** and one unnumbered inclusion caveat in its recomputation summary. Both are addressed here. No other doc was edited.

| Round-2 item | Severity | What was wrong / found | Change made | Where |
|---|---|---|---|---|
| **R2-A11 (a)** | Nit | The round-1 log's "Not changed (outside this document's scope)" note was obsolete: 05's round-2 rewrite has fixed both the all-era-vs-2026 Zack contrast and "longest pauses up to 3.58 s", so it read as a false open item. | Replaced with "Resolved elsewhere since round 1" (both fixed in 05's round-2 rewrite; audit round2-A R2-A11); closed as an open item. | Revision log, "Resolved elsewhere" paragraph |
| **R2-A11 (b)** | Nit | 04 §6.1 B6 computed $337.83 ÷ $29 = **11.65×**, while 05 §4.4 uses the ledger-exact reserve price $28.92 → **11.68× / ≈11.7×**. | B6 now uses the ledger-exact denominator: $337.83 ÷ $28.92 = **11.68×** (≈11.7×; "more than eleven times higher"; [unverified derived]; harmonised with 05 §4.4). §7 #10 updated from "11.65×" to "11.68×" with the $28.92 denominator named. §6.3 beat-budget line already said only "more than eleven times", so no change there. | §6.1 B6; §7 #10 |
| **Audit A recomputation note (unnumbered, 04 list)** | — | "Ver you<30 is 19/30 only if `JsBZOcqZerk` 'You'd' at 24.66 s is counted as a you-token (the extract regex gives 18/30); the doc does not state that inclusion." | Verified: 18/30 on you/your/you're/you'll/you've alone; 19/30 when "You'd" (`JsBZOcqZerk`, 24.66 s) is counted. Both counts are now stated in §5.1 note and §5.2; first-15 s count is unaffected (12/30 either way). | §5.1 note; §5.2 |
| **Auditor C residual note (rounding-level, no change)** | — | All-gap ≥0.8 s median reads 0.057 under a linear percentile vs 0.060 quoted (the difference comes from gap-level vs per-clip-rate percentile computation). | No change: both are rounding-level; the capped value used in the claims is 0.058/s and the all-gap reference 0.060/s from `s4/s4_stats.json`; noted here for transparency. | §2.2 / §2.4 (note only) |
| **Round-2 verdicts confirmed** | — | Auditor C: PASS 0/0/0 — round-1 fixes for labels, long-gap median/max, question counts and sentence-length rows all reproduce; Auditor A: all 04 pooled token rates, pause medians, opening coding counts, forms, face/text/onset counts reproduce; "Residual R2-A11 only". | No numeric change. | — |

**Corrected headline numbers at a glance**

| Quantity | Old text | Corrected |
|---|---|---|
| Longest "pause" in Ver clip | 3.58 s vs 0.57 s | 3.58 s is the **median** of longest ASR word gaps (p10 1.21, p90 10.18, **max 40.18 s**); 12/30 Ver clips contain a gap >5 s (non-speech). Gaps >5 s excluded: longest remaining gap median **2.16 s** (p10 1.21, p90 3.83) vs 0.57 s Zack; 2 s cap: 1.58 s vs 0.57 s. |
| Pause rates (gaps >5 s excluded) | 0.128/s (≥0.5 s), 0.060/s (≥0.8 s) | **0.131/s** (≥0.5 s; modern 0.155), **0.058/s** (≥0.8 s; modern 0.064) vs Zack 0.029 / 0.000; all-gap values 0.128 / 0.060 unchanged as reference. Clips with ≥1 pause ≥0.5 s: Ver 30/30 (549), Zack 37/56 (66%). |
| Sentence length | "mean sentence length 15.6 words in both" | Median per-clip average **15.6 words in both** (modern Ver 14.1); pooled means **14.49 Ver all** (838 sentences), **13.40 Ver modern** (584), **15.25 Zack raw** (382). |
| Pooled sentence p90 / p99, Ver modern | 24 / 50 | **24.7 / 50.5** (Zack 24 / 39.2) |
| Zack "you" first 15 s / 30 s | 25/56, 28/56 | **24/55 narrated** (25/56 incl. ASR-failed clip), **27/55 narrated** (28/56 incl.) |
| Zack opener class | "68% statement-first" | **statement/action 38/56 (67.9%)** incl. 2 imperatives and 1 ASR-failed clip; 37/55 narrated |
| Modern Ver subset | "scripted, single-host pieces" | 20 top-viewed + newest clips, mostly studio/host-led but not uniformly single-host |
| Derived multiple (round 2) | $337.83 ÷ $29 = 11.65× | **$337.83 ÷ $28.92 = 11.68× (≈11.7×)**, ledger-exact denominator, harmonised with 05 §4.4; [unverified derived] |
| Ver "you" in first 30 s (round 2) | 19/30 | **19/30 counting "You'd"** (`JsBZOcqZerk` 24.66 s); **18/30** on you/your/you're/you'll/you've alone; first 15 s 12/30 either way |
