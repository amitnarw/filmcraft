# Caption alignment — forced-aligned word timestamps vs char-weighted interpolation

*Dir: `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-caption-alignment\`. Built 25 Dec 2026. No edits outside this dir; `captions.json` read-only and unchanged during the run (SHA-256 of copy == live, `AF2BE4B628F8781B…`).*

## TL;DR

- **134 script tokens** (128 caption words after splitting 6 hyphen compounds). **133 directly timed by ASR; 1 ASR deletion** ("dollars", s7) repaired by letter-weight split of the following ASR word "to". **0 substitutions, 0 insertions.**
- **Switch error vs current interpolated starts (snapped, n=51):** median **0.143 s**, p90 **0.276 s**, max **0.643 s** (raw ASR: 0.144 / 0.283 / 0.659 s). Only **19/51 (37.3%)** within 0.10 s, **26/51 (51.0%)** within 0.15 s.
- **Aligned chunk durations:** median 0.900 s, p90 1.533 s, max 1.867 s (@30 fps) vs current 0.922 / 1.391 / 1.487 s.
- **ASR:** faster-whisper 1.2.1 `small.en`, CPU int8, beam 5, language en, 10/10 sentence texts matching script after number normalisation (Whisper collapsed `$337.83` and `$29.4` and omitted spoken "dollars" once in s7); decode 160.5 s for 50.392 s audio (load 4.5 s).
- **Audio QA:** bed-floor WARN **resolves to PASS** (-13.9 dB rel speech, 8 long gaps). Raw aligned JSON still WARNs on tail length (0.87 s) / time-to-quiet (0.58 s) only because ASR ends the last word at 49.52 s vs acoustic 49.792 s; with that endpoint anchored to the known line end, **OVERALL PASS (0 fail, 0 warn)**.
- **Recommendation: re-render the animatic with `caption-schedule-aligned.json` (~2.5 min render).** Note ASR first-word latencies at line starts (+0.05…+0.23 s) and the 4 char-split numeric tokens; see caveats.

## 1. Method

| Step | Detail |
|---|---|
| ASR | `faster_whisper.WhisperModel("small.en", device="cpu", compute_type="int8")`, `transcribe(voice-trimmed.wav, language="en", beam_size=5, word_timestamps=True, condition_on_previous_text=False, temperature=0.0, vad_filter=False)`, `initial_prompt` = the 10 draft sentences. Cached model, CPU. Load 4.52 s, decode **160.46 s** (RTF ≈ 3.2× realtime), Python 3.11. |
| Raw output | 10 segments, **125 word pieces**, 10/10 sentences exact script text apart from number normalisation. `asr-small-en.json`. |
| Tokenisation | Script reference = 134 spoken tokens by splitting every whitespace token on hyphens: 128 caption words + extra pieces from `twenty-nine` ×2, `megawatt-day` ×2, `thirty-seven`, `eighty-three`. Normalise lower/alnum/apostrophe-stripped. |
| ASR → tokens | Whisper merged number phrases: `$337` → three/hundred/thirty/seven (4), `.83` → dollars/eighty/three/cents (4), `$29` → twenty/nine (2), `.4` → point/four (2). Spans of these 4 ASR pieces were subdivided by letter count → **12 tokens** (`asr-number-expanded-char-split`). `-nine`, `-day`/`day.`, `megawatt` map 1:1 to hyphen-split script tokens. Result: 133 ASR atoms. |
| Alignment | `difflib.SequenceMatcher` on normalised tokens. 120 tokens 1:1 (`asr-1to1`), 12 numeric char-split, **1 deletion**: s7 "dollars" not emitted by ASR (`added $29.4 billion to capacity costs.`). The ASR word "to" spans 35.140–36.000 s (covers "dollars to"); split by letter weight → dollars 35.140–35.809, to 35.809–36.000 (2 tokens, marked). No ASR insertions/substitutions. |
| Schedule | 51 caption chunks from `captions-input-copy.json`; each chunk's tokens inherit aligned word times. Display `start_frame = round(first_word.start × 30)`, `start = start_frame/30`; `end = next chunk start` (direct swaps); final chunk end = legacy `(50.4 − 0.35) = 50.05` → snapped frame 1502 = **50.0667 s**. Previous chunk is held across gaps/pauses per spec. `caption-schedule-aligned.json` keeps `chunk/sentence/words/text/start/end/word_start/word_end` and adds `start_frame/end_frame`, `aligned_words[]`, `hold_after_words_s`, `holds_in_pause`, `prev_start/prev_end`. `word_start/word_end` = raw first-token start / last-token end. |

**ASR accuracy vs script:** 133/134 tokens matched (99.25% token recall); WER-like 1/134 = **0.75%**, 1 deletion, 0 substitution, 0 insertion. Mean word probability on 1:1 ASR tokens = 0.936. Caveats: (a) 12 tokens lie inside ASR number-token spans and are letter-split approximations, not phone-aligned; (b) the missing "dollars" span is split from "to"; (c) ASR word boundaries trim plosive onsets/consonant releases, visible as systematic line-start lag and line-end trim below.

### ASR line windows vs known audio layout (seconds)

| Sent | Tokens | Aligned start | Aligned end | Layout start | Layout end | Onset lag | Tail trimmed |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 Your power… | 11 | 0.000 | 3.280 | 0.000 | 3.424 | 0.000 | 0.144 |
| 2 AI data centers… | 9 | 3.480 | 6.860 | 3.424 | 6.848 | +0.056 | −0.012 |
| 3 So why… | 6 | 7.300 | 9.080 | 7.248 | 9.232 | +0.052 | 0.152 |
| 4 Because the grid… | 20 | 9.300 | 17.260 | 9.232 | 17.424 | +0.068 | 0.164 |
| 5 PJM's reserve… | 16 | 17.560 | 23.060 | 17.424 | 23.376 | +0.136 | 0.316 |
| 6 But the latest… | 17 | 23.500 | 28.560 | 23.376 | 28.688 | +0.124 | 0.128 |
| 7 PJM's independent… | 16 | 28.920 | 37.100 | 28.688 | 37.296 | **+0.232** | 0.196 |
| 8 Then a law… | 13 | 37.480 | 41.520 | 37.296 | 41.744 | +0.184 | 0.224 |
| 9 Existing bill… | 5 | 41.900 | 43.660 | 41.744 | 43.696 | +0.156 | 0.036 |
| 10 AI isn't the only… | 21 | 44.200 | 49.520 | 44.096 | 49.792 | +0.104 | 0.272 |

First onset aligned = **0.000 s** (frame 0). Last aligned word end 49.520 s vs acoustic 49.792 s.

### Speech gaps (aligned token gaps ≥ 0.12 s; 14 total)

- **Planned 0.40 s pauses:** L2→L3 `it. → So` aligned gap **0.44 s** (6.86→7.30); L9→L10 `there. → AI` **0.54 s** (43.66→44.20). Both include ASR tail-trim + next-onset lag; audio itself has exact 0.40 s.
- **Other sentence boundaries (contiguous audio, zero true gap):** aligned gaps 0.20 (L1→L2), 0.22 (L3→L4), 0.30 (L4→L5), 0.44 (L5→L6), 0.36 (L6→L7), 0.38 (L7→L8), 0.38 (L8→L9) s. These are **ASR endpoint artefacts**, not real silence — important when interpreting `audio_qa.py` gap floors.
- **Intra-sentence gaps ≥0.12 s (real comma/breath pauses):** 0.32 `rising, → and`; 0.30 `power, → paying`; 0.36 `ready, → pays`; 0.32 `grid, → including`; 0.36 `now, → and`. Short intra-sentence gaps (<0.12 s) account for the rest.

## 2. Switch error vs current character-weighted schedule

Absolute start error (new snapped display start − current `captions.json` start), n = 51:

| Metric | Snapped (delivered schedule) | Raw aligned start |
|---|---:|---:|
| Median | **0.1427 s** | 0.1439 s |
| Mean | 0.1644 s | 0.1642 s |
| p90 | **0.2761 s** | 0.2828 s |
| Max | **0.6434 s** | 0.6591 s |
| Signed median / mean | +0.0520 / −0.0115 s | +0.0471 / −0.0123 s |
| Share ≤ 0.10 s | **19/51 = 37.3%** | 20/51 = 39.2% |
| Share ≤ 0.15 s | **26/51 = 51.0%** | 26/51 = 51.0% |

Signed bias is small on average because interpolation both lags in fast/number passages (negative) and gets ahead of late spoken words (positive); the absolute error is what matters: **only about half the chunks are within 0.15 s; 1 in 10 is off by >0.28 s.**

### Worst 10 discrepancies (snapped)

| Chunk | Sent | Text | Current start | Aligned start | Error | Old → new dur |
|---:|---:|---|---:|---:|---:|---:|
| 29 | 6 | eighty-three cents | 26.9434 | 26.3000 | **−0.643** | 0.962 → 1.000 |
| 30 | 6 | a megawatt-day. | 27.9052 | 27.3000 | **−0.605** | 0.783 → 1.633 |
| 23 | 5 | starting June 2024. | 22.0766 | 21.6333 | **−0.443** | 1.299 → 1.867 |
| 28 | 6 | thirty-seven dollars, | 25.8251 | 25.4333 | −0.392 | 1.118 → 0.867 |
| 12 | 4 | stays ready, | 10.4260 | 10.1000 | −0.326 | 0.907 → 1.267 |
| 7 | 2 | paying for it. | 5.8572 | 6.1333 | **+0.276** | 1.391 → 1.167 |
| 10 | 3 | go up? | 8.7006 | 8.4333 | −0.267 | 0.531 → 0.867 |
| 31 | 7 | PJM's independent | 28.6880 | 28.9333 | +0.245 | 1.399 → 1.367 |
| 2 | 1 | bill is rising, | 0.7727 | 0.5333 | −0.239 | 1.106 → 1.267 |
| 22 | 5 | for the year | 21.2523 | 21.0333 | −0.219 | 0.824 → 0.600 |

Largest errors concentrate in **s5–s7 number passages** (Whisper's number tokens and fast spoken numerals vs char-weighted interpolation) and at chunk 7 where a comma pause after "power," delays "paying".

## 3. Caption cadence / coverage

| Metric | Aligned (snapped) | Current |
|---|---:|---:|
| Chunks | 51 | 51 |
| Chunks / min (50.392 s) | 60.72 | 60.72 |
| Display duration median / mean / p90 / max / min | **0.900 / 0.982 / 1.533 / 1.867 / 0.333 s** | 0.922 / 0.981 / 1.391 / 1.487 / 0.403 s |
| Word-span median / mean / p90 / max / min | 0.846 / 0.882 / 1.300 / 1.440 / 0.280 s | 0.922 / 0.961 / 1.318 / 1.481 / 0.403 s |
| Display coverage (sum dur / 50.392 s) | 99.35% (last caption ends 50.0667) | 99.31% |
| First onset | 0.000 s (frame 0) | 0.000 s |
| Min-dur chunk | #24 "But the" 23.500–23.833 (0.333 s) | — |
| Max-dur chunk | #23 "starting June 2024." 21.633–23.500 (1.867 s) | — |

- **Chunks whose words are not spoken in their display window:** **0** (beyond one-frame snap tolerance). 0 tokens end after the next chunk's swap. 13 tokens end within ≤1 frame (≤16.7 ms) after the snapped swap (nearest-frame rounding), and 18 tokens begin within ≤1 frame before the snapped display start; both are pure frame quantisation.
- **Held-through-pause chunks:** chunk **7** "paying for it." 6.1333→7.3000 (words end 6.86, holds 0.44 s through paused gap) and chunk **44** "costs stay there." 42.6667→44.2000 (words end 43.66, holds 0.54 s). 12 more chunks hold ≥0.12 s purely because the next line's first ASR word starts late (e.g. #17, #23, #30, #37, #42, #51). Full list in `alignment-stats.json` → `pause_hold_chunks`.
- Chunk #37 "to capacity costs." is 1.667 s (not 2.33 s) after the "dollars"/"to" span repair.

## 4. Audio QA (`audio_qa.py`, aligned words + dry VO)

Run on `power-bill-v2-audio/out/animatic-mix-mux.wav` with `--words aligned-words.json --vo voice-trimmed.wav`; output in `audio-qa-aligned.txt` / `.json`.

| Check | Rough line-span run (final MP4, `audio_qa_final.json`) | Aligned words (mux WAV) | Tail-anchored sensitivity (last token end = 49.792) |
|---|---|---|---|
| Integrated loudness | −11.63 LUFS PASS | −11.60 LUFS PASS | −11.60 PASS |
| True peak / LRA | −1.80 dBTP / 6.10 LU PASS | −1.78 dBTP / 6.10 LU PASS | same PASS |
| Head first 300 ms | −14.1 dBFS (+0.0) PASS | −14.0 dBFS (+1.0) PASS | PASS |
| Head lead | 0.000 s PASS | 0.000 s PASS | PASS |
| **Bed floor in pauses** | **WARN** −33.7 dBFS (**−19.6 dB rel speech**, 3 gaps; inside corridor −13…−22 but outside target −16±3) | **PASS** −28.9 dBFS (**−13.9 dB rel speech**, 14 gaps, 8 ≥0.35 s) | **PASS** same |
| Dry gaps / swell gaps | 0 / 0 PASS | 0 / 0 PASS | PASS |
| Tail last 150 ms | −120 dBFS PASS | −120 dBFS PASS | PASS |
| **Tail length** | **WARN** 0.68 s (estimated) | **WARN** 0.87 s (ASR last word end 49.52) | **PASS** 0.60 s |
| Time to < −45 dBFS | 0.37 s PASS | **WARN** 0.58 s after 49.52 | **PASS** 0.31 s |
| **OVERALL** | **WARN (0 fail, 2 warn)** | **WARN (0 fail, 2 warn)** | **PASS (0 fail, 0 warn)** |

**Did the 2 rough-run WARNs resolve?**
1. **Bed floor in pauses — YES.** With real word gaps the median floor is −13.9 dB rel speech (PASS). Note the gap set now includes 7 non-silent line-boundary artefact gaps (ASR trims) whose floors are elevated by adjacent speech/bed; the five genuine intra-sentence comma gaps and two planned pauses all sit in corridor. No dry gap ≤ −45 dBFS, no swell gap.
2. **Tail length — only a measurement-definition issue.** The aligned raw run swaps the old estimated tail (0.68 s) for 0.87 s + time-to-quiet 0.585 s because ASR's final "monthly." ends 49.520 s, 0.272 s before the known acoustic line end 49.792 s; the tail audio itself is unchanged (last 150 ms −120 dBFS, quiet reached 0.31 s after acoustic speech end). Anchoring the last aligned token's end to the line end (sensitivity file `aligned-words-tailanchored.json`) gives **0 FAIL / 0 WARN, OVERALL PASS**. For any rerender QA, either anchor the final word end to the line end or accept that ASR endpoint trim inflates the tail gate by ~0.27 s.

## 5. Recommendation

1. **Adopt `caption-schedule-aligned.json`** as the caption timing source and re-render the animatic (previous full render ~2.5 min; no audio rebuild needed). Keep direct swaps + hold-through-pause logic; the file already encodes frame-snapped starts and next-start ends.
2. **Be aware of two residual ASR-character artefacts before shipping:**
   - *Line-start latency:* each sentence's first ASR word starts +0.052…+0.232 s after the acoustic line start (worst s7 `PJM's` +0.232 s, s8 +0.184, s9 +0.156, s5 +0.136, s6 +0.124). Captions on those line-opening chunks will appear slightly after the first consonant. If that reads as late on audition, clamp the first chunk of each sentence to the known line layout start (`LAYOUT[s][0]`) while keeping ASR for internal chunks; this is a 10-chunk override, not a change to the other 41.
   - *Numeric passages:* s6/s7 numbers rely on Whisper's collapsed number tokens; intra-number boundaries ($337.83, $29.4) are letter-split approximations (±~0.1–0.2 s plausible). Chunk starts for the three chunks at "eighty-three cents", "a megawatt-day.", "starting June 2024." are still clearly shifted vs the old interpolation (−0.44…−0.64 s), so the direction is trustworthy; exact phone-level boundaries would need a second aligner if frame-accurate numerals matter.
