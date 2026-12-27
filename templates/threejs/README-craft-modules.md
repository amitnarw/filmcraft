# Craft modules for Three.js / Remotion (2026-12-27)

New clean-room, deterministic, **opt-in** modules added beside the existing Filmcraft template kit. They implement the craft rules recorded in [`research/2026-12-27-craft-teardown/03-rulebook.md`](../../research/2026-12-27-craft-teardown/03-rulebook.md); see [`docs/21-craft-rules.md`](../../docs/21-craft-rules.md) for usage and evidence. Existing template files and project code were not modified.

Every numeric value is a **starting value** from the research rulebook, not a calibrated gate. All functions are pure closed-form functions of Remotion frame/time with seeded `hash32`/`seededJitter` from `./frameClock`: no `Math.random`, `Date`, timers, `useFrame` accumulation or history buffers.

| Module | What it provides | Imports |
|---|---|---|
| [`feel.ts`](feel.ts) | Impact feel: `FEEL_PRESETS` (hit/heavy/parry/kill), `hitstopFrames`, `heldSceneTime`, `feelRate` (kill slow-mo .3x), `shakeOffsetPx` (exp(-9 dt), vertical .6x, pixel snap), `warmFlashGain` (two-frame warm gain .6/.28, luminance <= 1.68, screen <= .05), `telegraphState` (wind-up, glint 60%, tremble last 40%), `elementState` (long-tail entrance, >=1 s hold, accelerating exit 40-50% of entrance, dead-still landed), `wordStaggerFrames` (60-120 ms), `overlapStartS` (30-50% overlap). | `./frameClock` |
| [`motionPost.ts`](motionPost.ts) | `aberrationOffsetPx` (exactly 0 when settled), `aberrationMask` (central 30% clean), `bloomParams` (0.88-0.93 band; .55 intensity / 1.1 threshold at exposure >= 1.1), `grainOffset` (2x2 blocks, +/-1.5%, before HUD), `vignetteWeight` (.32/.28), `gradeRgb` (sat +.08 / contrast +.05), `selectionMultipliers` (darken others, never brighten winner), `POST_ORDER`. No TAA/reprojection/SSR/SSGI helpers exist by design. | `./frameClock` |
| [`weather.ts`](weather.ts) | `windAt` (shared signal, three incommensurate sine frequencies), `rainSlantDeg`, `swayAngleDeg`, `cloudSpeedScale`, `mistOpacity`, `wetnessFromWind`, `pourRateScale` (all fed the same wind sample); `RAIN_LAYERS` near/mid/far with depth-dependent speed/length/width/share, `rainDrop`, `rainDropCount`; `splashKindFor` (ring water/puddle, puff roof, bead dry stone), `splashBudget` (640 drops / 460 beads / 180 rings start), `ringRadius`, `reflectionWeight` (lit only), `moteVisibility` (only where light falls), `moonTransmittance`, `fogEndDistanceM`/`fogEndsBeforeFarPlane`, `skyInternalSize` (share clamped .3-.75, even px), `ATMOSPHERE` (temporal history off, 16 m depth-card softness, 64^3 noise seed). | `./frameClock` |
| [`placeDressing.ts`](placeDressing.ts) | `FIDELITY_LADDER` massing -> dressed -> decorated -> hero -> lived-in streets with `FIDELITY_LAYERS`, `ladderLayersThrough`, `nextLadderTier`; `tagEvidence` (measured/seen/guessed) + `evidenceGaps`; `cameraMatchesReference` (1 deg FOV / 1 m position start), `maxBlindRows` (4 rows = 8-image cap); `evaluatePlaceSuspects` (advisory, `failsBuild: false`, deterministic hash, `stale` + `staleMarker: 'STALE'` when inputs change, ranked findings), `markSuspectsStale`; `shaderCompileEstimateMs` (80 ms/program cold), `lodLevelForDistance`, `dropReport` (no silent drops), `routeCrossesBoundary`. | `./frameClock` |

## Use

Copy only the module(s) a project needs together with `frameClock.ts` into e.g. `power-bill/src/three/` and import directly:

```ts
import { FEEL_PRESETS, heldSceneTime, shakeOffsetPx, warmFlashGain, telegraphState } from './three/feel';
import { aberrationOffsetPx, aberrationMask, bloomParams, grainOffset } from './three/motionPost';
import { windAt, rainSlantDeg, rainDrop, splashKindFor, skyInternalSize, ATMOSPHERE } from './three/weather';
import { evaluatePlaceSuspects, evidenceGaps, tagEvidence } from './three/placeDressing';
```

All modules are default-off: no existing scene imports them. Typical wiring is caller-side: sample `frame` -> derive times -> pass into pure helpers -> apply values to camera offsets, grade uniforms, particle transforms, text opacity, etc. Keep grain before the HUD overlay and aberration only on the low-pass/bloom layer.

## Verification

- `tsc --noEmit --strict --target ES2020 --module commonjs --moduleResolution node` on `frameClock.ts` + the four modules: exit 0 (using the local `projects/remotion/node_modules/.bin/tsc`, no package installs).
- Compiled to CommonJS in a temp folder and exercised with a Node `assert` suite covering determinism, exact-zero settled aberration, flash cap, entrance/hold/exit phases, wind bounds and rain layer ordering, splash kinds, fog/pre-plane, sky size clamp, evidence gaps, suspect ranking/stale marker, camera tolerance, LOD/drop/route helpers: all passed.
- Not yet rendered inside a film project. A visual A/B on Film 002 and calibration of every starting constant against Filmcraft stills remain open gates.
