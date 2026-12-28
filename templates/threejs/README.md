# Filmcraft — Three.js / Remotion template kit (`templates/threejs`)

Pattern-only, clean-room modules for hand-coded Three.js + Remotion films (1080×1920, 30 fps, no AI generation, local-only, RTX 3060 6 GB). **Nothing here is wired into an existing project and no packages were installed.** Copy the needed file(s) into a project (for example `<project>/src/three/`) and adjust imports.

Default for every new-standard film (renumbered Film 002 onward / Film 004+, see `docs/18-film004-shortform-playbook.md`, `docs/21-craft-rules.md`): copy `frameClock.ts` plus the craft module(s) the film needs from the **Craft modules** section below, and record director intent in the brief. Existing Film 001–003 archive projects are unchanged.

| File | What it is | Film 003 need it serves |
|---|---|---|
| `frameClock.ts` | Frame/time conversion, mulberry32 + seeded jitter/value-noise drift, centred-shutter sub-frame sampling, integer RGBA sub-frame accumulator, cubic/expo/back eases, `snapReframe` cut-free camera snap. | Continuous camera moves + 8 named internal reframes (IR1–IR8) as snaps instead of hard cuts; 4-sub-frame motion blur only on snap windows; stabilised drift (0.3–0.8° heading, 0.5–1% dolly, 0.1–0.3 Hz). |
| `proceduralTextures.ts` | Seeded CanvasTexture generators + `makePbrSet()` for albedo / roughness / bump: `paperBillTexture`, `glossyPaintedMetalTexture`, `concreteAsphaltTexture`, `woodTexture`, `brushedMetalTexture`, `mapPaperTexture`, `dialFaceTexture`. | Hero bill (fibres, folds, ink lines, red stamp); data-hall rack paint and brushed metal; concrete/asphalt floors; desk + kitchen wood; PJM-style grid map sheet; meter/auction dial face. Canvas-only, zero network assets. |
| `postPipeline.tsx` | `<PostPipeline>` = scene children + `EffectComposer` (N8AO default, SSAO fallback, DoF half-res, Bloom, ACES `ToneMapping`, Vignette, Noise), `POST_CONFIG` (`final`/`draft`), `GL_PROPS`, `PostPipelineExample`. | Consistent grade for data hall / night kitchen / paper stages: bloom on emissives/LEDs, shallow DoF on hero inserts vs deep focus on bills/maps, subtle vignette + grain. |
| `captionChunker.ts` | Punctuation-aware sentence splitter (protects D.C./U.S./U.K./e.g./Dr./initials/2.14/94.5%/$184.26), 1–5-word chunker (2-word median, no dangling function words, clause comma/dash preference), `timeChunks` from word timestamps, `toDirectSwaps` / `buildCaptionTrack` returning `startFrame`/`endFrame`, glyph metrics + CSS helper, QA summariser. | Burned-in captions in the measured 2026 grammar: white extra-bold one-line text, near-black outline, direct swaps, first caption at frame 0, 48–52 chunks for the 134-token / 44.9 s build. |
| `energyFx.tsx` | Clean-room R3F effects: `RippleOverlay` (additive contour shock shader), `FlowStreaks` (seeded comet trails along a curve), `GlowSprite` (pulsing additive glow), `SparkBurst` (seeded ballistic sparks). All deterministic by Remotion frame or `time` prop. | Rate-shock / auction-pulse rings on the bill, map or gauge; energy flow along wires/routes/cutaway paths; glow on LEDs, meter hub, warning lights, sun/halo; transformer/arc spark bursts. |
| `feel.ts` | Craft module (2026-12-27): hitstop/presets, seeded decaying shake, warm two-frame gain (never white), telegraph, asymmetric element timing, word stagger. | Impact feel on director-chosen beats |
| `motionPost.ts` | Craft module (2026-12-27): speed-only aberration (zero at settle, clean centre), bloom pairs, 2×2 deterministic grain before HUD, vignette/grade/selection. No TAA/reprojection/SSR/SSGI. | Deterministic post pass |
| `weather.ts` | Craft module (2026-12-27): one shared wind signal, three-depth rain, surface-matched splashes, light-anchored reflections/motes, fog before far plane, reduced-res sky (history off). | Atmosphere/weather scenes |
| `placeDressing.ts` | Craft module (2026-12-27): five-rung fidelity ladder, measured/seen/guessed evidence tags, advisory suspects report (STALE marker), camera tolerance, LOD/drop accounting, route boundary. | Places and location dressing |
| `craft-integration.example.tsx` | Reference wiring of all four craft modules into a Remotion scene (pure per-frame sampling + place report example). | Starting point for new films |
| `README-craft-modules.md` | Pointer to the Craft modules section below (historical note). | — |
| `README.md` | This file. | — |

