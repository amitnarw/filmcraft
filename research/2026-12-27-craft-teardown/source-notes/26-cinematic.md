# Method D — `cinematic` (hand-drawn ink, cel, painted plates)

**Status:** available — the deep stage passed the gate below (2026-11-22).
**Source:** `C:\Users\Narwal\Downloads\cinematic\cinematic`, ported with the user's written
permission (2026-11-21). Provenance: `src/methods/cinematic/NOTICE.md`.

## What it is

A 2D canvas kit in the style of classic Japanese feature animation: tapered ink
lines, cel shading, painted watercolour/gouache backgrounds. Every frame is a
pure function of `t` — `window.renderAt(t)` draws onto a 1920×1080 art-space
canvas, and `frame.ts` cover-crops that art to any output size (9:16, 16:9,
1:1, 4:5, 4K still) without letterboxing.

The kit is plain JavaScript (vendored under `src/methods/cinematic/vendor/`),
concatenated by `build.ts` into one self-contained `film.html`. The renderer
(`renderer.ts`) serves it over localhost, drives installed Chrome with
Playwright, captures the canvas per frame, and pipes MJPEG into ffmpeg for a
silent H.264 MP4. The shared audio spine muxes and masters sound later.

## Files

| File | Role |
|---|---|
| `NOTICE.md` | Source, permission, what was vendored, what was changed |
| `index.ts` | `MethodImpl` — resolves the spec to cinematic data and calls `renderCinematic` |
| `renderer.ts` | Chrome → PNG → ffmpeg chain; `renderCinematic`, `stillsCinematic`, `probeCanvas` |
| `build.ts` | Concatenates vendor + stage JS into `film.html`, injects `window.VIDEO/BEATS/SHOTS/FRAME` |
| `frame.ts` | Cover-crop math: `frameFor(W, H, focus)`, `safeBoxVisible`, `artToScreen` |
| `spec.ts` | `CinematicBlockSchema` (scene, shots, focus, action, transition) — pure zod |
| `data.ts` | Bridge from ShotSpec to stage — validates each direction candidate and falls back in order (explicit block → deep data film → story beats → coast demo) |
| `demo.ts` | Demo spec builder (coast stage) |
| `scene/20_coast.js` | Stage "coast" — the v1 demo (straw hat on a fence post) |
| `scene/beat-shots.ts` | Times the reviewed coast shots from a planned story's beats (`beatShotList`, `beatBlock`) |
| `still-time.ts` | The editor's preview time for a cinematic film (a stop's mid-hold) — dispatched by `src/methods/still-preview.ts` |
| `scene/deep-shots.ts` | Shot list builder for stage "deep" — six real depths, contiguous shots |
| `scene/21_deep.js` | Stage "deep" — painted descent through 40 m → Challenger Deep |
| `caption-overlay.ts` | Canvas-drawn captions (cinematic grabs canvas only, no DOM layer) |
| `vendor/*.js` | The permitted ink/cel/paint kit (7 files, minimal edits only) |
| `frame.test.ts` | Unit tests for the cover-crop math |
| `data.test.ts` | Direction order, beat timing, warnings and fallback tests |
| `scene/deep-shots.test.ts` | Shot list tests: coverage, stop seconds, safe-box focus |

## Direction: which stage draws a spec

`cinematicDataFor()` tries four sources in order and uses the first one that
parses **and** covers the film's exact duration:

1. an explicit `CinematicBlock` passed by a caller;
2. `spec.data.kind === "depth"` → `scene/deep-shots.ts` (the painted descent);
3. a planned story with timed beats → `scene/beat-shots.ts`;
4. the reviewed coast demo.

A candidate that fails the schema or leaves a gap is **not** fatal. It is
recorded in `data.warnings` (the method logs each one) and the next source is
tried, so a malformed block can never crash or blank a render.

