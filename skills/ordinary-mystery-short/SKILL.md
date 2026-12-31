---
name: ordinary-mystery-short
description: "Use for every new Contact Sheet film before writing, voicing or producing: ordinary thing behaving strangely format, 45-55s beat sheet, human narrator, licensed/recorded sound, one visual wink, loop ending, scene-by-scene owner review, craft review packets, sound craft and default audio master gate."
---

# Ordinary mystery short (new Contact Sheet standard)

Canonical docs: `docs/18-new-film-playbook.md`, `docs/19-scene-by-scene-review.md`, `docs/20-music-selection-and-review.md`, `docs/21-craft-rules.md`, `docs/22-review-ui-phase1.md`. If an older note conflicts, those docs win.

## Working checklist

1. **Lane:** an ordinary thing, behaving strangely, and the true reason why. One familiar object or experience, one contradiction, one physical mechanism revealed late. Not a policy/estimate chain.
2. **Format:** 45-55 s target (up to 60 s only when the story earns it); roughly 150-190 spoken words for a human narrator; 3-5 visual stages; at most 2 questions; reveal in the final 10-15 s; first and last lines written together as a loop.
3. **Claims:** build the claim ledger before scripting with 2-3 primary/official sources per factual claim. No invented number, name, date, attribution or source.
4. **Script:** one spoken paragraph, then split into beats. Every line answers the line before it and changes the picture. Run `scripts/linter.py`, read it aloud, use `skills/script-anti-slop`, `human-dialogue-pass` and `natural-talk-pass` as needed.
5. **Voice:** one consistent human narrator recorded or approved for Contact Sheet, with written consent/licence. No synthetic, cloned or placeholder voice in a final film. See `skills/voice-direction` and `voice-performance`.
6. **Visual kit and music pack before scenes:** lock palette, type, captions, label grammar, `cs.`/amber motif and the single visual wink; list 5-12 s scene blocks in `review/review-log.csv`. Prepare a Music Selection Pack with 3-5 licensed candidates, exact source sections, level-matched 25-35 s demos, candidate licence ledger and `OWNER-CHOICE.md`. The owner chooses before music is locked into final stems.
7. **Picture:** hand-coded Three.js inside Remotion. No AI image/video generation. Free licensed assets only, with an asset ledger. Blender is optional (`none`, `asset_converter` or `hero_plate`), never a full pipeline switch. For a realistic picture (sourced CC0/CC-BY kit, path-traced light bake, physical cloth) follow `research/2026-12-31-realistic-picture-pipeline-reuse.md`. Shared runtime assets live at repo-root `public/assets/` (gitignored) and restore with `python scripts/fetch_assets.py` from the committed root `assets-manifest.json`; on any laptop/clone run `git pull origin new-film` then restore **without `--verify-only` first** so legacy `projects/<film>/public/assets/` copies are adopted into root. New downloads/bakes also go to root `public/assets/<namespace>/...` with an `assets-manifest.json` entry (never a project folder), so every film/laptop shares them; `--verify-only` warns about unlisted files.
8. **Craft modules by subject:** copy from `templates/threejs/` with `frameClock.ts`. Default kit: `feel.ts` + `motionPost.ts`; `weather.ts` only for atmosphere; `placeDressing.ts` for place builds. Deterministic closed-form craft only: no TAA, velocity reprojection blur, SSR or SSGI.
9. **Scene-by-scene gate:** build one scene at a time. Run `scripts/craft_review.py` on the clip and deliver `metrics.json`, `report.md`, `packet.png`, stills, 360 px proof and `NOTES.md`. Wait for the owner to mark `APPROVED_LOCKED` or `CHANGES_REQUESTED`; never self-approve. A look/feel change to an approved scene needs a blind matched A/B (`--ab-old` / `--ab-new`); do not open `blind/ab-key.json` until the verdict is recorded.
10. **Sound:** licensed or recorded music/ambience/foley only, no AI audio and no synth-only bed by default. Complete `sound-licence-ledger.csv`; audition each stem and mix on phone speaker, earbuds and laptop (each ≥ 7/10, owner sign-off). Fill `audio/review/cues.json` and run `scripts/sound_craft.py --cues audio/review/cues.json --json audio/review/sound_craft.json`.
11. **Audio master gate:** `scripts/finish.py --audio ...` always runs `scripts/audio_master.py`; there is no bypass. Decoded delivery must measure −14 LUFS ±1 and ≤ −1 dBTP. Save the report at `audio/review/audio_master.json`.
12. **Final craft packet and preflight:** after every scene is `APPROVED_LOCKED`, assemble and finish; run `scripts/craft_review.py` for `qa/craft-review/`; loop-test ×3 on a phone; check captions/labels at 360 px. Run `python scripts/validate_film.py --brief <project>/film-brief.json --ledger <project>/sound-licence-ledger.csv --project <project>` and resolve or waive every WARN and FAIL in writing.
13. **Review-UI:** optional local structured editor at `node review-ui/server.cjs --project <project> --port 5180`; edits only `review/scene-config.json`, saves versions, renders changed chunks through a cache, refreshes QA, reverts and writes `review/audit-log.jsonl`. It never marks a scene approved.
14. **Publish:** clean title (no hashtags), 2-3 topical description hashtags, at least two primary/official source links, required music/asset credits, correct upload window. Check Studio at 72 h.

## Entry points

- Scaffold: `python scripts/new_film.py --project <dir> --film-number <n> --title "<clean title>"`
- Templates: `templates/new-film/`, `templates/scene-review/`, `templates/music-review/`, `templates/threejs/`, `templates/review-ui/`
- Preflight: `scripts/validate_film.py --project <project>`
- Review UI: `review-ui/server.cjs`, `docs/22-review-ui-phase1.md`
