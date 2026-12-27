# 01 — Zack D. Films: spoken script and language study

*Filmcraft reference study, 24 Dec 2026. Synthesis agent S1. Work dir: `research/2026-12-24-reference-study/`.*
*Purpose: define the written-and-spoken script format that Film 003 ("Your power bill is paying for AI") should clone — format and craft only, no copied text, footage or characters.*

**Evidence tags used throughout**

- **[measured]** — computed from `data/zack/*.json`, `data/aggregate.json`, `data/ours/*.json`, or the project script; n and video IDs given. "ASR" means the quote or word comes from the faster-whisper `small.en` transcript, not from a human-verified script.
- **[interpretation]** — analyst reading of the measured pattern (craft judgment).
- **[unverified]** — outside what this sample can show (e.g. whether a video was made with any particular tool, or why a video performed well).

**Reproduction.** All new numbers come from `scripts/s1_analysis.py`, `s1_extra.py`, `s1_extra2.py`, `s1_extra3.py`, `s1_extra4.py`, `s1_table.py`, `s1_check.py`, `s1_numtime.py`, `s1_quotes_check.py` and, after the round-1 audit, `s1_round1_fixes.py` (authoritative recompute: direct word-timing sentence spans, n=55 narrated, Wilson/bootstrap CIs), `s1_round1_extra.py`, `s1_tailcheck.py`, `s1_s1endcheck.py`, `s1_inspect_timing.py`, `s1_mdcheck.py` (all prefix `s1_`, read-only on `data/`). Raw console output is in `tmp/s1_out.txt`, `tmp/s1_extra*.txt`, `tmp/s1_table_out.txt`, `tmp/s1_round1_fixes.txt`, `tmp/s1_round1_extra.txt`, `tmp/s1_tailcheck.txt`, `tmp/s1_s1endcheck.txt`, `tmp/s1_inspect_timing.txt`; the 56-row table is `tmp/s1_appendix_table.md`. No data file was modified.

**Round-1 audit revision (25 Dec 2026).** This version applies the round-1 audit fixes (see the revision log at the end). The most consequential relabel: `fRB508Qj3eQ` is **untranscribed / ASR-failed** (no reliable English transcript; a presenter is on camera in a recipe demo), not silent, and is excluded from all speech/script statistics; opener and other shares are reported over the **55 narrated clips** plus one unknown. Where a recomputed audit value was checked against raw word timings and found to be a word-count-alignment artifact (F-A2, F-A6), the verified value is kept and the discrepancy is documented in the revision log and in the relevant section notes.

---

## 0. Key findings (12)

1. **The hook is a full concrete sentence, not a slogan.** Of the 55 narrated clips (one further clip, `fRB508Qj3eQ`, is untranscribed/ASR-failed with opener unknown): **37/55 (67.3%)** open on a statement/action, **9/55 (16.4%)** on an If/When clause, **4/55 (7.3%)** on "You/Your", **3/55 (5.5%)** on "Have you ever", **1/55 (1.8%)** on a direct question, **1/55 (1.8%)** on "Imagine" (Wilson 95% CIs in §1.5). Sentence 1 resolves at a median **5.70 s** (14.9% of runtime, n=55; p10 3.38 s, p90 9.11 s; median of per-clip percentages 14.94%); in the 2026 format it is later, **6.39 s** (18.4%, n=24). Speech starts at 0.00 s in 54/55 clips. **[measured]**
2. **The turn is real but later and more varied than "But at ~10 s".** A sentence-initial core connective (But/So/Then/Now/You see/Well/Because) appears in 41/55 videos, median **1 per video**, first at a median **9.58 s** (24.8% of runtime). Sentence-initial **But** specifically is in only 26/55 (47.3%), first at **15.36 s** (38.5%). "But" *anywhere* is in 38/55 (69.1%) — that is almost certainly what the old "68%" claim counted. 14/55 videos use none of the seven turns. **[measured]**
3. **Turns are spread through the whole runtime in the recent format.** 90 core turns across 55 videos: p10 14.5%, median 42.9%, p90 81.4% of runtime. In the 24 narrated 2026 videos, 23/24 use at least one and they average **2.38 per video** (37.7% of sentences start on one). The longest stretch of sentences without a turn has a median of only **2 sentences**. Film 003 has a **12-sentence (123-word, 66% of script) turn-free stretch** (s7–s18). **[measured]**
4. **Numbers are yardsticks, not data dumps.** 31/55 videos contain a digit number (70 tokens, 1.20 per 100 words); 38/55 (69%) contain a digit or a number word. On the merged sentence set, **60 sentences contain a digit number; 51 carry one, 8 carry two, 1 carries three** (raw unmerged ASR sentences: 61/53/7/1). Numbers appear at the hook (9/31 in sentence 1), through the body, and at the landing (14/31 in the final sentence); 37 tokens in the first half vs 33 in the second. Number words are often approximate ("about 350 calories", "around 5,000 gallons") and are converted to something visible ("enough energy to cook a full batch of pizza rolls in an air fryer"). **[measured]**
5. **The ending is its own long sentence at ~81% of runtime.** Final sentence starts at median **26.24 s = 80.8%** of runtime (first-word start; p10 66.7%, p90 90.3%), median **19 words** (vs 15 for all sentences), **17/55** open on a core turn word (27/55 including And/Until; 33/55 with any connective), 14/55 contain a number, and **≈25–29/55** echo a content word from sentence 1 (29/55 under this study's published rule). Tail after the last word: 0.56 s median (p10 0.17, p90 0.81). **0/55 videos contain any subscribe/like/comment/bell/channel ask**; the only "See you next week" (t0zeZ4Iag4) and the only audience question (JEUlSDAXlXU "What do you think?") are 2022-template clips. **[measured]**
6. **Sentence length is longer than the house script, not shorter.** Zack (55 narrated, abbreviation-merged sentences, n=371): mean 15.7 words, median 15.0, SD 7.5, p10 8, p90 24, max 55; 22.6% are ≤10 words, 21.3% are >20 words, 8.9% >24 words. The 2026 era is longer still: median 16.0, 26.5% >20 words. Film 003: mean **9.25**, median **7.0**, SD 5.07, max 19; 65% are ≤10 words. Film 003 is choppier than Zack, not wordier. Its difficulty is lexical and structural, not sentence length. **[measured]**
7. **It is a spoken chain: concrete actors, one fact per sentence, pronoun carry-over.** Median 1 clause connective and 1 comma per sentence; 36% of sentences have no comma; 0 semicolons/colons in 381 sentences. First-person narrator asides appear in only 9/55 videos (9 tokens total: "I kid you not.", "I have to say", "let me try to clear it up", "I mean"...). 26/55 videos never say "you/your" at all, so "you" is not the magic ingredient — a thing doing something is. **[measured]**
8. **Technical terms are named in the same breath and explained by what they do.** "called / known as / translates to" occurs **12 times in 9/55 videos** (15 times in 11/55 if "named" is included), mostly to name a thing inside an action ("a neurotransmitter called adenosine that signals fatigue", "these punctures are called bleed holes"), plus plain appositives ("a maintenance alcove, a cutout in the tunnel walls"). Roughly one term per explainer, not a stack. **[measured/interpretation]**
9. **Film 003's problem is one contiguous block.** Six consecutive sentences, s10–s15 (L6 through the first sentence of L10), are **85 words = 45.9%** of the 185-word script: 0 "you/your", 0 sentence-initial core turns, 0 contractions, 7 number expressions, 1 colon, and undefined market terms (PJM's role, reserve power, megawatt-day, auction cap, independent monitor, capacity costs, grid upgrades). Those six sentences are the **core** written-voice block and read as a policy brief; the lines around them (L1, L3, L4, L11) are mostly good talk. **[measured/interpretation]**
10. **Core written-voice = 6 of 20 sentences (30%), 85 of 185 words (45.9%).** Core sentences: s10–s15 (L6, L7, L8, L9 and the first sentence of L10); fully written-voice lines: **L6, L7, L8, L9**. Adding two borderline sentences — s3 (L2, "an enormous amount of power") and s8 (L5, "It spreads that cost across the grid") — gives an **inclusive** count of **8 of 20 sentences (40%), 106 of 185 words (57.3%)**; borderline lines: **L2, L5**. Line-level detail in §6. **[measured/interpretation]**
11. **The old "premise -> But -> steps with a number -> punchline" schema is a family, not a template.** It fits the modal 2026 story clip: opening event (~6 s), a But/Then/You see turn at 9–10 s, 4 more sentences, a longer final sentence at ~81% runtime. It does not fit 14/55 clips with no core turn, and "steps with a number" is not universal (17/55 have no number expression at all beyond "one"). **[measured]**
12. **The main failure of Film 003 is not its hook, its pacing, or its "you" count; it is that half the script talks about institutions and quantities instead of people and things.** Fix the six-sentence block with concrete actors, audible connectives and defined terms; keep the verified facts exactly as they are. **[interpretation]**

---

## 1. Hypothesis, method, sample limits

### 1.1 Hypothesis

> Zack D. Films' recent Shorts are not mini-documentaries with a narrator; they are **spoken stories/explanations built one utterance at a time**: a concrete event in sentence 1, a short chain of cause and effect glued by sentence-initial But/So/Then/Now/You see, quantities used as images, and a final longer sentence that pays the opening off. "Talk" comes from (a) concrete actors and verbs, (b) one new fact per sentence with the old subject carried forward, (c) audible logical glue, and (d) terms and numbers explained in the same breath — not from slang, fillers, or short sentences.

The test in this document is whether the 56-clip sample (55 clips with usable English ASR transcripts, 1 untranscribed/ASR-failed clip excluded) supports that description, where it must be revised, and exactly how Film 003's script departs from it.

### 1.2 Sample and eras

- **Frame:** 4,372-video Shorts census (`data/census-zack-shorts.tsv`). **Sample:** 56 clips (1.28%), described in the brief as stratified "latest 18, spread 26, oldest 12". Upload dates in this sample: 2022 n=15, 2023 n=3, 2024 n=7, 2025 n=6, 2026 n=25.
- **Eras used here** (to keep the old template from contaminating the format we clone): **2022** (n=15; older talking-head/archive template per the study brief and extractor notes), **2023–25** (n=16; transition/explainer), **2026** (n=25; the current 3D-scene format). 2023–25 is internally mixed; treat it as a middle group, not a clean style.
- **Narrated n = 55 (1 untranscribed, excluded).** `fRB508Qj3eQ` ("Making Chocolate Bowls With Balloons", 15.34 M views, 22.3 s) is **untranscribed / ASR-failed, not silent**: the English ASR failed on it (Whisper emitted 5 hallucinated words, "I'll see you next time.", at 0.29 words/s, f0 65 Hz / 19% voiced), while the 1 fps contact sheet `contact/fRB508Qj3eQ.jpg` shows a complete recipe demo **with a presenter on camera** and no captions (round-1 audit F-A1; extractor note zack-02). It is excluded from **every** speech/script statistic and its opener is **unknown**; all shares in this document use 55 as the denominator, and the appendix shows this row as n/a. (If it were wrongly counted as a statement opener, as in `data/aggregate.json`, statement would be 38/56 = 67.9%.)
- **ASR edge cases (narrated clips):** `KpB_yOJcsmg` has missing sentence punctuation in the first half (Whisper collapsed four sentences into one 55-word "sentence"); `MMaQpXnMaDk`, `JEUlSDAXlXU`, `t0ezeZ4Iag4`, `qKP5dQVvCfA`, `IqXzCiuX2ck`, `rQ64SjmogKg` were split at abbreviations or lower-case continuations. For sentence timing and sentence-length analysis I re-merged these (`merge_sents` in `scripts/s1_analysis.py`; verified against direct word-timing sentence spans in `scripts/s1_round1_fixes.py`), which changes the sentence count in 6 clips and removes 10 artificial fragments. Raw `data/aggregate.json` figures use the unmerged Whisper sentences and n=56; the two differ slightly by design. `KpB` is kept but reported with and without.

**Table 1 — era summary [measured]**

| Era | n narrated | Median views | Median duration | Median words | Median words/s | Median words per sentence* | Median Flesch-Kincaid grade |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2022 | 15 | 16.26 M | 35.8 s | 111 | 3.11 | 13.1 | 7.7 |
| 2023–25 | 16 | 14.43 M | 30.1 s | 80 | 2.61 | 15.3 | 7.4 |
| 2026 | 24 | 4.94 M | 36.2 s | 103 | 2.84 | 16.1 | 7.0 |
| **All narrated** | **55** | **10.49 M** | **34.7 s** | **99** | **2.82** | **15.8** | **7.2** |
| *All 56 incl. untranscribed (aggregate.json)* | *56* | *10.49 M* | *34.7 s* | *98* | *2.81* | *15.6* | *7.2* |

\* Era column uses the raw `language.avg_sentence_words` median (narrated clips; `scripts/s1_analysis.py`); the merged-sentence statistics used in §4.1 give a median of 15.0 (mean 15.69, n=371) for the 55 narrated clips. `data/aggregate.json` (n=56 including `fRB508Qj3eQ`, unmerged sentences) gives median words 98, wps 2.81, avg sentence 15.6 and 2026 avg sentence 16.0 — the small gaps come from the untranscribed clip (5 hallucinated words, treated as one 5-word sentence) and from variable denominators. Views are cumulative YouTube counts and are heavily age-confounded: 2022 clips have had 4.8 years to accumulate views, 2026 clips weeks or days (one, `rQ64SjmogKg`, was uploaded on the study date and has 189k). **Do not read class-vs-views differences as causal.**

### 1.3 ASR (transcript) limits — read before using any quote

The transcripts are **faster-whisper `small.en` output** (`scripts/extract.py`). Consequences:

- **Proper nouns are misspelled.** Observed: "Bucky's" for Buc-ee's (`28tsWUtJP7U`, `7vwjyVLcAU8`, `IrmAqCMEPbA`, `1t4493BFQNs`); "fuffow" / "Fofão" (`Mq_UntOdr0U`); "GLP ones" for GLP-1s (`ku7gilLtrM8`); "doll pocket knife" for dull pocket knife (`hBiMvvdaE8I`); "repelled" for rappelled (`hBiMvvdaE8I`); "Big Peace" for Big Piece (`JEUlSDAXlXU`); "water burger" / "What-A-Burger" for Whataburger (`jTbeIL5W-1M`); "Noelle Edmond" for Noel Edmonds (`t0ezeZ4Iag4`); "Dunblobbin" (`t0ezeZ4Iag4`); "Harris's Hawks" (`68QZgeWnMYo`). Treat spellings in quotes as ASR, not as the channel's copy.
- **Numbers are written as digits by Whisper, inconsistently.** Large numbers and percentages usually come out as digits ("99.9%", "5,000", "$25"), small counts often as words ("six inches", "five more", "two hours"). We therefore counted **digit numbers** (a lower bound on quantity mentions) and separately **number words** (a noisy upper bound; "one" excluded). We cannot know whether the original script wrote "twenty-nine" or "29"; the *audio* is the same. **[unverified]**
- **Punctuation is generated by the model.** Sentence boundaries, commas and question marks are Whisper's guesses. That makes sentence-length and comma statistics indicative, not exact; timing measured from **word timestamps** is more reliable than punctuation.
- **No disfluencies, breaths or false starts are kept.** "Talk" here means *written-for-speech syntax*, not ums and ahs. Voice performance (hesitation, warmth, irony) must be judged from audio, not from these texts.
- **One untranscribed transcript** (`fRB508Qj3eQ`: English ASR failed; 5 hallucinated words; presenter on camera) and one collapsed opening (`KpB_yOJcsmg`) are flagged above.

All verbatim quotes below are ASR and checked as exact substrings of `data/zack/<id>.json` (`scripts/s1_quotes_check.py`, 41/41 verified).

### 1.4 Definitions used

- **Sentence 1 end time** = end timestamp of the last word of the abbreviation-merged sentence 1, cut directly from the **word timestamps** by sentence-ending punctuation on the word tokens (`scripts/s1_round1_fixes.py`). Reported in seconds and as % of clip duration (`video.duration_s`).
- **Core turn** = a sentence (index ≥1) whose first word is *But, So, Then, Now, You see, Well,* or *Because*. `And` is reported separately because it is both a coordinator and a filler. Sentence-initial position (case-insensitive) is the detector; a mid-sentence "but" is not a turn for timing purposes (but is counted under "any occurrence").
- **Digit number** = regex `\$?\d[\d,]*(?:\.\d+)?%?` token in the transcript. Includes dates; a date/label check and number-word check are reported alongside. **Number-bearing sentences** are counted on the abbreviation-merged sentence set (raw unmerged counts are given alongside where they differ).
- **Final sentence** = last sentence in the abbreviation-merged list. **Final-sentence start** = **first-word start** (word timestamps) of that sentence; **tail** = `video.duration_s` − end of the last word.
- **Written-voice** [interpretation] = a sentence that would be at home in a policy brief, news wire or corporate explainer, and would not be said that way to one listener at a table: stacked nominal abstractions, institutional/process subjects, undefined technical or market terms, news timestamps, wire-copy colons, hedged attribution, exact figures without a yardstick. **Core declared block** = s10–s15 (six consecutive sentences, 85 words); **borderline** = s3 and s8 (two single sentences that fail the spirit but are not nominal stacks); **inclusive** = core + borderline (8 sentences, 106 words).

