# 04 — Post-production and finish

The clean render is the negative; `scripts/finish.py` is the print. New films use `presets/look-new-standard.json` by default.

## Pipeline

1. Render clean, deterministic picture from the approved scenes at the project's delivery size.
2. Assess picture with `scripts/craft_review.py`; for an approved scene, any look/feel change needs a blind matched A/B.
3. Finish picture with `scripts/finish.py`: Lanczos to finish size → linear-light grade and print curve → halation → glow/diffusion → shoulder → lens character → optional watermark → grain → encode.
4. Assemble every approved scene and the final audio mix.
5. Run the audio master gate (`scripts/audio_master.py`, called automatically by `finish.py` whenever `--audio` is supplied). Delivery must measure −14 LUFS ±1 and ≤ −1 dBTP on decoded audio.
6. Run full-film QA: `craft_review.py` packet in `qa/craft-review/`, audio checks, loop test, metadata/credit check and preflight.

## Finish command

```powershell
python scripts/finish.py --in out/raw/clean.mp4 --audio public/mix.wav --out out/film.mp4 `
  --preset presets/look-new-standard.json --report audio/review/finish-report.json
```

Optional:

- `--prores out/film-master.mov` — also write a ProRes 422 HQ master.
- `--scale 1440:2560` — finish size (default).
- `--set grain.strength=0.02` — override one preset value while tuning.
- `--audio-master-attempts 8` — bounded candidate encodes for the audio gate (1–12).
- `--start` / `--end` — trim range for a partial finish.

There is no audio-master bypass in the new-film workflow. If the gate cannot produce a passing candidate, `finish.py` exits non-zero and reports `applied: false`; fix the mix rather than shipping a failing master.

## Still A/B

```powershell
python scripts/finish.py --ab qa/clean.png qa/graded.png --preset presets/look-new-standard.json --split
```

Use a still A/B before committing a look tuning change. Keep the clean frame alongside the graded proof.

## Preset tuning

All strengths live in the preset JSON. Start from `presets/look-new-standard.json`; save project-specific tuning as a new preset in the project or `presets/` only if it is genuinely reusable. Do not edit the default for one film.

## Verification (never skip)

- `ffprobe` the final file: duration, resolution, fps, codecs, pixel format, audio rate/channels, faststart.
- Run `scripts/audio_qa.py` and/or the audio-master report on the decoded final file.
- Run `scripts/flash_check.py`, `scripts/transition_qa.py` and the full-film craft review as relevant.
- Watch the film three times back-to-back for the loop seam; check captions/labels at 360 px.
- Listen on phone speaker, earbuds and laptop. Owner sign-off is mandatory.
- Save the audio master result at `audio/review/audio_master.json` and the full craft packet at `qa/craft-review/`; preflight reads both.

## Common pitfalls

- Never measure only the WAV master; AAC encoding changes true peak. Measure decoded delivery.
- Do not use a mocked or skipped audio gate for a new film.
- Do not finish the whole film before every scene is marked `APPROVED_LOCKED`.
- Keep clean renders and approved master files immutable; edits go through a new version.
