---
name: story-beat-sheet
description: "Use when turning verified facts into a short film's beat sheet: 45-55s ordinary-mystery beats with a picture, spoken line and sound cue for every line, and a looped first/last frame. Canonical for new Contact Sheet films."
---

# Story beat sheet

Turn the verified claim ledger into a 45-55 s film plan before shot code. Canonical rules live in `docs/18-new-film-playbook.md`.

## Inputs

- One idea / answer from the claim ledger, with its sources and counter-case.
- The ordinary thing and the strange behaviour the viewer sees first.
- Planned runtime (45-55 s; up to 60 s only with a written reason) and the human narrator's natural speaking pace.

## Beat sheet table

Use `templates/new-film/brief-template.md` as the working sheet. Fill one row per beat:

| Beat | Time (approx) | Spoken line | Picture (new image or visible change) | Sound cue / bed | Wink or motif |
|---|---|---|---|---|---|
| Oddity | 0-3 s | concrete oddity | ordinary thing doing the strange thing in frame 1-2 s | ambience plus first cue | motif seed |
| Wrong assumption | 3-8 s | viewer's likely guess | shows the guess plainly, no answer yet | music enters | |
| Mechanism 1 | 8-18 s | first cause step | new in-world image | cue | |
| Mechanism 2 | 18-28 s | second step | new image or strong reframe | cue | |
| Mechanism 3 | 28 s to reveal | third step | new image | cue | visual wink fits here if claim-safe |
| Reveal | final 10-15 s | true reason | payoff image | music lift/settle | |
| Loop / button | last 1-2 s | reframes first line | returns to exact first-frame composition | tails cross seam | `cs.`/amber motif |

## Rules

- 3-5 visual stages; at most 2 questions in the script.
- `runtime_sec - reveal_start_sec` must be 10-15 s.
- Target roughly 150-190 spoken words for 45-55 s; preflight accepts 130-210 as a guard.
- Every line answers the line before it and changes the picture. Cut lines that only restate the title.
- First and last lines are written together. First and last frames share composition, lighting, subject position and motion direction.
- Exactly one visual wink: 0.5-1.5 s, silent, deadpan, PG, tied to the mechanism, claim-safe, never competing with a number/name/caveat.
- No channel intro, title card, CTA, end card, fade to black or recap ending.
- No policy/estimate chain in this lane.

## Hand-off

1. Put the beat timings into 5-12 s scene blocks in `review/review-log.csv` and `review/status.md`.
2. Mirror the brief values into `film-brief.json` and run `scripts/validate_film.py` early.
3. Prepare the music selection pack (`docs/20`) and lock the global visual kit before scene builds.
4. Build one scene at a time per `docs/19`.
