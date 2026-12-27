---
name: natural-talk-pass
description: "Use when the owner asks for conversation-first, natural human talk in narration or voice-over: rewrite the script as one real person explaining something to one friend, with real question-and-answer openings, short turns and callbacks. Overrides the 25 Dec 2026 Zack-format 'never open with a question' and 15-22-word clause-chained carrier rules."
---

# Natural talk pass (25 Dec 2026, Film 003)

**Purpose:** rewrite narration or voice-over so it sounds like one real person explaining something to a friend, not an explainer article read aloud. This is the conversation-first path for films where the owner wants plain, connected human talk.

**Status:** owner decision, 25 Dec 2026, Film 003. Target example: "Have you seen recent increase in your power bill? This is because of AI." (owner's wording; our Film 003 draft is "Have you noticed your power bill going up? Part of that is because of AI.")

## Override (25 Dec 2026, owner decision)

When the owner asks for natural human talk, this skill runs first and wins over the measured Zack-format shape rules in `human-dialogue-pass` and `script-anti-slop`:

- Opening on a real question or observation the listener would ask is allowed and preferred.
- Clause-chained carriers of 15-22 words, "never open with a question", sentence medians, turn counts, carrier quotas and "not all-choppy" do NOT apply.
- Natural question to answer openings, short turns (3-8 words is fine), callbacks and everyday words win.
- Still in force: the banned-slop list (`script-anti-slop`, `vendor/humanizer`), linkage (each line picks up the line before), the claim ledger, and claim-owner sign-off.

## Method

1. **Write the whole thing as one person talking to one friend.** Pick the friend and the kitchen table. Not an audience, not a viewer, not "everyone".
2. **Start with a real question or observation the listener would actually ask.** "Have you noticed your power bill going up?" is a question a friend would ask. It is not fake suspense ("The result?").
3. **Answer immediately.** Question then answer, in the next breath (an adjacency pair). Do not hold the answer back for a reveal.
4. **One thought per breath.** Short turns, one idea each. Join them with that, it, those, the old costs, including yours, so, but, because.
5. **Use everyday words.** "ton of electricity", "giant data centers", "hit its cap", "old costs". No jargon, no legal citations, no numbers stacked. One number per sentence when a number is needed.
6. **Call back.** "Part of that", "Those places", "They pay for what they use", "those costs", "the old costs", "including yours". The listener should never wonder what "it" means.
7. **Contractions only where natural.** "You're", "it's", "isn't". Do not sprinkle them as a talk lever.
8. **Read it aloud.** Cut anything you would not say to a friend at that table.
9. **Cut AI patterns** from `script-anti-slop` and `vendor/humanizer`: one-line dramatic closers, staged run-ups, forced triads, stacked hedges, "not just X but Y", fake-deep sayings, shallow -ing phrases.
10. **Compare side by side** with the 23 Dec humanizer rules and the owner's example (table below).
11. **Final gate is a human ear and a cold read, not a linter.** Read it cold to one person and ask them to retell it. If they stumble or ask what "it" means, fix the line.

## Do not do

- No "AI is part of why" essay cadence. Answer like a person: "Part of that is because of AI."
- No "enormous amount". Say "a ton of electricity" if that is what a person says, or a plain number.
- No "clause-chained carrier" padding to hit a 15-22-word shape.
- No staged run-ups: "Here's the thing", "Here's why", "The part nobody tells you".
- No one-line dramatic closers: "A promise." "That's the real win." "Every month."
- No forced triads. Two real things are enough.
- No "isn't just X but Y", "not just", "more than just".
- No stacked hedges ("could potentially", "might arguably"). Keep real uncertainty once, plainly.
- No jargon glosses as footnotes ("capacity costs, that is, ..."). Gloss in the same breath or put it on screen.
- Do not let plain speech change a fact. Plain wording cannot soften a number, an attribution, a scope or a caveat. Flag it to the claim owner.

## Before and after

| Old (Zack-shape draft) | New (natural talk) | Why |
|---|---|---|
| "Your power bill keeps going up. AI is part of why." | "Have you noticed your power bill going up? Part of that is because of AI." | Real listener question, immediate answer, "Part of that" calls back to the bill, "is because of" is how a person says cause. |

More Film 003 lines: "The price of that backup power? It just hit its cap." / "But the old costs? You're still paying those." / "Including yours."

## Compared with the 23 Dec humanizer rules

| Rule | 23 Dec humanizer / anti-slop | Natural talk pass (25 Dec) |
|---|---|---|
| Opening | fake suspense questions banned; state the thing | a real listener question is allowed first, answered next line |
| Shape | vary rhythm; 2026 Zack carriers 15-22 words | one thought per breath; short turns allowed; cut padding |
| Order | state the thing, then explain | question, immediate answer, then the why |
| Cohesion | each line picks up the line before (linter) | plain callbacks: that, it, those costs, the old costs, including yours |
| Banned list | one-line closers, run-ups, triads, "isn't just", hedges, inflation | same list still applies |
| Gate | linter zero errors + claim owner | human ear / cold read first; linter is a smoke alarm only |

## Worked method (5 passes)

1. **Whole-paragraph read.** Merge every block into one paragraph. Does each sentence answer or follow the one before? Mark any sentence that sounds written, not spoken.
2. **Question/answer restructure.** Rewrite the opening as a real question or observation. Answer it in the next line. Break long written sentences into question, answer, reason, consequence.
3. **Cut 20%.** Delete adjectives, second numbers, repeated ideas, explanations the picture already gives, and any line you would not say out loud.
4. **Read aloud.** Stumble, breathless spots, and "would I say this?" are errors. Check callbacks: every "it", "that", "those" has one clear thing it points to.
5. **Claim check.** Map every sentence to the claim ledger. Keep "part of", "estimates", exact figures and plain glosses. Mark sign-off items for the claim owner. Plain speech cannot change facts; the claim owner still signs the fact wording.

## Film 003 worked example

`research/2026-12-25-film003-conversation-first/script.md` and `script.json`: 3 blocks, 19 sentences, 138 tokens. DRAFT for owner ear and claim-owner sign-off, not voiced yet. Open flags: "part of that" (C1), "backup power" gloss, derived 11.68x ("more than eleven times higher"), "the grid's independent monitor" gloss, unrounded $29.4B with four-auction scope on screen, "a law made" wording with rulemaking caveat on screen.

## Sources and related

- `skills/human-dialogue-pass/SKILL.md`: smart friend at the kitchen table, every line picks up the line before, 10-year-old words, read aloud.
- `skills/script-anti-slop/SKILL.md`, `skills/vendor/humanizer/SKILL.md`: banned AI patterns.
- `skills/vendor/screenwriting-skills/plugins/screenwriting/skills/sw-dialogue`: dialogue as action, listening, cut on-the-nose exposition.
- `docs/02-human-voice-style-guide.md`: banned list, linkage, "humans talk less than writers think".
- Conversation analysis (adjacency pairs, turn-taking, repair, preference): https://en.wikipedia.org/wiki/Conversation_analysis
- Craft note on natural dialogue (selected, not transcribed): https://janetwhardy.com/write-dialogue-that-sounds-natural
