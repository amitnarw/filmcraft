# 08 — Research, dialogue and visual anti-slop

Added 23 Dec 2026 from the X/skills audit (`research/x-skills-audit-2026-12-23.md`), blader/humanizer, the 2.5D and 3D-studio posts, and the Film 002 research pass.
This is the checklist that stops a film feeling AI-made: in what we claim, how we say it, what we show, and how we check it.

---

## 1. Research gate (before the script)

**Rule: the script may only use facts in the claim ledger.** If a number, name, date or logo is not in the ledger, it does not go in the voice, the description or the picture.

### 1.1 Claim ledger

Keep it as `<project>/research/claims.md` (or a table in `BRIEF.md`). One row per claim:

| Field | What goes in it |
|---|---|
| id | C1, C2... |
| Claim (as spoken) | Plain sentence with the number and its unit |
| Value / unit / period | e.g. `$337.83 per MW-day`, 2029/30 delivery year |
| Source | Publisher + exact document/page + URL |
| Date | Publication date and date checked |
| Type | Official / peer-reviewed / monitor report / news / estimate / counterfactual / forecast / forum |
| Scope | Grid, country, world, company, year |
| Confidence | high / medium / low |
| Notes | Counter-case, caveat, what would change it |

### 1.2 Evidence hierarchy

1. Official operator or regulator (PJM, Monitoring Analytics, EIA, LBNL, IEA, Congress.gov, Federal Register).
2. Peer-reviewed or working paper (MIT CEEPR, Nature Energy).
3. Reputable trade press reporting the document (Utility Dive, Reuters).
4. News summaries and blogs: only for leads, not for numbers.
5. Reddit / X: audience language and questions only, never facts.

### 1.3 Confidence labels that must show up in the script

- **Measured / official:** state plainly. "PJM's latest auction cleared at $337.83."
- **Counterfactual / model estimate:** say who estimated and how. "PJM's independent monitor reran the auctions without data centres and says they added $29.4 billion."
- **Forecast:** say it is a forecast. "PJM expects peak demand to be about 6,000 MW higher." Do not turn a projection into a present-tense fact.
- **Contested / partial cause:** say the limit. "AI is not the only reason bills are rising. It is now part of the reason."

### 1.4 Counter-case, written before the script

Write four lines and keep them in the brief:

1. What is the strongest fact against my thesis?
2. Who is hurt or misrepresented if I leave it out?
3. What would I need to see to change the claim?
4. What does the other side get right?

Film 002 example:
- Data centres pay for the electricity they use, and many utilities charge large loads for their own connections.
- The monitor's $29.4B is a counterfactual rerun of four auctions, not a line on a household bill.
- The new federal law (BAAJA, signed 3 Dec 2026) applies only to sites interconnecting on or after that date and does not touch capacity-auction costs already in the bill.
- One MIT paper finds data centres explained about 4% of the residential price increase from 2010 to 2024; the effect is growing, not dominant yet.

### 1.5 Confusion-first and dinner-fact tests

- **Confusion first:** write the viewer's wrong belief in one sentence. Film 002: "Data centres pay for their own power, so they can't raise my bill." The film's job is to answer that belief.
- **Dinner fact:** one sentence a viewer can repeat at dinner without notes. Film 002: "They pay for the power; you pay for the promise that it's there."
- **Scope check:** every statistic names its grid or geography (PJM 13 states + DC is not "America"; LBNL is US; IEA is global).

### 1.6 Research slop to avoid

- "Studies show" without a name, date and number.
- Round-number fog ("billions", "massive", "huge").
- Mixing levels: a PJM capacity cost does not become a US-wide household increase.
- Stale superlatives ("biggest ever") when the next auction changes it; date the claim or say "the latest".
- A statistic without a unit, period or denominator.
- A borrowed authority with nothing it actually said.
- Invented documents, logos, screenshots, quotes or maps. Use real names and real values, or no visual.
- Relying on Reddit for facts.

---

## 2. Dialogue and story anti-slop

### 2.1 Hook

- Open with a real question about the viewer's own life, or a hard fact, then answer in the next line. Film 002: "Do you know why your electricity bill is going up right now? It's because of AI." Then "Well, partly."
- The first line makes a promise; the last line pays it off. No summary ending.
- The first frame is already lit, moving and readable at 320 px.
- **Dinner fact** and **confusion first** (above) are part of the pitch, not an afterthought.

### 2.2 Budget and rhythm

