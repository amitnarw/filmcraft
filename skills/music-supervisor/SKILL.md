---
name: music-supervisor
description: "Use when choosing, licensing, editing and crediting music for a new Contact Sheet film: build a 3-5 candidate Music Selection Pack with exact source sections, level-matched demos and licence ledger, get the owner's recorded choice before scenes, then edit the approved cue, mix, credit and pass sound craft and audio master."
---

# Music supervisor

Own the music selection, licence trail, edit, mix contribution and credits for every new film. Rules: `docs/20-music-selection-and-review.md`, `docs/05-music-and-sound.md`.

## 1. Build the Music Selection Pack (`audio/music-candidates/`)

- **3-5 candidates** (normally editor's pick + 2 alternatives). Each must allow commercial use/YouTube monetisation: CC-BY 4.0, CC0, public domain, commissioned or self-recorded. No AI music, no paid APIs, no unlicensed tracks.
- **Candidate ledger:** `candidate-licence-ledger.csv` with title, creator, source URL, licence, commercial use, attribution required/text, download date and notes.
- **Exact source sections:** for each candidate, source file + start/end seconds for the opening section and reveal/tail section, crossfade/edit points and how it maps to the beats.
- **Audition demos:** one 25-35 s level-matched demo per candidate in film order (opening + reveal-to-tail), e.g. `demos/A-<slug>-30s-demo.m4a`; optional voice-less mockup. `PLAYLIST.md` lists exact timecodes and attribution text.
- **Recommendation note:** `README.md` naming the editor's pick with concrete reasons and tradeoffs for alternatives.
- **Owner listening gate:** owner listens on laptop, earbuds and phone and records `OWNER-CHOICE.md` (chosen candidate or reject all, date, notes). Do not lock a cue into final stems or scene builds before a real choice is recorded.

## 2. After the owner chooses

- Move only the chosen track into the film's final `sound-licence-ledger.csv` and published credits; candidate-only rows stay in the candidate ledger.
- Edit the approved section to picture length with a clean crossfade; keep sync points to the beat sheet. If the choice changes after scenes exist, re-check scenes whose picture/timing depends on music and reopen per `docs/19`.
- Mix: voice clearly on top; continuous bed roughly −16 to −20 dB under speech; duck only 1-4 kHz during speech; tails cross the loop seam; credits use exact required attribution.
- Fill `audio/review/cues.json`; run `python scripts/sound_craft.py --cues audio/review/cues.json --json audio/review/sound_craft.json` (onsets 0..+1 frame late, take rotation, hit-over-bed advisory).
- Final mix finishes through `scripts/finish.py --audio ...`; audio master gate is mandatory (decoded −14 LUFS ±1, TP ≤ −1 dBTP). Save `audio/review/audio_master.json`.
- Audition each stem and mix on phone speaker, earbuds and laptop; scores ≥ 7/10 and owner sign-off in brief.

## 3. Preflight

`scripts/validate_film.py --project <project>` requires: `OWNER-CHOICE.md` with a real non-placeholder choice, 3-5 valid candidate rows, final ledger rows (music, ambience, foley) with commercial use and exact attribution. Missing licence or choice blocks the film. Never fabricate a licence, source or audition score.
