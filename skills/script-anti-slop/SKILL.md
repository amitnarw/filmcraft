---
name: script-anti-slop
description: Second editing pass over narration, descriptions and docs to remove AI-sounding prose patterns (humanizer + house rules). Use before voice takes, before publishing, and on any script that sounds like copywriting.
---

# Script anti-slop (23 Dec 2026)

Use after `human-dialogue-pass`, before `voice-performance`. Sources: `docs/08-research-and-visual-anti-slop.md`, `docs/02-human-voice-style-guide.md`, `skills/vendor/humanizer/SKILL.md` (MIT, blader/humanizer v5.0.2).

## 1. First rule

**State the thing.** Do not dress a plain fact as a revelation. The pattern that wrecked the first Film 002 draft: "Part of your electric bill buys something you never use. A promise." That is a one-line dramatic closer. A real person says: "Part of your electric bill pays for power you never used." Then explains.

## 2. Patterns to cut

### Already caught by `scripts/linter.py`

- em dash, en dash, double-hyphen dashes
- "not X but Y", "not just", "not only", "more than just", "isn't just"
- stock verbs/adjectives (serves as, stands as, pivotal, landmark, iconic, groundbreaking, seamless, meticulous, vibrant, bustling, tapestry, testament, journey, realm, delve, unleash, showcase, underscore, elevate, harness, leverage...)
- inflation ("first time in history", "never before seen")
- stock openers ("In a world where", "Imagine", "Picture this", "Here's the thing", "Let's dive in", "But wait")
- fake suspense questions ("The result?", "Why does this matter?")
- recap endings, hedging, abstract business words

### Humanizer patterns not all caught by the linter

- **One-line dramatic closers and fragments.** "A promise." "That's the real win." "No hacks. No workarounds." "Let that sink in."
  - Bad: "Part of your electric bill buys something you never use. A promise."
  - Good: "Part of your electric bill pays for a promise." (then show what the promise is)
- **Sayings that sound deep.** "At its core", "what really matters", "the currency of", "the architecture of". Say what happened.
- **Staged run-up before the point.** "Here's what you need to know", "The part nobody tells you", "Here's why". Name the thing.
- **Forced triads.** Three items in a row when only two are real. Keep the real ones.
- **Repeated sentence openings.** Three sentences starting "It..." or "They..." in a row. Combine or start with the action.
- **Inflated significance.** "Watershed", "milestone", "a new era", "a game changer".
- **Shallow -ing phrases.** "highlighting", "underscoring", "reflecting", "showcasing" with no real consequence.
- **Borrowed authority.** "Experts say", "studies show" without a name and what was said. Name the monitor, the lab, the agency.
- **Chatbot residue.** "Great question", "I hope this helps", "Want me to go deeper?", "As an AI".
- **Talking about the document instead of the subject.** "This chart shows", "The table below compares" unless the film is about reading the chart.
- **Arguing with no one.** "I'm not saying X. Don't get me wrong." Cut the invented objection.
- **Stacked hedges.** "could potentially", "might arguably". Keep real uncertainty, cut the padding.

## 3. House rules that override humanizer

- No em/en dashes. Use a full stop, comma or parentheses.
- No exclamation marks, no ellipses for fake drama.
- No ALL-CAPS except real acronyms.
- Sentence hard limit 24 words; one fact per sentence; at most two numbers per line; write numbers as words for the voice.
- Each line picks up the line before (refer-back word, shared content word or anaphora). `scripts/linter.py` checks this.
- Reading level: a 10-year-old understands every line; no adult thinks a machine wrote it.
- The words are for the voice; captions and SRT use the same clean text.

## 4. Editing procedure

1. Read the whole script aloud once. Mark any line you stumble on or would never say to a friend.
2. Run the linter: `python C:\Users\Narwal\Desktop\Filmcraft\scripts\linter.py <project>\script.json --json <project>\qa\linter.json`. Zero errors.
3. Run the humanizer pass by hand (above). Do not use a rewrite tool to invent quirks.
4. Check facts against the claim ledger while editing: no claim changes, no numbers changed, no new facts. If a number changes, update the ledger and description/pinned comment too.
5. Cut 10% of the words. Then cut five more. If a picture already says it, delete the narration.
6. Read aloud again. If it sounds like copywriting, repeat from step 3.
7. Only then write `delivery` notes and record.

## 5. Mini scorecard

- [ ] Hook is a real question or hard fact, answered in the next line
- [ ] No line is a dramatic one-line closer or fake-deep saying
- [ ] No "Here's..." run-up, no forced triad, no repeated openings
- [ ] Every claim has a ledger row; counter-case is acknowledged in the film or description
- [ ] Numbers written out for the voice; at most two per line
- [ ] Last line pays off the first; no recap
- [ ] Linter PASS; read-aloud clean
