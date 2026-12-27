# 06 — Zack D. Films Shorts: sound, music and sound design

*Filmcraft reference study, 24–25 Dec 2026. Subagent S6 (first-hand audio measurement; no listening). Work dir: `research/2026-12-24-reference-study/`.*
*Purpose: close the sound/music/SFX gap left open in studies 01–05 (especially `05-synthesis-film003-rebuild-spec.md` §7) and give Film 003 a reference-anchored sound-design target.*

**Evidence tags**

- **[measured]** — computed from the downloaded original-English audio with `scripts/s6_*.py`; data in `data/analysis/s6_features.json`, `s6_summary.json`, `s6_loudness.json`, `s6_verify.json`, `s6_download_manifest.json`.
- **[interpretation]** — analyst reading of measured features (craft judgment), not a causal or perceptual claim.
- **[proposal]** — recommendation for Film 003; not a property of Zack's films.
- **[unverified]** — needs listening, stem separation or source outside this sample (source identity of the bed, major/minor key, exact SFX events, true peak, retention effects).

**One-paragraph verdict.** **[measured]** In 12 recent 2026 narrated Zack D. Films Shorts, pauses are never dry: the quietest frames of every long inter-word gap sit at a median **−30.8 dBFS**, **15.8 dB below the clip's speech RMS median** (p10–p90 of clip medians 13.0–21.7 dB), and **78/78** analysed long gaps have their quiet floor above −45 dBFS (77/78 above speech −30 dB). The bed is low/mid weighted (floor spectral centroid ≈ **2.2 kHz** vs speech **3.7 kHz**), and the end of each clip fades to about **−58 dBFS** in its last 150 ms, so this gap floor is program bed (music/ambience/SFX tails), not codec or room noise. Delivered tracks are loud: **−10.8 LUFS** integrated, LRA **7.1 LU**, sample peaks at 0 dBFS in most clips. There is **no quiet intro** (speech and audio both start at 0.00 s) and **no post-speech logo stinger in 11/12** 2026 clips (the exception, `HPz6XuudIVo`, rings out a ~72 Hz tone for ~1.1 s). What I **cannot** confirm from mixed audio plus ASR timestamps is a discrete SFX/whoosh rate: apparent high-frequency bursts in gaps are overwhelmingly word-final sibilants or early word onsets, and most low-frequency "peaks" sit at the same 0.12–0.17 s boundary; after audit, **0 unambiguous pause-centred SFX** survived in 2026 (upper-bound candidate rate ≈ 1.8/min if all low-frequency candidate peaks were real cues). The defensible picture is a **continuous low-level bed + sparse low-frequency turn accents**, not a hit-packed or beat-driven soundtrack. [interpretation]

---

## 0. Key findings (13)

1. **Sample and original-English guard passed.** 12 recent 2026 narrated clips (views 0.19 M–12.16 M, 25.9–59.0 s, 12 topics) plus 4 2022 contrasts (views 12.1 M–41.1 M, 27.5–52.5 s). Every downloaded track was the video's **en-US "English (US) original"** Opus 48 kHz stereo stream (format 251 / 251-nn variants, ~130 kb/s); 19 auto-dub languages were present in the format list and excluded. A `faster-whisper small.en` listen-proxy on the first 12 s matched the stored transcript at **WER 0.000–0.033** in all 16 clips. **[measured]**
2. **No cold-open or pre-roll bed-only intro.** Every clip has `lead_s = 0.000`; the first 300 ms is not quieter than speech (2026 median **+0.17 dB** relative to speech median; p10–p90 −1.18 to +2.66 dB). Any bed starts under the first word at 0.00 s. **[measured]**
3. **The bed runs through pauses wall-to-wall (as mixed).** 2026: every clip has active audio in pauses — 78/78 long-gap floors > −45 dBFS; floor median across clips **−30.8 dBFS** (p10–p90 −35.5 to −27.4), **15.8 dB below speech median** (p10–p90 13.0–21.7). 2022 floor median −35.0 dBFS, 18.1 dB below speech (n=4). **[measured]** Whether that bed is music specifically, ambience, or SFX tails, and whether the same level continues under words, is **[unverified]** without stems/listening.
4. **Bed level is dynamic, not a constant pad.** Across all 78 2026 long gaps the quiet floor spans p10 / median / p90 = **−37.5 / −31.3 / −22.9 dBFS** (relative to clip speech: −24.0 / −17.6 / −8.6 dB). **11.5%** of gaps have their quietest frames within 10 dB of speech and **34.6%** within 15 dB — loud swells/hits or residual tails in those gaps. Within-clip gap-floor spread (p90−p10) is 2.2–19.9 dB. **[measured]**
5. **Bed spectrum is darker and low/mid-heavy vs speech.** 2026 medians (dBFS): speech bass(90–250 Hz) **−17.6**, mid(250 Hz–2 kHz) **−19.5**, high(2–8 kHz) **−26.0**, sub-60(25–60 Hz) **−41.4**; gap floor bass **−37.6**, mid **−36.3**, high **−45.9**, sub-60 **−46.6**. So the floor sits ~20 dB below speech in bass/high, ~17 dB below in mid, but only **4.3 dB below speech's own 25–60 Hz** (p10–p90 −9.1 to +0.6 dB); `aMG9oMNiRXg`, `mCQOfy300tw`, `l6wc3_g3phc` even exceed speech sub-60 in pauses. **[measured]**
6. **It is not room tone.** The final 150 ms of 2026 files is **−58.0 dBFS** median (p10–p90 −65.0 to −46.3; 11/12 below −45), versus gap floors around −31 dBFS. The floor is active program content that fades out at the end. **[measured]**
7. **Pauses are short and turn-shaped in 2026, unlike 2022.** 2026 gap (≥0.12 s) median **0.345 s**, longest per clip **0.55 s** (median; max 0.96 s in `Wan3zZ2efH0`), gaps ≥0.25 s **16.1/min**. Of gaps ≥0.25 s, **52.2%** follow a sentence-final word and **27.9%** are followed by a sentence-initial core turn word; 2022 (n=4) is **93.8%** sentence-final and **6.2%** turn-next, with longer gaps (median 0.92 s and max 1.46 s in `qKP5dQVvCfA`). **[measured]**
8. **Whole-gap energy looks near-speech because word timings include edge leakage.** Raw gap RMS (all audio between Whisper word-end and next word-start) is only **5.5 dB below speech** in 2026 (p10–p90 3.4–10.3 dB); the quiet-floor metric is 15.8 dB below. The difference is consonant/sibilant tails, early word onsets and occasional swells, not a bed at speech level. **[measured; interpretation]**
9. **Onset strength is speech-dominated; no measurable beat grid.** Full-mix onset peaks (librosa, 22.05 kHz, hop 512) = **252/min** in 2026, ~80% inside word frames; gap-centre onsets only **6.2/min**. `beat_track` yields 92–144 BPM but the onset-envelope autocorrelation peak at 50–200 BPM is only **0.064** (p10–p90 0.053–0.077; 2022 0.061) — no evidence of a shared musical tempo; treat BPM outputs as non-interpretable. **[measured negative result]**
10. **No confirmable pause-centred SFX; apparent gap transients are mostly timestamp artefacts.** 2026 broadband "centre transient" candidates (≥0.15 s inside both word edges, ≥ speech−12 dB, ≥ floor+8 dB) = 46 (5.3/min), but forcing ≥0.22 s from both word edges leaves **4**, and spot checks show them to be word-final fricatives (`Wan` 15.54, 23.18 s), an early `/s/` onset of "Sweat" (`Gwg` 25.78 s), or a low-mid residual after "question." (`8H` 10.74 s). Low-frequency (30–150 Hz) gap candidates = **14 in 2026 (1.77/min; 7/12 clips)**, **10/14 (71%)** at a sentence-final or before a turn word, median **0.16 s after the previous word end** and **0.25 s before the next word onset** — but 11/14 sit right at the 0.12–0.17 s trim boundary (three more at 0.22–0.28 s) and are consistent with voiced decay/reverb tails, not proven cues. The honest range is **0 confirmed discrete SFX in pauses; ≤1.8/min upper bound if every candidate is real**; 2022 `qKP5dQVvCfA` (long 1.0–1.5 s pauses) has 2 central low-frequency candidates far from word edges, closer to real pause events. **[measured; interpretation; unverified identity]**
11. **Loudness and tonal balance of delivered tracks.** 2026 integrated loudness **−10.84 LUFS** (p10–p90 −11.62 to −9.55), LRA **7.09 LU** (6.42–8.32), sample peak 0.0 dBFS in 13/16 overall (others −0.2 to −2.0 dBFS); 2022 **−12.57 LUFS** (n=4). Spectral centroid: speech **3655 Hz**, gap floor **2215 Hz**, full mix **3668 Hz** (2026); 2022 speech 2349 Hz, floor 2488 Hz. H/P ratio full mix −1.53 dB (2026); gap centres median −2.9 dB (per-clip p10–p90 −14.1 to +4.3 dB, extremes −15.8 to +6.9; tonal/noisy content varies). **[measured; loudness is an uncertified numpy BS.1770-4 implementation, not a certified meter]**
12. **Outro is a fade, not a logo sting.** 2026 tail after last word median **0.68 s** (0.45–0.98); level falls below −45 dBFS after **0.325 s** median (0.275–0.475); audio 0.25 s after the last word is **21 dB below speech** median (p10–p90 −30.4 to −14.0). Only `HPz6XuudIVo` has a real post-speech ring-out: ~72 Hz tonal tail at −20 to −24 dBFS for ~1.1 s, still not a melodic logo sting. 2022 ends louder/abruptly in 3/4 clips (`28ts`, `qKP`, `MMaQ` last 150 ms −32 to −19 dBFS; `MMaQ` has a mid/low event after the last word to the cut). **[measured; "no stinger" is interpretation bounded by what a single mixed waveform can show]**
13. **Against the old claim “music ~19 LU below voice”.** That old third-party number is not a LUFS stem measurement. What is measured here is a pause-floor **RMS** difference: **15.8 dB** below speech median in 2026, **16.8 dB** across all 16 (p10–p90 13.0–22.0 dB). It is the same order of magnitude but **not LUFS** and not voice-only/music-only. Do not cite “19 LU” as measured; cite 15.8 dB RMS pause-floor (2026) with its definition. **[measured/interpretation]**