A story is drawn by the **coast** stage — the only story art method D has — but
its pacing comes from the beats: the beat list is split into three contiguous
groups and each group's first beat starts its shot. The hook and tail are
absorbed by the first and last shots. The middle shot's `action` follows the
pace of the beats it covers. Untimed beats, fewer than two usable cuts, or a
split that would collapse a shot all fall back to the reviewed 35/35/30 rhythm.

**Honest limit:** a story plot is not painted. A film about a tide still shows
the hat. The stage registers only its three shot names, and `shot()` ignores
unknown names (those frames render black), so one invented shot per beat cannot
work without a new stage. A story-specific stage is future work; the beat timing
is real today.

## The any-size framing contract

The kit draws in 1920×1080 art space. `frameFor(outW, outH, focus)` returns:

```
scale = max(outW / 1920, outH / 1080)   // cover, never letterbox
vw    = outW / scale                    // art units visible across
vh    = outH / scale                    // art units visible down
x0    = clamp(focusX − vw/2, 0, 1920 − vw)
y0    = clamp(focusY − vh/2, 0, 1080 − vh)
```

- 1920×1080 → window 1920×1080, no crop.
- 1080×1920 → window 607.5×1080 (a vertical slice). Every shot needs a focus point.
- 1080×1080 → window 1080×1080.
- 1080×1350 → window 810×1080.
- 3840×2160 (still only) → same window as 1080p at 2× density.

**Safe box:** x 660–1260, y 120–960. Every shot's subject stays inside it so a
9:16 crop still holds. `safeBoxVisible(frame)` proves it.

## Page / render contract

- `window.renderAt(t)` draws frame at time `t` (seconds) onto canvas `#c`.
- `window.__ready` is true once the page can render.
- `?render=1` skips the interactive player and goes straight to render mode.
- The renderer calls `renderAt(f / fps)` per frame, reads the canvas, pipes to ffmpeg.
- Stills mode captures PNGs at requested times and probes each for size, no
  letterbox bars, and non-flat content.

## Audio

Silent video only. The shared audio spine (`src/generator/render/soundtrack.ts`,
`audio-master.ts`) muxes the mastered track onto the silent MP4. The kit's own
Python audio synth (`template/audio/`) is **not** used.

## Caption overlay

`src/shared/captions/overlay.ts` is shared with method B (DOM layer above the
canvas). Method D's renderer grabs the canvas only, so captions are painted on
the canvas via `caption-overlay.ts`: the same `CaptionLook`, font, size, colour,
outline, position and keyword highlighting, computed at build time from the
output size and injected as `window.overlay(g, t)` in `film.html`. Caption fonts
are copied from `public/fonts` beside `film.html`.

## Gating

The gate method D met on 2026-11-22 (a new stage has to pass it too):

- Stills at 1920×1080, 1080×1920, 1080×1080, 1080×1350, 3840×2160 — correct
  pixel size, no letterbox bars, `probePasses` green.
- A 3–5 s clip at 1080×1920 and 1920×1080 — correct fps and frame count.
- Determinism: the same frame produces the same SHA-256 across separate
  processes, and no matter whether it is the first or a later still in the run.
- `tsc --noEmit` clean, eslint clean on touched files.

## Evidence

Measured on this machine. The deep rows use `--run demo-depth-cinematic-v4`
(1080×1920 @ 30 fps); the story row uses `--run demo-story-cinematic`.
`build/` and `output/` are gitignored, so the PNGs and MP4s stay local; the
commands and numbers below are the record.

