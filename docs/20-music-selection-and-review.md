# 20 — Music selection pack and owner listening gate (owner decision, 27 Dec 2026)

**Status:** canonical working rule for every new Contact Sheet film from Film 002 onward and any not-yet-uploaded film where feasible.  
**Applies:** music choice at the start of the project (global-kit stage), before scenes are built or locked.  
**Companions:** [`18-film004-shortform-playbook.md`](18-film004-shortform-playbook.md) §6, [`19-scene-by-scene-review.md`](19-scene-by-scene-review.md), `skills/ordinary-mystery-short/SKILL.md`, `skills/music-supervisor/SKILL.md`, `templates/music-review/`, and research record §15 in `research/2026-12-26-film004-shortform/README.md`.

---

## 1. Why this rule exists

Choosing one track silently and locking it into the mix means the owner only discovers (or dislikes) the music after the film is already built. The owner decided (27 Dec 2026) that the music should be chosen **from the start**, with alternatives to listen to:

> provide the selected one, alternatives, and which part of each track will be used, so the owner can listen to all and select the best one.

---

## 2. Rule

Before scene builds begin (during the global-kit lock in `docs/19` §2), the music supervisor/audio editor prepares a **Music Selection Pack** for the owner:

1. **3–5 candidate tracks** (normally 3: the editor's selected pick + 2 alternatives), all:
   - licensed/recorded free assets (CC-BY 4.0 / CC0 / public domain / recorded live), commercial use + YouTube monetisation allowed, no "personal/educational only";
   - **no AI music, no paid APIs, no unlicensed previews**;
   - logged in a **candidate licence ledger** (`audio/music-candidates/candidate-licence-ledger.csv`) with title, creator, source URL, licence, exact attribution text, download date. Even candidates not chosen must be traceable; never include an unlicensed track in a demo.
2. **Exact section/timestamps for every candidate** — not just "track title":
   - source file, chosen source start–end for this film (e.g. `Cirrus.mp3 1.495–54.495 s`), edit points/crossfades, and how the cue maps to the film's beats (hook 0–11, cutaway 11–18, pressure/load 18–39.9, reveal 39.9–46.65, loop tail 46.65–53.0);
   - if the task needs a lift at the reveal or a calm tail, state where the candidate's section provides it (or the planned ride).
3. **One short audition demo per candidate** (and a rough full 53 s voice-less mockup for the shortlisted/selected cue):
   - recommended demo length ~25–35 s, showing **the opening section + reveal-to-tail section** in film order with a short crossfade and tiny 0.3–0.5 s fade where needed; level-match all candidate demos to the same target loudness (e.g. −20 to −22 LUFS) so the comparison is fair;
   - file names include label/name, e.g. `audio/music-candidates/demos/A-cirrus-30s-demo.m4a`, plus a `PLAYLIST.md` that lists each demo's exact source timecodes and attribution text;
   - no misleading edits/beats; no voice in demos (unless voice exists and the owner wants a voiced comparison).
4. **A short recommendation note** (`audio/music-candidates/README.md`):
   - selected candidate and 2–3 concrete reasons (tone, pacing, mix compatibility, licence);
   - tradeoffs/risks for each alternative;
   - exact attribution text required for each candidate.
5. **Owner listening gate:** the owner listens to every demo (laptop, earbuds, phone) and picks one — or rejects all. Record the decision, date and notes in `audio/music-candidates/OWNER-CHOICE.md` (or equivalent). **Do not lock the music into final stems or scene builds before this choice** (a provisional scratch bed is fine for early tests, clearly marked provisional). Only the chosen track goes into the film's final `sound-licence-ledger.csv` / published credits; candidate-only rows remain in the candidate ledger. `scripts/new_film.py` scaffolds the pack with `OWNER-CHOICE.md` OPEN and `OWNER-CHOICE.template.md`; `scripts/validate_film004.py --project` requires a recorded non-placeholder choice and 3–5 valid rows in `candidate-licence-ledger.csv` before preflight passes.
6. If the owner changes the chosen music after scenes are built, only the audio bed and any music-synced rides/demos change; scenes whose picture/transitions/labels depend on music timing are re-checked/re-reviewed per `docs/19`. Film 002's current *Cirrus* mix is provisional until this gate closes.
7. **After the choice:** the selected cue enters the mix and final ledger; fill `audio/review/cues.json` (including music/ambience/foley hit points, takes and bed/hit RMS where available) and run `scripts/sound_craft.py --json audio/review/sound_craft.json` (onsets 0..+1 frame late, repeated takes rotate, hits 3–6 dB over bed — advisory starting values). Final delivery goes through the default audio master gate in `scripts/finish.py` and must land decoded ≈−14 LUFS ±1 / TP ≤−1 dBTP (`audio/review/audio_master.json`; see `docs/21-craft-rules.md`).

---

## 3. Candidate demo format (recommended)

| Field | Value |
|---|---|
| Candidate | A / B / C / D |
| Track | title, creator, source URL |
| Licence | CC-BY 4.0 / CC0 / public domain + exact attribution text |
| Source section used | e.g. source `1.495–15.5 s` (hook segment) + `39.4–54.5 s` (reveal/tail segment) |
| Edit | 0.8–1.5 s equal-power crossfade between sections; short tail fade; level-matched to target LUFS |
| Demo file | `demos/<slug>-30s-demo.m4a` |
| Full mockup (optional) | `mockups/<slug>-53s-bed.wav` (voice-less) |
| Owner score/choice | `OWNER-CHOICE.md` — chosen/rejected + notes |

The exact arrangement is editorial; the point is that the owner can hear **the part that will actually be used** from each candidate, not a random 30 s of the full track.

---

## 4. Film 002 status (27 Dec 2026)

- Provisional selected track: **“Cirrus” by Scott Buckley** (CC-BY 4.0) — source `1.495–54.495 s`, used in the current voice-less preview; bed `-21.93 LUFS / -7.57 dBTP` after hiss fix.
- **Music Selection Pack delivered** in `airplane-window-002/audio/music-candidates/`: four Scott Buckley CC-BY 4.0 candidates, all with exact single continuous source sections, candidate licence ledger, playlist, matched demos and optional 53 s mockups:
  - **A — Cirrus** (provisional pick): source `1.495–54.495 s`; demo `demos/A-cirrus-25s-demo.m4a`; mockup `mockups/A-cirrus-53s-bed.wav`; ~−21.5 LUFS, +2.35 dB realized reveal lift. Confirming A needs no mix rebuild.
  - **B — Shadows and Dust** (alternative): source `27.0–80.0 s`; strong natural cutaway/reveal swells (+4.39 dB reveal realized) but cutaway swell at 11–15 s and later reveal; demo/mockup under `demos/` / `mockups/`.
  - **C — Meanwhile** (alternative, runner-up): source `101.0–154.0 s`; natural strings swell lands on reveal (+6.48 dB realized) but brighter piano/strings need more ducking.
  - **D — Cobalt** (alternative): source `170.0–223.0 s`; calmest + only natural ending, but reveal lift is fader-driven (+1.61 dB) — weakest fit.
- Demos are 25.109 s AAC 256k, film order (opening 0–13 s → 1 s crossfade → reveal-to-tail 39.9–53 s → 0.4 s fade), ffmpeg loudness matched at −21.47…−21.50 LUFS; mockups are 53.0 s 48 kHz/24-bit music-only beds at −21.50 LUFS. Exact timecodes/attributions: `PLAYLIST.md`; reasoning/tables: `README.md`; licence rows: `candidate-licence-ledger.csv`.
- **Owner choice: OPEN** — `OWNER-CHOICE.md` is blank/OPEN; `music-candidates.csv` owner_decision OPEN. **Do not treat Cirrus as final until the owner listens and chooses.** The owner can listen/choose in the Review Studio Music tab (`http://127.0.0.1:5180/#music`) or by editing `OWNER-CHOICE.md`; choice persists to `OWNER-CHOICE.md` + `review/owner-decisions.json`.
- If Cirrus is confirmed, the existing mix stands as the selected bed; if another candidate wins, the audio bed (music + ambience + foley, 50.40/50.74 cues) is rebuilt to the chosen section/rides, re-QA'd and re-auditioned (picture timing unchanged unless music-synced rides move scene timing). Only the chosen track goes into the film's final `sound-licence-ledger.csv`.

---

## 5. Owner-facing Review Studio + edit controls (research complete, Phase 1 proposal)

**Delivered 27 Dec 2026:** local **Film 002 Review Studio** at `airplane-window-002/review-ui/` → `http://127.0.0.1:5180/` (Node server, no build, no external network). First part lets the owner check Overview, Scene 01 review (clip + 360 px proof + APPROVE/CHANGES saved locally; Scenes 02–07 locked), Music selection (A–D demos + choice), Full preview, Quality gates, and Research & roadmap. Owner decisions save to `review/owner-decisions.json`, `review-log.csv`, `OWNER-DECISION.md`, `OWNER-CHOICE.md`.

**Research completed:** `Filmcraft/research/2026-12-27-review-ui-and-quality-workflow/README.md` (options compared: Remotion Studio, Editor Starter $600, @remotion/player, Clipkit Apache-2.0 UI / BSL runtime, Twick SUL, RVE/OpenVideo/IMGLY/Shotstack, desktop NLEs, custom Review Studio; quality-maintenance system). **Recommendation:** do not build a full browser NLE or buy a Remotion editor template now; use the custom Review Studio now and a targeted **Scene Control Panel** as Phase 1 if the owner wants edit controls; keep standalone Three.js for the next films; revisit Remotion-first or Clipkit only after a proof-of-concept.

**Not wired yet — proposal / go-ahead needed:**

- Phase 1 Scene Control Panel: per-scene JSON overrides consumed by the existing renderer (caption text/timing, label copy/placement/visibility, optional element toggles, scene trim/handle, constrained palette/look, music cue/section + stem gains) → save → preview → render only the changed scene chunk → re-stitch; live collision/bounds/noise-floor QA; audit log. This is not a free-form NLE and does not expose raw code.
- Existing Remotion Studio and the What-If dashboard (`ui/`) are built around legacy WhatIf Remotion compositions, **not** Film 002's standalone Three.js/Playwright scene; they cannot currently edit Film 002.
- Any such editor must still preserve the scene-by-scene owner-review gate, claim ledger, no-AI/no-TTS-final rules and clean-audio/no-hiss floor.

---

## 6. Source triggers

- Playbook §6 (sound) + §9 step 4 (global kit).
- `docs/19-scene-by-scene-review.md`.
- `templates/music-review/` (incl. `OWNER-CHOICE.template.md`); `templates/scene-review/`; `templates/film004-shortform/sound-cues.template.json`.
- Craft rules: [`21-craft-rules.md`](21-craft-rules.md) — `scripts/sound_craft.py`, `scripts/audio_master.py`, default audio master in `scripts/finish.py`.
- Research: `research/2026-12-27-review-ui-and-quality-workflow/README.md`; dossier `research/2026-12-26-film004-shortform/README.md` §14–§15.
- Review Studio: `airplane-window-002/review-ui/README.md`.

**Owner front-end todo (27 Dec 2026 — research complete, UI delivered):** Review Studio prototype at `airplane-window-002/review-ui/` (`http://127.0.0.1:5180/`) is the first deliverable; the full options study and quality system are in `research/2026-12-27-review-ui-and-quality-workflow/README.md`. Phase 1 edit controls remain a proposal awaiting owner go-ahead.
