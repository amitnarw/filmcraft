---
name: script-anti-slop
description: Second editing pass over narration, descriptions and docs to remove AI-sounding prose patterns (humanizer + house rules). Use before voice takes, before publishing, and on any script that sounds like copywriting.
---

# Script anti-slop (23 Dec 2026)

> **Conversation-first override (25 Dec 2026, owner decision):** when the owner asks for natural human talk, use `skills/natural-talk-pass` first; the "never open with a question", "clause-chained carriers 15-22 words" and measured Zack shape rules below do NOT apply; natural question->answer openings, short turns and callbacks win. The banned-slop list and claim gates still apply.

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
- Sentence hard limit 24 words; one new fact/idea per sentence; one numeric idea per sentence (at most two number tokens/line when linked); write numbers as words for the voice.
- 2026 Zack carriers are often 15–22 words, clause-chained with commas, punctuated by short stingers — do not chop every sentence to ≤10 words.
- Each line picks up the line before (refer-back word, shared content word or anaphora). `scripts/linter.py` checks this.
- Reading level: a 10-year-old understands every line; no adult thinks a machine wrote it.
- The words are for the voice; captions and SRT use the same clean text.

## 4. Editing procedure

1. Read the whole script aloud once. Mark any line you stumble on or would never say to a friend.
2. Run the linter: `python C:\Users\Narwal\Desktop\Filmcraft\scripts\linter.py <project>\script.json --json <project>\qa\linter.json`. Zero errors.
3. Run the humanizer pass by hand (above). Do not use a rewrite tool to invent quirks.
4. Check facts against the claim ledger while editing: no claim changes, no numbers changed, no new facts. If a number changes, update the ledger and description/pinned comment too.
5. Cut dead words, but keep the spoken length coupled to timing: e.g. a 44–45 s Zack-format film is ~133–135 tokens / 10–12 sentence units at 3.08–3.10 articulation wps (not 100–140 words for 70–90 s). If a picture already says it, delete the narration. Do not chop clause-chained carriers into all-short fragments.
6. Read aloud again. If it sounds like copywriting, repeat from step 3.
7. Only then write the film-level style setting + optional delivery brief notes and record (one style for the whole film; see `voice-performance`).

## 5. Mini scorecard

- [ ] Hook is a concrete in-world statement/action at 0.00 s resolving in one full sentence (~5–6 s); **never** a question, greeting or "in recent years" (2026 references: 67.3% statement/action, 1.8% question)
- [ ] No line is a dramatic one-line closer or fake-deep saying; carriers are clause-chained (15–22 words) with short stingers between, not all-choppy
- [ ] Spoken turns: ≥3 core connectives spread through the script (But/So/Then/Now/You see/Well/Because), longest turn-free run ≤3 (target 2), no long written-voice block
- [ ] No "Here's..." run-up, no forced triad, no repeated openings, no formal connectives (however/therefore/moreover), colons, semicolons or news timestamps
- [ ] Every claim has a ledger row and claim-owner sign-off; exact dates/periods, attribution and precision kept; counter-case acknowledged in the film or description
- [ ] Numbers are yardsticks: one numeric idea per sentence, unit + visible comparison, at most ~1.2 digit numbers/100 words, numbers written out for the voice
- [ ] Last sentence is one of the longer ones (~16–22 words, landing ~81% runtime), pays off the opening, no recap; no CTA/subscribe/end-card ask
- [ ] No first-person host persona; "you/your" used purposefully in hook/landing, not sprinkled; contractions not used as a fake-talk lever
- [ ] Linter PASS; read-aloud clean; 5–8-person cold read recorded; claim-owner signature obtained before any "passes all gates" claim

## 2026-12-25 update from reference study

Measured on 2026 Zack D. Films Shorts (55 transcribed narrated clips; 2026 n=24). Apply after the generic humanizer pass. Sources: `research/2026-12-24-reference-study/01-zack-script-language.md`, `05-synthesis-film003-rebuild-spec.md` §4.

