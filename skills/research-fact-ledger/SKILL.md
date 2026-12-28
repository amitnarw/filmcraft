---
name: research-fact-ledger
description: Build the claim ledger and counter-case before scripting a film, so every spoken number, name and on-screen fact can be traced to a dated source and qualified correctly. Use at the start of every new film, before writing a line of script.
---

# Research and claim ledger

Start every film with a claim ledger. Nothing goes into the script, captions, labels or description unless it traces to a source you actually opened.

## 1. Claim ledger

Create a working ledger (project notes or JSON/CSV in the project) with one row per factual claim:

| Field | Requirement |
|---|---|
| claim_id | short stable id used in scene notes |
| claim | the exact fact as it will be said or shown |
| spoken_as | the script line (or "on-screen label only") |
| sources | 2-3 primary/official sources for factual claims; at least 2 primary/official URLs for the description |
| evidence | quote/paraphrase + page/section/timestamp you checked |
| confidence | verified / reported / estimate; label estimates and third-party figures as such |
| counter_case | strongest alternative explanation or limit |
| caveat | optional short caveat (≤ 1 in the brief) |
| used_in | scene/caption/label ids |

## 2. Evidence hierarchy

1. Primary/official documentation, datasets, filings, standards, direct measurements.
2. Reputable reporting that names its own sources (verify the underlying fact when it matters).
3. Commentary or estimates. Label clearly; never present as measured fact.

Open the source yourself. Search snippets and AI summaries are leads, not evidence. For PDFs, use `skills/pdf-research` to extract text/tables with page references.

## 3. Counter-case before scripting

Write the strongest alternative explanation or boundary condition in one sentence. If it changes a line, rewrite the line to be accurate rather than hedging with "some say". If a fact is contested, say what is actually known and by whom.

## 4. Format fit

- One ordinary thing behaving strangely, explained by one physical mechanism.
- Confusion first: state the viewer's likely wrong belief in a sentence, then let the film answer it.
- Dinner-fact test: can a viewer repeat the explanation without notes?
- No policy/estimate chain and no legal caveat in this lane.
- No invented number, date, quote, source, attribution or placeholder in a production-ready brief.

## 5. Review gates

- Re-check every spoken number, name, date and on-screen label against the ledger after the script is locked and again after caption/label edits.
- Any claim-sensitive caption/label change in Review-UI is a warning: update the ledger if the claim moved.
- Description includes at least two primary/official source links and required credits.
- Never fabricate a source or claim. Unverified claims block preflight.

Tools/context: `docs/18-new-film-playbook.md`, `docs/08-research-and-visual-anti-slop.md`, `scripts/validate_film.py`, `skills/pdf-research`.
