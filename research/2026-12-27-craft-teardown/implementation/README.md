# Craft teardown - Filmcraft implementation evidence (2026-12-27)

**Scope:** Filmcraft-native, clean-room implementation of the research dossier (no What-If factory source copied). As of 2026-12-27 the tools are integrated into the **default new-standard film workflow** (docs, skills, templates, `scripts/new_film.py` scaffold, `scripts/validate_film004.py --project`, and `scripts/finish.py` audio master default with `--no-audio-master`/`--legacy-audio` legacy escape); existing external film projects, including the Film 002 Remotion project, were never edited. Visual modules remain optional per scene by director choice. Measurements are automated program checks only; no audio was played, and the P7 blind key from the research dossier was not opened.

## 1. Implemented in Filmcraft

| File | Role | Verification |
|---|---|---|
| `scripts/craft_review.py` | Review metrics, 8-image packet, blind A/B, optional audio-onset matching | Film 002 preview analysis + packet + report; synthetic onset test 3/3 matched; blind A/B tool test in temp |
| `scripts/audio_master.py` | Bounded -14 LUFS +/-1 / true-peak <= -1 dBTP candidate loop | Synthetic clip PASS in 1 attempt; Film 002 preview copy PASS in 1 attempt; `py_compile` clean |
| `scripts/finish.py` (modified; audio master now default on `--audio`) | Audio master gate default; `--no-audio-master`/`--legacy-audio` legacy escape; `--audio-master-attempts`; report JSON includes `audioMaster` | `py_compile` clean; master path delegates to tested `audio_master`; full finish pipe on this machine fails identically with and without the gate on a synthetic clip because the bundled Remotion ffmpeg lacks a working raw-video pipe path (pre-existing, not introduced here) |
| `scripts/sound_craft.py` | Onset 0..+1 frame, take rotation, hit-over-bed gain helpers and CLI | Unit self-test + Film 002 two-cue sheet; rotation/hit-over-bed not measurable from existing Film 002 report fields |
| `templates/threejs/feel.ts` | Hitstop, shake, warm two-frame flash, telegraph, entrance/exit/hold/stagger | strict `tsc --noEmit` exit 0 + node self-test passed |
| `templates/threejs/motionPost.ts` | Velocity aberration (centre clean), bloom, grain, vignette, grade, selection | same |
| `templates/threejs/weather.ts` | Shared wind, three-depth rain, splash kinds, fog, reduced-res atmosphere | same |
| `templates/threejs/placeDressing.ts` | Fidelity ladder, evidence tags, advisory suspects/STALE, camera tolerance, LOD/drop accounting | same |
| `docs/21-craft-rules.md` | Filmcraft-facing usage/rules/starting-values index | updated to default new-film workflow |
| `templates/threejs/README.md` + `craft-integration.example.tsx` | Module API, usage and reference Remotion wiring (merged from `README-craft-modules.md`, now a pointer) | documented; example type-checked with the module self-tests |
| `scripts/new_film.py` | Standard project scaffold (draft brief, ledgers, review/music/QA folders, OPEN OWNER-CHOICE, checklist) | dry-run + scaffold test |
| `scripts/validate_film004.py --project` | Preflight project-artefact checks (craft review, audio master, sound craft, music pack, scene log) + `--legacy` escape | fixture test: missing artefacts FAIL; valid fixture PASS/WARN |
| Docs/skills/templates | `docs/18`/`19`/`20`/`21`, `README.md`, 5 skills, `templates/film004-shortform`, `templates/scene-review`, `templates/music-review` | updated to default new-film standard |

## 2. Film 002 preview - read-only before/after

Source (untouched): `C:\Users\Narwal\Desktop\projects\remotion\airplane-window-002\out\airplane-window-002-preview-1080x1920.mp4` (1080x1920, 30 fps, 1590 frames, 53.00 s, voice-less picture-lock preview). Shots read from the project's `timeline.json` stages.

### 2.1 Craft review (before)

