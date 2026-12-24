# 02 — Local dialogue voice: TTS landscape as of 24 Dec 2026

*Research date: 24 Dec 2026. Constraint: local/offline, no paid APIs. Laptops: (A) RTX 3060 6 GB, 15.2 GB RAM; (B) i5-1235U Iris Xe, 15.7 GB RAM.*

## Bottom line

The preference leaders are still hosted APIs. No open-weight model is a turnkey "movie actor" on either laptop. On the RTX 3060 6 GB, **VoxCPM2 remains the best proven quality ceiling**; the realistic gain is a reference-driven, line-by-line workflow plus complementary local tools (Qwen3-TTS 1.7B, IndexTTS 2.5, Chatterbox Turbo, and the new **ZONOS3-Mini** to audition). **KittenTTS2 is a compact fallback/draft engine, not a VoxCPM2 replacement.** On the Iris Xe, use small CPU models only for animatic/scratch tracks, then record local humans (or render finals on the RTX laptop over the LAN) for "movie-like or better."

## 1. Leaderboard check (fetched 24 Dec 2026)

- **Artificial Analysis Speech Arena, provider voices:** 113 models; top five are proprietary APIs: Qwen-Audio-3.1-TTS-Plus 1365, Eleven v4 Turbo 1347, Eleven v4 1345, Mistral Voxtral 3.1 TTS 1344, Fish Audio S3 Pro 1340. Highest open weights: **Fish Drama 3 1281 (#12)**, Drama 3 Preview 1240, Breeze TTS 2 1234, Ming-3.0-tts 1175, Phonon 31M 1105. The best open entry trails the overall leader by 84 Elo; most top open entries carry non-commercial or conditional licences.
- **TTS Arena V2 (English board):** #1 Aurora 1694 and #2 star-june-2026 1626 are anonymous/non-open; then Gradium 2026.10 1602 (preliminary), MiniMax Speech 02 HD 1584, Inworld 1.5 MAX 1583. Highest board-flagged open weights: **Kokoro-82M 1476 (#28)**; CosyVoice 2.0 1380 (#40); Spark-TTS 1255 (#44). VoxCPM2, Qwen3-TTS, KittenTTS2 and ZONOS3-Mini are not ranked there as of this fetch.
- **Open TTS Leaderboard** measures WER/speed/similarity, not acting preference. Its 22 Dec 2026 update put **NeuTTS Mini 1** first on nine-language mean WER (1.94% cloning; 2.36% fixed voices).
- **Voice Acting Arena** (first round: 560 votes, 11 entries) found **Gemini 3.1 Flash TTS led all four acting questions**; an open-weight baseline sat mid-table. The paper was rejected at ICLR 2027 with low listener agreement; treat as directional, not settled.
- **Hume controllability study (17 Sep 2026):** open models are competitive in voice design, but trail proprietary models on instruction/emotion/role fit. VoxCPM2 ranked #3 in voice design (32.8%) but scored 34.3% role-fit win rate vs ElevenLabs v3's 69.0%; Qwen3-TTS 1.7B led open models on tone (63.8%, vs Gemini 3.1 Flash 90.2%) and emotion identification (43.4% vs 67.0%).

## 2. Comparison table

| Model (release) | Size / footprint | Licence | Acting/direction, cloning, dialogue | Windows + 6 GB / CPU | Verdict |
|---|---|---|---|---|---|
| **ZONOS3-Mini** (Nov 2026) | 0.9B total/100M active; GGUF/WebGPU | Apache-2.0 | Clone ≤60 s; steering for emotion, pace, delivery, word emphasis; per-line | Laptop real-time claimed by vendor; native CPU/CUDA/WebGPU; Windows unstated | **Audition first**; perfect on paper, unproven on independent boards |
| **VoxCPM2** (Apr 2026) | 2B; ~8 GB bf16; community 4-bit ~3 GB | Apache-2.0 | NL voice design; controllable/ultimate cloning; 48 kHz; 30 languages; no native multi-speaker | 6 GB only quantized/offloaded; CPU very slow | **Best proven ceiling; keep as hero renderer** |
| **Qwen3-TTS 1.7B** (Jan 2026) | 1.7B; ~3.8 GB peak for VoiceDesign/CustomVoice | Apache-2.0 | Voice design + tone/pace instructions; Base cloning; 10 languages; no native multi-speaker | Fits 6 GB for VoiceDesign/CustomVoice; Python/Windows | **Best proven 6 GB-friendly alternative** |
| **IndexTTS 2.5** (Aug 2026) | 0.8B; VRAM unpublished (estimate 4-5 GB) | bilibili licence (conditions) | Emotion via reference audio/vector/text; 0.5-2x duration; cloning; 5 languages | Windows steps; likely fits 6 GB (estimate) | Emotion/duration specialist; check licence |
| **Chatterbox / Turbo / Nano / Multilingual V3** | 110M-500M; ~2-4 GB | MIT | Clone; exaggeration + CFG; Turbo adds `[laugh]`, `[chuckle]` tags; 23+ languages (V3); watermarked | Easy on 6 GB; Nano ~3x real-time CPU | **Fast character/reaction tool**; archived, unmaintained |
| **KittenTTS2 1.7B / Mini** (Sep-Nov 2026) | 1.7B, 0.95 GB packed; Mini 82M, 47-83 MB | 1.7B weights: Stellon community; code + Mini: Apache-2.0 | 1.7B: 115 voices, 20 languages, clone, beta emotion/event tags; Mini: 16 languages, no clone/tags | 1.7B: ~8 GB recommended; 6 GB via 4-bit/WSL2; cloning ~11 GB; CPU 0.20-0.28x measured. Mini: CPU-fast | Draft/fallback; **Mini is the sensible CPU model** |
| **Kokoro-82M** (2025) | 82M | Apache-2.0 | 54 voices, 8 languages; no cloning/emotion | Runs real-time CPU; both laptops | Best plain narration/draft; not acting |
| **NeuTTS Mini 1 / 2E / Air** | 37M / 236M / ~0.5B | Mini: NeuTTS Open Licence; 2E, Air: Apache-2.0 | Mini: 9 languages, cloning, no emotion; 2E: 6 emotions, 4 voices; Air: clone + watermark | CPU-fast; Windows | **Best CPU scratch/cloning**; not rich acting |
| **Pocket TTS / Kyutai TTS 1.6B** | 100M / 1.8B | CC-BY-4.0 | Pocket: 6-7 languages, clone, no emotion/pause control; TTS: EN/FR streaming, precomputed voices only | Pocket CPU; TTS 1.6B GPU | Draft/streaming; not acting |
| **Ming-3.0-tts** (Oct 2026) | 0.5B dense; tiny 7.9B/1.3B active | MIT | 0.5B: cloning, design, emotion, 14 tags; tiny adds 5-speaker podcast; 8 languages + 2 dialects | 0.5B fits 6 GB; Linux-tested | **6 GB sleeper**; Chinese-first |
| **Fish S2 Pro / Drama 3 / S3 Pro** | 5B / 35B MoE (3B active) / API-only | Research (non-commercial) / Community (<$500k revenue free) / proprietary | Inline natural-language control, multi-speaker; Drama 3: 16 speakers, 83 languages; S3 Pro API-only; S1/OpenAudio superseded | No: S2 Pro ~10 GB bf16; Drama 3 H200-class | Best open dialogue tech, wrong hardware; S3 Pro excluded |
| **Higgs Audio v2 / Higgs TTS 3** | 3B / 4B | Community (attribution; 100k-user cap) / research + creator grant | TTS3: 100+ languages, 21 emotions, style/SFX/prosody tags, cloning | Not native 6 GB | Excellent direction tags; licence/VRAM secondary |
| **CosyVoice 2/3** | 0.5B (3.0 also 1.5B) | Apache-2.0 | 9 languages + 18 dialects; instruct emotion/speed/dialect; cloning; streaming | Fits 6 GB; Linux-centric | Good Chinese/multilingual; English acting behind leaders |
| **Breeze TTS 2** (Aug 2026) | 3B; ~7.7 GiB+ | Weights non-commercial | Voice design + direction, vocal events; EN/ZH; cloning | No: 12 GB minimum, Linux/CUDA | Strong scores, unusable here |
| **Dia-1.6B / Dia2; Orpheus-3B** | 1.6B / 1-2B; 3B | Apache-2.0 (Orpheus card) | Dia: native `[S1]`/`[S2]`, English only; Orpheus: 8 voices, 8 tags | Dia ~4.4 GB fits; Orpheus 12 GB+ recommended | Convenience/dated; not movie-grade |
| **Zonos-v0.1; F5; Spark; MegaTTS3; CSM; MARS5** | 0.3-1.6B | Apache (Zonos, MegaTTS3, CSM); NC weights (F5, Spark); AGPL (MARS5) | Zero-shot cloning, limited emotion; MegaTTS3 needs ByteDance's pre-extracted latents; CSM conversational context | F5/Spark/MegaTTS3 fit 6 GB; MARS5 20 GB; CSM 3.5 GB but slow | Legacy/niche; skip |

## 3. KittenTTS2 vs VoxCPM2

**KittenTTS2 exists** (released late September 2026): 1.7B ternary speech LM, 954 MB lossless weights, ~24 kHz, 115 voices, 20 languages, 5-30 s clone, 10 emotion tags + 10 vocal events + emphasis, **marked beta**. Technically clever, but:
- No independent evidence shows it matching VoxCPM2's naturalness; third-party NAQ puts it at 46 vs Kokoro 80 and Chatterbox 88.
- CPU speed measured at 0.20-0.28x real-time on a 9950X3D; on the i5-1235U it is batch-only (the local Factory logs show 1-9 min per line).
- 6 GB GPU needs 4-bit vLLM on Linux/WSL2, and official cloning peaks around 11 GB.
- The 1.7B **weights use the Stellon community licence** (free only under $1M revenue/funding, with registration, attribution and a revocable grant); code and Mini weights are Apache-2.0.

**VoxCPM2** is the stronger expressive instrument: 48 kHz, 30 languages, NL voice design, controllable/ultimate cloning with reference audio + transcript, Apache-2.0. Its stock path wants ~8 GB and should not run on CPU for production; on the 6 GB laptop it depends on a quantized/offloaded setup. Community 4-bit measurements put peak VRAM near 3 GB but RTF around 1.6.

**Verdict:** KittenTTS2 is not "VoxCPM2 on CPU"; for expressive narration/dialogue it is a step down. The 1.7B model is for fallback/offline batch takes; **KittenTTS2 Mini 82M**, Apache-2.0 and ONNX-CPU, is the part that makes sense on the Iris Xe laptop, for drafts only.

Local setup note (24 Dec 2026): this repo's dev laptop runs KittenTTS 2 inside `D:\amit\remotion-ai-factory` (temperature 0.6, top_k 30, pause trim 0.42 s); VoxCPM2 runs on the RTX 3060 laptop.

## 4. Ranked recommendations

**RTX 3060 6 GB laptop (main studio)**
1. **Keep VoxCPM2 as hero renderer.** Generate short lines; use **ultimate cloning** from a directed scratch read (reference audio + exact transcript) rather than prompt-only emotion; render 3-5 takes, select and edit. If the quantized runtime is too slow, VoxCPM1.5 (0.8B, ~6 GB) is the lower-fidelity fallback.
2. **Add Qwen3-TTS 1.7B VoiceDesign/CustomVoice** as the 6 GB-friendly daily driver (voice design and tone instructions; Apache-2.0).
3. Use **IndexTTS 2.5** when emotion transfer or duration fitting is needed; **Chatterbox Turbo** for fast laughs/chuckles and alternate character colours.
4. **Audition ZONOS3-Mini** on real lines. If its vendor claims hold on the 6 GB card, it could become the best speed/quality compromise; until then do not replace a working pipeline with it.
5. Do **not** standardise on KittenTTS2 1.7B here: tighter on 6 GB than VoxCPM2's community quant, restrictive licence, weaker independent naturalness.

**Iris Xe laptop (CPU-only, 15.7 GB RAM)**
1. **For final dialogue, record local human actors** (self, collaborators, locally hired talent) with a USB mic. This is the only no-API path on this machine that reliably exceeds "synthetic narration."
2. **For previz/scratch tracks:** NeuTTS Mini 1 (fast CPU, cloning, 9 languages) or Pocket TTS; Kokoro for plain narration; **KittenTTS2 Mini 82M** for multilingual scratch voices. KittenTTS2 1.7B is batch-only on this CPU; keep it for drafts if already installed, expect slow renders and weaker acting.
3. **Pure-TTS fallback:** test ZONOS3-Mini's CPU/WebGPU runtime (Windows support unverified); otherwise render final lines on the RTX laptop over the local network (still local/offline), then edit on the Iris Xe.

## 5. What "movie-like or better" actually requires

Sounding human is not acting. Acting needs fear, exhaustion, restraint, hesitation, a shaky breath, an interrupted sentence, qualities "natural" TTS often smooths away. A 2026 Interspeech-adjacent study found appropriateness varies by domain independently of naturalness: systems strong at reading can be weak as actors or animated characters. Fine-grained instruction control is also unreliable: a 27 Apr 2026 study found even the best of five instruction-guided systems struggled with age, word emphasis and graded emotion intensity.

The realistic split: **model choice sets the timbre/prosody ceiling; direction, takes, editing and recording decide whether it sounds acted.** Practical workflow:
- **Direction:** direct playable intentions/obstacles and physical actions ("she is trying not to cry while asking him to stay"), not adjectives ("be sad"); one change per take; record multiple takes; give a scratch reference performance when the model supports it.
- **Performance/editing:** cut per line or beat, never one block; keep natural breaths and pauses where they carry meaning; build overlaps, reactions, room tone and scene ambience.
- **Recording (human):** quiet, soft room; dynamic cardioid mic; 15-20 cm, slightly off-axis, pop filter; 48 kHz/24-bit, peaks about -18 to -6 dBFS, no AGC/noise suppression; capture room tone.
- **Mix:** EQ/compression/reverb/ambience, music, foley and pacing against picture.

## Sources (all accessed 24 Dec 2026 unless dated)

1. TTS Arena V2 API JSON — https://tts-agi-tts-arena-v2.hf.space/api/leaderboard?type=tts
2. Artificial Analysis provider-voice and open-weights boards — https://artificialanalysis.ai/text-to-speech/leaderboard/provider-voice ; https://artificialanalysis.ai/text-to-speech/leaderboard/open-weights
3. KittenML, KittenTTS 2 card (Sep-Oct 2026), repo, vLLM guide — https://huggingface.co/KittenML/kitten-tts-2 ; https://github.com/KittenML/KittenTTS ; https://github.com/KittenML/KittenTTS/blob/main/docs/vllm.md
4. tts-bench scores/speed/known issues; TerminalBytes (14 Nov 2026); Better Stack (12 Oct 2026) — https://5uck1ess.github.io/tts-bench/scores.html ; https://github.com/5uck1ess/tts-bench/blob/master/docs/known-issues.md ; https://terminalbytes.com/kitten-tts-2-home-assistant-mini-pc/ ; https://betterstack.com/community/guides/ai/kitten-tts-2/
5. OpenBMB, VoxCPM repo and card (VoxCPM2 Apr 2026); komamaki quant benchmark — https://github.com/OpenBMB/VoxCPM ; https://huggingface.co/openbmb/VoxCPM2 ; https://github.com/komamaki/voxcpm2-quant-bench
6. Zyphra, ZONOS3-Mini card and blog (9 Nov 2026) — https://huggingface.co/Zyphra/ZONOS3-Mini ; https://www.zyphra.com/our-work/zonos3-mini/
7. QwenLM, Qwen3-TTS repo (22 Jan 2026); KittenTTS 2 Mini card; takashi728 VRAM table — https://github.com/QwenLM/Qwen3-TTS ; https://huggingface.co/KittenML/kitten-tts-2-mini ; https://github.com/takashi728/qwen3-tts-cli
8. IndexTTS repo (IndexTTS 2.5, 10 Aug 2026) — https://github.com/index-tts/index-tts
9. Chatterbox repo/card (archived Aug 2026) — https://github.com/resemble-ai/chatterbox ; https://huggingface.co/ResembleAI/chatterbox
10. NeuTTS repo/card (22 Dec 2026); HF Open TTS Leaderboard blog (30 Sep 2026) — https://github.com/neuphonic/neutts ; https://huggingface.co/neuphonic/neutts-mini-1 ; https://huggingface.co/blog/open-tts-leaderboard
11. Kyutai Pocket TTS repo; Kyutai TTS 1.6b card — https://github.com/kyutai-labs/pocket-tts ; https://huggingface.co/kyutai/tts-1.6b-en_fr
12. Ming-3.0-tts repo (Oct 2026); Fish Audio Drama 3/S2 Pro cards; S3 Pro blog (2 Dec 2026) — https://github.com/inclusionAI/Ming-3.0-tts ; https://huggingface.co/fishaudio/drama-3 ; https://huggingface.co/fishaudio/s2-pro ; https://fish.audio/blog/fish-audio-s3-pro
13. Higgs TTS 3 card (Jun 2026); Breeze TTS 2 card (25 Aug 2026); CosyVoice repo — https://huggingface.co/bosonai/higgs-audio-v3-tts-4b ; https://huggingface.co/BreezeBlue/Breeze-TTS-2 ; https://github.com/FunAudioLLM/CosyVoice
14. Dia/Dia2, Zonos, F5, Spark, MegaTTS3, CSM, MARS5, Orpheus — https://github.com/nari-labs/dia ; https://github.com/nari-labs/dia2 ; https://github.com/Zyphra/Zonos ; https://github.com/SWivid/F5-TTS ; https://huggingface.co/SparkAudio/Spark-TTS-0.5B ; https://github.com/bytedance/MegaTTS3 ; https://github.com/SesameAILabs/csm ; https://huggingface.co/CAMB-AI/MARS5-TTS ; https://github.com/canopyai/Orpheus-TTS
15. LAION Voice Acting Arena (15 Sep 2026); paper summary/reviews (updated 17 Dec 2026) — https://laion.ai/notes/voice-acting-arena/ ; https://acceptodds.com/papers/iclr2027-31511 ; Woszczyk et al., arXiv:2606.31729 (30 Jun 2026) — https://arxiv.org/abs/2606.31729
16. Hume AI, Voice Controllability Leaderboard (17 Sep 2026) — https://www.hume.ai/blog/introducing-the-hume-voice-controllability-leaderboard
17. Lin et al., arXiv:2509.13989v6 (27 Apr 2026) — https://arxiv.org/abs/2509.13989
18. VoxCPM2 quantized VRAM/RTF note — https://huggingface.co/Xylolabs/VoxCPM2-GGUF/commit/c6378a1305a2121191e89513c31df5b6c85b6dd8
19. Netflix Dubbing Guiding Principles — https://partnerhelp.netflixstudios.com/hc/en-us/articles/10258052221459-Dubbing-Guiding-Principles ; Audio Scene direction guide (25 Jan 2024) — https://audioscene.org/article/best-practices-for-voice-actor-direction-to-match-on-set-dialogue
20. Audio.com home voice-over guide (4 Dec 2026); Shure microphone guide (26 Aug 2015) — https://audio.com/blog/how-to-record-a-voice-over-at-home ; https://www.shure.com/en-US/insights/getting-started-in-voiceover-recording
21. SurfSense i5-1235U audio.cpp timings (24 Sep 2026); XCE KittenTTS 2 Mini Windows CPU test (29 Nov 2026) — https://modsetter.github.io/SurfSense/docs/proposals/local-audio-models.html ; https://xce.jp/blog/kitten-tts-2-mini-windows/

**Unverified flags:** ZONOS3-Mini's laptop/phone real-time claims and rankings are vendor-run; Windows support was not documented in sources reviewed. IndexTTS 2.5 and Qwen3-TTS peak-VRAM figures come from community testing, not vendor guarantees. "4-bit VoxCPM2" and "KittenTTS2 on 6 GB" rely on third-party/community runtimes and may be slower than real time.
