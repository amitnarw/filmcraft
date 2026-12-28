---
name: ordinary-mystery-short
description: "Use for every new Film 004+ / Film 002-onward Contact Sheet short before writing, voicing or producing: ordinary thing behaving strangely format, 45-55s beat sheet, human narrator, sound audition gate, one visual wink, loop ending, scene-by-scene owner review (one scene at a time), craft review packets/blind A/B, sound-craft checks, default audio-master finish and project preflight."
---

# Ordinary mystery short (Film 004+)

Use this skill for any new Contact Sheet film from Film 004 onward. Read `docs/18-film004-shortform-playbook.md` first; it is canonical. This skill is the quick working checklist.

## Non-negotiables

1. **One idea:** an ordinary thing, behaving strangely — and the true reason why.
2. **Length:** 45–55s; up to 60s only if the story earns it. Never pad.
3. **Reveal:** held until the final 10–15s. At most 2 questions. No CTA, channel intro, title card or "thanks for watching".
4. **Voice:** one consistent human narrator, recorded/approved before picture lock. No proxy/TTS in a final Film 004+ film; no placeholder note in a final description.
5. **Sound:** licensed/recorded music + ambience + foley. No un-auditioned homemade synth soundtrack. Fill a licence ledger. Human audition each stem and full mix ≥7/10 on phone speaker, earbuds and laptop. Target ≈−14 LUFS integrated / TP ≤ −1 dBTP.
6. **One visual wink:** 0.5–1.5s, silent, PG, deadpan, tied to the mechanism; recurring amber-dot/`cs.` motif; never confuse a number, name or claim.
7. **Loop:** first and last frame match in composition/light/motion; last line re-frames the first. Test three loops on a phone.
8. **Engine/assets:** Three.js + hand-coded visuals + curated free GLB/HDRIs allowed (keep asset licence list). No AI images, video, meshes or audio. Blender only as optional headless asset converter/baker or hero plate, not a default pipeline switch.
9. **Audience:** English (US), US-first but internationally legible; priority US → AU → UK → CA → NZ/IE. Shorts = reach; long-form/sponsors later.
10. **Metadata:** clean title, 2–3 hashtags in description (never title), ≥2 primary/official sources, no placeholder disclosure in final.
11. **Scene-by-scene owner review (owner decision, 27 Dec 2026):** do NOT build the whole film and then let the owner review the whole film. Lock the global kit, split into 5–12 s scene blocks, build **one scene at a time**, deliver only that scene's clip + 360 px stills + notes, get owner **APPROVED** or change notes, then unlock the next scene. Full assembly/finish only after every scene is approved. Details: `docs/19-scene-by-scene-review.md`; log: `templates/scene-review/`.
12. **Music selection gate (owner decision, 27 Dec 2026):** do NOT lock one cue silently and only let the owner hear it in the finished film. At global-kit stage prepare 3–5 licensed candidate cues (recommended pick + alternatives) with a candidate licence ledger, exact source section timestamps for each, level-matched 25–35 s demos covering opening + reveal-to-tail, and a short recommendation note. Owner listens and chooses (`audio/music-candidates/OWNER-CHOICE.md`, not OPEN/placeholder); only the chosen cue goes into final stems and `sound-licence-ledger.csv`. Details: `docs/20-music-selection-and-review.md`; templates: `templates/music-review/`.
13. **Craft review packet + blind A/B (default since 27 Dec 2026, `docs/21`):** every scene review package includes `craft-review/{metrics.json, report.md, packet.png}` from `scripts/craft_review.py` (≤8 tiles, burned frame numbers); report advisory hook/loop-seam/brightness flags in `NOTES.md`. Every look/feel change to an approved scene is delivered as a blind matched A/B (`--ab-old ... --ab-new ...`); keep `blind/ab-key.json` unopened until the verdict is recorded. All numeric thresholds are starting values; the owner's eye decides.
14. **Craft modules, sound craft and audio master (default since 27 Dec 2026, `docs/21`):** copy the needed deterministic modules from `templates/threejs/` with `frameClock.ts` (`feel.ts` + `motionPost.ts` default kit; `weather.ts` for atmosphere; `placeDressing.ts` for places; see `craft-integration.example.tsx`) and record director intent. Keep `audio/review/cues.json` and run `scripts/sound_craft.py --json audio/review/sound_craft.json` (onsets 0..+1 frame late, take rotation, hits 3–6 dB over bed; advisory). Finish through `scripts/finish.py --audio ...` which runs the audio master gate **by default** (decoded −14 LUFS ±1, TP ≤−1 dBTP; save `audio/review/audio_master.json`); `--no-audio-master` / `--legacy-audio` is the legacy-archive escape only. No TAA/reprojection/SSR/SSGI.

## Beat sheet to fill

| Beat | Time | Spoken line | Picture (new image/visible change) | Sound cue/motif |
|---|---|---|---|---|
| Oddity | 0–3s | names the visible odd thing; no "have you ever wondered" | opening image, moving at frame 0 | ambience + music entry |
| Wrong assumption | 3–8s | one likely guess; do not answer | second view or zoom | small accent if motivated |
| Mechanism 1 | 8–18s | one step | new cutaway/view | foley if action |
| Mechanism 2 | 18–28s | one step | new cutaway/view | foley if action |
| Mechanism 3 | 28–reveal | one step | new cutaway/view | foley if action |
| Reveal | final 10–15s | true reason, one sentence | payoff image | music opens / resolves |
| Loop/button | last 1–2s | last line reframes first line | exact first-frame composition | tail crosses seam |

