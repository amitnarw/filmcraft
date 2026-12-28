# Scene review templates

Use with [`docs/19-scene-by-scene-review.md`](../../docs/19-scene-by-scene-review.md).

| File | Use |
|---|---|
| `scene-review-template.md` | Copy into `review/scene-XX-<slug>/NOTES.md` for every review block |
| `scene-review-log.csv` | Copied to `review/review-log.csv`; one row per scene per film. `new_film.py` leaves it header-only until the scene plan is filled. Only the owner marks `APPROVED_LOCKED`. |

Default rule: lock the global kit, split the film into 5–12 s scene blocks, build one scene at a time, deliver only that scene's clip + 360 px stills + craft review packet (`metrics.json`, `report.md`, `packet.png` from `scripts/craft_review.py`) + notes, wait for the owner's APPROVED or change notes, then unlock the next scene. No full-film finish/upload assembly until every scene is approved. For look/feel changes to an approved scene, add a blind matched A/B (`scripts/craft_review.py --ab-old ... --ab-new ... --out qa/ab`); keep `blind/ab-key.json` unopened until the verdict is recorded. See `docs/21-craft-rules.md` and `docs/22-review-ui-phase1.md`.
