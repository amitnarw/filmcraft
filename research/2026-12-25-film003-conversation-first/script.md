# Film 003 conversation-first draft

*25 Dec 2026. Status: **DRAFT for owner ear + claim-owner sign-off; not voiced yet.** Gate 1 (claim owner) and gate 5 (cold read) are OPEN.*

Source of the wording: owner-provided conversation-first script, kept verbatim. Ledger: `research/2026-12-24-power-bill/01-claim-ledger.md` (C1-C10). Method: `skills/natural-talk-pass/SKILL.md`.

## Script (3 blocks, 138 whitespace tokens)

### Block 1

> Have you noticed your power bill going up? Part of that is because of AI. AI runs on giant data centers. Those places use a ton of electricity. They pay for what they use. So why are you paying more? Because the grid has to stay ready for them, all the time. And that cost gets spread across the grid. Including yours.

### Block 2

> The price of that backup power? It just hit its cap. More than eleven times higher. And the grid's independent monitor estimates data centers added twenty-nine point four billion dollars to those costs.

### Block 3

> Then a law made new data centers pay for their own grid upgrades. But the old costs? You're still paying those. AI isn't the whole reason your bill is going up. But it's part of it. And you're paying for it every month.

## Counts

| Block | Sentences | Words (whitespace tokens) |
|---|---:|---:|
| B1 | 9 | 62 |
| B2 | 4 | 33 |
| B3 | 6 | 43 |
| **Total** | **19** | **138** |

Timing note: 138 tokens at the old Zack-format pace formula (`N / p + 1.40 s`) estimates ~45.9-46.2 s at 3.08-3.10 wps. That is outside the old 44.4-45.0 s window and has not been measured. Under the conversation-first override, timing is open pending the block 1 voice test. No per-line style/delivery tags are in `script.json`.

## Claims map (C1-C10)

| # | Sentence | Block | Claim | Plain wording note |
|---|---|---|---|---|
| 1 | Have you noticed your power bill going up? | B1 | C1 | Real listener question opens the film. "Power bill" kept; no specific number. |
| 2 | Part of that is because of AI. | B1 | C1 | "Part of that" calls back to the bill. "Part of" kept; never "the reason". |
| 3 | AI runs on giant data centers. | B1 | C2 | "Giant" is the plain gloss for "enormous"; means data centers running AI. |
| 4 | Those places use a ton of electricity. | B1 | C2 | "A ton of" is a plain qualitative gloss. No specific MW or number in voice. |
| 5 | They pay for what they use. | B1 | C3 | True as a general statement. Capacity/reserve cost is the shared part (see C4). |
| 6 | So why are you paying more? | B1 | C4 (bridge from C3) | Real question in voice, answered next line. "Yours" = your bill. |
| 7 | Because the grid has to stay ready for them, all the time. | B1 | C4 | "Stays ready" = capacity market kept ready. "Builds bigger lines" is omitted from voice. |
| 8 | And that cost gets spread across the grid. | B1 | C4 | "Across the grid" kept. No term "capacity market" in voice. |
| 9 | Including yours. | B1 | C4 | Short callback to "your power bill"; means your bill shares the cost. |
| 10 | The price of that backup power? | B2 | C7 setup (from C4) | "Backup power" is the plain gloss for reserve power (capacity). Question fragment, answered next line. |
| 11 | It just hit its cap. | B2 | C7 | Cap = highest price the rules allow. Exact details ($337.83, 22 Dec 2026, 4th cap in a row) go on screen. |
| 12 | More than eleven times higher. | B2 | C7 + derived arithmetic | Derived 11.68x = $337.83 / $28.92. Needs claim-owner sign-off (see flags). |
| 13 | And the grid's independent monitor estimates data centers added twenty-nine point four billion dollars to those costs. | B2 | C8 | "The grid's independent monitor" is a plain gloss for PJM's independent monitor (Monitoring Analytics). "Estimates" kept. "$29.4B" unrounded = $29,368,774,465. Four-auction scope (2025/26-2028/29, excludes Dec 2026 auction) goes on screen/description. "Those costs" = the backup/reserve power costs. |
| 14 | Then a law made new data centers pay for their own grid upgrades. | B3 | C9 | Law = H.R. 2347 / P.L. 119-155, signed 3 Dec 2026. "New" = interconnecting on/after enactment. "Grid upgrades" = own retail incremental interconnection cost. Rulemaking caveat goes on screen/description. |
| 15 | But the old costs? | B3 | C9 (existing costs) | "Old costs" = costs already in your bill. Question fragment, answered next line. |
| 16 | You're still paying those. | B3 | C9 (existing costs) | Costs already in the bill remain. No new figure. |
| 17 | AI isn't the whole reason your bill is going up. | B3 | C10 | "Isn't the whole reason" = ledger "isn't the only reason". No "majority" claim. |
| 18 | But it's part of it. | B3 | C10 | "Part of it" echoes the opening "Part of that". |
| 19 | And you're paying for it every month. | B3 | C10 | "Every month" = ledger "monthly". No CTA, no recap. |

