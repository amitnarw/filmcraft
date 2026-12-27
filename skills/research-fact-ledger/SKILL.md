---
name: research-fact-ledger
description: Build the claim ledger and counter-case before scripting a film, so every spoken number, name and on-screen fact can be traced to a dated source and qualified correctly.
---

# Research and claim ledger (23 Dec 2026)

Use at the start of every film, before writing a line of script.

Source: research/2026-12-24-reference-study (25 Dec 2026, 3 audit rounds pass) for the review protocol and claim-owner gate in §9.

## 1. Claim ledger

Write `<project>/research/claims.md` (or a table at the top of `BRIEF.md`). One row per claim, including claims shown on screen:

| Field | Content |
|---|---|
| id | C1, C2... |
| Spoken / shown claim | Plain sentence with value, unit and period |
| Value / unit / period | e.g. `$337.83 per MW-day`, 2029/30 delivery year |
| Source | Publisher + exact document/page + URL |
| Published | Date |
| Checked | Date checked |
| Type | Official / peer-reviewed / monitor / news / estimate / counterfactual / forecast / forum |
| Scope | Grid, state, country, world, company, year |
| Confidence | high / medium / low |
| Caveat / counter-case | Limit, opposing fact, what would change it |

**Rule: the script, description, pinned comment and every on-screen number may only use facts in the ledger.** If it is not in the ledger, it does not go in the film.

## 2. Evidence hierarchy

1. Official operator/regulator: PJM, Monitoring Analytics, EIA, LBNL, IEA, Congress.gov, Federal Register.
2. Peer-reviewed or working paper: MIT CEEPR, Nature Energy.
3. Reputable trade press reporting the document.
4. News summaries and blogs: leads only, not numbers.
5. Reddit/X: audience language and questions only, never facts.

## 3. Qualifiers that must appear in the voice

- **Official / measured:** state plainly. "PJM's latest auction cleared at $337.83 per megawatt-day."
- **Counterfactual / model estimate:** name who estimated and how. "PJM's independent monitor reran the auctions without data centres and estimated they added $29.4 billion."
- **Forecast:** say it is a forecast. "PJM expects peak demand to be about 6,000 MW higher."
- **Partial cause / contested:** say the limit. "AI isn't the only reason your bill is rising. But it's part of it now."

Never turn a counterfactual estimate into "your bill went up by $29 billion". Never turn a forecast into a present fact. Never call a single grid "America".

## 4. Counter-case before script

Write and keep in the brief:

1. Strongest fact against the thesis?
2. Who is hurt or misrepresented if it is left out?
3. What would change the claim?
4. What does the other side get right?

Film 002 example:

- Data centres pay for the electricity they use; many utilities charge large loads for their own connections.
- The monitor's $29.4B is a rerun counterfactual over four auctions, not a household bill line.
- BAAJA (signed 3 Dec 2026) applies only to sites interconnecting on/after that date and does not touch capacity-auction costs already in the bill.
- One MIT paper finds data centres explained about 4% of the residential price increase from 2010 to 2024.

## 5. Story tests

- **Confusion first:** write the viewer's wrong belief in one sentence. The film answers it.
- **Dinner fact:** one sentence a viewer can repeat at dinner without notes.
- **Scope check:** every statistic names its grid/geography.
- **Date check:** time-sensitive claims carry a date in the description or pinned comment.
- **Number check:** at most two numbers per line; numbers written out as words for the voice.

## 6. Description, sources and pinned comment

- Description: hook line, plain explanation, exact entities, Scott Buckley CC-BY credit (if used), sources with full organisation names and dates, method note, 3 hashtags.
- Pinned comment: exact source names, URLs, key numbers with dates, and any counter-case the film compressed.
- Never put source URLs only in the video; put them in the description/pinned comment.
- GEO: publish the same facts on a non-YouTube Contact Sheet page when possible.

## 7. Research slop to refuse

