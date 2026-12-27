---
name: human-dialogue-pass
description: "Use when rewriting narration so it sounds like a person talking to a child: linked lines, sparse words, zero AI tells. Run the linter until it passes."
---

# Human dialogue pass

> **Conversation-first override (25 Dec 2026, owner decision):** when the owner asks for natural human talk, use `skills/natural-talk-pass` first; the "never open with a question", "clause-chained carriers 15-22 words" and measured Zack shape rules below do NOT apply; natural question->answer openings, short turns and callbacks win. The banned-slop list and claim gates still apply.

Input: a draft script (lines with ids). Output: `script.json` that passes `scripts/linter.py` with zero errors.

## Procedure
1. **Merge all lines into one paragraph.** Fix it at paragraph level: does every sentence follow from the one before?
2. **Cut.** For a 44–45 s Zack-format film the spoken budget is ~**133–135 tokens / 10–12 sentence units** at 3.08–3.10 articulation wps (worked example: `05` §4.7, 134 tokens, 10 sentences, ~44.6–44.9 s). The old 100–140 words for a 70–90 s film is a different (legacy) format; do not mix them. Delete adjectives, delete second numbers, delete explanations the picture already gives — but keep the clause-chained carriers (see 2026 update below).
3. **Downgrade vocabulary.** Replace every abstract/technical word with the word a 10-year-old uses ("get it all there", "place to stay", "came home"). Name a technical term in the same breath and gloss it ("called / known as", or a plain appositive), or cut it.
4. **Break into lines at natural breaths**, one beat per line. Each line after the first must pick up the line before (that, this, it, they, and, but, so…), repeat a content word / anaphor, or turn audibly with a core connective. Lines and sentences are not the same: 2026 references use longer clause-chained sentences (median ~16 words) with short stingers, not all-choppy fragments.
5. **Kill the banned list** (`docs/02-human-voice-style-guide.md`): em/en dashes, "not X but Y", "not just", rule-of-three lists, inflation ("first time in history"), fake questions, hedging, recap endings, stock verbs and adjectives.
6. **Verify facts.** Any fact that changed gets rewritten plainly (no "if" hedging when the event happened).
7. **Run the linter**:
   ```
   python C:\Users\Narwal\Desktop\Filmcraft\scripts\linter.py <project>\script.json --json <project>\qa\linter.json
   ```
   Zero errors required. Warnings: ALL-CAPS acronyms are fine; anything else needs a reason.
8. **Read aloud** once, check the script-gate checklist below (claims, timing, shape, terms, cold read), then hand to `voice-direction`. Do not call a draft signed off just because gates 2–4 pass; gate 1 (claim-owner) and gate 5 (5–8-person cold read) are separate blocking gates.

## Quick self-test
"It won't be one building. More like a chain of small outposts, spread across the surface." Good.
"Not one outpost, but a chain of sites across the lunar surface." Bad (not-but, abstract, long).

## Additions from the humanizer pass (23 Dec 2026)

Full list and sources: `skills/script-anti-slop/SKILL.md`, `docs/08-research-and-visual-anti-slop.md`, `skills/vendor/humanizer/`.

Cut these on the second read (our linter may not catch them yet):

- **One-line dramatic closers and fragments.** "A promise." "That's the real win." "No hacks. No workarounds." Say the thing instead.
- **Sayings that sound deep.** "At its core", "what really matters", "the currency of".
- **Staged run-up.** "Here's what you need to know", "The part nobody tells you".
- **Forced triads.** Three items only when they are three distinct real things.
- **Repeated sentence openings.** Three sentences starting "It..." in a row.
- **Inflated significance.** "Watershed", "milestone", "a new era".
- **Shallow -ing phrases.** "highlighting", "underscoring", "reflecting" with no real consequence.
- **Borrowed authority.** "Experts say" without a name and what they said.
- **Chatbot residue.** Greetings, "Great question", "I hope this helps", "Want me to go deeper?" in narration.

## Performance direction

After the words pass, one **film-wide** style setting is the default (`none`, or an identical short neutral tag on every line) — do **not** prepend a different style tag per line and pick takes by measurement (retracted 25 Dec 2026). Optional per-line `delivery` notes (`emphasis`, `pace`) are brief/audition notes, not per-line prefixes. Persona: the smart friend at the kitchen table, slightly annoyed he has to explain this, still finding it a little funny. Tone recipes and tags: `docs/02-human-voice-style-guide.md` ("Performance layer") and `skills/voice-performance/SKILL.md` §4/§10.

## 2026-12-25 update from reference study

Measured against 2026 Zack D. Films Shorts (55 transcribed narrated clips; 2026 n=24) — rewrite the spoken script to these rules, not to generic "short choppy" advice. Details: `research/2026-12-24-reference-study/01-zack-script-language.md`, `05-synthesis-film003-rebuild-spec.md` §4.