## Import paths and dependencies

All modules import **only installed packages**: `three`, `react`, `remotion`, `@react-three/fiber`, `@react-three/postprocessing`, `postprocessing`. Relative imports inside the folder: `./frameClock`, `./proceduralTextures`, `./energyFx` (none required by `postPipeline.tsx`).

```ts
// after copying the folder to e.g. power-bill/src/three/
import { snapReframe, shutterSamples, SubframeAccumulator, smoothJitter, clamp01 } from './three/frameClock';
import { paperBillTexture, makePbrSet, dialFaceTexture } from './three/proceduralTextures';
import { PostPipeline, GL_PROPS, POST_CONFIG } from './three/postPipeline';
import { buildCaptionTrack, activeCaptionAt, captionCss, CAPTION_GEOMETRY } from './three/captionChunker';
import { RippleOverlay, FlowStreaks, GlowSprite, SparkBurst } from './three/energyFx';
```

Typical use: `PostPipeline` goes inside `<ThreeCanvas width={1080} height={1920} gl={GL_PROPS}>` (it renders scene `children` and puts the `EffectComposer` beside them — **never** put scene meshes inside `EffectComposer`, whose children must be effects/passes). `captionChunker` is DOM-side (Remotion overlay layer above the canvas). Textures: build once in a `useMemo`, set `repeat`/`anisotropy`, dispose on teardown. Parameters can be animated per frame, but prefer reading derived values via `useMemo` when they drive geometry/material creation.

## Determinism rules the modules follow

- No `Math.random`, `Date`, `performance.now`, timers or `useFrame` accumulation in state: every effect/camera value is a pure function of the Remotion frame (or of a frame-derived `time` prop).
- PRNG = `mulberry32(seed)` for sequential content; `hash32(seed, frame, channel)` for frame-keyed jitter; `smoothJitter` is two-octave value noise sampled at frame time (order-independent).
- Sub-frame motion blur: `shutterSamples(frame, { fps, samples: 4, shutter: 0.5 })` gives centred sub-frame times; `SubframeAccumulator.add(gl.readPixelsBuffer, { flipY: true })` accumulates premultiplied RGB/alpha in 32-bit integers (no 8-bit banding), `finish()` returns straight-alpha `Uint8ClampedArray` for `ImageData`.
- Captions carry no fades: `transition: 'none'`; `toDirectSwaps` sets `chunk[i].endFrame === chunk[i+1].startFrame` (gap 0, overlap 0).

## 2026 measured targets implemented

Sources: `research/2026-12-24-reference-study/03-zack-picture-motion.md` (§3.6, §4.2, §5 P0.4/P0.6), and the 30 fps pass (`07`) / build spec (`05`) values it cites.