| Gate item | Command | Result |
|---|---|---|
| Depth axis + surface marker | `tsx scripts/cinematic-stills.ts --run demo-depth-cinematic-v4 --at 1.5,5 --out build/proof-d7-1` | One spine from `G.top` to `G.bottom` with a top cap; `0 m` rides the surface end under `SEA LEVEL`, `40 m` keeps its own row. `t=1.50s` sha256 `737aea83519a56d6ab07cede29d1a4237b7fc87a2a53fb87b24c9435cd8b6100` |
| Determinism (deep) | `tsx scripts/cinematic-stills.ts --run demo-depth-cinematic-v4 --at 1.5,13 --out build/cinematic-gate/deep-det-e --determinism` | Two independent renders, byte-identical: `t=1.50s` `737aea83519a56d6…8b6100`, `t=13.00s` `8b8d82fd6988c25f…eb4d31` (full hashes in `probes.json`). A standalone `t=1.5` run and a four-still run reproduce both hashes exactly |
| Multi-aspect stills | `tsx scripts/cinematic-stills.ts --run demo-depth-cinematic-v4 --width W --height H --at 1.5,13,28.5` | 1920×1080, 1080×1080, 1080×1350 and 3840×2160 all PASS; every still `edgeBlack 0.00%`, all four bar sides `0.00%`. Gauge stays in the left band, subject centre, caption clear at each aspect |
| Clip gate | `tsx scripts/cinematic-clip.ts --run demo-depth-cinematic-v4 --width 1920 --height 1080 --from 12 --to 16` (and 1080×1920, 4–8 s) | 120/120 frames at 4.00 s, H.264, no audio stream; 29.99 fps read back as 30; exact 1920×1080 and 1080×1920; 4.4 s per clip |
| Full film (final) | `tsx scripts/cinematic-check.ts --run demo-depth-cinematic-v4 --at 1.5,5,9,13,17,21,25,28.5` | Every check PASS: 30.02 s, 1080×1920 @ 30 fps, H.264, AAC 48 kHz stereo, −14.0 LUFS, −1.3 dBTP, 11.71 MB, SFX 8/8 (3 library / 5 synth / 0 dropped), beds 2/2, ambient music, 8 voice windows; 900 frames in 18.4 s |
| Art pass 1 | `… --at 1.5,5,9,13` at 9:16 and 16:9 | `paintRegion` keeps the plate gradient (`noBase`); the Burj is a wall/ledge profile with five setbacks; the surface boat has a pointed bow, cabin and rig; the 332 m daylight shaft starts above the frame |
| Art pass 2 | `… --at 5,17,21,25` at 9:16 | The lander's beam is drawn behind its body (no more lit white box), with a hatch and legs; the peak gains faceted flanks and a toned, shaded snow cap; the wreck sits on a silt floor with a far swell, crest and debris; the diver's limbs pick up rim light |
| Story direction (B4) | `tsx scripts/cinematic-stills.ts --run demo-story-cinematic --out build/story-gate/stills` then `tsx scripts/cinematic-clip.ts --run demo-story-cinematic --to 30 --out build/story-gate/story-30s.mp4` | A keyless 30 s spec with nine timed beats renders end to end through the coast stage: 3/3 stills PASS (`edgeBlack 0.00%`, `frameStd` 46.5–49.1) and 900/900 frames at 1080×1920, H.264, silent, in 21.1 s. Cuts land at 13.33 s and 20.67 s (beats 4 and 7), not the 10.5/21 default. `data.test.ts` 13/13 green |
| Editor still preview | `tsx scripts/still-preview-check.ts` (bare Express, real HTTP POST to `/api/film/:id/still`) | 200 with a **540×960** PNG at the Burj stop's mid-hold (13.00 s), note `Burj Khalifa · mid-hold 13.00s`, and a `/media/...` URL that serves `image/png`. Animation passes the same check; factory is refused with 400. Both previews are kept in `build/still-preview/` |
| Deep hashes unchanged | `tsx scripts/cinematic-stills.ts --run demo-depth-cinematic-v4 --at 1.5,13 --out build/cinematic-gate/deep-det-f --determinism` | `t=1.50s` `737aea83…8b6100` and `t=13.00s` `8b8d82fd…eb4d31`, byte-identical on repeat — the direction change did not touch the approved deep film |

Composition check on the 16:9 frame (the only aspect that shows the full 1920 art
width): the gauge, subject and caption never collide.

The first art pass fixed two drawing defects. `paintRegion` always flooded its
region with one flat base colour, which erased the plate gradient underneath;
`noBase` now lets the gradient survive, so the surface is pale and the 828 m
frame is genuinely deep blue. The Burj was a linear taper; it is now a
wall/ledge profile with visible setbacks and a spire. The surface boat gained a
pointed bow, cabin, sail and rig, and the 332 m daylight shaft starts above the
frame instead of at `y = 40`.

