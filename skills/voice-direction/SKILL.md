---
name: voice-direction
description: "Use when recording or approving narration for a new Contact Sheet film: one consistent human narrator, written consent/licence, clean recording chain, no synthetic, cloned or placeholder voice in final."
---

# Voice direction

All new films use **one consistent human narrator** for Contact Sheet. This is the channel voice. Companion: `skills/voice-performance`, `docs/02-human-voice-style-guide.md`, `docs/18-new-film-playbook.md`.

## Rules

- Same narrator, same tone, same recording chain from film to film. No fictional biography needed.
- Written consent/licence on file covering Contact Sheet YouTube/social channels, worldwide, perpetual, plus any explicitly agreed derivative use.
- **No synthetic, cloned or placeholder voice in a final new film.** No TTS/AI narration, no placeholder-voice note in a final description.
- Record in the brief: narrator name, `type: "human"`, consent/licence path, approved flag, placeholder flag false.

## Recording

- Dry, close, clean takes. Remove room rumble and hiss before editing but keep natural breath and micro-dynamics.
- Quiet room, consistent mic distance and gain across all lines and films. Keep raw takes and the approved voice stem with the project.
- Record the hook, mechanism turn and landing first; several takes of those lines are worth the time. Choose by ear, not only by a metric.
- Keep dialogue/music/ambience/effects stems separated so the final mix can be rebuilt without touching picture.
- Lock timings to the actual approved human read; re-time captions and picture after the voice is approved.

## Tone and delivery

- Warm, curious, clear, lightly amused, conversational. Not announcer, salesy, lecturing or awe-struck.
- Plain child-level words, natural pace and pauses. Let a line land; do not rush the reveal.
- At most 2 questions in the film; avoid rising announcer pitch on every sentence.
- Read the script aloud before recording; run `scripts/linter.py`. Run `skills/human-dialogue-pass` / `natural-talk-pass` when the owner asks for a more conversational read.

## Approval gate

- Audition on phone speaker, earbuds and laptop.
- Voice score ≥ 7/10 with explicit owner sign-off recorded in the brief before status becomes `production-ready`.
- Preflight checks human narrator, approval, not-placeholder and licence recorded. A placeholder voice fails.