| Target | Measured 2026 (refs) | House / gate target | Where implemented |
|---|---|---|---|
| Caption fill glyph height | 2.22–2.58% H (median 2.22) | gate 2.2–2.8%; default 2.4% | `CAPTION_GEOMETRY.fillPct`, `captionGlyphMetrics()` → 46.1 px at 1920 |
| Caption outline-inclusive envelope | 2.93–3.16% H (median 2.93) | gate 2.9–3.2%; default 2.98% | `CAPTION_GEOMETRY.envelopePct`, `captionCss()` → 57.2 px envelope at 1920 |
| Caption block centre | 77.46–78.40% H | gate 77.5–78.4%; default 77.95% | `CAPTION_GEOMETRY.centrePct`, `captionCss()` top 77.95% + translateY(-50%) |
| Caption width / lines | width 42.5–55.2% H, one line | one line, no box, no highlight | `CAPTION_GEOMETRY.widthPct`, `lines: 1`, `CAPTION_STYLE` |
| Chunk size | 1–5 words, median 2, mean 2.50, p90 4 | 1–5 words, 2-word median | `chunkSentence` / `chunkScript` (size plan target 2.5 → median 2; dangling-word + clause-punctuation repair) |
| Chunk cadence | 66.7 chunks/min (p10–p90 62.2–70.4); 0.867 s median (p10–p90 0.533–1.301) | 48–52 chunks for 134 tokens / 44.9 s (64.1–69.5/min) | `summarizeCaptions` reports chunks/min + median duration for gating; `CAPTION_GEOMETRY.cadence` |
| Swap style | 99.8% direct swaps, no highlights | direct swap only, no gaps/fades | `toDirectSwaps`, `CAPTION_STYLE.transition: 'none'`, `activeCaptionAt` |
| First caption onset | ≤0.10 s in all 12 sampled clips (median 0.033) | ≤0.10 s | `firstStartSec` default 0 → `startFrame 0` |
| Last caption | clears 0.33–0.80 s before end (8/12) or holds (4/12) | clear 0.30–0.45 s or hold | `holdLast` default `false` with `lastClearBeforeEndSec: 0.4`; `holdLast: true` holds |
| Picture change / transitions | 31.9 changes/min (26.7–35.6); 95.8% fast reframes, 2.5% dark-impact, 0.4% dissolve, 1.3% hard cuts | 17 stages + 8 named reframes = 25 changes / 44.9 s (33.4/min); 0–1 hard cut | `snapReframe` + eases + `smoothJitter` (camera layer); edit timeline itself is project work |
| Motion blur | visible on fast reframes (not quantified) | 4 sub-frames, 180° shutter on snap windows only | `shutterSamples`, `SubframeAccumulator` |
| Drift amplitude | unmeasured house rule | 0.3–0.8° heading, 0.5–1% distance, 0.1–0.3 Hz | `smoothJitter` (`hz` default 0.2) |

Not measured / not claimed: the 1080p bloom, DoF, vignette, grain and lens numbers in `POST_CONFIG` are **house starting values** from 03 §5 P1.1, not reference measurements. Font family, stroke weight and shadow depth at 1080p are unverified; the default `capHeightEm = 0.727` is an approximation for Inter/Archivo-class faces and should be calibrated against a rendered glyph bbox on the 1080×1920 frame. `cssStrokePx` assumes CSS `-webkit-text-stroke` grows the glyph envelope by roughly the stroke width; `outlinePx` is the per-side thickness for a stroke painted beneath the fill (`paint-order: stroke`). Energy FX intensities/durations and `snapReframe` defaults are art-direction proposals.

## Craft modules (2026-12-27, default for new films)

Clean-room, deterministic modules implementing the craft rules recorded in [`research/2026-12-27-craft-teardown/03-rulebook.md`](../../research/2026-12-27-craft-teardown/03-rulebook.md); usage index and evidence in [`docs/21-craft-rules.md`](../../docs/21-craft-rules.md). Existing template files and project code were not modified.

Every numeric value is a **starting value** from the research rulebook, not a calibrated gate. All functions are pure closed-form functions of Remotion frame/time with seeded `hash32`/`seededJitter` from `./frameClock`: no `Math.random`, `Date`, timers, `useFrame` accumulation or history buffers.