The second pass fixed the four items that pass left open. The 10 935 m lander's
beam was painted over its own body, which is why it read as a white box; the
beam now goes down first and the body, hatch and legs stay legible. The peak
gained faceted flanks and a toned snow cap with a shadow side. The wreck was
lifted onto the silt (keel at the floor, not mid-water) above a far swell, a lit
crest and scattered debris instead of one grey slab. The diver's torso, arms and
legs pick up rim light so the silhouette separates from the water.

Still stylised, and not a gate failure: the diver is a dark tangle at small
sizes, the peak's base is cut by the 9:16 crop, and the wreck's hull is a simple
slab. No threshold was loosened to accept them.

Determinism took two fixes. The first pass was a false positive: the repeat ran
in the same page, where the gauge's Playfair face was already loaded, while a
fresh process could draw the first text frame in Georgia. `openPage` now loads
every declared face and awaits `document.fonts.ready` before any grab. That made
`t=1.5` stable, but `t=13` still moved by one LSB in green/blue depending on
whether it was the first or a later still: Chrome was converting the canvas
through the monitor profile on some readbacks, and the readback path settles
over the first grabs. `openPage` now also pins `--force-color-profile=srgb`
(for the bulk of the drift) and draws, reads back and discards two frames before
capturing (for the last few pixels). With that, `t=1.50s` and `t=13.00s` hash
identically as the first, second or fourth still of a run and across separate
processes: `737aea83…8b6100` and `8b8d82fd…eb4d31`.

## Stages

- `coast` (v1): three-shot straw-hat story, weighted to any duration.
- `deep`: the data-film stage — surface hook, one painted subject per cited
  depth (40 m / 332 m / 828 m / 3 800 m / 8 849 m / 10 935 m), column close
  with mean-depth line at 3.7 km. Stop timing mirrors method B's `depthPlan`.

## What's left

- Stage coverage: `coast` and `deep` exist; add more stages (meadow, town, …) by
  extending `CINEMATIC_STAGES` and adding `scene/NN_*.js` + `scene/NN-shots.ts`.
- A story-specific stage. A planned story is now timed by its beats, but it is
  still drawn by the coast stage (the hat). A stage that paints the story's own
  subject is the next real picture step.
- An explicit AI-authored `CinematicBlock` field. The data path already accepts
  and validates one; the schema does not yet carry it from the writer.
- Optional art polish: the diver at thumbnail size. The three sign-off items
  from the first review (Burj setbacks, readable boat, surface plate) and the
  four items from the second pass are done.
- This doc grows with measured render times, frame hashes, and a symptom→fix table.

---

## P4 motion / camera / post craft pass (2026-12-27)

**Status:** implementation landed behind a default-off switch; render/A-B verification still open. This section records the P4 pass from `docs/factory/31-craft-adoption-plan.md` §2 P4 (rules 12–20, 26–30 of `docs/factory/30-craft-teardown.md`).

**Switch:** `FACTORY_CRAFT_P4=on` (also `1`/`true`/`yes`). Absent or `off`/`0`/`false`/`no` keeps every pre-P4 path exact (old numbers, old chain, old caption timing, old camera poses). All numbers below are labelled **starting values** from the teardown, not yet calibrated on our stills. Files: `src/generator/craft-p4.ts` (switch), `pipeline/transitions.ts`, `compositions/TransitionOverlay.tsx`, `caption-style.ts`, `compositions/hud/Captions.tsx`, `camera/solve.ts`, `compositions/camera/ShotCamera.tsx`, `compositions/look/{presets,chain,CinematicLook}.ts(x)`, `compositions/WhatIfVideo/index.tsx` (only the `speed` prop for the post pass).

### Before / after (craft on; off reproduces the left column)

