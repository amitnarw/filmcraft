# 00 — Principles

Short, firm rules for every new Contact Sheet film. The detailed workflow lives in [`18-new-film-playbook.md`](18-new-film-playbook.md) through [`21-craft-rules.md`](21-craft-rules.md).

## What we are making

A short film a stranger watches to the end and then shows someone else. Not a content piece, a deck or a dashboard. Test every frame, line and sound against one question: would this hold up in a cinema, and does it explain one thing clearly?

## The ten rules

1. **Use the wheel before building one.** Survey what already shipped locally or under a permissive licence; adopt only what is clean, credited and compatible with the no-paid-API rule.
2. **No generated pixels.** No AI image or video generation. Picture is hand-coded Three.js/Remotion with licensed free assets where needed.
3. **No arbitrary caps.** No fixed shot count, agent cap or iteration cap. The story sets the shots; platform limits remain real. New-film format targets are in `docs/18`.
4. **One idea, child-level words.** A viewer should be able to repeat the explanation at dinner. If a picture carries it, the voice stays quiet.
5. **Every line answers the line before it.** Write one spoken paragraph, then split it into beats. Keep concrete actors and verbs.
6. **Pictures, not dashboards.** No HUD chips, frosted cards, neon bars, odometer counters or gradient headlines. In-world explanatory graphics and clean captions are format; taste still governs them.
7. **Restraint is the luxury signal.** One type moment per beat. One accent colour. Deliberate camera moves and quiet frames.
8. **Finish every frame like film.** Halation, glow, print curve, grade, lens character and grain. The clean render is the negative; `scripts/finish.py` is the print. New films start from `presets/look-new-standard.json`.
9. **Sound is half the film.** One consistent human narrator, licensed or recorded music/ambience/foley, a real licence ledger, a human listening gate, and an audio master that measures −14 LUFS ±1 and ≤ −1 dBTP on the decoded delivery.
10. **Look, name, change, verify.** Test the riskiest beat first. Inspect first/last frames, joins, small text and the 360 px phone view. Check the delivered file by measurement and by the owner's eye and ear.

## How the work proceeds

- Write the film as two sentences: this happens, so that happens.
- Lock the claim ledger, script, narrator plan and visual kit before shot code.
- Prepare the music selection pack and get the owner's choice before scenes are built.
- Build one 5–12 second scene at a time; deliver its review package; wait for `APPROVED_LOCKED`.
- On changes, compare matched A/B evidence and re-open affected scenes rather than silently rebuilding the whole film.
- Finish only after every scene is approved, then run preflight and the owner's final watch/listen/loop test.

## Project directory contract

A project created by `scripts/new_film.py` contains:

```text
<project>/
  film-brief.json / film-brief.md      draft brief to fill and approve
  sound-licence-ledger.csv             final music, ambience, foley rights
  NEW-FILM-CHECKLIST.md                default workflow checklist
  review/
    review-log.csv                     one row per scene; owner marks APPROVED_LOCKED
    scene-config.json                  structured Review-UI config
    versions/                          saved config snapshots for revert
    audit-log.jsonl                    Review-UI action log
    scene-XX-.../                      per-scene clip, stills, NOTES, craft review
  audio/review/                        cues.json, sound_craft.json, audio_master.json
  audio/music-candidates/              candidates, demos, ledgers, OWNER-CHOICE.md
  qa/craft-review/                     final craft packet (metrics.json, report.md, packet.png)
  qa/ab/                               blind matched A/B outputs
  out/                                 raw renders and finished deliverables
```

Old film directories, presets, renders and notes are not kept in Filmcraft.