| Module | What it provides | Imports |
|---|---|---|
| `feel.ts` | Impact feel: `FEEL_PRESETS` (hit/heavy/parry/kill), `hitstopFrames`, `heldSceneTime`, `feelRate` (kill slow-mo .3x), `shakeOffsetPx` (exp(-9 dt), vertical .6x, pixel snap), `warmFlashGain` (two-frame warm gain .6/.28, luminance <= 1.68, screen <= .05), `telegraphState` (wind-up, glint 60%, tremble last 40%), `elementState` (long-tail entrance, >=1 s hold, accelerating exit 40-50% of entrance, dead-still landed), `wordStaggerFrames` (60-120 ms), `overlapStartS` (30-50% overlap). | `./frameClock` |
| `motionPost.ts` | `aberrationOffsetPx` (exactly 0 when settled), `aberrationMask` (central 30% clean), `bloomParams` (0.88-0.93 band; .55 intensity / 1.1 threshold at exposure >= 1.1), `grainOffset` (2x2 blocks, +/-1.5%, before HUD), `vignetteWeight` (.32/.28), `gradeRgb` (sat +.08 / contrast +.05), `selectionMultipliers` (darken others, never brighten winner), `POST_ORDER`. No TAA/reprojection/SSR/SSGI helpers exist by design. | `./frameClock` |
| `weather.ts` | `windAt` (shared signal, three incommensurate sine frequencies), `rainSlantDeg`, `swayAngleDeg`, `cloudSpeedScale`, `mistOpacity`, `wetnessFromWind`, `pourRateScale` (all fed the same wind sample); `RAIN_LAYERS` near/mid/far with depth-dependent speed/length/width/share, `rainDrop`, `rainDropCount`; `splashKindFor` (ring water/puddle, puff roof, bead dry stone), `splashBudget` (640 drops / 460 beads / 180 rings start), `ringRadius`, `reflectionWeight` (lit only), `moteVisibility` (only where light falls), `moonTransmittance`, `fogEndDistanceM`/`fogEndsBeforeFarPlane`, `skyInternalSize` (share clamped .3-.75, even px), `ATMOSPHERE` (temporal history off, 16 m depth-card softness, 64^3 noise seed). | `./frameClock` |
| `placeDressing.ts` | `FIDELITY_LADDER` massing -> dressed -> decorated -> hero -> lived-in streets with `FIDELITY_LAYERS`, `ladderLayersThrough`, `nextLadderTier`; `tagEvidence` (measured/seen/guessed) + `evidenceGaps`; `cameraMatchesReference` (1 deg FOV / 1 m position start), `maxBlindRows` (4 rows = 8-image cap); `evaluatePlaceSuspects` (advisory, `failsBuild: false`, deterministic hash, `stale` + `staleMarker: 'STALE'` when inputs change, ranked findings), `markSuspectsStale`; `shaderCompileEstimateMs` (80 ms/program cold), `lodLevelForDistance`, `dropReport` (no silent drops), `routeCrossesBoundary`. | `./frameClock` |

### Use (default for new films)

Copy only the module(s) a project needs together with `frameClock.ts` into e.g. `<project>/src/three/` and import directly:

```ts
import { FEEL_PRESETS, heldSceneTime, shakeOffsetPx, warmFlashGain, telegraphState } from './three/feel';
import { aberrationOffsetPx, aberrationMask, bloomParams, grainOffset } from './three/motionPost';
import { windAt, rainSlantDeg, rainDrop, splashKindFor, skyInternalSize, ATMOSPHERE } from './three/weather';
import { evaluatePlaceSuspects, evidenceGaps, tagEvidence } from './three/placeDressing';
```

Typical wiring is caller-side: sample `frame` -> derive times -> pass into pure helpers -> apply values to camera offsets, grade uniforms, particle transforms, text opacity, etc. Keep grain before the HUD overlay and aberration only on the low-pass/bloom layer. `craft-integration.example.tsx` is the complete reference example: `sampleCraftFrame(frame, fps, { impactFrame, style, seed })` returns the per-frame feel/post/weather values, `examplePlaceReport()` shows the advisory suspects report, and `<CraftSceneExample>` shows the Remotion component shape. In a real Three.js scene, apply the returned shake to the camera, `flash.gain` to the scene grade (not HUD), `bloom`/`aberrationPx`/`grain` to the post chain, and `weather.*` to the shared weather props. Record in the brief which modules were used and why; none is mandatory for a subject that does not need it (for example weather on an airplane-cabin interior), but `feel`/`motionPost` are the default starting kit for new films, and `placeDressing` for any place/exterior build.

