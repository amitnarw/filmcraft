# Film 001 — Why Your Washing Machine Tries To Escape

Mirror values in `film-brief.json`. Status: **draft** (production gates open: narrator + owner music choice pending — see Voice/Sound).

## Identity

- Film number: 1
- Working title: Washing Machine Escape
- Final/clean title: Why Your Washing Machine Tries To Escape
- Lane: `ordinary_thing_behaving_strangely`
- One sentence: A washing machine that “walks” across the floor is being pulled off-centre by a clumped, orbiting wet load — worst at the resonance speed on the way up.
- Audience: English (US); priority countries US / AU / UK / CA
- Status: draft

## Format

- Runtime target: 52 s (312/1560 frames at 30 fps for the full composition; per-scene compositions render local frames)
- Word count: ~158 words v2 script (target 150–190)
- Questions in script: 0
- Visual stages: 4 (clump → orbiting off-centre tug → resonance + rocking → friction-slip walk)
- Reveal starts at: 41 s → leaves 11 s (required 10–15 s)
- Policy/estimate chain or legal caveat? No. One factual caveat maximum (resonance band is machine-dependent).
- Claim ledger: `research/claim-ledger.md` (2–3 sources per claim)

## Script v2 (fact-checked wording; human narrator read still required)

> Your washing machine is inching away from the wall again.
> Each spin thumps a little louder until the cabinet starts rocking and creeping across the floor, tugging its hoses behind it.
> Inside the glass door, one heavy wet blanket has clumped and plastered itself against one side of the drum, while the rest of the laundry tumbles around it.
> As the speed builds, that lopsided lump becomes a rotating off-centre weight, tugging the drum — and the tub hanging around it — off-centre with every turn.
> On the way up it passes a wobbly speed where each tug lands in time with the tub’s own sway. That’s resonance, and the shake peaks there.
> The rocking unloads the feet in turn; when the sideways tug beats friction, the machine creeps — walk, by walk — across the tiles.
> It was never escaping. Spread the load out and spin it empty-quiet, and the culprit was the load, not a broken machine.
> Same washer, same wall, smooth and silent — right where it started.

First + last lines written together. Loop frame: opening worm’s-eye composition (machine at wall start position, spinning, hoses trailing); final frame returns machine to that exact spot — owner nudges it back during the reveal “spread the load” beat, so the return is staged, not animated backwards.

## Beat sheet

| Beat | Time | Spoken line | Picture | Sound cue | Wink/motif |
|---|---|---|---|---|---|
| Oddity | 0–3 s | “inching away from the wall again” | Worm’s-eye WS, washer hopping/creeping toward lens, hose foreground | thump ×2 growing | amber dot on blanket quadrant (inside, seen later) |
| Wrong assumption | 3–11 s | “rocking and creeping… tugging its hoses” | Leading reverse track; dolly-in + rack hose→feet | thumps synced to rock | shelf bottle rattles in BG |
| Mechanism 1 clump | 11–20 s | “clumped and plastered against one side” | Frame-in-frame door CU, rack focus glass→blanket | muffled thump per rev | dot rides the stuck lump |
| Mechanism 2 orbit tug | 20–28 s | “rotating off-centre weight… tug” | Parallax reveal cutaway; Bird’s-eye deep-focus offset geometry | tug swipes | offset centre line amber |
| Mechanism 3 resonance | 28–36 s | “wobbly speed… lands in time… peaks” | Telephoto side profile → Dutch cant peak | resonance swell, peak thump | wall picture tilts crooked (wink) |
| Walk | 36–43 s | “unloads the feet… creeps across tiles” | Ground truck along grout grid, scuff trail grows | scrape-creep per rock | grout grid = ruler |
| Reveal | 43–51 s | “never escaping… culprit was the load” | OTS→two-shot, spread load, smooth spin | thumps stop, soft spin hum | picture hangs crooked, owner leaves it |
| Loop | 51–52 s | “right where it started” | Boom-down to exact 1A composition | tail crosses seam | — |

## Voice

- Narrator: OPEN — consistent channel human narrator + written consent/licence required before final (placeholder allowed only while draft).
- Performance: warm, curious, lightly amused, deadpan over absurd picture.

## Visual wink and loop

- Wink (0.5–1.5 s, silent): wall picture tilts a fraction more crooked at each resonance-peak thump; owner leaves it crooked in the reveal.
- Motif: burnt-amber dot rides on the stuck blanket quadrant (shows it rotates with the drum while loose laundry tumbles past), becomes the drum-axle marker in the top-down beat.
- Loop test: ×3 phone plays at final QA. No CTA, no end card, no fade to black.

## Sound

- Music: OPEN — selection pack in `audio/music-candidates/`; owner choice gate before scenes lock (docs/20).
- Ambience: self-recorded/laundry room tone + spin hum (licensed/recorded only).
- Foley: recorded thumps/rock/scrape synced to picture events (cues in `audio/review/cues.json`).
- Master: −14 LUFS ±1, ≤ −1 dBTP via `finish.py --audio` gate.

## Visuals / assets

- Engine: Three.js 0.178 in Remotion 4.0.536 (1080×1920, 30 fps), hand-coded only, no AI assets.
- Capture-first method: real-room reference captures (8 master angles + inserts + measurements) used as measured dressing reference (`placeDressing` evidence tags); final picture is the 3D reconstruction + explainer layers. No real footage in the final cut.
- Blender role: none.
- Craft modules: `frameClock` + `feel` (thump shake) + `motionPost` (deterministic grain/aberration) + `postPipeline` (N8AO/DOF/bloom/ACES) + `placeDressing` (lived-in set) + procedural textures. `weather` not needed (interior).
- ShotComposer: every shot composed from `shotcomposer.app` lexicon terms (TR/RT/OP/RG/SC/AN/CM codes recorded in `research/shot-plan.md`), translated to Three.js camera paths.

## Metadata and upload

- Title above; description first lines + ≥2 sources (Samsung/GE support + MDPI); 2–3 hashtags in description only; upload 7–10 pm ET default; US primary.

## Gates

- Scenes built/reviewed one at a time; only owner marks `APPROVED_LOCKED` in `review/review-log.csv`.
- Music choice + narrator approval are OPEN blockers for final preflight; draft renders may use silent/temp cues only, clearly not final.
