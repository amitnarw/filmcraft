# QA commands ? Film 001: Why Your Washing Machine Tries To Escape

Run from the Filmcraft repository root (or adjust paths). All thresholds are starting values/advisory until calibrated; the owner's eye and ear are final.

## Per-scene craft review (deliver with every scene)

```powershell
python scripts/craft_review.py --video review/scene-XX-<slug>/scene-XX.mp4 --out review/scene-XX-<slug>/craft-review --brief "<one sentence>" --camera-note "<camera note>" --shots <timeline.json>
```

Deliver `craft-review/metrics.json`, `report.md`, `packet.png` and tiles with the scene clip + stills + `NOTES.md`.

## Blind matched A/B for look/feel changes to an approved scene

```powershell
python scripts/craft_review.py --ab-old <old.mp4> --ab-new <new.mp4> --out qa/ab --ab-samples 4
```

Do not open `qa/ab/blind/ab-key.json` until the A/B verdict is recorded.

## Sound craft

Fill `audio/review/cues.json`, then:

```powershell
python scripts/sound_craft.py --cues audio/review/cues.json --json audio/review/sound_craft.json
```

## Review-UI Phase 1 (structured scene-control panel, local only)

```powershell
node review-ui/server.cjs --project <this project> --port 5180
```

Open `http://127.0.0.1:5180/`. Edit structured scene controls, preview, save a version, render changed scenes/chunks through the cache, refresh QA and revert versions. Every action is written to `review/audit-log.jsonl`; scene config lives in `review/scene-config.json`.

## Final finish (audio-master gate is mandatory for new films)

```powershell
python scripts/finish.py --in out/raw/clean.mp4 --audio public/mix.wav --out out/film.mp4 --report audio/review/finish-report.json
```

The finish always runs `scripts/audio_master.py` when `--audio` is supplied (decoded AAC -14 LUFS +/-1, true peak <= -1 dBTP, bounded retries). Save the master result as `audio/review/audio_master.json` (the `audioMaster` block from the finish report, or run `scripts/audio_master.py --json audio/review/audio_master.json`).

## Full-film craft review

```powershell
python scripts/craft_review.py --video out/film.mp4 --out qa/craft-review --brief "<one sentence>" --camera-note "<camera note>" --shots <timeline.json>
```

Required: `qa/craft-review/metrics.json`, `packet.png`, `report.md`.

## Preflight (after every scene is APPROVED_LOCKED)

```powershell
python scripts/validate_film.py --brief film-brief.json --ledger sound-licence-ledger.csv --project .
```

Also checks: craft-review metrics/packet/report, audio-master gate report, sound-craft report, music pack `OWNER-CHOICE.md` + candidate ledger, all `review/review-log.csv` rows `APPROVED_LOCKED`, and the Review-UI scene config.
