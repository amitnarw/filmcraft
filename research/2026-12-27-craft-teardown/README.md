# Craft teardown: outside code-built 3D games, films and studios (2026-12-27)

**Status:** research recorded in Filmcraft; implementation phase 2 started 2026-12-27 with opt-in review/audio/sound tools and clean-room template modules — see [`implementation/README.md`](implementation/README.md). Film 002 visual adoption, threshold calibration and user verdicts remain open.
**Trigger:** find what the newest public, code-built 3D games, code films and agent studios do better than default AI-shaped video output, and separate real craft from hype.
**Scope for Filmcraft:** collect the research and benchmark evidence in the studio handbook first, so Filmcraft's current films, templates, QA scripts and skills can be improved against measured evidence rather than guesswork.

---

## 1. What this dossier is

This is the canonical Filmcraft record of the 2026-12-27 craft research. It was produced while exploring the What-If factory prototype and has been relocated here as research data only. No What-If factory source code is copied into Filmcraft as an implementation. Original source snapshot: `C:\Users\Narwal\Desktop\projects\remotion` at local commit `b9e6e85` on `feat/visual-methods` (unpushed).

The research asks: what can raise the production quality of hand-coded 3D / Remotion films — review method, motion and feel, camera, post, weather and atmosphere, places, sound and audio mastering — and what should be rejected?

### Evidence tags

- `[V]` verified by us at source (repo / file / licence)
- `[S]` self-reported by the maker (X post, README claim)
- `[M]` measured inside the source project's own tests
- `[H]` heuristic / opinion / small sample

Nothing here was frame-watched, played or listened to by us as part of the research pass. All borrowed constants are **starting values**, not hard gates until re-measured on Filmcraft output. The user is the final eye and ear.

---

## 2. Contents

| Path | What it is |
|---|---|
| [`README.md`](README.md) | This index, scope, status and open gates |
| [`01-teardown.md`](01-teardown.md) | Complete source-level teardown: triage tiers A–D, source inventory, licence notes, detailed permissive sources, the 44-rule candidate rulebook, the "we do not" list, open questions |
| [`02-adoption-plan.md`](02-adoption-plan.md) | The P0–P7 adoption thinking and status log, kept as research provenance; it is not a Filmcraft code task list |
| [`03-rulebook.md`](03-rulebook.md) | Condensed Filmcraft-facing synthesis of the candidate rules and starting values, grouped by craft area, with evidence labels and what to test first |
| [`04-benchmark-evidence.md`](04-benchmark-evidence.md) | Summary of the fixed-beat benchmark evidence (baseline vs control vs P4-active candidate), determinism findings, costs, limits and what remains unmeasured |
| [`sources.md`](sources.md) | Source, licence and adoption-decision index (full detail in `01-teardown.md` §2–3) |
| `data/baseline-p0/` | Baseline benchmark run artifacts: `metrics.json`, `report.md`, `provenance.md`, `contact-sheet.png`, stills, spec and draft `run/video.mp4` |
| `data/p7/` | P7 re-run artifacts: `report.md`, candidate/control metrics and stills, contact sheets, packets, blind A/B sheet, determinism JSON, concurrency runs, videos, env probe |
| `source-notes/` | Craft-relevant factory documentation captured at the same snapshot: 24 animation cookbook, 26 cinematic, 27 sound, 11 world reactions, 18 world weather, 06 world engine. Context only; they include earlier unrelated content |
| `provenance/status-craft.md` | Status log from the prototype session, copied as provenance |
| `data/MANIFEST.md` | File count, size and SHA-256 manifest for the copied benchmark data |

**Blind key rule:** `data/p7/blind/ab-key.json` is copied verbatim but **has not been opened or interpreted**. The blind A/B verdict is still pending; the user is judge #1.

---

## 3. Findings at a glance

The full detail is in `01-teardown.md`; the actionable synthesis is in `03-rulebook.md`.

