---
name: script-anti-slop
description: Second editing pass over narration, descriptions and docs to remove AI-sounding prose patterns and house-rule tells. Use before voice recording, before publishing, and on any script that sounds like copywriting.
---

# Script anti-slop

Apply this after the story is structurally sound and before recording or publishing.

## House rules (hard)

- No em dash or en dash punctuation. Use commas, colons, full stops or line breaks.
- No "not X but Y" / "not just X, it's Y" constructions.
- No rule-of-three padding or rhythmic triplets that add no fact.
- No inflation phrases: "game-changing", "revolutionary", "unlock", "dive into", "harness", "seamless", "cutting-edge", "the future of".
- No stock openers: "Have you ever wondered…", "Did you know…", "In today's world…", "Picture this…", "Imagine a world where…".
- No recap endings, moral lessons, CTAs or "Thanks for watching".
- No fake curiosity gaps or unanswered bait.
- No claim or number that is not in the claim ledger.

## Shape

- Open on the concrete oddity, a real image the viewer can see in the first 1-2 seconds. No channel intro or title card.
- Each line answers the line before it. If a line only restates the title or adds a mood aside, cut it.
- Prefer concrete nouns and active verbs. Explain one idea per sentence for a spoken human narrator.
- Target roughly 150-190 words for 45-55 s; preflight accepts 130-210 as a guard.
- At most 2 questions in the film. Prefer stating the viewer's wrong belief as a sentence the next line answers.
- Reveal lands in the final 10-15 s. Last line reframes the first; the opening and closing images match as a loop.
- Title: clean, names the ordinary thing plus the oddity, ≤ 100 chars (ideally 35-60), no hashtags.
- Description: first 1-2 lines say what the viewer will learn, then 2-5 primary/official source links, required credits and a method note only if true.

## Pass procedure

1. Read the draft aloud. Mark every place the narrator would stumble or sound like an announcer.
2. Cut or rewrite each marked line. Delete filler transitions and repeated ideas.
3. Check punctuation against the banned list (dashes, stock constructions).
4. Run `python scripts/linter.py <script-file>` and fix every flagged line.
5. Re-read aloud and time it against the 45-55 s target and the approved human read.

For a more conversational read when the owner asks, pair this with `skills/natural-talk-pass` and `skills/human-dialogue-pass`. This pass never overrides the claim ledger, the human narrator rule or the scene review gate.