| Film length | Spoken words (guide) | Shots |
|---|---|---|
| 45-55 s | 100-130 | one shot per idea, new image every 2-3 s |
| 60-70 s | 140-170 (2.5D reference) or 100-140 (our sparse house style) | new image roughly every 2-3 s; never hold with no visual change |
| 70-90 s | 100-140 | as many shots as the story needs |

- Sentence hard limit 24 words; one fact per sentence; at most two numbers per line.
- Vary rhythm: some 4-word lines, some longer. Average 8-14 words.
- Contractions are allowed ("it's", "you're"). Speak of "AI" as "it", or "data centres" as "they".
- Each line picks up the line before (linter checks this).
- Two-second test: read a line aloud. If you stumble, rewrite it; do not make the voice actor (human or synthetic) stumble.

### 2.3 Script tells to cut (from our linter + humanizer)

Already banned by `scripts/linter.py`: em/en dashes, double hyphen dashes, "not X but Y", "not just / not only", "more than just", stock verbs and adjectives, inflation, stock openers, fake suspense questions, recap connectives, hedging.

Add on edit (humanizer patterns):
- **One-line dramatic closers and fragments.** "A promise." "That's the real win." "No hacks. No workarounds." State the thing.
- **Sayings that sound deep.** "At its core", "what really matters", "the currency of".
- **Staged run-up before the point.** "Here's what you need to know", "The part nobody tells you".
- **Forced triads.** Three items only when they are three distinct real things.
- **Repeated sentence openings.** Three sentences starting "It..." in a row.
- **Inflated significance.** "Watershed", "milestone", "a new era".
- **Shallow -ing phrases.** "highlighting", "underscoring", "reflecting" with no real consequence.
- **Borrowed authority.** "Experts say" without a name and what they said.
- **Chatbot residue.** Greetings, "Great question", "I hope this helps", "Want me to go deeper?" in narration.
- **Drafting notes as narration.** "Let's look at...", "This chart shows..." unless the film itself is about reading the chart.

### 2.4 Persona and delivery

- **Who is talking:** one person, one listener. Contact Sheet's Film 002 persona: "the smart friend at the kitchen table, slightly annoyed he has to explain this, still finding it a little funny."
- **Who is not talking:** an announcer, a TED speaker, a hype reel, a customer-service bot.
- Every line in `script.json` carries a `delivery` object (situation, emotion, rhythm/emphasis, pace) and `tts.py` passes it to VoxCPM2 as `({style})` (see `skills/voice-performance`).
- Emotion is written in the words first: short clauses for anger, deadpan understatement for wry/funny, a real question for curiosity, a pause before the number.
- No exclamation marks. No ALL-CAPS words except real acronyms. No "EVERYONE" hype.

---

## 3. What to show and what not to show

### 3.1 Show

- The **physical referent** of the line. If the line says bill, show a bill; if it says power plant, show a power plant; if it says wires, show wires.
- The **mechanism**: money flow, a switch closing, a meter, a substation, a data-centre hall breathing with fans, a paper act being signed.
- **One measurable thing per shot** (a number set quietly in serif, a rising dust plume, a light waking). Make the number felt, not read.
- **Real names, real values, real maps** from verified sources. Label jurisdictions when the map is regional (e.g. PJM 13 states + DC).
- **People as hands, silhouettes or scale figures** if a human is needed; avoid realistic faces unless the style can carry them.
- **Hero objects in 3D**: the bill, the paper, the meter, the transformer, the power line should be real lit objects, not flat clip art.
- **One clear focal point** per frame, with the change landing on the key word.
- **Natural imperfection:** paper texture, scratches, variation, dust, real light falloff, depth of field.

### 3.2 Do not show

- Glowing blue brains, humanoid robots, "AI" circuit-board spin, binary rain, generic cyber stock imagery.
- Floating frosted cards, HUDs, stat cards, odometers, count-up numbers, neon 3D bars, glowing floors.
- Centred title on a gradient; tracked ALL-CAPS overlines; gradient-filled words; more than one accent colour.
- Fake logos, invented documents, fake quotes, fake maps, made-up charts or unreadable "data" texture.
- Stock footage/photo collage of real people or brands we have no licence for.
- Text over busy detail without a scrim; more than 8 words on screen (captions count).
- Dead-static holds; random sine drift; bounce/snap/slam on every cut.
- A new idea without a new image. If the picture does not change on the key word, the shot is not done.
- A visual that explains something different from the line, or that needs a paragraph to decode.

### 3.3 Scene test (run on every beat)

