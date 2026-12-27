# 15 — Sound QA (`scripts/audio_qa.py`)

> **Film 004+ override (26 Dec 2026).** Automated delivered-track checks are necessary but **not sufficient** for new films. Use `docs/18-film004-shortform-playbook.md` §6: human narrator by default, licensed/recorded music/ambience/foley + licence ledger, human audition each stem/full mix ≥7/10 on phone speaker, earbuds and laptop, default master ≈−14 LUFS integrated / TP ≤−1 dBTP. The −11±1 LUFS / 2026 Zack-format targets in this doc are historical for Film 003; numeric PASS never replaces the audition gate (Film 003 sound was rated 2/10 by the owner despite numeric QA passing).

> **Owner override — 27 Dec 2026 (Film 002).** Film 002 narration is synthetic-local (B2 Qwen3-TTS CustomVoice Aiden) generated locally, so `film002-brief.json` sets `sound.ai_audio: true` with `sound.ai_audio_scope` (synthetic narration only) while `licensed_recorded` stays true and `synth_only` stays false; music, ambience and foley remain licensed/recorded non-AI assets. The audition gate below still applies and is currently open (scores 0 / device flags false). Future films remain human-narrator/no-AI-audio by default unless the owner records a per-film decision.

*Filmcraft docs, 25 Dec 2026. Automated delivered-track sound gate for Film 003 and later films. Targets: `research/2026-12-24-reference-study/06-zack-sound-music-sfx.md` and `05-synthesis-film003-rebuild-spec.md` §7. Numpy mix patterns follow the clean-room reimplementation of the T5-reviewed skill (T5 review reports no licence on that package's own code; no code was copied from it).*

## What it is

`scripts/audio_qa.py` is a standalone Windows-friendly Python 3.11 script (numpy + soundfile + the bundled Remotion ffmpeg). Point it at a rendered MP4 or a WAV mix. It prints a compact PASS/WARN/FAIL table, can write JSON, and exits non-zero on any FAIL.

It checks four things that are easy to lose in post:

1. **Loudness / peak / dynamics** — integrated LUFS, true peak, LRA.
2. **Head** — speech/bed present at 0.00 s, first 300 ms at speech level (no quiet pre-roll, no logo/intro sting).
3. **Tail** — last 150 ms level, total tail length, time to fall below −45 dBFS (no loud ending, no end sting).
4. **Pause bed** — quietest floor inside word gaps vs speech median (pauses are never dry, but the bed stays ~16 dB under speech).

Optional inputs:

- `--words words.json` — word-timing JSON (any nesting of objects with numeric `start`/`end`, or `start_time`/`end_time`; longest valid list is used). Enables true word-gap floors and tail length = file end − last word end.
- `--vo voice.wav` — dry voice stem. Adds voice-only loudness/peak/LRA and VO-vs-mix speech RMS, and improves tail start when word timings are absent.
- `--house-14` — applies the labelled house **−14 LUFS exception** (target −14 ±1 LUFS) instead of the measured-target −11 ±1 LUFS. Without this flag, a −14 LUFS mix is reported as a loudness FAIL with a note that `--house-14` exists.

## Usage

```powershell
# final MP4, loudness/head/tail/dip-proxy bed
python C:\Users\Narwal\Desktop\Filmcraft\scripts\audio_qa.py `
  .\out\power-bill-1080.mp4

# with word timings, dry voice stem, JSON report
python C:\Users\Narwal\Desktop\Filmcraft\scripts\audio_qa.py `
  .\out\film-1080.mp4 --words .\public\words.json --vo .\public\voice.wav `
  --json .\qa\sound-qa.json

# signed house -14 LUFS exception
python C:\Users\Narwal\Desktop\Filmcraft\scripts\audio_qa.py .\public\mix.wav --house-14
```

Other flags: `--ffmpeg PATH` (or env `FFMPEG`), `--min-gap 0.12` (minimum word gap, seconds).

ffmpeg is found automatically: explicit `--ffmpeg` / `FFMPEG`, then the bundled Remotion binary (`node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe`), then `ffmpeg` on PATH. Audio is decoded to 48 kHz mono 24-bit WAV via ffmpeg and read with soundfile (the bundled ffmpeg has no raw `f32le` muxer).

**Loudness backend:** the script uses `ebur128=peak=true` if the selected ffmpeg lists that filter. The bundled Remotion ffmpeg is compiled `--disable-filters` without `ebur128`; in that case the script falls back to ffmpeg `loudnorm=print_format=json` in measurement-only mode (`input_i`, `input_tp`, `input_lra`). The report and JSON name the backend used. This is a fast automated gate, not a certified meter.

## Gates

| Check | Target | PASS | WARN | FAIL |
|---|---|---|---|---|
| Integrated loudness | −11 ±1 LUFS (house exception: −14 ±1) | within ±1 LU of target | — | outside ±1 LU |
| True peak | ≤ −1 dBTP | ≤ −1.0 dBTP | — | > −1.0 dBTP |
| Loudness range (LRA) | 6–8 LU | 6.0–8.0 LU | 5.0–10.0 LU outside 6–8 | outside 5–10 LU |
| Head first 300 ms | within ±3 dB of speech median, first 100 ms not quiet | ≤3 dB and first 100 ms > speech−15 | ≤5 dB and first 100 ms > speech−20 | otherwise |
| Head lead (if words) | speech at 0.00 s | ≤ 0.05 s | ≤ 0.10 s | > 0.10 s |
| Bed floor in pauses | −16 ±3 dB rel speech, corridor −13…−22 | median −19…−13 dB rel, no floor ≤ −45 | inside corridor but outside ±3 | median < −22 or > −10, or any gap floor ≤ −45 dBFS |
| Dry gaps | never below −45 dBFS | 0 gaps ≤ −45 | — | ≥1 gap ≤ −45 |
| Swell gaps | house target at most 2–3 planned swells | ≤3 gaps > speech−10 dB | >3 gaps | — |
| Tail last 150 ms | ≤ −50 dBFS | ≤ −50 | −50…−45 | > −45 |
| Tail length | 0.55–0.65 s | 0.545–0.655 s | 0.45–0.98 s (reference range) | outside 0.45–0.98 s |
| Time to < −45 dBFS | ≤ 0.45 s after last word/speech | ≤ 0.45 s | ≤ 0.60 s | > 0.60 s or never |

Exit code: `0` if overall PASS or WARN, `1` if any FAIL, nonzero on usage/decode errors.

## How the numbers are derived

- **Speech median** — with words: median RMS of each word interior trimmed 15 ms at both edges. Without words: median of active 20 ms RMS frames at or above p95 − 12 dB. (This is an RMS statistic, not LUFS and not a stem ratio.)
- **Pause gaps** — with words: consecutive word pairs with gap ≥ `--min-gap` (default 0.12 s); long gaps are ≥0.35 s. Each gap is trimmed `min(0.14 s, 0.35 × gap)` from both ends (shorter gaps: `min(0.08, 0.25 × gap)`); floor = 20th percentile of 20 ms RMS frames at 5 ms hop inside the trimmed gap. Headline = median over long gaps (falls back to all gaps if none are ≥0.35 s).
- **No word timings** — RMS-dip proxy: pauses are dips of the 20 ms RMS at least 8 dB below speech median (falls back to 6/10/5 dB) lasting ≥ `--min-gap`, with speech-level audio within 0.6 s on both sides. Same trimming and 20th-percentile floor. This is a proxy, not equivalent to the reference word-gap floor; label accordingly.
- **Head** — RMS of the first 300 ms and first 100 ms vs speech median; first word start if words are supplied.
- **Tail** — tail start = last word end (words), else last active 50 ms frame of the dry VO above `vo_speech − 12 dB`, else last active frame of the mix above `speech − 12 dB` (estimated, flagged in output). Last 150 ms = RMS of the final 150 ms. Time to < −45 dBFS = time after tail start until 50 ms RMS stays below −45 dBFS.
- **VO stem (optional, informational rows only, no gates)** — its own loudness/TP/LRA, speech median, mix-minus-VO differences, and estimated last speech time.

## Limitations

- Automated proxies only; no substitute for human audition. The JSON/table says which methods were used.
- No music source separation: the bed is inferred from pause floors of the mix, not measured under words. Music level under speech remains unverified.
- The RMS-dip fallback can mistake intra-sentence dynamics for pauses and cannot see a bed that never dips 8 dB below speech; supply word timings for the real gate.
- Without word timings or `--vo`, tail length is estimated from the mix and will be biased if the bed stays within 12 dB of speech into the fade.
- ffmpeg `loudnorm` measurement vs a certified BS.1770/R128 meter may differ slightly; do not cite the result as a certified measurement.

## Validation run (25 Dec 2026)

Command: `python audio_qa.py <file>` from `Filmcraft\scripts`, plus `--house-14`, `--vo public\stems\voice.wav`, and `--json` variants.

**Old Film 003 MP4** (`projects\remotion\power-bill\out\power-bill-1080.mp4`, 85.63 s) — **overall FAIL** (7 fail, 0 warn by default; 6 fail with `--house-14`):

| Check | Measured | Result |
|---|---|---|
| Integrated loudness | −14.10 LUFS | FAIL vs −11 ±1 (matches house −14; with `--house-14` → PASS, labelled exception) |
| True peak | −1.52 dBTP | PASS |
| LRA | 4.90 LU | FAIL (outside 5–10) |
| Head first 300 ms | −35.9 dBFS (−18.8 dB vs speech −17.1) | FAIL (quiet head / intro gap) |
| Bed floor | −31.5 dBFS, −14.4 dB rel speech, 19 proxy gaps | FAIL because 3/19 floors ≤ −45 dBFS (median level itself sits in corridor) |
| Swell gaps | 1/19 > speech−10 dB | PASS |
| Tail last 150 ms | −59.1 dBFS | PASS |
| Tail length | 4.53 s estimated (mix fallback); 7.38 s when tail start from VO (78.25 s) | FAIL (old long tail) |
| Time to < −45 dBFS | 1.32 s (mix fallback); 4.17 s with VO | FAIL |

**Old `public\mix.wav`** (85.63 s) — **overall FAIL** (7 fail, 0 warn): −14.07 LUFS, TP −1.51 dBTP, LRA 4.80 LU; head −35.8 dBFS (−18.7 vs speech −17.1); bed floor −31.4 dBFS (−14.4 rel speech) with 3/19 dry gap floors ≤ −45 dBFS; tail last 150 ms −59.0 dBFS PASS; tail length 4.52 s estimated (7.38 s with VO); time to < −45 dBFS 1.32 s (4.17 s with VO).

With `--vo public\stems\voice.wav`: VO stem −15.96 LUFS, TP −1.35 dBTP, LRA 3.90 LU; mix − VO = +1.86 LU; speech RMS VO −18.9 dBFS vs mix −17.1 dBFS (+1.8 dB); estimated VO last speech 78.25 s of 85.63 s.

Notes: the old film fails the measured 2026 targets on loudness policy (−14 not −11), LRA, quiet head, dry gaps in the proxy, and especially the long 4.5–7.4 s tail. The bed/gap numbers for this test use the no-word-timing RMS-dip proxy, so treat the 3 dry-gap count as a flag to inspect with real timings, not a reference-grade word-gap measurement. A synthetic 10 s fixture with word timings was also run to validate the word-gap/tail code paths (PASS on head, lead, bed, dry gaps, swell count, last 150 ms, 0.60 s tail, quiet time; FAIL only on deliberately untargeted loudness/TP/LRA).

## References

- `research/2026-12-24-reference-study/06-zack-sound-music-sfx.md` — measured pause bed 15.8 dB below speech, −30.8 dBFS floor, 78/78 gaps > −45 dBFS, −10.84 LUFS, LRA 7.1, 0.68 s tail, no intro/sting.
- `research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md` §7 — Film 003 targets: −11 ±1 LUFS (house −14 exception), TP ≤ −1 dBTP, LRA 6–8, −16 ±3 dB rel speech bed, tail 0.55–0.65 s, last 150 ms ≤ −50 dBFS, < −45 dBFS by ≤0.45 s, ≤2–3 planned swells.
- `research/2026-12-25-tool-review/T5-zack-history-short-skill.md` — numpy mix/ducking patterns and licence caution; clean-room only.
