# Craft teardown research — Filmcraft studio study (2026-12-27)

**Lane:** studio craft research for the Filmcraft pipeline, not a film project.
**Status:** research recorded; the craft standard is integrated as the default new-film workflow. Evidence and source caveats are in [`research/2026-12-27-craft-teardown/`](../research/2026-12-27-craft-teardown/README.md), and current usage is in [`docs/21-craft-rules.md`](../docs/21-craft-rules.md).

## Where the research is

- Canonical dossier: [`research/2026-12-27-craft-teardown/README.md`](../research/2026-12-27-craft-teardown/README.md)
- Teardown: [`01-teardown.md`](../research/2026-12-27-craft-teardown/01-teardown.md)
- Adoption/provenance notes: [`02-adoption-plan.md`](../research/2026-12-27-craft-teardown/02-adoption-plan.md)
- Rulebook: [`03-rulebook.md`](../research/2026-12-27-craft-teardown/03-rulebook.md)
- Benchmark evidence: [`04-benchmark-evidence.md`](../research/2026-12-27-craft-teardown/04-benchmark-evidence.md)
- Licence/source index: [`sources.md`](../research/2026-12-27-craft-teardown/sources.md)
- Raw benchmark artifacts: `research/2026-12-27-craft-teardown/data/` (manifest: `data/MANIFEST.md`)
- Supporting snapshot notes: `research/2026-12-27-craft-teardown/source-notes/`
- Provenance status: `research/2026-12-27-craft-teardown/provenance/status-craft.md`

No external project code was copied into Filmcraft as implementation. The tooling in this repo is clean-room Python/TypeScript based on the research notes and permissive ideas.

## What the research says in short

- Triage sources and use permissive code only; unlicensed or non-commercial code is ideas-only.
- Review with program checks first: 8-image packets, blinded matched A/B, and human verdicts; never self-grade.
- Use deterministic closed-form craft only: no TAA, velocity reprojection blur, SSR or SSGI.
- Starting constants cover feel/hitstop, transitions, captions, camera, post, shared-wind atmosphere, place dressing, sound onset/take/hit checks, and an audio-master gate that actually passes true peak.
- Numeric findings are advisory starting values until calibrated on Filmcraft stills and ears.

## Implemented in Filmcraft

- `scripts/craft_review.py`, `scripts/sound_craft.py`, `scripts/audio_master.py`
- `scripts/finish.py` with the audio-master gate always active when `--audio` is supplied
- `scripts/new_film.py` scaffold and `scripts/validate_film.py --project` preflight
- `templates/threejs/` modules (`feel.ts`, `motionPost.ts`, `weather.ts`, `placeDressing.ts`, `craft-integration.example.tsx`)
- `templates/new-film/`, `templates/scene-review/`, `templates/music-review/`
- Local Review-UI Phase 1 in `review-ui/server.cjs` + `templates/review-ui/` (structured scene config, preview, versioning, changed-chunk cache render, QA refresh, revert and audit log)
- Canonical docs `docs/18`–`21` and updated skills

## Open evidence gates

The research record is kept honest about what was not proven:

- Human blind A/B and listening verdicts on the benchmark artifacts remain pending; the blind key in `data/p7/blind/ab-key.json` is kept unopened.
- The fixed-beat benchmark showed visible picture improvements but did not certify byte identity across concurrency due to a pre-existing Chrome HUD capture issue. Treat determinism checks as required per film.
- Visual template adoption and threshold calibration in each new project are project-side work. The owner's eye and ear remain final.