### Verification

- `tsc --noEmit --strict --target ES2020 --module commonjs --moduleResolution node` on `frameClock.ts` + the four modules: exit 0 (using the local `projects/remotion/node_modules/.bin/tsc`, no package installs).
- Reference example `craft-integration.example.tsx` also passes strict `tsc --noEmit` when type-checked against the local Remotion deps (`--jsx react-jsx --esModuleInterop --baseUrl projects/remotion/node_modules --typeRoots projects/remotion/node_modules/@types --skipLibCheck`, `--moduleResolution node`): exit 0. It is an example to copy into a project, not wired here.
- Compiled to CommonJS in a temp folder and exercised with a Node `assert` suite covering determinism, exact-zero settled aberration, flash cap, entrance/hold/exit phases, wind bounds and rain layer ordering, splash kinds, fog/pre-plane, sky size clamp, evidence gaps, suspect ranking/stale marker, camera tolerance, LOD/drop/route helpers: all passed.
- Not yet rendered inside a film project. A visual A/B on Film 002 and calibration of every starting constant against Filmcraft stills remain open gates; owner eye/ear verdicts remain final.

## API verification notes (checked against installed packages, 25 Dec 2026)

Installed in `projects/remotion`: `three 0.178.0` (`@types/three 0.170.0`), `@react-three/fiber 9.2.0`, `@react-three/postprocessing 3.0.4`, `postprocessing 6.39.5`, transitive `n8ao 1.10.3`, `@remotion/three 4.0.536`, React 19.2.3, TypeScript 5.9.3.

