---
name: film-finish
description: "Use when taking a clean 3D render through the Filmcraft finishing pass and audio post to a measured master: default new-standard preset, mandatory audio master gate, decoded −14 LUFS ±1 / TP ≤ −1 dBTP, verification and owner sign-off."
---

# Film finish

The clean render is the negative; `scripts/finish.py` is the print. All new films use the new-standard finishing preset and mandatory audio master gate. Rules: `docs/04-post-production.md`, `docs/05-music-and-sound.md`, `docs/21-craft-rules.md`.

## Preconditions

- Every scene in `review/review-log.csv` is `APPROVED_LOCKED`, locked true, owner-approved.
- The audio mix is built from an approved human narrator and licensed/recorded music, ambience and foley. Complete `sound-licence-ledger.csv` and the owner's `OWNER-CHOICE.md`.
- Sound craft report at `audio/review/sound_craft.json` from `scripts/sound_craft.py --cues audio/review/cues.json --json audio/review/sound_craft.json`.
- Full rendered picture and stems exist; clean render saved before finishing.

## Finish

```powershell
python scripts/finish.py --in out/raw/clean.mp4 --audio public/mix.wav --out out/film.mp4 `
  --preset presets/look-new-standard.json --report audio/review/finish-report.json
```

- Default preset: `presets/look-new-standard.json` (Lanczos finish, linear grade/print curve, halation, glow/diffusion, shoulder, lens character, optional watermark, grain).
- **Audio master gate is mandatory whenever `--audio` is supplied.** `scripts/finish.py` calls `scripts/audio_master.py`: extract 48 kHz mix, two-pass loudnorm toward −14 LUFS, encode one AAC candidate, measure decoded delivery, replace only if `|LUFS + 14| ≤ 1` and true peak ≤ −1 dBTP; bounded retries. There is no bypass flag. If no candidate passes, fix the mix and re-run.
- Save the master report at `audio/review/audio_master.json`: copy the `audioMaster` block from the finish report or run `scripts/audio_master.py --json audio/review/audio_master.json`.
- Optional: `--prores out/film-master.mov`, `--scale 1440:2560`, `--set grain.strength=0.02` for tuning, `--audio-master-attempts 8` (bounded 1-12).
- Do not edit the shared preset for one film; save project-specific tuning separately.

## Verify

- `ffprobe` final: duration, 1080×1920 (or delivery size), fps, codecs, pixel format, audio rate/channels, faststart.
- `python scripts/audio_qa.py --video out/film.mp4 --json qa/audio_qa.json` plus the audio master gate report.
- `python scripts/flash_check.py` / `python scripts/transition_qa.py` as relevant.
- Full-film `python scripts/craft_review.py --video out/film.mp4 --out qa/craft-review --brief "<one sentence>" --camera-note "<camera>" --shots <timeline.json>`; keep `metrics.json`, `packet.png`, `report.md`.
- Watch three back-to-back loops on a phone; check captions/labels at 360 px; listen on phone speaker, earbuds and laptop.
- Run `python scripts/validate_film.py --brief <project>/film-brief.json --ledger <project>/sound-licence-ledger.csv --project <project>`; resolve or waive every WARN/FAIL in writing.
- Owner sign-off is final. Program metrics never replace the eye and ear.
