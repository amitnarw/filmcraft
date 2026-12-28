# Music review templates

Use with [`docs/20-music-selection-and-review.md`](../../docs/20-music-selection-and-review.md).

| File | Use |
|---|---|
| `music-review-sheet.md` | Owner-facing listening sheet: candidate, exact source section, what it does, score / choice |
| `music-candidates.csv` | Candidate ledger/log: track, source URL, licence, attribution, selected source start/end, demo path, owner decision |
| `candidate-licence-ledger.csv` | Copy to `audio/music-candidates/candidate-licence-ledger.csv` and fill for every candidate (chosen and not chosen) |
| `OWNER-CHOICE.template.md` | Copy to `audio/music-candidates/OWNER-CHOICE.md`; status starts `OPEN`, owner records chosen candidate + notes before lock (preflight requires a real choice) |

Minimum pack: 3–5 candidates (normally the editor's pick + 2 alternatives), each with exact source timestamps and a level-matched ~25–35 s demo covering the opening section + reveal-to-tail section. Owner listens and picks before the cue enters final stems/scenes. No AI music, no paid APIs, no unlicensed tracks. `scripts/audio_master.py` (run by default from `scripts/finish.py --audio`) masters the final mix to ≈ −14 LUFS / TP ≤ −1 dBTP; `scripts/sound_craft.py` checks cue timing, take rotation and hit-over-bed. See `docs/21-craft-rules.md`.
