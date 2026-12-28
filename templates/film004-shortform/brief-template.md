# Film 004+ brief template

Fill this before scripting or shot code. Mirror the `film004-brief.template.json` values and run `python scripts/validate_film004.py --brief <project>/film004-brief.json --ledger <project>/sound-licence-ledger.csv --project <project>` (new films; see `new-film-checklist.md`). The `--project` run also checks the craft-review packet, audio-master report, sound-craft report, music pack `OWNER-CHOICE.md` and scene review log.

## Identity

- Film number: 004
- Working title (clean, no hashtags, ≤100 chars, ideally 35–60):
- Final title:
- Lane: `ordinary_thing_behaving_strangely`
- One sentence (the fact the viewer can repeat at dinner):
- Audience: English (US); priority countries: US / AU / UK / CA (+ optional high-CPM)
- Status: production-ready (not draft at preflight)

## Format

- Runtime target: 45–55s (hard cap 60s only with reason):
- Word count: 150–190 target with human narrator:
- Questions in script: 0–2 (actual):
- Visual stages: 3–5 (actual):
- Reveal starts at: ____s → leaves ____s (must be 10–15s)
- Policy/estimate chain or legal caveat? Must be no for this lane.
- Claim ledger path + 2–3 primary/official sources per factual claim:

## Beat sheet

| Beat | Time | Spoken line | Picture (new image / visible change) | Sound cue | Visual wink / motif |
|---|---|---|---|---|---|
| Oddity | 0–3s | | | | |
| Wrong assumption | 3–8s | | | | |
| Mechanism 1 | 8–18s | | | | |
| Mechanism 2 | 18–28s | | | | |
| Mechanism 3 | 28–reveal | | | | |
| Reveal | final 10–15s | | | | |
| Loop/button | last 1–2s | | exact first-frame composition | tail crosses seam | |

- First line + last line written together:
- Exact loop frame (first = last):

## Voice

- Narrator name (same across films):
- Type: human — no TTS/proxy in final
- Consent/licence file path:
- Approved? (Y/N) — no placeholder:
- Performance notes (warm, curious, lightly amused, not announcer):

## Visual wink and loop

- One wink description (0.5–1.5s, silent, PG, deadpan, tied to mechanism, claim-safe):
- Recurring amber-dot / `cs.` motif use:
- Loop test: three back-to-back plays on phone — PASS/FAIL:
- No CTA/no end card/no fade to black confirmed:

## Sound

- Music selection pack path + owner choice (`audio/music-candidates/OWNER-CHOICE.md`):
- Music cue(s) + licence:
- Ambience layers + licences:
- Foley events (recorded/licensed) + licences:
- Licence ledger path: `sound-licence-ledger.csv`
- Master target: ≈−14 LUFS integrated, TP ≤−1 dBTP on decoded MP4
- Audition scores (1–10, each ≥7):
  - Music: __  Ambience: __  Foley: __  Mix: __  Voice: __
  - Phone speaker: __  Earbuds: __  Laptop: __
  - Owner sign-off date/name:
- Any synth/AI audio? Must be no by default.

## Visuals / assets

- Engine: Three.js (+ Remotion)
- Free assets used + licence ledger path:
- AI-generated visual/audio assets? Must be no.
- Blender role: none / asset_converter / hero_plate (not a full pipeline switch)
- Visual wink + motif present in shot list:
- Captions legible at 360px phone width; loop seam invisible:

## Metadata and upload

- Clean title (no hashtags, no placeholder note):
- Description first lines + ≥2 primary/official source URLs:
- Hashtags in description (2–3, no #Shorts/#fyp/#trending):
- Narrative-voice disclosure only if final voice needs it; no placeholder-voice note in a final upload:
- Upload window (default US 7–10pm ET; secondary 2–4pm ET):
- Target audience countries:
- Post-upload check at 72h (impressions, traffic source, first-3s swipe, AVD, replays, geography):

## Craft modules and review artefacts (default for new films)

- [ ] Craft modules used (copy from `templates/threejs/` with `frameClock.ts`; director intent recorded): `feel.ts` / `motionPost.ts` / `weather.ts` / `placeDressing.ts` — note which and why:
- [ ] Per-scene craft review packet (`review/scene-XX-<slug>/craft-review/metrics.json`, `packet.png`, `report.md`) delivered with each scene; advisory flags discussed in `NOTES.md`.
- [ ] Blind matched A/B (`scripts/craft_review.py --ab-old ... --ab-new ...`) for look/feel changes to an approved scene; key unopened until verdict recorded.
- [ ] Full-film craft review packet at `qa/craft-review/{metrics.json,packet.png,report.md}`.
- [ ] Sound craft report at `audio/review/sound_craft.json` (cue sheet `audio/review/cues.json`).
- [ ] Audio master report at `audio/review/audio_master.json` (`applied: true`, decoded ≈−14 LUFS ±1, TP ≤ −1 dBTP). `scripts/finish.py` runs this gate by default; `--no-audio-master` is the legacy escape only.
- [ ] Scene review log `review/review-log.csv`: every scene `APPROVED_LOCKED`, locked true, owner-approved.
- [ ] Music selection pack candidate ledger has 3–5 licensed candidates; `OWNER-CHOICE.md` records the owner's choice (not OPEN/placeholder).

## Preflight output

- Command run (`--project <project>` included):
- Result: PASS / WARN / FAIL
- Warnings accepted by owner (if any):