---

## 1. Method

### 1.1 Sample choice

From `data/zack/*.json` I selected **12 narrated 2026 uploads** (`upload_date` 2026; `fRB508Qj3eQ` is excluded as untranscribed/ASR-failed — a presenter-on-camera clip whose narration is unverified, not proven silent) spanning low/mid/high views and topics (internet/gaming, film creature, science, suspense fiction, animal, magic trick, physics, game history, school fable, holiday, everyday why, manufacturing), plus **4 2022 uploads** for era contrast (high/low views, long/short, different formats). Upload dates: 11 of 12 2026 clips are 20–24 Dec 2026 (one, `GwgYkoaKcGI`, 14 Nov 2026); 2022 clips are Feb–Apr 2022. Sample table in §2. This is a stratified convenience sample, not a week census; 2022 n=4 is small.

### 1.2 Download, original-language guard, verification

Script: `scripts/s6_download.py` (yt-dlp 2026.12.12). Every candidate exposed 18+ audio language tracks (en-US plus ar, bn, de-DE, es-US, fr-FR, hi, id, it, iw, ja, ko, ml, nl-NL, pa, pl, pt-BR, ru, ta, te, uk). Format selection was:

```
ba[language^=en][format_note*=original]/ba[language^=en]
```

All 16 selected tracks are **webm / Opus 48 kHz stereo (format 251 or 251-nn variant, ~130 kb/s)**, note `English (US) original (default), medium`. The full per-format audit is in `data/analysis/s6_download_manifest.json` (stored with the selected file names and all audio formats). Decode was via the Remotion-bundled ffmpeg to 48 kHz stereo WAV (`scripts/s6_convert_loudness.py`), then mono-downmixed for band/segment measurements. No normalization or loudness change was applied before feature extraction.

**Listen-proxy (`scripts/s6_verify.py`):** `faster-whisper small.en` transcribed the first 12 s of each downloaded WAV; token WER against the stored `data/zack/<id>.json` word timings over the same window was **0.000–0.033** for all 16 clips (median 2026 = 0.000), with matching openings. This rules out a dubbed narrator accidentally selected. Raw audio/WAVs were temporary in `data/raw_s6/` and deleted after all `data/analysis/s6_*.json` features were written; `scripts/s6_download.py` re-creates them.

**Loudness (`scripts/s6_convert_loudness.py`):** numpy implementation of ITU-R BS.1770-4 K-weighting (48 kHz coefficients), 400 ms blocks/75% overlap, −70 LUFS absolute and −10 LU relative gates, plus sample peak and channel identity check. It is not a certified meter; values are comparative proxies.

### 1.3 Signal definitions (all implemented in `scripts/s6_features.py`)

- **SR / bands:** 48 kHz mono for measurements. Band filters are 4th-order Butterworth band-pass: sub 25–90 Hz (and separate sub-60 25–60, 60–90 Hz), bass 90–250 Hz, mid 250–2000 Hz, high 2–8 kHz, air 8–16 kHz, low-150 30–150 Hz.
- **Speech / gaps:** the stored ASR word timings (`audio.word_timings`). Word interval trimmed 15 ms each edge for speech RMS/bands. A gap is `next.start − prev.end ≥ 0.12 s`; "long gaps" use ≥0.24 s (broad) or **≥0.35 s (strict)**.
- **Strict bed floor (headline):** for every gap ≥0.35 s, trim `min(0.14 s, 0.35×gap)` from both ends; compute 20 ms RMS frames every 5 ms; the gap floor is the **20th percentile** of those frames; the clip value is the **median of per-gap floors** across its gaps (2026: 3–13 gaps per clip, 78 total). Floor band levels come from frames within +1 dB of each gap's floor. This deliberately avoids word-edge tails and short gaps.
- **Broad gap floor (context, in `s6_features.json`):** gaps ≥0.24 s, trim `min(0.10 s, 0.30×gap)`; pooled quiet frames. Whole-gap RMS is the plain RMS over the untrimmed gap between word timestamps.
- **Low-frequency gap candidates:** local 30–150 Hz envelope peak (25 ms/10 ms frames) in the central part of gaps ≥0.30 s (trim `min(0.15 s, 0.35×gap)`), requiring peak ≥ gap floor + 8 dB and ≥ speech low-150 median. This is a **candidate** detector, not a stem detector.
- **Broadband centre transients:** 20 ms/5 ms frame peak in the same trimmed central regions requiring ≥ floor + 8 dB and ≥ speech median − 12 dB; "far" transients additionally require the peak ≥0.22 s from both word edges.
- **Onset / music proxies:** librosa 0.11.0 on 22.05 kHz audio, hop 512. `onset_strength(aggregate=np.median)` (full mix), `aggregate=np.mean` on 30–150 Hz signal (low-band onset), peak-pick (`pre/post_max=3`, `pre/post_avg=10`, delta 0.07, wait 5); `beat.beat_track` on the full-mix onset envelope; pulse autocorrelation peak of the onset envelope for lags 50–200 BPM; `effects.hpss` (default margins) harmonic/percussive energy ratio in dB full mix, word frames and gap centres; spectral centroid from 48 kHz STFT 2048/512.
- **Intro/outro:** `lead_s` = first word start; RMS windows 0–100 ms and 0–300 ms; tail windows after last word [0–0.10, 0.10–0.25, 0.25–0.50, 0.50–1.00 s], max 50 ms RMS after +0.25 s, last 150 ms RMS, time after last word until 50 ms RMS stays below −45 dBFS, last 2 s/1 s/0.5 s RMS.
- **ASR word-timing caveat (central to SFX interpretation):** Whisper word boundaries can end before a final fricative or start after the acoustic onset by roughly 0.1–0.2 s. This is documented by spot checks (`s6_inspect.py`): e.g. `f4maj812xzQ` after "hands," (word end 7.26 s) has 5–8 kHz energy at 7.30–7.48 s; `ku7gilLtrM8` after "calories." has 5–8 kHz energy at 10.56–10.78 s; `E3eEJiceNrY` after "nose," has 5–8 kHz energy at 23.94–24.10 s; `HPz6XuudIVo` gap "mouth.|Next," shows the actual onset of "Next" around 6.92 s while Whisper starts it at 7.08 s. Therefore **any gap-edge energy, especially high-frequency, is not evidence of an SFX**.

### 1.4 What is deliberately not measured / limits stated up front

- No stem separation or source separation model was run (no Demucs/torch installed; no paid tools); "bed" = quietest pause frames of the delivered mix.
- No listening; perceived musicality, instrument identity, key, mood are not measured.
- All audio is the YouTube Opus stream re-encoded by YouTube, not the original master; codec low-pass and platform loudness/peak behaviour are inside every number.
- No visual-cut alignment test was possible in this pass; alignment is to sentence boundaries / turn words / word edges.

---

## 2. Sample (16 clips) [measured metadata; f0 stored from ASR extraction]

