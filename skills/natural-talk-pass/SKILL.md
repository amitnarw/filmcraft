---
name: natural-talk-pass
description: "Use when the owner asks for conversation-first, natural human talk in narration or voice-over: rewrite the script as one real person explaining something to one friend, with real questions, short turns and callbacks."
---

# Natural talk pass

Use when the owner asks for a more conversational read. It changes the delivery texture, not the house rules or the film format.

## Approach

- Write as one real person explaining the thing to one friend across a table. One thought at a time, plain words, no performance voice.
- Real questions are allowed when they sound like something a person would actually ask. Keep the film-level budget at most 2 questions; do not stack rhetorical questions as a crutch.
- Use natural turns ("But", "So", "Then", "Here's the odd part", "Well") at the start of a line when they carry the logic aloud. Do not sprinkle turns as filler.
- Let lines be uneven. A short line after a longer one is fine. Do not force every sentence to the same length or rhythm.
- Callbacks are welcome when they tie the final loop back to the first image or phrase.
- Vary sentence length and rhythm so the read is not monotone. Read every draft aloud before approving it.
- Contractions are fine when they sound natural for the narrator. Do not overuse them as a style effect.

## Keep the gates

- Still one idea, claim ledger verified, no invented facts, no AI tells: no em/en dash punctuation, no "not X but Y", no rule-of-three padding, no inflation phrases, no stock openers, no recap endings, no CTA.
- Still one consistent human narrator with written consent/licence; no synthetic, cloned or placeholder voice in a final film.
- Still 45-55 s target (roughly 150-190 words), 3-5 visual stages, reveal in the final 10-15 s, loop seam designed with the first/last frames and lines.
- Run `python scripts/linter.py <script-file>` after the rewrite and read the result aloud against the target runtime.

Pair with `skills/human-dialogue-pass` for line-by-line speech edits and `skills/script-anti-slop` for punctuation and AI-tell cleanup.
