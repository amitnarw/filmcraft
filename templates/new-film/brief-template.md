# New film brief template

Fill this before scripting or shot code. Mirror the values in `film-brief.json` and run `python scripts/validate_film.py --brief <project>/film-brief.json --ledger <project>/sound-licence-ledger.csv --project <project>`. The `--project` run also checks the craft-review packet, audio-master report, sound-craft report, music pack `OWNER-CHOICE.md`, scene review log and Review-UI scene config.

## Identity

- Film number: positive integer (e.g. 005)
- Working title (clean, no hashtags, ≤ 100 chars, ideally 35–60):
- Final title:
- Lane: `ordinary_thing_behaving_strangely`
- One sentence (the fact the viewer can repeat at dinner):
- Audience: English (US); priority countries: US / AU / UK / CA (+ optional high-CPM)
- Status: production-ready (not draft at preflight)

## Format

- Runtime target: 45–55 s (up to 60 s only with reason):
- Word count: 150–190 target with a human narrator:
- Questions in script: 0–2 (actual):
- Visual stages: 3–5 (actual):
- Reveal starts at: ____ s → leaves ____ s (must be 10–15 s)
- Policy/estimate chain or legal caveat? Must be no for this lane.
- Claim ledger path + 2–3 primary/official sources per factual claim:

## Beat sheet

| Beat | Time | Spoken line | Picture (new image / visible change) | Sound cue | Visual wink / motif |
|---|---|---|---|---|---|
| Oddity | 0–3 s | | | | |
| Wrong assumption | 3–8 s | | | | |
| Mechanism 1 | 8–18 s | | | | |
| Mechanism 2 | 18–28 s | | | | |
| Mechanism 3 | 28 s–reveal | | | | |
| Reveal | final 10–15 s | | | | |
| Loop/button | last 1–2 s | | exact first-frame composition | tail crosses seam | |

- First line + last line written together:
- Exact loop frame (first = last):

## Voice

- Narrator name (same across films):
- Type: human — no synthetic or placeholder voice in final
- Consent/licence file path:
- Approved? (Y/N) — no placeholder:
- Performance notes (warm, curious, lightly amused, not announcer):

## Visual wink and loop

- One wink description (0.5–1.5 s, silent, PG, deadpan, tied to mechanism, claim-safe):
- Recurring amber-dot / `cs.` motif use:
- Loop test: three back-to-back plays on a phone — PASS/FAIL:
- No CTA / no end card / no fade to black confirmed:

## Sound

- Music selection pack path + owner choice (`audio/music-candidates/OWNER-CHOICE.md`):
- Music cue(s) + licence:
- Ambience layers + licences:
- Foley events (recorded/licensed) + licences:
- Licence ledger path: `sound-licence-ledger.csv`
- Master target: ≈ −14 LUFS integrated, TP ≤ −1 dBTP on decoded MP4
- Audition scores (1–10, each ≥ 7):
  - Music: __  Ambience: __  Foley: __  Mix: __  Voice: __
  - Phone speaker: __  Earbuds: __  Laptop: __
  - Owner sign-off date/name:
- Any AI audio or synth-only bed? Must be no.

## Visuals / assets

- Engine: Three.js (+ Remotion)
- Free assets used + licence ledger path:
- AI-generated visual assets? Must be no.
- Blender role: none / asset_converter / hero_plate (not a full pipeline switch)
- Visual wink + motif present in shot list:
- Captions legible at 360 px phone width; loop seam invisible:

## Metadata and upload

- Clean title (no hashtags, no placeholder note):
- Description first lines + ≥ 2 primary/official source URLs:
- Hashtags in description (2–3, no #Shorts/#fyp/#trending):
- Upload window (default US 7–10 pm ET; secondary 2–4 pm ET):
- Target audience countries:
- Post-upload check at 72 h (impressions, traffic source, first-3 s swipe, AVD, replays, geography):

## Craft modules and review artefacts

- [ ] Craft modules used (copy from `templates/threejs/` with `frameClock.ts`; director intent recorded): `feel.ts` / `motionPost.ts` / `weather.ts` / `placeDressing.ts` — note which and why:
- [ ] Per-scene craft review packet (`review/scene-XX-<slug>/craft-review/{metrics.json,packet.png,report.md}`) delivered with each scene; advisory flags discussed in `NOTES.md`.
- [ ] Blind matched A/B (`scripts/craft_review.py --ab-old ... --ab-new ...`) for look/feel changes to an approved scene; key unopened until verdict recorded.
- [ ] Full-film craft review packet at `qa/craft-review/{metrics.json,packet.png,report.md}`.
- [ ] Sound craft report at `audio/review/sound_craft.json` (cue sheet `audio/review/cues.json`).
- [ ] Audio master report at `audio/review/audio_master.json` (`applied: true`, decoded ≈ −14 LUFS ±1, TP ≤ −1 dBTP).
- [ ] Scene review log `review/review-log.csv`: every scene `APPROVED_LOCKED`, locked true, owner-approved.
- [ ] Music selection pack candidate ledger has 3–5 licensed candidates; `OWNER-CHOICE.md` records the owner's choice (not OPEN/placeholder).
- [ ] Review-UI `review/scene-config.json` valid; saved versions and `review/audit-log.jsonl` retained.

## Preflight output

- Command run (`--project <project>` included):
- Result: PASS / WARN / FAIL
- Warnings accepted by owner (if any):
