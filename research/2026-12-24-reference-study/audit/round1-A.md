# Round-1 independent audit — Auditor A (adversarial verification)

*Audit date: 24 Dec 2026. Scope: `01-zack-script-language.md`, `02-zack-voice-delivery.md`, `03-zack-picture-motion.md`, `04-veritasium-openings-and-explanation.md`, `05-synthesis-film003-rebuild-spec.md`, raw data (`data/zack/*.json` 56, `data/ver/*.json` 30, `data/ours/*.json`, `data/aggregate.json`, `data/notes/*.md`, `s4/*`, `data/analysis/*`), contact sheets, old research (`2026-12-24-five-second-rule/02-zack-style-breakdown.md`, `projects/remotion/power-bill/{script.json,BRIEF.md}`), claim ledger `2026-12-24-power-bill/01-claim-ledger.md`.*

This audit did **not** import or rerun the study's analysis scripts. Independent code is in `audit/recompute_A.py` … `recompute_A8.py` with raw output in `audit/recompute_A*_out.txt` and `audit/sample_dump_A_out.txt`. No study doc or raw data file was edited.

**Method.** (1) Recomputed n, era splits, opener classes, duration/words/wps/sentence-length distributions, sentence-1 timing, core-turn counts/landings, number counts, final-sentence measures, contractions, pronouns, cover/Ver strata and all `aggregate.json` quantiles from raw JSON with own regexes and own percentile code. (2) Drew a random sample (seed 20261224): **12 Zack** (`77gFoiRxHto`, `MMaQpXnMaDk`, `qKP5dQVvCfA`, `XJdpCq0ZOLo`, `fRB508Qj3eQ`, `aMG9oMNiRXg`, `GwgYkoaKcGI`, `28tsWUtJP7U`, `IrmAqCMEPbA`, `l5sMyR89wBE`, `t0ezeZ4Iag4`, `8H_kI3jisUc`) and **6 Veritasium** (`094y1Z2wpJg`, `YHBvOOX3RJQ`, `uXuQF_PPg5U`, `xmYss_hNF4Q`, `AF8d72mA41M`, `4Wrc4fHSCpw`); read each JSON and all 18 contact sheets (1 fps, 0–90 s). (3) Compared cross-document claims and the §4.7 draft line-by-line against the claim ledger; read old docs to test 05's critique.

---

## 1. Verdicts and severity counts

| Document | Verdict | Major | Minor | Nit |
|---|---|---:|---:|---:|
| 01-zack-script-language.md | **pass with fixes** | 1 | 6 | 1 |
| 02-zack-voice-delivery.md | **pass with fixes** | 0 | 2 | 0 |
| 03-zack-picture-motion.md | **pass with fixes** | 0 | 1 | 0 |
| 04-veritasium-openings-and-explanation.md | **pass with fixes** | 1 | 1 | 3 |
| 05-synthesis-film003-rebuild-spec.md | **pass with fixes** | 1 | 3 | 0 |
| **Total** | — | **3** | **13** | **4** |

No document fails: every headline statistic I could reconstruct independently reproduces to within rounding except where listed below, and all four source docs state their sampling/ASR limits unusually candidly. The fixes below are about precision, one mislabeled-evidence exclusion, one mislabeled pause statistic, and draft-vs-ledger discipline.

---

## 2. Random-sample verification (18 videos, seed 20261224)

All 12 Zack and 6 Veritasium sheets were viewed at native resolution. "Sheet" = `contact/<id>.jpg`. Claims checked against each JSON (`data/zack|ver/<id>.json`), transcript, and sheet.