- 3–5 visual stages; every line changes the picture; camera/light/secondary motion alive in every shot.
- Write the first and last lines together. Put the answer last.
- Roughly 150–190 words for 45–55s of human narration; natural pace, allow breath. Let the beat sheet decide final length.
- If the topic needs a second caveat, a law/estimate chain or more than 2 questions, it is the wrong topic for this lane.

## Workflow

1. Scaffold with `python scripts/new_film.py --project <dir> --film-number <n> --title "<clean title>"`; it creates the draft brief, ledgers, review/music/QA folders and `NEW-FILM-CHECKLIST.md`. Fill `film004-brief.json` + the human brief (mirror `templates/film004-shortform/brief-template.md`); build the claim ledger with `research-fact-ledger` (2–3 primary sources for each fact).
2. Write the beat sheet and script; run `human-dialogue-pass`, `script-anti-slop` and the linter/read-aloud as applicable.
3. Lock the global kit: script/timing, claim ledger, label/caption visual system, clean licensed/recorded audio identity, narrator spec; copy the needed `templates/threejs/` craft modules + `frameClock.ts` from `templates/threejs/` and record director intent; list 5–12 s scene review blocks in `review/review-log.csv`.
   - **Music selection gate:** prepare 3–5 licensed candidates (recommended pick + alternatives), exact source timestamps, level-matched 25–35 s demos + recommendation note; owner listens and chooses the cue in `audio/music-candidates/OWNER-CHOICE.md` before it is locked into final stems/scenes (`docs/20-music-selection-and-review.md`).
4. Record/approve the human narrator; no TTS placeholder in final. (Can run in parallel with early scene prep; remake captions/timings when voice lands and re-review affected scenes.)
5. Choose music/ambience/foley; log every asset in `templates/film004-shortform/sound-licence-ledger.csv`; mix and record audition scores in the brief. Keep `audio/review/cues.json` and run `scripts/sound_craft.py --cues audio/review/cues.json --json audio/review/sound_craft.json`; check onset/take/hit flags (advisory starting values). Check noise floor/hiss before delivery.
6. **Build one scene at a time** in Three.js with the locked kit, one visual wink + recurring motif and the needed craft modules. Run `scripts/craft_review.py --video <scene clip> --out review/scene-XX-<slug>/craft-review ...`; deliver `review/scene-XX-<slug>/` (clip + 360 px proof + stills + `NOTES.md` + craft review metrics/report/packet); wait for the owner's APPROVED or change notes before building the next scene. For any look/feel change to an approved scene, add a blind matched A/B (`--ab-old ... --ab-new ... --out qa/ab`, key unopened until verdict). Do not render/finish the whole film first. See `docs/19-scene-by-scene-review.md` and `docs/21-craft-rules.md`.
7. After all scenes are approved, assemble the full film, run full-film `scripts/craft_review.py --out qa/craft-review`, finish with the default audio-master gate (save `audio/review/audio_master.json`), and run preflight before final/publish:

   `python scripts/validate_film004.py --brief <project>/film004-brief.json --ledger <project>/sound-licence-ledger.csv --project <project>`

   This checks brief + ledger plus craft-review packet, audio-master report, sound-craft report, music pack `OWNER-CHOICE.md` + candidate ledger, and every scene row `APPROVED_LOCKED`.
8. QA on decoded MP4: loudness/true peak, loop seam x3, phone watch, caption legibility, clean audio/no hiss, no placeholder text, clean metadata. Final human watch/listen sign-off.
9. Publish in the chosen US-primary window; check Studio after 72h; update the project log and scene review record.

## Do not

- Reuse the Film 003 policy-density structure (bill → data centres → grid → auction → $29.4B → law → old costs) in 45–55s.
- Ship anything before the human sound audition passes; LUFS numbers alone do not clear a film.
- Copy Zack's characters/scenes or Ricks's characters/style-kit scripts; borrow the grammar, not the costume.
- Move to Blender or AI asset generation just because tools are available.
- Put a placeholder-voice note or hashtags in the final title/description.
- Build/render/finish the whole film before the owner has approved each scene one at a time (see `docs/19-scene-by-scene-review.md`).
- Let audible hiss/static/hum or any un-auditioned noise floor ship in the sound bed.
- Deliver a scene review without its craft review packet, or open `blind/ab-key.json` before the A/B verdict is recorded.
- Use `--no-audio-master` / `--legacy-audio` on a new-standard film; that flag is only for legacy archives.
- Wire visual/craft helpers from outside the repo (e.g. the WhatIf factory); implement/adopt clean-room only.

## Output

A filled brief + claim ledger + script/beat sheet + licence ledger + audition scores + Three.js build + per-scene and full-film craft review packets + sound-craft report + audio-master report + review log + preflight PASS printed/retained in the project folder. Default workflow checklist: `templates/film004-shortform/new-film-checklist.md`; craft rules: `docs/21-craft-rules.md`; research and sources: `research/2026-12-26-film004-shortform/README.md`.