| Rule | Item | Before (off, pinned) | Craft on (starting values) | Where |
|---|---|---|---|---|
| 13 | Planned transition durations | dip-black .6 s (18f@30), whip .34 s (10.2f), dip-white .3 s (9f), flash .14 s (4.2f) | clamp to 8–15f @30 / 6–12f @24; frame map @30 dip-black 15f (.5 s), whip 12f (.4 s), dip-white 9f (.3 s), flash 9f (.3 s); @24 dip-black 12f, whip 10f, dip-white 7f, flash 7f | `pipeline/transitions.ts` `craftTransitionDur` / `craftTransitionTiming`; `planTransitions(..., fps)` (optional 4th arg, default 30; assembler currently calls 30) |
| 13 | Transition window / whip | symmetric `t ± dur/2`; whip ±75° cubic; blur `22·(1−|x|)²` px | frame-aligned asymmetric window: exit = `round(frames/3)`, entrance = rest (exit/entrance .40–.50, e.g. 8f in / 4f out for whip @30); peak at the cut; whip blur speed-scaled by side (exit side ×1, entrance side ×exit/entrance); zero outside window and at settled edges | `TransitionOverlay.tsx` `transitionAt` / `whipYaw` / `whipBlur` |
| 12 | Caption word-reveal stagger | `0.8·duration/wordCount` (e.g. 320 ms at 2 s / 5 words) | fixed 90 ms clamped to 60–120 ms | `caption-style.ts` `craftWordStaggerMs` / `craftWordRevealStartSec`; `Captions.tsx` |
| 12 | Caption exit | none (disappears after `to`) | 125 ms = 50 % shorter than the 250 ms entrance; accelerating fade (`1−e²`), pop also scales to ×.8 at end; entrance unchanged; `none` animation stays none | `caption-style.ts` `craftCaptionExit` / `craftCaptionExitOpacity`; `Captions.tsx` |
| 12 | Hook title | static from startFrame to endFrame, no animation | confirmed static/dead still; schema default duration 2.5 s ≥ 1 s; shimmer not reintroduced | `hud/Hook.tsx` (unchanged), schema test |
| 16 | Push / rise camera | easeOutCubic (push/pull/dolly) / easeInOutCubic (crane) | closed-form arrival `(1−exp(−5u))/(1−exp(−5))` (normalised time; `expArrivalStep(dt)=1−exp(−5dt)` helper) for push_in, pull_out, crane_up, crane_down; endpoints identical; orbit/arc/truck/follow timing unchanged | `camera/solve.ts` `expArrivalEase` / `expArrivalStep` |
| 16 | Follow look-ahead | trailing lag .35 s only | same lag plus anchor bias .25 toward the subject sampled .2 s ahead (`CRAFT_LOOK_AHEAD_SEC`, `CRAFT_LOOKAHEAD_BIAS`); passed only in craft mode | `camera/solve.ts` `lookAheadCenter`; `ShotCamera.tsx` |
| 16 | Handheld shake | yaw = pitch amplitude | pitch (vertical) ×0.6, yaw ×1, roll ×0.5 unchanged; locked style amp 0 remains truly still (no idle bobbing/shimmer) | `camera/solve.ts` `CRAFT_SHAKE_VERTICAL` |
| 17 | Actor gaze/torso lead | none | **skipped** — no actor rigs for gaze/torso; documented rather than faked | — |
| 18–19 | Lens / DOF / three depth bands | no DOF/focal/sensor model; no new post pass | **skipped** per plan (no new post pass; postprocessing chain does not already support DOF) | — |
| 28 | Look bloom | per-preset: threshold .6–1.0, intensity .15–1.0, smoothing .12, radius .7 | threshold clamped .88–.93, intensity clamped .42–.62, smoothing .18 (knee), radius .7; neutral stays bloom-less | `look/presets.ts` `craftBloomSettings` / `craftLookPreset` (original `LOOK_PRESETS` untouched) |
| 28 | Vignette | golden .3/.45, night .25/.5, overcast .4/.25, epic .25/.55, dreamy .45/.2, neutral .35/.3 | all presets .32 / .28 | `look/presets.ts` |
| 28 | Grain | preset .02–.05 × video caller .3 = ±.6–1.5%, per-pixel cell 1, before HUD (inside `GradeEffect`) | preset .05 × caller .3 = ±1.5 % (`.015` sRGB), hard cap `.015`; 2×2 cells default (`grainSize` prop still overrides); still inside `GradeEffect` after SMAA before DOM HUD | `look/presets.ts` `craftGrainAmplitude` / `resolvedGrainSize`; `CinematicLook.tsx` |
| 28 | Chromatic aberration | epic only, offset .0008 UV, radial modulationOffset .2, always on | only epic; radial modulationOffset .43 so the **central 30%-side box** (`u,v ∈ .35..65`) has zero fringe (shader weight `max(distance·2 − .43, 0)`); offset = base × speed (`craftCaOffset`), zero at settle; `WhatIfVideo` passes `whipBlur/22` so CA only rises during a whip and dies at settle | `look/presets.ts` fringe maths; `look/chain.ts`; `CinematicLook.tsx` `speed` prop; `WhatIfVideo/index.tsx` |
| 15 | Whip blur speed | fixed symmetric profile | speed-scaled, zero outside window and at edges (above); CA speed-gated (above) | `TransitionOverlay.tsx` / `CinematicLook.tsx` |