3. **Do not re-run audio QA with raw ASR endpoint for tail gating** unless using `aligned-words-tailanchored.json` or keeping the line-span tail anchor; otherwise expect a spurious tail-length WARN despite a PASS mix.

## Files (all in this dir)

| File | Contents |
|---|---|
| `00-REPORT.md` | This report |
| `asr-small-en.json`, `asr_run.py`, `asr_run.log` | Raw faster-whisper output (segments, 125 word pieces with probabilities, timings, prompt, runtimes) |
| `aligned-words.json` | 134 script tokens with aligned `start`/`end`, ASR text, method, sentence, probability (flat list; `audio_qa.py`-compatible) |
| `aligned-words-tailanchored.json` | Same with final token end = 49.792 s (sensitivity for tail gate) |
| `caption-schedule-aligned.json` | 51 chunks, captions.json schema + aligned word arrays, snapped frames (`start_frame`/`end_frame`), hold info, previous values |
| `alignment-stats.json` | Full stats: line windows, gaps, switch errors, chunk durations, worst-10, hold chunks, ASR mismatches |
| `align_captions.py`, `align_run.log` | Deterministic alignment + schedule + stats script and log |
| `captions-input-copy.json` | Read-only copy of current captions used (SHA-256 matches live) |
| `audio-qa-aligned.txt/.json` | `audio_qa.py` run on `animatic-mix-mux.wav` with aligned words + VO |
| `audio-qa-aligned-tailanchored.txt/.json` | Same with final-word-end anchored to acoustic line end 49.792 s (OVERALL PASS) |
