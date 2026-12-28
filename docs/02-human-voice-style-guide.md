# 02 — Human voice style guide

New films use **one consistent human narrator** recorded or approved for Contact Sheet. Written consent/licence must cover worldwide, perpetual Contact Sheet YouTube/social use. No synthetic, cloned or placeholder voice in a final new film, and no placeholder-voice note in a final description.

Related skills: `skills/voice-direction`, `skills/voice-performance`, `skills/human-dialogue-pass`, `skills/natural-talk-pass`, `skills/script-anti-slop`.

## Writing for the voice

- Write for the ear, not the page. One spoken paragraph first, then split into beats.
- Short sentences, concrete nouns and active verbs; explain one idea per sentence.
- Keep the persona warm, curious, clear and lightly amused. Not an announcer, not salesy, not awe-struck.
- Ask at most two questions in the film; prefer a concrete statement of the oddity.
- Read every draft aloud. If the narrator would stumble, rewrite the line.
- The house banned list: no em dash or en dash punctuation, no "not X but Y" constructions, no rule-of-three padding, no inflation phrases, no stock openers, no recap endings. Run `scripts/linter.py` before recording.

## Spoken structure

- Open on the oddity with a concrete image; do not open with "Have you ever wondered…" or a channel intro.
- Let each line answer the line before it and carry the viewer to the next image.
- Put the true reason in the final 10–15 seconds; do not spend the reveal early.
- End on a loop/button that reframes the opening line without a CTA or lesson.

## Recording and delivery

- Same narrator and recording chain across films so the channel has one recognisable voice.
- Dry, close, clean takes; remove room rumble and hiss before editing, but keep natural breath and micro-dynamics.
- Record several takes of the hook, mechanism turn and landing if needed; choose by ear, not by a metric alone.
- Keep timings locked to the actual human read; re-time captions and picture after the final voice is approved.
- The owner listens on phone speaker, earbuds and laptop. Voice score must be ≥ 7/10 with explicit owner sign-off before the brief is marked production-ready.

## Files and records

- Keep raw takes, the approved voice stem and the consent/licence path in the project.
- Record narrator name, approval flag, placeholder flag and licence path in `film-brief.json`.
- Keep the final voice stem and D/M/E stems separated in the project audio folder so the mix can be rebuilt without touching picture.