**Post approximation (honest):** `postprocessing`'s `ChromaticAberrationEffect` samples the whole frame buffer and cannot be restricted to a low-pass/bloom buffer without a new pass (skipped). The craft path therefore uses the rule-28 fallback: a guaranteed fringe-free central 30% box (modulation offset .43 > corner distance·2 .4243), zero CA at settle, and speed-scaled CA. Fringe weight is a pure function with unit tests; the in-render fringe-pixel measurement (rule 28's 199,732 → 1,635 style before/after) is still to do on a rendered still. Grain remains inside `GradeEffect` after SMAA and before the DOM HUD, so "before HUD" holds in the existing order Bloom → ToneMapping → SMAA (final) → Grade(+grain) → Vignette → CA; draft keeps half-res bloom threshold pass and no SMAA.

**Determinism / byte-identity:** every craft change is behind `FACTORY_CRAFT_P4`; the off path keeps the old exact formulas (`LOOK_PRESETS` is never mutated; `applyLookMix` default `craft=false`; `solveShot` opts `craft` defaults to env off; `transitionAt` off branch is the old symmetric formula). Tests pin off numbers/chain output and craft pure maths.

**Tests (this pass):** focused 63/63 — `pipeline/transitions.test.ts`, `caption-style.test.ts`, `camera/solve.test.ts`, `compositions/look/{look,blend}.test.ts`; related 172/172 — look-choice, pipeline/assemble, render/plan, caption-overlay, warp, audio-resolve, hud/layout, camera world/occlusion/sightlines/stage-bounds, feel. Full `npm test`: 1347 tests, 1344 pass, 2 unrelated/pre-existing failures (`registry.test.ts` world catalog model known failure; `pipeline/run.test.ts` planned speech length 35.7 s vs 25 s ±10 % cache drift noted in that test). `npx eslint` on touched files clean (0 warnings); `npx tsc --noEmit` filtered to touched modules clean.

**Remaining / not yet verified:** no GPU fixture stills or full render hashes were run for this pass (including 1-vs-6-tab determinism and the money-paris fixture whip dur .34); no blind A/B review or calibration of any starting constant; CA low-pass/bloom-only gating and measured fringe counts still open; 24 fps transitions are covered by helpers/tests but `assemble.ts` calls `planTransitions` with the default 30 fps; `render/plan.ts` still slices transition chunk windows symmetrically at `t ± dur/2` (not owned here — a craft-mode asymmetric window starts up to dur/6 earlier than that; audio-resolve is unaffected because it uses scene cuts, not transition durations; WorldStage's direct `whipYaw` call keeps the default 30 fps); lens/DOF and actor gaze lead intentionally skipped.