1. **Triage claims, not artifacts.** Most things exist; "one prompt" stories usually hide long agent runs, redo counts and third-party assets. Tier every source A–D and use only permissive code (MIT/MIT-0/Apache/BSD); unlicensed or non-commercial work is ideas-only.
2. **Program checks first, human judgement final.** Review packets of at most 8 images, burned frame numbers, blind randomised A/B against the previous version, no self-grading, declared stage and verdict, stop after three no-progress tries.
3. **Deterministic closed-form craft only.** No TAA, velocity reprojection blur, SSR/SSGI or history-dependent realtime tricks. Seeded, pure frame functions; repeat and concurrency hashes for gates.
4. **Motion and feel have concrete grammar.** Short hitstops, decaying shake, warm two-frame gain (never white-out), asymmetric entrances/exits, word stagger, transitions 8–15 frames at 30 fps, camera exponential arrival and look-ahead, aberration only on low-pass/bloom with the centre clean, grain before HUD.
5. **Atmosphere must be anchored and shared.** One gust signal drives rain, sway, cloud, wetness; effects sit at their own depth and clock; reduced-resolution ray-marched film tier only as opt-in with deterministic noise; fog ends before far culling.
6. **Places earn fidelity in layers.** Massing, dressed, decorated, hero, lived-in streets; evidence tags measured/seen/guessed; advisory suspects report that never fails a build; matched cameras for blind comparisons.
7. **Sound is production, not polish.** Cue times come from the same clock as picture; hits land 0..+1 frame late; rotate repeated takes; hits 3–6 dB over the bed; master target −14 LUFS ±1 / true peak ≤ −1 dBTP; measure, never play during QA.
8. **The audio master gate is fixable.** Baseline measured −0.11 dBTP (FAIL) because lossy AAC trimming moved the peak; a bounded temp-candidate encode loop passed at −2.47 dBTP with no lossy trim.
9. **The benchmark shows visible picture deltas and an unresolved determinism blocker.** P4-active candidate flipped the hook to lit/moving/readable and passed the loudness/peak gate, but 1-vs-6-tab renders differed on 224/805 frames and even baseline vs off-control differed on 380/805 frames due to pre-existing Chrome card-HUD raster capture nondeterminism (`source-notes` context; original status `status/fixes.md` item 5 in the prototype repo).

---

## 4. Open gates and limits (not hidden)

- **User blind/audio verdict pending.** Look at `data/p7/blind/ab-sheet.png`, choose a side, then reveal `data/p7/blind/ab-key.json`; listen to the candidate video. The user is judge #1.
- **P7 not signed.** Keep/revert decisions for P4 and sound craft are still pending human verdict.
- **Determinism gate fails** for the reasons above. Off-path byte-identity is not certified on this beat.
- **P3 feel not exercised:** the fixture had no `scene.feel`; its effect is untested in the benchmark.
- **P5 weather not exercised:** the fixture had no weather; the raymarch dome is opt-in and not render-verified.
- **P6 places not exercised:** the fixture used a street block only; no stills/blind place review yet.
- **Audio onsets vacuous (0/0 checks):** the fixture had no `at` offsets or cut whooshes; P2 rotation and hit-over-bed cannot be isolated from seed shift.
- **P2 sound picks/master not listened to:** measured only; human ear still required.
- **P4 rule attribution not decomposed:** camera/caption/transition/look changed together; CA fringe and pure helper paths were not individually measured.
- **Implementation in Filmcraft is opt-in and in progress (started 2026-12-27).** Review/audio/sound scripts and four clean-room template modules are recorded in [`implementation/README.md`](implementation/README.md); existing film projects, dirty docs/skills and the prototype remain untouched. This research record itself did not change any pipeline file.

---

## 5. Next phase (after this record)

Review this dossier, then decide which candidate rules apply to what Filmcraft currently uses (current films, Three.js/Remotion templates, Python QA/finish/audio scripts, skills and docs). Implement one improvement at a time against a before/after check on current Filmcraft work; keep evidence and user gates intact. Do not treat the prototype implementation or these starting constants as already adopted.

### Implementation status (2026-12-27, phase 2 started)

- Tooling: `scripts/craft_review.py`, `scripts/audio_master.py` (+ opt-in `scripts/finish.py --audio-master`), `scripts/sound_craft.py`.
- Templates: `templates/threejs/feel.ts`, `motionPost.ts`, `weather.ts`, `placeDressing.ts` (clean-room, opt-in, strict tsc + self-tests).
- Index/usage doc: [`docs/21-craft-rules.md`](../../docs/21-craft-rules.md); module notes: [`templates/threejs/README-craft-modules.md`](../../templates/threejs/README-craft-modules.md).
- Film 002 read-only before/after evidence and all open gates: [`implementation/README.md`](implementation/README.md). Visual template adoption into film projects, threshold calibration and user verdicts are not done.
