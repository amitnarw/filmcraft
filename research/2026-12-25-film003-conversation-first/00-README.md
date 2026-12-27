# Film 003 conversation-first: natural talk pass, overrides and new script

*25 Dec 2026. Owner decision: our own 25 Dec 2026 Zack-format updates ("never open with a question", "clause-chained carriers of 15-22 words, not short choppy sentences") made the scripts sound like AI explainers. The owner rejected that and gave the target example: "Have you seen recent increase in your power bill? This is because of AI." This folder records the skill audit, external sources, the new skill, the dated overrides and the new Film 003 draft. Nothing here was voiced.*

## 1. Audit of existing skills and docs

What we already had, what helped, and what conflicted:

| Source | What helped (kept) | What conflicted (overridden for conversation-first work) |
|---|---|---|
| `skills/human-dialogue-pass` (base, pre-25-Dec rules) | Smart friend at the kitchen table, slightly annoyed but finding it a little funny. Every line picks up the line before. 10-year-old words. Read aloud. Banned list. Claim gates. | Its **2026-12-25 update from reference study**: "Open on a statement/action, not a question" and "never open with a question"; "clause-chained carriers (15-22 words) ... not all-choppy"; the shape gate checklist (>=3 carriers >=15 words, max sentence <=22, 0-1 question never opening, turn counts) and "no first-person host persona". |
| `skills/script-anti-slop` + `skills/vendor/humanizer` | Banned slop patterns: em dashes, "not X but Y", "not just", inflation, stock openers, one-line dramatic closers, staged run-ups, forced triads, stacked hedges, borrowed authority, chatbot residue. The "state the thing" first rule. Claim preservation. | Its **2026-12-25 update** repeats the same Zack shape rules: "never open with a question", 15-22-word carriers, "not all-choppy", last sentence 16-22 words, contractions "not the lever". |
| `skills/vendor/screenwriting-skills/plugins/screenwriting/skills/sw-dialogue` | Dialogue as action, exposition as ammunition, listening, cut on-the-nose exposition, cover-the-names test, cut speeches. Craft only, used as thinking tools, not copied. | Its own framing is film/stage scenes and character voice, not one-person explainer narration. In this checkout its `SKILL.md` body renders as mojibake (encoding damage), so only its English frontmatter description was used; no edits made to the vendor skill. |
| `docs/02-human-voice-style-guide.md` | The banned list (dashes, "not X but Y", rule-of-three, inflation, stock openers, fake suspense questions, hedging, recap endings, stock verbs), linkage test, "humans talk less than writers think", child-level words, "starting with And, But or So is good". The "curious hook: a real question aimed at you; answer next line" tone recipe already pointed this way. | The **2026-12-25 reference-study update** block at the top (measured Zack envelope, no question openings, no per-line style). The banned list and linkage stay. |
| `skills/vendor/film-skills/skills/film-blockout` | Measured 3D locations: build the set and cameras in a measured scene, review cameras before first frames, record unmeasured dimensions. Useful when Film 003's 3D proof moves past greybox. | Its workflow assumes a film-project folder layout and first-frame gates; not run for this text-only task. |
| `skills/director-pass` | Controlling idea, per-beat scene contract, POV/lens, three frames per beat, value change per beat, artifact pass. Keeps the 3D visuals purposeful, not decorative. | Its controlling-idea and "what turns" columns must not push the narration back into essay cadence. |
| `skills/anti-slop-audit` | Banned design devices: giant ALL-CAPS headlines, HUD chips, frosted glass, stat cards, odometer numbers, neon bars, captions over busy detail. Applies to the 3D proof stills. | Its dated Zack-format exceptions (in-world graphics, outlined captions) are about visuals, not voice; not changed here. |

Also relevant, not edited: `skills/research-fact-ledger` + `research/2026-12-24-power-bill/01-claim-ledger.md` (C1-C10 claim mapping); `research/2026-12-25-film003-draft-v3/claim-map.md` (prior flag history used for the guard notes).

## 2. External research notes (checked 25 Dec 2026)

