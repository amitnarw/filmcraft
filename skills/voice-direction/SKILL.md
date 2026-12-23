---
name: voice-direction
description: Record narration with the local VoxCPM2 engine (narrator-discovery clone), detect sentence pauses for timeline splits, check takes, and feed the mix.
---

# Voice direction (VoxCPM2, local)

- Engine: `.tts/voxcpm2/.venv/Scripts/python.exe`, model `openbmb/VoxCPM2` cached locally (offline). Reference voice: `public/voice/references/narrator-discovery/reference.wav` (frozen clone).
- Caller: `<project>/audio/tts.py <script.json> <outDir> <reference.wav> [seedOffset]`. One process, lines sequentially, seeds `1000 + i`. Writes raw wavs + `summary.json`.
- **Memory**: loading needs ~7+ GB free commit. If you see `OSError 1455 (paging file is too small)`, free disk on C: (npm cache, temp bundles) so the pagefile can grow, then retry. Never silently switch to another TTS.
- **Timing**: trim silence, write `<out>/pauses.json` with internal pause positions (gap ≥ 0.18 s below −38 dBFS, ≥ 0.22 s long). The middle of each pause is a sentence boundary; `build-timeline.mts` uses boundaries to split multi-sentence lines across shots.
- **Quality gate per line**: duration plausible (2.2–3.6 words/s), no clipped start/end, energy present in the whole line, no long dead gaps. If a line is bad (rushed, cut off, wrong number reading like "twenty twenty-eight"), re-roll it with a different seed (narrative numbers written out as words).
- Voice post: `base_audio.voice_chain()` (85 Hz HP, mud cut, presence, air, 2.6:1 comp, de-ess, −19 dBFS, 7 % room).
- Report: line id, text, duration, words/s, take seed in `audio/tts-report.json`.