### 1.5 Sampling uncertainty (round-1 addition)

**Design limits.** n = 56 of 4,372 (1.28%), stratified as latest 18 / spread 26 / oldest 12 as given in the brief — **not a random sample**; the effective script sample is 55 clips with usable English transcripts. It is pooled across eras (2022 n=15, 2023–25 n=16, 2026 n=25 of which 24 narrated), and the 2026 subsample is skewed to one week: **18 of the 25 2026 uploads are dated 20–24 Dec 2026** (2 on 20 Dec, 5 on 21 Dec, 4 on 22 Dec, 5 on 23 Dec, 2 on 24 Dec), two were uploaded on the study date, and 2023 has only 3 clips. Views are cumulative and age-confounded (2022 median 16.26 M vs 2026 narrated 4.94 M), so every class-vs-views or era comparison in this document is **descriptive/exploratory, not causal**, and no claim here should be read as "X opener makes videos perform better". All 95% intervals below are Wilson score intervals for shares (n=55) and percentile-bootstrap intervals (10,000 resamples, seed 20261224) for medians.

**Table 1b — Wilson 95% confidence intervals for main shares (n=55 narrated; the one untranscribed clip is an unknown, not a zero)**

| Share | k/55 | % | 95% CI |
|---|---:|---:|---|
| statement/action opener | 37 | 67.3% | 54.1–78.2% |
| If/When opener | 9 | 16.4% | 8.9–28.3% |
| You/Your opener | 4 | 7.3% | 2.9–17.3% |
| Have you ever opener | 3 | 5.5% | 1.9–14.9% |
| question opener | 1 | 1.8% | 0.3–9.6% |
| Imagine opener | 1 | 1.8% | 0.3–9.6% |
| any core turn (7 markers) | 41 | 74.5% | 61.7–84.2% |
| sentence-initial But | 26 | 47.3% | 34.7–60.2% |
| sentence-initial So | 17 | 30.9% | 20.3–44.0% |
| sentence-initial Then | 12 | 21.8% | 12.9–34.4% |
| sentence-initial Now | 8 | 14.5% | 7.6–26.2% |
| sentence-initial You see | 8 | 14.5% | 7.6–26.2% |
| sentence-initial Well | 5 | 9.1% | 3.9–19.6% |
| sentence-initial Because | 2 | 3.6% | 1.0–12.3% |
| any "but" anywhere | 38 | 69.1% | 56.0–79.7% |
| any you/your | 29 | 52.7% | 39.8–65.3% |
| zero you/your | 26 | 47.3% | 34.7–60.2% |
| any digit number | 31 | 56.4% | 43.3–68.6% |
| any digit or number word | 38 | 69.1% | 56.0–79.7% |
| final sentence opens on a core turn word | 17 | 30.9% | 20.3–44.0% |
| final sentence opens on a connective (core + And + Until) | 27 | 49.1% | 36.4–61.9% |
| final sentence opens on any connective | 33 | 60.0% | 46.8–71.9% |
| contractions present (published regex) | 35 | 63.6% | 50.4–75.1% |
| "called / known as / translates to" present | 9 | 16.4% | 8.9–28.3% |
| any exact 3-gram repeat | 20 | 36.4% | 24.9–49.6% |

**Bootstrap 95% CIs for key medians (n=55 clips unless noted):** sentence-1 end 5.70 s [4.76, 6.42]; sentence-1 end as % of runtime 14.94% [12.8, 18.4]; first core turn (videos with one, n=41) 9.58 s [6.94, 12.04] and 24.8% of runtime [19.7, 35.8]; final-sentence first-word start 80.8% [77.6, 83.7]; tail 0.56 s [0.48, 0.58]; sentence length (371 sentences) median 15.0 words [14.0, 15.0]. Cells in the opener-by-views table are 1–4 clips; their medians should be read with that interval width in mind. With one untranscribed clip, any share over 56 would be k/56 with k in the class plus 1 unknown — do not fold the unknown into a class.

---

## 2. Opening hooks (56 clips; n=55 narrated, 1 untranscribed)

### 2.1 Classification rules

Classification uses **only the first sentence** (first sentence from `language.first_sentence`, corrected for the `MMaQp`/`JEUl` abbreviation splits in the timed text). Order of precedence: *Have you ever* → *Imagine* → *If/When* (first word) → *You/Your* (first word) → *question* (first sentence ends `?`) → *statement/action*. The "question" class therefore excludes "Have you ever wondered…?" openers, which are their own class. Imperative instructions ("Cut a flat strip…", "Draw a circle…") are counted under statement/action and broken out in Table 3.

### 2.2 Classes, counts, views and examples (n=55 narrated + 1 untranscribed unknown)

**Table 2 — first-sentence opener class [measured; views exploratory, not causal]**

| Class | n (of 55 narrated) | % | Median views (narrated 55) | Mean views | Median views, 2023–26 narrated (n=40) | Examples (ID, views, quote — ASR) |
|---|---:|---:|---:|---:|---:|---|
| **statement / action** | 37 | 67.3% | 9.88 M | 13.4 M | 6.94 M (n=24) | `hBiMvvdaE8I` 37.80 M "An 800-pound boulder fell on a man's forearm while exploring a canyon in Utah." · `28tsWUtJP7U` 12.14 M "This is Bucky's, it's the largest gas station in the world." · `KloG4RLSVkY` 36.80 M "An arrow lodged six inches into the boy's cheek." · `N0YLXIQ9wVI` 13.13 M "Cut a flat strip from the Amazon box…" |
| **If / When** | 9 | 16.4% | 13.71 M | 27.1 M | 13.71 M (n=9) | `yy5xxh0wt2U` 105.65 M "When you use a derma roller, it pushes a bunch of tiny needles into your face…" · `tZMSO9Im3f0` 24.88 M "If you take a huge bite of ice cream, you'll probably get a brain freeze." · `GwgYkoaKcGI` 12.16 M "If you catch a ball at an NBA game, you might think you just got a souvenir…" · `ExVUZoMcpqM` 46.70 M (If), `l6wc3_g3phc` 9.80 M (If), `KpxhAYKfZFE` 13.71 M (If), `DCfIq_FtpbE` 13.86 M (If), `CHhpBoFGRx4` 8.40 M (When), `ku7gilLtrM8` 9.01 M (When) |
| **You / Your** | 4 | 7.3% | 4.06 M | 11.7 M | 4.06 M (n=4) | `U1v32XT2zWg` 37.96 M "Your heart generates enough force to squirt blood 30 feet across a room." · `Wan3zZ2efH0` 2.26 M "You find a wallet on the floor of a subway…" · `f4maj812xzQ` 5.86 M "Your brother stole your Nintendo Switch…" · `2n5x7gSqNYE` 0.82 M "You ask to cut ahead in the lunch line…" |
| **Have you ever** | 3 | 5.5% | 27.89 M | 24.7 M | 5.14 M (n=1) | `77gFoiRxHto` 41.06 M "Have you ever wondered how this trick is done?" · `a7_aQ8KqbVQ` 27.89 M "Have you ever noticed those tiny holes on airplane windows?" · `5jx8XwEGAGU` 5.14 M "Have you ever wondered why caffeine keeps you awake?" |
| **question** | 1 | 1.8% | 33.15 M | 33.2 M | 33.15 M (n=1) | `5Ep5tfzJpIg` 33.15 M "Do hand sanitizers really kill 99.9% of germs?" |
| **Imagine** | 1 | 1.8% | 5.85 M | 5.8 M | 5.85 M (n=1) | `mCQOfy300tw` 5.85 M "Imagine a giant pencil stretching from Earth all the way to the Sun." |
| **Total narrated** | **55** | **100%** | **10.49 M** | — | — | plus **1 untranscribed / ASR-failed** 2026 clip (`fRB508Qj3eQ`, 15.34 M views): opener **unknown**, excluded from all percentages and class medians |

Notes on Table 2:

- **Denominator is 55 narrated clips, not 56.** `fRB508Qj3eQ` is untranscribed (ASR failed), so its opener is unknown and it is not counted as a statement. `data/aggregate.json` classifies it as statement (because its hallucinated 5-word transcript ends without "?") and reports statement 38/56 = 67.9%; if that clip were counted as statement the figures would be 38/56, 9/56, 4/56, 3/56, 1/56, 1/56. All percentages, views medians and Wilson CIs in this document use n=55 narrated. Aggregate medians including it: statement 10.18 M, if 13.79 M, when 9.01 M, you 4.06 M, have_you_ever 27.89 M, question_word 33.15 M, imagine 5.85 M (aggregate also splits if (6) + when (3); merged here as 9).
- **[interpretation]** The median-view ordering (question / Have you ever high, You low) is **exploratory and not a license to conclude "questions perform better"**. Cells are 1–4 videos; the three Have-you-ever clips are 2022 (`77g`, `a7`) and 2023 (`5jx`), so the class partly measures age. In the 2023–26 narrated slice (n=40) the only Have-you-ever clip is the 5.14 M caffeine video; the single question opener is the 33.15 M hand-sanitizer video. The robust pattern is **count**, not views: 67.3% statement/action and only 1.8% direct question. The two largest narrated clips overall open on different classes (`yy5xxh0wt2U`, 105.65 M, If/When; `dEkugqcKW50`, 51.81 M, statement), so opener class does not determine reach.
- **2022 vs 2023–25 vs 2026 (narrated only):** 2022 (n=15): 13 statement + 2 Have-you-ever. 2023–25 (n=16): 7 statement, 6 If/When, 1 You, 1 Have-you-ever, 1 question. 2026 (n=24 narrated): **17 statement, 3 If/When, 3 You, 1 Imagine**; the 25th 2026 upload (`fRB508Qj3eQ`) is untranscribed/unknown. If/When and You are recent-format tools; the declarative statement is the constant.

### 2.3 Inside statement/action (n=37 narrated)

**Table 3 — statement/action sub-classes [measured]**

| Sub-class | n | Median views | IDs |
|---|---:|---:|---|
| third-person agent/object event ("An arrow lodged…", "The hawk lands…", "The teacher gave her…") | 14 | 8.99 M | 1t4493BFQNs, IrmAqCMEPbA, dEkugqcKW50, hBiMvvdaE8I, KloG4RLSVkY, EKbsfF8uo54, 7bpMjT0V3Y0, u0SlTUkF8bs, 68QZgeWnMYo, aMG9oMNiRXg, nPMfBDL6FN8, HPz6XuudIVo, zHEC3ojOCA0, 8H_kI3jisUc |
| third-person pronoun event ("He got into the taxi…", "She started gasping…", "They built…") | 10 | 3.32 M | VoBm0PRL5-Y, ghxXzW2A1E8, l5sMyR89wBE, ltCg_3LlvkU, aqI-PuWGJi0, ubVMxzXaCcY, IqXzCiuX2ck, E3eEJiceNrY, bxVmMexAjII, rQ64SjmogKg |
| demonstrative / existential ("This is $60,000.", "This is Mr. Blobby…", "There is a secret…") | 6 | 25.28 M | qKP5dQVvCfA, 28tsWUtJP7U, MMaQpXnMaDk, KpB_yOJcsmg, GNCFMontiCA, Mq_UntOdr0U |
| time/place frame ("In 1950, Whataburger opened…", "In 1998, a salvage company…") | 3 | 13.46 M | jTbeIL5W-1M, t0ezeZ4Iag4, JEUlSDAXlXU |
| adverbial clause ("While this company is loved…", "As they lifted the statue…") | 2 | 8.59 M | 7vwjyVLcAU8, 5hmhXdPHfW8 |
| imperative instruction ("Cut a flat strip…", "Draw a circle…") | 2 | 11.81 M | N0YLXIQ9wVI, XJdpCq0ZOLo |

(The untranscribed `fRB508Qj3eQ` is not in this table; its hallucinated "I'll see you next time." is not an opener.)

**[interpretation]** 24 of the 55 narrated openers (43.6%) are third-person agent/event openings already mid-action: **14 with a named agent or object as subject** ("The hawk lands…", "The teacher gave her…") **+ 10 with a pronoun** ("He got into the taxi…", "She started gasping…", "They built…"). The six "This is / There is" openers are not definitions: they point at an object or a secret ("This is $60,000.", "There is a secret about Disneyland…"). No clip opens with "In recent years", "Did you know", "Here's why", or a greeting.

### 2.4 How fast sentence 1 resolves

**Table 4 — time to end of sentence 1 [measured, word timestamps; narrated n=55]**

| Group | n | Median s | p10 s | p90 s | Median % of runtime | p10 % | p90 % |
|---|---:|---:|---:|---:|---:|---:|---:|
| all narrated | 55 | 5.70 | 3.38 | 9.11 | 14.9% | 7.8% | 27.3% |
| excluding `KpB_yOJcsmg` (ASR punctuation collapse) | 54 | 5.50 | 3.37 | 8.83 | 14.6% | 7.8% | 26.5% |
| 2022 | 15 | 4.22 | 2.29 | 9.09 | 12.2% | 6.6% | 24.9% |
| 2023–25 | 16 | 5.68 | 3.60 | 8.97 | 16.4% | 10.2% | 32.8% |
| 2026 | 24 | 6.39 | 4.07 | 8.63 | 18.4% | 10.4% | 24.7% |
| by opener: statement | 37 | 5.94 | — | — | 14.0% | — | — |
| by opener: If/When | 9 | 7.38 | — | — | 24.0% | — | — |
| by opener: You/Your | 4 | 5.73 | — | — | 17.0% | — | — |
| by opener: Have you ever | 3 | 3.16 | — | — | 9.3% | — | — |
| by opener: question | 1 | 4.68 | — | — | 15.0% | — | — |
| by opener: Imagine | 1 | 4.00 | — | — | 10.6% | — | — |

Additional facts:

- **Definition of the sentence-1 timing:** sentence spans are cut from the **word timestamps** by sentence-ending punctuation on the word tokens (abbreviation-aware, after merging ASR splits); sentence-1 end = end time of the last word of that span; % uses `video.duration_s`. This matters for two clips whose number words are split in Whisper's word list ("99.9%" → "99", ".9", "%"): word-count alignment stops `5Ep5tfzJpIg`'s sentence 1 at "of" (4.22 s) instead of the true last word "germs?" (4.68 s), which would move that clip from 15.0% to 13.5% and shift the median % from 14.94% to 14.24%. The word-timing value is used here (**14.94%**, rounded 14.9%; `scripts/s1_s1endcheck.py`, `s1_round1_fixes.py`).
- First sentence length (merged first sentences): median **15 words**, mean **16.98**, p10 9, p90 24.0, max 55 in `KpB`; **9/55** first sentences are ≤10 words. (Raw unmerged ASR first sentences — which counts "This is Mr." and "…RMS Inc." as sentences — give mean 16.36 and p90 23.2.) The shortest merged first sentences are `qKP5dQVvCfA` "This is $60,000." (4 words, 1.78 s) and `77gFoiRxHto` "Have you ever wondered how this trick is done?" (9 words, 1.98 s). The median "statement" opener is 15 words.
- Speech begins at 0.00 s in **54/55** clips. The only late start is `t0ezeZ4Iag4` at 2.88 s (old 2022 template). There is no logo/hello/pause before the first word in the recent format. **[measured]**
- Fastest-resolving hook classes: "Have you ever" (median 3.16 s, 9.3%): the question is the whole sentence, median 9 words. Slowest: "If/When" (7.38 s, 24.0%): the condition sets a scene and the consequence lands at the end of a long sentence (If/When first sentences median **22 words**; `ExVUZoMcpqM` 28 words, 9.36 s, 35.9%; `KpxhAYKfZFE` 28 words, 10.16 s, 37.0%). First-sentence word medians by class (merged): statement 15 (n=37), If/When 22 (n=9), You/Your 17.5 (n=4), Have you ever 9 (n=3), question 9 (n=1), Imagine 13 (n=1).
- The 2026 format resolves sentence 1 **later** than 2022 (6.39 s / 18.4% vs 4.22 s / 12.2%): recent openings are 15–21-word story sentences ("The swordfish raced toward the object until it lunged forward…" 20 words, 7.86 s; "The hawk lands on top of another…" 21 words, 6.36 s), not one-line facts.

**[interpretation]** The "5-second rule" this channel actually follows is: **the premise starts at 0 s and is fully spoken by ~4–7 s** (the median sentence 1 ends at 5.7 s of a 34.7 s clip). It is not a 1-second slogan; it is one concrete sentence long enough to contain a thing, a verb and usually a twist or number. For Film 003, the measured 1.81 s first sentence (`L1.wav`: 6 words, silence run 1.81–2.34 s) is much *faster* than any recent Zack opening. The hook is not the problem; the drop-off comes later.

---

