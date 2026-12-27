# 31. Craft adoption plan — implement the teardown rules and prove them (2026-12-27)

**Status:** in progress — P0 (docs + benchmark harness) and P1 (QA/Photographer+) are being built (2026-12-27). Rule numbers below refer to §4 of [30-craft-teardown.md](30-craft-teardown.md).

## 0. Goal, success, non-goals

**Goal.** Turn the teardown rules into measurable improvements to our videos: stronger feel (reaction/juice), designed sound, a real review instrument, a restrained film look, better atmosphere/weather, better dressed places.

**Success = a signed benchmark, not a merged feature.** Each phase must pass its own gates, and the final milestone (P7) must show on one fixed beat: no determinism regression, no length/loudness regression, equal-or-better code metrics, and a majority blind preference from 2–3 judges (the user is judge #1). Anything that fails is reverted rule by rule.

**Non-goals:** no game engine / gameplay / physics engine; no realtime history-dependent effects (TAA, velocity reprojection blur, SSR/SSGI) in the Remotion pipeline; no paid model APIs; no image-generation models; no stock footage; no asset/model/sound from a source whose licence is not permissive (HANDOFF §1 + licence policy in 15-producer §5, §13); no new rendering engine; no rewriting the four visual methods.

**Standing constraints (HANDOFF §1):** stylized low-poly 3D only; sound from CC0 libraries (never play audio — measure it; the user listens); cities from our own regional style rules, **no OpenStreetMap** (so WorldKit contributes conventions only); original work only; nothing appears without AI intent (every new device must be chosen by the director, default off ⇒ byte-identical old output); commit locally on the working branch by file name, never `git add -A`; run `npx tsc --noEmit`, `npm test`, `npx eslint src server`, `npm run ui:build`, `node scripts/check-ui-icons.mjs`; other sessions may be editing (current tree has uncommitted edits in `server/index.ts`, `src/generator/generate.ts`, `pipeline/manifest.ts`, `pipeline/producer.ts`, `ui/*`), so work in a separate worktree next to the repo and touch only owned files.

**Evidence caveat.** All borrowed numbers are `[H]` (heuristic) or `[M]` measured inside someone else's project. They are *starting constants*, never hard gates until re-measured on our own stills. Where the source was unlicensed (Sora Drift, Roofline), only the idea is borrowed, never code.

---

## 1. Phase map

| Phase | What | Main files (owned) | Effort | Gate |
|---|---|---|---|---|
| **P0** | Land docs + benchmark harness + baseline | docs/factory/30, 31; new `scripts/craft-bench.ts`; `out/craft-bench/` | 0.5–1 d | Script reproduces baseline JSON on an existing run |
| **P1** | QA / Photographer+ (checks, contact sheet, blind A/B) | `src/generator/qa/{metrics,photographer,vision}.ts`; `scripts/photographer.ts`; new `scripts/review-sheet.ts` | 2 d | Old qa.json unchanged with flags off; new metrics unit-tested; sheet + blind sheet on an existing run |
| **P2** | Sound craft rules (timing, rotation, hit-over-bed) | `src/generator/audio-resolve.ts`; `pipeline/sound.ts`; `score-spec.ts`; tests | 2–3 d | Onset check ≤ +1 frame; whoosh rotation; hit ratio 3–6 dB; master −14 ±1; all tests green |
| **P3** | Reaction feel devices (hitstop, shake, warm flash, slow-mo) | new `src/world/react/feel.ts`; `spec.schema.ts`; `pipeline/director.ts`; `compositions/camera/ShotCamera.tsx`; `compositions/look/*`; `world/react/reaction.ts` | 3–4 d | Deterministic stills at 1 & 6 tabs; at-rest output byte-identical; blind A/B wins |
| **P4** | Motion, camera, post craft pass | `pipeline/transitions.ts`; `caption-style.ts`; `camera/solve.ts`; `compositions/look/*`; `world/warp.ts` consumers | 3–4 d | Default-unchanged fixtures byte-identical where off; A/B sheets reviewed |
| **P5** | Atmosphere / weather "film tier" | new `src/world/atmosphere/*`; `src/world/weather/*`; `compositions/lightning*`; `settings.quality` handling in render | 5–8 d | Repeat renders byte-identical; weather-off fixtures unchanged; cost within 123 s bar; contact sheet vs quality-refs |
| **P6** | Places: dressing ladder, evidence tags, suspects | `src/world/places.ts`; `city.ts`/`cityAnchors.ts`; new `src/world/suspects.ts`/`dressing.ts`; place stills scripts | 3–5 d | Suspects report on a place; blind matched stills; no regression on untouched places (byte-identical) |
| **P7** | Benchmark milestone + sign-off + docs/HANDOFF update | `scripts/craft-bench.ts`; `out/craft-bench/report.md`; docs/factory README/PROGRESS/HANDOFF | 1–2 d | Signed report; keep/revert each rule; user review |

**Order rationale:** P1 gives the instrument to judge everything else; P2 is the cheapest visible quality lift; P3–P4 are shared-spine craft; P5–P6 are the heavier world gaps (dressing/life/atmosphere from the Phase 7 gate). P3/P4/P5/P6 can run in parallel only after P1+P2 land, on separate files, each with its own status file like the earlier five-agent waves.

---

## 2. Phase details

### P0 — Land the research and build the benchmark (no product change)

1. On leaving Plan mode, copy `30-craft-teardown.md` → `docs/factory/30-craft-teardown.md`, `31-craft-adoption-plan.md` → `docs/factory/31-craft-adoption-plan.md`. Add both rows to the doc table in `docs/factory/README.md` (after 29), add a line to `docs/factory/PROGRESS.md` next-steps and a "living update" link in `02-prior-art.md`.
2. Create `scripts/craft-bench.ts` (new, owned): given a run folder (`output/<id>`, or a fixture plan + render), it produces `out/craft-bench/<name>/` with:
   - every shot's mid-still at native 1080-sized and 320 px (hook + one face-size check),
   - a **contact sheet** with labeled frame/time tiles (8-tile packet option + all-frames sheet),
   - `metrics.json`: per-shot luma/crushed/clipped/colour/flat (reuse `qa/metrics.ts`), seam diff (last vs first frame), hook lit/moving/readable, loudness numbers, and **audio onset offsets** (from spec/timeline events vs the soundtrack),
   - a deterministic render hash (frames sampled 1 and 6 tabs where practical).
   Implement image layout with Playwright-core (already a devDependency) rendering an HTML grid (bundled ffmpeg has no `tile` filter) or decode/compose via existing PNG code; keep it dependency-free beyond what exists.
3. Choose the **benchmark beat** at P0: one 10–15 s world-place beat with a counter reaction (candidates: `test-fixtures/pipeline/money-doubles` 9:16, or the vfx-fire fixture — whatever currently renders fastest and exercises world + reaction + captions + sound). Record its current baseline JSON. No code under `src/` changes in P0.

**Gate:** baseline JSON + sheets produced on the current tree; benchmark command documented at the top of the script.

---

### P1 — QA / Photographer+ (rules 1–9)

The current photographer (`src/generator/qa/photographer.ts`) already does exact code checks per shot (exposure by light type, flat-colour share, Hasler-Süsstrunk colour, vision yes/no questions with neutral framing, bullet-time notes). Add the missing review craft without touching its default behaviour.

New pure checks in `src/generator/qa/metrics.ts` (+ tests in `metrics.test.ts`):
- `seamDiff(imgA, imgB)` — mean absolute error first vs last frame; gate when the film is meant to loop (or compare to median consecutive frame diff, not an absolute threshold).
- `hookReadable(img32x)` — hook frame at phone scale: luma/colour/text-region contrast heuristics + "is the picture moving" flag derived from frame 0 vs frame 2 or via spec; report lit/moving/readable as PASS/WARN.
- `heroShare(projected box)` — already `projectedBoxCoverage`; expose a warning when the shot subject's projected width <25% in world-wide shots (heuristic; only a flag).
- `audioOnsetOffsets(spec, soundEvents)` — pure function comparing picture event times vs the resolved sound cue times; flag <0 or >+1 frame (30 fps ⇒ 1/30 s).
- `brightnessDipScan(frames[] | decoded mp4 luma series)` — find single-frame luma excursions (optionally in the script by sampling frames around cuts; pure function on series for tests).
- `regionColourProbe(img, region, targetHex, tolerance)` — median lit colour vs an optional target (only when the spec carries a brand/hero colour — the brand field now exists).

New review tools:
- `scripts/review-sheet.ts` (new; or fold flags into `scripts/photographer.ts`): subcommands — `sheet` (contact sheet with burned frame numbers/timecodes; 8-tile review packet option), `blind` (two runs side by side with randomised sides, labels hidden; reveal key stored separately in `qa/ab-key.json`), `packet` (≤8 images picked evenly across shots). Keep it CLI-light, output under `output/<id>/qa/`.
- Photographer report gains declared fields (additive): `stage: "judged" | "not_judged" | "known_missing"`, `verdict: "accept" | "send_back" | "cant_judge"`, and `notes` stays. `qa.json` consumers must tolerate the new fields.
- Document the protocol for agents in `docs/factory/`/photographer header: 8-image packets; blind A/B vs previous version; never grade own work; stop after 3 no-progress tries; check in motion and paused; program checks first, vision second.

**Gate:** with the new flags off, `scripts/photographer.ts` produces the same `qa.json` shape/values on an existing run; new pure metrics have unit tests on synthetic buffers; `review-sheet` produces sheets on an existing run; `npm test` green.

**Risk:** don't turn heuristics into hard failures before calibration — emit `flags`/`warnings` separately from existing `problems`; label every threshold "starting value".

---

### P2 — Sound craft rules (rules 36–38) — cheapest visible lift

Current state: `audio-resolve.ts` chooses library files deterministically, sets gain from measured loudness (`TARGET_LUFS`: voice −16, dialog −17, sfx −20, stinger −18, ambience −26, music −23), adds a whoosh at each scene cut (not under a flight; not if the score owns the cue), ducks under speech, masters to −14 LUFS; `score-spec.ts` places score cues on the film's own cues; stems verified; `pipeline/sound.ts` is the sound designer. We implement the missing craft on top without breaking the defaults:

1. **Timing:** every cut/beat sound event is resolved to land **0..+1 frame after** its picture event (at 30 fps: 0–33 ms late, never early). Find the event placement path (spec's audio events / transitions) and add a single `soundTimeFor(pictureT, fps)` helper; apply to transition whooshes, stinger/hit cues tied to transitions, and score transition events. Add `checkOnsetOffsets(spec)` (pure) used by tests and the bench.
2. **Rotate takes:** when the same cue repeats (whooshes at each cut, repeated hits), pick from 2–3 matching library takes by a deterministic cycle seeded by cue index (replace "same clip every cut"). Keep a single-take fallback when the library has one match.
3. **Hits over the bed:** for "hit"-kind SFX, set gain so the resolved hit sits **3–6 dB over the current bed level** instead of a fixed LUFS target, clamped to true-peak ≤ −1 dBTP; when no bed exists, fall back to the current target. This needs bed loudness per cue window — compute from the measured library entries + gains (pure arithmetic; no listening).
4. **Designer prompt/docs:** add the rules to the sound designer's knowledge so its choices (bed, hits, varieties) comply; update `docs/factory/27-sound.md` with a new "Craft rules" section (onset, rotation, hit-over-bed, loudness map, listening still a user gate).
5. Tests: new tests in `audio-resolve.test.ts` / `sound.test.ts` for onset offsets, rotation (cycle + determinism), hit-over-bed bounds, fallback when single match; existing fixture resolve snapshots stay green where unchanged (update recorded expectations only where the rule intentionally changes output; state it in the doc).

**Gate:** pure checks pass; the benchmark beat's master stays −14 ±1 LUFS / ≤ −1 dBTP; stems stay within 3 LU; the new offset check passes on the resolved spec; A/B sheet + measured deltas recorded. Not measured by ear — user listening sign-off at P7.

**Risk:** changing default picks changes existing run outputs (sound cache keys) — acceptable only because it is an intentional quality change; keep an env/setting escape (`FACTORY_SOUND_CRAFT=off`) to render the old behaviour byte-identically while comparing.

---

### P3 — Reaction feel devices (rules 10–12) — "juice"

Current state: `world/react/reaction.ts` is a pure closed-form function of `(spec, scene, t)` with counter steps eased over 0.4 s (ease-out cubic), world-event ramps (gravity-off 2 s, water 4 s, lights-out 2.5 s), closed-form bursts; bullet time already warps the local clock (`world/warp.ts`) and `compositions/look` has a grade chain; `pipeline/director.ts` chooses reactions; `compositions/camera/ShotCamera.tsx` poses the solved lens.

Add **one** new optional director device (default off ⇒ byte-identical): `scene.feel` (name TBD by schema review), a list of impact moments tied to existing beats/world events with a style chosen by the director (`hit`, `heavy`, `parry`, `kill` → hitstop/shake/flash/slow-mo strength presets from rule 10). Every effect is a deterministic function of `t` (no state, no integration):

- **Time-hold (hitstop):** reuse the warp idea: local clock freezes or slows for the chosen frames (e.g. 2–4 frames at 30 fps = .07–.13 s), not the whole film; only the world clock — UI/HUD clock can continue (two-clock rule). Must not change output when absent.
- **Shake:** camera-space offset added by the camera solver application: amplitude `A` (px, 7–14 at 1080 reference) scaled to lens/FOV via the existing projected-size math, decaying `exp(−9·Δt)`; deterministic noise from two sines / seeded hash of frame; vertical .6×; skip in locked-still shots unless the director chooses it for that event.
- **Warm flash:** **not a white flash** — a two-frame per-channel gain (.6 then .28) on the scene grade (not HUD), plus optional very low full-screen flash ≤.05; brightness ceiling respected; never mix to white; must not break exposure checks (photographer gets a `notes` entry for impact frames like bullet time).
- **Slow-mo:** reuse the bullet-time/warp factor (0.3–0.35×) for a short kill-style window on a local event.
- **Anticipation (rule 11):** optional micro-cue on the shot before the impact (brief camera push or hold, a brightening accent) — chosen by director, not automatic.

Wire-up order: pure `feel.ts` (function of spec/scene/t) → schema (`spec.schema.ts`, zod optional) → director prompt/list (`pipeline/director.ts`, assembler picks valid impacts only) → camera application (`ShotCamera.tsx` or the pose chain) → look application (`compositions/look/chain.ts` or a new overlay using grade uniforms) → photographer `notes`/light rules for impact frames → tests (`feel.test.ts`, schema, director fixture) → docs (extend `11-world-reactions.md` with a "Feel" section). Nothing appears without director intent (10-intent-audit).

**Gate:** fixture without `feel` renders byte-identical (existing 5 fixture plans / sampled frames); fixture with feel: stills at 1 and 6 tabs identical, at-rest fields identity; contact sheet shows readable impact (no white-out, reaction visible next frames); blind A/B vs baseline wins or is re-tuned. Record measured brightness range stays inside exposure limits.

**Risk:** touching camera+look+spec+director is cross-cutting; do it as one owner session in a worktree with those files named; keep the effect presets constants in one file so they can be tuned from stills without schema churn.

---

### P4 — Motion, camera, look craft pass (rules 12–20, 26–30)

Low-risk, mostly parameter-level changes in shared modules; each rule independently toggle-able/verified, keep defaults where already accepted by the user (notably: **locked shots stay still** — the shimmer decision; do not add idle bobbing to locked shots; the "handheld sway" only applies to director-chosen handheld/energy shots).

1. **Transitions (`pipeline/transitions.ts`):** target 8–15 frames at 30 fps (≈6–12 at 24 fps); keep cut-on-peak-speed for whip/flash; ensure exit half shorter than entrance; transition types have a cause; do not add variety for its own sake (existing types: dip, flash, whip, flight).
2. **Captions/type (`caption-style.ts`, captions):** word stagger 60–120 ms where word-level reveal exists; exits 40–50% shorter than entrances; title holds ≥1 s and lands dead still; do not reintroduce shimmer on landed titles. Check current defaults against these; only change where a defect is visible (review A/B).
3. **Camera solver (`camera/solve.ts`, `compositions/camera/ShotCamera.tsx`):** test `1−exp(−5·dt)`-style arrival feel vs current closed-form interpolation for push/rise moves (closed-form equivalent via velocity-based parameter, no integration needed to stay deterministic); look-ahead bias on travel shots; gaze/torso lead for actors if actor rigs allow (likely out — no rigs; drop if not feasible).
4. **Lens/blur (`compositions/look`, postprocessing):** if DOF/blur exists, use focal/sensor blur radius ≈ height×.013, signed focus distance, subtle idle-free; otherwise skip (no new post pass unless the chain already supports it). Verify bloom threshold/intensity, grain (±1.5% on 2×2 before HUD), vignette, aberration **only on low-pass/bloom**, middle 30% clean. Record measured metrics before/after with `qa/metrics`.
5. **Speed effects:** any blur/chromatic effect scaled by move speed and zero at settle (esp. whip).
6. Tests: pure function tests where math changes; existing look tests; fixture renders sampled for byte-identity where features are off.

**Gate:** only changes with code-metric or blind-A/B evidence land; all existing fixture stills remain within tolerance or improve; document constants in `26-cinematic.md`/`24-animation-cookbook.md` appropriate appendix or new `31` status section.

---

### P5 — Atmosphere / weather "film tier" (rules 21–30, 26 especially)

The Phase 7 gate named dressing, life and reaction as gaps; weather exists (`docs/factory/18-world-weather.md`; `src/world/weather/{weather,weatherLayer,wetGround}.ts`, lightning in `compositions/lightning*`). This phase upgrades the *approach*, not just parameters, modelled on Too Close's film tier (MIT-0, rule 26) and the shared-wind/anchoring grammar (rules 21–25):

1. **Film vs draft tiers for weather/sky:** extend quality handling so `final` renders the film profile and `draft` a reduced one. No temporal feedback in either (Remotion deterministic frame functions); use more samples/steps instead: e.g. storm/sky march steps film 260 / deck 90, draft 60 / 20 (starting values from Too Close film/High), sky internal share .75 film / .5 draft of screen side, noise detail ratio 4 vs 1.5. Measure cost against the 123 s bar on a fixed 15 s stretch.
2. **Ray-marched reduced-res atmosphere (new module, film only):** draw sky + cloud ceiling + storm/volume at part-screen resolution, then a full-res detail card at the volume's own depth with scene-depth occlusion (softness ~16 m) so buildings occlude/fade correctly; a generated **64³ RGBA8 3D noise** built at load in a worker (value 4/8/16 weights .5/.3/.2 + Worley 4/8/16 .6/.28/.12; billow = smooth·.45+worley·.55), seeded; a "bare" cheap mode for draft. No history buffer.
3. **Shared weather grammar:** one gust signal (`sin(t·.31)·.6 + sin(t·.83+1)·.4`-style, two incommensurate sines) feeding rain slant, snow drift, cloud speed, sway, wetness; rain in 3 depths with depth-scaled speed/length, tight pools (≤640 drops/460 beads/180 rings); splashes routed by surface (rings on water/puddle, puffs on roofs, beads only elsewhere); wet ground reflects only lit things; motes only inside light; fog must end before the far cutoff.
4. **Post:** confirm the look chain applies aberration only on low-pass/bloom and keeps middle 30% clean; grain before HUD; bloom threshold/intensity in the rule-28 band. Measure fringe pixels on a lightning still if aberration is present.
5. Evaluate **three-geospatial** (MIT) only as reference for sky palettes; do not adopt the dependency while its API is migrating, unless a spike shows clean integration (record spike result either way).
6. Tests: weather pure-function tests extended; determinism (repeat renders of a weather fixture at 1 and 6 tabs → identical frames); weather-off fixtures byte-identical; stills before/after for one world place in rain/storm/snow; cost measurement.

**Gate:** a weather fixture renders deterministically; film tier within 123 s bar on the fixed stretch; stills/contact sheets show occlusion correct (barn hides funnel; building inside volume fades); A/B vs baseline reviewed; performance table recorded (`06-world-engine.md` or new section).

**Risk:** the big unknown is frame cost and shader compilation (~80 ms per program cold [WorldKit]); start with the bare/draft path, profile, then raise steps; keep everything feature-flagged to the film profile; fallback to existing particle weather if the ray-march misses the bar.

---

### P6 — Places: dressing ladder, evidence, suspects (rules 31–35)

For the world engine's place quality (docs 06-world-engine, 17-code-map-world, status/places.md):

1. **Dressing ladder** per place, layered like WorldKit: massing (already) → decorated buildings (window rhythm/materials/storefronts parametrised per regional style; we already have painted houses/brick) → hero landmarks (already Colosseum/Big Ben/Golden Gate/bell tower) → **lived-in streets** (trees, lane markings, worn pavement, crosswalks, entrances). Each layer = a parameter set on our regional style rules, not hand edits; the director may still pick place/date/time only.
2. **Evidence tags:** every place record carries `measured | seen | guessed` notes for key dimensions/features (our regional rules are designed, so most are "designed"; mark which come from real evidence vs guess); keep gaps visible; corrections go into the rule/record, never the built output.
3. **Suspects report** (new pure module, no hard failures): raycast/floating/burial/clearance/grade/step/join checks with starting thresholds from rule 33; output sorted per place, ranked/explained/set apart, STALE when inputs change; run in the place stills script.
4. **Blind matched review:** vertical-FOV-matched cameras for reference frames (quality-refs), randomised sides; 8-image packets; report counts.
5. Tests for suspect functions on synthetic geometry; stills for one old place (unchanged frames byte-identical when no new dressing) and one upgraded place.

**Gate:** suspects report on Rome/London/San Francisco (or the chosen place); blind stills reviewed; no regression; doc section appended to `06-world-engine.md`; new places proposals (Athens, East Asia) stay proposals.

---

### P7 — Benchmark, verdict, docs

On the fixed P0 beat render: baseline (pre-P1 code) vs candidate (P1–P5 rules on; P6 on a place beat). Produce `out/craft-bench/report.md`:
- code metrics table (exposure/colour/flat per shot, seam, hook readable, onset offsets, loudness/peak, brightness dips, determinism hashes);
- blind A/B contact sheets (2–3 judges; user first; record counts and both-bad/unsure);
- per-rule keep/revert decision;
- cost/time deltas;
- what still needs a human ear (listening) or eye (user verdict on feel).
Then update `docs/factory/PROGRESS.md` (next steps/live), `HANDOFF.md` §2 status rows, and add implementation status to doc 31 (Status as built).

**Gate (definition of done):** report signed; kept rules merged in small commits by filename; failed rules documented/reverted; user review recorded.

---

## 7. Status log

- **2026-12-27 — P0 docs:** landed (30, 31, README rows, 02-prior-art link, status/craft.md).
- **2026-12-27 — P0 bench harness + P1 pure metrics:** `src/generator/qa/review.ts` (+ `review.test.ts`, 8/8 pass) and `scripts/craft-bench.ts` built. Smoke-tested on a synthetic 8 s run (stills, 320 px contact sheet, metrics.json, report.md, frame dip scan, onset check). P1 CLI still to add: `review-sheet` blind A/B/8-tile packet; photographer flags wiring.
- **2026-12-27 — P2 audit (before editing `audio-resolve.ts`):** the resolver already encodes part of the sound rules: `TARGET_LUFS` puts SFX −20 vs music −23 (3 dB) and ambience −26 (6 dB), i.e. hits-over-bed by target; one-shot cues normally carry `at = event.t` (onset 0 frames); cut whooshes are seeded with `${seed}|cut|${i}` so successive cuts already vary by seed, though not guaranteed consecutive-distinct. Remaining P2 edits to do: (a) guarantee rotation among ≥2 matching takes; (b) per-cue bed-relative hit gain when a bed is present; (c) `FACTORY_SOUND_CRAFT=off` escape; (d) tests. Owner files to declare when editing: `src/generator/audio-resolve.ts`.
- **2026-12-27 — P1 remainder landed (`97040ae`):** `scripts/review-sheet.ts` (`sheet`, `packet`, `blind` with randomised sides and key only in separate `ab-key.json`), `review.ts` helpers (`evenlyPick`, `frameTimecode`, `declareShot`) + 3 tests (11/11 pass), photographer protocol documented, opt-in `--declared` / `--review` flags leaving default `qa.json` unchanged. Smoke-tested on the synthetic run.
- **2026-12-27 — P0 baseline recorded (`out/craft-bench/baseline-p0/`, ignored):** benchmark beat = `test-fixtures/pipeline/money-doubles` planned offline at 9:16 draft; actual **26.83 s / 805 frames @30 fps** (fixed fixture replies + 1.15× speed cap cannot reach 15 s). Content: street-block world + 2 counter reactions + lights-out + flash transition + 12 captions + music + 4 SFX; TTS disabled in the render copy (KittenTTS not installed). Baseline metrics: shots 6 flagged 0; hook lit true / **moving false / readable false** (motion 0.0028 < 0.003); **8/805 dip frames**; loudness **−14.74 LUFS / −0.11 dBTP** (peak above the ≤ −1 dBTP gate); onset checks 0/0 (vacuous: no `at` offsets and no cut whooshes in this single-scene fixture). Repeat draft render under a new run id differed in 419/805 frames by ≤1 8-bit level (mean MAE 0.0014) and changed audio seed/loudness; determinism checks must fix the run seed. `craft-bench.ts` determinism hash field still to add at P7.
- **2026-12-27 — P2 done (`f16e4bf`):** onset snap, take rotation, hit-over-bed gain, `FACTORY_SOUND_CRAFT=off`; 18/18 resolver tests, audio suite 79/79; docs 27 updated. No fixture hashes changed.
- **2026-12-27 — P3 landed (`2123ddd`) + end-to-end wiring follow-up:** pure `feel.ts`, schema `scene.feel`, director `assembleFeel`, warp `sceneClock`, camera shake, look warm flash helper; tests pass; wiring in assemble/WhatIfVideo/WorldStage/camera-world/photographer in progress.
- **2026-12-27 — P5 landed (`506b183`):** film/draft tiers with `FACTORY_WEATHER_FILM=off` legacy escape, shared gust, 3-depth film rain, splash/mote planners, deterministic 64³ noise, opt-in raymarch dome (`FACTORY_WEATHER_RAYMARCH`), docs 18 updated. Tests 27/27 weather+atmosphere, 99/99 broader. Open: dome render-verification/cost, planner wiring, weather fixture.
- **2026-12-27 — P6 landed (`70d19d8`):** dressing ladder (pure `placeDressing.ts`, opt-in style), evidence tags on places/styles, pure suspects report + `place-stills.ts`, docs 06/status places. Tests pass; no stills/blind review yet.
- **2026-12-27 — P3 wiring finished (`5201e2b`):** assemble.ts `assembleFeel`, WhatIfVideo flash/anticipation props, WorldStage SolvedLens shake, camera/world feel-aware actor clock, photographer feel notes + flash exposure tolerance; tests 83/83 (104 with look). Docs 11 updated. Still needs render verification.
- **2026-12-27 — audio master fix (`f7e8d85`):** bounded AAC candidate loop, final file replaced only when ≤ −1 dBTP and −14±1 LUFS; lossy AAC trim removed. Temp-copy fixture: −14.74/−0.11 → −14.04 LUFS/−1.74 dBTP (4 encodes, 29 s); new tests 3/3.
- **2026-12-27 — P4 landed behind `FACTORY_CRAFT_P4=on` (default off) (6c15639):** transitions frame-map clamp 8–15f@30/6–12f@24 + asymmetric exit ~1/3 frames; caption word stagger 90ms (60–120), exits 50% shorter; camera closed-form exp arrival for push/pull/crane, follow look-ahead, handheld pitch 0.6×; look craft presets (bloom .88–.93/.42–.62, vignette .32/.28, grain .05×.3=±1.5% via 2×2 cells before HUD, CA centre-30% clean + speed-scaled/zero-at-settle approximation); CAS/DOF skipped and documented. Pure helpers + wiring; tests 63/63 focused, 172/172 related; eslint/tsc clean. Open: off-path byte-identity hash, CA fringe render measurement, 24fps wiring in assemble.
- **2026-12-27 — P7 first candidate run found a real blocker:** `FACTORY_CRAFT_P4=on` in the shell never reached the Remotion page (renderMedia gets `envVariables` only; chunked render passed none), so the candidate ran effectively P4-off. Determinism run-to-run showed pre-existing card-HUD raster differences (captions/stat card windows, up to maxAbs 81) even baseline vs P4-off control, so off-path byte-identity cannot be certified on this beat yet. First candidate still confirmed P2+fixed master: −14.16 LUFS / −2.47 dBTP (PASS). Fixed env plumbing in **`bb7fcab`**: `render/env.ts` allow-lists `FACTORY_CRAFT_P4`/`FACTORY_WEATHER_FILM`/`FACTORY_WEATHER_RAYMARCH` into `envVariables` for renderChunks/renderAudioTrack, adds set env to chunk-plan salt, and `FACTORY_RENDER_CONCURRENCY=1|6` override (also keyed); 14/14 env+render tests pass. P7 agent re-running candidate with P4 active + blind A/B + 1-vs-6-tab determinism check + updating `out/craft-bench/p7/report.md`, `PROGRESS.md`, `HANDOFF.md`.
- **2026-12-27 — P7 candidate re-run (P4-active, no sign-off):** `out/craft-bench/p7/report.md` updated. Baseline-p0 / control-off / candidate-p7: candidate **−14.16 LUFS / −2.47 dBTP PASS** (baseline −14.74 / −0.11 FAIL; control −14.05 / −1.50), 6 shots 0 flagged, hook lit/moving/readable **true/true/true** vs baseline true/false/false (motion 0.0028→0.00317 crosses 0.003), hook luma 0.472→0.490, flat 0.050→0.123, all 6 shots luma/flat/colour shifted materially, seam 0.389→0.401, dips 8→7, output 6.5 vs 4.9 MB. P4 is visibly active; P4 attribution among camera/caption/transition/look not decomposed. Determinism gate **fails**: 1-vs-6 tabs differ on 224/805 frames (maxAbs 76, different hashes; late b3/b4 card/caption ranges 580–804) and off-path repeats differ (baseline vs control 380/805 maxAbs 81) due to the pre-existing Chrome card-HUD raster capture issue (`status/fixes.md` item 5); off-path byte-identity uncertified on this beat. Timings: control 65.6 s, c1 115.8 s, c6 78.5 s (~1.5× faster), auto sample 152.4 s. Blind sheet/key ready at `out/craft-bench/p7/blind/ab-sheet.png` + separate `ab-key.json` (key not interpreted); **user verdict pending — user is judge #1**. `PROGRESS.md` + `HANDOFF.md` craft row updated; P7 not signed. Remaining gaps: P3 feel absent, P5 weather absent, P6 places absent from fixture, audio onsets 0/0 vacuous, listening + eye verdict with user.
- **Standing checks:** `npm run ui:build` passes; repo-wide `tsc --noEmit` and eslint on our files clean (pre-existing: `power-bill-v4/` tsc noise, `src/methods/animation/scene/space.ts:1184` prefer-const); `node scripts/check-ui-icons.mjs` pre-existing failure (13 em-dash/en-dash glyphs in unrelated `ui/src` files).

---

## 3. Cross-cutting gates (every phase)

- `npx tsc --noEmit`; `npm test` (currently ~760+ tests); `npx eslint src server`; `npm run ui:build`; `node scripts/check-ui-icons.mjs` (HANDOFF §1).
- **Byte-identical when off:** any new device/flag defaults off and previously accepted fixtures render identical frames (sample or full-frame hashes as the phase says; use 1 tab and 6 tabs where determinism is in question).
- **Pure first:** all math in pure functions of `(spec, scene, t)` with unit tests; no `Math.random`, no wall clock, no `useFrame`, no integration kept between renders.
- **Intent audit:** new visual/audio choices are director-chosen in the spec; defaults reproduce today's look.
- **Docs with the code:** every phase updates its factory doc section (30/31/27/11/18/06 as applicable) and its status file; commit by file name.
- **Measure, then tune:** all borrowed numbers stay in a constants block labelled "starting value [source]" and are calibrated from our stills before becoming checks.

---

## 4. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Nondeterminism from borrowed realtime tricks (history, TAA, random) | Never port history-dependent effects; film mode = more steps, not feedback; repeated-render and 1-vs-6-tab hashes in every relevant gate |
| Cross-file coupling (P3 touches schema, director, camera, look) | One owner session/worktree with the file list declared up front; presets in one constants module; feature flag |
| Render cost (P5 ray-march, P4 post) | Profile early on the fixed 15 s stretch; draft profile remains cheap; keep existing particle weather as fallback; 123 s bar |
| Heuristic thresholds mis-calibrated | Separate `flags` from `problems`; label starting values; calibrate on labelled stills; never hard-fail before calibration |
| Sound changes break caches/comparison | `FACTORY_SOUND_CRAFT=off` reproduces old picks; stems and loudness checks; user listening at P7 |
| Scope creep into the four methods / game building | Non-goals list; touch shared spine only; game lessons are ideas, not a game engine |
| Licence contamination | Only MIT/MIT-0/BSD/Apache code with attribution; no code from unlicensed/non-commercial repos; no AGPL/GPL integration; no OSM data |
| Other sessions editing the same tree | Separate worktree next to the repo; declared file ownership; commit by filename; never revert others' edits |

---

## 5. First actions after switching out of Plan mode

1. Copy the two plan docs into `docs/factory/30-craft-teardown.md` and `31-craft-adoption-plan.md`; update `docs/factory/README.md`, `02-prior-art.md` link, `PROGRESS.md` next-step line; commit docs.
2. Create a clean worktree for the craft work (e.g. `wt-craft`) with junctions per HANDOFF; verify baseline checks pass there.
3. Build P0 (`scripts/craft-bench.ts`) and record baseline JSON + sheets on the chosen benchmark beat.
4. Assign P1 and P2 (non-overlapping files) — P2 sound can start immediately without P1's harness, P1's metrics serve all later phases. Decide whether one agent does P1→P2 sequentially or two parallel sessions with status files.
5. After P1+P2 pass their gates run the **interim blind A/B** (M1) before committing effort to P3–P5 — this is the go/no-go on the whole programme.

## 6. Decisions for the user

- Priority lane: the original **factory (method A)** is the default target of P1–P6 (shared spine benefits B–D where noted). Confirm this vs prioritising one of the four visual methods.
- Is a mid-programme M1 blind review (after P1+P2) wanted, or should P3–P5 be built before the first A/B?
- Attribution: MIT/papercraft & MengTo rules: is a short credits block in the doc enough, or should MIT notices also live as headers in any file that ports their code? (Plan assumes: doc credits + notices in ported files.)
- Confirm the "Make visuals look better" look-pass instruction (process rule 41) is allowed as an optional look-pass step in the director/gate workflow.