- **GTAO is unavailable.** `@react-three/postprocessing@3.0.4` exports no GTAO pass/effect (`dist/index.d.ts` + `dist/index.js`), and `postprocessing@6.39.5`'s type index has no `GTAO` symbol. Available AO: `N8AO` (wraps `n8ao@1.10.3`, `N8AOProps`: `aoRadius`, `distanceFalloff`, `intensity`, `quality`, `aoSamples`, `denoiseSamples`, `denoiseRadius`, `halfRes`, `depthAwareUpsampling`, `screenSpaceRadius`, `renderMode`) and `SSAO` (postprocessing `SSAOEffect`; requires `EffectComposer enableNormalPass`). `PostPipeline` therefore supports `ao: 'n8ao' | 'ssao' | 'off'`; default `n8ao` for `final` (with `halfRes: true`) and `off` for `draft`.
- **Tone mapping with the composer.** `EffectComposer` in 3.0.4 sets `gl.toneMapping = NoToneMapping` while mounted (seen in the built JS). ACES is therefore applied by the final-chain `<ToneMapping mode={ToneMappingMode.ACES_FILMIC} />` effect (`ToneMappingMode.ACES_FILMIC` exists in postprocessing 6.39.5); `GL_PROPS` keeps `toneMapping: ACESFilmicToneMapping` for non-composer usage. `gl.toneMappingExposure` set from the `exposure` prop feeds three's tone-mapping functions in the effect.
- **Noise determinism caveat.** `<Noise>` wraps `NoiseEffect`; its GLSL is `rand(uv * (1.0 + time))`, where `time` is the effect-pass clock, not a seed or the Remotion frame. Grain therefore varies with render order/parallelism. Kept as the installed `Noise` component (toggle via `grainOpacity`); for frame-exact grain swap in a seeded grain effect (the project's `src/compositions/look/GradeEffect.tsx` is one).
- **Depth of field units.** In postprocessing 6.39.5 `DepthOfFieldEffect`'s `focusDistance` and `focusRange` are in world units (`worldFocusDistance`/`focalLength` are deprecated aliases). Defaults here: `focusDistance 2.4`, `focusRange 2.2`, `bokehScale 2.5`, `resolutionScale 0.5`.
- **Composer children.** `EffectComposerProps.children` is `JSX.Element | JSX.Element[]` (no `null`) and is meant for effects/passes. `PostPipeline` builds its pass list in an array and renders scene `children` beside the composer. `N8AO`/`SSAO` are `Pass` objects and are placed first; `Bloom`, `ToneMapping`, `Vignette`, `Noise` are effects merged into an `EffectPass`.
- **Remotion first-frame gotcha.** Inside `<ThreeCanvas>` (frameloop `never`) the first frame after mount can be black before the composer has sized its buffers / attached passes. The project already solves this with `src/compositions/look/renderAfterMount.tsx` (delayRender + one extra `advance()`); reuse that pattern when integrating `PostPipeline`.
- **R3F v9 JSX types.** `energyFx.tsx` uses `<mesh>`, `<points>` and `<primitive>`; the JSX intrinsic augmentation comes from `@react-three/fiber` in the consuming project's TS program.
- **Installed-version quirks handled.** `@react-three/fiber` 9.2 with React 19: `useLayoutEffect` used for texture/uniform sync so updates land before the canvas advances; all geometries/materials/textures created in effects are disposed on unmount.

## Verification status

- **Compile-checked:** all five TypeScript/TSX files pass `tsc --noEmit` (TypeScript 5.9.3, strict, `jsx: react-jsx`, `moduleResolution: Bundler`) against the project's installed type definitions, using a temporary tsconfig that was removed after the check. No project files were modified.
- **Smoke-tested in Node (tsx):** `captionChunker.ts` and `frameClock.ts`. Checked: sentence splitter keeps `U.S.`, `D.C.`, `$184.26`, `2.14 percent`, `94.5%` intact; chunks stay 1–5 words with median 2; `buildCaptionTrack` produced `nonSwapBoundaries: 0`, `gapFrames: 0`, `overlapFrames: 0`, first `startFrame: 0`; `captionGlyphMetrics()` gives fill 46.08 px, envelope 57.22 px, centre 1496.64 px at 1920; `shutterSamples` centred 4-sample times; `SubframeAccumulator` averages correctly; `snapReframe` returns exact from/to at u=0/1 and overshoots in between.
- **Compile-checked only (not rendered):** `proceduralTextures.ts`, `energyFx.tsx`, `postPipeline.tsx`. Canvas drawing, GLSL shaders, composer passes and GPU cost on the RTX 3060 / 6 GB budget were **not** executed; treat them as a reviewed starting implementation. The dial numerals use canvas `fillText` with generic sans-serif so they render headlessly without bundled fonts.
- **Not done:** no package installs, no project wiring, no Remotion render, no 1080p still, no GPU benchmark.

## Licence / clean-room statement

- **T5 (`zack-history-short.skill`) has no licence.** Only its *ideas* were reviewed (seeded canvas texture generators, single-pass post, per-frame `frame(t)` purity, half-res DOF/bloom). No source code, naming, constants or assets were copied; everything here is an original clean-room implementation from the review notes and the measured research specs.
- **T1 (`artemnovitckii/claude-animation-skills`, MIT © 2026 Artem Novitckii)** was read for concepts only (caption sizing/chunking close to the 2026 grammar, additive ripple/streak/glow/sparks ideas, direct caption swaps). No code was copied, so no MIT notice is required; if any future edit does copy or closely adapt T1 code, add its MIT copyright + permission notice to `Filmcraft/THIRD_PARTY_NOTICES.md` and to the file header.
- Dependencies used at runtime keep their own licences: three (MIT), @react-three/fiber (MIT), @react-three/postprocessing (MIT), postprocessing (Zlib), n8ao (ISC), react (MIT), remotion / @remotion/three (Remotion licence, project dependency). Fonts (Inter/Archivo) are not bundled here.
- Authored 25 Dec 2026 for Film 003 as a reusable template; review before production use.