Honest access status matters here. Only one of the three suggested external sources could actually be read from this machine.

1. **Conversation analysis (Wikipedia).** URL: https://en.wikipedia.org/wiki/Conversation_analysis (oldid 1377995408, page last edited 2 Oct 2026; fetched 25 Dec 2026).
   - **Adjacency pairs:** talk tends to occur in responsive pairs; utterance types divide into first pair parts and second pair parts (questions-answers, offer-acceptance/refusal, compliment-response). Pairs can be stretched over several turns by sequence expansion (pre-, insert-, post-expansion).
   - **Turn-taking:** summarized from Sacks, Schegloff & Jefferson (1974), "A Simplest Systematics for the Organization of Turn-Taking for Conversation"; the model is for ordinary informal conversation, and institutional settings have different turn-taking organisations.
   - **Repair:** how participants deal with problems of speaking, hearing or understanding; classified by who initiates and who resolves; described as a self-righting mechanism.
   - **Preference organization:** responses that agree with or accept a first action tend to be performed more straightforwardly and faster than disagreements or declines (citing Pomerantz 1978/1984; Davidson 1984).
   - **Limit:** these are descriptive findings about ordinary talk, not evidence about short-form video scripts. Using question->answer pairs and short turns as a script device is an analogy and a craft choice, not a measured retention effect. No viewer-performance claim is made.
2. **Princeton OAR PDF.** URL: https://oar.princeton.edu/bitstream/88435/pr12f7jr64/4/chapter_48_Conversation.pdf. Fetched 25 Dec 2026: HTTP **401 Unauthorized** via the web fetch tool and via PowerShell. **Not read.** Listed for a later retry (campus network or library access); nothing in this folder cites its content.
3. **Janet Hardy, "Write Dialogue That Sounds Natural".** URL: https://janetwhardy.com/write-dialogue-that-sounds-natural. Fetched 25 Dec 2026: HTTP 200 but the response body was a 114-byte script redirecting to `/lander` (a parked/lander page); the article itself could not be retrieved. **Not verified.** The craft point in the brief (natural dialogue is selected, not transcribed; people answer, react, trail off, use everyday words) is recorded as general writing craft / inherited from the owner brief, not as a quote from this page. A Wayback Machine or author-rehost check is a later step.
4. **Internal craft sources:** the kitchen-table persona and banned list in `docs/02-human-voice-style-guide.md`; the humanizer v5.0.2 patterns in `skills/vendor/humanizer`; the dialogue notes summarized above.

## 3. What changed

- **New skill** `skills/natural-talk-pass/SKILL.md` (86 lines, validates PASS): purpose, dated override, 11-step method, do-not-do list, before/after table, comparison with the 23 Dec humanizer rules, 5-pass worked method, claim-ownership note, Film 003 example. Frontmatter description includes a "Use when..." trigger.
- **Dated override block (25 Dec 2026, owner decision)** added at the top of:
  - `skills/human-dialogue-pass/SKILL.md`
  - `skills/script-anti-slop/SKILL.md`
  - `docs/02-human-voice-style-guide.md`
  - Text: when the owner asks for natural human talk, use `skills/natural-talk-pass` first; the "never open with a question", "clause-chained carriers 15-22 words" and measured Zack shape rules do NOT apply; natural question->answer openings, short turns and callbacks win; the banned-slop list and claim gates still apply.
- **README.md:** added the `natural-talk-pass` row to the house skill table and amendment **(f) Conversation-first override** to the 2026-12-25 house rules amendments. No skill count text exists in README, so none was changed. Tables intact.
- **New Film 003 files:** `script.md` (script, block counts, C1-C10 claims map, 10 claim-owner flags) and `script.json` (blocks B1/B2/B3 with text + tokens; 19 sentences with text, block, claim; no style or delivery tags).

## 4. Files

- `skills/natural-talk-pass/SKILL.md` (new)
- `skills/human-dialogue-pass/SKILL.md` (top override only)
- `skills/script-anti-slop/SKILL.md` (top override only)
- `docs/02-human-voice-style-guide.md` (top override only)
- `README.md` (skill row + amendment f)
- `research/2026-12-25-film003-conversation-first/00-README.md` (this file)
- `research/2026-12-25-film003-conversation-first/script.md`
- `research/2026-12-25-film003-conversation-first/script.json`