1. Could a child say what is happening in this shot without the voice?
2. Is the key noun of the line visible in the frame?
3. What changes on the key word?
4. Is there exactly one focal point, and is it in the upper two-thirds (clear of captions and Shorts UI)?
5. Is the text readable at 320 px wide?
6. Does this frame look like a film still rather than a slide, dashboard or stock image?
7. Is anything on screen a fact not in the claim ledger? If yes, remove it or add the claim.

---

## 4. Audio anti-slop

- One voice, one persona. Variation in pace and pause is directed, not accidental.
- Style direction in the words and the VoxCPM2 tag; 1-3 takes for the hook and landing; compare by ear and by measured words/s and pause length.
- No whoosh on every cut. Cues come from a physical event (paper, breaker, stamp, fan, transformer hum, data chirps) and are synthesised in numpy/scipy.
- Music serves the cuts; it resolves on the last image; no cut-off loop.
- Mix discipline from Film 001: voice at least +9.5 dB over ducked score; master -14 LUFS; WAV true peak <= -1.6 dBTP; decoded MP4 <= -1.0 dBTP.
- Sync check on the encoded file: cue onsets within 0 to +1 frame of the timeline; loudness and true peak measured on the decoded MP4, not the WAV.
- Optional: earshot (`skills/vendor/earshot`) listening tools for a second opinion: describe, compare, timeline, critique.

---

## 5. Review loop and slop scorecard

**Order of review:** facts, story, readability, timing, visual detail. Never detail first.

1. **Fact read.** Every spoken number agrees with the ledger; counter-case shown in description/pinned comment.
2. **Script read.** Read aloud; linter PASS; humanizer pass; cut 10% of the words.
3. **Proof of the hardest shot** before building the rest (make-the-film step 2).
4. **Stills at every beat:** local start, key word, end; contact sheet; look at them.
5. **Fresh reviewer** (did not build it) with scoped corrections: where / what is wrong / what changes / what stays fixed.
6. **Blind A/B** for look changes; keep only if it wins.
7. **Animation check:** motion strip or swatch of frames; no snaps, no static holds, no drift.
8. **Audio check:** sync onsets, voice/music ratio, loudness/true peak on decoded MP4.
9. **Delivered-file QA:** resolution, fps, frames, duration, codec, audio; contact sheet from the delivered MP4; watermark visible on every tile.

### Slop scorecard (any FAIL = fix before publishing)

| Area | Check | Fail looks like |
|---|---|---|
| Research | Every number/claim in the ledger; scope named; date | "Billions", no source, mixed jurisdictions |
| Claim honesty | Counterfactual/forecast/cause language is accurate | "Data centres added $29B to your bill" |
| Script | No banned phrases; no one-line dramatic closers; sentences vary | "A promise." / three 6-word sentences in a row |
| Hook | First line is a real question or fact; answer next; pays off | "Imagine a world..." / "In today's video..." |
| Voice | Persona consistent; pace changes; pauses land; no monotone read | Same cadence on all lines; all anger or all hype |
| Visual | Physical referent; one focal point; change on key word | Cards, charts, robot, glowing brain |
| Text | Readable at 320 px; inside safe area; no overlap | 10 px text, text over bright detail |
| Frame 0 | Lit, moving, readable muted | Black frame, fade-in title, empty space |
| Sound | No whoosh on every cut; music resolves; sync on encoded file | Cut-off music, random pops, cue 5 frames late |
| Finish | Consistent grade, grain, watermark on every tile | Mixed looks between shots |
| Deliverables | Copy, desc, sources, SRT, thumbnail proof all done | Missing credit, wrong character count, no tile proof |

---

## 6. Sources for this file

- `research/x-skills-audit-2026-12-23.md` (this repo): X posts, repo audit, VoxCPM2, humanizer, world-taste, earshot, Reddit.
- `docs/02-human-voice-style-guide.md` — banned list and voice.
- `docs/03-visual-language.md` — the visual banned list and type system.
- `skills/vendor/humanizer/SKILL.md` (MIT) — 26 AI-writing patterns.
- `skills/vendor/world-taste/` (MIT) — declare block, reference-driven art direction, browser camera check.
- `skills/vendor/film-skills/` (reference) — film-hook (song version, not used for narration), film-shorts, film-finish.
- `skills/vendor/make-the-film/SKILL.md` — proof the biggest doubt first.
- `research/youtube-growth/04-advantage-playbook.md` and `05-contact-sheet-actions.md` — YouTube growth evidence.