- "Studies show" with no name, date or number.
- Round-number fog ("billions", "massive", "huge").
- Mixing levels (PJM cost vs US household bill vs global data-centre electricity).
- Stale superlatives; date them or say "the latest".
- Units/timeframe missing.
- Borrowed authority with no statement.
- Invented documents, logos, screenshots, maps or quotes.
- Reddit as a source of fact.

## 8. Report

At the front of the brief: two-sentence film, one-sentence confusion, one-sentence dinner fact, the claim ledger, the counter-case, and the list of things deliberately left out.

## 9. 2026-12-25 update from reference study: review protocol and claim-owner sign-off

Source: research/2026-12-24-reference-study (25 Dec 2026, 3 audit rounds pass). Review patterns borrowed from `research/2026-12-25-tool-review/T8-plan-critique-skills.md`; build summary in `docs/09-zack-format-bible.md` and `research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md` §4.4/§8.

### Claim-owner sign-off gate for spoken wording
- **Before voice generation/recording**, the claim owner signs the script **line by line** against the ledger. No spoken line ships on the writer's or agent's paraphrase.
- Sign off explicitly on: any compression or paraphrase of ledger wording; rounding/spelled numbers; **visual-only** text (claim carried on screen, not in voice); omitted scope or caveats; derived arithmetic; and any stronger verb than the ledger uses. Examples: ledger "says … must pay" is not spoken "made … pay"; "part of why" is not "the reason"; "estimates" stays attributed to the named estimator; "across four earlier auctions" omitted from voice is a visual-only waiver.
- Record each row: `line id | ledger id | exact spoken wording | visual-only/omission | guard waiver | signer | date | status (PASS/WAIVER) | reopen-if`. An open row blocks voicing; a signed waiver is logged, never implied. Keep this log with the claim ledger / BRIEF and update it if wording changes after timing edits.
- Every on-screen number, name, date and logo is checked against the ledger too; visual-only facts still need a signer. Derived on-screen arithmetic (e.g. ≈11.7×) is labelled and signed separately.

### Finding format (refute-first, CONFIRMED/UNVERIFIED)
Use for ledger/script/picture/audio review notes:
`ID | location (file:line / claim id / frame) | severity BLOCKER/HIGH/MEDIUM/LOW | CONFIRMED/UNVERIFIED | evidence (measurement output, source page, contact-sheet/frame ID) | smallest fix | owner | status`
- **Refute-first:** try to disprove each finding before writing it; report only what survives. `CONFIRMED` only when verified against the source or a measurement; otherwise `UNVERIFIED` and state what could not be checked and why. Keep the research evidence tags (`[measured]/[seen]/[transcript]/[interpretation]/[proposal]/[unverified]`) for claims.
- Re-read current files before citing line numbers; never carry stale line refs across edits. Re-run/verify a proposed fix or gate command on a scratch copy before merging it. No editing during a read-only review pass; reviewer and fixer are separate for high-stakes claims.
- **Stopping rule:** two consecutive clean reviewer passes on the same artifact, with unchanged declined findings not re-raised. Any new evidence resets the clean count. Do not keep an agent in a loop after two clean passes; log residual disagreements.

### Decision / waiver log
Keep a compact log (`qa/review-log.md` or in the brief): what changed, who approved, date, what was deferred/rejected and why, a `Previously decided` / do-not-reopen list, and a "reopen if" trigger/evidence. Log waivers with owner, date, reason and evidence — e.g. no-character variant, house −14 LUFS exception, last-caption hold/clear, hard-cut fallback, visual-only scope omissions, house credit/watermark. Check new findings against prior decisions to prevent oscillation; **never auto-merge substantive claim, waiver or script edits — human sign-off is required.**
- Pattern only, not a workflow install: borrowed from `serbanghita/plan-critique-skills` (MIT, Copyright (c) 2026 Serban Ghita, commit `eabdff5`; reviewed in `research/2026-12-25-tool-review/T8-plan-critique-skills.md`). Do not install its plugin/benchmark, copy its six 1–10 grades, auto-merge edits, or drop review artifacts on archive. Our independent multi-auditor gates and explicit claim-owner signature remain authoritative.