Not touched: power-bill/animatic/audio projects, other docs, vendor skills, `scripts/linter.py`.

## 5. Validator and linter results

- **`python scripts\validate_skill.py` (run from `C:\Users\Narwal\Desktop\Filmcraft`, 25 Dec 2026):** **16 skills | 16 PASS | 0 WARN | 0 FAIL**, including `natural-talk-pass/SKILL.md` PASS. Exit code 0.
- **Old `scripts/linter.py` (not modified):**
  - On `script.json` as shipped: **incompatible**. The linter expects `{"lines": [{"id", "text"}]}`; it finds no `lines`, returns "no lines in script" and then crashes in `main()` with `KeyError: 'lines'` when formatting stats.
  - Diagnostic only: a temporary one-sentence-per-line view (19 lines, stored outside the repo, not shipped) gave **FAIL: 6 errors, 4 warnings** at 19 lines / 138 words / ~43.1 s (3.2 wps), avg sentence 7.3 words, sd 3.48, shortest 2, longest 17.
  - The 6 errors are all linkage-heuristic misses on valid plain talk: S1->S2 ("Part of that" points back to the bill; "that" is not checked as a line starter), S2->S3 and S16->S17 (the shared word is "AI", a 2-letter token ignored by the content-word rule), S8->S9 ("Including yours"), S11->S12 ("More than eleven times higher"), S15->S16 ("those" is not in the back-reference set). No banned-pattern, dash, rule-of-three, long-sentence or number-count errors fired.
  - The 4 warnings are question marks on S1, S6, S10, S15. All four are real listener questions answered in the next line; the linter flags every question mark as possible fake suspense.
  - Read: the old linter is tuned to the linked-line Zack format and cannot judge this script. Per `natural-talk-pass`, the gate is the human ear and a cold read, not the linter. No linter edits were made.

## 6. Open flags and next steps

- **Owner ear first.** Read the three blocks aloud, especially block 1, and confirm the voice is what the owner meant by natural talk. The script is verbatim owner-provided; nothing was reworded.
- **Claim-owner sign-off (gate 1, blocking):** 10 flags in `script.md`: C1 "part of that"; C2 "giant / a ton of electricity"; C3 "pay for what they use"; C4 "stay ready / spread / Including yours" (bigger lines omitted); "backup power" gloss; C7 "hit its cap / more than eleven times higher" with derived 11.68x and $28.92 -> $337.83 on screen; "the grid's independent monitor" gloss; C8 unrounded $29.4B with four-auction scope on screen; C9 "a law made ... pay" with rulemaking caveat on screen; C10 final line. Check especially the strict reading of "times higher" vs ratio and the four-auction scope.
- **Block 1 voice test:** VoxCPM2 only, one clean consented anchor, one style setting, fixed seed list, human audition. Measure pace and duration for 62 tokens (timing open; old formula estimate for all 138 tokens is ~45.9-46.2 s, outside the old 44.4-45.0 s window and unmeasured). Do not record the full film before claim-owner sign-off.
- **3D proof:** build a short Three.js/Remotion proof for block 1 (data-centre hall with racks and power draw, transmission/grid at dusk, home meter/bill macro) using `director-pass` scene contracts, `film-blockout` measured locations, and `anti-slop-audit` on stills. Real 3D visuals, no AI image/video generation.
- **Cold read (gate 5):** read the 3 blocks to 3-5 people, ask them to retell the chain (data centres pay for what they use -> grid stays ready -> cost spread across the grid including yours -> backup power price hit its cap -> monitor estimate -> law covers new only -> old costs remain -> AI is part of it, not the whole reason). Record answers verbatim.
- **Evidence gaps:** retry the Princeton OAR PDF through a library/campus connection; check an archive copy of the Janet Hardy article before citing it as a source. No external source here proves a retention or performance benefit of question openings.