## 3. Structure: turns, numbers, endings, CTA

### 3.1 Turn markers (sentence-initial, n=55 narrated)

**Table 5 — sentence-initial connectives [measured]**

| Marker | Videos with ≥1 (n / 55) | Occurrences | First landing, median s | First landing, median % runtime | p10 s | p90 s |
|---|---:|---:|---:|---:|---:|---:|
| But | 26 (47.3%) | 32 | 15.36 | 38.5% | 4.86 | 27.97 |
| So | 17 (30.9%) | 19 | 18.96 | 48.4% | 10.80 | 27.40 |
| Then | 12 (21.8%) | 13 | 15.50 | 42.8% | 8.76 | 18.91 |
| Now | 8 (14.5%) | 10 | 11.75 | 33.3% | 4.75 | 31.81 |
| You see | 8 (14.5%) | 8 | 9.49 | 29.9% | 7.21 | 11.65 |
| Well | 5 (9.1%) | 6 | 4.94 | 15.9% | 3.65 | 7.63 |
| Because | 2 (3.6%) | 2 | 23.86 | 58.5% | 23.27 | 24.45 |
| **Core (the seven above)** | **41 (74.5%)** | **90** | **9.58** | **24.8%** | **4.54** | **24.00** |
| And (context; not in core) | 22 (40.0%) | 27 | 17.99 | 51.0% | 4.38 | 24.13 |

"First landing" is over videos that contain that marker (for core: n=41). Counting occurrences of "but" anywhere (not just sentence-initial): 38/55 videos (69.1%), 68 occurrences, 1.17 per 100 words. Same for "so" 27 (23/55), "then" 25 (22/55), "now" 13 (10/55), "Because" 7 (6/55), "You see" 8 (8/55), "Well" 11 (9/55) (`s1_extra3.py`).

### 3.2 Where turns land and how many per video

- **Per-video core-turn count:** median **1.0**, mean 1.64, distribution `{0: 14, 1: 14, 2: 13, 3: 9, 4: 2, 5: 3}`. 14/55 videos use none of the seven turns.
- **When they have a turn, the first one lands at median 9.58 s (24.8% of runtime)**, 25th–75th percentile 4.54–24.00 s. That is close to the old "~10 s" claim — but only if "turn" means *any* core connective, not "But".
- **All 90 core turns as % of runtime:** p10 14.5%, p25 24.9%, median 42.9%, p75 61.1%, p90 81.4%. Decile bins: 0–10%: 1, 10–20%: 14, 20–30%: 14, 30–40%: 12, 40–50%: 14, 50–60%: 12, 60–70%: 5, 70–80%: 8, 80–90%: 8, 90–100%: 2. Turns are not clustered at one "10-second mark"; they keep arriving to the end.
- **First-turn sentence index:** sentence 1 (i.e., the second sentence): 19 videos; sentence 2: 10; sentence 3: 5; sentence 4: 5; sentence 8: 1; sentence 13: 1 (median index 2). After the first core turn, a median of **4 sentences** remain (mean 3.93; distribution 0:3, 1:4, 2:7, 3:5, 4:10, 5:3, 6:3, 7:2, 8:2, 10:1, 15:1).
- **Sentence count per video:** median 6.0, mean 6.75, range 3–20 (merged sentences; n=55). `XJdpCq0ZOLo` has 5 sentences and `aqI-PuWGJi0` 4, both with very long sentences (avg 20.4 and 26.0 words).
- **Era split [measured]:**

| Era | n | Videos with ≥1 core turn | Core turns per video | First-turn words (count) |
|---|---:|---:|---:|---|
| 2022 | 15 | 9/15 | 0.80 | Now 3, Well 2, So 2, But 2 |
| 2023–25 | 16 | 9/16 | 1.31 | But 6, Well 2, Then 1 |
| 2026 | 24 | 23/24 | 2.38 | But 7, Then 6, You see 4, Now 4, So 2 |

The 2022 template relies on "Now"/"Well" (talk-show signposting) and few turns; the 2026 3D-scene format uses **But + Then + You see + Now** as a regular rhythm (37.7% of 2026 sentences start on one), which is why the recent clips feel like a chain of beats rather than a list of facts. "You see" as a sentence opener appears in 8/55 videos (7 with the comma form "You see, …"; `5Ep5tfzJpIg` has the question "You see this tiny asterisk?"), 5 of them in 2026 (`ltCg_3LlvkU`, `68QZgeWnMYo`, `GwgYkoaKcGI`, `2n5x7gSqNYE`, `f4maj812xzQ`) and 3 earlier (`5Ep5tfzJpIg`, `5jx8XwEGAGU`, `a7_aQ8KqbVQ`); it is the first turn in 4 videos. "Well" is the classic 2023–25 explainer opener-answer ("Well, you might think…"). **[measured/interpretation]**

- **Longest turn-free run (sentences)** [measured]: median 6.0 in 2022 (p90 9.2), 3.5 in 2023–25, **2.0 in 2026** (mean 2.71, p90 4.7, max 8). Film 003: **12 sentences in a row (s7–s18, 123 words, 66.5% of script)**.

### 3.3 Old claims, checked against this data

Source of old claims: third-party summaries collected in `research/2026-12-24-five-second-rule/02-zack-style-breakdown.md` ("premise -> But complication (first lands median 10.3 s) -> 2-3 steps with a number -> final But punchline; But turn in 68% of scripts").

| Old claim | Verdict from this sample | Evidence |
|---|---|---|
| "Premise in one sentence" | **Supported.** Sentence 1 is a complete premise in all 55 narrated clips after abbreviation merge (the 56th, `fRB508Qj3eQ`, is untranscribed/ASR-failed and not assessed). It resolves at median 5.70 s = 14.9% runtime (median of per-clip percentages 14.94%). | Table 4 |
| "But complication lands at ~10.3 s" | **Half right.** The first turn *of any core kind* lands at median 9.58 s (24.8%, n=41) — close to 10 s. The first sentence-initial **But** lands at **15.36 s** (38.5%, n=26). Use "first turn at ~10 s", not "But at ~10 s". | Table 5 |
| "But turn in 68% of scripts" | **Only if counting "but" anywhere.** Any "but" = 38/55 (69.1%). Sentence-initial But = 26/55 (47.3%). No core turn at all = 14/55 (25.5%). | §3.1, §3.2 |
| "2–3 steps that go further" | **Family resemblance, not a fixed count.** After the first core turn, median 4 sentences remain (range 0–15); total sentences per clip median 6, range 3–20. Many clips are single-mechanism explainers with one "You see" and one "So", not a numbered ladder. | §3.2 |
| "usually with a number" | **Partly.** 38/55 videos (69%) contain a digit number or number word; 17/55 contain neither (beyond "one"). Numbers sit at the opening (9/31 in sentence 1), the middle, *and* the final sentence (14/31). They are not only in "steps". | §3.4 |
| "final But punchline" | **Partly, and "But" is the wrong word.** 17/55 final sentences open on a core turn word (But 6, So 7, Now 3, Because 1); **27/55** if non-core connectives And (9) and Until (1) are included, and 33/55 with any connective (If/When/At the same time/Not to mention/Over time add 6). 14/55 contain a number; the final sentence is longer than the median sentence (median 19 words vs 15). But only 1/55 ends on a question and many endings are quiet facts or advice ("to fix it, simply warm the top of your mouth…", `tZMSO9Im3f0`). It is a **landing**, not always a punchline. | §3.5 |

### 3.4 Numbers: where and how they appear

- **Coverage.** Digit numbers in 31/55 videos (56.4%): 70 tokens, 1.20 per 100 words; per-video median 1, mean 1.27, max 7 (`qKP5dQVvCfA`, the "$60,000 → penny" wealth-scale clip, which is built entirely from numbers). Add number words excluding "one": 26 tokens in 19 videos; **38/55 (69.1%)** contain a digit number or a number word; 17/55 contain neither (`77gFoiRxHto`, `a7_aQ8KqbVQ`, `tZMSO9Im3f0`, `5jx8XwEGAGU`, `yy5xxh0wt2U`, `ExVUZoMcpqM`, `VoBm0PRL5-Y`, `l5sMyR89wBE`, `N0YLXIQ9wVI`, `68QZgeWnMYo`, `GwgYkoaKcGI`, `Wan3zZ2efH0`, `IqXzCiuX2ck`, `8H_kI3jisUc`, `f4maj812xzQ`, `l6wc3_g3phc`, `rQ64SjmogKg`).
- **One number per sentence.** On the merged sentence set, **60** sentences contain at least one digit number: **51** carry exactly one, **8** carry two, **1** carries three (`qKP5dQVvCfA`). No sentence stacks four or more. (On the raw unmerged ASR sentence list the same regex gives 61 sentences: 53 one, 7 two, 1 three — the raw-vs-merged difference comes from the six abbreviation re-merges.)
- **Where they sit.**
  - Sentence 1: 9 of the 31 digit-number videos (11 of 38 if number words are included). Examples: `hBiMvvdaE8I` "An 800-pound boulder…"; `U1v32XT2zWg` "…squirt blood 30 feet across a room."; `5Ep5tfzJpIg` "…kill 99.9% of germs?"; `ku7gilLtrM8` "…it's about 350 calories."
  - Final sentence: 14 of 31 (19 of 38 when number words are included). Examples: `U1v32XT2zWg` "…58 million gallons of blood, which is enough to fill the Statue of Liberty ten times."; `DCfIq_FtpbE` "…5,000 gallons of pee… 1,200 watts… cook a full batch of pizza rolls in an air fryer."; `5hmhXdPHfW8` "…$25 on Christmas Day… made him over $200."; `7bpMjT0V3Y0` "…81 deaths and hundreds of injuries…"; `XJdpCq0ZOLo` "…an area of 10 circles…"
  - Distribution by sentence index (tokens): s0 10, s1 15, s2 7, s3 9, s4 10, s5 3, s6 8, s7 3, s9 2, s11 2, s13 1. Both ends are loaded; the middle carries the mechanism numbers.
  - Timing of digit-bearing words (82 ASR word timings contain a digit; midpoint/duration): deciles 0–10%: 8, 10–20%: 7, 20–30%: 8, 30–40%: 11, 40–50%: 7, 50–60%: 7, 60–70%: 5, 70–80%: 10, 80–90%: 15, 90–100%: 4. Median at **50.3%** of runtime. In the 31 videos: first digit word at median **34.0%** of runtime, last at **78.0%**. First half vs second half by token: **37 vs 33** digit tokens (`s1_numtime.py`; `s1_analysis.py`).
- **How they are said.**
  - Approximate markers (about, around, roughly, over, more than, up to, almost, nearly, at least, some): 67 occurrences in 36/55 videos — they are woven into roughly two-thirds of clips, typically next to a quantity ("about 350 calories", "around 5,000 gallons", "up to 50 times", "over 30 years", "more than 5,000 artifacts", "almost half a million dollars").
  - Units are one-token and concrete: "350 calories", "30 feet", "20 decibels", "800-pound", "16 days", "60%", "93%", "$25", "$200", "2,000 feet", "11,000 miles per hour". Money is $25/$200-style, not cents. Percentages appear in 2/55 videos (`5Ep5tfzJpIg`, `2n5x7gSqNYE`), 5 tokens.
  - Scale conversion is the signature move: "your heart will pump around **58 million gallons** of blood, which is **enough to fill the Statue of Liberty ten times**" (`U1v32XT2zWg`); "**350 calories** … **280 billion calories** … **80 million pounds of fat**" (`ku7gilLtrM8`); "**5,000 gallons** of pee … **1,200 watts** … **enough energy to cook a full batch of pizza rolls in an air fryer**" (`DCfIq_FtpbE`); "**670,000 gallons**, **enough to top off an Olympic-sized swimming pool**" (`U1v32XT2zWg`). "enough to" appears 3 times in 2 videos; scale words (thousand/million/billion/hundred) 14 times.
  - **Do not over-claim:** the transcripts write numbers as digits, so we cannot tell whether the script wrote "twenty-nine" or "29" (`unverified`); the audio result is what matters.

### 3.5 Endings and callbacks

**Table 6 — final sentence [measured, n=55; definition: final merged sentence, first-word start from word timestamps; tail = `video.duration_s` − end of last word; echo rule published in §3.5]**

| Measure | Value |
|---|---:|
| Final sentence starts (first-word start), median | 26.24 s (80.8% of runtime) |
| p10 / p90 start | 66.7% / 90.3% of runtime |
| Final sentence length, median (mean) | 19 words (19.8); all sentences median 15 |
| Tail after last word, median (p10 / p90) | 0.56 s (0.17 / 0.81); max 2.13 s (`u0SlTUkF8bs`) |
| Final sentence opens on a **core** turn word (But/So/Then/Now/You see/Well/Because) | 17/55 (But 6, So 7, Now 3, Because 1) |
| Final sentence opens on a connective (core + And 9 + Until 1) | 27/55 |
| Final sentence opens on any connective (adds If 1, When 1, At the same time 1, Not to mention 1, Over time 2) | 33/55 |
| Final sentence contains a digit number | 14/55 |
| Final sentence is a question | 1/55 (`JEUlSDAXlXU`, 2022: "What do you think? Was RMS out of line…") |
| Final sentence shares a content word with sentence 1 | ≈25–29/55 depending on stoplist; **29/55** under this study's rule (28/55 if "because" is excluded; 25/55 at ≥4 letters) |
| Any exact 3-gram repeated across sentences | 20/55 |

*Timing note (F-A6, verified).* The numbers above use **first-word start** of the final merged sentence from the raw word timestamps for all three start rows and for the tail. A word-count alignment (assigning `sentence_word_counts` to word tokens) truncates the last sentence on the two clips whose percentage tokens are split in Whisper's word list (`2n5x7gSqNYE`: counts sum 95 vs 97 words; `5Ep5tfzJpIg`: 83 vs 86 words, "99.9%" = 99 + .9 + %). That raises final-sentence start to 26.94 s (p10 68.2%) and tail p90 to 0.96 s. Those are alignment artifacts, not speech timings; direct word timestamps give **26.24 s / 80.8% / p10 66.7% / p90 90.3%** and **tail p10 0.17 / p90 0.81** (`scripts/s1_tailcheck.py`, `s1_s1endcheck.py`, `s1_round1_fixes.py`). Echo rule: alphabetic tokens of ≥3 letters, lowercased, not in the 96-word stoplist in `s1_round1_fixes.py`; with "because/while/…" also stopped, 28/55; ≥4 letters, 25/55. The 20/55 repeated-3-gram count is exact and not stoplist-dependent.