Files: `film002-before/review/` (`metrics.json`, `series.json`, `report.md`, `packet.png` 8 tiles, `tiles/*.jpg`).

- Hook (f0 vs f2, 320 px analysis width): lit **true**, moving **true**, readable **true**; luma 0.431, flat-colour 0.054, colourfulness 72.8, motion 0.0084. No hook flags.
- Loop seam: first-vs-last mean luma diff 0.00699; film median frame motion 0.01109, p95 0.02944; seam inside normal motion range (advisory true).
- Brightness outliers: **0 / 1590 dips**; **3 flashes** at f326 (10.87 s, +0.081), f1558 (51.93 s, +0.147), f1559 (51.97 s, +0.084). Advisory only; eye check decides whether these are planned accents.
- Per-shot metrics (0 advisory flags):

| Shot | Window | Frames | Luma | Flat | Colour | Motion |
|---|---|---:|---:|---:|---:|---:|
| Window oddity / hook | 0.00-11.00 s | 330 | 0.425 | 0.048 | 84.2 | 0.0123 |
| Three panes cutaway | 11.00-18.10 s | 213 | 0.125 | 0.122 | 44.3 | 0.0194 |
| Imagine no hole / sealed-gap load problem | 18.10-39.90 s | 654 | 0.219 | 0.075 | 40.5 | 0.0125 |
| Breather-hole reveal / load transfer | 39.90-46.67 s | 203 | 0.354 | 0.055 | 43.5 | 0.0111 |
| Middle pane idle / outer fails / loop home | 46.67-53.00 s | 190 | 0.311 | 0.067 | 51.2 | 0.0165 |

### 2.2 Audio master gate (before -> after)

Files: `film002-before/audio/audio_qa.json`, `film002-after/audio/audio_master.json`, `film002-after/audio/audio_qa_after_master.json` (the mastered copy was written to a temp folder; the 115 MB video is not committed).

- Before (`audio_qa --house-14`): **-21.94 LUFS FAIL**, true peak -7.57 dBTP PASS, LRA 5.70 LU WARN; content gates on the voice-less preview: bed floor -35.2 dBFS (-8.7 dB rel speech) FAIL, tail last 150 ms -44.8 dBFS FAIL, tail length 0.30 s FAIL, head +3.6 dB WARN. Overall FAIL.
- Master run: `audio_master.py --video <preview> --out <temp copy>` -> before -21.94 LUFS / -7.57 dBTP, attempt 1/8 at WAV ceiling -1.50 dBTP produced AAC **-14.05 LUFS / -1.48 dBTP**; gate PASS; one attempt; copy hashed/kept out of repo.
- After (`audio_qa --house-14` on mastered copy): integrated loudness **-14.05 LUFS PASS**, true peak **-1.48 dBTP PASS**; LRA 3.90 LU FAIL (was 5.70 WARN), head/bed/tail content gates still FAIL on this voice-less preview. This is expected: the master gate controls loudness and true peak only; the remaining `audio_qa` gates belong to the mix/voice/tail content. Nothing was listened to; owner ear gate remains open.

### 2.3 Sound craft (explicit Film 002 cue pairs)

Files: `film002-before/soundcraft/film002-cues.json`, `review.json`.

Pairs taken from `timeline.json` keyBeats and `airplane-window-002/audio/report.json` foley cues:

- outer-fail release: picture 50.38 s, audio 50.40 s -> **+1.00 frame** (OK, 0..+1 window).
- backup-takeover thump: picture 50.72 s, audio 50.74 s -> **+0.20 frame** (OK).
- Result: 2 onset checks, 0 flagged; overall PASS (advisory).
- Not measured on Film 002: take rotation (report foley entries do not record which take index was used for repeated sources) and hit-over-bed (no per-cue bed RMS recorded). Both helpers passed synthetic self-tests (rotation 0,1,2 cycling; hit gain 0 in band / +8.5 dB for a -30 dB hit over -26 dB bed).

## 3. Synthetic tool verification

