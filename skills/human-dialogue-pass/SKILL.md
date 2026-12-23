---
name: human-dialogue-pass
description: Rewrite narration so it sounds like a person talking to a child: linked lines, sparse words, zero AI tells. Run the linter until it passes.
---

# Human dialogue pass

Input: a draft script (lines with ids). Output: `script.json` that passes `scripts/linter.py` with zero errors.

## Procedure
1. **Merge all lines into one paragraph.** Fix it at paragraph level: does every sentence follow from the one before?
2. **Cut.** Target 100–140 words for a 70–90 s film. Delete adjectives, delete second numbers, delete explanations the picture already gives.
3. **Downgrade vocabulary.** Replace every abstract/technical word with the word a 10-year-old uses ("get it all there", "place to stay", "came home").
4. **Break into lines at natural breaths**, one beat per line. Each line after the first must start with a refer-back (that, this, it, they, and, but, so…) or repeat a content word / anaphor from the line before.
5. **Kill the banned list** (`docs/02-human-voice-style-guide.md`): em/en dashes, "not X but Y", "not just", rule-of-three lists, inflation ("first time in history"), fake questions, hedging, recap endings, stock verbs and adjectives.
6. **Verify facts.** Any fact that changed gets rewritten plainly (no "if" hedging when the event happened).
7. **Run the linter**:
   ```
   python C:\Users\Narwal\Desktop\Filmcraft\scripts\linter.py <project>\script.json --json <project>\qa\linter.json
   ```
   Zero errors required. Warnings: ALL-CAPS acronyms are fine; anything else needs a reason.
8. **Read aloud** once, then hand to `voice-direction`.

## Quick self-test
"It won't be one building. More like a chain of small outposts, spread across the surface." Good.
"Not one outpost, but a chain of sites across the lunar surface." Bad (not-but, abstract, long).