- **Cold open in-world at 0.00 s.** Speech starts immediately (54/55 clips at 0.00 s); no logo, greeting, host intro, "in recent years", or news timestamp. First sentence resolves at median **~5.7 s** (2026 ~6.4 s) — one full concrete sentence, not a 1-second slogan.
- **Open on a statement/action, not a question.** **67.3% (37/55)** of narrated clips open on statement/action (24 of 37 are a third-person agent/object already doing something); questions are **1.8% (1/55)** — never open with a question, "Have you ever", "Imagine" as default, or a category label.
- **2026 sentences are longer than old Film 003's.** Reference median **16 words** (mean ~15.7; 22.6% ≤10, 21.3% >20, p90 24) vs old Film 003 median **7 words** (65% ≤10). Write **clause-chained carriers** (15–22 words, comma-linked, one new fact/idea, old subject carried forward) interspersed with short stingers (≤5 words are only ~5% of reference sentences, used as a pivot/accent, then return to a full sentence). Not all-choppy; not equal short bullets.
- **Turns are spoken glue, spread through the film.** 2026 averages **~2.4 core sentence-initial turns/video** (But/So/Then/Now/You see/Well/Because; 37.7% of sentences start on one), first at median **~9.6 s** (~24.8% runtime); **longest turn-free run ≤2 sentences typical** (p90 ~4.7, max 8). Old Film 003's failure was a **12-sentence, 123-word turn-free run**; its **85-word L6–L9 block = 45.9%** of the script was one contiguous written-voice block. Avoid long written-voice blocks: institutions/processes as subjects, undefined market terms, stacked nominal abstractions, wire-copy colons, hedged attribution, exact unglossed figures.
- **Numbers are yardsticks, not data dumps.** About **1.20 digit numbers/100 words**; **69% of clips contain a number somewhere**; **one numeric idea per sentence** (51/60 number-bearing merged sentences carry exactly one; none carry ≥4); put a unit the ear can hold, an approximator if approximate, and convert to something visible ("enough to…"). **14/31** clips end on a number; numbers appear in hooks, middle, and landing — not only in a "steps" list. Exact figures/dates/attribution follow the claim ledger and screen chips; do not invent comparisons.
- **Endings land, they do not summarise or ask.** Final sentence starts at median **~80.8% runtime**, is longer (median **~19 words** vs 15 overall), often opens with a connective, and often echoes sentence 1 (~25–29/55). **0/55** contain subscribe/like/comment/bell/channel CTA; **0/55** open with a formal connective; avoid fake-formal connectives (however/therefore/moreover/thus), semicolons/colons, and recap endings.
- **Terms:** name a technical term in the same breath and say what it does ("called / known as / translates to", or an appositive gloss), ~one term per explainer; no unglossed term stacks.
- **Do not over-tune style levers:** contractions are **not** the lever (reference 1.36/100 words; old Film 003 already 1.62 — don't sprinkle them); **no first-person host persona** (only 0–9 tokens across 55 clips, always an aside); **"you/your" is optional** (26/55 clips never say it) but useful in the hook and landing — concrete actors matter more; avoid longer If/When hooks unless the format calls for one (2026 first turn often comes from So/But/Then).

### Script gate checklist (Zack-format)

1. **Claims (claim-owner, blocking):** every sentence maps to the claim ledger; exact dates/periods, attribution ("PJM's independent monitor estimates"), and precision ("twenty-nine point four billion dollars") preserved or explicitly waived by the claim owner; every exact figure/date/scope has an on-screen chip ≥1.5 s; no invented comparisons; derived figures need sign-off. Never rewrite a claim on your own authority.
2. **Spoken length / timing coupled:** e.g. 133–135 tokens at 3.08–3.10 articulation wps for a 44.4–45.0 s film (`total = N/p + 1.40 s`; 134 nominal); 10–12 sentence units; do not trim blindly without re-solving the coupling; pilot must project ≥3.08.
3. **Shape:** ≥3 core sentence-initial turns; first ≤8 s, last ≥65% runtime; longest turn-free run ≤3 (target 2); ≥3 carriers ≥15 words and ≥2 short ≤8; final sentence 16–22 words and only called "longest" if true; max sentence ≤22; 0–1 question, never opening; 0 CTA; 0 first-person; 0 formal connectives/colons/em dashes; 0 news timestamps.
4. **Terms/numbers:** ≤1 new core concept per sentence; linked labels may share a sentence only if each is glossed in voice or chip; ≤4 numeric sentences; one numeric idea per sentence; every spoken number has its exact on-screen figure/unit.
5. **Read-aloud / cold read (blocking):** read aloud; then **5–8 naive readers/listeners** retell the chain (data centres pay → grid stays ready → costs spread → cap jumped → estimate → law covers new only → existing costs stay); fix first confusion; record answers verbatim. No "passes all gates" claim without claim-owner sign-off on gate 1 and the recorded cold-read result on gate 5.

**Worked example:** `research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md` §4.7–4.8 — the 134-token, 10-sentence draft passes script **gates 2–4 only** (shape/counts/timing/number-count arithmetic and the redefined term gate); **gate 1 (claim-owner signature)** and **gate 5 (5–8-person cold read)** remain **OPEN**, and it must not be voiced before gate 1 signs.

*Source: research/2026-12-24-reference-study (25 Dec 2026, 3 audit rounds pass).*
