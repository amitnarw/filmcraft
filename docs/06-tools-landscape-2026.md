# 06 — Tools and stack (current)

Filmcraft stays deliberately small: local scripts, an installed Remotion/Three.js stack and permissively licensed skills. No paid APIs, no AI video/image generators and no new editor platform are adopted for film production.

## Core stack

| Layer | Tool |
|---|---|
| Picture | Hand-coded Three.js inside Remotion (`projects/remotion/`), templates in `templates/threejs/` |
| Finishing | `scripts/finish.py` + `presets/look-new-standard.json` + ffmpeg |
| Audio QA and mastering | `scripts/audio_master.py`, `scripts/audio_qa.py`, `scripts/sound_craft.py` |
| Review and QA | `scripts/craft_review.py`, `scripts/validate_film.py`, `scripts/flash_check.py`, `scripts/transition_qa.py`, local Review-UI (`review-ui/server.cjs`) |
| Script / research | `scripts/linter.py`, `scripts/ingest_fast.py`, `scripts/pdf_extract.py`, skills in `skills/` |
| Browser smoke test | `scripts/ui_smoke.mjs` (uses existing local Chrome/Playwright when available) |

## Adopted skills

Own skills live in `skills/` and are validated with `scripts/validate_skill.py`. Vendored third-party skills live in `skills/vendor/` with their original licences; see `THIRD_PARTY_NOTICES.md`. Only permissive licences are vendored. Do not add paid, source-available-only or unlicensed tools.

## Rules for adoption

- Record what was adopted, where it lives, its licence and the date in the skill or doc that uses it.
- Prefer ideas and patterns from permissively licensed sources over copying code.
- No AI image/video generation, no AI audio for new films, no cloud rendering or paid API dependency.
- No full browser NLE; the local Review-UI Phase 1 edits structured scene config only. See `docs/22-review-ui-phase1.md`.
- Remotion packages must stay version-aligned; run `npx tsc --noEmit` in `projects/remotion/` after template or toolchain changes when a composition exists.

## Current research record

- [`research/2026-12-26-shortform-explainer/`](../research/2026-12-26-shortform-explainer/README.md) — new-film format and audience research
- [`research/2026-12-26-search-geo-aeo/`](../research/2026-12-26-search-geo-aeo/README.md) — search/AI-answer discovery notes
- [`research/2026-12-27-craft-teardown/`](../research/2026-12-27-craft-teardown/README.md) — craft rules and benchmark evidence
- [`research/2026-12-27-review-ui-and-quality-workflow/`](../research/2026-12-27-review-ui-and-quality-workflow/README.md) — review-UI options and Phase 1 design
- [`research/youtube-growth/`](../research/youtube-growth/README.md) — channel growth and packaging evidence

Old research dossiers for finished films are intentionally not kept.
