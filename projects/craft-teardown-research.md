# Craft teardown research (Filmcraft studio study, 2026-12-27)

**Lane:** studio craft research for improving current Filmcraft films and pipeline, not a film project.
**Status:** research record complete; **integrated as the default new-film workflow on 2026-12-27** (docs, skills, templates, `scripts/new_film.py` scaffold, `scripts/validate_film004.py --project` preflight, default audio-master gate in `scripts/finish.py`, sound-craft and craft-review tooling + clean-room Three.js/Remotion template modules). Film 002 visual adoption in its external project, threshold calibration and user verdicts still open. Evidence: [`research/2026-12-27-craft-teardown/implementation/README.md`](../research/2026-12-27-craft-teardown/implementation/README.md). Usage index: [`docs/21-craft-rules.md`](../docs/21-craft-rules.md).

## Where the research is

- Canonical dossier: [`research/2026-12-27-craft-teardown/README.md`](../research/2026-12-27-craft-teardown/README.md)
- Teardown: [`01-teardown.md`](../research/2026-12-27-craft-teardown/01-teardown.md) - outside agent-built 3D games, code films and studios read at source (2026-12-26/27).
- Adoption thinking: [`02-adoption-plan.md`](../research/2026-12-27-craft-teardown/02-adoption-plan.md) - P0-P7 provenance, kept as research.
- Filmcraft-facing rule synthesis: [`03-rulebook.md`](../research/2026-12-27-craft-teardown/03-rulebook.md)
- Benchmark evidence: [`04-benchmark-evidence.md`](../research/2026-12-27-craft-teardown/04-benchmark-evidence.md)
- Licence/source index: [`sources.md`](../research/2026-12-27-craft-teardown/sources.md)
- Raw benchmark artifacts and sheets: `research/2026-12-27-craft-teardown/data/` (manifest: `data/MANIFEST.md`)
- Supporting snapshot notes: `research/2026-12-27-craft-teardown/source-notes/`
- Provenance status: `research/2026-12-27-craft-teardown/provenance/status-craft.md`

Original source snapshot: `C:\Users\Narwal\Desktop\projects\remotion` at local commit `b9e6e85` on `feat/visual-methods` (unpushed). No What-If factory source code is copied into Filmcraft as implementation.

## What the research says (short)

- Triage sources and use permissive code only; unlicensed/non-commercial is ideas-only.
- Review with program checks first, 8-image packets, randomised blind A/B and external/human verdicts; never self-grade.
- Deterministic closed-form craft only: no TAA, reprojection blur, SSR/SSGI. Starting constants cover feel/hitstop, transitions/captions/camera/post, shared-wind weather/atmosphere, place dressing and evidence/suspect checks, sound timing/rotation/hit-over-bed, and an audio master gate that actually passes true peak.
- The fixed-beat benchmark showed visible picture changes from the motion/caption/camera/post pass and a passing audio master, but determinism/byte-identity failed due to pre-existing Chrome card-HUD raster nondeterminism.

## Fixed-beat benchmark numbers (recorded as evidence, not signed)

- Beat: `money-doubles` offline fixture, 9:16 draft, 26.83 s / 805 frames at 30 fps.
- Baseline: −14.74 LUFS / **−0.11 dBTP FAIL**, hook lit/moving/readable true/false/false, 8/805 dips, 0/6 shots flagged.
- Control-off: −14.05 LUFS / −1.50 dBTP, same picture metrics as baseline.
- Candidate (P4 active + fixed master): **−14.16 LUFS / −2.47 dBTP PASS**, hook true/true/true, luma 0.472→0.490, flat 0.050→0.123, dips 7/805, 0/6 flagged.
- Determinism 1 vs 6 tabs: **224/805 frames differ, maxAbs 76**; baseline vs off-control differs 380/805 frames (maxAbs 81), same known card-HUD issue. Gate fails; not certified byte-identical.
- Not exercised on this beat: P3 feel, P5 weather, P6 places. Audio onsets 0/0 vacuous; nothing listened to.

## Open gates

- User blind A/B verdict on `data/p7/blind/ab-sheet.png` (key `data/p7/blind/ab-key.json` copied verbatim, **not opened/interpreted**).
- User listening verdict on the candidate video.
- Determinism/HUD capture issue unresolved.
- P7 not signed.
- **Default new-film integration (2026-12-27):** `scripts/craft_review.py`, `scripts/audio_master.py`, `scripts/finish.py` (audio master gate default on `--audio`; `--no-audio-master`/`--legacy-audio` legacy escape), `scripts/sound_craft.py`, `scripts/new_film.py`, `scripts/validate_film004.py --project`, `templates/threejs/{feel,motionPost,weather,placeDressing}.ts` + `craft-integration.example.tsx`, `docs/21-craft-rules.md`, `docs/18`/`19`/`20`, `README`, skills `ordinary-mystery-short`/`film-finish`/`director-pass`/`anti-slop-audit`/`music-supervisor`, `templates/film004-shortform/new-film-checklist.md` + `sound-cues.template.json`, `templates/music-review/OWNER-CHOICE.template.md`, updated scene/music templates. Film 002 preview measured read-only (review: hook true/true/true, 0/1590 dips, 3 flashes, seam 0.00699 within p95 0.02944; audio master -21.94 LUFS/-7.57 dBTP -> -14.05/-1.48 PASS in 1 attempt; sound-craft 2 explicit pairs OK). Not done: review-UI Phase 1 edit controls, wiring visual modules into the external Film 002 project, visual A/B render, threshold calibration, owner listening/eye verdict.
- Open gates: visual template adoption/calibration; full `finish.py` pipe check blocked on pre-existing bundled-ffmpeg failure on synthetic clip; P7 key still unopened.
