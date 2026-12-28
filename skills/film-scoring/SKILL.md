---
name: film-scoring
description: "Use when spotting, editing, mixing and crediting music and sound for a new Contact Sheet film. Default is licensed/recorded music, ambience and foley with owner audition ≥7/10 and audio master ≈−14 LUFS / TP ≤−1 dBTP; code-driven synthesis is an explicit exception, never the default."
---

# Film scoring and sound stems

New-standard films use licensed or recorded music, ambience and foley, chosen by the owner before scenes are built. Full rules: `docs/20-music-selection-and-review.md`, `docs/05-music-and-sound.md`, `docs/21-craft-rules.md`.

## Default path

1. **Music Selection Pack (before scenes):** 3-5 candidates (normally editor's pick + 2 alternatives), each CC-BY 4.0, CC0, public domain or commissioned/recorded; commercial use and YouTube monetisation allowed. Log each candidate in `audio/music-candidates/candidate-licence-ledger.csv` with title, creator, source URL, licence, exact attribution and download date.
2. **Exact source sections + demos:** for each candidate give source start/end seconds, edit/crossfade points and beat mapping; make a level-matched 25-35 s audition demo in film order (opening + reveal-to-tail) and `PLAYLIST.md` with exact timecodes and attribution. Optional voice-less mockup for shortlisted cues.
3. **Owner listening gate:** the owner listens on laptop, earbuds and phone and records the choice in `audio/music-candidates/OWNER-CHOICE.md` (not OPEN/placeholder). Only the chosen track moves into the final `sound-licence-ledger.csv` and published credits. Do not lock music into final stems before this.
4. **Ambience and foley:** recorded or licensed sources; no constant hiss/noise-floor bed; layer transient + body + tail for foley. Every final asset gets a ledger row.
5. **Mix:** keep the voice clearly on top; continuous music/ambience roughly −16 to −20 dB under speech; duck only the speech band (about 2-4 dB in 1-4 kHz during speech), not the whole spectrum. Let tails cross the loop seam; music resolves on the last image.
6. **Sound craft:** fill `audio/review/cues.json` and run `python scripts/sound_craft.py --cues audio/review/cues.json --json audio/review/sound_craft.json`. Advisory checks: onsets 0..+1 frame late (never early), repeated take rotation, hit 3-6 dB over bed.
7. **Audio master:** `scripts/finish.py --audio ...` runs `scripts/audio_master.py` with no bypass. Target decoded delivery −14 LUFS ±1 and true peak ≤ −1 dBTP. Save `audio/review/audio_master.json`.
8. **Audition:** score music, ambience, foley, mix and voice 1-10 (each ≥ 7) on phone speaker, earbuds and laptop; record owner sign-off in the brief.

## What is not allowed

- No AI music, AI ambience or AI foley. No unlicensed previews or tracks. No paid API dependency.
- No synth-only bed as the default. No numpy/scipy-generated soundtrack substituting for real recorded/licensed sound.
- No music locked into final stems before `OWNER-CHOICE.md` records a real choice.
- No self-graded audition or skipped listening gate.

## Explicit exception

If the owner explicitly commissions an original score, use only real recorded/licensed samples or performances, keep stems separated, log sources, and still pass the owner listening gate, `sound_craft.py` checks, the mandatory audio master gate and preflight. A code-driven score is never assumed.
