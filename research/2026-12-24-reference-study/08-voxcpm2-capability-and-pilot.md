# S8 — VoxCPM2 installed capability and small pilot

*Research note, 25 Dec 2026 (study dated 24 Dec 2026). Scope: answer the capability questions left open by the round-1 audit (`audit/round1-C.md`, F-C1…F-C4, F-C12, F-C18) on the installed VoxCPM2 setup, run a small honest pilot, and propose a calibrated voice protocol. Read-only on `power-bill`; writes only under this reference study (`08-…md`, `scripts/s8_*`, `data/analysis/s8_*`, `data/pilot_s8/`).*

**Tags used throughout:** **[measured]** = computed here from files/audio; **[inspected]** = read from installed package source; **[interpretation]** = judgement/extrapolation; **[unverified]** = needs a human or an experiment not run.

---

## 0. TL;DR

1. **Installed:** `voxcpm 2.0.3` (`voxcpm/core.py`, `voxcpm/model/voxcpm2.py`), model snapshot `openbmb/VoxCPM2` (`7936080b…`), torch 2.11.0+cu128, CUDA on RTX 3060 Laptop 6 GB, bf16, 48 kHz output / 16 kHz reference encoding. Standard `from_pretrained` failed in this session on the machine's commit limit; a weight-equivalent streaming loader (`scripts/s8_lean_load.py`) loaded all 577 tensors (0 unknown, 0 missing) + 312 VAE keys and ran generation.
2. **API availability [inspected + measured]:** prompt caching is real and usable, but only on `model.tts_model` (`VoxCPM2Model`), **not** on the `VoxCPM` wrapper: `build_prompt_cache()`, `generate_with_prompt_cache()`, `merge_prompt_cache()`, `generate_with_prompt_cache_streaming()`. The wrapper rebuilds the reference cache on every `generate()` call (≈0.32 s here). Cache rebuild vs prebuilt cache gave the same length and `corr = 0.9999997` (`max|Δ| = 3.1e-5`).
3. **Style tags [inspected + measured]:** there is **no style parser/token**. `(style)` is ordinary text prepended to the target text (paren token ids 1426 / 4532; old L1 style prefix = 7 extra tokens: 13 → 20 tokens). `normalize=True` keeps the parentheses in English. It is soft prompt text only.
4. **Seed determinism [measured]:** **not reproducible.** Same text, anchor, style, seed 1103 twice in one process → 4.16 s vs 4.00 s, waveform `corr = 0.488`, MFCC mean abs diff 1.11. Across fresh processes the same seed gave 3.52 s twice, but one run had `corr = 0.847` vs the other two (`max|Δ| = 0.097`, range 13.7 st vs 4.5 st, voiced 36.4% vs 13.1%); the other two matched to `3.1e-5`. Seed fixes the RNG stream, not the GPU result. A "fixed seed" does not define a reproducible take.
5. **Anchor association [measured, n = 1 per condition]:** old weak `reference.wav` + neutral style produced L1 79.3 Hz / 13.1% voiced and L7 108.7 Hz (range 6.5 st); the cleaner proxy anchor (splice of two old takes, 7.38 s, 153.7 Hz, 68.8% voiced, phrase IQR 0.6 st) produced L1 134.6 Hz / range 12.6 st and L7 156.4 Hz / range 9.9 st / wps 2.74 / voiced 59.2%, with ASR content correct and number ending −3.5 st. **The anchor is the biggest observable lever**; single draws cannot prove causality because generation is nondeterministic.
6. **`merge_prompt_cache` chained chunking [measured]:** works mechanically but **did not stabilise** on the old anchor — chunk 1 came out 2.08 s at 96.6 Hz with range 0.76 st, chunk 2 was 0% voiced (null f0) though ASR recovered it; concat 3.84 s / 9.1% voiced. Combined reference + continuation + transcript ("ultimate cloning") with the proxy anchor produced 3.20 s, 153.7 Hz, range 10.1 st, ASR exact — usable API, wps 3.66 too fast; n = 1.
7. **F-C1 anchor gate:** phrase-median f0 IQR ≤2 st passes **1/24** target clips in my 2 s non-overlapping variant (audit got 2/24; sliding-0.5 s variant 0/24; median 5.5–6.0 st). The mean-vprob ≥0.4 gate is also wrong: the only proxy anchor that produced in-band output had mean vprob **0.027**, and all old TTS files have 0.016–0.079. Drop vprob as a hard gate; replace IQR ≤2 with a gross-instability gate (proposal in §4.1) and add a human-anchor recipe.
8. **F-C2 per-line gates:** the p10–p90 bands are distribution intervals. In the matched 2026 sentence set (n = 103), 78.6% of sentences lie inside each p10–p90 band, so the chance an 11-line film puts *every* line inside *one* feature band is `0.786^11 = 7.1%` (old Film 003 11-line script; the new 10-line draft: `0.786^10 = 9.0%`; 4-line pilot: 38%); across three pitch features it is far smaller. Old chosen lines pass matched f0 band 3/11, range 5/11, std 3/11. Replace "every line in every band" with hard per-take gates + film-level quantile/median gates + explicit small-n rules (§4.2).
9. **F-C4/F-C12 pause metric:** an energy pause detector (`< speech median −25 dB`, ≥0.18 s) finds **0 pauses in 23/24** music/SFX-mixed Zack clips (0/24 in the 0.19–0.31/s band) because the bed masks silence. Applied uniformly it gives old Film 003 chosen takes **11 pauses ≥0.25 s / 64.48 s = 0.171/s** (vs 0.155/s old detector), still below the 0.19–0.31/s target p10. Cross-corpus pause comparison must use the same detector (ASR word gaps, which produced the stored Zack numbers); on raw takes use energy only as a secondary check. Old R5 status should be **FAIL on rate**, not "PARTIAL / pass if aligned".
10. **Still requires listening:** timbre/identity, naturalness, accent, whether "in-band" outputs sound like the same person, and whether the proxy anchor sounds acceptable. No human has heard any output in this pilot.

---

## 1. Installed VoxCPM2: exact facts

