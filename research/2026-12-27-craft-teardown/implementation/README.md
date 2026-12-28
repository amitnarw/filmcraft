# Craft teardown - Filmcraft implementation evidence (2026-12-27)

**Scope:** Filmcraft-native, clean-room implementation of the research dossier (no external factory source copied). The tools are integrated into the **default new-standard film workflow**: docs, skills, templates, `scripts/new_film.py` scaffold, `scripts/validate_film.py --project`, `scripts/finish.py` mandatory audio master gate on `--audio`, and Review-UI Phase 1 (`docs/22-review-ui-phase1.md`). Visual modules remain optional per scene by director choice. Measurements below are automated program checks only; no audio was listened to here, and no blind A/B key was opened. Owner eye/ear verdicts remain final.

## 1. Implemented in Filmcraft

| File | Role | Verification |
|---|---|---|
| `scripts/craft_review.py` | Review metrics, 8-image packet, blind matched A/B, optional audio-onset matching | Program checks on fixture clips; synthetic onset test matched; blind A/B tool test in temp |
| `scripts/audio_master.py` | Bounded −14 LUFS ±1 / true-peak ≤ −1 dBTP candidate loop | Synthetic clip PASS in 1 attempt; `py_compile` clean |
| `scripts/finish.py` | New-standard finishing; mandatory audio master gate whenever `--audio` is supplied (no bypass); `--audio-master-attempts`; report JSON includes `audioMaster` | `py_compile` clean; help/dry checks; master path delegates to tested `audio_master` |
| `scripts/sound_craft.py` | Onset 0..+1 frame, take rotation, hit-over-bed gain helpers and CLI | Unit self-test + cue-sheet fixture; rotation/hit-over-bed helpers self-tested |
| `templates/threejs/feel.ts` | Hitstop, shake, warm two-frame flash, telegraph, entrance/exit/hold/stagger | strict `tsc --noEmit` exit 0 + node self-test |
| `templates/threejs/motionPost.ts` | Velocity aberration (centre clean), bloom, grain, vignette, grade, selection | same |
| `templates/threejs/weather.ts` | Shared wind, three-depth rain, splash kinds, fog, reduced-res atmosphere | same |
| `templates/threejs/placeDressing.ts` | Fidelity ladder, evidence tags, advisory suspects/STALE, camera tolerance, LOD/drop accounting | same |
| `docs/21-craft-rules.md` | Filmcraft-facing usage/rules/starting-values index | current new-film workflow |
| `templates/threejs/README.md` + `craft-integration.example.tsx` | Module API, usage and reference Remotion wiring | documented; example type-checked with the module self-tests |
| `scripts/new_film.py` | Standard project scaffold (draft brief, ledgers, review/music/QA folders, scene config, OPEN OWNER-CHOICE, checklist) | dry-run + scaffold test |
| `scripts/validate_film.py --project` | Preflight project-artefact checks (preflight paths, craft review, audio master, sound craft, music pack with recorded owner choice, scene approval log, Review-UI config) | template control + temp-project fixture: missing/OPEN/bad-master artefacts FAIL, complete fixture PASS/WARN |
| Review-UI Phase 1 (`review-ui/`, `docs/22-review-ui-phase1.md`) | Local structured scene editor, versions/revert, changed-chunk render cache, QA refresh, audit JSONL | `node review-ui/smoke-test.cjs` 14 checks PASS |
| Docs/skills/templates | `docs/18`/`19`/`20`/`21`/`22`, `README.md`, skills, `templates/new-film`, `templates/scene-review`, `templates/music-review`, `templates/review-ui`, `templates/threejs` | current new-film standard |

## 2. Tool verification (synthetic and fixture checks)

- Onset matching: 4 s generated clip + 48 kHz WAV with pulses at 0.5/1.5/2.5 s; `craft_review.py --audio ... --picture-cues ...` detected **3** onsets, matched **3/3** cues at +0.45 frame (window end estimate), all OK.
- Blind A/B: two temp clips, `--ab-old/--ab-new --ab-samples 2 --ab-seed 12345` → 2 rows / 4 images, sheet `blind/ab-sheet.png`, mapping only in `blind/ab-key.json`, stdout printed no side mapping; `ab-metrics.json` side-labelled only. Tool check, not a picture verdict.
- `audio_master` synthetic clip: before −1.55 LUFS / +0.02 dBTP → after −14.06 LUFS / −11.33 dBTP PASS in 1 attempt, fallback not needed.
- `sound_craft.py` and `audio_master.py` pure helper assertions all passed.
- Template modules: strict `tsc --noEmit` on `frameClock.ts`, `feel.ts`, `motionPost.ts`, `weather.ts`, `placeDressing.ts` → exit 0; emitted CommonJS Node assert suite covering every exported helper → **ALL TEMPLATE SELF-TESTS PASSED** (deterministic outputs, bounds, zero-at-settle aberration, grain determinism, weather ordering/fog/sky clamps, no temporal history, reflection/mote zero without light, evidence/ladder/suspects advisory, camera tolerances, blind row cap 4, LOD/drop accounting, route boundary). Checks also include warm flash cap ≤ 1.68 and screen ≤ 0.05, shake pixel snap/decay, element phases with ≥ 1 s hold, bloom pairs, grain ≤ 1.5% amplitude, wind/layer ordering, splash budget, moon transmittance, compile budget 240 ms for 3 programs, drop report silence detection.
- `craft-integration.example.tsx` type-checked against local `projects/remotion/node_modules` types (`--jsx react-jsx --esModuleInterop --baseUrl ... --typeRoots ... --skipLibCheck`).

## 3. Open gates / not done

- Visual template modules are not pre-wired into a project; directors copy what the subject needs (`feel.ts` + `motionPost.ts` default, `weather.ts` only for atmosphere, `placeDressing.ts` for place builds) alongside `frameClock.ts`.
- Starting constants are advisory and not yet calibrated on a broad set of new-film stills; owner eye/ear verdicts remain final.
- No audio was listened to by the agent; owner listening/eye verdicts and final watch/listen sign-off are required per film.
- Review-UI Phase 1 does not edit raw Three.js/GLSL source or provide free timeline editing; per-project renderer commands are configured by the project (`--render-cmd` or `review/render-config.json`).
- Phase 2 candidates (only if the owner asks): bound renderer templates for new films, richer label/edit checks, owner-decision controls with explicit lock semantics, thumbnail/metadata review.
