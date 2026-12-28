# 19 — Scene-by-scene review workflow

**Status:** mandatory for every new Contact Sheet film.
**Supersedes:** whole-film-first review where it conflicts.

## 1. Why this rule exists

Reviewing a complete cut exposes cheap-to-fix problems too late: weak opening images, cluttered labels, caption/timing contradictions, audible hiss or music that does not fit. Fixing them after a full render costs a full re-render or re-mix. Sequential scene review makes each block cheap to change and keeps the owner's eye on every image before assembly.

## 2. The rule

1. **Lock the global kit first:** script, claim ledger, timing targets, visual/label/caption kit, narrator plan and audio identity. Prepare the music selection pack and get the owner's choice before locking music into final stems (`docs/20`).
2. **Split the film into 5–12 second scene blocks.** List every block with exact in/out seconds and frames in `review/review-log.csv` and `review/status.md`.
3. **Build one scene at a time.** Deliver only that scene's review package and wait for the owner's decision before starting the next scene.
4. **The owner decision is one of:**
   - `APPROVED_LOCKED` — scene is frozen; next scene may start.
   - `CHANGES_REQUESTED` — revise only this scene and resubmit.
   - `REOPENED` — an approved scene affected by a later decision/global change; record the reason and re-review.
5. **Only the owner locks.** Agents never mark a scene `APPROVED_LOCKED`.
6. **Any look/feel change to an approved scene** needs a blind matched A/B (`scripts/craft_review.py --ab-old ... --ab-new ... --out qa/ab --ab-samples 4`). Do not open `blind/ab-key.json` until the verdict is recorded.
7. **No whole-film render/finish/upload assembly until every scene is `APPROVED_LOCKED`.** Independent non-picture work (claims, script, audio stems, thumbnail ideas, QA tooling) may run in parallel.

## 3. Review package checklist (per scene)

Deliver in `review/scene-XX-<slug>/`:

- `scene-XX.mp4` — review clip, 1080×1920, 30 fps, current picture + audio mix
- `qa/contact-sheet-360.jpg` (or equivalent) — phone-scale proof
- `stills/` — key frames at full size
- `NOTES.md` — copied from `templates/scene-review/scene-review-template.md` and filled
- `craft-review/metrics.json`, `report.md`, `packet.png` (≤ 8 tiles, burned frame numbers) and tiles from `scripts/craft_review.py`
- `qa/ab/blind/ab-sheet.png` when this is a look/feel change to an approved scene (key kept separate)
- optional structured changes in `review/scene-config.json`, if the local Review-UI is used

## 4. Status values and log

`review/review-log.csv` columns: `film, scene_id, slug, in_sec, out_sec, clip_path, stills_path, status, version, submitted_date, owner_notes, approved_date, locked, reopen_reason`.

- Allowed status values: `NOT_STARTED`, `IN_REVIEW`, `CHANGES_REQUESTED`, `APPROVED_LOCKED`, `REOPENED`.
- Preflight requires at least one row, every row `APPROVED_LOCKED`, `locked` true, and no duplicate `scene_id` (an empty `approved_date` is a WARN).
- Keep owner notes and reopen reasons factual and dated.

## 5. Review-UI Phase 1

The local Review-UI (`review-ui/server.cjs`) supports the structured side of this workflow: edit constrained scene config, preview, save versions, render changed chunks through the cache, refresh QA and revert. Owner approval and locking remain an explicit owner action in the log. See [`22-review-ui-phase1.md`](22-review-ui-phase1.md).

## 6. What stays parallel

Claims, script drafts, audio stem prep, music candidate demos, thumbnail concepts and QA tooling can proceed in parallel. Scene approvals are sequential. If a parallel change affects an approved scene (new claim, new narrator read, music cue shift), mark it `REOPENED` and re-review that scene.

## 7. Source triggers

- `docs/18-new-film-playbook.md`, `docs/20-music-selection-and-review.md`, `docs/21-craft-rules.md`
- `templates/scene-review/`, `templates/new-film/new-film-checklist.md`
- `scripts/new_film.py`, `scripts/craft_review.py`, `scripts/validate_film.py`