| Era | ID | Title | Upload | Views | Dur s | Words | wps | f0 Hz* | Sent. | Core turns | 1st turn s |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026 | `rQ64SjmogKg` | The Gamer Who Logged Out Forever 😢 | 2026-12-24 | 0.19 M | 40.7 | 110 | 2.75 | 128.5 | 9 | 5 | 9.28 |
| 2026 | `E3eEJiceNrY` | How The Luck Dragon Came To Life 😮 | 2026-12-23 | 1.24 M | 37.3 | 104 | 2.83 | 175.0 | 6 | 2 | 16.56 |
| 2026 | `HPz6XuudIVo` | Scientists Rebuilt A Mummy’s Vocal Tract 😨 | 2026-12-22 | 1.20 M | 26.8 | 73 | 2.86 | 124.8 | 4 | 1 | 11.48 |
| 2026 | `Wan3zZ2efH0` | The Wrong Wallet 😨 (fiction) | 2026-12-21 | 2.26 M | 59.0 | 148 | 2.54 | 146.8 | 12 | 2 | 7.48 |
| 2026 | `aMG9oMNiRXg` | The Swordfish That Attacked A Submarine 😨 | 2026-12-20 | 3.70 M | 38.6 | 114 | 3.00 | 171.5 | 7 | 3 | 11.14 |
| 2026 | `f4maj812xzQ` | How The Fake Bounce Trick Works 😏 | 2026-12-23 | 5.86 M | 25.9 | 86 | 3.34 | 118.5 | 4 | 1 | 5.10 |
| 2026 | `mCQOfy300tw` | What Happens When You Push A Long Pencil? 🤯 | 2026-12-20 | 5.85 M | 37.7 | 111 | 3.00 | 161.0 | 7 | 5 | 4.46 |
| 2026 | `zHEC3ojOCA0` | How FNAF Was Invented 🤔 | 2026-12-22 | 7.33 M | 35.8 | 96 | 2.73 | 176.6 | 6 | 3 | 4.88 |
| 2026 | `8H_kI3jisUc` | The Student With The Answers 😌 (fable) | 2026-12-23 | 8.10 M | 50.8 | 134 | 2.68 | 170.5 | 9 | 2 | 6.04 |
| 2026 | `ku7gilLtrM8` | Why Santa Stopped Eating Cookies 🤔 | 2026-12-21 | 9.01 M | 52.6 | 137 | 2.66 | 150.2 | 10 | 3 | 4.62 |
| 2026 | `l6wc3_g3phc` | Why Airplane Bathrooms Have Ashtrays 🤔 | 2026-12-23 | 9.80 M | 30.2 | 87 | 2.95 | 171.5 | 6 | 3 | 7.60 |
| 2026 | `GwgYkoaKcGI` | How New NBA Basketballs Get Their Grip 🤔 | 2026-11-14 | 12.16 M | 39.2 | 107 | 2.76 | 145.1 | 8 | 2 | 17.16 |
| 2022 | `28tsWUtJP7U` | The BIGGEST Gas Station in the WORLD 😮 | 2022-02-25 | 12.14 M | 52.5 | 184 | 3.52 | 102.0 | 14 | 1 | 50.04 |
| 2022 | `qKP5dQVvCfA` | Jeff Bezos' Net Worth VS. Yours #Shorts | 2022-02-10 | 22.18 M | 28.1 | 64 | 2.30 | 100.8 | 9 | 0 | — |
| 2022 | `77gFoiRxHto` | This Magic Trick EXPLAINED 😱 (Britain's Got Talent) | 2022-04-20 | 41.06 M | 27.5 | 93 | 3.46 | 131.5 | 8 | 1 | 6.80 |
| 2022 | `MMaQpXnMaDk` | The horrifying case of Mr. Blobby 😱 | 2022-03-05 | 39.75 M | 36.6 | 109 | 3.05 | 108.1 | 9 | 0 | — |

\* f0 stored from the S1/S2 extraction is for sample description only; it is not used in sound analysis. Views are cumulative as stored on 24 Dec 2026 and age-confounded; not causal. "Core turns" = sentence-initial But/So/Then/Now/Well/Because in this sample's ASR punctuation.

---

## 3. Measurements

### 3.1 Voice vs bed — summary (median [p10–p90] across clips unless noted) [measured]

| Measure | 2026 (n=12) | 2022 (n=4) | All (n=16) |
|---|---:|---:|---:|
| Speech RMS median (word interiors, dBFS) | **−13.6** [−15.1, −12.7] | −16.1 [−17.1, −13.4] | −13.7 |
| Word-level RMS spread p10–p90 (dB; delivered mix) | 5.48 [4.98, 6.01] | 6.96 [5.61, 8.57] | 5.60 |
| Strict gap floor, clip median (dBFS) | **−30.8** [−35.5, −27.4] | −35.0 [−39.2, −32.0] | −31.4 |
| Gap floor below speech median (dB) | **15.8** [13.0, 21.7] | 18.1 [16.1, 25.2] | 16.8 [13.5, 22.0] |
| Gap-floor spread p90−p10 within clip (dB) | 8.2 [2.7, 15.5] | 8.3 [7.2, 13.6] | 8.3 [3.1, 15.8] |
| Gaps with floor > −45 dBFS | 100% (12/12 clips; 78/78 gaps) | 90% median (16/18 gaps) | — |
| Gaps with floor > speech − 30 dB | 77/78 = 98.7% | 16/18 = 88.9% | — |
| Floor bass 90–250 Hz (dBFS) | −37.6 [−41.5, −32.5] | −50.3 [−64.8, −44.6] | −39.6 |
| Floor mid 250–2000 Hz (dBFS) | −36.3 [−41.0, −33.1] | −46.8 [−54.4, −33.7] | −36.9 |
| Floor high 2–8 kHz (dBFS) | −45.9 [−54.7, −41.8] | −66.9 [−78.3, −64.0] | −50.5 |
| Floor sub-60 25–60 Hz (dBFS) | −46.6 [−51.1, −35.3] | −64.5 [−65.3, −43.0] | −47.2 |
| Floor sub-60 minus speech sub-60 (dB) | −4.3 [−9.1, +0.6] | −15.1 [−16.9, −3.2] | −5.6 |
| Whole-gap RMS (dBFS) | −19.0 [−25.5, −16.9] | −20.1 [−21.7, −18.6] | −19.4 |
| Whole-gap RMS below speech (dB) | 5.55 [3.36, 10.30] | 3.12 [2.68, 7.73] | 5.33 |
| Speech bass / mid / high bands (dBFS) | −17.6 / −19.5 / −26.0 | −20.8 / −19.6 / −30.2 | −17.8 / −19.5 / −26.5 |

**Pooled over all 78 long 2026 gaps** (not clip medians): floor p10/p50/p90 = **−37.5 / −31.3 / −22.9 dBFS**; relative to that clip's speech median **−24.0 / −17.6 / −8.6 dB**; 11.5% of gaps > speech−10 dB; 34.6% > speech−15 dB; minimum floor over all 2026 gaps −44.1 dBFS (`8H_kI3jisUc`), i.e. no long-gap floor is digital silence. **[measured]**

**How to read this.** **(a)** 15.8 dB is the distance between two RMS statistics of the delivered mix (median word-interval RMS vs 20th-percentile pause-frame RMS), not an LUFS/LKFS difference and not a stem ratio. **(b)** "Wall-to-wall" here means the pause floor is active in 100% of long 2026 gaps and sits 27 dB above the file's final fade floor; it does **not** prove a single continuous music cue is playing under every word. **[interpretation]** **(c)** Some clips are clearly lower-bed than others (`zHEC3ojOCA0` 21.9 dB below speech; `Wan3zZ2efH0` 22.1; `ku7gilLtrM8` 19.9; `8H_kI3jisUc` 18.8) while others have a loud low-end/ambience floor (`HPz6XuudIVo` 12.8; `mCQOfy300tw` 12.5; `rQ64SjmogKg` 14.2). **[measured]** **(d)** The sub-60 Hz result suggests some clips carry a near-constant low-frequency bed or rumble under pauses (e.g. `mCQOfy300tw` packed 25–27 Hz energy, `aMG9oMNiRXg` low/mid floor, `l6wc3_g3phc` floor sub-60 2.2 dB above speech sub-60); subject-matter ambience (underwater, aircraft cabin) and music bass cannot be separated here. **[interpretation]**

**Illustrative spot checks (`scripts/s6_inspect.py`; 100 ms windows): [measured]**
- `Wan3zZ2efH0` 31.75–32.30 s (quiet part of its longest pause, after "ID."): RMS −32.0 dBFS, spectral centroid ~72–400 Hz, FFT peaks at ~123/129/152/252/258/527 Hz (harmonic series around 130 Hz) — tonal/musical low bed, not broadband room hiss.
- `Wan3zZ2efH0` 31.38–31.60 s: RMS −11.3 dBFS, peaks 158–188 Hz plus 357/363 Hz, 120–250 Hz band −11.7 dB; this is the loud low tone right after Whisper's word end — it may be a bass/bed event or a late word tail (word timing caveat); do not cite it as confirmed SFX.
- `qKP5dQVvCfA` 12.00–12.40 s (2022): RMS −27.6 dBFS, 20–60 Hz band −27.8 dB, peaks 18–35 Hz — sub-bass bed.
- `f4maj812xzQ` 7.30–7.48 s (after "hands,"): RMS −14.4 dBFS, 5–8 kHz band −0.8 dB — looks like a loud whoosh but is at the edge of a sibilant-final word; spot spectra show concentrated 5–7 kHz, so treat as word-tail unless auditioned.
- `ku7gilLtrM8` 10.56–10.78 s (after "calories."): RMS −11.8 dBFS, 5–8 kHz −1.9 dB; then 10.84–10.94 s floor RMS −32.8 dBFS, peaks ~50/490 Hz — same pattern: high-frequency edge burst (fricative) over a quiet low/mid bed.
- `HPz6XuudIVo` 25.40–26.70 s (tail): low-frequency ~72 Hz tonal ring-out, RMS decaying from −19.5 dBFS at 25.56 s to −24.7 at 26.44 s and −35.9 at 26.68 s.

### 3.2 Pause delivery and gap structure [measured]

| Measure | 2026 (n=12) | 2022 (n=4) |
|---|---:|---:|
| Gap (≥0.12 s) median / max per clip | 0.345 s / 0.55 s (medians) | 0.31 s / 0.64 s (medians; qKP max 1.46 s) |
| Gaps ≥0.25 s per min | 16.1 [11.3, 18.5] | 13.2 [8.2, 16.7] |
| Gaps ≥0.25 s that follow sentence-final word | 52.2% [40.1%, 69.0%] | 93.8% [56.3%, 100%] |
| Gaps ≥0.25 s followed by sentence-initial core turn | 27.9% [13.3%, 42.9%] | 6.2% [0%, 23.8%] |
| Gap-floor long-gap floor range across clips | smallest per-clip p10 −41.2 dBFS; largest per-clip p90 −17.1 dBFS | −45.9 / −25.2 |
| Time after last word until < −45 dBFS | 0.325 s [0.275, 0.475] (11/12; HPz never) | 0.25 s (only `77gFoiRxHto` reaches it; 1/4) |
| Last 150 ms RMS | −58.0 dBFS [−65.0, −46.3] | −28.9 [−78.7, −21.3] (1/4 quiet) |

**Pause delivery verdict.** **[measured]** Gaps are short, numerous and filled with low-level bed; the clean quietest floor is ~16 dB below speech, but whole-gap energy is only ~5.5 dB below speech because word edges leak into the ASR gap. The tail of the file is the only near-silent region (last 150 ms −58 dBFS median). **[interpretation]** In editing terms: cut the voice so sentences run almost continuously; keep bed under every pause; do not write long dead-air beats — 2026 clips have no pause over 0.96 s and 11/12 longest gaps are ≤0.68 s.

### 3.3 Onset strength, SFX/impact candidates and alignment [measured, with explicit confound]

| Measure | 2026 (n=12) | 2022 (n=4) |
|---|---:|---:|
| Full-mix onset peaks / min | 251.6 [241.7, 260.4] | 248.0 [232.5, 265.0] |
| Onset peaks inside trimmed word frames / min | 200.9 [190.5, 210.5] | 197.2 [174.0, 217.6] |
| Onset peaks in gap centres / min | 6.16 [3.09, 7.69] | 5.00 [1.03, 19.88] |
| Low-150 Hz onset peaks / min | 238.5 [227.0, 245.4] | 243.3 [235.5, 250.0] |
| Low-150 onset peaks within ±0.25 s of sentence boundary | 13.7% [12.1%, 16.6%] | 21.2% [17.6%, 27.5%] |
| Broadband centre-transient candidates | 46 total (5.28/min); per-clip median 3.5 [1.1, 7.8] | 12 total (4.92/min); per-clip 2.5 [1.3, 5.1] |
| "Far" centre candidates (≥0.22 s from both word edges) | **4** total (`Wan` 15.54, `Wan` 23.18, `8H` 10.74, `Gwg` 25.78) | **6** total (all `qKP5dQVvCfA` at 7.36, 10.60, 11.32, 15.80, 19.82, 22.96) |
| Low-150 Hz gap candidates (30–150 envelope peak ≥ floor+8 dB, ≥ speech low-150 median, central trim) | **14** total (1.77/min); 7/12 clips; per-clip median 1.0 [0, 3.0] | **6** total (2.49/min); 3/4 clips |
| — of which follow sentence-final word | 7/14 = 50% | 6/6 = 100% |
| — of which before any turn word (And/You/But/Then/Now/So/Well/Next) | 6/14 = 43% | 0/6 = 0% |
| — at sentence-final or before any turn word | 10/14 = 71% | 6/6 = 100% |
| Median lag: previous word end → LF peak | 0.162 s [0.138, 0.192] | 0.172 s [0.149, 0.552] |
| Median lead: LF peak → next word onset | 0.247 s [0.195, 0.348] | 0.307 s [0.188, 0.407] |

**The confound, stated plainly.** The word timings are not phoneme alignments. In 2026, 11 of 14 LF candidate peaks occur **0.12–0.17 s after the previous word end** (three more at 0.22–0.28 s), and the modal peak is right at the start of the trimmed central window; `Wan3zZ2efH0` 31.58 s, `8H_kI3jisUc` 5.92 s and `l6wc3_g3phc` 20.90 s are indistinguishable from low-frequency voiced decay or the early onset of the next word. The 4 "far" broadband transients do not rescue the case: spot spectra show `Wan` 15.54/23.18 s and `Gwg` 25.78 s are high-centroid (6–10 kHz) fricative tails/onsets, and `8H` 10.74 s is low-mid residual right after "question." The 2022 exception is different: `qKP5dQVvCfA` has 1.0–1.5 s gaps with 2 central low-frequency candidates ≥0.5 s from word edges (7.38 s, 10.55 s; peaks −20.7 and −15.7 dBFS, +5.5/+10.5 dB above its speech low-150 median) — that is plausible real pause music/SFX. The 2026 sample does not contain that kind of clean, central, long-gap event in these 78 gaps.

**What can be claimed about SFX/impacts:**
- [measured] Full-mix onset rate ≈ **252/min** is syllable/speech driven, not a sound-design cue rate; gap-centre onset rate ≈ **6/min**.
- [measured] **Candidate** low-frequency pause peaks: **1.77/min in 2026** (0–9.25/min per clip; 7/12 clips have ≥1), with median placement **0.16 s after a word ends and 0.25 s before the next begins**; **71%** at sentence-final or before a turn word (chance baseline if long gaps are 52% sentence-final / 28% turn-next gives ~65% either — so alignment is only mildly above chance, n=14; not proof of sync).
- [interpretation/unverified] **Confirmed** discrete SFX in 2026 pauses: **0 in this measurement**; plausible upper bound if every candidate is a real cue is ~1.8/min, and a conservative planning figure is **0–1 clear accent per 40 s clip**, at turns/landings. I do not claim Zack videos have no SFX; I claim mixed audio + ASR word timings cannot separate them from speech edges without listening or stems.

**2026 low-frequency candidates (all 14):** `rQ` 10.66 (gone,|her); `Wan` 18.58 (ID.|It), 19.89 (man,|and), 31.58 (ID.|He's); `f4maj` 2.24 (Switch,|and), 11.96 (down,|he), 15.36 (floor,|he), 17.51 (upward,|while); `zHEC` 18.65 (altogether.|But); `8H` 5.92 (grade.|But), 10.74 (question.|When), 14.74 (out.|It); `l6wc3` 20.90 (disaster.|So); `Gwg` 30.07 (darker,|and). **2022:** `28ts` 11.56 (dinky.|It); `qKP` 7.38 (billion.|This), 10.55 (like.|$850.), 11.31 ($850.|Gary), 15.82 ($50.|Mr.); `MMaQ` 14.13 (America.|He).

### 3.4 Music-character proxies and negative results [measured]

| Probe | 2026 (n=12) | 2022 (n=4) | Read |
|---|---:|---:|---|
| `beat_track` tempo on full mix (BPM) | 114.9 [96.5, 128.6] (range 92–144) | 136.4 [129.2, 149.5] | Not interpretable: full mix is speech-syllable driven; values vary clip to clip. |
| Pulse autocorrelation peak (50–200 BPM) | 0.064 [0.053, 0.077] | 0.061 [0.046, 0.074] | Weak; no shared beat grid detectable. |
| H/P dB full mix / word frames / gap centres | −1.53 [−2.26, −0.06] / −1.28 [−2.29, +0.05] / −2.91 [−14.1, +4.3] | −0.51 [−3.39, −0.19] / −0.40 [−3.16, +0.11] / −0.42 [−7.9, +7.5] | Full mix is mildly percussive/noisy; gap centres vary from strongly percussive/noisy (`E3eE` −15.8 dB) to harmonic (`zHEC` +6.9, `28ts` +6.5) — heterogeneous bed textures. |
| Spectral centroid full / speech / gap floor (Hz) | 3668 / 3655 / 2215 | 2304 / 2349 / 2488 | 2026 voice is brighter than 2022; bed floor is darker than speech by ~1.4 kHz. |
| Major/minor key, chord progression, melody, instrument identity | — | — | **Not measured / not reliably measurable** from ~0.3–0.6 s mixed gaps; no chroma-based key claim is made. |

**Tempo / key conclusion.** **[measured negative]** No stable beat or tempo drove the onset envelope in either era; `beat_track` BPM is an artefact of speech rhythm. **[interpretation]** If there is music, it functions as texture/score (sustained low/mid bed, possible swells/accents) rather than a beat-forward track. **[unverified]** actual musical content needs isolated stems and listening.

### 3.5 Intro, outro, loudness [measured]

| Measure | 2026 (n=12) | 2022 (n=4) |
|---|---:|---:|
| Lead before first word | 0.000 s (all 16) | 0.000 s (all 4) |
| First 300 ms RMS (dBFS) / relative to speech | −13.0 / **+0.17 dB** [−1.18, +2.66] | −16.2 / −1.46 dB [−8.62, +2.14] |
| Tail after last word (s) | **0.68** [0.45, 0.98] | 0.44 [0.28, 0.82] |
| Time to quiet < −45 dBFS (s) | 0.325 [0.275, 0.475] (11/12; HPz never) | 0.25 [0.25, 0.47] |
| Tail max 50 ms after +0.25 s minus speech (dB; n=11 2026, n=3 2022) | **−21.0** [−30.4, −14.0] | −15.1 [−53.0, +1.4] |
| Last 150 ms RMS (dBFS) | **−58.0** [−65.0, −46.3] | −28.9 [−78.7, −21.3] |
| End quiet (< −45 dBFS) | 11/12 (exception `HPz6XuudIVo`) | 1/4 (`77gFoiRxHto`) |
| Integrated loudness (LUFS) | **−10.84** [−11.62, −9.55] | −12.57 [−13.45, −10.51] |
| Loudness range LRA (LU) | 7.09 [6.42, 8.32] | 7.10 [6.59, 9.79] |
| Sample peak (dBFS) | 0.0 typically; range −2.01 to 0.0 | 0.0 typically; range −0.22 to 0.0 |

- **[measured]** There is no separate music intro at 0.00 s: audio and speech both begin at 0.00 s, and the first 300 ms is at speech level (2026 median −13.0 dBFS, +0.17 dB vs speech median). No "logo sting" can be separated at the head.
- **[measured]** 2026 endings: after the last word, level hangs ~0.1–0.3 s (residual consonant/bed), then falls below −45 dBFS at ~0.33 s after last word; last 150 ms is −58 dBFS median. The only 2026 clip with substantial content >0.25 s after last word is `HPz6XuudIVo` (tail 1.27 s; tail content max −20.5 dBFS, only 5.9 dB below speech; ~72 Hz tonal ring-out / fade). No subscribe/CTA/logo speech or melodic stinger.
- **[measured]** 2022 endings are more variable and often abrupt/loud: `28ts` tail 0.26 s last 150 ms −26.2; `qKP` tail 0.31 s last 150 ms −31.5; `MMaQ` tail 0.93 s with a mid/low event at 35.96–36.5 s (RMS −16 to −19 dBFS, centroid 236–431 Hz) and last 150 ms −19.2, i.e. ends on sound, not silence. This is an era difference, n=4.
- **[interpretation]** The 2026 tail is a **short natural ring-out/fade**, not a sonic brand device; matching the measured tail length (0.6–0.8 s total with ~0.3–0.45 s fade to < −45 dBFS) matters more than adding a stinger.

---

## 4. Per-clip table [measured]

`Bed floor` = strict median of per-gap 20th-percentile floor (dBFS); `[p10,p90]` = across that clip's long gaps; `Below speech` = speech RMS median − bed floor (dB); `Gap-floor >−45` = fraction of long gaps with floor above −45 dBFS; `LF candidates` = low-150 Hz gap candidates (count, rate/min); `LF at sent/turn %` = % of candidates at sentence-final / before any turn word; `Tempo [pulse r]` = BPM [onset-envelope autocorrelation peak]; `H/P full/gap` = HPSS harmonic/percussive ratio dB; `Tail >0.25s vs speech` = max 50 ms RMS after last word+0.25 s minus speech (dB; negative = below speech). `—` = not available/too short or zero events.

| ID | Era | Speech RMS dB | Bed floor dB [p10,p90] | Below speech dB | Gap-floor >−45 | Whole-gap RMS dB | Gap med / max s | LF candidates (rate/min) | LF at sent/turn % | Onset full/min | Tempo [pulse r] | H/P full / gap dB | LUFS / LRA | Tail s | Tail >0.25s vs speech | Last 150 ms dB |
|---|---|---:|---|---:|---:|---:|---|---|---|---:|---|---|---:|---:|---:|---:|
| `rQ64SjmogKg` | 2026 | −17.1 | −31.4 [−33.1, −29.5] | 14.2 | 1.00 | −26.4 | 0.28 / 0.58 | 1 (1.47) | 0 / 0 | 246 | 118 [0.06] | 1.1 / −1.3 | −15.1 / 7.3 | 0.73 | −19.2 | −69 |
| `E3eEJiceNrY` | 2026 | −13.2 | −30.6 [−31.2, −22.3] | 17.4 | 1.00 | −18.7 | 0.34 / 0.46 | — | — | 261 | 123 [0.07] | −1.9 / −15.8 | −10.0 / 6.4 | 0.59 | −34.8 | −64 |
| `HPz6XuudIVo` | 2026 | −14.6 | −27.5 [−34.9, −22.2] | 12.8 | 1.00 | −17.9 | 0.35 / 0.48 | — | — | 242 | 129 [0.06] | −2.3 / −0.6 | −11.2 / 7.4 | 1.27 | −5.9 | −35 |
| `Wan3zZ2efH0` | 2026 | −13.8 | −35.8 [−38.1, −30.9] | 22.1 | 1.00 | −25.3 | 0.46 / 0.96 | 3 (3.05) | 67 / 33 | 242 | 112 [0.05] | 0.0 / −3.3 | −11.2 / 9.9 | 0.69 | −21.2 | −58 |
| `aMG9oMNiRXg` | 2026 | −12.7 | −27.4 [−33.6, −21.3] | 14.7 | 1.00 | −16.4 | 0.35 / 0.58 | — | — | 256 | 123 [0.06] | −1.7 / −8.4 | −9.5 / 6.5 | 0.57 | −30.4 | −59 |
| `f4maj812xzQ` | 2026 | −13.5 | −28.4 [−37.0, −17.1] | 14.9 | 1.00 | −18.0 | 0.32 / 0.48 | 4 (9.25) | 0 / 25 | 257 | 96 [0.09] | −1.2 / −5.1 | −10.9 / 7.3 | 0.22 | — | −47 |
| `mCQOfy300tw` | 2026 | −13.7 | −26.1 [−26.6, −24.4] | 12.5 | 1.00 | −19.3 | 0.32 / 0.56 | — | — | 258 | 112 [0.07] | −1.6 / 3.8 | −10.8 / 6.3 | 0.72 | −21.0 | −50 |
| `zHEC3ojOCA0` | 2026 | −15.1 | −37.0 [−37.2, −34.6] | 21.9 | 1.00 | −25.5 | 0.33 / 0.44 | 1 (1.68) | 100 / 100 | 242 | 103 [0.05] | −2.6 / 6.9 | −11.7 / 8.4 | 0.57 | −18.4 | −58 |
| `8H_kI3jisUc` | 2026 | −13.5 | −32.4 [−41.2, −25.4] | 18.8 | 1.00 | −21.2 | 0.36 / 0.52 | 3 (3.54) | 100 / 33 | 233 | 123 [0.04] | −0.8 / −2.6 | −10.8 / 7.1 | 0.73 | −14.0 | −65 |
| `ku7gilLtrM8` | 2026 | −12.0 | −31.9 [−33.7, −29.6] | 19.9 | 1.00 | −17.2 | 0.39 / 0.68 | — | — | 248 | 112 [0.07] | −1.4 / −14.7 | −9.0 / 7.1 | 1.01 | −17.0 | −54 |
| `l6wc3_g3phc` | 2026 | −13.2 | −28.0 [−34.0, −26.6] | 14.8 | 1.00 | −19.6 | 0.26 / 0.54 | 1 (1.99) | 100 / 100 | 266 | 92 [0.07] | −2.2 / 4.3 | −9.9 / 7.0 | 0.67 | −30.0 | −64 |
| `GwgYkoaKcGI` | 2026 | −14.3 | −31.0 [−33.8, −24.3] | 16.8 | 1.00 | −16.9 | 0.35 / 0.58 | 1 (1.53) | 0 / 100 | 256 | 144 [0.08] | −1.4 / −3.3 | −11.2 / 6.6 | 0.43 | −26.7 | −46 |
| `28tsWUtJP7U` | 2022 | −17.4 | −36.7 [−40.6, −32.7] | 19.2 | 1.00 | −20.6 | 0.24 / 0.68 | 1 (1.14) | 100 / 0 | 270 | 129 [0.04] | −0.5 / 6.5 | −13.6 / 7.0 | 0.26 | — | −26 |
| `qKP5dQVvCfA` | 2022 | −16.5 | −33.4 [−36.1, −29.2] | 16.9 | 1.00 | −19.5 | 0.92 / 1.46 | 4 (8.53) | 100 / 0 | 228 | 129 [0.07] | −4.6 / −8.1 | −13.0 / 10.9 | 0.31 | −15.1 | −32 |
| `77gFoiRxHto` | 2022 | −12.5 | −40.2 [−45.9, −37.3] | 27.8 | 0.75 | −22.2 | 0.34 / 0.60 | — | — | 253 | 152 [0.08] | −0.5 / −7.3 | −9.8 / 6.4 | 0.57 | −62.5 | −99 |
| `MMaQpXnMaDk` | 2022 | −15.6 | −31.4 [−40.9, −25.2] | 15.7 | 0.80 | −18.2 | 0.28 / 0.60 | 1 (1.64) | 100 / 0 | 243 | 144 [0.06] | −0.1 / 8.0 | −12.1 / 7.2 | 0.93 | +5.5 | −19 |

Notes: (1) `rQ64SjmogKg` is the quietest delivered track (−15.1 LUFS) and the only one whose peak is below −1 dBFS (−2.01); its floor is still 14.2 dB below speech. (2) `f4maj812xzQ` tail 0.22 s is too short for the +0.25 s window. (3) `HPz6XuudIVo` is the only 2026 clip with post-0.25 s tail content above speech−12 dB. (4) All `LF at sent/turn` percentages are over small n (1–4 per clip); treat as description, not stable rate.

---

## 5. Relation to the 2026 story template

1. **Turn architecture.** In this 12-clip 2026 subset, clips carry a median **2.5** sentence-initial core turns (p10–p90 1.1–4.8), first at **7.54 s** (4.65–16.05 s), final sentence starting at **82.9%** of runtime (0.73–0.88) — the same shape as study 01's larger sample (23/24 clips use core turns, mean 2.38). **[measured]** Pauses ≥0.25 s are split ~half sentence-final (52%) and half mid-sentence, with **27.9%** immediately before a core turn word. **[measured]**
2. **Sound design lands at the same joints (weak but consistent).** 2026 LF candidates: **10/14 (71%)** sit at a sentence-final boundary or before a turn word; 7/14 after sentence-final, 6/14 before a turn/connective; per-clip examples `zHEC` "altogether.|But" (18.65 s), `l6wc3` "disaster.|So" (20.90 s), `8H` "grade.|But" (5.92 s) and "question.|When" (10.74 s). The other 4 are at commas mid-sentence (`f4maj` ×4). Because candidate timing medians are anchored 0.16 s after word ends, this is **suggestive of low-end turn punctuation**, not proof of intentional SFX sync. **[measured/interpretation]**
3. **Bed swell on turns/payoff is plausible but not isolated.** The distribution of gap floors is right-skewed: most long gaps floor −31 dBFS, but p90 floor is −22.9 dBFS and 11.5% are within 10 dB of speech. Several of the high-floor long gaps are at sentence/turn joints in the strict set: `mCQOfy300tw` 18.60–19.02 s "first.|Then" floor −26.2 dBFS and 24.18–24.68 s "next.|Now" −26.1; `HPz6XuudIVo` 17.22–17.64 s "throat.|And" −23.3 and 19.14–19.62 s "walls,|some" −21.7; `aMG9oMNiRXg` 4.38–4.90 s "forward,|slamming" −17.3 (median −12.1, i.e. filled at speech level). Without stems/listening I cannot say whether those are musical swells, impacts, or early word onsets / timing artefacts. **[measured/interpretation/unverified]**
4. **2022 contrast supports an era change.** 2022 clips had longer, more sentence-final pauses (median 0.92 s and max 1.46 s in `qKP5dQVvCfA`), far more events far from word edges in `qKP`, and 3/4 ended loud/abruptly; 2026 clips are tighter (max pause median 0.55 s; 11/12 end quiet) with a lower continuous bed and sparser candidates. This matches studies 01–03's move from 2022 talking-head/archive to 2026 continuous vertical short — but n=4 in 2022 and view counts are age-confounded. **[measured/interpretation]**
5. **What this means for a clone.** The sound signature of the 2026 format is **not** "a loud music track with a hit on every cut". It is (a) a **continuous quiet low/mid bed** that never drops out under speech, (b) **short turn pauses** with bed still present, (c) occasional **low-frequency lifts/accents at turns/landing** (candidate rate ~1.5/min), plannable conservatively as 1 baseline accent + 1 optional second accent per ~45 s, and (d) a **quick quiet fade after the last word**, no CTA sting. **[interpretation/proposal]**

---

## 6. What cannot be determined without listening or stems

- **Identity and content of the bed:** whether pause-floor energy is licensed/library music, original score, ambient SFX, voice reverb tail, or sum of these; no source separation (Demucs/torch unavailable; local-only rule) and no listening. **[unverified]**
- **Music level *under speech*:** the measured 15.8 dB is pause-floor RMS vs speech RMS; if the bed is ducked or absent under words, the in-speech music-to-voice ratio differs. A stem measurement is required for any LUFS/LKFS statement. **[unverified]**
- **Exact SFX/whoosh count, source, timing to visual cuts or caption/graphic pops:** ASR word timings are ±0.1–0.2 s; my SFX counts are candidates only. I did not align audio to video cuts/graphic events (no frame-accurate event table for these 16 in this pass). **[unverified]**
- **Major/minor, chords, melody, instrumentation, mood:** not reliably recoverable from 0.3–0.6 s mixed gaps (and no key claim is made). **[unverified]**
- **Tempo/groove:** `beat_track` output is speech-driven; no stable pulse was measured (autocorr r≈0.06); whether a non-rhythmic score has implicit tempo is unknown. **[measured negative / unverified]**
- **True peak, limiting, clipping, platform normalization:** only 48 kHz Opus stream sample peaks and an uncertified BS.1770-4 implementation; no certified LUFS/LRA/true-peak meter. **[unverified]**
- **Perceptual/causal effects:** views/retention cannot be attributed to sound design; 2026 sample is 11 clips from one week (20–24 Dec 2026) plus one from 14 Nov; 2022 n=4; ASR punctuation is model-generated. **[unverified]**

---

## 7. Concrete sound-design target for Film 003 [proposal]

*Reference anchors in §7.1 are [measured] from §3; every threshold and cue decision in §7.2–§7.4 is a [proposal] for our 100% hand-coded film (no paid tools/tracks), not a claim that Zack uses these exact sounds.*

### 7.1 Reference-derived mix envelope (measured anchors)

| Parameter | 2026 measured target (median [p10–p90]) | Film 003 target [proposal] |
|---|---|---|
| Speech RMS median (word interiors) | −13.6 dBFS [−15.1, −12.7] | Normalise dry TTS word-interval median to **−13.6 dBFS ±1.0** (or keep house voice level and express bed relative to it) |
| Bed floor in long pauses (≥0.35 s, 20th-pct frames) | **−30.8 dBFS** [−35.5, −27.4]; **15.8 dB below speech** [13.0, 21.7] | **−16 dB ±3 dB relative to speech median** (hard corridor −13 to −22 dB); absolute ≈ **−29.5 to −31 dBFS** at the speech anchor; never dry; gap floor must stay > −45 dBFS (target > speech −30 dB in ≥95% of long gaps) |
| Gap-floor variation across pauses | p90−p10 8.2 dB [2.7, 15.5]; 11.5% of gaps > speech−10 dB | Allow **+4 to +7 dB swell** only at the 1–2 planned accent gaps (to speech−9…−11 dB); keep other gaps within ±3 dB of floor. **House target, not a reference match:** 11.5% of 78 measured long gaps ≈ 9 gaps, so capping at 1–2 is stricter than the reference. |
| Bed spectral balance | floor 2026 medians: bass −37.6, mid −36.3, high −45.9, sub-60 −46.6 dBFS; floor centroid 2.2 kHz vs speech 3.7 kHz | Shape bed low/mid: dominant energy **80–1500 Hz**, gentle roll-off above 4–6 kHz (aim centroid **≈1.8–3.2 kHz**); optional subtle 35–60 Hz drone at about **−46 dBFS** floor level (not louder); no bright hiss |
| Whole-gap RMS (if measuring ASR gaps) | −19.0 dBFS, 5.5 dB below speech (includes edge leakage) | Not a gate; use strict floor above |
| Loudness / dynamics | −10.84 LUFS [−11.62, −9.55], LRA 7.1 [6.4, 8.3], sample peaks hit 0 dBFS | Master **−11.0 ±1.0 LUFS integrated, LRA 6–8 LU, true peak ≤ −1 dBTP** (do not copy 0 dBFS sample clipping); if house −14 LUFS policy governs, keep −14 as labelled house exception and preserve internal bed/voice ratio and tail envelope |
| Tail after last word | 0.68 s [0.45, 0.98]; quiet <−45 dBFS at 0.325 s; last 150 ms −58 dBFS | Align to **05 v2**: last word ends ≈**44.3 s of 44.9 s**; **fade 0.35–0.45 s**, last 150 ms ≤ −50 dBFS; total tail to 44.9 s ≈**0.6 s** (gate 0.55–0.65 s; measured ref 0.45–0.98 s); no logo sting/CTA |
| Intro | lead 0.000 s; first 300 ms ~speech level | Speech + bed start at **0.00 s**; no riser/pre-roll/logo before first word |
| Turn pauses | median 0.345 s; longest ≤0.68 s in 11/12 clips | Follow **05 v2 §4.3**: two storyboarded **0.4 s** pauses — 6.5–6.9 s before "So" (s3 at 6.9 s) and 37.1–37.5 s before landing s10 (37.5 s); no gap >0.8 s, density ≥0.90 |
| Accent/hit budget | candidate LF peaks per-clip median 1.5/min [0, 3.5/min]; pooled mean 1.77/min (14 in 7.9 min), **0 confirmed SFX** | **Baseline: 1 clear low-frequency accent** (≈1.3/min in 44.9 s, below pooled candidate mean 1.77/min) **+ optional second accent** (total 2 ≈2.7/min; above the candidate mean, inside the unconfirmed per-clip p90 3.5/min) **+ optional non-peaking soft sweep**; house design, not "conservative", audition decides; no per-sentence ticks/whooshes |

### 7.2 Score / sound-design plan tied to Film 003's 44.9 s turn architecture (05 v2 timings)

Use the **current 05 v2** turn map (`05-synthesis-film003-rebuild-spec.md` §4.3/§4.7): s1 0–3.6 s; s2 3.6–6.5; **pause 6.5–6.9**; **So** starts s3 **6.9–8.8**; **Because** starts s4 **8.8–15.3**; s5 15.3–20.5; **But** starts s6 **20.5–26.1**; s7 26.1–31.2; **Then** starts s8 **31.2–35.5**; s9 35.5–37.1; **pause 37.1–37.5**; **landing s10 37.5–44.3** (starts at 83.5% of 44.9 s); last word ≈**44.3 s**; tail to **44.9 s**. **[proposal]**

1. **0.00–6.9 s (hook s1–s2 + 0.4 s pause; "So" enters at 6.9 s):** start immediately with a low, dark, slowly moving pad/drone (two detuned saw/triangle-like partials around D2/A2 and D3, gentle LP at ~4 kHz, 0.5–1 Hz tremolo). No attack transient at 0.00 s (it would sit under the first phoneme and could mask onset; measured clips have no intro hit). Bed gain at the floor: **−17 dB rel to speech** during words; in sentence pauses, keep at −17 to −15 dB (no silence).
2. **6.5–6.9 s pause / first turn "So" at 6.9 s — baseline Accent 1:** soft low "boom/body" (sine 48–65 Hz with decay τ≈0.2–0.3 s + low-passed noise thump, peak **−5 ±2 dB relative to speech median**, i.e. about −18.5 dBFS with speech anchored at −13.6). Onset at the sentence-final word end **6.5 s** (or +0.05–0.10 s later), peak ~0.10–0.18 s after onset. **Feasibility rule: the low-frequency decay tail (≤200 Hz) is allowed to ring ~0.2–0.3 s into the first word of "So" after 6.9 s**, sitting under speech and masked/ducked; do **not** require it to finish before the next word in a 0.4 s pause. Simultaneously lift the pad **+3 dB** into the 6.5–6.9 s pause (floor swell to ~−12 dB rel speech) and settle over ~0.4 s into s3. Do not put a high-frequency whoosh here.
3. **8.8–20.5 s (explanation body s4–s5):** keep pad continuous; add a slow filtered-noise "air/room" layer (band 150–800 Hz, very low, modulated 0.1–0.2 Hz) that fades in around the mechanism lines and sits at floor −18 dB rel speech. Introduce a subtle mid swell only if it is not a beat: slow chord change/string-like swell at ~8.8 s (Because) and ~15.3 s (s5), no kick/snare. Nothing bright; reserve the 2–8 kHz band for voice and let bed stay ~20 dB below speech there.
4. **~20.5 s ("But" / price jump, s6 starts 20.5 s; no pause between s5 and s6) — optional Accent 2 (only if audition approves):** low-frequency body/swell, same spectral recipe as Accent 1 but slightly stronger (+1–2 dB; peak about −4 dB rel speech) and longer decay (τ≈0.3–0.4 s; audible ring ~0.5–0.6 s). Because there is **no gap** at 20.5 s, onset at the s5→s6 word boundary (or 0.05–0.10 s before the cut to the cap beat) and let the low-frequency tail **overlap the first ~0.4–0.6 s of s6 under the voice**, with pad automation ducking it if speech intelligibility is affected; alternatively place the optional second accent in the **37.1–37.5 s landing pause** instead. This is the "price cap" body; if the optional second accent is used, the plan becomes 2 clear accents (≈2.7/min — above the measured candidate mean 1.77/min, so it is a house choice, not conservative). Visual sync idea is [proposal], not measured.
5. **31.2 s ("Then" / law, s8 starts 31.2 s):** optional **soft sweep only** — a low-passed filtered-noise rise from 200→1200 Hz over 0.5 s at −11 dB rel speech floor level (no distinct peak) leading into "Then"; keep the law line calm, no triumphant chord. If producers want a third *audible peak* here, do not add it: total 3 clear accents ≈4.0/min exceeds the unconfirmed per-clip p90 candidate rate 3.5/min; only the non-peaking sweep is offered as the optional extra.
6. **37.5–44.3 s landing (s10 starts 37.5 s; last word ≈44.3 s; tail to 44.9 s):** bed resolves gently: open the pad filter slightly (+300–500 Hz) and change/add a consonant interval (e.g. add A2 to the D/A pad) so the bed "lands" without a big hit; optionally a very soft low swell at **~37.5 s** at −10 dB rel speech floor, no peak above −8 dB rel speech (could instead host the optional second accent in the 37.1–37.5 s pause, with low-frequency tail allowed into s10). After the last word (**≈44.3 s**), release pad over **0.35–0.45 s** with fade to < −50 dBFS in final 150 ms, reaching the 44.9 s end point; **no end sting, no logo chime, no additional CTA bed**. End on the kitchen/bill image + final caption per 05 §0 finding 11.
7. **No beat grid, no key claim.** Use free-time ambient pad/score (no tempo), because the reference shows no measurable beat (r≈0.06) and 2026 pauses are 0.35–0.55 s. A modal open-fifth (no major/minor third) avoids an unmeasured key claim; this is a house compositional choice. **[proposal]**
8. **Do not add high-frequency whooshes/sizzles unless auditioned.** The 6–8 kHz bursts I measured at gap edges were sibilant tails; a 6–8 kHz whoosh in Film 003 would sit where voice sibilants already are and risk masking. If a transition whoosh is wanted, keep it **≤2 kHz low-passed**, short (0.12–0.2 s), and at least −14 dB below speech; prefer a low-mid swell instead. **[proposal based on measured sibilant collision risk]**

### 7.3 Hand-coded numpy/scipy recipe (no external assets)

- Work at 48 kHz stereo. Build a `s6_score.py` (or extend `audio/` pipeline) with:
  - **Pad:** sum of sines/saw partials at chosen scale degrees (e.g. 73.4 Hz D2, 110 Hz A2, 146.8 Hz D3 + slight detune ±0.15%), per-partial amplitude envelopes 0.8–1.5 s attack, 0.5 s release, 0.08–0.15 Hz slow LFO on filter cutoff; 2nd-order Butterworth low-pass around 3.5–5 kHz (scipy.signal.sosfilt); gentle stereo width via tiny L/R delay or panning (measured tracks are stereo; ch correlation not reported here, but mono-compatible is safest).
  - **Sub/rumble:** optional 40–55 Hz sine layer at 25–30 dB below pad RMS (floor contributes ~−46 dBFS sub-60; do not exceed speech sub-60).
  - **Accents:** 48–65 Hz sine with exponential decay τ≈0.12–0.18 s, plus low-passed (≤300 Hz) noise burst with 20 ms attack / 0.3 s decay; soft-clip or tanh to avoid popping; no sample assets.
  - **Mix automation:** read the final voice timeline from `src/timeline.ts`/`script.json`; define speech-active mask from real TTS word timings (or audio VAD); apply bed gain automation keyed to the 05 v2 intervals: bed floor −17 dB rel speech in words; pause swell +3–5 dB in the two 0.4 s pauses (6.5–6.9 s and 37.1–37.5 s); release before next word; duck the bed/noise layers to avoid masking (a simple gain envelope from word mask with 40 ms attack/80 ms release, no pumping). Keep the 48–65 Hz accent tail separate from the broadband duck (or duck only >200 Hz sidechain) so the low-frequency accent can legally ring ~0.2–0.3 s into the following word without pumping the whole pad.
  - **Master:** sum voice + bed, limiter/soft clip only if needed; measure integrated LUFS/LRA with the same BS.1770-4 code; target −11 ±1 LUFS, TP ≤−1 dBTP; check speech median ≈−13.6 dBFS and gap floors.
- **Acceptance gates after render** (run the same feature extractor on the final **44.9 s** master; values in brackets are targets, not reference law):
  1. `lead_s = 0.000`; first 300 ms RMS within −2 to +2 dB of speech median.
  2. Long-gap (≥0.35 s) floor median **15.8 dB below speech** (pass 13–22 dB; in the rebuild this applies to the two 0.4 s pauses and any sentence-boundary gaps ≥0.35 s); 100% of long gaps floor > −45 dBFS; at least 90% > speech−30 dB.
  3. **House targets (not a reference match):** pooled long-gap floor p10–p90 spread ≤ ~12 dB unless deliberate accent swells; **at most 1–2 planned accent/swell gaps > speech−10 dB**. The measured reference had 11.5% of 78 long gaps ≈ 9 gaps above speech−10 dB, so a 1–2 cap is stricter house policy, not "matching 11.5%"; only planned accent gaps may exceed speech−10 dB.
  4. Bed spectral centroid between 1.8–3.2 kHz (if measured like reference); bass/mid/high balance matching the direction of §3.1 (high at least ~8 dB below mid).
  5. Tail after last word **0.55–0.65 s** (05 v2: last word ≈44.3 s, end 44.9 s; measured reference 0.68 s [0.45–0.98]); time to <−45 dBFS ≤0.45 s; last 150 ms ≤−50 dBFS; no post-speech content above speech−12 dB after +0.25 s (unless a deliberate HPz-style ring-out is signed off).
  6. Integrated loudness −11 ±1 LUFS, LRA 6–8 LU, true peak ≤−1 dBTP (or house −14 LUFS with this relative envelope).
  7. Accent audit (house): **baseline 1 clear low-frequency cue; max 2** (optional second at 20.5 s or 37.5 s) **+ optional non-peaking sweep at 31.2 s**; each clear accent peak −3…−7 dB rel speech; onset at sentence-final word end or +0.05–0.10 s later, peak +0.10–0.18 s after onset, decay τ≈0.2–0.3 s (0.35–0.6 s to inaudible); **tail may ring into the following word under voice** (not constrained to finish inside a 0.4 s pause or across the no-gap 20.5 s s5→s6 boundary); no accent within 0.3 s of a fricative-heavy word onset if it adds >2 kHz energy.
  8. Human audition gate: a listener confirms bed does not mask consonants / numbers ("$28.92", "$337.83", "$29.4B", "PJM", "13 states") and that the planned accent(s) (1 baseline, optional second/sweep) read as punctuation, not advertising stingers. Metrics cannot sign off musicality; this is the same audition requirement as 02 §7.

### 7.4 Where these numbers conflict with old plans

- Old `power-bill/BRIEF.md` and old third-party "19 LU below voice" / house loudness: our measurement is **not** 19 LU; the pause-floor RMS target is 15.8 dB below speech, and delivered reference loudness is about −11 LUFS (2026). If house policy mandates −14 LUFS, keep it as a labelled house choice and preserve relative bed/voice and tail targets; do not present −14 as Zack-measured. **[proposal]**
- Old "add a music bed + hit points on every cut" intuition: measured 2026 evidence supports **continuous quiet bed + sparse low-end turn accents (baseline 1, optional 2 in 44.9 s; optional non-peaking sweep) + fast quiet fade**, not dense hits; the SFX count is unverified and even 2 clear accents sit above the measured candidate mean 1.77/min, so keep the baseline to 1 and audition any second. **[proposal]**

---

## 8. Reproduction

- **Scripts (all prefix `s6_`):** `s6_download.py` (download + manifest; original-English guard), `s6_convert_loudness.py` (ffmpeg decode + BS.1770-4 loudness), `s6_verify.py` (faster-whisper WER listen-proxy), `s6_features.py` (all per-clip features), `s6_summary.py` (aggregates + per-clip rows), `s6_report_tables.py` (markdown tables), plus exploratory `s6_explore.py`, `s6_probe*.py`, `s6_inspect.py`.
- **Data:** `data/analysis/s6_features.json` (full per-gap rows, candidates, spectral/onset features), `s6_summary.json` (summary + per-clip compact + derived tail/quiet flags), `s6_loudness.json`, `s6_verify.json`, `s6_download_manifest.json`. Raw audio in `data/raw_s6/` was deleted after feature extraction per brief; rerun `s6_download.py` + `s6_convert_loudness.py` to restore (requires yt-dlp + bundled ffmpeg). `data/raw_s6/` is intentionally left empty.
- **No source study files were modified.** This document is the only narrative output; all analysis artifacts are prefixed `s6_`.

## 9. Bottom line for Film 003

**Build the sound pass as a continuous, quiet, low/mid-weighted ambient score under the whole 44.9 s (05 v2 timeline), present at 0.00 s, sitting about 16 dB (RMS) below speech in the quietest pause frames, with one clear low-frequency turn accent as the conservative baseline at the first turn (onset at the sentence-final word end 6.5 s, "So" at 6.9 s; low-frequency decay may ring ~0.2–0.3 s into "So"), an optional second accent (~20.5 s "But", allowed to overlap the first ~0.4–0.6 s of s6 under voice, or in the 37.1–37.5 s landing pause), and an optional non-peaking soft sweep (~31.2 s "Then"), then a gentle resolve at the landing (s10 starts 37.5 s, last word ≈44.3 s, end 44.9 s) and a fade to near-silence over 0.35–0.45 s after the last word, no CTA/logo sting.** Track delivered loudness near −11 LUFS (LRA ~7; or labelled house exception), keep true peak ≤ −1 dBTP, and do not chase a beat, a key, or a high-frequency whoosh library. Those are **[proposal]** anchored to the **[measured]** 2026 bed/tail numbers; the one thing the evidence does **not** support is claiming an exact music stem level or an exact SFX cue rate — that remains **[unverified]** until stems or human audition.

---

## Revision log

- **Round-2 fixes (25 Dec 2026), touching only this document; no measured numbers changed:**
  - **R2-A1 / R2-B8 (fRB508Qj3eQ wording, §1.1):** replaced "excluding `fRB508Qj3eQ`, which has no narration" with "untranscribed/ASR-failed — a presenter-on-camera clip whose narration is unverified, not proven silent". Matches the round-1 F-A1 relabel; `fRB` remains excluded from the 16-clip sound sample.
  - **R2-A8 / R2-B11 / R2-C4 (stale 05 v1 timings, §7.1–§7.3, §9):** retimed the Film 003 plan from the old 44 s draft to current 05 v2: s1 0–3.6, s2 3.6–6.5, pause 6.5–6.9, So 6.9–8.8, Because 8.8–15.3, s5 15.3–20.5, **But 20.5–26.1**, s7 26.1–31.2, **Then 31.2–35.5**, s9 35.5–37.1, pause 37.1–37.5, **landing s10 37.5–44.3**, last word ≈**44.3 s**, total **44.9 s**. Removed old "But ~23 s", "landing ~39.5 s", "last word ~43.4 s of 44 s".
  - **R2-A8 / R2-B11 (accent timing gate infeasible, §7.2 and §7.3 gates 2/5/7):** replaced "ending ≥0.2 s before next word" with a feasible rule — onset at sentence-final word end (or +0.05–0.10 s), peak +0.10–0.18 s, τ≈0.2–0.3 s; the **low-frequency tail is allowed to ring into the following word under voice** (0.2–0.3 s into "So"; 0.4–0.6 s into s6 for the optional "But" accent where there is no pause). No accent is required to fit inside a 0.4 s pause; gate 2 scope and tail gate (0.55–0.65 s to 44.9 s) aligned to 05 v2.
  - **R2-C3 / R2-B11 (accent budget vs "conservative"; §5, §7.1, §7.2 item 4–5, §7.4, §9):** removed "deliberately conservative"/"top of normal range" spin. The measured pool has 0 confirmed SFX and a candidate mean rate of 1.77/min (per-clip median 1.5/min, p90 candidate 3.5/min). Current proposal: **baseline 1 clear accent (≈1.3/min, below candidate mean) + optional second accent (total 2 ≈2.7/min, above candidate mean, inside unconfirmed p90) + optional non-peaking sweep**; 2-accent version is now explicitly labelled a house choice requiring audition, not conservative.
  - **R2-A8 / R2-B11 (gate 3 "≤2 gaps > speech−10 dB matching 11.5%"; §7.1 and §7.3 gate 3):** restated 11.5% of 78 long gaps ≈ 9 gaps; the 1–2-gap cap is now labelled a **stricter house target**, not a match to the measured 11.5%. Swell row now allows +4…+7 dB only at the 1–2 planned accent gaps, and pool spread is labelled a house target. (Resolved in 05: the 05 stage-5 gate has since been updated to the same planned-swell house-target framing, not a match to 11.5%.)
  - No changes to measured claims: strict bed floor −30.8 dBFS / 15.8 dB below speech (2026), 78/78 gaps > −45 dBFS, loudness −10.84 LUFS, LRA 7.09, tail 0.68 s / last 150 ms −58.0 dBFS, 0 confirmed pause SFX / 1.77/min candidates, 4 far transients, no beat (autocorr 0.064), 2022 contrast and all limits stand as previously written and independently reproduced in Round-2 audits A/B/C.
