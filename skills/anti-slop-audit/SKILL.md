---
name: anti-slop-audit
description: "Art-director pass over shot stills, scene packages and full-film QA before approval: banned design, story clarity, focal point, text legibility at 360 px, one visual wink, loop seam, human narrator, licensed/recorded sound, craft review packet and clean metadata."
---

# Anti-slop audit

Use per scene before delivery and on the full film before publish. Canonical rules: `docs/08-research-and-visual-anti-slop.md`, `docs/03-visual-language.md`, `docs/18-new-film-playbook.md`, `docs/21-craft-rules.md`.

## 1. Program checks first

- Per scene and full film: run `scripts/craft_review.py` and inspect `metrics.json`, `report.md`, `packet.png` (≤ 8 tiles with burned frame numbers) and tiles. Summarize advisory flags (hook lit/moving/readable, brightness dips/flashes, loop seam) in `NOTES.md`.
- Sound: `scripts/sound_craft.py --cues audio/review/cues.json --json audio/review/sound_craft.json`; check cue onsets (0..+1 frame late, never early), take rotation, hit-over-bed (3-6 dB).
- Audio master: `scripts/finish.py --audio ...` runs `scripts/audio_master.py` by default with no bypass. Decoded delivery target: −14 LUFS ±1, true peak ≤ −1 dBTP. Save `audio/review/audio_master.json`.
- Look/feel change to an approved scene: blind matched A/B (`scripts/craft_review.py --ab-old ... --ab-new ... --out qa/ab`); key stays unopened until verdict recorded.
- Preflight: `scripts/validate_film.py --brief <project>/film-brief.json --ledger <project>/sound-licence-ledger.csv --project <project>`. Resolve or waive every WARN and FAIL in writing.

## 2. Design and story audit (stills and frames)

- [ ] No giant ALL-CAPS headline stacks, gradient words or tracked overline labels; locked type kit only.
- [ ] No HUD chips, frosted-glass cards, neon bars, odometer counters or fake telemetry panels.
- [ ] No generic glossy 3D blobs or decorative assets with no explanatory job.
- [ ] One clear focal point per shot; the viewer can tell what changed and why it matters in any frame.
- [ ] First 2 seconds show the ordinary thing behaving strangely; no channel intro or title card.
- [ ] Every line changes the picture; no beat that only restates the title.
- [ ] Exactly one visual wink: 0.5-1.5 s, silent, deadpan, PG, tied to the mechanism, claim-safe, not competing with a number/name/caveat.
- [ ] Recurring `cs.` / burnt-amber-dot motif used consistently.

## 3. Legibility and loop

- [ ] Captions and labels legible at 360 px phone width; caption safe zone respected; no collisions, clipping or edge crowding; labels anchored clearly.
- [ ] Caption timing matches the approved human read; on-screen numbers/names/dates match the claim ledger.
- [ ] Loop seam: first and last frames share composition, light, subject position and motion direction; last line reframes the first; music/ambience tails cross the seam; three back-to-back phone loops show no visible seam.
- [ ] No CTA, lesson, end card or fade to black.

## 4. Voice and sound audit

- [ ] One consistent human narrator with written consent/licence; no synthetic, cloned or placeholder voice in final; no placeholder-voice note in description.
- [ ] Music, ambience and foley are licensed or recorded, with complete rows in `sound-licence-ledger.csv`; chosen track has a real `OWNER-CHOICE.md`; 3-5 valid candidate rows; required credits present.
- [ ] No AI audio and no synth-only bed by default. No audible hiss, static or constant noise-floor bed.
- [ ] Audition scores ≥ 7/10 for music, ambience, foley, mix and voice on phone speaker, earbuds and laptop; owner sign-off recorded.
- [ ] Music/ambience sit roughly −16 to −20 dB under speech where continuous; key words, names and numbers unobscured; duck only the speech band.

## 5. Metadata and gates

- [ ] Clean title ≤ 100 chars, no hashtags, no placeholder-voice note.
- [ ] Description opens with what the viewer learns, then ≥ 2 primary/official sources, required credits and a method note only if true.
- [ ] 2-3 topical description hashtags; none of `#Shorts`, `#fyp`, `#foryou`, `#trending`, `#viral`.
- [ ] Every scene in `review/review-log.csv` is `APPROVED_LOCKED` with `locked: true`, owner-approved, no duplicate scene ids.
- [ ] Review-UI `review/scene-config.json` valid; versions/audit retained if used.
- [ ] Human final watch and listen sign-off recorded. Program PASS never replaces the owner's eye and ear.
