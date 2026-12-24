# 06 — Sources master index and caveats

*All live pages fetched 24 Dec 2026 unless a date is shown.*

Each topic file carries its own numbered source list. This index lists the live pages that change over time (release notes, leaderboards, model cards, repo/API data) and the caveats attached to the findings.

## Live pages checked on 24 Dec 2026

| Page | Used for | File |
|---|---|---|
| https://github.com/mrdoob/three.js/releases/tag/r188 | Three.js r188 release (21 Dec 2026) | 01 |
| https://threejsresources.com/state-of-threejs | WebGL2/WebGPU support, state of Three.js 2026 (27 Nov 2026) | 01 |
| https://www.remotion.dev/docs/webgl ; https://www.remotion.dev/docs/three-webgpu-canvas | Headless WebGPU/WebGL fallback caveat | 01 |
| https://github.com/gkjohnson/three-gpu-pathtracer ; https://github.com/pmndrs/pathtracer/blob/main/STATUS.md | Path tracer versions, RTX 3060 Laptop benchmark | 01 |
| https://www.videocardbenchmark.net/compare/4265vs4342/Intel-Iris-Xe-vs-GeForce-RTX-3060-Laptop-GPU | GPU comparison | 01 |
| https://artificialanalysis.ai/text-to-speech/leaderboard/provider-voice ; https://artificialanalysis.ai/text-to-speech/leaderboard/open-weights | Provider-voice and open-weight TTS Elo (113 models) | 02 |
| https://tts-agi-tts-arena-v2.hf.space/api/leaderboard?type=tts | TTS Arena V2 English board | 02 |
| https://huggingface.co/blog/open-tts-leaderboard | Open TTS Leaderboard WER/speed update (22 Dec 2026) | 02 |
| https://www.hume.ai/blog/introducing-the-hume-voice-controllability-leaderboard | Voice design / role-fit / emotion controllability (17 Sep 2026) | 02 |
| https://laion.ai/notes/voice-acting-arena/ ; https://arxiv.org/abs/2606.31729 | Voice Acting Arena first round | 02 |
| https://huggingface.co/KittenML/kitten-tts-2 ; https://github.com/KittenML/KittenTTS | KittenTTS2 card, licence, vLLM notes | 02 |
| https://huggingface.co/openbmb/VoxCPM2 ; https://github.com/OpenBMB/VoxCPM | VoxCPM2 card and repo | 02 |
| https://github.com/QwenLM/Qwen3-TTS ; https://huggingface.co/Zyphra/ZONOS3-Mini ; https://github.com/index-tts/index-tts ; https://github.com/resemble-ai/chatterbox | Qwen3-TTS, ZONOS3-Mini, IndexTTS 2.5, Chatterbox | 02 |
| https://pypi.org/project/music21/10.5.2 ; https://pypi.org/project/pretty_midi ; https://pypi.org/project/pedalboard ; https://pypi.org/project/pyloudnorm/ | Tool versions and licences | 04, 05 |
| https://support.spitfireaudio.com/en/articles/12808705-spitfire-symphony-orchestra-discover-faq ; https://support.spitfireaudio.com/en/articles/12247087-what-is-splice-instrument-and-what-is-happening-to-labs | Free library terms; LABS sunset (31 Oct 2026) | 04 |
| https://versilian-studios.com/vsco-community/ ; https://projectsam.com/end-user-license-agreement-eula-for-the-free-orchestra | CC0 and free-orchestra licences | 04 |
| https://github.com/ace-step/ACE-Step-1.5 ; https://github.com/Stability-AI/stable-audio-3 ; https://github.com/multimodal-art-projection/YuE | Local music-generation model licences and hardware | 04 |
| https://partnerhelp.netflixstudios.com/hc/en-us/articles/360001794307-Netflix-Sound-Mix-Specifications-Best-Practices-v1-6 | Dialogue-gated loudness spec v1.6 | 04, 05 |
| https://tech.ebu.ch/docs/r/r128s4.pdf ; https://smpte.io/doc/rp200/20261125-pub/ | EBU R128 s4; SMPTE RP 200:2026 | 04, 05 |
| https://freesound.org/help/faq/ ; https://freesound.org/docs/api/terms_of_use.html ; https://www.york.ac.uk/physics-engineering-technology/research/communication-technologies/projects/open-acoustic-impulse-response-library/ | Freesound and OpenAIR licence terms | 05 |

## Caveats and unverified claims

- **Three.js performance figures** for Filmcraft-scale scenes are planning estimates scaled from a simple Sponza benchmark and GPU ratios, not measurements of actual Filmcraft shots. Benchmark the real scenes on the RTX 3060 laptop.
- **Path-tracer timings** (1-3 min/frame on RTX 3060) are estimates for moderate scenes; simple benchmarks only.
- **TTS leaderboards** are preference votes, not box-office or film-acting quality; open-weight entries may be missing from boards. VoxCPM2, Qwen3-TTS, KittenTTS2 and ZONOS3-Mini were not ranked on TTS Arena V2 at fetch time.
- **ZONOS3-Mini** real-time laptop/phone claims and rankings are vendor-run; Windows support was not documented in the sources reviewed.
- **IndexTTS 2.5 and Qwen3-TTS peak VRAM** come from community testing, not vendor guarantees. "4-bit VoxCPM2" and "KittenTTS2 on 6 GB" rely on third-party/community runtimes and may run slower than real time.
- **Voice Acting Arena** paper was rejected at ICLR 2027 with low listener agreement; treat its ranking as directional.
- **Licences** are summaries, not legal advice. KittenTTS2 1.7B weights use the Stellon community licence (revenue cap, registration, attribution, revocable); Fish Drama 3, Breeze TTS 2 and several sample packs are non-commercial or conditional; "free" sample libraries allow music use, never redistribution of raw samples.
- **Film-craft claims** are expert testimony and critical analysis, not controlled experiments. The empirical studies cited (transportation meta-analysis, kama muta, suspense/music, memory for gist) are mostly lab or self-report effects; use them to select mechanisms, not as a validated beat sheet.
- **Music-quality judgements** (which lane code can match, "best free orchestral realism", Iris Xe performance, Pedalboard hosting specific Kontakt/Spitfire plugins) are opinion/unverified.
- **Sound-design ceilings** and specific mix values (HPF 80-100 Hz, duck 2-4 dB, mono bass below 100-120 Hz) are craft practice/opinion, not measured laws.
- **Generator model quality claims** (ACE-Step, Stable Audio 3, YuE2, MusicGen, etc.) are largely vendor claims; all are generative AI and outside the studio's code-only/human-made stance.