- **Final sentence is longer than average** (median 19 vs 15 words) and often opens with a plain connective: **17/55** open on a core turn word (But 6, So 7, Now 3, Because 1), **27/55** including And (9) and Until (1), **33/55** with any connective (adding If/When/At the same time/Not to mention/Over time). Examples: `aMG9oMNiRXg` "But the swordfish had died, so the crew ate it for dinner."; `bxVmMexAjII` "And the strangest part was, they had been living only a few streets apart."; `8H_kI3jisUc` "So anyone who got an A had cheated, which meant she was the only one who truly passed."; `l6wc3_g3phc` "But don't light one up, unless you've got thousands of dollars to burn."; `ku7gilLtrM8` "The elves send a search party down his pant leg, but all they find are a few empty injection pens."; `ltCg_3LlvkU` "Until three years later, when police searched the property…"; `2n5x7gSqNYE` "Because when the favor is small…".
- **The ending is not uniform.** Types seen: twist/joke (`aMG`, `l6wc`, `ku7`, `5Ep`), causal payoff (`8H_kI3jisUc`, `5hmh`, `u0S` is a quiet image close), instruction (`tZMSO9Im3f0` "And to fix it, simply warm the top of your mouth by pressing your tongue against it."; `ExVUZoMcpqM`), scale conversion (`U1v32XT2zWg`), and explanatory restatement (`5jx8XwEGAGU` "…Caffeine really just tricks your brain into thinking you're not tired."). **[interpretation]** The through-line is a **last beat that changes the meaning of the opening**, not a fixed "But punchline".
- **Callbacks are common:** ≈25–29/55 final sentences share a content word with sentence 1 (29/55 under this study's published rule; 28/55 excluding "because") (`GwgYkoaKcGI` "If you catch a ball at an NBA game…" → "So if you catch this ball during a game…"; `a7_aQ8KqbVQ` "…tiny holes on airplane windows?" → "without these tiny holes…"; `hBiMvvdaE8I` "An 800-pound boulder fell…" → "…on the boulder that nearly took his life."; `U1v32XT2zWg` "Your heart generates…" → "…your heart will pump…"; `l5sMyR89wBE` tooth plate; `Wan3zZ2efH0` wallet; `mCQOfy300tw` pencil; `ltCg_3LlvkU` tank; `IqXzCiuX2ck` cop).
- **Recurring phrases inside a video:** exact 3-grams recur in 20/55 (e.g. `GwgYkoaKcGI` "if you catch" s0 & s7; `77gFoiRxHto` "pulls on a" / "on a string" / "a string to" s5 & s6; `2n5x7gSqNYE` "to cut ahead", "you need to", "need to buy", "to buy lunch" s0 & s2/s3; `EKbsfF8uo54` "sailors were trapped" s0 & s3; `5hmhXdPHfW8` "a horse named" s1 & s4; `aqI-PuWGJi0` "the empire state" / "empire state building" s0 & s3; `7vwjyVLcAU8` "you have to" s8 & s9).
- **Speech ends almost at the end of the picture:** tail median 0.56 s (p90 0.81 s); no long outro card in the recent clips. `u0SlTUkF8bs` (2025 2-minute Christmas film) is the outlier at 2.13 s.

### 3.6 No CTA, no subscribe (n=55)

A regex for `subscribe|subscribing|like and|comment|follow|share|bell|notification|channel|link in|link below|let me know|what do you think|see you next` returns only 4 hits across 4 videos, and none is a subscription or engagement ask:

- `t0ezeZ4Iag4` (2022): "See you next week." — a sign-off, not a CTA.
- `JEUlSDAXlXU` (2022): "What do you think?" / "Was RMS out of line for this, or is this type of preservation worth it?" — audience question in the old template.
- `u0SlTUkF8bs`, `Wan3zZ2efH0`: "follow" used as a story verb ("soldiers from both sides started to follow"; "You follow them to a secluded park").

**Result: 0/55 narrated clips ask for a subscribe, like, comment, bell, share or link.** (The one untranscribed clip has no usable transcript and is not assessed.) The 2026 clips end on the story and stop. This is the cleanest negative rule in the sample.

---

## 4. Spoken syntax

### 4.1 Sentence length (vs our script)

**Table 7 — sentence length distribution [measured; abbreviation-merged sentences]**

| Statistic | Zack 55 narrated | Zack 2022 | Zack 2026 | Film 003 (ours) |
|---|---:|---:|---:|---:|
| Sentences (n) | 371 | 122 | 151 | 20 |
| Mean | 15.69 | 15.14 | 16.71 | 9.25 |
| Median | 15.0 | 14.0 | 16.0 | 7.0 |
| SD | 7.50 | 8.97 | 6.97 | 5.07 |
| p10 / p25 / p75 / p90 | 8 / 11 / 19 / 24 | 7 / 10 / 18 / 23.9 | 8 / 12 / 21 / 25 | 4.8 / 6 / 12.5 / 18 |
| Max | 55 (`KpB`) | 55 | 40 (`aqI-PuWGJi0`) | 19 (`L7`) |
| ≤5 words | 18 (4.9%) | 10 (8.2%) | 5 (3.3%) | 4 (20%) |
| ≤10 words | 84 (22.6%) | 35 (28.7%) | 22 (14.6%) | 13 (65%) |
| 11–15 words | 124 (33.4%) | 40 (32.8%) | 52 (34.4%) | 3 (15%) |
| 16–20 words | 84 (22.6%) | 27 (22.1%) | 37 (24.5%) | 4 (20%) |
| 21–25 words | 51 (13.7%) | 11 (9.0%) | 27 (17.9%) | 0 |
| 26–30 words | 12 (3.2%) | 2 (1.6%) | 5 (3.3%) | 0 |
| 31+ words | 16 (4.3%) | 7 (5.7%) | 8 (5.3%) | 0 |
| >20 words | 21.3% | 16.4% | 26.5% | 0% |
| >24 words | 8.9% | 8.2% | 11.3% | 0% |

*Percentages in the bins for our 20 sentences: 20% ≤5, 45% 6–10, 15% 11–15, 20% 16–20. The raw, unmerged aggregate for all 56 (382 sentences) is mean 15.25, median 14.0; differences are from the 6 abbreviation merges and the excluded untranscribed clip (`fRB508Qj3eQ`). Film 003 sentence counts are from `data/ours/script_ours.json`.*

**[interpretation]** This reverses the naive lesson. Zack's recent script is **not** a string of four-word punchlines: 51% of 2026 sentences run 16+ words (26.5% >20), and the median sentence is 16 words with a comma and usually a subordinate clause. Film 003 already satisfies the house-guide rule "average 8–14 words"; in fact it is at the very bottom of that band and 65% of its sentences are ≤10 words. The written-voice feel therefore does **not** come from long sentences. It comes from *what is inside* the medium-length sentences (nominal stacks, jargon, institutional subjects) and from what is missing around them (turns, concrete actors, defined terms).

### 4.2 Very short sentences, fragments and one-line beats

Zack uses short sentences as **beats**, about 1 in 20 sentences (18/371, 4.9% ≤5 words), usually at a pivot or as a stinger, and then returns to a 15–20-word sentence:

- `28tsWUtJP7U`: "I kid you not." (4) · "This gas station was big." (5)
- `qKP5dQVvCfA`: "$850." (1) · "This is $60,000." (4)
- `Mq_UntOdr0U`: "Yikes!" (1)
- `u0SlTUkF8bs`: "Then more." (2) · "The Christmas truce was over." (5)
- More short examples: `5hmhXdPHfW8` "He couldn't believe it." (4); `GwgYkoaKcGI` "Slowly, the leather softens." (4); `7vwjyVLcAU8` "Why?" (1); `KpB_yOJcsmg` "It's also heavily guarded." (4); `5Ep5tfzJpIg` "You see this tiny asterisk?" (5); `Wan3zZ2efH0` "He's walking with a woman." (5); `t0ezeZ4Iag4` "It's Mr. Blobby." (3); `28tsWUtJP7U` "This gas station was big." (5).

Longer verbless fragments (e.g. "Including your bill." in our script) are rare in Zack: the short sentences above are almost all full clauses with a subject and verb; the true one-word fragments are "Yikes!" (`Mq_UntOdr0U`) and "Why?" (`7vwjyVLcAU8`), plus the noun answer "$850." (`qKP5dQVvCfA`) and the two-word ellipsis "Then more." (`u0SlTUkF8bs`). **[interpretation]** Fragments work as *single* stingers after a full sentence; Film 003 has four ≤5-word sentences plus "Including your bill." and "Still there." — not fatal in themselves, but the surrounding short sentences make the script feel like bullet points rather than speech.

### 4.3 Contractions

- Zack 55 narrated, one published 46-form contraction list in `s1_round1_fixes.py` (`i'm|i've|i'll|i'd|you're|you've|you'll|you'd|he's|she's|it's|that's|there's|what's|who's|where's|here's|let's|we're|we've|we'll|we'd|they're|they've|they'll|they'd|isn't|aren't|wasn't|weren't|don't|doesn't|didn't|won't|wouldn't|can't|couldn't|shouldn't|hasn't|haven't|hadn't|ain't|gonna|wanna|kinda|sorta`; a common contraction list, not exhaustive, and excludes possessives): **79 contractions** in 5,821 words = **1.36 per 100 words**; 35/55 videos have ≥1; per-video median 1; 20/55 have none. Era: 2022 **2.11**/100w, 2023–25 **0.83**/100w, 2026 **1.11**/100w (39/1847, 12/1451, 28/2523). (A broader pattern that also counts `he'll`, `she'll`, `it'll`, `he'd`, `she'd`, `it'd` gives 82/1.41, 36/55; the 46-form list is used consistently from the round-1 revision on. Round-2 audit R2-A13: list coverage is not "all standard contractions".)
- Film 003: 3 contractions in 185 words = 1.62/100w (`isn't`, `it's`, `you're`; "PJM's" and "America's" are possessives and not counted).
- Slang contractions (`gonna`, `kinda`, `sorta`, `wanna`) are almost absent: 1 occurrence in 55 videos (`GwgYkoaKcGI` "they probably aren't gonna let you keep it"). 

**[interpretation]** Film 003 is not under-contracted relative to Zack. Zack's speech-like feel comes from clause order and vocabulary far more than from "isn't/it's". Do not fix the script by sprinkling contractions.

### 4.4 Person and tense

**Table 8 — pronoun / address counts, 55 narrated Zack clips [measured]**

| Token class | Total | Per 100 words | Videos with ≥1 | Per-video median |
|---|---:|---:|---:|---:|
| you / your | 117 | 2.01 | 29/55 (52.7%) | 1.0 |
| they / their / them | 105 | 1.80 | 35/55 (63.6%) | 2.0 |
| I / me / my | 9 | 0.15 | 9/55 (16.4%) | 0.0 |
| we / our / us | 6 | 0.10 | 3/55 (5.5%) | 0.0 |
| if | 26 | 0.45 | 20/55 | 0.0 |
| when | 34 | 0.58 | 23/55 | 0.0 |
| negations (not/never/no/nothing…) | 23 | 0.40 | 20/55 | 0.0 |
| question marks | 12 | 0.21 | 8/55 | 0.0 |
| "imagine" | 3 | 0.05 | 3/55 | 0.0 |
| "here is/here's" | 1 | 0.02 | 1/55 | 0.0 |

- **26/55 videos (47%) never say "you" or "your" at all.** They are still tête-à-tête: the second person is carried by the imperative or by direct address in the hook ("Imagine…", "Have you ever…") or they are third-person stories. "You" is not a mandatory ingredient. In the 2026 era, "you/your" appears 41 times in 2,523 words (1.63/100w) in 10/24 videos.
- **First-person is an aside, never the narration.** All 9 first-person tokens in 9 videos: `28tsWUtJP7U` "I kid you not."; `1t4493BFQNs` "I have to say…"; `7vwjyVLcAU8` "If I'm hiring 150 or 200 employees…" (hypothetical quote); `jTbeIL5W-1M` "I think it'd be really cool…"; `t0ezeZ4Iag4` "in my opinion…"; `MMaQpXnMaDk` "I don't usually believe…"; `5Ep5tfzJpIg` "So let me try to clear it up."; `mCQOfy300tw` "I mean, when you push a normal pencil…"; `bxVmMexAjII` "I'm calling." (dialogue). No video is narrated in first person; no video has a narrator character.
- **Tense:** present tense for mechanism/why clips ("The hawk lands…", "Your heart generates…", "If you fire…"); past tense for historical or story clips (`7bpMjT0V3Y0`, `EKbsfF8uo54`, `hBiMvvdaE8I`, `GNCFMontiCA`, `u0SlTUkF8bs`, `bxVmMexAjII`, `ltCg_3LlvkU`, `8H_kI3jisUc`, `5hmhXdPHfW8`). `would` is used for repeated past behaviour ("She would suddenly scream…" `ghxXzW2A1E8`; "He would chop…" `zHEC3ojOCA0`; "It would line up…" `aqI-PuWGJi0`). Film 003 is uniformly present-tense declarative.
- **Film 003:** you/your 6 (3.24/100w); they/their 4 (2.16/100w); I/we 0; if 0; when 0. The raw you/your rate is higher than Zack's, but the distribution is the problem: **0 "you/your" in L6–L9 (69 words) and only 1 in the six-sentence block s10–s15 (85 words)**; four of the six you/your hits are in the first four lines. It is bookended "you", not carried "you".

### 4.5 Concrete vs abstract diction, and how technical terms are introduced

There is no clean automatic concreteness score in the data, so this section mixes measured proxies with labelled interpretation.

- **Measured proxies [measured].** Zack's 55 narrated clips contain **0** formal connectives (*however, therefore, moreover, furthermore, additionally, consequently, nevertheless, thus, hence*) in 5,821 words; **0** semicolons or colons in 381 sentences; **11** hedge tokens ("probably/might/estimates/…") in 8 videos, mostly plain "probably/might" in conditionals (e.g. `GwgYkoaKcGI` "they probably aren't gonna let you keep it"); **12** tokens of "called / known as / translates to" in 9/55 videos (15/11 if "named" is included). Film 003 has 1 colon in 185 words (`L8`) and 1 hedge/attribution stack (`L9` "independent monitor estimates").
- **Concrete subjects [interpretation, grounded in the transcripts].** Reading the 55 first sentences and 381 sentences, the subjects are things you can picture: a hawk, a cheetah and a lioness, an arrow, a swordfish, a tank, an 800-pound boulder, a mummy, a popcorn machine, a teacher, a cop, a site manager, a horse named Christmas Day, an Amazon box, a giant pencil, Santa, a tooth, a wallet, a boy's cheek. Institutions appear mostly as objects of an action ("the company opened…", "the teacher gave her the test…"), not as the subject doing the explaining.
- **Abstract/institutional subjects in Zack are rare and short-lived [interpretation].** Examples: "The Titanic is disappearing at an alarming rate." (`dEkugqcKW50`, 8 words — an object + verb, not a process); "The company opened their first store outside of Texas in Alabama." (`IrmAqCMEPbA`); "It would line up with the very top of the Empire State Building…" (`aqI-PuWGJi0`). When a process must be named, it is attached to a visible actor: "The popcorn machine ignited the gas leaking from a rusty tank…" (`7bpMjT0V3Y0`), "The mummy was loaded in as it scanned its neck…" (`HPz6XuudIVo`).
- **Technical terms are named in the same breath, by what they do** [interpretation on measured counts]. "called / known as / translates to" occurs **12 times in 9/55 videos** (the 15×/11 figure earlier included "named": "a guy named Beaver" `28tsWUtJP7U`, "a horse named Santa Claus / Christmas Day" `5hmhXdPHfW8`), but most of the 12 are proper names inside a scene ("a salvage company called RMS Inc.", "a TV show called Noel's House Party", "a theme park called Dunblobbin"). The genuine term-introductions are a handful and all use plain glosses:
  - `5jx8XwEGAGU`: "You see, our brains produce a **neurotransmitter called adenosine that signals fatigue**." — term + category + function.
  - `a7_aQ8KqbVQ`: "You see, these punctures are **called bleed holes**." — deictic "these punctures" first, name second.
  - `DCfIq_FtpbE`: "This would release incredibly small **particles called electrons**." — size adjective + category + name.
  - `ExVUZoMcpqM`: "Instead, you should look for a **maintenance alcove, a cutout in the tunnel walls**." — appositive gloss, no "called".
  - `KpB_yOJcsmg`: "This mysterious island was actually another Disney Park **called Discovery Island**." — name inside a claim.
  - The one term left unexplained is a joke (`ku7gilLtrM8` "GLP ones" = GLP-1s), where the audience is expected to know the injections from the pant-leg payoff.
- **Film 003's term load** [measured count of terms, interpretation of difficulty]: `PJM` is named but not expanded or described in function beyond "America's largest grid"; then, in five lines: **reserve power**, **megawatt-day**, **auction**, **cleared at the cap**, **independent monitor**, **capacity costs**, **grid upgrades**, **earlier auctions**. None is glossed. This is the core of the policy-brief feel.

### 4.6 Numbers in speech (summary)

See §3.4 for counts. Stylistic summary: one number per sentence; a unit the ear can hold ("calories", "feet", "days", "dollars"); an approximator where the number is not exact; and, where possible, an image conversion ("enough to fill the Statue of Liberty ten times", "enough to cook a full batch of pizza rolls in an air fryer"). Film 003 does the opposite: exact figures with two-decimal precision ("three hundred and thirty-seven dollars, eighty-three cents"), a compound unit ("a megawatt-day"), a date clause ("for the year starting June twenty twenty-four"), and no image. Its 7 number expressions sit in four consecutive sentences (s11–s14), two per sentence in s12–s14; Zack's 60 merged number-bearing sentences carry one number 51 times (raw unmerged: 61 sentences, 53 times).

### 4.7 One idea per sentence, carry-over, clause texture

- **Clause texture (ASR punctuation; indicative):** Zack 55: median 1 comma per sentence, mean 0.98; 36% of sentences have no comma; 93 sentences have ≥2 commas; 0 semicolons/colons. 2026 is richer: median 1 comma, mean 1.26, 24% zero-comma. Mean connectives per sentence (`and/but/so/because/which/that/while/when/until/if/then/meaning`) = 1.15 (2026: 1.50). Film 003: median 0 commas, mean 0.30, 75% zero-comma, 1 colon, mean connectives 0.45.
- **[interpretation]** This is the paradox of the two styles. Zack's sentences are longer and more clause-rich, but each adds one new fact to a chain and carries the old subject forward by pronoun (`It`, `He`, `She`, `They`, `This`) or a turn word. Film 003's sentences are shorter, but many are **noun stacks with no actor**: "PJM's independent monitor estimates data centers added twenty-nine billion dollars to capacity costs across four earlier auctions." One sentence, three abstractions, two facts, no picture. "One idea per sentence" is about *ideas*, not word count.
- **Carry-over is measurable in the turn rate:** 37.7% of 2026 sentences start with a core connective that explicitly links to the sentence before; ≈25–29/55 final sentences echo a content word from sentence 1 (29/55 under this study's rule); 20/55 repeat an exact 3-gram. Film 003's only carry-over in the middle block is the pronoun "It" (s7, s8, s11) and "This week/This month" — signposts, not links.

### 4.8 Repeated / callback phrases

- Within-video callbacks are common (§3.5): ≈25–29/55 final sentences echo sentence 1 (29/55 under this study's rule); 20/55 repeat an exact 3-gram. Function: the opening condition becomes the closing consequence (`GwgYkoaKcGI` "If you catch a ball…" → "So if you catch this ball…"; `a7_aQ8KqbVQ` "tiny holes" → "without these tiny holes"; `5Ep5tfzJpIg` "99.9%" → "99%"; `hBiMvvdaE8I` boulder; `U1v32XT2zWg` heart/blood; `ltCg_3LlvkU` tank; `mCQOfy300tw` pencil; `Wan3zZ2efH0` wallet; `EKbsfF8uo54` sailors; `CHhpBoFGRx4` tooth).
- Repeated spoken crutches: "You see," (comma form in 7/55 videos; 8/55 including the question "You see this tiny asterisk?", 5 of the 8 in 2026), "Well," sentence-initial (5/55: `77gFoiRxHto`, `a7_aQ8KqbVQ`, `5Ep5tfzJpIg`, `5jx8XwEGAGU`, `tZMSO9Im3f0`), "Now" sentence-initial (8/55), "I kid you not" (`28tsWUtJP7U`), "believe it or not" (`5Ep5tfzJpIg`, `MMaQpXnMaDk`), "strangely enough" (`Mq_UntOdr0U`), "the strangest part was" (`bxVmMexAjII`). These are talk markers, not filler: each replaces a written connective ("however/notably/interestingly").
- Film 003 callbacks: "part of why" (L1) → "part of it now" (L11); "your bill" (L1, L3, L5, L10, L11); "Still there." (L10) answers "The costs already in your bill?". These are good and should be kept in any rewrite.

### 4.9 Rhetorical questions inside the body

- Question marks: **12 in 8/55 videos** (0.21 per 100 words). 4 are first-sentence questions (3 "Have you ever…" + `5Ep5tfzJpIg`). **8 body questions (sentence ≥2) in 6/55 videos (10.9%)**: `7vwjyVLcAU8` "Why?" and "Why did you pick this up?"; `JEUlSDAXlXU` "What do you think?" and "Was RMS out of line for this, or is this type of preservation worth it?"; `77gFoiRxHto` "Like, where did those doves come from?" (sentence 2); `tZMSO9Im3f0` "But have you ever wondered what a brain freeze actually is?"; `5Ep5tfzJpIg` "You see this tiny asterisk?"; `zHEC3ojOCA0` "If people already thought his characters were scary, why not make them terrifying on purpose?"
- In the recent format body questions are very rare: 1 of 24 in 2026 (`zHEC3ojOCA0`), 2 of 16 in 2023–25 (`tZMSO9Im3f0`, `5Ep5tfzJpIg`), 3 of 15 in 2022 (5 questions, including the two closing audience questions in `JEUlSDAXlXU`). The dominant tool is the **statement**, with "You see" or "But" doing the work a rhetorical question does in a written explainer. Film 003 has 2 body questions in 20 sentences ("So why does your bill go up?" s5; "The costs already in your bill?" s16), both functioning as real questions answered on the next line. That is within range and one of the better features of the script.

### 4.10 Quote bank — 20 verbatim quotes (ASR; all verified substrings)

| # | ID | Views | Quote (ASR) | What it shows |
|---:|---|---:|---|---|
| 1 | `KloG4RLSVkY` | 36.80 M | "An arrow lodged six inches into the boy's cheek." | 9-word statement opener: object + verb + number + body; resolves in 3.64 s |
| 2 | `hBiMvvdaE8I` | 37.80 M | "An 800-pound boulder fell on a man's forearm while exploring a canyon in Utah." | Statement opener carrying weight, body and place in 15 words |
| 3 | `28tsWUtJP7U` | 12.14 M | "I kid you not." | 4-word narrator aside; the only voice colour in the clip |
| 4 | `ltCg_3LlvkU` | 9.42 M | "He cut open a giant tank, dumped her body inside, and welded it shut." | Three concrete verbs, one escalating action, 14 words |
| 5 | `nPMfBDL6FN8` | 2.52 M | "The cheetah moved toward a baby antelope, but then a lioness stepped between them and chased the predator away." | Turn inside sentence 1 ("but then"); whole story in one sentence |
| 6 | `aMG9oMNiRXg` | 3.70 M | "But the swordfish had died, so the crew ate it for dinner." | The final turn + plain consequence; no moral |
| 7 | `2n5x7gSqNYE` | 0.82 M | "simply giving a reason can make the request feel justified, even when it doesn't make any sense." | Explanation in plain words; "even when" stinger |
| 8 | `5Ep5tfzJpIg` | 33.15 M | "Imagine you had a hundred germs on your hand." | The only "Imagine" inside the body: turns 99.9% into a countable scene |
| 9 | `a7_aQ8KqbVQ` | 27.89 M | "You see, these punctures are called bleed holes." | Deictic first, term second, after a spoken "You see" |
| 10 | `5jx8XwEGAGU` | 5.14 M | "You see, our brains produce a neurotransmitter called adenosine that signals fatigue." | One technical term, defined by function in the same sentence |
| 11 | `DCfIq_FtpbE` | 13.86 M | "which is enough energy to cook a full batch of pizza rolls in an air fryer." | Number converted into a kitchen image |
| 12 | `ku7gilLtrM8` | 9.01 M | "But multiply that by all the houses he visits, and that's 280 billion calories." | Arithmetic spoken aloud; "But" as escalation |
| 13 | `l6wc3_g3phc` | 9.80 M | "But don't light one up, unless you've got thousands of dollars to burn." | Second-person consequence, dry joke, ends the clip |
| 14 | `GwgYkoaKcGI` | 12.16 M | "So if you catch this ball during a game, they probably aren't gonna let you keep it." | Final sentence reuses the opening condition ("if you catch") |
| 15 | `bxVmMexAjII` | 4.03 M | "And the strangest part was, they had been living only a few streets apart." | Quiet twist as its own sentence |
| 16 | `8H_kI3jisUc` | 8.10 M | "So anyone who got an A had cheated, which meant she was the only one who truly passed." | Fable logic in one causal chain; "So … which meant …" |
| 17 | `aqI-PuWGJi0` | 2.39 M | "But when they actually tried this, strong winds made it too unruly." | "But when they actually tried" — the test-and-failure turn |
| 18 | `5hmhXdPHfW8` | 2.08 M | "So he put $25 on Christmas Day and the horse won, meaning a 60-year-old note had just made him over $200." | Money in, money out; "meaning" as the closing hinge |
| 19 | `ExVUZoMcpqM` | 46.70 M | "Instead, you should look for a maintenance alcove, a cutout in the tunnel walls." | Appositive gloss in plain words; second-person instruction |
| 20 | `mCQOfy300tw` | 5.85 M | "meaning the tip wouldn't move until nearly a year later." | A number turned into a felt wait; "meaning" close |

---

## 5. Why it sounds like talk, not like a policy brief — 10 diagnostic rules

Each rule: the measured pattern behind it, a bad line (ours unless marked), and a good line (reference ID or a rewrite). All good quotes are ASR.

| # | Rule | Evidence | Written / policy-brief voice (bad) | Spoken voice (good) |
|---:|---|---|---|---|
| 1 | **Open on a thing doing something.** Subject = a person, animal or object; verb = what it did; not a category, not "there are". | 37/55 narrated statement/action openers (+1 untranscribed, unknown); 24 of the 37 are third-person agent/event (14 named agent/object + 10 pronoun); 0 openings of the "In recent years / Did you know" type; 54/55 start speaking at 0.00 s. | (generic) "AI data center demand has grown rapidly in recent years." / ours L6 "America's largest grid is called PJM." | `KloG4RLSVkY` "An arrow lodged six inches into the boy's cheek." · `HPz6XuudIVo` "The mummy was loaded in as it scanned its neck…" |
| 2 | **Put a person or object in the subject slot of every fact.** Institutions may be named, but let someone do something. | Subjects across the 55: teacher, cop, store owner, site manager, crew, elves, lioness, workers, family; abstract process subjects are rare and usually short. | ours L9 "PJM's independent monitor estimates data centers added twenty-nine billion dollars to capacity costs across four earlier auctions." | `ubVMxzXaCcY` "And many people believed it, until a reporter later found the peak was hollow inside…" · `7bpMjT0V3Y0` "The popcorn machine ignited the gas leaking from a rusty tank…" |
| 3 | **Carry the last subject forward; add one fact.** Use It/He/She/They/This or a turn word at the front. | 41/55 videos use ≥1 core turn; 37.7% of 2026 sentences start on one; longest turn-free run in 2026 is median 2 sentences; ≈25–29/55 final sentences echo sentence 1 (29/55 under our rule). | ours s7–s18: 12 sentences with no turn word and no new actor (except "a new law"), 123 words. | `8H_kI3jisUc`: "The teacher gave her the test…" → "But when she got home…" → "When she finally turned to the end, a sheet fell out." → "So anyone who got an A…" |
| 4 | **Do the logic out loud with But / So / Then / Now / You see / Well / Because.** No *however, therefore, additionally*; no "It… It… It…" chain if a turn will do. | 0 formal connectives in 5,821 Zack words; 90 core turns in 41/55; "You see" 8/55 (7 comma-form, 5 of 8 in 2026); "But" any-position in 69% of clips; 37.7% of 2026 sentences start on a core turn. | ours: "It pays power plants to sit ready, and builds bigger lines. It spreads that cost across the grid. America's largest grid is called PJM. It covers thirteen states and Washington D.C." | `Wan3zZ2efH0`: "So you search the names online, and discover that every one of them was murdered." → "But then you find another ID." → "So you…"; `zHEC3ojOCA0` "But then he had an idea." |
| 5 | **One number per sentence, with a unit the ear can hold, and convert it into something visible.** Approximate when it is approximate. | 60 merged number-bearing sentences (raw unmerged: 61), 51 with exactly one digit number (raw: 53); 67 approximators in 36/55; "enough to" conversions in `U1v32XT2zWg`, `DCfIq_FtpbE`, `ku7gilLtrM8`. | ours L7 "…twenty-nine dollars a megawatt-day for the year starting June twenty twenty-four." · L8 "…three hundred and thirty-seven dollars, eighty-three cents." | `DCfIq_FtpbE` "…you can generate 1,200 watts, which is enough energy to cook a full batch of pizza rolls in an air fryer." · `ku7gilLtrM8` "…it's about 350 calories." |
| 6 | **Name a technical term in the same breath and say what it does — or cut it.** One term at a time. | "called/known as/translates to" **12× in 9/55** videos (15×/11 if "named" is included); glosses in `5jx8XwEGAGU`, `a7_aQ8KqbVQ`, `DCfIq_FtpbE`, `ExVUZoMcpqM`. | ours L7–L10: PJM (unexpanded), reserve power, megawatt-day, auction, cleared at the cap, independent monitor, capacity costs, grid upgrades — 8 terms, 0 glosses. | `a7_aQ8KqbVQ` "You see, these punctures are called bleed holes." · `ExVUZoMcpqM` "a maintenance alcove, a cutout in the tunnel walls." |
| 7 | **Write sentences you can say in one breath, and vary their length; let the last one be the longest.** Not a string of equal short slogans. | Zack 55: mean 15.7, SD 7.5, p10 8, p90 24; 22.6% ≤10 words, 21.3% >20; final sentence median 19 words at 81% runtime. Ours: mean 9.25, SD 5.1, 65% ≤10, final sentence 7 words. | ours: "It pays power plants to sit ready, and builds bigger lines. It spreads that cost across the grid. Including your bill." (11, 7, 3 words) | `aMG9oMNiRXg`: 20-word opener … 12-word last sentence "But the swordfish had died, so the crew ate it for dinner." · `IqXzCiuX2ck`: 31-word opener … 12-word close. |
| 8 | **Use conditionals (If/When) to make a fact a consequence for the viewer.** | If+When = 60 tokens in 35/55 videos (1.03 per 100 words); If/When is 9/55 narrated openers (16.4%; +1 unknown) and 9/40 = 22.5% of 2023–26 narrated openers; 2026 median opening sentence 16 words. | ours: 0 "if", 0 "when" in 185 words; every line is a flat assertion. | `GwgYkoaKcGI` "If you catch a ball at an NBA game, you might think you just got a souvenir, but staff workers will probably walk over and ask for it back." · `l6wc3_g3phc` "If you go into an airplane bathroom, you might notice there's an ashtray for smoking…" |
| 9 | **Address the listener where it matters, but do not fake it with "you" at the top and bottom only.** | 29/55 videos use you/your, 26/55 use none at all; mean 2.01/100w; you can be absent and still be talk if the actors are concrete. | ours: you/your 0 in 69 words (L6–L9), 1 in the 85-word block s10–s15; 4 in L1–L5. | `ExVUZoMcpqM` (no "you" in many sentences, but every step is addressed to "you": "Instead, you should look for…") · `5Ep5tfzJpIg` "Imagine you had a hundred germs on your hand." |
| 10 | **End on the consequence or the twist; no summary, no ask, no moral.** Let the last sentence be a longer one and stop. | 0/55 subscribe/like/comment asks; 1/55 question ending (2022 only); 17/55 final sentences open on a core turn word (27/55 including And/Until); 14/55 end on a number; tail median 0.56 s. | (generic) "In the end, it's up to all of us to stay informed." / ours final: "And you're paying for it every month." (7 words; fine, but flat after a 6-word "But it's part of it now.") | `aMG9oMNiRXg` "But the swordfish had died, so the crew ate it for dinner." · `l6wc3_g3phc` "But don't light one up, unless you've got thousands of dollars to burn." · `bxVmMexAjII` "And the strangest part was, they had been living only a few streets apart." |

**Quick diagnostic for a draft (30-second pass)**

1. Read sentence 1. Can you see a thing/person doing something, or is it a label? (Rule 1)
2. Read sentences 2–4 aloud. Is there an audible *But / So / Then / Now / You see / Well / Because* within them? (Rules 3–4)
3. Circle every number. Is each one alone in its sentence, with a unit and something visible to compare it to? (Rule 5)
4. Underline every term a 10-year-old would not know. Is each one explained in the same breath? (Rule 6)
5. Count the longest run of sentences with no turn word and no concrete actor. If it is >3 in 2026-style, rewrite. (Zack 2026 median 2; ours 12.)
6. Look at the last sentence. Is it one of the longer sentences in the script, and does it pay off the first? If not, rewrite the ending, do not add a summary. (Rules 7, 10)

---

## 6. Film 003 audit: what is written-voice, and which rules it broke

Source script: `C:\Users\Narwal\Desktop\projects\remotion\power-bill\script.json` (v1, 11 lines, 20 sentences, 185 words by this study's tokenization; `power-bill.md` says 179 words, from a different count). Measures: `data/ours/script_ours.json`, `data/ours/voice_ours.json`, measurement script `s1_extra3.py`; L1 pause measured from `power-bill/public/voice/L1.wav`.

### 6.1 Headline comparison

| Metric | Zack 55 narrated | Zack 2026 (n=24) | Film 003 |
|---|---:|---:|---:|
| Words / sentences | 5,821 / 371 | 2,523 / 151 | 185 / 20 |
| Sentences (per clip / whole script) | median 6.0 | — | 20 (narrated in 64.5 s; 85.6 s film) |
| Mean / median sentence (words) | 15.69 / 15.0 | 16.71 / 16.0 | 9.25 / 7.0 |
| Sentence SD | 7.50 | 6.97 | 5.07 |
| ≤10-word sentences | 22.6% | 14.6% | 65% |
| >20-word sentences | 21.3% | 26.5% | 0% |
| Contractions per 100 words (published regex) | 1.36 | 1.11 | 1.62 |
| you/your per 100 words | 2.01 | 1.63 | 3.24 (but 0 in the 69-word L6–L9 block) |
| they/their per 100 words | 1.80 | 1.90 | 2.16 |
| Digit numbers | 70 tokens, 1.20/100w; in 31/55 videos | 48 digit characters (1.90/100w); in 9/24 videos | none (numbers written as words for TTS); 7 number-word expressions in 4 sentences |
| Number expressions | 70 digit tokens + 26 number words (excl. "one"), spread across the clip | — | 7, all in s11–s14 (4 consecutive sentences) |
| if + when per 100 words | 1.03 (35/55 videos) | — | 0 |
| Core turns (sentence-initial) | 90 in 41/55; first at 9.58 s (24.8%) | 23/24 videos, 2.38/clip; 37.7% of sentences | 3 (s5 So, s6 Because, s19 But) + s20 And; 15% of sentences |
| Longest turn-free run | 2026 median 2 sentences (p90 4.7) | — | **12 sentences (s7–s18, 123 words, 66.5%)** |
| Final sentence starts | 80.8% of runtime | — | final line L11 starts at 90.1% of speech (58.08 / 64.48 s); final sentence only 7 words |
| Subscribe CTA | 0/55 | 0/24 | 0 (good) |
| First sentence resolves | 5.70 s (14.9%) | 6.39 s (18.4%) | 1.81 s (2.1% of 85.6 s; measured from L1.wav) |

### 6.2 Line-by-line audit (every line, every sentence)

Verdicts are [interpretation]; word counts, numbers and positions are [measured].

| Line | Text (script.json) | Verdict | Why |
|---|---|---|---|
| **L1** | "Your power bill is going up. AI is part of why." | **Talk** (minor ad-copy tic) | Opens on a concrete object + "you"; the 6-word first sentence resolves in 1.81 s (measured from L1.wav), then a 5-word second sentence. "AI is part of why." is a clipped nominal ellipsis (a talker would say "AI is part of the reason" or "AI is part of it"); the callback "part of it now" in L11 makes it work. Keep. |
| **L2** | "AI runs in data centers, and data centers use an enormous amount of power." | **Borderline → inclusive written-voice (s3); not in core** | The chain "AI runs in data centers, and data centers…" is good speech (repetition carry-over). But "an enormous amount of power" is an empty intensifier — no picture, no number, no comparison; a 10-year-old learns nothing from it. It fails the spirit of Rule 5/Rule 2, but it is not a policy-brief nominal stack, so it is counted only in the inclusive total. |
| **L3** | "They pay for their power. So why does your bill go up?" | **Talk** | Pronoun carry-over ("They" = data centers), 5-word sentence, then the one real question in the listener's voice; "So" is a core turn at s5 (≈15% of speech). Best line in the script. |
| **L4** | "Because the grid has to be ready for them all the time." | **Talk** (mild abstraction: "the grid") | "Because" answers the question like a person, not a report; "has to be ready … all the time" is plain and concrete enough; the abstraction "the grid" is unpacked in L5. Keep. |
| **L5** | "It pays power plants to sit ready, and builds bigger lines. It spreads that cost across the grid. Including your bill." | **Mixed: s7 talk; s8 borderline (inclusive count only); s9 talk** | s7 is good talk (power plants, sit ready, bigger lines — visible nouns and verbs). s8 is economics-brief: "It spreads that cost across the grid" — ambiguous "It" (PJM? the grid? the auction?), nominal "that cost", no person, no "you" until s9. It is counted as written-voice only in the inclusive total, not in the core block. s9 ("Including your bill.") is an excellent stinger. Rewrite s8 only. Rules 2, 4. |
| **L6** | "America's largest grid is called PJM. It covers thirteen states and Washington D.C." | **Written-voice (core: s10–s11)** | Encyclopaedia/atlas register: "is called PJM" names the thing but does not say what it is or does; "It covers thirteen states and Washington D.C." is a listy fact with a signage verb ("covers"). No "you", no turn, no action. First two sentences of the six-sentence core written block. Rules 1, 2, 3. |
| **L7** | "In PJM, reserve power cost twenty-nine dollars a megawatt-day for the year starting June twenty twenty-four." | **Written-voice (core: s12) — worst offender** | 19-word single sentence; 2 numeric expressions and a compound unit ("megawatt-day"); undefined "reserve power"; contract boilerplate date clause ("for the year starting June twenty twenty-four"); tense "cost" reads like a table; nobody does anything; no "you". Cannot be said in one breath without stumbling. Rules 1, 5, 6, 7. |
| **L8** | "This week, the latest auction cleared at the cap: three hundred and thirty-seven dollars, eighty-three cents." | **Written-voice (core: s13) — wire copy** | News timestamp ("This week"; ages, requiring a re-record after December), colon (0 in 381 Zack sentences), jargon "cleared at the cap", "auction" as the subject, exact cents with no yardstick, no "you". Rules 2, 5, 6. |
| **L9** | "PJM's independent monitor estimates data centers added twenty-nine billion dollars to capacity costs across four earlier auctions." | **Written-voice (core: s14) — densest** | 18 words, 0 "you", 3 stacked nominal abstractions ("independent monitor", "capacity costs", "earlier auctions"), hedged attribution ("estimates"), fiscal-year-style giant number with no comparison, "PJM's" possessive stack. Reads like a sentence from a regulatory filing. Rules 2, 3, 5, 6. |
| **L10** | "This month, a new law says new data centers must pay for their own grid upgrades. The costs already in your bill? Still there." | **Mixed: s15 core written-voice; s16–s17 talk** | s15 is a news lead: "This month" (ages), "a new law says" (institution as subject), "new … new" repetition, "grid upgrades" jargon. s16–s17 are the best two sentences in the script: a real question in the listener's words, answered with a two-word fragment. Rewrite s15 only; keep s16–s17. Rules 1, 2, 6. |
| **L11** | "AI isn't the only reason your bill is rising. But it's part of it now. And you're paying for it every month." | **Talk** (mild framing hedge) | "isn't the only reason … But it's part of it now" is honest and plain; "And you're paying for it every month." is a clean consequence landing on "you", 7 words, with "And" as the final turn. Minor tic: "the only reason" is a concession frame; could be tighter but this is a good ending. Keep. |

**Core written-voice sentences (s10–s15):** s10–s11 (L6), s12 (L7), s13 (L8), s14 (L9), s15 (L10 first sentence) = **6 of 20 sentences (30%), 85 of 185 words (45.9%)**.
**Core written-voice lines:** **L6, L7, L8, L9** (fully written-voice, 4 of 11) and **L10** (first sentence only).
**Borderline sentences (inclusive count only):** s3 (L2), s8 (L5).
**Inclusive written-voice total (+ borderline s3, s8):** 8 of 20 sentences (40%), 106 of 185 words (57.3%); lines L2, L5, L6, L7, L8, L9, L10 (7 of 11).
**Talk lines:** L1, L3, L4, L11.

### 6.3 The six-sentence core written block, measured

s10–s15 = **L6 + L7 + L8 + L9 + first sentence of L10**, six consecutive sentences (the core written-voice block; the two borderline sentences s3 and s8 are outside it):

- **85 words = 45.9%** of the 185-word script.
- **0** "you/your" (the next "your" is s16, "The costs already in your bill?").
- **0** sentence-initial core turns (the previous is s6 "Because…"; the next is s19 "But…"). The surrounding gap s7–s18 is **12 sentences / 123 words = 66.5%** without a core turn, against a 2026 reference median longest gap of 2 sentences (p90 4.7; max 8).
- **0** contractions, **1** colon (s13), **7** number expressions in four consecutive sentences (s11 "thirteen"; s12 "twenty-nine", "twenty twenty-four"; s13 "three hundred and thirty-seven", "eighty-three"; s14 "twenty-nine billion", "four").
- **8** undefined terms: PJM (unexpanded), reserve power, megawatt-day, auction, cleared at the cap, independent monitor, capacity costs, grid upgrades.
- **0** named human actors. Subjects in the block: "America's largest grid", "It", "reserve power", "the latest auction", "PJM's independent monitor", "a new law".

This is the passage that makes the script sound like a policy brief. Everything before s10 (L1–L5) and after s15 (s16–s20) is largely spoken-voice. **[interpretation on measured counts]**

### 6.4 Rules violated, exactly

1. **Rule 1 (thing doing something):** s10 "America's largest grid is called PJM."; s12 "In PJM, reserve power cost…"; s13 "the latest auction cleared…" — subjects are labels or processes, not actors doing visible things.
2. **Rule 2 (person/object subject):** s14 "PJM's independent monitor estimates…" (institution as actor); s15 "a new law says…" (institution as actor); plus borderline s8 "It spreads that cost…" (agentless "It", inclusive count only). No human actor in s10–s15 (or s8).
3. **Rule 3 (carry the subject, add one fact):** the middle block has no turn word and shifts topic every sentence (grid → PJM → states → reserve price → auction → monitor estimate → law). 12-sentence turn-free run overall.
4. **Rule 4 (audible logic):** 0 core turns between s6 and s19; 3 in the whole script (1.6/100w, numerically similar to Zack's 1.55/100w, but clustered at s5, s6, s19 instead of distributed — Zack's 2026 turns sit at p10 14.5% to p90 81.4% of runtime).
5. **Rule 5 (one number, unit, image):** s12 has 2 numeric expressions + compound unit + no image; s13 has 2 + cents + no image; s14 has 2 + no image; s11's "thirteen" has no picture. 7 of the script's 7 numeric expressions are in s11–s14; none in L1–L5 and none after s14 (s15–s20 have no number).
6. **Rule 6 (define or cut terms):** 8 undefined terms in s10–s15; only "is called PJM" is a naming construction, and it never says what PJM does or stands for.
7. **Rule 7 (sayable sentence, varied length):** L7 (19 words, 2 numbers, 1 unit, 1 date clause) and L9 (18 words, 3 abstractions) are the hardest to say in one breath. At the same time, the texture over-fragments: 8 of s1–s12 are ≤8 words (and 13 of 20 are ≤10 words); 4 of 20 sentences ≤5 words; final sentence 7 words where the reference's final sentence medians 19.
8. **Rule 8 (If/When consequence):** 0 "if", 0 "when" in the whole script; the reference uses 60 tokens across 35/55 videos. Not a mandatory rule, but its absence removes the main tool Zack uses to make an abstraction into a consequence.
9. **Rule 9 (carried "you"):** you/your only in L1 (s1), L3 (s5), L5 (s9), L10 (s16), L11 (s18, s20). The core proof block (s10–s15, 85 words) has none.
10. **Rule 10 (landing):** the ending is good (L11), so this rule is not violated; the problem is that the ending has to pay off a hook that has been buried under six lines of institutions.

---

## 7. Rewrite principles for a spoken power-bill script (Film 003 format)

These are rewrite **principles**, not a new full script. Facts and numbers stay exactly as verified in the film's claim ledger; do not invent comparisons or percentages we do not have.

### 7.1 Ten principles

1. **Keep the hook and the landing.** L1, L3, L4, L11 are already talk. The rewrite is a middle-block problem (s8, s10–s15), not a top-to-bottom rewrite. Preserve "Your power bill is going up. AI is part of why." and "…And you're paying for it every month." and the "Still there." sting.
2. **Give every fact a body in the subject slot.** Name who or what did it: PJM pays plants; the auction hit its limit; the monitor that watches PJM estimates; a new law says data centers must pay. One actor doing one thing per sentence.
3. **Say what PJM is before you use it as a place.** One sentence: "PJM is the grid operator for America's biggest power grid. It covers thirteen states and Washington D.C." (confirm "grid operator" wording against the ledger), or, more spoken: "The biggest grid in America is called PJM. It runs from the Midwest to the East Coast." (Only use "runs from…" if the ledger verifies the footprint wording; the safe version from existing facts is "It covers thirteen states and Washington D.C.") A grid is a thing that can "run", "cover", "serve" — but the listener needs the category first ("grid operator").
4. **Explain each market term in the same breath, or replace it.** "Reserve power" → "pays power plants to sit ready in case demand spikes". "Auction" → "the auction that sets the price". "Cleared at the cap" → "hit the cap — the highest price the rules allow". "Capacity costs" → "the cost of keeping enough power on call". "Grid upgrades" → "new wires and substations". If a term cannot be glossed in one clause, cut it from the voice and leave it for the description.
5. **One number per sentence, and turn it into something the listener can see or compare.** The $337.83 cap price should be short sentences with the cap explained: "On Tuesday, the latest auction hit the cap. It stopped at three hundred and thirty-seven dollars and eighty-three cents. That's the highest the rules allow." For the $29.4 billion monitor estimate (ledger C8), either get one verified comparison (e.g. per household, or against a verified total) from the research dossier, or do not stack it with "four earlier auctions" and "capacity costs" in the same breath; split it into two plain sentences: who says it, what they say, over how many auctions.
6. **Put a turn word where the argument turns.** After the PJM/price block, the listener needs a "But" or "So" that says what the number means for their bill. The L10 sting ("The costs already in your bill? Still there.") is already the payoff — arrive at it with a turn ("But the costs already in your bill? Still there." or keep the question). Between s6 ("Because…") and the price block, start L6 with a spoken frame ("Here's who pays for that." / "Now, who actually runs this?") rather than a bare label.
7. **Let the final sentence be a longer, plainer landing.** The reference's last sentence medians 19 words (vs 15 overall), starts at ~81% of runtime, and often opens with And/But/So. L11 currently ends with a 7-word sentence after a 6-word one; consider merging or lengthening the final line slightly ("And every month, a little of it lands on your bill." — only if the ledger's numbers support "a little"; otherwise keep the current line, which is already good).
8. **If/When makes a fact a consequence.** Where the mechanism is conditional, say it as a condition: "When data centers show up, the grid has to be ready for them all the time." (existing L4 idea), "If a new data center needs more power, the grid has to build for it." Only where the facts support it. Do not turn the whole script into If/When hooks; it is a mid-body tool.
9. **Keep the camera/picture contract in mind.** Every rewritten sentence must be visualisable as one concrete shot (a power plant sitting ready, a price gauge hitting a cap, a bill on a table, a signed law). If a sentence cannot be drawn, it is probably still written-voice. (This is a scripting rule even though this study does not analyse the picture.)
10. **No news timestamps in the voice.** "This week" / "This month" age the film (the project notes already require re-recording after December). Use the plain time reference inside an action ("On Tuesday, the auction hit its cap." — if the publish date is near; otherwise "This year, the auction hit its cap."), or move the date to the description. The reference rarely says "Today" (3 times in 3/55 clips, sentence-initial only twice) and uses "Now" as a story word, not a news stamp.

### 7.2 Illustrative rewrites (examples only — not a final script)

Fact content is kept from `script.json` / the claim ledger, and the ledger wording guards are respected in the example rows: C6 requires "for the year starting June 2024" (not "in 2024"); C8 requires "PJM's", "estimates", and the precision "$29.4B" → "twenty-nine point four billion dollars"; C9 keeps "a new law says new data centers must pay for their own grid upgrades". Bracketed notes flag anything that still needs ledger or claim-owner confirmation. These are here to make the principles concrete, not to replace the writer's pass.

| Line | Original (written-voice) | Illustrative spoken rewrite | What changed |
|---|---|---|---|
| **L7** | "In PJM, reserve power cost twenty-nine dollars a megawatt-day for the year starting June twenty twenty-four." | **"PJM pays power plants just to sit ready. For the year starting June 2024, that price was twenty-nine dollars a megawatt-day."** | Splits the 19-word nominal clause into actor + action ("PJM pays power plants…") and a short price sentence. "Reserve power" becomes "power plants just to sit ready". "Megawatt-day" stays (it is the real unit). The time phrase keeps the **claim-ledger C6 required wording "for the year starting June 2024"** (changing it to "in 2024", as an earlier draft of this example did, is forbidden — round-2 audit R2-A5). Sentence lengths 8 + 15 words (23 total, vs 19). Rule 1, 2, 5, 6, 7. |
| **L8** | "This week, the latest auction cleared at the cap: three hundred and thirty-seven dollars, eighty-three cents." | **"On Tuesday, the auction that sets this price hit its cap. It stopped at three hundred and thirty-seven dollars and eighty-three cents. That's the most the rules allow."** | Names what the auction does ("the auction that sets this price"), replaces "cleared at" jargon with "hit its cap" + a plain gloss ("the most the rules allow"), drops the colon (0 colons in 381 Zack sentences) and the news timestamp "This week" (use "On Tuesday" only if published in the same week; otherwise "This year"). One price, split across short sentences (11 + 13 + 6 words). Rule 2, 5, 6, 10. |
| **L9** | "PJM's independent monitor estimates data centers added twenty-nine billion dollars to capacity costs across four earlier auctions." | **"PJM's independent monitor estimates data centers added twenty-nine point four billion dollars to capacity costs. That's across four earlier auctions."** *(add a verified comparison if the dossier has one; otherwise stop here.)* | Keeps the **claim-ledger C8 attribution and precision**: "PJM's independent monitor", "estimates" (not "says"), "twenty-nine point four billion dollars" (not "twenty-nine billion"), and "across four earlier auctions". Only splits the 18-word sentence into 16 + 5 words and removes the double-possessive pile-up ("PJM's independent monitor estimates …"). "Capacity costs" remains a term and must be glossed in the next line or cut; flag for the fact ledger. Rule 2, 3, 5, 6. |
| **L10 (first sentence only)** | "This month, a new law says new data centers must pay for their own grid upgrades." | **"This month, a new law says new data centers must pay for their own grid upgrades. That means new wires and substations are on them now, not on you."** *(ledger check needed: "wires and substations" as the gloss for grid upgrades; "not on you" for new upgrades only — the script's next line still says the existing costs are in your bill; C9 also notes rule-making is not finished. Do NOT upgrade "says … must pay" to "made … pay" without claim-owner sign-off; an earlier draft of this example did and round-2 audit R2-A6 flags that wording as stronger than the ledger.)* | Keeps the C9 wording "a new law says new data centers must pay for their own grid upgrades" and adds a plain gloss + consequence instead of changing the verb ("made") or the subject ("Congress"). Sentence lengths 16 + 13 words (29 total, vs 16). Rule 1, 2, 6. |

**Order-of-operations for the actual rewrite pass**

1. Keep L1, L3, L4, L11 and the final two sentences of L10 verbatim unless the writer finds something better.
2. Rewrite s8 (L5 middle) with a concrete actor; consider "So the grid adds that cost to everyone's bill." (only if ledger supports "everyone's").
3. Rebuild L6–L10 first sentences per §7.2; keep the PJM fact, the $29 price **with the C6 wording "for the year starting June 2024"**, the $337.83 cap, the **$29.4B (C8) monitor estimate with "PJM's independent monitor estimates"**, the law fact **as "a new law says new data centers must pay for their own grid upgrades" (C9)**, and the "Still there." sting.
4. Run the §5 checklist: count turns, longest turn-free run, number per sentence, undefined terms, final sentence length.
5. Re-record only the changed lines; re-generate captions/SRT per project scripts.

---

## 8. Caveats and open gaps

### 8.1 What the data cannot tell us

- **Voice performance and delivery.** The transcripts contain no information about warmth, irony, pace changes, breath, or emphasis. `f0_median_hz`, `words_per_s`, pause counts and `emphasized_words` exist in `data/zack/*.json`, but they describe the audio track, not the writing craft; a flat read of a great script sounds flat. The "sounds like talk" claim in this document is about **syntax and structure**, not vocal performance.
- **Written vs spoken number form.** Whisper writes numbers as digits; we cannot know whether Zack's scripts say "twenty-nine" or "29", or whether punctuation (commas, colons, question marks) matches his script. All punctuation-based statistics (commas per sentence, colon count in ours vs Zack) are [measured] on ASR punctuation and therefore [indicative].
- **Causality of views.** Class-vs-views medians in §2 are descriptive only. Sample cells are 1–4 videos, the sample is stratified, and view counts are cumulative and age-confounded (2022 median 16.26 M vs 2026 narrated median 4.94 M). Nothing here says "questions get more views".
- **Production / tooling.** This study does not assert how any video was produced, and makes no claim about whether any video is AI-generated; visual/production facts belong to the visual agents and the extractor notes. Script analysis is independent of that question.
- **The old template.** The 2022 clips are a different format (talking-head/archive). They are included to measure the change and to avoid over-generalising from 2026; their turn, sentence and ending patterns should not be cloned for Film 003.

### 8.2 Sampling and ASR limits (repeat of the essentials)

- n = 56 of 4,372 (1.28%), stratified latest 18 / spread 26 / oldest 12 as given in the brief; **not a random sample**; pooled across eras and upload dates; 2023–25 mixes styles; **18 of the 25 2026 uploads are from 20–24 Dec 2026**, so the 2026 estimates are dominated by one week's batch. Wilson intervals in §1.5 show the uncertainty of each share; a single census-scale extraction (all 4,372) would change counts and could reveal formats absent here.
- One clip (`fRB508Qj3eQ`) is **untranscribed / ASR-failed** (5 hallucinated words; presenter on camera per contact sheet), not silent, and is excluded from every speech/script statistic; one clip has collapsed ASR punctuation (`KpB_yOJcsmg`); six clips have abbreviation splits (re-merged for timing). Raw `aggregate.json` (n=56, unmerged) gives a sentence-length mean 15.25 / median 14.0 over 382 sentences; this study's merged 55-clip set gives 15.69 / 15.0 over 371 sentences — a 0.44-word mean gap caused by the 10 re-merged fragments and the excluded untranscribed clip.
- ASR proper-noun errors are listed in §1.3. Quotes are ASR; exact wording of names ("Buc-ee's", "Fofão", "GLP-1s") is not verified.
- The untranscribed clip's 5-word transcript and 17.18 s "sentence 1" are artifacts; its Appendix A row is n/a and it is excluded from all totals.
- `script.json` (v1) says 179 words in `power-bill.md`; `script_ours.json` and this study count 185 tokens. The difference is tokenisation (likely number words and hyphenated compounds); use 185 for like-for-like comparison with the study's regex, and 179 when quoting the project's own note.
- **Word-count timing caveat (round-1 audit F-A2/F-A6):** assigning `sentence_word_counts` to word timings mis-times two clips whose percentage tokens are split in Whisper's word list (`5Ep5tfzJpIg`: "99.9%" = "99" + ".9" + "%"; `2n5x7gSqNYE`: counts 95 vs 97 word tokens). All timings in this revision use direct word-timing punctuation spans (`scripts/s1_round1_fixes.py`, `s1_tailcheck.py`, `s1_s1endcheck.py`), which give sentence-1 median 14.94%, final-sentence first-word start 26.24 s / 80.8%, and tail p90 0.81 s; word-count alignment gives 14.24%, 26.94 s / p10 68.2% and 0.96 s on the same clips. The audit's differing numbers in F-A2/F-A6 are those word-count-alignment values and are not used.

### 8.3 Open gaps / next measurements

1. **Human ear pass** on the 55 narrated clips: does the "spoken" feel survive in clips with zero "you" (26/55)? Does it depend on delivery pace (2.44–3.66 words/s) or on the writing? (Audio exists only on YouTube; extractor deleted raw files.)
2. **Re-transcribe with a larger model** (`medium.en` / `large-v3`) to fix proper-noun spellings, sentence punctuation and number formatting; then re-run `s1_analysis.py` (no code change needed beyond the input folder) and compare the ASR-induced differences (especially `KpB`, sentence lengths, question marks).
3. **Census-scale script features** on all 4,372 titles/transcripts (if available): confirm opener-class shares, turn rates per era, share of clips with numbers, and whether a "no-you" class is as large as 47%.
4. **A verified comparison for the $29.4B monitor estimate** (the only number in the rewritten block that currently has no yardstick). If the research dossier can supply a defensible per-household or per-bill figure, add one sentence; otherwise leave the number unadorned and put the context in the description.
5. **Screen the rewritten script** with the §5 checklist and a 5–8 person read-aloud test; measure new sentence lengths, turn spacing and the six-sentence block after rewrite. Target: no turn-free run > 4 sentences, ≤1 term per sentence with a gloss, one number per sentence, final sentence longest.
6. **Audition the existing VoxCPM2 takes by ear** (the project notes say selection was measurement-based and the score has not been auditioned) before deciding how much of the rewrite needs re-recording.

---

## Appendix A — all 56 videos (per-clip measures)

Columns: era; ID; upload date; views (M); analysed clip duration (s); ASR words; abbreviation-merged sentences; mean words per sentence (merged); opener class; end of sentence 1 (s from clip start); sentence-initial core turns (count); first core turn (type and start, s); digit-number tokens; final sentence words. Computed from `data/zack/*.json` by `scripts/s1_table.py`; timing cross-checked against direct word-timing spans in `scripts/s1_round1_fixes.py`. `fRB508Qj3eQ` is **untranscribed / ASR-failed** (not silent: a presenter is on camera per contact sheet) and is shown as n/a; it is excluded from all totals and shares (n=55 narrated).

| Era | ID | Upload | Views (M) | Dur s | Words | Sents | Avg w/s | Opener | S1 ends s | Core turns | First core turn | Digit nums | Last sent w |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---:|
| 2022 | qKP5dQVvCfA | 2022-02-10 | 22.18 | 28.1 | 64 | 8 | 8.0 | statement | 1.78 | 0 | — | 7 | 15 |
| 2022 | 28tsWUtJP7U | 2022-02-25 | 12.14 | 52.5 | 184 | 14 | 13.1 | statement | 2.88 | 1 | Now 50.0s | 6 | 10 |
| 2022 | 1t4493BFQNs | 2022-02-28 | 6.26 | 34.6 | 107 | 5 | 21.4 | statement | 4.86 | 0 | — | 2 | 37 |
| 2022 | IrmAqCMEPbA | 2022-02-28 | 12.69 | 49.5 | 181 | 10 | 18.1 | statement | 3.48 | 2 | So 13.0s | 1 | 18 |
| 2022 | 7vwjyVLcAU8 | 2022-03-01 | 15.09 | 49.6 | 173 | 10 | 17.3 | statement | 4.76 | 0 | — | 2 | 15 |
| 2022 | dEkugqcKW50 | 2022-03-03 | 51.81 | 35.8 | 111 | 8 | 13.9 | statement | 2.76 | 0 | — | 1 | 19 |
| 2022 | jTbeIL5W-1M | 2022-03-04 | 5.95 | 33.9 | 107 | 6 | 17.8 | statement | 4.26 | 1 | But 4.5s | 3 | 16 |
| 2022 | t0ezeZ4Iag4 | 2022-03-04 | 14.50 | 55.5 | 147 | 11 | 13.4 | statement | 7.88 | 1 | But 48.8s | 1 | 4 |
| 2022 | JEUlSDAXlXU | 2022-03-05 | 13.46 | 32.6 | 115 | 8 | 14.4 | statement | 7.02 | 1 | Now 7.3s | 4 | 15 |
| 2022 | MMaQpXnMaDk | 2022-03-05 | 39.75 | 36.6 | 109 | 6 | 18.2 | statement | 9.9 | 0 | — | 2 | 22 |
| 2022 | KpB_yOJcsmg | 2022-03-06 | 41.47 | 54.5 | 155 | 7 | 22.1 | statement | 17.46* | 0 | — | 2 | 15 |
| 2022 | GNCFMontiCA | 2022-03-08 | 28.38 | 52.3 | 140 | 8 | 17.5 | statement | 4.16 | 1 | So 25.3s | 1 | 23 |
| 2022 | 77gFoiRxHto | 2022-04-20 | 41.06 | 27.5 | 93 | 8 | 11.6 | have you ever | 1.98 | 1 | Well 6.8s | 0 | 10 |
| 2022 | Mq_UntOdr0U | 2022-07-09 | 16.26 | 30.3 | 83 | 7 | 11.9 | statement | 4.22 | 2 | Now 4.9s | 1 | 1 |
| 2022 | a7_aQ8KqbVQ | 2022-12-30 | 27.89 | 27.2 | 78 | 6 | 13.0 | have you ever | 3.32 | 2 | Well 3.8s | 0 | 17 |
| 2023-25 | tZMSO9Im3f0 | 2023-06-21 | 24.88 | 24.2 | 77 | 5 | 15.4 | if/when | 4.18 | 2 | But 4.5s | 0 | 17 |
| 2023-25 | 5Ep5tfzJpIg | 2023-07-05 | 33.15 | 31.2 | 83 | 8 | 10.4 | question | 4.68 | 5 | Well 4.9s | 3 | 12 |
| 2023-25 | 5jx8XwEGAGU | 2023-10-05 | 5.14 | 34.1 | 82 | 6 | 13.7 | have you ever | 3.16 | 4 | Well 3.6s | 0 | 17 |
| 2023-25 | yy5xxh0wt2U | 2024-03-24 | 105.65 | 29.0 | 70 | 4 | 17.5 | if/when | 8.58 | 0 | — | 0 | 14 |
| 2023-25 | hBiMvvdaE8I | 2024-08-05 | 37.80 | 43.7 | 110 | 8 | 13.8 | statement | 6.22 | 2 | But 14.7s | 1 | 24 |
| 2023-25 | U1v32XT2zWg | 2024-09-03 | 37.96 | 33.6 | 82 | 4 | 20.5 | you | 5.3 | 0 | — | 5 | 29 |
| 2023-25 | ExVUZoMcpqM | 2024-11-13 | 46.70 | 26.1 | 76 | 5 | 15.2 | if/when | 9.36 | 0 | — | 0 | 9 |
| 2023-25 | KloG4RLSVkY | 2024-11-21 | 36.80 | 28.4 | 74 | 5 | 14.8 | statement | 3.64 | 0 | — | 0 | 15 |
| 2023-25 | CHhpBoFGRx4 | 2024-11-28 | 8.40 | 29.0 | 77 | 6 | 12.8 | if/when | 4.94 | 2 | But 10.1s | 1 | 8 |
| 2023-25 | EKbsfF8uo54 | 2024-12-12 | 13.46 | 36.9 | 93 | 5 | 18.6 | statement | 4.72 | 0 | — | 1 | 24 |
| 2023-25 | 7bpMjT0V3Y0 | 2025-01-27 | 6.85 | 39.3 | 94 | 5 | 18.8 | statement | 7.24 | 1 | But 30.4s | 2 | 21 |
| 2023-25 | VoBm0PRL5-Y | 2025-02-24 | 6.85 | 27.4 | 63 | 5 | 12.6 | statement | 6.08 | 0 | — | 0 | 9 |
| 2023-25 | ghxXzW2A1E8 | 2025-04-05 | 15.00 | 32.2 | 90 | 5 | 18.0 | statement | 3.56 | 1 | But 14.7s | 1 | 26 |
| 2023-25 | DCfIq_FtpbE | 2025-06-30 | 13.86 | 26.9 | 74 | 4 | 18.5 | if/when | 7.38 | 1 | Then 11.6s | 2 | 32 |
| 2023-25 | KpxhAYKfZFE | 2025-07-25 | 13.71 | 27.4 | 73 | 3 | 24.3 | if/when | 10.16 | 0 | — | 1 | 23 |
| 2023-25 | u0SlTUkF8bs | 2025-12-23 | 9.88 | 126.4 | 233 | 20 | 11.7 | statement | 6.06 | 3 | But 18.4s | 0 | 26 |
| 2026 | l5sMyR89wBE | 2026-03-14 | 7.02 | 37.7 | 101 | 5 | 20.2 | statement | 9.48 | 0 | — | 0 | 19 |
| 2026 | N0YLXIQ9wVI | 2026-06-14 | 13.13 | 28.0 | 82 | 6 | 13.7 | statement | 6.94 | 2 | Then 15.7s | 0 | 14 |
| 2026 | XJdpCq0ZOLo | 2026-08-12 | 10.49 | 38.4 | 102 | 5 | 20.4 | statement | 5.02 | 1 | Now 24.0s | 4 | 38 |
| 2026 | fRB508Qj3eQ | 2026-08-23 | 15.34 | 22.3 | n/a | n/a | n/a | n/a — untranscribed (ASR failed) | n/a | n/a | n/a | n/a | n/a |
| 2026 | ltCg_3LlvkU | 2026-10-07 | 9.42 | 34.9 | 95 | 6 | 15.8 | statement | 5.22 | 3 | You see 5.7s | 0 | 22 |
| 2026 | 68QZgeWnMYo | 2026-10-15 | 12.11 | 31.6 | 105 | 5 | 21.0 | statement | 6.36 | 2 | You see 11.5s | 0 | 25 |
| 2026 | GwgYkoaKcGI | 2026-11-14 | 12.16 | 39.2 | 107 | 8 | 13.4 | if/when | 9.22 | 3 | You see 9.6s | 0 | 17 |
| 2026 | aMG9oMNiRXg | 2026-12-20 | 3.70 | 38.6 | 114 | 7 | 16.3 | statement | 7.86 | 3 | Then 11.1s | 1 | 12 |
| 2026 | mCQOfy300tw | 2026-12-20 | 5.85 | 37.7 | 111 | 7 | 15.9 | imagine | 4.0 | 5 | Now 4.5s | 1 | 25 |
| 2026 | Wan3zZ2efH0 | 2026-12-21 | 2.26 | 59.0 | 148 | 12 | 12.3 | you | 7.08 | 2 | So 7.5s | 0 | 17 |
| 2026 | aqI-PuWGJi0 | 2026-12-21 | 2.39 | 34.7 | 104 | 4 | 26.0 | statement | 5.94 | 2 | But 16.1s | 0 | 40 |
| 2026 | ku7gilLtrM8 | 2026-12-21 | 9.01 | 52.6 | 137 | 10 | 13.7 | if/when | 4.22 | 3 | But 4.6s | 3 | 20 |
| 2026 | nPMfBDL6FN8 | 2026-12-21 | 2.52 | 34.8 | 96 | 4 | 24.0 | statement | 7.92 | 1 | Then 8.5s | 0 | 28 |
| 2026 | ubVMxzXaCcY | 2026-12-21 | 2.61 | 33.2 | 93 | 4 | 23.2 | statement | 6.42 | 1 | Then 6.7s | 0 | 38 |
| 2026 | 5hmhXdPHfW8 | 2026-12-22 | 2.08 | 36.7 | 108 | 7 | 15.4 | statement | 3.76 | 3 | Now 16.2s | 5 | 23 |
| 2026 | HPz6XuudIVo | 2026-12-22 | 1.20 | 26.8 | 73 | 4 | 18.2 | statement | 6.6 | 1 | Then 11.5s | 1 | 22 |
| 2026 | IqXzCiuX2ck | 2026-12-22 | 1.39 | 32.3 | 99 | 4 | 24.8 | statement | 8.94 | 1 | Then 16.3s | 0 | 33 |
| 2026 | zHEC3ojOCA0 | 2026-12-22 | 7.33 | 35.7 | 96 | 6 | 16.0 | statement | 4.5 | 3 | Now 4.9s | 0 | 24 |
| 2026 | 8H_kI3jisUc | 2026-12-23 | 8.10 | 50.8 | 134 | 9 | 14.9 | statement | 5.7 | 2 | But 6.0s | 0 | 18 |
| 2026 | E3eEJiceNrY | 2026-12-23 | 1.24 | 37.3 | 104 | 6 | 17.3 | statement | 7.18 | 2 | But 16.6s | 1 | 22 |
| 2026 | bxVmMexAjII | 2026-12-23 | 4.03 | 52.8 | 136 | 9 | 15.1 | statement | 6.42 | 4 | So 6.9s | 2 | 14 |
| 2026 | f4maj812xzQ | 2026-12-23 | 5.86 | 25.9 | 86 | 4 | 21.5 | you | 4.8 | 2 | But 5.1s | 0 | 18 |
| 2026 | l6wc3_g3phc | 2026-12-23 | 9.80 | 30.2 | 87 | 6 | 14.5 | if/when | 7.26 | 3 | But 7.6s | 0 | 13 |
| 2026 | 2n5x7gSqNYE | 2026-12-24 | 0.82 | 33.6 | 95 | 5 | 19.0 | you | 6.16 | 3 | You see 12.0s | 2 | 23 |
| 2026 | rQ64SjmogKg | 2026-12-24 | 0.19 | 40.7 | 110 | 8 | 13.8 | statement | 4.0 | 5 | But 9.3s | 0 | 23 |

\* `KpB_yOJcsmg`: 17.46 s is the ASR-punctuation artifact (four sentences collapsed into one 55-word "sentence"; first real sentence ends ~4.3 s at clip segment 1). `fRB508Qj3eQ` is **untranscribed / ASR-failed**: the English ASR returned only 5 hallucinated words ("I'll see you next time."), 0.29 words/s, while the contact sheet shows a recipe demo with a presenter on camera (round-1 audit F-A1). Its five ASR "words", 17.18 s "sentence 1" and opener class are artifacts and are **not** used: the row is n/a and all shares use n=55 narrated. Excluding `KpB` as well, the narrated sentence-1 median is 5.50 s (14.6%).

---

## Appendix B — files and commands

- **New scripts (all prefixed `s1_`):** `scripts/s1_analysis.py` (core measures), `s1_round1_fixes.py` (**authoritative round-1 recompute**: direct word-timing spans, n=55 narrated, published contraction regex, merged/raw number sentences, final-opener definitions, Wilson CIs), `s1_round1_extra.py` (opener means/views without fRB, echo sensitivity, bootstrap CIs, 2026 date skew), `s1_tailcheck.py` and `s1_s1endcheck.py` (word-timing vs word-count alignment checks for F-A2/F-A6), `s1_inspect_timing.py` (word-timing inspection), `s1_extra.py` (number words/quantity vs date/label, views, speech start, tail), `s1_extra2.py` (callbacks, repeated n-grams, comma/clause texture, ours lines), `s1_extra3.py` (era split counts, ours structural audit, L1.wav pause measurement), `s1_extra4.py` (turn-free run lengths), `s1_extra5.py` ("You see" contexts and final-sentence turn words), `s1_table.py` (appendix table + lexical contrasts; fRB row n/a), `s1_check.py` (sentence-1/final-sentence number checks, sentence counts), `s1_numtime.py` (digit-word timing deciles), `s1_firstsents.py` (first-sentence words by opener class), `s1_rewrites.py` (word counts for the illustrative rewrites in §7.2), `s1_quotes_check.py` (41/41 quote substrings verified), `s1_debug.py` (sentence-boundary diagnostics for 6 clips), `s1_mdcheck.py` (table-shape check).
- **Outputs:** `tmp/s1_results.json`, `tmp/s1_out.txt`, `tmp/s1_extra*.txt`, `tmp/s1_table_out.txt`, `tmp/s1_appendix_table.md`, `tmp/s1_round1_fixes.txt`, `tmp/s1_round1_extra.txt`, `tmp/s1_tailcheck.txt`, `tmp/s1_s1endcheck.txt`, `tmp/s1_inspect_timing.txt`.
- **Inputs read (unchanged):** `data/zack-transcripts.md` (all 56), `data/zack/*.json` (56), `data/aggregate.json`, `data/notes/zack-01.md` … `zack-05.md`, `data/ours/script_ours.json`, `data/ours/voice_ours.json`, `data/ours/film003_video.json`, `C:\Users\Narwal\Desktop\projects\remotion\power-bill\script.json`, `...\power-bill\power-bill.md`, `...\Filmcraft\docs\02-human-voice-style-guide.md`, `...\research\2026-12-24-five-second-rule\02-zack-style-breakdown.md`.
- **Commands:** `python scripts/s1_round1_fixes.py` (authoritative), `python scripts/s1_round1_extra.py`, `python scripts/s1_tailcheck.py`, `python scripts/s1_s1endcheck.py`, `python scripts/s1_table.py`, then the earlier `s1_analysis.py`, `s1_extra*.py`, `s1_check.py`, `s1_numtime.py`, `s1_firstsents.py`, `s1_rewrites.py`, `s1_quotes_check.py`, `s1_mdcheck.py` (System Python 3.11 with numpy/scipy/librosa; run from the study root).

---

## Revision log (round 1 audit fixes)

*Editing date: 25 Dec 2026. Inputs: `audit/round1-A.md`, `audit/round1-C.md`, audit recompute scripts/outputs. Only `01-zack-script-language.md` and the `s1_*` scripts/tables were edited; no `data/` file was touched.*

| Finding | Status | What changed in `01-zack-script-language.md` (and scripts) |
|---|---|---|
| **F-A1** (Major) | **Applied** | `fRB508Qj3eQ` relabelled everywhere as **untranscribed / ASR-failed, not silent** (5 hallucinated words; presenter on camera in a recipe demo per contact sheet/audit). It is excluded from all speech/script stats and its opener is **unknown**. Opener shares recomputed over **n=55 narrated**: statement 37 (67.3%), If/When 9 (16.4%), You 4 (7.3%), Have-you-ever 3 (5.5%), question 1 (1.8%), Imagine 1 (1.8%), + 1 unknown; Table 2/3, key findings, §2.2–2.3, §5, §8, Appendix A (fRB row n/a) and `scripts/s1_table.py` updated; `scripts/s1_analysis.py` opener tables now use narrated 55 and label fRB untranscribed. |
| **F-A2** (Minor) | **Checked; audit value is a word-count-alignment artifact — verified value kept (14.9%/14.94%, not 14.24%)** | Direct word timings give `5Ep5tfzJpIg` sentence 1 = "Do hand sanitizers… germs?" ending **4.68 s** (last word "germs?" 4.22–4.68; next word "Well" starts 4.94). Word-count alignment stops at "of" (4.22 s) because Whisper splits "99.9%" into 3 word tokens ("99", ".9", "%") against 2 sentence tokens, moving 5Ep from 15.0% to 13.5% and the median from the 28th value 14.94% to 14.24%. All four headline occurrences keep **14.9%** (median of per-clip percentages **14.94%**), with the discrepancy stated in §2.4 and §8.2; `s1_s1endcheck.py` documents the one differing clip. |
| **F-A3** | **Applied** | Number-bearing sentences restated on the merged 55-clip set: **60** sentences; **51** one / **8** two / **1** three. Raw unmerged ASR gives 61 / 53 / 7 / 1, stated alongside. Updated key finding 4, §3.4, §4.6, §5 rule 5, `s1_round1_fixes.py`. |
| **F-A4** | **Applied** | "called / known as / translates to" corrected to **12 occurrences in 9/55 videos**; the former 15×/11 is explained as including "named" (3 more: `28tsWUtJP7U`, `5hmhXdPHfW8` ×2). Updated key finding 8, §4.5, §5 rule 6, §1.5 CI table. |
| **F-A5** | **Applied** | First-sentence length now reports the merged set: median 15, mean **16.98**, p10 9, p90 **24.0**, max 55; **9/55** ≤10 words (raw unmerged: mean 16.36, p90 23.2, 11/55) — stated in §2.4. First-sentence word medians by class recomputed on merged first sentences (statement 15, If/When 22, You 17.5, HYE 9, question 9, Imagine 13). |
| **F-A6** (Minor) | **Partly applied: definition stated + timing rows unified on first-word start; audit's 26.94 s / p90 68.2% / tail p90 0.96 are word-count artifacts — verified values kept (26.24 s / 80.8% / 66.7–90.3%; tail p90 0.81)** | Final-sentence start now explicitly defined as **first-word start** of the final merged sentence from raw word timestamps; all three start rows use it (26.24 s = 80.8%, p10 66.7%, p90 90.3%). Tail = `video.duration_s` − end of last word: median 0.56, p10 0.17, **p90 0.81** (Word-count alignment truncates the last word on `2n5x7gSqNYE` (95 vs 97 tokens) and `5Ep5tfzJpIg` (83 vs 86) by 0.68–1.14 s, which shifts final start to 26.94 s and inflates tail p90 to 0.96 s; documented in §3.5 and §8.2, `s1_tailcheck.py`). Final-sentence "turn word" definition fixed: core 17/55 (But 6, So 7, Now 3, Because 1); + And/Until 27/55; any connective 33/55 (see F-C13). |
| **F-A7** | **Applied** | One published contractions regex/list (`s1_round1_fixes.py`): **79** contractions, **1.36/100w**, 35/55 videos; era **2.11 / 0.83 / 1.11** per 100w; 20/55 none. Old broad pattern (82) explained (counted `it'd`, `she'd`, `it'll`, `he'll`, `he'd`). Film 003 stays 3 (`isn't`, `it's`, `you're` = 1.62/100w), possessives excluded. Updated §4.3 and §6.1 table. |
| **F-A8** (Nit) | **Applied** | Echo count now publishes the rule (alphabetic tokens ≥3 letters, lowercased, 96-word stoplist in `s1_round1_fixes.py`): **29/55**; sensitivity **≈25–29/55** (28/55 excluding "because", 25/55 at ≥4 letters) stated in §0 #5, Table 6, §3.5, §4.7, §4.8, §5 rule 3. 20/55 3-gram count unchanged (exact). |
| **F-A20** (as applies to 01) | **Applied** | §4.5 now tags the measured proxies **[measured]** and the "Concrete subjects" / "Abstract/institutional subjects" paragraphs **[interpretation]**; the term-load line separates measured count from interpretation. |
| **F-C13(1)** | **Applied** | Same as F-A3: merged 60 / 51 / 8 / 1 primary, raw 61 / 53 / 7 / 1 labelled alongside (§3.4, §4.6, §5 rule 5, key finding 4). |
| **F-C13(2)** | **Applied** | Final-sentence connective opener definition fixed: **core turn word 17/55** (But 6, So 7, Now 3, Because 1); **core + And (9) + Until (1) = 27/55**; **any connective (adds If 1, When 1, At the same time 1, Not to mention 1, Over time 2) = 33/55**. The old "26/55 (And 9, So 7, But 6, Now 3, Until 1)" mixed core and non-core and missed `Because` (`2n5x7gSqNYE`) and lower-case `until`; the merged final sentence of `IqXzCiuX2ck` starts "Over the next few years", not "until". Updated §0 #5, Table 6, §3.3, §3.5, §5 rule 10, §1.5. |
| **F-C13(3)** | **Applied** | Written-voice reported two ways: **core = 6/20 sentences (30%), 85/185 words (45.9%)** = s10–s15 (L6, L7, L8, L9, first sentence of L10); fully written-voice lines L6–L9, plus L10 first sentence. **Inclusive = 8/20 (40%), 106/185 words (57.3%)** after adding the two borderline sentences s3 (L2 "enormous amount of power") and s8 (L5 "It spreads that cost…"), lines L2 and L5. Updated §0 #9–#10, §6.2 verdicts and summary, §6.3 heading, §6.4. |
| **F-C13(4)** | **Applied** | Opener era breakdown clarified: **2026 narrated (n=24) = 17 statement, 3 If/When, 3 You, 1 Imagine**; the 25th 2026 upload (`fRB508Qj3eQ`) is untranscribed/unknown. 2022 = 13 statement + 2 Have-you-ever; 2023–25 = 7 statement, 6 If/When, 1 You, 1 Have-you-ever, 1 question. The ambiguous parenthetical "(plus the silent clip in statement)" is removed. |
| **F-C15** | **Applied** | "24 named agent / named thing or person already mid-action" corrected to **24 third-person agent/event openers (14 named agent/object + 10 pronoun)** in §2.3 and §5 rule 1. |
| **Round-1 request #4 (uncertainty)** | **Added** | New **§1.5 Sampling uncertainty**: n=56/4,372 (1.28%) stratified non-random, 18/25 2026 uploads from 20–24 Dec 2026, era pooling, cumulative views → descriptive only; Wilson 95% CIs for all main shares (Table 1b) and bootstrap CIs for key medians. |
| **Round-1 request #5** | **Added** | This revision log; reproduction/Appendix B updated with round-1 scripts and outputs. |
| **Other audit items not in 01** | **Not applicable to this file** | F-A9–A19 concern 02–05; F-C1–C12, C14, C16–C18 concern 02/04/05. No cross-document edit was made here (per instruction: do not change 02–05). Note for the synthesis owner: 05's draft/draft-checker issues (F-A7/F-A15/F-A16/F-C8) are **not** fixed by this file; in particular 01's own Film 003 audit is of `script.json` v1, not of the 05 draft. |

**Net effect on conclusions:** none of the substantive findings changes. The opener taxonomy shifts by one clip (38/56→37/55, unknown excluded), written-voice is now stated as a 6-sentence/85-word core plus 2 borderline sentences, and contraction/term/echo counts are slightly restated. The "talk vs policy brief" rules, the Film 003 audit, and the rewrite principles stand.

### Round 2 (25 Dec 2026) — minor fixes

Inputs: `audit/round2-A.md`, `audit/round2-B.md`, `audit/round2-C.md`. Only this file was edited (no 02–05, no data). Round-2 verdict for 01 was "PASS WITH MINOR FIXES" (0 High, 0 Medium, 1 Low from C; plus 1 Minor and 1 Nit from A).

| Round-2 finding | Status | What changed |
|---|---|---|
| **R2-A5** (Minor) — §7.2 illustrative rewrites recommended wording the claim ledger forbids | **Applied** | **L7** rewrite now reads "PJM pays power plants just to sit ready. **For the year starting June 2024**, that price was twenty-nine dollars a megawatt-day." (keeps C6 guard wording; "In 2024" removed; word-count note updated to 8 + 15). **L9** rewrite now reads "**PJM's independent monitor estimates** data centers added **twenty-nine point four billion dollars** to capacity costs. That's across four earlier auctions." (keeps C8 attribution, "estimates" hedge and $29.4B precision; removes the earlier "says" / "twenty-nine billion" wording; splits 16 + 5 words). For consistency, the **L10** row also drops "Congress made … pay" for the ledger C9 wording "a new law says new data centers must pay for their own grid upgrades" plus a flagged gloss, and the §7.1 item 2/5, order-of-operations item 3 and §8.3 item 4 now use "a new law says … must pay", "for the year starting June 2024" and "$29.4B". The §7.2 preamble states the C6/C8/C9 guards explicitly. |
| **R2-A13** (Nit) — contraction-list wording overstated coverage | **Applied** | §4.3 now says the published list is a **46-form common contraction list** (full form list printed in the bullet), not "all standard English contractions"; the broader pattern that also counts `he'll`, `she'll`, `it'll`, `he'd`, `she'd`, `it'd` gives 82/1.41 in 36/55 (earlier text listed only five of the six missing forms). The headline count stays **79, 1.36/100w, 35/55**, eras 2.11/0.83/1.11. Revision-log F-A7 row is superseded by this note for the wording. |
| **R2-C10** (Low) — leftover "the silent clip" in §4.1 | **Applied** | The Table 7 note now reads "differences are from the 6 abbreviation merges and **the excluded untranscribed clip (`fRB508Qj3eQ`)**". Grep confirms no leftover "the silent clip"; remaining "silent" occurrences are only the negated phrase "not silent". |
| **Shared items** | **Checked, no 01 edit needed** | R2-A10 ("core 7" pause-token label) is a 02/05 label issue; 01 §1.4 already defines the core seven as But/So/Then/Now/You see/Well/Because and the final-sentence openers separately (17 core / 27 with And+Until / 33 any connective). R2-A1 residual wording is in 06/07; 01 already labels fRB untranscribed/ASR-failed. R2-C9's references to 01 §3.5 are confirmatory only. Round-2 B has no 01 finding. |
| **Verification after round-2 edits** | **Pass** | `python scripts/s1_quotes_check.py` → 41/41 quote substrings verified; `s1_round1_fixes.py` → counts unchanged (openers 37/9/4/3/1/1 of 55; merged numbers 60/51/8/1; contractions 79; terms 12×/9; final openers 17/27/33; written-voice core 6/20 & 85/185, inclusive 8/20 & 106/185); `s1_mdcheck.py` → 18 table blocks, 0 malformed rows. No measured number changed in round 2. |

**Round-2 net effect:** wording-only. The §7.2 examples now obey the claim-ledger guards (C6 date phrasing, C8 attribution/hedge/$29.4B, C9 "says … must pay"), the contraction list is accurately described as a 46-form published list, and the one leftover "silent clip" is gone. All round-1 conclusions and counts stand.