All paths under `C:\Users\Narwal\Desktop\projects\remotion\.tts\voxcpm2\.venv\Lib\site-packages\voxcpm\` unless noted.

| Item | Value / file | How known |
|---|---|---|
| Package / version | `voxcpm 2.0.3` (dist-info `voxcpm-2.0.3.dist-info`), Apache-2.0 | [inspected] |
| Model snapshot | `C:\Users\Narwal\.cache\huggingface\hub\models--openbmb--VoxCPM2\snapshots\7936080b41163874f38610f46f438e2c0757f9fd\` (`config.json`, `model.safetensors` 4.58 GB, `audiovae.pth` 377 MB) | [measured] |
| Wrapper class | `VoxCPM` in `core.py`; `from_pretrained(hf_model_id="openbmb/VoxCPM2", load_denoiser=True, …, local_files_only=False, optimize=True, device=None)` | [inspected] |
| Wrapper generate | `VoxCPM.generate(*args, **kwargs)` → `_generate(text, prompt_wav_path=None, prompt_text=None, reference_wav_path=None, cfg_value=2.0, inference_timesteps=10, min_len=2, max_len=4096, normalize=False, denoise=False, retry_badcase=True, retry_badcase_max_times=3, retry_badcase_ratio_threshold=6.0, streaming=False)` | [inspected] |
| Model class | `VoxCPM2Model` in `model/voxcpm2.py`; constructed by `VoxCPM2Model.from_local(path, optimize, training, device, lora_config)` | [inspected] |
| Prompt-cache API | `VoxCPM2Model.build_prompt_cache(prompt_text=None, prompt_wav_path=None, reference_wav_path=None, trim_silence_vad=False)`; `generate_with_prompt_cache(target_text, prompt_cache, min_len=2, max_len=2000, inference_timesteps=10, cfg_value=2.0, retry_badcase=False, retry_badcase_max_times=3, retry_badcase_ratio_threshold=6.0, streaming=False, streaming_prefix_len=4)` → `(wav_tensor, target_text_tokens, pred_audio_feat)`; `merge_prompt_cache(original_cache, new_text, new_audio_feat)`; `generate_with_prompt_cache_streaming(...)` | [inspected + measured] |
| Wrapper cache status | `VoxCPM` has **no** `build_prompt_cache` / `generate_with_prompt_cache`; every `VoxCPM.generate()` call builds a fresh `fixed_prompt_cache` via `tts_model.build_prompt_cache(reference_wav_path=…)` (or prompt/reference) and calls `_generate_with_prompt_cache` | [inspected] |
| Reference encoding | `_encode_wav(wav_path, padding_mode="right", trim_silence_vad=False)`: `librosa.load(wav, sr=16000, mono=True)` → optional `_trim_audio_silence_vad` (top_db 35, max_silence 200 ms) → zero-pad to multiple of `patch_size * chunk_size` = 4 × 640 = 2560 samples (0.16 s) → `audio_vae.encode(x, 16000)` (VAE kept fp32) → reshape `(latent_dim, -1, 4)` → `(T_patches, 4, 64)`. Reference-only mode wraps it in `[ref_audio_start=103, 0…0, ref_audio_end=104]` tokens (`_make_ref_prefix`); text tokens are `text_tokenizer(text)` + `audio_start_token=101`. **No transcript is required** for reference-only cloning. | [inspected] |
| Continuation / combined modes | Reference-only (`reference_wav_path`), continuation (`prompt_text` + `prompt_wav_path`, text = `prompt_text + target_text`, prompt audio left-padded features), combined ("ultimate cloning": both, prompt audio appended after target text and reference prefix). `prompt_text` and `prompt_wav_path` must be given together (ValueError otherwise). | [inspected + measured] |
| Patch / audio scaling | `_encode_sample_rate=16000`, output `sample_rate=48000`; `patch_size=4`, `chunk_size=640` → one audio patch = 0.16 s (ref 9.37 s → 59 patches). | [measured] |
| Max length | `VoxCPMConfig.max_length=8192` tokens context; wrapper `max_len=4096`, `VoxCPM2Model` default `max_len=2000`; effective loop cap `min(int(target_text_token_len * retry_badcase_ratio_threshold + 10), max_len)` (old pipeline: ratio 8.0 → `max_len` 4096 is binding for long text; ≈4096 pat × 0.16 s ≈ 655 s theoretical). README: max sequence 8192 tokens, LM token rate 6.25 Hz. | [inspected] |
| Sampling / seed handling | No `seed` argument and no local `torch.Generator` anywhere in `voxcpm`. `_inference` calls `UnifiedCFM` (`modules/locdit/unified_cfm.py`), which draws `z = torch.randn((b, in_channels, t), device=mu.device, dtype=mu.dtype) * temperature` every step; stop via `stop_head(...).argmax` (`i > min_len and stop_flag == 1`). Randomness is global torch RNG (`torch.manual_seed` + CUDA seed). `retry_badcase` re-enters `_inference` and consumes more RNG. No `torch.use_deterministic_algorithms`. | [inspected] |
| Style handling | README documents style as parenthetical text at start of `text` for voice design / controllable cloning. Code has no style token or parser: parentheses tokenise as normal tokens (`(` id 1426, `)` id 4532); old L1 style prefix adds 7 tokens. `TextNormalizer` (English) preserves parentheses; for Chinese its `remove_bracket` strips them. `tts_takes.py` prepends `({style}) {text}` with `normalize=True`. | [inspected + measured] |
| Normalizer | `voxcpm/utils/text_normalize.py::TextNormalizer.normalize`: `clean_text` → wetext `Normalizer(lang="en")` → `spell_out_number` (inflect). Sample inputs (styled/plain/number line) passed through unchanged in my probe. | [measured] |
| Device / dtype | torch 2.11.0+cu128, CUDA available, NVIDIA GeForce RTX 3060 Laptop GPU, torch reports 6441 MB VRAM; bf16 model (`config.dtype=bfloat16`), VAE fp32. Old pipeline wraps load in bf16 default dtype, `load_denoiser=False`, `local_files_only=True`. | [measured] |
| Actual old-pipeline call | `text=f"({style}) {line['text']}"` (style from `script.json` `delivery.style`), `reference_wav_path=…/references/narrator-discovery/reference.wav`, `cfg_value=2.0`, `inference_timesteps=20`, `normalize=True`, `denoise=False`, `retry_badcase=True`, `retry_badcase_max_times=3`, `retry_badcase_ratio_threshold=8.0`; seed `1100 + li*100 + take`; then `tts_takes.trim_silence()` (RMS peak-relative threshold, keep 0.08 s, cap pauses 0.55 s). | [inspected] |

**Load blocker encountered [measured]:** the standard `VoxCPM.from_pretrained(...)` failed repeatedly in this session at model construction with `DefaultCPUAllocator: not enough memory: you tried to allocate 8388608 bytes` / `OSError: The paging file is too small for this operation to complete. (os error 1455)` when copying the 4.58 GB state dict into the 4.96 GB model (machine commit was 18.4 / 25.5 GB used by other sessions before our process started; pagefile 9.9 GB). This is an environment memory-commit failure, not a package bug. Workaround for the pilot: `scripts/s8_lean_load.py::load_voxcpm_lean()` constructs the same `VoxCPM2Model` under bf16 default dtype, moves it to CUDA first, then streams `model.safetensors` tensor-by-tensor from a header+seek reader and copies to GPU params, then copies `audiovae.pth` into `audio_vae`; returns a `VoxCPM` shell with `tts_model`, `text_normalizer=None`, `denoiser=None`. Verified: 577/577 safetensors tensors (4580.0 MB), 0 unknown, 0 missing non-VAE keys, 312 VAE keys, load 45–80 s. A direct `safe_open(...).get_tensor()` after CUDA init crashed with `0xC0000005` on this torch/Windows build, hence the explicit reader. VRAM measured: 5360.6 MB allocated after load, **6214.3 MB peak** of 6441 MB reported → essentially no headroom on the 6 GB 3060; concurrent GPU work would OOM. The README's nominal requirement is ~8 GB VRAM. Note also `scripts/coverage.py` shadows numba's `coverage` package when the scripts dir is on `sys.path`; all `s8_*` scripts remove it from `sys.path` first.

---

## 2. Seed determinism test [measured]

All calls: old anchor `reference.wav`, same text, `cfg_value=2.0`, `inference_timesteps=20`, `normalize=True`, `retry_badcase=True` (max 3, ratio 8.0), `torch.manual_seed(seed)` + `torch.cuda.manual_seed_all(seed)` before each call — exactly the old `tts_takes.py` seeding.

| Pair | Text / style | Samples (a / b) | Duration (s) | Exact | max\|Δ\| | corr | MFCC mean cos | Note |
|---|---|---:|---:|---|---:|---:|---:|---|
| A1 vs A2, same process | L1, old style, seed 1103 | 199 680 / 192 000 | 4.16 / 4.00 | no | 0.360 | **0.488** | 0.077 | both ASR exact; f0 101.7 vs 106.2 Hz; range 12.3 vs 5.5 st; dyn 15.1 vs 22.4 dB |
| A1 (old trim) vs stored `L1_t3_s1103.wav` | same old call as original pipeline | 191 241 / 184 155 | 3.98 / 3.84 | no | 0.304 | 0.466 | — | old take not reproduced either |
| B pilot vs B fresh2 (different process) | L1, neutral `(calm, conversational)`, seed 1103 | 168 960 / 168 960 | 3.52 / 3.52 | no | 3.05e-5 | 0.9999997 | 0.0000 | near-identical |
| B fresh1 vs B fresh2 / pilot | same | 168 960 / 168 960 | 3.52 / 3.52 | no | 0.097 | **0.847** | — | same duration; range 13.7 vs 4.5 st, std 5.3 vs 1.8, voiced 36.4% vs 13.1% |
| Cached H vs wrapper B | L1, neutral, seed 1103 | 168 960 / 168 960 | 3.52 / 3.52 | no | 3.05e-5 | 0.9999997 | 0.0000 | cache path equivalent |
| Cache reuse I vs wrapper F | L7, neutral, seed 1103 | 276 480 / 276 480 | 5.76 / 5.76 | no | 3.05e-5 | 0.9999999 | 0.0000 | reuse is stateless/equivalent |

**Reading:** the seed does not give bitwise or even take-level reproducibility. Two identical calls can land on a near-identical waveform (3e-5) or diverge materially (corr 0.85, same length; or corr 0.49 and different length). Plausible causes: nondeterministic bf16 GPU kernels / accumulation order and the autoregressive stop decision; `retry_badcase` adds another path. Cross-dtype/CPU/hardware reproducibility was not tested [unverified]. **Consequence:** "generate again with the same seed to reproduce a take" is invalid; any reroll is a new stochastic draw and must be treated as a candidate, not a replay.

---

## 3. Anchor measurements and capability pilot

### 3.1 Anchor candidates [measured] (`data/analysis/s8_anchors.json`)

Estimator: 16 kHz mono (librosa), trim 35 dB for pyin (65–350 Hz, frame 2048, hop 512); `voiced%` and `mean_vprob` = fraction of pyin frames voiced / mean voicing probability on the trimmed signal; phrase IQR = IQR of per-2 s-block median f0 (semitones, non-overlapping; blocks with <4 voiced frames are discarded, the final <2 s remainder is ignored, and an anchor gate requires ≥3 valid blocks — if fewer, do not pass/record longer); gaps = frame RMS < (speech median −25 dB) ≥0.22 s inside the clip; RMS dBFS on full file.

| Candidate | Source | Dur s | f0 med Hz | Phrase IQR st | Voiced % | Mean vprob | Max gap s | RMS dBFS |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| old `reference.wav` | `narrator-discovery/reference.wav` | 9.37 | 181.2 (p10 95.3, p90 238.1) | **7.15** | **24.8** | 0.067 | 0.63 | −35.8 |
| `ref_0_2p5.wav` | ref trim 0–2.5 s (moon opening) | 2.50 | 99.1 | n/a (1 block) | 24.7 | 0.043 | 0 | −33.9 |
| `ref_5p2_6p5.wav` | ref trim 5.2–6.5 s ("it was back") | 1.30 | 129.3 | n/a | 58.3 | 0.098 | 0 | −36.2 |
| `ref_6p9_9p37.wav` | ref trim 6.9–9.37 s | 2.47 | 226.3 | n/a | 52.7 | 0.157 | 0 | −38.7 |
| `take_L2_t1_s1201.wav` | old raw take | 4.80 | 159.6 | n/a (2 blocks) | 63.2 | 0.033 | 0.31 | −31.4 |
| `take_L4_t1_s1401.wav` | old raw take | 2.40 | 148.5 | n/a (1 block) | 79.7 | 0.026 | 0 | −32.3 |
| `take_L9_t3_s1903.wav` | old raw chosen L9 | 7.04 | 143.4 | **1.95** | 39.8 | 0.018 | 0 | −35.5 |
| `take_L11_t3_s2103.wav` | old raw take | 6.40 | 112.8 | 2.05 | 74.9 | 0.049 | 0.47 | −31.7 |
| **`anchor_proxy_splice_L2t1_L4t1.wav`** | L2_t1 (4.80 s) + 0.18 s silence + L4_t1 (2.40 s) = 7.38 s; old clone voice, **TTS-derived splice, not human** | 7.38 | **153.7** | **0.60** | **68.8** | 0.027 | 0.58 | −31.8 |

The splice was used only as a *cleaner-anchor proxy* to test whether anchor quality moves outputs; it is not a proposed production anchor (it is two different old generations spliced; identity/timbre seam unverified by ear). Single-take `take_L9_t3` is an alternative proxy (IQR 1.95, 39.8% voiced, no gaps). The old reference's multi-pitch failure reproduces (99 / ~129 / ~226 Hz regions; overall IQR 7.15 st; 24.8% voiced). Note my energy-gap detector does **not** reproduce the audit's >1 s "dead gap" on the reference (max 0.63 s with median−25 dB); the dead gaps are visible under a low absolute-RMS threshold, so the two measures are detector-dependent and not contradictory. Gap length is not a gate item; the reference still fails on voiced% and phrase IQR, so threshold details must be fixed in the protocol (§4.1).

### 3.2 Pilot conditions and outputs [measured] (`data/analysis/s8_pilot_metrics.json`)

Conditions: **(a)** old anchor + old per-line style, **(b)** old anchor + neutral single style `(calm, conversational)`, **(c)** proxy anchor + same neutral style, **(d)** old anchor + no style. All seed 1103, cfg 2.0, timesteps 20, normalize True, retry True. Texts: L1 "Your power bill is going up. AI is part of why." and L7 "In PJM, reserve power cost twenty-nine dollars a megawatt-day for the year starting June twenty twenty-four." Only **one draw per condition** (plus repeats of A/B), so differences are not causal attributions.

Target envelope for comparison (2026 Zack, n = 24; clip p10–median–p90): f0 median 125.9–154.2–175.4 Hz; range 13.82–15.57–18.40 st; std 5.40–5.96–6.98 st; wps 2.67–2.84–3.10; RMS dyn 12.59–14.20–16.47 dB; matched sentence p10–p90: f0 121.6–200.2 Hz, range 7.83–16.11 st, std 3.80–6.28 st; delivered-track voiced% p10/median/p90 27.2 / 37.4 / 51.0 (music-mixed, not directly comparable to dry TTS pyin voiced%).

Voice estimator identical to `scripts/analyze_our_voice.py` (16 kHz, trim 35 dB, pyin 65–350, frame 2048, hop 512; RMS frame 1024 hop 256, dynamic = p90−p10 of speech frames > p90−30 dB). ASR: faster-whisper `small.en` CPU int8, beam 5, word timestamps.

| Output | Text | Condition (anchor / style) | Dur s | wps | f0 med Hz | Range st | Std st | Voiced % | Mean vprob | Dyn dB | ASR (sim) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A | L1 | old / old L1 style | 4.16 | 2.96 | 101.7 | 12.33 | 4.12 | 41.0 | 0.013 | 15.1 | exact (1.00) |
| A_repeat | L1 | old / old L1 style | 4.00 | 3.02 | 106.2 | 5.52 | 3.00 | 37.4 | 0.016 | 22.4 | exact (1.00) |
| B | L1 | old / neutral | 3.52 | 3.24 | 79.3 | 4.51 | 1.78 | **13.1** | 0.014 | 20.4 | "…up, AI…" (1.00) |
| C | L1 | proxy / neutral | 3.68 | 3.44 | **134.6** | **12.58** | **4.53** | 28.7 | 0.037 | 15.6 | exact (1.00) |
| D | L1 | old / none | 3.36 | 3.54 | 80.5 | 4.16 | 1.63 | 35.7 | 0.014 | 17.2 | exact (1.00) |
| H | L1 | old / neutral, prebuilt cache | 3.52 | 3.24 | 79.3 | 4.51 | 1.78 | 13.1 | 0.014 | 20.4 | same as B (corr 0.9999997) |
| E | L7 | old / old L7 style | 6.24 | 3.19 | 97.4 | 8.94 | 3.44 | 84.0 | 0.086 | 14.1 | 0.765 (see note) |
| F | L7 | old / neutral | 5.76 | 3.32 | 108.7 | 6.46 | 2.68 | 97.2 | 0.075 | 13.2 | 0.706 ("And PJM…") |
| G | L7 | proxy / neutral | 7.36 | **2.74** | **156.4** | **9.88** | **3.75** | **59.2** | 0.076 | **12.6** | 0.706 ("costs $29…") |
| I | L7 | old / neutral, reused cache | 5.76 | 3.32 | 108.7 | 6.46 | 2.68 | 97.2 | 0.075 | 13.2 | same as F (corr 0.9999999) |
| J1 | L1 sentence 1 | merge chain chunk 1, cached, seed 1103 | 2.08 | 3.61 | 96.6 | 0.76 | 0.35 | 18.9 | 0.029 | 21.1 | exact (1.00) |
| J2 | L1 sentence 2 | merge chain chunk 2 (merged cache) | 1.76 | 3.72 | **null** | — | — | **0.0** | 0.011 | 19.9 | exact (1.00) |
| J concat | L1 | J1+J2 | 3.84 | 3.15 | 96.6 | 0.76 | 0.35 | 9.1 | 0.020 | 20.1 | exact (1.00) |
| K | L1 | proxy / combined ref+continuation+transcript, seed 1103 | 3.20 | 3.66 | **153.7** | **10.08** | 3.47 | 30.5 | 0.029 | 16.6 | exact (1.00) |

ASR raw word similarity for L7 is a **format artifact**: ASR writes "$29 a megawatt day … June 2024"; all three L7 outputs carry the correct content. E: "In PJM, reserve power cost $29 a megawatt day for the year starting June 2024." F adds "And" at the start; G says "costs" for "cost". No PJM→"3DJM" error occurred in the pilot. The L7 ASR is 0.765 / 0.706 / 0.706 raw; after number formatting normalisation all are essentially content-correct with ≤1 function-word/morphology edit (needs a defined normaliser before gating; §4.2).

**Bands met (n = 1 draws):**
- **A/B/D/E/F (old anchor):** all f0 medians 79–109 Hz, below the 125.9–175.4 band (A at −7.2 st vs target median, B at −10.9 st, E at −7.5 st); range/std mostly far below matched p10 (B 4.5/1.8; E 8.9/3.4; F 6.5/2.7). E has high voiced (84%) and good dynamics but wrong pitch.
- **C (L1, proxy neutral):** f0 134.6 in clip p10–p90; range 12.58 in matched p10–p90; std 4.53 in matched; dynamics 15.6 in clip p10–p90; wps 3.44 above clip p90 (within sentence p10–p90 2.55–3.66); voiced 28.7% would trigger the old "<30% warn", not the <15% fail.
- **G (L7, proxy neutral):** f0 156.4 in clip band; wps 2.74 in band; dynamics 12.6 in band; range 9.88 / std 3.75 inside matched bands; voiced 59.2%; number ending −3.5 st (target number last-word median −4.82, p10 −10.24, p90 −0.35) passes the old "≤−3.0 / ≥60% fall" target on this single sentence; number token "$29" +1.7 st above clip median (target mean +3.28), duration 0.70 s (target mean 0.427 s). Good on 5/6 headline measures for one draw.
- **K (L1, combined mode):** f0 153.7, range 10.1, std 3.47, voiced 30.5%, dynamics 16.6; wps 3.66 at sentence p90 (too fast, 3.20 s for 8 words); ending on "up." **+9.7 st rise** (declarative target median −2.2; one draw); one unified energy pause 0.37 s (rate 0.312/s).

**Ending and number diagnostics (word-timestamp aligned) [measured]:**
- L1 last-word Δ: A −4.72 st, A_repeat −1.00, C −0.55, D −0.8 (two sentences), K +9.70. B/H/J gave no valid last-word contour (too few voiced frames). Target declaratives: median −2.20 st, 61.9% fall ≥1 st, 23.8% rise ≥1 st. Pilot spans both directions → not controllable by prompt; evaluate on film-level n only.
- L7 last-word Δ: E −2.7 st, F −1.9, G −3.5 (target number median −4.82). Number token `$29`: E +3.3 st / dur 0.70 s; F +2.71 st / 0.62 s; G +1.70 st / 0.70 s (ASR merges "$29"; `megawatt`/`day`/`2024` were also flagged by the crude number-token detector, so treat per-token means as diagnostic only; script text + forced alignment is the right basis).
- Unified energy pauses in pilot (short lines, 0–1 internal pause each): A 0.67 s, A_repeat 0.70, B/H 0.54, C none (old detector found 0.16 s), D 0.42, K 0.37, J 0.54; L7 outputs none. Too few events for rate gates.

**What worked:** reference-only cloning produces intelligible 48 kHz speech from short 11–16-word prompts (L1 = 11 words, L7 = 16 words) in 15–39 s per call on the 3060 (standard RTF = compute/audio ≈ 4.3–6.8, i.e. ~4–7× audio duration compute; throughput ≈ 0.15–0.23 audio-seconds per compute-second); ASR content exact for L1; cache build/reuse works; combined reference+continuation mode works; clean proxy anchor shifted outputs into the target band.

**What failed / caution:** same-seed replay; old anchor outputs below band / under-voiced; old-reference merge chaining produced a 0%-voiced chunk; wps/dynamics/ending not controlled by prompt; one-call full ~44–65 s script not tested (estimated ≈3–5 min compute at the measured per-second rate, but context/stop and consistency unverified); pure continuation-only mode not tested; CPU/GPU cross-check not run; listening not done.

---

## 4. Audit-C findings evaluated and calibrated protocol

### 4.1 F-C1 — anchor gate calibration and recipe

**Phrase-median IQR on the 2026 target (24 narrated clips, stored `audio.f0_series_hz` at 0.128 s, voiced samples only, 2 s windows, ≥4 voiced samples/window, IQR of semitone phrase medians):**

| Variant | median | p10 | p90 | min–max | pass ≤2 st | pass ≤4 st | pass ≤5 st |
|---|---:|---:|---:|---|---:|---:|---:|
| non-overlap 2 s blocks (`data/analysis/s8_calibration.json`) | **5.54** | 3.06 | 8.63 | 1.40–12.09 | **1/24** | 5/24 | 9/24 |
| sliding 2 s / 0.5 s hop | 6.03 | 3.97 | 9.79 | 3.41–13.39 | **0/24** | 3/24 | 5/24 |
| audit round-1 reproduction (their variant) | 5.47 | 2.63 | 8.41 | 1.25–10.37 | 2/24 | — | — |

Thus the proposed "IQR ≤2 st" rejects 22–24/24 of the target narrator's own clips and is definition-sensitive. `voiced ≥50%` passes 3/24 delivered tracks (p10 27.2%, median 37.4%, min 22.8%); `mean vprob ≥0.4` has **no calibration in any available file** — old TTS outputs/reference measure 0.016–0.079, and my proxy anchor produced the best outputs with mean vprob 0.027. A vprob gate at 0.4 would reject every TTS-derived candidate and is unjustified for human recordings until a clean human set is measured.

**Proposed R1 anchor gate (provisional, executable):** analyse 16 kHz mono, trim 35 dB, pyin 65–350 frame 2048 hop 512. Require **all**:
- duration 6–30 s; single speaker, no music/bed (human listen);
- **no null f0** and **voiced ≥30%** of trimmed frames. Justification: old reference 24.8% fails; proxy splice 68.8%, L9_t3 39.8%, L11_t3 74.9% pass; 27% is the delivered-track p10 with music lowering voicing. (A clean human dry read will normally exceed 50%; keep 30% as hard floor, flag <50% for listen/possible re-record.)
- **phrase-median IQR ≤5.0 st** over 2 s non-overlapping blocks, computed only over blocks with **≥4 voiced frames**; require **≥3 valid blocks**. A 2-s block with <4 voiced frames is excluded from the IQR; the final partial <2 s remainder is ignored; if fewer than 3 valid blocks remain, do not pass by default — record longer / re-record. Justification: old reference 7.15 fails (and its raw phrase medians span 99→226 Hz, ~14 st); proxy splice 0.60, L9_t3 1.95, L11_t3 2.05 pass; 9/24 target clips pass, so it is not stricter than the narrator's own variability. This is a gross-instability screen, not a requirement that expressive variation be flat. Additionally reject any clip whose phrase medians span >10 st (old ref ~14 st).
- **no internal gap >0.8 s** below (speech median −25 dB, ≥0.18 s) inside the speech span (old reference max 0.63 s by this detector passes this item; it still fails the first two).
- **ASR transcript** of the anchor matches the intended text ≥95% words (small.en or better), and the transcript is saved with the anchor.
- **mean vprob** and **voiced%** reported as diagnostics only; do **not** hard-gate mean vprob until calibrated on clean human recordings.
- **Human listen (mandatory):** timbre, no clipping/noise/breathiness, no artefact; confirm it is the voice you want to clone (or at least acceptable as a neutral base). Metrics cannot sign off identity.

**Anchor recipe (to replace the unknown-provenance `narrator-discovery/reference.wav`):**
1. A consenting adult speaker records locally (or a clean sample with documented licence/rights) — 8–20 s, quiet treated room, no music/SFX/other voices, mic 15–20 cm, 48 kHz/24-bit or 16-bit mono WAV (16 kHz accepted by VoxCPM2's encoder; 48 kHz source safer).
2. Use an **unrelated neutral text** (own or public-domain, 2–4 declarative sentences, ~30–45 words; not the film script, so no cargo-cult prosody), read at natural steady pace; no acted style, no whisper, no sing-song.
3. Record 3 takes, pick by listening + gate; trim leading/trailing silence only (keep natural breath; don't gate/noise-reduce/compress aggressively), normalise peak to about −3 dBFS (reference RMS −35.8 dBFS / peak 0.243 is unusually low), save transcript (exact words), speaker consent/licence metadata in a sidecar.
4. Run the gate; if it fails voiced/IQR/gap, re-record (do not filter a bad clip into passing). Keep the anchor frozen for the film.
5. **Pass example (proxy, not human):** `anchor_proxy_splice_L2t1_L4t1.wav` passes voiced 68.8%, IQR 0.60 st, no gap >0.8 s; `take_L9_t3` passes 39.8% / 1.95 st. **Clean-human pass example is still missing** — thresholds above are calibrated against target variability and the old failure, not against a clean human recording; verify on the first recorded anchor before locking (do not treat as final calibration).
6. Rights/provenance: do not reuse `narrator-discovery/reference.wav` as production anchor (unknown origin, likely prior TTS, weak); TTS-derived anchors are a fallback only and must pass listening.

### 4.2 F-C2 — per-line gates were over-tight; tiered calibrated gates

**Matched 2026 sentence set (n = 103 sentences ≥3.5 s / ≥8 words; `data/analysis/s8_calibration.json`):**

| Feature | p10 | median | p90 | p5 | p95 | share in p10–p90 | P(all 11 lines in p10–p90) | P(all 4 pilot lines) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| f0 median Hz | 121.58 | 149.30 | 200.16 | 114.23 | 212.37 | 0.786 | **0.071** | 0.382 |
| f0 range st | 7.83 | 12.62 | 16.11 | 7.12 | 16.78 | 0.786 | **0.071** | 0.382 |
| f0 std st | 3.80 | 5.19 | 6.28 | 3.30 | 6.65 | 0.786 | **0.071** | 0.382 |
| duration s | 4.40 | 6.08 | 8.94 | 4.01 | 9.47 | 0.796 | 0.081 | 0.402 |

All-2026 sentences (n = 147 with f0; 153 with wps): f0 median p10–p90 118.6–210.5 Hz (median 151.9); sentence wps p10–p90 2.55–3.66 (median 2.97); last-word Δ all sentences n = 81 median −2.95 st, p10 −9.13, p90 +3.70. For the new **10-line** draft the all-pass probability is `0.786^10 = 9.0%` per feature (the 11-line column above is historical Film 003 calibration).

- Using the matched sentence p10–p90 bands on the **old Film 003 chosen lines** (n = 11 incl. L4 null): f0 3/11 (27%; 3/10 measurable), range 5/11 (45%), std 3/11 (27%). With p5–p95: f0 4/11, range 6/11, std 5/11. Using the broad 110–205 Hz hard band (identical pass set to 110–195 Hz: the five chosen values are 159.6, 117.2, 131.9, 143.4, 112.8 Hz, all ≤159.6 Hz): 5/11 chosen (45%) and 16/33 takes (48%). The audit's 1/33 six-gate result stands; the old bands are not "hard per-line absolutes".
- Probability arithmetic shows the logic: even a film drawn from Zack's own sentence distribution has only `0.786^11 ≈ 7%` chance of every line inside one feature's p10–p90 band (old 11-line script; `0.786^10 = 9.0%` for the new 10-line draft). Requiring every one of 10–11 lines × 6 correlated features is not a sensible gate; gate the **film-level distribution** and use per-line gates only for failure modes.

**Proposed calibrated gate tiers (raw takes, before post, 48 kHz trimmed 35 dB, 16 kHz pyin 65–350; same estimator everywhere):**

*Tier 1 — HARD, per line/take (failure = reject take; reason must be logged):*
1. **no null f0** and **voiced ≥15%** (old 8/33 takes <15%, 3/33 null; L4 fail; pilot B 13.1% would fail, C 28.7 pass, K 30.5 pass, J2 0% fail). Warn/listen if <30% (old gate; pilot C 28.7 warn).
2. **f0 median inside 110–205 Hz** (broad acceptability; matched p5–p95 = 114–212 Hz; target clip p10–p90 = 125.9–175.4, min–max 117.8–193.7). Old chosen pass **5/11** (45%; the same 5/11 pass 110–195 Hz — values 159.6, 117.2, 131.9, 143.4, 112.8 Hz); pilot C 134.6, G 156.4, K 153.7 pass; A 101.7, B 79.3, D 80.5, E 97.4, F 108.7 fail. This single hard gate already separates the weak-anchor outputs from the proxy-anchor outputs.
3. **pace wps in 2.4–3.8** (sentence p5–p95 2.41–3.84; old gate's 2.45–3.35 is narrower than target sentence p10–p90 2.55–3.66). Pilot C 3.44, G 2.74, K 3.66 pass; E 3.19, F 3.32 pass; old L6 2.19 (14 words / 6.40 s; 2.03 counts "D.C." as one token), L11 3.44 (3.44 passes new; old hard 3.35 failed).
4. **max internal pause ≤0.90 s** (target max 0.96 s in 1/24; p90 0.72) and no unpunctuated silence >0.40 s on raw take (energy detector below; §4.4). Warn above 0.72 s.
5. **ASR intelligibility/content:** using faster-whisper (or better) after number formatting normalisation, content accuracy ≥95% (or all content words/numbers/proper nouns correct and ≤1 function-word edit; flag PJM/proper nouns for human). Raw similarity on number lines is not usable without normalisation (pilot 0.706 vs content-correct).
6. **RMS dynamic range** not gated per line (old chosen 6/11 in band; too variable for short lines); report only and gate film median (Tier 3). Optionally flag >22 dB or <8 dB for listening.

*Tier 2 — TARGET/SOFT, per line (counted, not failure of the take alone):* f0 median inside 121.6–200.2 Hz (matched p10–p90; target 125.9–175.4 is stronger), range 7.83–16.11 st, std 3.80–6.28 st, wps 2.67–3.10, dynamics 12.6–16.5 dB, voiced ≥30%. A take passing Tier 1 is acceptable; Tier 2 features are ranking/closeness inputs and diagnostics.

*Tier 3 — FILM-LEVEL gates (evaluated across the full generated script — new draft 10 lines; old Film 003 11 lines historical — raw takes):*
- **Film median f0 inside 125.9–175.4 Hz** and ≥70% of lines inside 121.6–200.2 Hz (target 24-clip median 154.2; old chosen measurable median ≈124.6 Hz, n=10, 3/10 in the old band, 18.9 st spread).
- **Film median range ≥10.0 st** and ≤17.0 st (target clip p10–p90 13.8–18.4; matched sentence median 12.6; old 8.28). **Film median std ≥3.8** and ≤6.3 st (matched p10–p90; old 3.17). ≥60% of lines inside matched range band 7.83–16.11 and std band 3.80–6.28 (not 100%).
- **Film median wps 2.67–3.10**. For the new script the timing gate is 05 v2's: 134 tokens, speech span **44.0–44.3 s** (delivered wps 134/44.0–44.3 = 3.02–3.05), total 44.4–45.0 s with two 0.4 s pauses + 0.55–0.65 s tail. The old "185 words / 59.7–69.3 s" range is **old-script/old-take calibration only** (Film 003, 64.48 s delivered) — do not apply it to the 134-token rebuild.
- **Film median RMS dynamic 12.6–16.5 dB**, ≥60% lines inside.
- **Film line-median f0 spread ≤5.0 st hard, ≤3.0 st target.** Justification: 2026 within-clip sentence-median spread is p10 4.49 / median 8.00 / p90 13.54 st, so ≤3 st is tighter than 90% of target clips' within-clip variation — keep ≤3 as target only; old chosen 18.9 st fails both; pilot clean-anchor C/G/K medians (134.6, 156.4, 153.7 → 2.6 st) would pass the target. This threshold is a design choice for same-session lines, not directly calibrated on multi-line films (old 11-line script is historical; the new draft is 10 lines); revisit after the first full run.
- **Ending contours:** evaluate only when n ≥ 5 statement sentences and n ≥ 3 number-bearing sentences (else report diagnostic only). Statement last-word Δ: film median ≤ −2.0 st, fall ≥1 st ≥55%, rise ≥1 st ≤25% (corpus: −2.20, 61.9%, 23.8%). Number sentences: median ≤ −3.0 st, fall ≥1 st ≥60% (corpus: −4.82, 83.3%).
- **Number emphasis:** evaluate only when ≥5 number tokens across the film and ≥2 number-bearing lines; mean number-token f0 ≥ +2.0 st above line median (corpus +3.28), RMS ≥ −1.0 dB vs line median (corpus −0.08), duration ≥1.15× line mean word duration (corpus mean 0.427 s vs function 0.238 s). With fewer tokens mark NOT EVALUATED (pilot L7 n = 1 → diagnostic only).
- **Pause rate** and **inter-line gaps/density** per §4.4.
- **Human listen** mandatory before lock (line A/B vs anchor + full-film listen); no metric substitutes.

*Small-n rules:* the pilot is 4 lines; treat all pilot gates as calibration diagnostics except Tier 1 hard failures. Recompute film-level bands after the first full session (new draft: 10 lines; old Film 003 was 11 lines) before locking; never gate on a single number token/ending. Report exact n beside every quantile.

### 4.3 F-C3 / F-C18 — R3/R6 conflict, seed policy, caching, style causality

**Facts that break the old R3/R6 wording:**
- Same seed is not reproducible (§2): a fixed seed cannot serve as the identity anchor or as "the take". Regenerating with the same seed can yield a different length/prosody (A1/A2) or a different range/voiced profile at the same length/median (B fresh1 vs fresh2).
- Prompt cache exists and works (`build_prompt_cache` 0.32 s; cached vs wrapper equivalent to 3e-5; reuse stateless). It saves only ~0.3 s per call because the wrapper already re-encodes the reference each call, and it is the gateway to `merge_prompt_cache`/combined modes. It does **not** by itself enforce speaker identity across lines.
- `merge_prompt_cache` chaining is **not** a primary identity-stabilisation path on a weak anchor: pilot J degraded to 0%-voiced chunk 2/9.1% voiced concat. It may behave better with a clean anchor but is untested there; treat as experimental.
- Combined reference+continuation with transcript (`reference_wav_path` + `prompt_wav_path` + `prompt_text`, "ultimate cloning" per README) is available and worked mechanically (K in-band, ASR exact) but needs an anchor with known exact transcript; not tested over multiple lines.
- No speaker embedding is installed (faster-whisper/small.en, librosa, torch only; no speechbrain/ECAPA/onnxruntime in the VoxCPM venv). "Rank by closeness to anchor" cannot mean timbre embedding; MFCC proxy is not discriminative (audit). Replace with measurable prosody distance + human ear.
- No 2×2 causal test was run. Our pilot has one draw per condition plus repeats and shows anchor association (old 79–109 Hz vs proxy 135–156 Hz) but style comparisons are confounded by nondeterminism and n = 1 (A vs A_repeat differ 101.7 vs 106.2 Hz on the same condition). Keep R2 (one neutral style or no tag) as a **low-risk recommendation tagged [interpretation]**, not a measured cause; delete content-specific style prompts because they cost tokens and add an uncontrolled input, and because they cannot be assumed to help.

**Proposed coherent R3/R6 protocol (one anchor, one style, one parameter set, candidate pool + stopping rule):**

1. **Fixed factors for the film:** frozen anchor (R1 recipe), one style setting (either no prefix or the identical short neutral tag on every line; I'd use none/neutral and put rhythm into punctuation per R4), parameters cfg 2.0, timesteps 20, normalize True, denoise False, retry True (max 3, ratio 8.0). Do not change these per line.
2. **Candidate pool:** define a **fixed seed list applied in the same order to every line** — e.g. 3 seeds `{1103, 1203, 1303}` (or seeds derived from one session seed). Because the same seed can still produce different draws, treat each call as a candidate drawn with its listed seed; log seed, call index, hash, gate metrics. For the **new 10-line draft, generate 3 takes per line = 30 calls**, ≈7.5–19.5 min (~8–20 min) on the 3060 at the measured 15–39 s/call, plus load; can be batched, reusing the prompt cache saves ~0.3 s/call. (The old Film 003 11-line script was 33 calls — historical; 33 × 15–39 s would be ≈8–21 min, not a narrow 11–15 min.) *Alternative if strict "never mix seeds across lines" is preferred:* generate one take per line per session with one seed block, gate whole sessions, reroll the entire session (10 calls/session for the new draft; 11 for the old) — similar total compute for 3 sessions, but one bad line costs a whole session. Either way, the rule is fixed before generation; no cherry-picking seeds or styles.
3. **Gate then rank (replaces old `tts_pick` score):**
   - Discard any take failing Tier 1 hard gates (§4.2).
   - Among passing takes for a line, rank by a declared weighted tuple (no hidden weights), e.g. lowest:
     `d = 1.0*|st(f0_med/149.3)| + 0.5*|range−12.62|/3 + 0.5*|std−5.19|/1.5 + 1.0*|wps−2.84|/0.3 + 0.5*|dyn−14.2|/2` (closeness to matched-sentence medians; units roughly normalised). Tie-break by lower |f0 deviation|, then lower wps deviation, then fixed seed order. Log the components; number-emphasis/ending metrics are diagnostic unless n thresholds met. Do not rank on MFCC "anchor similarity".
   - If no take passes Tier 1 for a line: run one more whole-session reroll (all lines, next seed block) rather than generating an arbitrary per-line seed; after **max 2 whole-session rerolls** (or 2 extra candidates for that line using the same fixed seed list + next entry) fix the permitted levers: text shaping/punctuation (R4) or replace the anchor with the recorded human anchor; do not tweak per-line style.
4. **Stopping rule:** stop when (a) every line has a Tier-1-passing take; (b) film-level Tier-3 median/quantile gates pass (or deviations are documented and accepted); (c) mandatory human A/B vs anchor and full-film listen pass. No more rerolls after lock; no mixing anchors/styles/sessions. If the film cannot pass Tier 3 after 2 rerolls, stop and change anchor/recording or text — don't burn compute on seeds.
5. **Long-form / merge / caching:** optional experiments only after a clean anchor exists — cache reuse across lines (safe, saves ~0.3 s/call), one-call full script (untested; check context/stop and word accuracy), combined ref+continuation with exact anchor transcript (worked on proxy for L1; test ≥5 lines before adopting), merge chaining (currently fails on weak anchor; not primary). If caching/continuation is adopted, gates/ranking stay identical.
6. **What is still human-only:** timbre/identity closeness to anchor and to the 2026 narrator, naturalness, accent/breathiness, whether high-f0 takes are the same person; no automated speaker-embedding gate is installed. Add a local open embedding model only if a calibrated threshold can be validated on human recordings (not available here).

### 4.4 F-C4 / F-C12 — pause metric and R5

**Calibration with one energy detector** (16 kHz, frame RMS 1024/256; active frames > p90−30 dB; speech median = median active dB; pause = below speech median −25 dB, ≥0.18 s, inside first..last active frame):

| Corpus | Pause rate ≥0.25 s /s | Max pause | Notes |
|---|---:|---:|---|
| 2026 Zack delivered audio (24 re-downloaded clips, `s2_audio_wav`) | **0 in 23/24 clips** (max 0.017/s; one 0.27 s) | 0.27 s | music/SFX bed keeps energy above threshold → energy detector cannot see speech pauses on mixed tracks. 0/24 in 0.19–0.31/s band. Sensitivity −20/−22 dB: still median 0 / p90 0.014–0.019. |
| Same 24 clips, stored Whisper word-gap pauses (`s2_zack_prosody`) | p10 0.188, median 0.261, p90 0.311 | p10 0.44, median 0.57, p90 0.72 | The published 0.19–0.31 target is an **ASR word-gap** target, not an energy-gap target. |
| Old Film 003 chosen takes (11 raw wavs), same energy detector | **0.171/s** (11 pauses ≥0.25 s / 64.48 s; 13 ≥0.18 s) | 0.61 s (L5) | Per-line: L1 0.50, L2 0.27, L3 0.50, L5 0.29/0.48/0.61, L6 0.29, L10 0.42/0.26, L11 0.43/0.37; L4/L7/L9 none; L8 0.19 only. Old detector (−22 dB, ≥0.15 s) gave 0.155/s (audit). Both below target p10 0.19. |
| Pilot outputs | 0–1 internal pause per short line (0.37–0.70 s where present) | 0.70 s (A_repeat) | n too small for rate; max under 0.8–0.9. |

**Required fix / protocol:**
- Use **one definition per comparison**: for comparison to the Zack corpus use **faster-whisper word gaps ≥0.25 s** (same ASR family that produced stored `pause_rate_p25_per_s` and `pause_max_s`), computed on raw TTS lines; report count, rate per second of speech span, max, and classification (sentence-boundary vs comma/boundary vs unpunctuated mid-clause) using word timestamps/punctuation. For raw-take internal quality also report the energy detector (below speech median −25 dB, ≥0.18 s) as a secondary check; never compare an energy rate to a word-gap rate.
- **Do not gate pause rate on individual lines** (short lines have 0–1 pauses; small-n noise). Gate **film-level**: word-gap pause rate 0.19–0.31/s soft target (target p10–p90; the new 10-line / ~44 s film expects ~8–14 pauses at that rate; old Film 003's 64.48 s was ~12–20 — historical); hard floor/ceiling pragmatically 0.10–0.45/s; **max internal silence ≤0.90 s hard** (target 1/24 clip has 0.96 s; p90 0.72), warn >0.72 s; **spurious/unpunctuated pauses**: a mid-clause word gap ≥0.25 s with no comma/parenthetical cue counts as spurious; target 0 (corpus mid-pauses are 100% comma-bounded, though ASR punctuation is pause-correlated — caveat), allow ≤1 per film as warn, ≥2 fail. Matched/missed boundary pauses reported against punctuation positions but not treated as "alignment error" when extra pauses are hidden; report all pauses.
- **Status correction:** old Film 003 R5 is **FAIL on rate** (0.155 or 0.171/s < 0.19 target), max pause PASS (0.61 < 0.8), alignment metric invalid (audit F-C4). Remove "PARTIAL / pass if punctuation-aligned". R5 wording: "punctuation-aligned only" becomes "no unpunctuated mid-clause gaps >0.25 s; paused only at punctuation (allow ≤1 film-level exception flagged for listen)".
- Inter-line gaps/density (audit also noted): target film density ≥0.90 and inter-line gap ≤0.8 s except 1–2 storyboarded beats; current old gaps 1.17–1.42 s, density 0.753 remain FAIL; measure on the assembled timeline.

### 4.5 What requires listening (cannot be answered by this pilot)

- Timbre/identity: do old-anchor and proxy-anchor outputs sound like the same person? Does the proxy splice seam sound bad? Does any pilot take sound like the 2026 Zack narrator (timbre/accent/age), or only match pitch statistics?
- Naturalness/artefacts: A/B repeats, B/D low-f0 outputs, J chunk boundary, K fast ending, E/F/G L7 number line; whether high/low pitch readings are perceived as such (L7/L8 old L7_t3/L8_t3 audit caveat).
- Anchor suitability/consent: a human-recorded anchor needs consent, licence, and a listen; prose metrics cannot sign timbre.
- Cold-read/screening of the script is outside this pilot.

---

## 5. Caveats and blockers

- **No listening was done.** All output judgements are numeric/ASR; identity and naturalness remain [unverified].
- **Small n and nondeterminism:** one draw per condition (plus repeats); repeats show seed is not reproducible, so the observed old-vs-proxy anchor differences are suggestive association, not a causal 2×2 result. A proper 2×2 style/anchor test needs ≥3 repeats per cell (12+ calls) and still only statistical evidence.
- **Proxy anchor is TTS-derived:** splice of old `L2_t1` + `L4_t1` (same old clone voice attempted), not a human recording, no listening; do not ship it as the production anchor. Clean-human anchor pass example is missing; anchor thresholds are provisional.
- **Target envelope** is from music/SFX-mixed delivered audio (voiced% and pauses contaminated); clean dry narration values would differ; the ASR punctuation is model-generated.
- **ASR** is faster-whisper `small.en` int8; number formatting inflates word error on L7; punctuation/proper-noun errors possible (e.g., old "3DJM"); use number-normalised content scoring + human spot check.
- **Not tested:** one-call full ~44–65 s script; pure continuation-only mode; `trim_silence_vad=True` in `build_prompt_cache`; merge chaining with clean anchor; CPU/dtype cross-hardware reproducibility; LoRA/fine-tuning; streaming; any speaker embedding.
- **Compute / environment:** pilot model time ≈ 5.7 min (load 45–80 s, 14 generations ≈ 15–39 s each for 2–7 s audio; VRAM peak 6214 MB / 6441 MB). Total wall-clock including setup/failed loads ~20 min. Standard `from_pretrained` failed on OS commit limit due to concurrent sessions; lean loader is a workaround, not a change to model weights (0 missing/unknown keys). Other agents' scripts were running in the same folder; no files outside the S8 paths were modified.
- **Do not generalise** these single-draw numbers to all lines, other voices, or other hardware.

---

## 6. Files produced

- `08-voxcpm2-capability-and-pilot.md` (this note)
- `scripts/s8_calibrate.py` → `data/analysis/s8_calibration.json`, `s8_calibrate_out.txt`
- `scripts/s8_anchor_analysis.py` → `data/analysis/s8_anchors.json`, `s8_anchors_out.txt`; anchors in `data/pilot_s8/anchors/` (`ref_0_2p5.wav`, `ref_3p2_4p85.wav`, `ref_5p2_6p5.wav`, `ref_6p9_9p37.wav`, `anchor_proxy_splice_L2t1_L4t1.wav`, `anchor_proxy_L4t1.wav`)
- `scripts/s8_lean_load.py` — memory-lean weight-equivalent loader used by pilot/repeat
- `scripts/s8_pilot.py` → `data/pilot_s8/pilot/*.wav` (14 outputs incl. repeats/fresh/cache/merge), `data/analysis/s8_pilot_raw.json`, logs `data/pilot_s8/s8_pilot*.log`
- `scripts/s8_repeat.py` → `data/pilot_s8/pilot/B_fresh_run{1,2}_s1103.wav`, `data/analysis/s8_repeat_check.json`, `data/pilot_s8/s8_repeat.log`
- `scripts/s8_analyze.py` → `data/analysis/s8_pilot_metrics.json`, `s8_metrics_out.txt`
- `scripts/s8_pauses.py` → `data/analysis/s8_pauses.json`, `s8_pauses_out.txt`
- `scripts/s8_extra.py` → `data/analysis/s8_extra.json`, `s8_extra_out.txt`

Reproduce: `python scripts/s8_calibrate.py`; `python scripts/s8_anchor_analysis.py`; then (VoxCPM venv) `python scripts/s8_pilot.py`; `python scripts/s8_repeat.py`; then system Python `python scripts/s8_analyze.py`; `python scripts/s8_pauses.py`; `python scripts/s8_extra.py`. Run from any cwd; scripts filter `scripts/` from `sys.path` to avoid the local `coverage.py` shadowing numba.

---

## Revision log (round-2 audit fixes, 25 Dec 2026)

Round-2 audits `audit/round2-A.md`, `round2-B.md`, `round2-C.md` all return **PASS WITH MINOR FIXES** for this doc (0 High/Medium, 3 Low in C); every finding touching 08 applied here. No other document was edited.

| Finding | Change in this document |
|---|---|
| **R2-C5 / R2-A9(2)** — wrong `4/11 if 110–195` | §4.2 Tier-1 H2 now states old chosen pass **5/11** for both 110–205 and 110–195 Hz (same five values 159.6, 117.2, 131.9, 143.4, 112.8 Hz); the parenthetical 4/11 is removed and the broad-band sentence names the same pass set. |
| **R2-C7** — RTF was the inverse of standard RTF | §3.2 "What worked" now gives per-call seconds plus **standard RTF = compute/audio ≈ 4.3–6.8** (throughput ≈ 0.15–0.23 audio-seconds per compute-second), not "RTF 0.15–0.25". |
| **R2-C8 / R2-A9(1)** — 11-line/33-call estimate and old-script total gate | §4.3 candidate pool now gives **new 10-line draft: 30 calls, ≈7.5–19.5 min (~8–20 min) + load** at 15–39 s/call; old 11-line/33-call script is labelled historical. §0 #8 and §4.2 table note add `0.786^10 = 9.0%` for the new 10-line draft. §4.2 Tier 3 now points the new 134-token script to 05 v2's **44.0–44.3 s speech / 44.4–45.0 s total** and explicitly labels the 185-word / 59.7–69.3 s range as old-script/old-take calibration only; §4.4 pause expectation updated to ~8–14 pauses for the new ~44 s film (old ~12–20 for 64.48 s labelled historical). |
| **R2-C13** — anchor phrase-IQR block rule under-specified | §3.1 estimator and §4.1 gate now state: compute IQR only over 2-s blocks with **≥4 voiced frames**; final partial (<2 s) remainder ignored; require **≥3 valid blocks**; if fewer, do not pass by default — record longer/re-record. |
| **R2-A9(3)** — old L6 wps was 2.19 not 2.03 | §4.2 Tier-1 pace line corrected to **old L6 2.19** (14 words / 6.40 s; 2.03 counted "D.C." as one token). |
| **R2-C11** — reference dead-gap detector discrepancy | §3.1 note now clarifies the >1 s dead gaps appear under a low absolute-RMS threshold while the speech-median−25 dB detector tops at 0.63 s; detector-dependent, not contradictory and not a gate item. |

Pilot numbers, determinism evidence, cache/merge/combined results and the n=1 causal caveat are unchanged (audits verified them; no re-run needed).

**Round-3 residual (25 Dec 2026):** §3.2 typo "short 8–7-word prompts" corrected to "short 11–16-word prompts (L1 = 11 words, L7 = 16 words)" per `audit/round3-verification.md` §3/§5 (only 08 edited).
