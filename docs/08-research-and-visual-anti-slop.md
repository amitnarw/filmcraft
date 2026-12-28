# 08 — Research, dialogue and visual anti-slop

Use this checklist alongside `skills/research-fact-ledger` before scripting and as a final pass on script, picture and sound.

## 1. Research gate

- **Claim ledger first.** Every spoken number, name, date, mechanism or on-screen label must trace to a dated primary/official source. Two to three sources per factual claim for the claim ledger; at least two primary/official sources in the description.
- **Evidence hierarchy:** primary/official documentation and data > direct measurements > reputable reporting > commentary. Label third-party or estimated figures as such.
- **Counter-case before the script.** Write the strongest alternative explanation or limit; if it changes a line, rewrite the line rather than hedging.
- **Confusion-first test.** State the viewer's likely wrong belief in one sentence, then let the film answer it.
- **Dinner-fact test.** The viewer can repeat the explanation at dinner without notes.
- Never invent a number, date, quote, source or attribution. No unresolved placeholder in a production-ready brief.

## 2. Dialogue and story anti-slop

- Open on the oddity, not on "Have you ever wondered…" or a channel promise.
- Budget roughly 150–190 words for 45–55 seconds with a human narrator; 130–210 passes the broad guard but 150–190 is the target.
- Each line answers the line before it. If a line only restates the title or adds a mood aside, cut it.
- Prefer concrete nouns, active verbs and one idea per sentence.
- Cut these tells: em/en dash punctuation, "not X but Y", rule-of-three padding, inflation phrases ("game-changing", "revolutionary"), stock openers, recap endings, fake curiosity gaps and CTA-style closings.
- Persona: one warm, curious, lightly amused human narrator. No announcer voice, no sales pitch, no lecture.
- Run `scripts/linter.py` and read the draft aloud before recording.

## 3. What to show and not show

Show:
- The ordinary thing doing the strange thing in the first 1–2 seconds.
- Real mechanisms at readable scale: cutaways, flows, load paths, pressure, heat, light, materials.
- One clean image or strong internal reframe per beat; labels only where they clarify.
- One silent, deadpan, claim-safe visual wink tied to the mechanism; recurring amber-dot / `cs.` motif.

Do not show:
- HUD chips, frosted glass, neon bars, odometer counters, gradient words or giant ALL-CAPS headlines.
- Generic stock-3D blobs or decorative dashboards with no explanatory job.
- Any visual that implies a claim not in the ledger.
- More than one wink, or a wink that competes with a number/name/caveat.

Scene test: if you pause on any frame, can a viewer tell what changed and why it matters to the explanation?

## 4. Audio anti-slop

- Human narrator only; no synthetic/placeholder voice in a new film.
- Licensed or recorded music, ambience and foley; no AI audio; no un-auditioned synth bed.
- No hiss/static/noise-floor bed; check high-band noise in foley-free windows.
- Human audition on phone speaker, earbuds and laptop (each ≥ 7/10); owner sign-off required.
- Master to −14 LUFS ±1 and ≤ −1 dBTP on decoded delivery.

## 5. Review loop and scorecard

Run per scene and on the full film:

1. Craft review packet (`scripts/craft_review.py`): metrics + ≤ 8-image packet + report.
2. 360 px contact sheet / phone proof; caption and label legibility.
3. Blind matched A/B for any look/feel change to an approved scene.
4. Claim/timing check against the ledger and approved script.
5. Loop test ×3 on a phone; check seam invisibility and sound continuity.

Any FAIL in these stops the film: unverified claim, placeholder asset/voice, missing licence, missing owner music choice, unapproved scene, failed audio master, unresolved technical QA or failed preflight.

## 6. Sources for this file

- `docs/18-new-film-playbook.md`, `docs/19-scene-by-scene-review.md`, `docs/20-music-selection-and-review.md`, `docs/21-craft-rules.md`
- `skills/research-fact-ledger`, `skills/ordinary-mystery-short`, `skills/anti-slop-audit`, `skills/script-anti-slop`
- `research/2026-12-26-shortform-explainer/` and `research/2026-12-27-craft-teardown/`