- **Cold open in-world at 0.00 s.** Speech begins at 0.00 s in 54/55 clips; first sentence resolves at median **~5.7 s** (2026 ~6.4 s). No logo, greeting, "In recent years", or news timestamp.
- **Open on a concrete statement/action.** **67.3% (37/55)** statement/action openers (24/37 are a third-person agent/object doing something); questions only **1.8% (1/55)** — never open with a question. Avoid "Imagine"/"Have you ever" as defaults.
- **Sentence shape is longer than old Film 003's.** 2026 median **16 words** (mean ~15.7; 22.6% ≤10; 21.3% >20; p90 24) vs old Film 003 median **7 words** (65% ≤10). Write **clause-chained carriers** (15–22 words, comma-linked, one new fact/idea, old subject carried forward) plus short stingers (≤5 words are only ~5% of reference sentences, used at a pivot, then back to a full sentence). Not all-choppy bullet fragments.
- **Turns carry the logic aloud.** 2026 averages **~2.4 core sentence-initial turns/video** (But/So/Then/Now/You see/Well/Because; 37.7% of sentences start on one), first at median **~9.6 s** (~24.8% runtime); **longest turn-free run ≤2 sentences typical** (p90 4.7, max 8). Avoid long written-voice blocks: old Film 003's 85-word L6–L9 block = **45.9%** of the script (12-sentence, 123-word turn-free run) was the failure. No formal connectives (0 in 5,821 reference words), no semicolons/colons (0 in 381 sentences), no news timestamps.
- **Numbers are yardsticks.** ~**1.20 digit numbers/100 words**; **69%** of clips contain a number somewhere; **one numeric idea per sentence** (51/60 merged number-bearing sentences carry one; none ≥4); unit the ear can hold; approximate when approximate; convert to a visible comparison ("enough to…"). **14/31** clips include a number in the final sentence. Exact figures/dates follow the claim ledger; never invent a comparison.
- **Endings land at ~81% runtime** as a longer sentence (median **~19 words** vs 15 overall), often opening on a connective and echoing sentence 1 (~25–29/55). **0/55** have any CTA/subscribe/like/comment/bell ask. No recap, no moral, no question ending.
- **Terms:** name a term in the same breath and gloss it ("called / known as", or a plain appositive), ~one term per explainer; never leave a market/technical term stack unglossed.
- **Do not over-tune:** contractions are **not** the lever (reference **1.36/100 words**; old Film 003 already 1.62); no first-person host persona (0–9 tokens across 55 clips, only asides); **"you/your" is optional** (26/55 clips never say it) but useful in hook/landing — concrete actors matter more.

### Script gate checklist (Zack-format)

1. **Claims (claim-owner, blocking):** every sentence maps to the claim ledger; exact dates/periods, attribution and precision kept or explicitly waived by the claim owner; every exact figure/date/scope has an on-screen chip ≥1.5 s; no invented comparisons; derived figures need sign-off. Do not alter claim wording on your own authority.
2. **Spoken length / timing coupled:** e.g. **133–135 tokens at 3.08–3.10 articulation wps** for 44.4–45.0 s (`total = N/p + 1.40 s`; 134 nominal); 10–12 sentence units; pilot must project ≥3.08; do not trim without re-solving the coupling.
3. **Shape:** ≥3 core sentence-initial turns; first ≤8 s, last ≥65% runtime; longest turn-free run ≤3 (target 2); ≥3 carriers ≥15 words, ≥2 short ≤8; final sentence 16–22 words and only call it "longest" if true; max sentence ≤22; 0–1 question, never opening; 0 CTA; 0 first-person; 0 formal connectives/colons/em dashes/timestamps.
4. **Terms/numbers:** ≤1 new core concept per sentence; linked labels may share a sentence only if each is glossed in voice or chip; ≤4 numeric sentences; one numeric idea per sentence; every spoken number has its exact on-screen figure/unit.
5. **Read-aloud / cold read (blocking):** read aloud; then **5–8 naive readers/listeners** retell the chain and record answers verbatim; fix the first confusion. No "passes all gates" claim without claim-owner sign-off (gate 1) and recorded cold-read (gate 5).

**Worked example:** `research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md` §4.7–4.8 — the 134-token, 10-sentence draft passes **gates 2–4 only** (shape/counts/timing/number-count arithmetic and the redefined term gate); **gate 1 (claim-owner signature) and gate 5 (5–8-person cold read) remain OPEN**, and it must not be voiced before gate 1 signs.

*Source: research/2026-12-24-reference-study (25 Dec 2026, 3 audit rounds pass).*
