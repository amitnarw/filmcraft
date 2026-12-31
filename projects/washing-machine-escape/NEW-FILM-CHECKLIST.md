# New film checklist — Film 001: Why Your Washing Machine Tries To Escape

Project: `D:\amit\filmcraft\projects\washing-machine-escape`

Default workflow for every new-standard Contact Sheet film. Canonical rules: `docs/18-new-film-playbook.md`, `docs/19-scene-by-scene-review.md`, `docs/20-music-selection-and-review.md`, `docs/21-craft-rules.md`, `docs/22-review-ui-phase1.md`. All craft thresholds are starting values and advisory until calibrated; the owner's eye and ear are final.

## 0. Scaffold and brief

- [ ] Project scaffolded with `python scripts/new_film.py` (this file, `film-brief.json`, ledgers, review/music/QA folders, `review/scene-config.json`).
- [ ] Fill `film-brief.json` and `film-brief.md`; status `production-ready` (not `draft`) only at preflight.
- [ ] Claim ledger with 2–3 primary/official sources per factual claim (`research-fact-ledger`).
- [ ] Runtime assets: shared root `public/assets/` stays gitignored; put any new downloaded/baked asset in root `public/assets/<namespace>/...` (never a project folder), add it to root `assets-manifest.json` (restored with `python scripts/fetch_assets.py`), verify with `--verify-only` (warns about unlisted files), and record provenance/licences in the film ledger (never commit assets, staging kits, bake caches, transfer zips).
- [ ] Script written, linted (`scripts/linter.py`), read aloud; first/last loop lines written together.

## 1. Global kit, voice and music selection pack

- [ ] Lock the visual kit (palette, type, captions, `cs.`/amber motif, one visual wink) and the 5–12 s scene blocks; list them in `review/review-log.csv` and `review/status.md`.
- [ ] Narrator: one consistent **human** narrator, written consent/licence recorded, no synthetic or placeholder voice in final.
- [ ] **Music selection pack** (`docs/20`): 3–5 licensed candidates, exact source sections/timestamps, level-matched 25–35 s demos, `PLAYLIST.md`, candidate licence ledger and recommendation note in `audio/music-candidates/`.
- [ ] **Owner music listening gate:** owner listens to all demos and records the choice in `audio/music-candidates/OWNER-CHOICE.md` (no `OPEN`/placeholder left) before the cue is locked into final stems.

## 2. Visual craft modules (default for new Three.js/Remotion films)

- [ ] Copy the needed modules from `templates/threejs/` with `frameClock.ts` into the project (see `templates/threejs/README.md` and `craft-integration.example.tsx`):
  - [ ] `feel.ts` — director-chosen impact feel (hitstop, decaying shake, warm two-frame gain, telegraph, asymmetric element timing); no idle bobbing on locked shots.
  - [ ] `motionPost.ts` — speed-only aberration that is exactly zero at settle and leaves the centre clean; high-threshold bloom pairs; 2×2 deterministic grain before HUD; vignette/grade/selection; no TAA/reprojection/SSR/SSGI.
  - [ ] `weather.ts` — only when the scene needs atmosphere: shared wind signal, three-depth rain, surface-matched splashes, fog before far plane, reduced-res sky with temporal history off.
  - [ ] `placeDressing.ts` — when building a place: fidelity ladder, measured/seen/guessed evidence tags, advisory suspects report with STALE marker, drop accounting.
- [ ] Record in the brief/project notes which modules were used and why.
- [ ] Determinism check: same frame renders identically at 1 tab and 6 tabs (or record a known renderer limitation if present).

## 3. Scene-by-scene build and review (one scene at a time)

- [ ] Build **one scene only**; do not render the whole film first.
- [ ] Run the craft review on the scene clip:

  ```powershell
  python scripts/craft_review.py --video review/scene-XX-<slug>/scene-XX.mp4 --out review/scene-XX-<slug>/craft-review --brief "<one sentence>" --camera-note "<camera note>" --shots <timeline.json>
  ```

  Deliver with the scene package: `metrics.json`, `report.md`, `packet.png` (≤ 8 tiles, burned frame numbers) and tiles; summarize in `NOTES.md` and mention advisory flags.
- [ ] Any look/feel change to an approved scene gets a **blind matched A/B** (`scripts/craft_review.py --ab-old ... --ab-new ... --out qa/ab --ab-samples 4`); do not open `blind/ab-key.json` until the verdict is recorded.
- [ ] Deliver `review/scene-XX-<slug>/` (clip + 360 px proof + stills + `NOTES.md` + craft review) to the owner; wait for **APPROVED_LOCKED** or **CHANGES_REQUESTED**; only the owner locks. Then unlock the next scene.
- [ ] Optional structured edits: open the local Review-UI (`node review-ui/server.cjs --project . --port 5180`), edit only constrained structured fields in `review/scene-config.json`, save a version, preview, render only changed chunks, refresh QA and keep the audit log.

## 4. Sound craft and audio master (mandatory)

- [ ] Fill `audio/review/cues.json` with every picture-anchored cue and run:

  ```powershell
  python scripts/sound_craft.py --cues audio/review/cues.json --json audio/review/sound_craft.json
  ```

  Check onset timing (0..+1 frame late), take rotation and hit-over-bed (advisory).
- [ ] Fill `sound-licence-ledger.csv` with the chosen music + all ambience/foley; keep the candidate ledger separate; audition every stem + full mix ≥ 7/10 on phone speaker, earbuds and laptop; record owner sign-off in the brief.
- [ ] Final finish calls the audio-master gate automatically (`scripts/finish.py --audio ...`): decoded AAC must land −14 LUFS ±1 and true peak ≤ −1 dBTP; bounded candidate retries. There is no bypass.
- [ ] Save the master report to `audio/review/audio_master.json` (`--json audio/review/audio_master.json` with `scripts/audio_master.py`, or copy the `audioMaster` block from `finish.py --report`).

## 5. Final QA and preflight (only after every scene is APPROVED_LOCKED)

- [ ] Assemble approved scenes only; final mix; `audio_qa.py` / `flash_check.py` / `transition_qa.py` as relevant.
- [ ] Run the full-film craft review and keep the packet:

  ```powershell
  python scripts/craft_review.py --video out/<film>-final.mp4 --out qa/craft-review --brief "<one sentence>" --camera-note "<camera note>" --shots <timeline.json>
  ```

  Required artefacts: `qa/craft-review/metrics.json`, `packet.png`, `report.md`.
- [ ] Loop test ×3 on phone; captions legible at 360 px; no hiss/noise floor; clean metadata; owner final watch/listen.
- [ ] Full preflight (must PASS; WARN items resolved or waived in writing by the owner):

  ```powershell
  python scripts/validate_film.py --brief film-brief.json --ledger sound-licence-ledger.csv --project .
  ```

  This also checks: `qa/craft-review/` metrics + packet + report; `audio/review/audio_master.json`; `audio/review/sound_craft.json`; music pack `OWNER-CHOICE.md` + candidate ledger; every row of `review/review-log.csv` is `APPROVED_LOCKED`; and `review/scene-config.json`.
- [ ] Publish in the chosen window; update `review/status.md`, project notes and append an entry to `docs/07-production-log.md`; check Studio at 72 h.