| # | ID (stratum/date/views) | ≥3 concrete claims checked | Result |
|---:|---|---|---|
| Z1 | `77gFoiRxHto` (2022-04-20, 41.06 M, 27.5 s) | "Have you ever wondered how this trick is done?" opener; 2 body questions incl. "where did those doves come from?"; Well first core turn 6.8 s; 3-gram "pulls on a" repeated; sheet = 2022 BGT collage + presenter, no CFG world | **all confirmed**; sheet caption tile 2 s reads "how his/this trick is done?" (ASR quote is fair) |
| Z2 | `MMaQpXnMaDk` (2022-03-05, 39.75 M, 36.6 s) | ASR split "This is Mr." (flagged); "I don't usually believe" first-person aside; "believe it or not" crutch; 0 sentence-initial core turns; sheet = talking-head + Mr Blobby archive | **all confirmed** |
| Z3 | `qKP5dQVvCfA` (2022-02-10, 22.18 M, 28.1 s) | "This is $60,000." 4-word opener; 7 digit tokens/19 digit chars; max digit sentence = 3 numbers; final "…one single penny." 15 words; sheet = hands/money/Bezos/Oprah faces + "186B" graphic | **all confirmed** |
| Z4 | `XJdpCq0ZOLo` (2026-08-12, 10.49 M, 38.4 s) | imperative opener "Draw a circle…" (Table 3 sub-class); 5 sentences, avg 20.4; Now 24.0 s; 38-word final; 4 digit tokens; sheet = 3D CG hands, "ZACK D FILMS" paper, 2–4-word captions, black-hole graphic | **all confirmed** |
| Z5 | `fRB508Qj3eQ` (2026-08-23, 15.34 M, 22.3 s) | 5 ASR words "I'll see you next time."; 0.29 wps; 0.00–17.18 s span; f0 65.0 Hz, 19.3% voiced; excluded from 55-clip stats | numbers confirmed; **"no narration / silent clip" label not established:** sheet shows a complete recipe demo **with a presenter on camera** (2–16 s), no captions; only the English ASR failed (see F-A1) |
| Z6 | `aMG9oMNiRXg` (2026-12-20, 3.70 M, 38.6 s) | opener and final "But the swordfish had died, so the crew ate it for dinner." verbatim; final starts on But; 4 digit tokens; motion 4.53, brightness 58.4; sheet = dark navy CG submarine, captions, many composition changes | **all confirmed** |
| Z7 | `GwgYkoaKcGI` (2026-11-14, 12.16 M, 39.2 s) | If/When opener (12.16 M); callback "if you catch" s0 & s7; only "gonna" occurrence; final So-sentence; sheet = 3D arena + captions + ball macro | **all confirmed** |
| Z8 | `28tsWUtJP7U` (2022-02-25, 12.14 M, 52.5 s) | "I kid you not." 4 words; Now at 50.0 s; 19 digit chars; 6 pauses ≥0.25 s; sheet logo reads **BUC-EE'S** while ASR says "Bucky's" (flagged); sheet = 2022 talking-head + maps/photos | **all confirmed** (ASR misspelling correctly disclosed) |
| Z9 | `IrmAqCMEPbA` (2022-02-28, 12.69 M, 49.5 s) | statement/institutional opener; 10 sentences, avg 18.1; So first turn 13.0 s ("So apparently…"); "Bucky's" ASR vs sheet BUC-EE'S logo; sheet = presenter + satellite + products + article clips | **all confirmed** |
| Z10 | `l5sMyR89wBE` (2026-03-14, 7.02 M, 37.7 s) | 2026 high-f0 outlier 193.7 Hz; wps 2.72; 5 sentences, avg 20.2; final echoes "tooth plate"; sheet = 3D CG throat cutaway/river/police, captions | **all confirmed** |
| Z11 | `t0ezeZ4Iag4` (2022-03-04, 14.50 M, 55.5 s) | only late speech start 2.88 s; "See you next week." (not CTA); But first turn 48.8 s; "Noelle Edmond"/"Dunblobbin" ASR (flagged); sheet = mixed talking-head + archive | **all confirmed** (the 48.8 s But is "But in my opinion…", sentence-initial) |
| Z12 | `8H_kI3jisUc` (2026-12-23, 8.10 M, 50.8 s) | final "So anyone who got an A had cheated…" verbatim and starts So; 9 sentences, avg 14.9; brightness 139.6; sheet = 3D classroom, legible "TAKE HOME TEST"/"Answer Sheet" props, captions | **all confirmed** |
| V1 | `094y1Z2wpJg` (top, 2011-07-30, 46.95 M, 1329 s→150 s) | opener "This is the most dangerous problem…" statement, class claim/refutation; no face 0–5 s (sheet = navy diagram then white graph); 2 "?" total, first at 25.34 s (none <15 s); e.g. "Seven?"/Good choice | **all confirmed** |
| V2 | `YHBvOOX3RJQ` (low, 2011-10-23, 0.24 M, 433 s) | human_story/callback; "There are few things…" statement; face 0–5 s (sheet 2–9 s candle-lit presenter); 0 "?" <15 s, only 1 "?" at 57.62 s; f0 122.0 Hz, wps 3.25 | **all confirmed** |
| V3 | `uXuQF_PPg5U` (new, 2026-11-18, 6.39 M, 2328 s) | first_sentence ASR split at "St." (flagged); class staged_story/history; sheet 0–2 s presenter at green baize + red curtain, 2–5 s casino row with "LUMIERE PLACE CASINO / ST. LOUIS" caption; first "?" 89.92 s (0 <15 s) | **all confirmed** |
| V4 | `xmYss_hNF4Q` (low, 2013-04-11, 0.43 M, 412 s) | spectacle_cold_open; 70-word ASR run-on first "sentence"; onset 6.3 s; 0 "?"; max pause **40.18 s** (not 3.58) | numbers confirmed; **one [seen] description mismatch:** sheet is an indoor industrial hall with a red drum on a conveyor (0–6 s) and the presenter in the same hall (7–15 s), not "outdoor plaza … dark studio"; the 40.18 s gap exposes F-A10 |
| V5 | `AF8d72mA41M` (top, 2024-02-08, 58.08 M, 2024 s) | "LEDs don't get their color from their plastic covers."; claim/refutation class; face in 0–5 s (sheet 0–1 s presenter to camera, 2–3 s fingers with glowing red LED in dark, 13–14 s presenter); 0 "?"; rms 19.1 | **all confirmed** |
| V6 | `4Wrc4fHSCpw` (top, 2020-11-30, 81.13 M, 1206 s) | first utterance = KiwiCo sponsor read at 7.98 s; spectacle cold open; no face/text 0–5 s (sheet = CG Earth impact 0–2 s, smoke trail 3–5 s); 4 "?" incl. 45.22 s | **all confirmed** |

