# Filmcraft — agent guide

Local-first studio for Contact Sheet shorts: hand-coded Three.js/Remotion
picture, one consistent human narrator, licensed/recorded sound, owner
scene/music gates. Non-negotiables live in `README.md`; craft rules in
`docs/18`–`21`; Review-UI/cache behaviour in `docs/22`.

## Start here

1. Read `README.md` (non-negotiable standard) and the relevant doc in
   `docs/18`–`21` before changing a film.
2. The runnable example is **`examples/the-last-match/`** — a 10 s shot
   (strike 2 s, flame dies 8 s, smoke lingers) with brief, references and
   cue timings in `brief.md` / `cues.json`. Copy its shape, not its timings.

## The one check command

```powershell
python scripts/check_scene.py --project <project-dir>   # default: the example
```

It renders the scene low-res through the project's own `render_command`,
captures the fixed timestamps from `cues.json`, runs
`scripts/craft_review.py`, and writes `review/check/latest/report.md`
(+ `compare.png`, craft packet, frames). Craft flags are advisory starting
values, never gates; the owner's eye is final.

## Revise loop

1. **Inspect the render** — `compare.png` and `craft-review/packet.png`
   next to the brief/references, plus the report's timestamp table.
2. **Fix one visible issue** — the biggest difference you can name.
3. **Re-render, compare** — re-run the check command; the previous preview
   is kept as `preview-prev.mp4`. Repeat until the frames match the brief.

Editing source, shader or asset files listed in `cache_inputs`
(`review/render-config.json`) automatically invalidates the Review-UI
render cache — no config change needed to force a fresh preview.
`render.dirty_note` edits alone do not.

## Gates (preserve)

- Scenes are built and reviewed **one at a time**. Only the owner marks
  `APPROVED_LOCKED` in `review/review-log.csv`. **Never edit a locked
  scene's config or source**; if it must change, that is an owner-recorded
  reopen (`CHANGES_REQUESTED`/`REOPENED`) first, and look/feel changes to
  an approved scene need a blind matched A/B.
- Never bypass the audio-master gate (`scripts/finish.py --audio`), the
  human-narrator rule, or the owner music choice. Never invent facts,
  licences, audition scores or owner decisions.
- Hand-coded picture only: no AI image/video generation, no paid APIs.
- Commit explicit filenames only; never `git add -A`.
