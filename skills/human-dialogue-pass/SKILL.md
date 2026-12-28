---
name: human-dialogue-pass
description: "Use when rewriting narration so it sounds like a person explaining something clearly: linked lines, sparse concrete words, natural spoken rhythm and zero AI tells. Run the linter until it passes."
---

# Human dialogue pass

Rewrite for a warm, curious, lightly amused human narrator talking to one viewer. Keep the facts and the claim ledger intact.

## What to do

1. **Start from the spoken paragraph.** Write what a person would actually say out loud, then split it into caption/beat chunks. Do not paste written-essay sentences into the voice track.
2. **Link every line to the one before it.** Each line should answer, extend or turn the previous line. Cut lines that only restate the title or add atmosphere.
3. **Use concrete nouns and active verbs.** Name the thing, what it does and what changes. Prefer short ordinary words a child can follow.
4. **Keep the explanation visual.** Every line should make the viewer see a new image or a strong reframe. If the picture already carries it, keep the voice quiet.
5. **Read it aloud.** Fix anything the mouth trips over: stacked consonants, long subordinate clauses, repeated sounds, words the narrator would not say. Mark breath points and natural pauses.
6. **Keep the format shape:** 45-55 s target, roughly 150-190 words, at most 2 questions, reveal in the final 10-15 s, last line reframes the first.
7. **Run the linter:** `python scripts/linter.py <script-file>`. Fix every flagged line.
8. **Re-time to the approved human read.** After recording, conform caption timing and picture to the real take.

## What to cut

- Stock openers ("Have you ever wondered…", "Did you know…"), channel intros and title cards.
- Em/en dash punctuation, "not X but Y", rule-of-three padding, inflation phrases, recap endings and CTAs.
- Doubled ideas, "basically/actually/really" filler, and any number, name or claim not in the ledger.
- Announcer cadence and sales energy. Warm, clear, lightly amused, conversational.

For an explicitly conversational/owner-directed rewrite, use `skills/natural-talk-pass`; for punctuation and AI-tell cleanup, use `skills/script-anti-slop`.