## Claim-owner flags (OPEN, all need sign-off before voicing)

Explicit flags requested for the plain wording. Plain speech cannot change facts; the claim owner still signs the fact wording.

1. **"Part of that is because of AI" (C1, B1 sentence 2, echoed in B3 sentences 17-18).** Keeps "part of"; no "the reason", no "the only reason" in B1; B3 says "isn't the whole reason". Sign-off that "part of that / part of it / isn't the whole reason" carries C1 and C10 without implying a majority.
2. **"Giant data centers / a ton of electricity" (C2, B1 sentences 3-4).** Plain gloss for the ledger's qualitative "enormous amount of power". No number, no MW, no unit spoken. Sign-off on both colloquialisms.
3. **"They pay for what they use" (C3, B1 sentence 5).** General statement from the ledger; many large loads also pay for their own connections. Sign-off that it does not imply data centers pay the shared grid cost described next.
4. **"Grid has to stay ready for them, all the time / that cost gets spread across the grid / including yours" (C4, B1 sentences 7-9).** Plain paraphrase of "pays plants to sit ready, spreads that cost across the grid, including your bill". "Builds bigger lines" is omitted from voice (may appear on screen). "Capacity market", "reserve power" not named in this block. Sign-off on "stay ready", "spread", and "Including yours".
5. **"Backup power" (B2 sentence 1).** Plain gloss for "reserve power" (capacity). Sign-off required; it is a metaphor-adjacent colloquialism, not the ledger's term.
6. **"Hit its cap / more than eleven times higher" (C7 + derived arithmetic, B2 sentences 2-3).** "Cap" glosses the highest price the rules allow; "hit" = cleared at the cap. Date (22 Dec 2026), exact cap ($337.83/MW-day) and "fourth cap in a row" are not in voice, so they must be on screen. "More than eleven times higher" is the colloquial ratio reading of $337.83 / $28.92 = **11.68x** (derived arithmetic, not a ledger claim); strict "times higher" can be read as ratio + 1. Show exact figures **$28.92 -> $337.83** and optionally "11.68x" on screen. Sign-off on the derived comparison and on "higher" vs "as high".
7. **"The grid's independent monitor" (C8, B2 sentence 4).** Plain gloss for "PJM's independent monitor" (Monitoring Analytics). Name and role go on screen (e.g. "Monitoring Analytics, PJM's independent market monitor"). Sign-off on dropping "PJM's" from voice.
8. **"Twenty-nine point four billion dollars to those costs" (C8, B2 sentence 4).** Unrounded as "twenty-nine point four billion dollars" ($29,368,774,465 = $29.4B). "Those costs" calls back to "backup power" and stands for capacity costs. **Four-auction scope is not in voice** (2025/26, 2026/27, 2027/28, 2028/29 BRAs; excludes Dec 2026 auction): must be on screen/description. "Estimates" kept; never shown as an actual bill line. Sign-off on the scope move.
9. **"A law made new data centers pay for their own grid upgrades / old costs? You're still paying those" (C9, B3 sentences 1-3).** "A law" glosses H.R. 2347 / P.L. 119-155 (signed 3 Dec 2026); "made ... pay" is stronger than the ledger's "says ... must pay"; "new" means interconnecting on/after 3 Dec 2026; "grid upgrades" = own retail incremental interconnection cost; **rulemaking is not finished**. Those caveats move to on-screen/description. Sign-off required; claim owner may prefer "a law says new data centers have to pay".
10. **Final line (C10, B3 sentences 17-19).** "Isn't the whole reason" / "part of it" / "paying for it every month". Keeps the honest limit; no majority claim; no CTA. Sign-off on "whole reason" and "every month" (= monthly).

## Status

- **DRAFT** for owner ear + claim-owner sign-off. **Not voiced.**
- Gate 1 (claim owner): OPEN on all 10 flags above.
- Gate 5 (cold read): OPEN; 3 block reads not yet run.
- Validator: 16/16 skills PASS (including `natural-talk-pass`). Old `scripts/linter.py` is incompatible with this `script.json` shape (expects `lines[]`); a diagnostic one-sentence-per-line view gave 6 linkage-heuristic errors on valid callbacks and 4 question-mark warnings, zero banned-pattern errors. See `00-README.md` §5.
