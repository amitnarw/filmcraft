---
name: director-pass
description: "Direct the film before building shots: controlling idea, scene contracts, POV and blocking, first/middle/last frames, key/fill/colour script, claim guard, craft modules chosen by subject, blind A/B for approved-scene look changes."
---

# Director's pass

Do this for every scene before writing shot code. Companion rules: `docs/18-new-film-playbook.md`, `docs/19-scene-by-scene-review.md`, `docs/21-craft-rules.md`.

## 0. Story spine

- Write the whole film as two sentences: the ordinary thing and strange behaviour the viewer sees; then the true mechanism and what changes in the viewer's understanding.
- One idea, one physical mechanism, revealed late. Cut any beat that only restates the title or adds mood.
- Loop: design the first and last frames together. Last line reframes the first line.

## 1. Scene contract (write before shot code)

For each 5-12 s review block, record in `review/scene-XX-<slug>/NOTES.md` or project notes:

- **Controlling idea:** what this scene makes the viewer understand or feel, in one sentence.
- **POV and lens:** whose view, focal length, height and why. Keep the camera plan repeatable.
- **Blocking:** where the subject is, what moves, where the camera is and what it reveals.
- **Three frames:** first, hardest middle and last frame. Check composition, focal point and legibility on each.
- **Key / fill / colour script:** where light comes from, and whether the colour state shifts meaning. Tie palette states to meaning.
- **Sound:** what the scene adds to the music bed, ambience and picture-anchored cues. Note any music-synced timing.
- **Transition:** what the previous scene hands off and what the next expects.
- **Claim guard:** which ledger claim is visible, and what the image must not imply.
- **Craft modules:** which modules from `templates/threejs/` this scene needs and why (`feel.ts` + `motionPost.ts` default; `weather.ts` only for atmosphere; `placeDressing.ts` for place builds; copy with `frameClock.ts`).

## 2. Picture principles

- Hand-coded Three.js/Remotion only; no AI image/video assets. Free licensed assets require ledger rows.
- Deterministic closed-form animation. No TAA, velocity reprojection blur, SSR or SSGI.
- New image or strong internal reframe per beat; no static hold longer than needed unless a deliberate short beat.
- Warm, lit, tactile, designed; ink / warm paper / amber / blueprint palette; recurring `cs.`/amber-dot motif.
- Exactly one visual wink per film: 0.5-1.5 s, silent, deadpan, PG, mechanism-tied, claim-safe.
- No dashboard/HUD slop: no frosted cards, neon bars, odometer counters, giant ALL-CAPS headline stacks or gradient words.

## 3. Review gates

- Build one scene at a time. Deliver clip, 360 px proof, stills, `NOTES.md` and `scripts/craft_review.py` packet (`metrics.json`, `report.md`, `packet.png`).
- Only the owner marks `APPROVED_LOCKED`. Never self-approve. Record `CHANGES_REQUESTED` and `REOPENED` with reasons.
- Any look/feel change to an approved scene needs a blind matched A/B: `scripts/craft_review.py --ab-old <old> --ab-new <new> --out qa/ab --ab-samples 4`. Keep `blind/ab-key.json` closed until the verdict is recorded.
- Optional structured edits in the local Review-UI: `node review-ui/server.cjs --project <project> --port 5180` (`docs/22-review-ui-phase1.md`). Look-token changes trigger a blind-A/B warning.
- Program flags are advisory starting values; the owner's eye and ear decide. Full direction rules: `docs/01-story-and-direction.md`, `docs/03-visual-language.md`.