**ASR artefacts in quotes.** All quotes I checked are exact ASR substrings, and the proper-noun misspellings I saw ("Bucky's" for the on-sheet BUC-EE'S logo; "Noelle Edmond"/"Dunblobbin"; "Dunblobbin" vs on-screen "Dunblobbin/Noel Edmonds") are disclosed in 01 §1.3. No undisclosed ASR artefact was found in quotes presented as fact in the sample. One wording variance: 77g's quote "how this trick is done?" is ASR; the sheet caption reads "how his trick is done?" — minor and harmless, not worth changing.

---

## 3. Numbered findings

Severity key: **Major** = changes a headline/reliable claim, mislabeled evidence, or legal/claim risk; **Minor** = numeric/label/definition error that does not overturn the conclusion; **Nit** = wording/citation.

### F-A1 — `fRB508Qj3eQ` is labelled "no narration / silent clip" from ASR failure, not from the picture — **Major**
- **Docs:** 01 §1.2, §3.5–3.6, Table 2 note; 02 §1.1; 03 §3.6; 05 §1 #15.
- **Claimed:** "has no narration; Whisper emitted 5 words…"; "silent craft short"; counted as `statement` in opener Table 2 (38/56 = 67.9%).
- **Found:** `data/zack/fRB508Qj3eQ.json` has 5 ASR words at 0.00–17.18 s, 0.29 wps, 65 Hz, 19.3% voiced — an ASR/pipeline failure. `contact/fRB508Qj3eQ.jpg` shows a full 22 s chocolate-bowl recipe demo **with a presenter on camera/likely speaking** and no captions. 02 §1.2 says only that it has no English audio track. "No narration" is not measured; "no usable English ASR" is. Also the opener class `statement` rests only on the hallucinated "I'll see you next time."
- **Required fix:** relabel as "untranscribed/ASR-failed (no English track; 5 hallucinated words)"; state the sheet shows a presenter; report opener classes two ways: n=55 narrated + 1 unclassifiable (statement 37/55 = 67.3%, others /55), and put the 56 row only in the appendix flagged `n/a`.

### F-A2 — Headline sentence-1 median as % of runtime is 14.9% (should be 14.2%) — **Minor**
- **Docs:** 01 §0 #1, §2.4 Table 4, §3.3 table, §6.1 table; repeated in narrative "5.70 s = 14.9% runtime".
- **Found:** median s = **5.70 s** (p10 3.38, p90 9.11 — exact match) but the median of per-clip `(s1_end / video.duration_s)*100` over the 55 narrated merged-sentence clips is **14.24%** (p10 7.80, p90 27.31). 14.94 is the 29th of 55 sorted values (an upper-middle/off-by-one median). `audit/recompute_A3_out.txt`.
- **Required fix:** change all four places to 14.2%; audit the median helper for every "median %" column.

### F-A3 — Number-bearing sentence counts off by one sentence/two tokens — **Minor**
- **Doc:** 01 §0 #4, §3.4, §4.6, §5 rule 5, §6.1.
- **Claimed:** 61 sentences contain ≥1 digit number; 53 carry one, 7 carry two, 1 carries three.
- **Found (merged 55 narrated, same regex `\$?\d[\d,]*(\.\d+)?%?`):** 70 digit tokens in 31/55 videos confirmed, but **60 sentences**; **51** carry one, **8** carry two, **1** carries three (`audit/recompute_A3_out.txt`). Relative differences 3–4%.
- **Required fix:** restate 60/51/8/1 (or publish the exact sentence-split used); 05 §4.1 inherits the numbers.

### F-A4 — "called / known as / translates to: 15× in 11/55" not reproducible — **Minor**
- **Doc:** 01 §0 #8, §4.5, §5 rule 6, §6.1.
- **Found:** regex `(called|known as|translates to)` over the 55 narrated transcripts gives **12 hits in 9 videos** (list in `audit/recompute_A8_out.txt`: 5jx, DCfI, IqXz, JEUl×2, KpB, MMaQ, Mq×2, a7, t0eze×2). Including "following/translate" variants does not reach 15/11.
- **Required fix:** either state the exact term regex/list (if "named"/"referred to" were added) or change to 12×/9 clips.

### F-A5 — First-sentence length mean (16.4) uses the unmerged sentence set while Table 4/7 use merged — **Minor**
- **Doc:** 01 §2.4 "Additional facts".
- **Found:** raw `language.sentences[0]` over 55: mean **16.36**, p90 23.2 (matches 16.4/23.2); merged: mean **16.98**, p90 24.0. Median 15 and p10 9 match either way. All other sentence stats in §2.4/§4.1 are merged.
- **Required fix:** label the sentence-1 word statistics as raw ASR or recompute on the merged set (16.98) consistently.

### F-A6 — Final-sentence timing mixes previous-sentence-end and first-word-start; tail p90 differs — **Minor**
- **Doc:** 01 Table 6, §0 #5, §6.1.
- **Found:** previous-sentence-end start = **26.24 s** (p10/p90 65.4/89.6%), first-word-start = **26.94 s** (p10/p90 68.2/90.3%, median **80.8%**). The doc quotes 26.24 s together with 80.8%/66.7/90.3%, i.e. the s value from one definition and the percentages from another. Tail after last word: median 0.56 s, p10 0.18, **p90 0.96** (not 0.81), max 2.13 s. Also "final starts with a turn word 26/55" includes And (9) and Until (1), which are not in the seven-core-turn definition — label "connective word".
- **Required fix:** pick first-word-start for all three rows, restate 26.94 s / 80.8% / 68.2–90.3% and tail p90 0.96.

### F-A7 — Contractions: count and era rates depend on an unpublished list; inconsistent with 05's draft count — **Minor**
- **Docs:** 01 §4.3; 05 §3.5, §4.7.
- **Claimed:** 82 contractions in 5,821 words = 1.41/100 w, 36/55; 2022 2.06, 2023–25 0.90, 2026 1.23. 05: draft has "4 contractions (2.99/100w)".
- **Found:** explicit contraction list (`isn't/it's/you're/…/gonna/wanna`) on 55 narrated gives **79 (1.36/100 w), 35/55; era 2.11/0.83/1.11** (`audit/recompute_A3_out.txt`). The 4th "contraction" in the draft is the possessive **"America's"** — `scripts/s5_draft_check.py` line 71 matches any `'s`, while 01 §4.3 explicitly says "PJM's" and "America's are possessives, not counted". True draft contractions = **3** (isn't, it's, you're = 2.24/100 w).
- **Required fix:** publish the regex and recount (they cannot both be right); recount the draft as 3 or state why America's is counted there and not in old Film 003. The conclusion ("contractions are not the lever") is unaffected.

### F-A8 — "28/55 final sentences echo a content word from sentence 1" is definition-sensitive — **Nit**
- **Doc:** 01 §0 #5, §3.5, §4.8.
- **Found:** with my stopword/length lists I get 23 (len≥5), 25 (len≥4 + stopwords), 29 (len≥3 + stopwords), 29 (len≥4, no stoplist). 28 is plausible under the authors' exact list but the definition is not published; the 20/55 repeated-3-gram count is exact and confirmed.
- **Required fix:** publish the stopword/length rule or say "roughly half (≈25–29/55)".

### F-A9 — 02 executive verdict wording is ambiguous/misleading, and its [measured] tag covers interpretive claims — **Minor**
- **Doc:** 02 "One-paragraph verdict" (line 7).
- **Claimed:** "…all 10 measurable lines are below the whole-clip target range p10, and 5/10 are below the line-matched sentence range p10 while 7/10 are below the matched std p10."
- **Found:** read literally as f0 it contradicts §5.1 (3/10 inside band, 5 below, 2 above; 0/10 reach the whole-clip p10 for range or std). The true statement is that all 10 lines' *pitch range* values are below the whole-clip range p10 (13.82 st), which is what was intended. Similarly, the paragraph's **[measured]** tag also carries "male", "narrator" (identity) and "The cause is visible in the pipeline" — 02 §5.3 item 5 itself says the style/seed/anchor design "cannot apportion" cause.
- **Required fix:** rewrite as "0/10 reach the whole-clip p10 for pitch range or std; 3/10 f0 medians are in band, 5 below, 2 above"; split the paragraph into [measured] data and [interpretation] identity/cause sentences.

### F-A10 — "The longest pause in a clip is 3.58 s" is the median, not the maximum; real maxima are 12–40 s — **Major**
- **Docs:** 04 TL;DR #6 (line 25), §2.2 table (p90 10.18), §2.4; 05 §3.3 ("longest pauses up to 3.58 s").
- **Claimed:** "the longest pause in a clip is 3.58 s vs 0.57 s".
- **Found:** 3.58 s is the **median** of per-clip longest pauses; p90 is 10.18 s; actual maxima are **xmYss_hNF4Q 40.18 s**, **og1CzUmnSlE 23.72 s**, **uxPdPpi5W4o 12.34 s** (`data/ver/*.json audio.pauses.max_s`; sample dump). These are gaps between ASR words (music/montage/no-speech stretches) counted as "pauses", so they are neither speech pauses nor rhetorical "deliberate stops"; they also inflate the speech-span denominator used for every pause rate.
- **Required fix:** state median 3.58 (p10 1.21, p90 10.18, max 40.18; ≥3 clips >10 s); separate "word gaps" from "pauses inside speech"; either cap/exclude gaps >3 s and recompute Ver pause rates or state that Ver pause rates are diluted by non-speech gaps. Update 05 §3.3.

### F-A11 — 04 "mean sentence length is identical (15.6 words)" mislabels a median of per-clip averages — **Minor**
- **Doc:** 04 TL;DR #5, §2.4.
- **Found:** 15.6 is the `aggregate.json` median of per-clip `avg_sentence_words` (Zack med 15.6, Ver med 15.6; modern Ver 14.15; §2.1's own table row). Pooled sentence means are **14.49** for Ver all 838 sentences (median 12; modern 584 sentences: p10 3, p50 11, p90 24.7, p99 50.5) and **15.25** raw / **15.69** merged for Zack. The "identical sentence length" framing is fine as "typical clip's average sentence length", not "mean sentence length".
- **Required fix:** rename to "median per-clip average sentence length"; quote pooled means separately; note Ver p90 is 24.7 (rounds 25, not 24).

### F-A12 — Zack "you/your in first 15 s 25/56, first 30 s 28/56" off by one clip under direct word-timing count — **Nit**
- **Doc:** 04 §5.1 note, §5.2.
- **Found:** direct word-timing scan of 56 Zack clips (incl. silent): 24/56 in first 15 s, 27/56 in first 30 s (Ver counts 12/30, 19/30, 5/30 first sentence all reproduce exactly).
- **Required fix:** state the rule for boundary words ("start <15.0" vs first sentence) or use 24/27.

### F-A13 — One `[seen]` screen description in 04 does not match the sheet — **Nit**
- **Doc:** 04 §3.3 table row `xmYss_hNF4Q`.
- **Claimed:** "Outdoor plaza: man in grey tee and yellow gloves lifting/carrying a red oil drum (0–6 s); 7–9 s presenter in a dark studio holding the metal drum".
- **Found:** the 1 fps sheet shows a bright industrial hall with a red drum/cylinder on a conveyor or rig (0–6 s) and the same hall with the presenter in grey tee (7–15 s); no outdoor plaza or dark studio. Nothing in the argument depends on it.
- **Required fix:** correct the description.

### F-A14 — 03's caveat that high f0 values (180–215 Hz) are "likely octave/pitch errors" contradicts 02's verification — **Minor** (cross-doc contradiction; flagged under 03)
- **Docs:** 03 §8 item 10 ("rapid f0 estimates with implausibly wide ranges — several f0 values 180–215 Hz are likely octave/pitch errors"); vs 02 §1.2 (pyin re-run on 55/56 original-English tracks reproduces stored f0 exactly, YIN/ACF agree, sub-octave peak stronger in only 0.5–7% of voiced frames) and 05 §3.4 (high values are not octave errors).
- **Found:** 02's verification is the later, stronger check; 03's caveat (written in the picture pass) is outdated and would lead a reader to discount 2024–25 f0 values that 02/05 rely on. Also 03 §8 says `fRB` is the only "no speech" case while 02 says no English track exists.
- **Required fix:** replace 03 §8 item 10 with "audio/prosody was not analysed here; see 02 §1.2 (f0 cross-checked against re-downloaded original audio; not a systematic octave error)".

### F-A15 — 05 §4.7 draft alters or drops ledger wording in ways not fully flagged; cannot be voiced as-is — **Major** (claim risk; most items are acknowledged in §4.4/§4.7, but the draft text still fails the ledger guards)
Line-by-line against `2026-12-24-power-bill/01-claim-ledger.md`:
1. **s5 "…reserve power cost twenty-nine dollars a megawatt-day in 2024."** Ledger **C6** guard: "$29/MW-day **for the year starting June 2024**" (2024/25 delivery year). "in 2024" widens/narrows the period and is the exact wording the ledger forbids. Flagged in §4.4/§4.7, not fixed. → restore "for the year starting June 2024" or get written claim-owner waiver.
2. **s7 "Independent monitor estimates data centers added twenty-nine billion dollars…"** Ledger **C8**: "**PJM's** independent monitor estimates … **$29.4B**". (a) drops attribution "PJM's"; (b) rounds **$29.37B → $29B** (down $0.37B / 1.3%), reducing a counterfactual estimate without a hedge; (c) drops "across four earlier auctions" to screen only (acknowledged). Attribution flagged; rounding **not** flagged anywhere. → "PJM's independent monitor estimates data centers added twenty-nine point four billion dollars…" or explicitly record the rounding decision; keep "estimates".
3. **s8 "…a new law made new data centers pay for their upgrades."** Ledger **C9**: law signed **3 Dec 2026**, covers interconnections **on/after 3 Dec 2026**, pays **own retail incremental cost / own grid upgrades**. Draft drops "own", "grid", the date and the on/after-3-Dec scope from voice (date/scope on screen only; "their own" vs "their" flagged). "upgrades" unqualified could be read as all upgrades. → "…pay for their own grid upgrades" in voice; keep date/scope chips visible ≥1.5 s.
4. **s10 "AI isn't the only reason, but it's part of it now, and you're paying every month."** Ledger **C10 / old L11**: "AI isn't the only reason **your bill is rising**. But it is part of it now, and **you're paying for it** every month." Draft drops both the object of "reason" and "for it"; "you're paying every month" is vaguer (paying what? the bill? the cost?) and not listed among §4.7's flagged items. → restore "your bill is rising" and "paying for it every month".
5. **s5 "PJM runs America's biggest grid"** — C5 says "America's largest grid is called PJM"; ledger describes PJM as the operator (largest US grid operator). "runs the grid" is a fair gloss but should be recorded as the "grid operator" wording check (flagged as "largest US grid operator" in §4.4; ok once claim owner signs).
6. **s6 "But the latest auction hit its cap."** timeless present; flagged in §4.7. Keep on-screen date and claim-owner sign-off.
7. **s4 omits "and builds bigger lines"** — C4 includes it; acknowledged in §4.4/§4.7 with the +4 token arithmetic. Acceptable only as documented C4 partial-voice (claim owner must approve voice omission; on-screen substation planned).
8. **s9 "The costs already in your bill? Still there."** — matches old L10 and ledger C9's "existing costs remain"; keep.
- **Required fix:** revise the draft text to the ledger wording above, add "twenty-nine point four" and "for it"/"your bill is rising", list every visual-only element as an explicit claim-owner decision, and have the claim owner sign the line table before any voice work (the draft's own §4.8 gate 1).

### F-A16 — 05 draft internal counts/claims: "4 contractions", "final is longest or tied-longest", "4 numeric sentences" — **Minor**
- **Doc:** 05 §4.1, §4.5, §4.6, §4.7.
- **Found:** (a) "4 contractions" includes possessive "America's" (see F-A7); real contractions 3. (b) §4.5 calls the draft final "the **longest or tied-longest** sentence (16–20 words)" while s4/s5 are 17 words and final is 16 — not longest or tied; §4.7 table repeats "longest or tied-longest". (c) §4.1/§4.6 say "4 numeric sentences" / "4 spoken numeric expressions (29; 337/83; 29 billion; December/2024 dates)": the draft has 3 numeric sentences (s5, s6, s7) plus the date sentence s8 = 4 if dates count; state the counting rule. Also §4.1 target "10–12 sentence units after writer merge" vs §4.8 gate "10–13" and draft 13 — draft passes gate but misses target (acknowledged in §4.7 weakness 1).
- **Required fix:** correct counts; either merge s2/s6 to make final/length targets or change "longest or tied-longest" to "one of the longer sentences"; align the sentence gate with the target.

### F-A17 — 05 §2 old-research critique includes one claim the old docs do not make — **Minor**
- **Doc:** 05 §2 row 2: "Old claim: Opens with questions / 'Have you ever wondered…' (applied to Veritasium and/or Zack) → Contradicted."
- **Checked against old files:** `2026-12-24-five-second-rule/{00-README,01-claim-ledger,02-zack-style-breakdown,03-sources}.md` contain **no** "Have you ever/opens with questions" advice; `02-zack-style-breakdown.md` line 11 says only "Question openers correlate with lower performance (10% of top 70 vs 32% of low performers)" — i.e., the old doc agrees with the new advice. (Rows 1, 3, 4, 5, 8–13 of 05 §2 do check out against the old files, including 68%/10.3 s, 50% If/When top-70, Inter 500/serif item 5, AI-generated zack-01 note, 19 LU valueanimate, 14 shots/85.63 s/end title + credit/−14 LUFS/narrator-discovery/per-line delivery.) Minor: row 6 cites "old adaptation item 3 & 6" but item 6 is "Sound carries the pacing"; the picture item is 3 & 4.
- **Required fix:** remove row 2 or cite the actual source of that old claim; fix the row 6 citation.

### F-A18 — 05 turns 03's [seen]/[unverified] caption and post-processing guesses into numeric specs cited "from 03" — **Minor**
- **Doc:** 05 §6.3–6.4, §6.6 (citing 03 §3.6, §3.3, §8 item 8).
- **Found:** 03 explicitly says caption type/size/position/chunking are `[seen]` from 1 fps 144×256 tiles (no frame-accurate timing; outline/size not measured) and that bloom/halation/DoF/grain are "not measurable at 144×256 … [unverified] for any numeric claim". 05 §6.4 introduces precise numbers (outline 0.35–0.5% frame height, glyph height 4.5–6%, block centre 74–78%, 36–42 chunks, 0.65–1.15 s each) labelled "measured grammar", and §6.3 gives bloom threshold ~0.8/strength 0.35–0.6, halation 0.15–0.25, vignette 0.12–0.22, grain, rim 0.8–1.5× key, plus per-setup object counts (25–60), as "[proposal; 03 P0.2–P0.5]". 03 has no measurements behind the numeric values; its own §3.3 says rim/backlight is used "selectively, not universally".
- **Required fix:** label these as house-selected starting values (unmeasured), not "measured grammar from 03"; remove "measured" tag on caption geometry; state that any 1080p caption/bloom spec must be validated in the planned 30 fps/1080p pass.

### F-A19 — 04 "modern Veritasium = scripted, single-host pieces" is an over-general label — **Nit**
- **Doc:** 04 §1.1, §2.1.
- **Found:** the "modern" group is simply top-12 + newest-8 minus nothing; it includes `uxPdPpi5W4o` (2013 field segment with interviewer/crew lines in the 150 s) and the newest group is small-n. The report itself warns about confounding; just don't call the group "single-host".
- **Required fix:** relabel "20 top-viewed + newest clips (mostly studio/host-led)".

### F-A20 — Several [measured] tags wrap interpretations (over-tagging) — **Minor**
- **Docs:** 02 verdict (see F-A9); also 03 §0 "The camera does the editing" tagged [measured] (it is an inference from era trends + sheet proxies); 05 §1 #6 "Concrete actors matter; 'you' is optional decoration" tagged [measured] (correlational corpus fact → craft claim); 01 §0 #12 [interpretation] fine, but §4.5 "Concrete subjects" paragraph under "Measured proxies" is a reading.
- **Required fix:** split tags at the clause level; keep numbers [measured], causes/craft rules [interpretation].

---

## 4. What is solid (verified independently)

- **Census/sample framing:** 56 Zack ids = 1.28% of 4,372 census rows; era counts 2022 15 / 2023 3 / 2024 7 / 2025 6 / 2026 25; 2026 has 18 uploads in 2026-12-20..24; 54/55 narrated clips start at exactly 0.00 s (only `t0ezeZ4Iag4` at 2.88 s).
- **Opener classification:** my own first-sentence classifier reproduces Table 2 exactly: statement/action 38, If/When 9 (6 If + 3 When), You/Your 4, Have-you-ever 3, question 1, Imagine 1; 2022 13 statement + 2 HYE, 2026 18 statement + 3 If/When + 3 You + 1 Imagine (+ silent clip).
- **Sentence-1 timing:** median 5.70 s, p10 3.38, p90 9.11; era medians 4.22 / 5.68 / 6.39 s and 12.2/16.4/18.4% all reproduce to the decimal (only the overall % median is off, F-A2).
- **Sentence length (merged 55 narrated, 371 sentences):** mean 15.69, median 15.0, SD 7.50, p10 8, p25 11, p75 19, p90 24, max 55; bins 18/84/124/84/51/12/16; 2022/2023–25/2026 means 15.14/14.81/16.71, medians 14/14/16; raw 56-clip aggregate 382 sentences mean 15.25 median 14.0. Every Table 7 number reproduces.
- **Turn system:** video counts (But 26, So 17, Then 12, Now 8, You see 8, Well 5, Because 2) = 41/55 videos, 90 occurrences, per-clip distribution {0:14,1:14,2:13,3:9,4:2,5:3}; first-landing medians But 15.36 s / 38.5%, So 18.96 / 48.4%, Then 15.50 / 42.8%, Now 11.75 / 33.3%, You see 9.49, Well 4.94, Because 23.59; core first 9.58 s / 24.8%; any "but" 38/55 (68 occurrences), "so" 23, "then" 22, "now" 10, "because" 6, "well" 9; 2026 23/24 clips, 2.38/clip, 37.7% of sentences; longest turn-free run 2026 median 2 (p90 4.7). "You see," comma form 7/55. All verified (`audit/recompute_A3_out.txt`, `A8`).
- **Numbers:** 31/55 digit clips, 70 tokens, 9 sentence-1, 14 final, 38/55 digit-or-number-word; approximator regex 67 tokens in 36/55; "enough to" 3×/2 clips; 0 "this week/this month".
- **Structural text proxies:** zero colons and semicolons across 381 narrated sentences; zero of 9 formal connectives; question marks 12 in 8/55; 26/55 say no you/your; 9 first-person tokens in 9/55; 20/55 repeated 3-gram.
- **Final sentence:** median 19 words (mean 19.84), final sentence > all-sentence median; 14/55 digit; 1/55 question; 0/55 CTA (the 5th naive regex hit is "following" in 28ts).
- **Our script Film 003:** 185 tokens, 20 sentences, mean 9.25, median 7.0, SD 5.07, 65% ≤10, 4 ≤5; written-voice 8 sentences 106 words (57.3%), block s10–s15 85 words (45.9%), 12-sentence turn-free run; 3 true contractions, 6 you/your, 1 colon. Every 01 §6 measure reproduces.
- **Voice 02:** 2026 n=24: f0 154.2 Hz (125.9–175.3), range 15.6, std 5.96, wps 2.84, RMS 14.2, pause ≥0.25/s 0.261, max pause 0.57, density 0.984, 1 question mark, 17/24 clips ≥0.5 s pause, 1/24 ≥0.8 s; era f0 medians 108.1/150.2/176.1/194.8/154.2; 2026 inter-episode f0 full spread 8.61 st, IQR 3.27 st; u0Sl outlier 36 pauses ≥0.25, 9 ≥0.8, 6.52 s max, 1.88 wps; chosen takes: 3/10 in band, spread 18.91 st, 0/10 range/std at whole-clip p10, draft/take counts in `voice_ours.json` (33 takes, 30 measurable, 3 null; total 64.48 s). Verified against `data/analysis/s2_verify_summary.json` (81 last-word contours, 147 last-25%).
- **Picture 03:** all 2026/all-56 medians recomputed: motion 5.12 (4.18–6.17), strong 0.515, cuts 5.2, shot 7.0, brightness 101.6, saturation 100.1, contrast 47.1, colourfulness 51.8, edge 0.0755; pooled 2026 motion<1 px 2.7% (2.7% exactly), all 18.0%; sheet peaks 2026 18.82 (15.85–22.07), min Zack clip 8.28, max quiet 14 s; old Film 003 metrics all match `film003_video.json` and `s3_sheet_changes.json` (85.63 s, motion 1.05, p90 1.224, strong 0.025, cuts 4.2, shots 7, 76% in three 21 s shots, 22 s quiet, 6.28 peaks/min, brightness 61.9, sat 125.7, colourfulness 41.8, edge 0.0523, motions <1 px 85.4%).
- **Veritasium 04:** n=30; groups 12/8/10 with exact view/duration medians; 12,143 words (modern 7,827, Zack 5,826); pooled token rates (you 15.6/13.9/20.3; I 13.3/7.0/1.7; we 14.0/12.1/1.0; so 11.7/10.5/4.6; ? 8.6/7.9/2.1; digits 39.3/50.7/33.3) all exact; first-utterance form counts 27/2/1; 7 "This is/These are", 10 This/These; 16/30 face, 8/30 text; 4/30 any "?" in first 15 s, 24/30 ever, median 44.1 s; 104 "?"; onset 17 ≤0.5 s, 23 ≤1.7 s, 7 ≥2 s, 4 ≥3 s; class counts 7/7/5/4/4/2/1; pooled modern sentences 584 (p10 3, p50 11, p90 24.7, p99 50.5), per-clip medians ≤8 = 27.9% modern / 25.9% all; pause rates 0.245/0.128/0.060; motion 1.43 vs 4.51; strong-motion 3.8%.
- **05 reconciliation and old-research critique (except F-A17):** the numbers in the 15 executive findings all trace cleanly to 01–04 and to raw data; the 14-row critique of old docs is accurate on 68%/10.3 s, If/When 50% top-70, 11 shots/2.2–4.5 s/one-world, captions Inter 500/Playfair, AI-generated note, 14 shots/85.63 s/end credit/−14 LUFS/narrator-discovery/per-line delivery. The explicit attention to music/SFX as an unstudied gap (§7) and the "do not claim" list are good practice.

---

## 5. Coverage gaps ranked by importance (for a serious study of how Zack/Veritasium talk, open, pitch, move and light)

Docs already admit most of these; ranked by what would most change conclusions:

1. **Sound/music/SFX is completely unstudied** (only admitted in 05 §7). Music presence, level, loudness (LUFS/true peak), cue timing vs cuts/graphic pops/caption changes, risers/hits, whether music stops at the last word, and whether beds contaminate delivered-track f0/RMS (they do). Half of "how it feels" is missing; all "Zack is more compressed than Ver" audio claims mix voice with unknown beds.
2. **Sampling inference / uncertainty.** 56=1.28% of the census, 18/25 of 2026 from one 5-day block, 2023 n=3, 2026 non-random; 30 Ver clips of 150 s each. No confidence intervals, no significance tests despite dozens of comparisons and Spearman p-values (§03 §4.1) uncorrected; era comparisons are confounded with format and topic. Publish bootstrap CIs and avoid era-effect language.
3. **No frame-accurate (30 fps) transition/camera/caption measurement.** Everything visual is 0.25 s flow on 160-px frames + 1 fps tiles: cut vs whip vs morph vs dissolve, caption chunk boundaries/timing, glyph size/outline, per-shot metric series, camera-vs-subject flow decomposition, holds, motion blur. 05 turns these guesses into numeric targets (F-A18).
4. **ASR-only text (`small.en`), no human-verified transcripts.** Punctuation/sentence boundaries are model output, so punctuation-based findings (commas, colon, question marks, sentence length) are ±; proper nouns wrong; no disfluencies/fillers, yet "no fillers" and "syntax not performance" conclusions depend on it. Re-run a larger model on a human-checked subset.
5. **No human listening / speaker identity verification.** "male", "single narrator", timbre, warmth, naturalness, "sounds like one person" rest on f0 and a non-identifying MFCC proxy; no embedding model. Also no human audition of reference clips (how many 2026 clips actually sound like one narrator?).
6. **No retention/performance data and no causal design.** Views are cumulative/age-confounded; opener class vs views cells n=1–4; no watch time/retention, no A/B, no cross-channel control. All "why it works" is craft interpretation (mostly labelled).
7. **Lighting/camera physics barely measured.** Global clip means only (brightness/contrast/saturation/colourfulness/edge); no per-shot distribution, no colour temperature/white balance, no focal length/perspective/DOF/light-direction/shadow-softness quantification; bloom/halation/grain unmeasurable at 144×256. The 05 §6.3 rig numbers are house defaults, not reference measurements.
8. **Veritasium coverage is only the first 150 s and only 30 clips**, no endings/payoff arcs/full-video structure, no non-15s hook timing beyond first question; and no control channels (other Shorts creators, essay channels), so "Ver does X" is one-channel description.
9. **Hand-coding reliability.** Opener taxonomy and 15 techniques are single-coder; no second coder, no agreement statistic (κ), no codebook pre-test; borderline `alt_class` exist but not reliability-checked. The class × views analysis is explicitly exploratory but still carries hand-coded judgments.
10. **Missing small-but-important measurements:** upload cadence/frequency over the census (timestamps are in the TSV), title/thumbnail/description packaging, caption presence × era (e.g. the untranscribed craft clip has no captions — is that a parallel format?), full catalogue of formats (recipe/craft, long-form special), commentary on film-level audio-visual sync, and the "frequency" of beats/words per second *per shot* (not clip average).

---

## 6. Top 10 fixes before this research can be considered reliable

1. **Reclassify `fRB508Qj3eQ`** as ASR-failed/untranscribed (not proven silent) and recompute opener class counts on n=55 narrated (+1 unknown); state sheet shows a presenter with no captions. (F-A1)
2. **Fix the pause headline in 04 and 05:** median 3.58 s ≠ max; report p90 10.18, max 40.18 s, 3 clips >10 s, and separate non-speech gaps from speech pauses; recompute pause rates excluding/capping music gaps. (F-A10)
3. **Resolve 03 §8 vs 02 §1.2** on whether the high f0 values are octave errors (02's re-download verification wins); update the picture doc caveat. (F-A14)
4. **Correct 01 headline numerics:** 14.9% → 14.2% (all four occurrences) and recheck every median-% cell; 61/53/7/1 → 60/51/8/1 number sentences; "15×/11 clips" → 12×/9 clips or publish regex; fix final-sentence timing definition (26.94 s vs 26.24 s; tail p90 0.96); label first-sentence mean (16.4 raw vs 16.98 merged). (F-A2, F-A3, F-A4, F-A5, F-A6)
5. **Publish one contractions regex and use it everywhere;** recount 01 (79–82) and the 05 draft (3 true contractions, not 4 incl. "America's"); recheck era rates. (F-A7, F-A16a)
6. **Fix 04's "mean sentence length identical (15.6)"** → median per-clip average; quote pooled means (14.49 Ver all / 15.25–15.69 Zack); p90 24.7 not 24. (F-A11)
7. **Bring the §4.7 draft into ledger compliance before any pilot:** s5 "for the year starting June 2024"; s7 "PJM's independent monitor estimates … twenty-nine point four billion dollars"; s8 "their own grid upgrades" (+ date/scope on screen); s10 "AI isn't the only reason your bill is rising, but it's part of it now, and you're paying for it every month"; explicit claim-owner sign-off for every on-screen-only fact (13 states+DC, 4th cap, 4 auctions, Dec 3). (F-A15)
8. **Fix 05's draft self-description:** final sentence is not longest/tied (17, 17, 16); contraction/numeric-sentence counts; align sentence target (10–12) with gate (10–13) — merge s2 and/or s6 or restate targets. (F-A16)
9. **Repair 05 §2 old-research critique accuracy** (drop/cite row 2 "Have you ever"; fix row 6 citation) and **relabel §6.3–6.4 caption/post specs as unmeasured house proposals**, not "measured grammar from 03". (F-A17, F-A18, F-A20)
10. **Add uncertainty and external checks before locking bands:** bootstrap CIs on every reported median/IQR for the 56/30/24 samples (and note 18/25 2026 from one week), human-verify transcripts/ASR quotes on a subset, human listen to ~10 clips for "one narrator"/emphasis, and a 30 fps/1080p pass on 10–12 2026 clips for transitions, captions and bloom. Then run the separate sound/music study (§5 gap 1) before any sound gate. (Gap section)

---

## Appendix — audit artefacts

- `audit/recompute_A.py` / `_A_out.txt` — raw quantiles, openers, sentence lengths, turns, aggregate.json vs raw comparison.
- `audit/recompute_A2.py` / `_A2_out.txt` — timing from raw sentences, 2026/era audio-video medians, old Film 003 metrics.
- `audit/recompute_A3.py` / `_A3_out.txt` — merged-sentence timing, Table 5 marker landings, numbers, contractions, echoes, draft counts, script/voice keys.
- `audit/recompute_A4_ver.py` / `_A4_out.txt` — Ver token rates, question timings, onsets, sentence/pause/motion stats.
- `audit/recompute_A5.py` / `_A5_out.txt`, `recompute_A6.py`, `recompute_A7.py`, `recompute_A8.py` and outputs — ours script, 02/03/04 cross-checks (pauses, octave, sheet changes, groups, regex counts).
- `audit/sample_dump_A.py` / `_A_out.txt` — JSON dumps for the 18 sampled videos.