- Onset matching: 4 s generated clip + 48 kHz WAV with pulses at 0.5/1.5/2.5 s; `craft_review.py --audio ... --picture-cues ...` detected **3** onsets, matched **3/3** cues at +0.45 frame (window end estimate), all OK.
- Blind A/B: preview (old) vs mastered-audio copy (new) in temp, `--ab-old/--ab-new --ab-samples 2 --ab-seed 12345` -> 2 rows / 4 images, sheet `blind/ab-sheet.png`, mapping only in `blind/ab-key.json`, stdout printed no side mapping; `ab-metrics.json` side-labelled only. Tool check, not a picture verdict.
- `audio_master` synthetic clip: before -1.55 LUFS / +0.02 dBTP -> after -14.06 LUFS / -11.33 dBTP PASS in 1 attempt, fallback not needed.
- `sound_craft.py` and `audio_master.py` pure helper assertions all passed.

## 4. Template module verification

Command used (local toolchain from `projects/remotion/node_modules`, no installs):

`tsc --noEmit --strict --target ES2020 --module commonjs --moduleResolution node templates/threejs/frameClock.ts templates/threejs/feel.ts templates/threejs/motionPost.ts templates/threejs/weather.ts templates/threejs/placeDressing.ts` -> exit 0.

Emitted CommonJS to a temp folder and ran a Node `assert` suite covering every exported helper; result: **ALL TEMPLATE SELF-TESTS PASSED**. Checks include pure-function repeatability, warm flash cap <= 1.68 and screen <= 0.05, shake pixel snap/decay/window zero, element phases (entrance/held/exiting/gone with >=1 s hold), telegraph glint/tremble, aberration exact 0 at settle epsilon and 0 in clean centre, bloom pairs, grain block/determinism and <= 1.5% amplitude, vignette/grade/selection semantics, wind bounds/deterministic drops, layer speed+length ordering near>mid>far, splash kinds, splash budget, fog before far plane, sky size clamp .3-.75 even, atmosphere temporal history false, reflection/mote zero without light, moon transmittance, ladder order/layers, evidence gaps, suspects advisory (`failsBuild: false`, stale marker on changed inputs, deterministic hash), camera tolerances, blind row cap 4, compile budget 240 ms for 3 programs, LOD levels, drop report silent detection, route boundary crossing.

## 5. Open gates / not done

- Visual template modules are not wired into Film 002 or any current film project; no visual render/A-B of the new modules yet (project files belong to another active session and were deliberately not touched).
- Starting constants are not calibrated on labelled Filmcraft stills/films; flags remain advisory.
- No audio listened to by the agent; owner listening/eye verdicts are still final. P7 blind/audio verdict from the research dossier is still pending; `data/p7/blind/ab-key.json` remains unopened/uninterpreted.
- External film projects (including Film 002's Remotion project) remain untouched; the review-UI Phase 1 edit controls remain a separate proposal awaiting owner go-ahead.
- Integration verification (27 Dec 2026): Python `py_compile` on changed/new scripts, `finish.py --help` shows the audio master default + legacy flags, `new_film.py --dry-run` and a temp scaffold, `validate_film004.py` template control (69 PASS / 1 WARN / 0 FAIL) + temp-project fixture (90 PASS / 0 FAIL when complete; missing/OPEN/bad-master artefacts FAIL as expected), strict `tsc --noEmit` on the templates including `craft-integration.example.tsx` (against local `projects/remotion/node_modules` types: `--jsx react-jsx --esModuleInterop --baseUrl projects/remotion/node_modules --typeRoots projects/remotion/node_modules/@types --skipLibCheck`).
- Determinism (1-vs-6 tab) blocker from the research benchmark remains unresolved; the new TS modules are pure functions but the Chrome card-HUD capture issue is in the prototype, not addressed here.
- Full `finish.py` pipe path could not be validated here because the bundled Remotion ffmpeg pipe fails on a synthetic clip identically with and without `--audio-master`; the standalone `audio_master.py` path is tested end-to-end.
