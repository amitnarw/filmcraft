# 18 — World weather and river water events (2026-11-04)

Two things the director could choose that the renderer dropped ([17 §6](17-code-map-world.md#6-gotchas-and-open-points), "What the spec asks and the world ignores"):
- rain, storm and snow (`look.weather`, and `rain-start` / `rain-stop`) in a world place;
- water-rise, water-vanish and water-return in a river scene.

Both are now drawn. A world scene's grade also follows its real sun now ([13](13-light-and-time.md#the-grade-follows-the-sun-2026-11-04)).

## World weather (commit `e5b0135`)

**When it falls** ([`world/weather/weather.ts`](../../src/world/weather/weather.ts) `worldWeather`):
- It falls only when the director chose `look.weather` rain, storm or snow for the scene. A scene with none or clear has no plan and draws exactly as before.
- Rain and storm fall all scene, unless the scene's first rain event is a `rain-start`: then it is dry until that event. Each `rain-start` or `rain-stop` inside the scene turns the rain on or off. It builds over 3 s and eases off over 2.5 s.
- The assembler already sets `look.weather` to rain for the scene a `rain-start` falls in, and gives the event its `thunder_crack` hit, so the crack and the first drops come together.
- Snow falls all scene. `snow-start` and `snow-stop` stay the snow reaction's ([11](11-world-reactions.md)): where the reaction snows, the weather adds no flakes of its own.

**What is drawn** ([`weatherLayer.ts`](../../src/world/weather/weatherLayer.ts)), in one or two draw calls:
- **Rain:** the kit stages' camera-relative GPU volume ([`compositions/weather.tsx`](../../src/compositions/weather.tsx)), rebuilt for a city.
  - Four nested balls round the render camera, 12, 28, 60 and 130 m: 11,600 drops in rain, 18,100 in a storm, drawn as one set of lines.
  - Every drop has a seeded, world-fixed path, wrapped by modulo into a box round the lens. Horizontally the box is the ball's size. Vertically it is a column from 2 m under the streets (or from the box's bottom, for a lens high over the city) up.
  - A drop wraps only where it is invisible: past 0.85 of its ball, under the ground, or above the column. The lens can move 54 m/s without a drop popping. The tests check this with a crane move.
  - Far layers draw longer, fainter streaks, so a wide or high view still reads the rain against the city.
  - Each drop waits for its own density threshold, so rain that starts comes in drop by drop.
- **Snow:** the snow reaction's snowfall volume, seeded for the weather, at full fall, within §5's particle budget.
- **A storm's flash:** one quad in clip space. It needs no camera, and it is off the screen between flashes.
- **A storm's bolt** (`boltAt`, `BOLT_VERTEX`; 2026-11-04): one more draw, showing exactly while its flash does (`lightning.ts` `lightningFlashAt`).
  - Each flash takes one of the place's six seeded shapes: a 1.4 km channel stepping down to the ground with three branches.
  - It stands on the ground 1.8 to 3.2 km ahead of the render camera, at a seeded place in the view. A weak flash's bolt is farther (3.8 to 6 km) and smaller.
  - It is drawn as a ribbon at least 1.6 px wide, bright enough for the grade's bloom, hidden by the buildings in front of it.
  - No rain falls above the clouds (1.2 to 1.6 km), so a lens in the air flies out of it.
- **Flights** (`WorldFlight`'s `weather`, passed by `FlightView`): each flight ground draws its scene's weather, as its stage does.

**The light under it** (`airAt`, `weatherSky`, written in GroundWorld's frame callback after the light and lights out):
- The key dims to 35% in rain, 20% in a storm and 45% in snow, so the shadows go soft.
- The sky dome, the fog, the background, the height fog and the clouds go grey (darker in a storm). The fog closes in to a quarter of its distance in rain, so the far city fades into the rain.
- The sun's disc, glow and shafts, the moon and the stars are veiled.
- **Lightning** keeps [`lightning.ts`](../../src/compositions/lightning.ts)'s clock (the kit stages', which the photographer already avoids). Each flash lights the sky, the haze and the city's fill light for a few frames, and the rain catches it.

**Determinism and identity.**
- A frame is a pure function of (scene, events, t) and the render camera's uniforms.
- Everything is visible from frame 0: a dry frame culls its drops in the shader. Every program compiles with the scene's, so none compiles mid-scene.
- Scenes without weather are byte-identical: 241 of 241 PNG frames of the identity set ([17 §5.1](17-code-map-world.md#51-how-earlier-work-checked-frames)) match a bundle of `3eec668`.
- Tests: `world/weather/weather.test.ts` (14 since 2026-11-05).

**Evidence** (`out/agentWEATHER/`, `stills.mts`; the bolt in `sheet-bolt.png`, the flights in `sheet-flight.png`):
- `sheet-weather.png`: Paris rain wide and on the avenue, a storm by day and at night with a flash, New York and Colmar snow, a rain-start at 4 s.
- `sheet-storm.png`: the storm and its flash, by day and at night.
- `crop-avenue-full.png`: the rain at full resolution.

**Cost:** see [Cost](#cost) below.

**Sound** ([`pipeline/sound.ts`](../../src/generator/pipeline/sound.ts), 2026-11-04):
- **The rain bed:** the rules give a world scene with rain its `rain_hiss` bed at `RAIN_BED` (0.4, a kit scene's level), on top of the place's own beds, over the stretches it falls (`worldRainStretches`: the world's own rule, by beats). A rain-start in a dry scene starts one; a rain-stop ends it.
- **The designer is told:** a world scene's name carries its weather ("paris, 2026-06-21 12:00 (city, day), rain").
- **Thunder:** `stormThunder` gives a `thunder_crack` 0.25 s after each strong flash of the lightning clock, in every storm scene. A world storm thunders only while its rain flashes. There is none under a flight, inside a bullet time's window, or within 1.5 s of a rain-start (which brings its own crack). It is tested, but the assembler (`assemble.ts`, not this change's) still has to add it to `spec.events`; until then a storm's only thunder is the rain-start's.
- **Unchanged:** the rules and labels for all 20 recorded director replies in `test-fixtures/pipeline/` are byte-identical to before. They have no world scenes with weather.

**The critic** (`critic.ts` `sceneLook`) counts a world scene's weather: the same place and moment in the rain is another picture. A scene with no weather keeps its old key.

**Wet streets** ([`weather/wetGround.ts`](../../src/world/weather/wetGround.ts), 2026-11-05):
- **How wet:** the plan's `wet` level (`weather.ts`). Rain and storm scenes are wet all scene; after a `rain-start` the streets wet over `WET_IN` (4 s, a little slower than the rain builds), after a `rain-stop` they dry over `WET_OUT` (10 s, so they are still wet when the last drops have gone). Snow never wets them (the snow reaction covers them). A pure function of t, like the fall.
- **What it does:** GroundWorld's one ground material (the avenue, the streets, the sidewalks, the plazas, the parks) is patched in a rain or storm scene only. The albedo darkens to `WET_DARK` (0.5), the roughness drops toward `WET_ROUGH` (0.65: a soft sheen, no hard sun glint on a veiled day), and a Fresnel sheen of the frame's weather horizon (`WET_SHEEN` 0.2) brightens the street toward the horizon and flashes with the lightning. Grass (a green ground colour) only darkens to 0.85 and does not shine. One patch on the existing material: no draw call.
- **Identity:** a dry scene's ground keeps its own program, and the snow's; while a `rain-start` has not come the patch draws nothing. PNG frame hashes (every fourth frame) against the tree before: Paris dry 90 of 90, Colmar in snow 45 of 45, New York dry 45 of 45 (`out/agentPOLISH/hash-wet-*.txt`).
- **Cost:** nothing measurable. Paris in rain, an avenue WS and a plaza WS, 150 PNG frames (concurrency 4), the tree before (no wet streets) and after interleaved over four rounds with other agents rendering: before 92.4, 49.9, 80.2 and 58.8 s, after 94.3, 57.3, 57.4 and 47.7 s (in all 281 s against 257 s; `out/agentPOLISH/cost.log`).
- **Evidence:** `out/agentPOLISH/sheet-wet.png`: Paris rain on the avenue (wide and low), the plaza from high, a sidewalk; New York's sidewalk and avenue; a night storm; a rain-start at 3 s and a rain-stop at 8 s (2, 4, 7.5, 10 and 13.3 s).
- Tests: `weather.test.ts` (the wet level: ramps, monotone, snow, order independence; the ground look: dry exact, darker and glossier, grazing sheen, grass).

**The sun under the weather** (2026-11-05): the sun's screen halo and its rays (`shafts.ts`, the golden hours' glare) were faded only by lights out, so a flight ground in rain or a storm facing a low sun still showed them, and the disc, its colour lerped to the horizon grey but drawn without the dome's tone mapping, stayed a pale disc. Both now fade with the weather's veil (gone at full fall, ramping with `rain-start` and `rain-stop`), the disc through lights out's own transparency path. Flight frames without weather are byte-identical (10 of 10). Stills: `out/agentPOLISH/sheet-glare.png`.

**Open points**
- **The bolt follows the view:** it stands ahead of the lens wherever the lens points, so a whip pan during a flash's few frames would carry it along.

## Cost
Paris at 14:30, one locked wide shot, 150 frames rendered as PNGs (`renderFrames`, concurrency 4, `evidence.mts --mode cost`). Dry, rain and storm were interleaved over two rounds, on a machine where other agents were rendering, so only the relative figures mean anything.

| Round | Dry | Rain | Storm |
|---|---|---|---|
| 1 | 70.5 s | 71.5 s (+1%) | 76.1 s (+8%) |
| 2 | 79.0 s | 85.1 s (+8%) | 98.3 s (+24%) |

Rain costs a few percent and a storm up to about a fifth more. A storm draws 18,100 line segments against rain's 11,600, and its flash frames light the whole city. The dome is repainted every frame in both (0.15 ms). A quiet-machine timing against the 123 s bar is still to do.

## River water events

[`compositions/riverWater.ts`](../../src/compositions/riverWater.ts) `riverWaterAt` gives the river's level at video time t. [`RiverStage`](../../src/compositions/RiverStage.tsx) draws it.

| Event | What happens | Over |
|---|---|---|
| water-rise | The level climbs 1.5 m. A flood sheet 5 cm under the river's surface (the same waves, so they never cross) covers the valley floor while the water stands over it. | 2.5 s |
| water-vanish | The level falls to 1.2 m, under the channel's bed, faster as it goes. The bed dries to silt, the channel's sides show, and the waterfall, its pool and the mist dry up. | 1.6 s |
| water-return | Back to the counter's level, from a flood or a drain. From a drain it rises a little past the level and settles, as the ocean does. | 1.8 s |

**How the level is worked out.**
- Each event eases from where the water was toward its own level, and the counter keeps moving the level underneath. Every event is a blend over the one before, so a frame is a pure function of (spec, t).
- The events are the video's, in time order, as OceanStage reads them.
- The camera's river anchor follows the same level.

**Identity and tests.**
- A spec without water events draws exactly as before: no flood sheet, no channel sides, the falls and the bed as they were. 30 of 30 PNG frames match a bundle of `3eec668`.
- Tests: `compositions/riverWater.test.ts` (5).
- Evidence: `out/agentWEATHER/sheet-river.png`. The rows are no event, a rise at 2 s, and a vanish at 2 s with a return at 6 s.

**The ocean** (OceanStage, 2026-11-04) reads water-rise too. The sea climbs 1.8 m up the beach over 2.5 s, past the dune line and among the parasols, and a water-return after it recedes it over 1.8 s. The return that refills a drained sea is now the first one after the drain; until now it was the video's first return, even one before the drain. An ocean scene without a rise is byte-identical: 40 of 40 frames, a vanish and return included. Stills: `out/agentWEATHER/sheet-ocean.png`.

---

## P5 — Atmosphere / weather "film tier" (2026-12-27)

Implements the weather half of [31-craft-adoption-plan.md](31-craft-adoption-plan.md) §2 P5 (rules 21–30 of [30-craft-teardown.md](30-craft-teardown.md), rule 26 especially). The director's intent rule is unchanged: weather is already chosen by the director (`look.weather` rain/storm/snow); a scene without weather builds none of the new code and renders byte-identically. All numbers below are **starting values** borrowed from Too Close (`spawnite/arcade/too-close`, MIT-0; [H]/[M in source]) and are not yet calibrated on our stills.

### Tiers and switches (`world/weather/tier.ts`)

| Tier | quality | march / deck steps | sky share | noise detail ratio | detail softness / clamp | notes |
|---|---|---|---|---|---|---|
| **film** | `final` | **260 / 90** | **.75** | **4** | 16 m / 400 m | Too Close film tier |
| **draft** | `draft` | **60 / 20** | **.5** | **1.5** | 16 m / 400 m | Too Close High-tier steps, cheap (`bare`) compose |
| **bare** | ray switch `bare` | 15 / 6 | .3 | 1 | 16 m / 400 m | Too Close Minimum; one of six noise looks (`noiseLooks` 1/6) |

- **Quality is threaded** from the spec: `WhatIfVideo/index.tsx` already sends `spec.settings.quality` to `CinematicLook`; `WorldStage.tsx` now also passes `quality` (`draft` for `spec.settings.quality === "draft"`, else `final`) to `GroundWorld`. `FlightView.tsx` already sets `look.quality` from the spec; `WorldFlight.tsx` now passes it to both `GroundWorld`s. `GroundWorld` defaults to `final`.
- **Escape:** `FACTORY_WEATHER_FILM=off` (also `0`, `false`, `no`) makes `weatherFilmTier()` return `legacy`: `buildWorldWeather` uses the original four-layer `rainSeeds` / `rainValues` / `snowfallValues`, the old rain shader values and the old gradient/FBM dome path, so the pre-P5 weather output is reproduced exactly. `FACTORY_WEATHER_RAYMARCH=on|bare` is a second, **opt-in** switch for the new ray-marched dome (default off; see below).
- **No temporal feedback:** neither tier stores history (no TAA/reprojection); every frame is a pure function of `(spec, scene, t)` and the render camera's uniforms, as before.

### Shared gust signal (`world/weather/gust.ts`)

- `weatherGust(t) = sin(t·0.31)·0.6 + sin(t·0.83 + 1)·0.4`, bounded to [-1, 1]; two incommensurate sines (rule 22/23). `weatherGust01(t)` gives its 0..1 form.
- The same value at the frame's world time feeds: **rain slant** (`filmRainValues`, ±35% of the calm tan-slant), **snow drift** (`filmSnowfallValues`, ±55% of `SNOW_WIND`, cross-wind half), **cloud drift speed** (`uCloudSpeed` uniform, ±40%), **tree sway** (`applyTreeSwayGust`, `uSwayGust` ±0.45 multiplying sway amplitude) and **wetness** (`gustWet`, ±8% on `uWet`, clamped). Rain and snow values are pure; the sway and cloud speed uniforms are written by `GroundWorld` only for a weather scene on the film/draft tier. The dry scene's sway/cloud shaders are untouched.

### Weather grammar (`world/weather/grammar.ts`)

- **Film rain:** three nested depth layers round the lens, reach 12 / 34 / 90 m, counts 200+220+220 = **640 drops in rain**, 200+240+200 = **640 in storm** (guardrail `WEATHER_CAPS.drops = 640`, replacing the legacy 4-layer 11,600 / 18,100 pools on the film tier). It reuses the existing proven `RAIN_VERTEX` shader unchanged; fall speed is depth-scaled (layer speed × 1 / .9 / .8) and streak length stays depth-scaled by reach (`RAIN_LEN_REACH`). Legacy remains the `FACTORY_WEATHER_FILM=off` fallback.
- **Splash routing** is pure: rings on water/puddle, puffs on roofs, beads elsewhere (`routeSplash`); per-kind caps `ring 180 / puff 120 / bead 460` (`WEATHER_CAPS`: drops 640, beads 460, rings 180). `splashPlan(placeId, surfaces)` seeds local offsets/phases deterministically and drops overflow rather than converting it. **Not yet rendered:** the planner takes catch-surface candidates but `GroundWorld` does not yet query ground/roof surfaces or draw splash geometry — see open items.
- **Motes only inside light** (rule 25) is pure: `moteLit(pos, pools)` and `motePlan(placeId, pools, count)` (cap `MOTE_CAP = 160`, rejection-sampled into the light pools). **Not yet rendered** (no light-pool query wired).
- **Wet streets reflect lit things** (film tier): `wetReflection(horizon, dimmedKey, key, night)` mixes the lit weather horizon with a share of the dimmed key colour (`WET_REFLECT_KEY = 0.45`) and warm lit windows at night (`WET_REFLECT_WINDOW = 0.22`, RGB 1 / .72 / .45). `GroundWorld` writes the result into the existing `uWetSky` uniform; no new shader. The film `uWet` also carries the gust. This is still a lit-colour sheen, not a planar/mirror reflection of individual buildings or lamps.
- **Fog ends before the far cutoff** (rule 27): film weather clamps `scene.fog.far` to `min(far, camera.far · FOG_FAR_SHARE)` with `FOG_FAR_SHARE = 0.9` (no-op for ordinary ground cameras whose fog already ends well inside 70 km, guardrail for high/flight lenses).

### Ray-marched atmosphere module (film tier; opt-in)

- **`atmosphere/noise3d.ts`:** deterministic 64³ RGBA8 volume seeded by `makeRng(`${seed}:atmosphere:noise3d`)`, tileable value noise periods 4/8/16 weights .5/.3/.2 → `smooth`; Worley periods 4/8/16 weights .6/.28/.12; `billow = smooth·.45 + worley·.55`; channels **R billow, G Worley-8, B Worley-16, A smooth**. Built once per place and cached (read-only). Measured in Node/tsx: **~204 ms** for one fresh 64³ build, 0 ms cached (no GPU/frame cost measured).
- **`atmosphere/stormVolume.ts`:** tier configs, uniform pure function `atmosphereUniforms(tier, frame)` and the GLSL for an inverted dome: sky gradient, cloud ceiling (deck) march bounded by `ATMOSPHERE_MAX_DECK = 90`, storm/rain/snow volume march bounded by `ATMOSPHERE_MAX_STEPS = 260`, 3D-noise `sampler3D`, detail octave gated by `uAtmDetail` and `uAtmBare`, storm flash and gust coupling. No history/reprojection.
- **`atmosphere/atmosphereDome.ts`:** wraps the shader in one back-side sphere (`Data3DTexture`, linear filter, repeat wrap, no tone-mapped depth write). **Mounted in `GroundWorld` only when `atmosphereTierFor(quality)` is non-null** (weather scene + `FACTORY_WEATHER_FILM` on + `FACTORY_WEATHER_RAYMARCH=on|bare`); otherwise the existing gradient/FBM dome and particle weather are unchanged.
- **Integration status / what is not built:** the module compiles and its pure parts are tested, but **no WebGL compile or real render has been run for the new dome shader yet** — that is why it is default off. There is **no reduced internal-resolution render target, no full-res detail card at volume depth, no scene-depth occlusion with 16 m softness / 400 m clamp, and no storm funnel mesh** in this pass. The dome draws the sky + deck + volume/storm integrally behind scene geometry; buildings occlude it only as ordinary far geometry, not with the Too Close detail-card composite. The old particle weather remains the fallback.

### three-geospatial spike (reference only; rejected as a dependency)

- Source: `takram-design-engineering/three-geospatial` (MIT; atmospheric scattering + volumetric clouds for three/R3F; API is mid-migration WebGL → WebGPU).
- **Outcome: reject dependency; reference only.** It would add a heavy new dependency in an API churn window, while our world sky is a stylized low-poly dome (not physically accurate scattering) and our renderer requires independent per-tab deterministic frames. Spike was desk-level (teardown/source read; no package installed, no network fetch). Ideas retained: 64³ generated noise, reduced internal resolution for volumes, depth-card occlusion, step-count tiers without temporal history.

### Tests, verification and cost

- `src/world/weather/weather.test.ts`: **14 → 22 tests**, adding the gust signal and its consumers, tier configs / env switches, film rain layers/caps/seeds/drop mirror and legacy fallback, splash routing/caps/determinism, motes/fog cutoff/wet reflection, 64³ noise determinism/channels/tiling/fresh-vs-cached builds, ray-march shader/config/uniform purity, and shuffled repeated-call determinism across the pure functions.
- `src/world/atmosphere/atmosphere.test.ts`: +1 test for the gust sway patch and cloud drift speed uniform (5 total).
- Verified locally: `npx tsx --test src/world/weather/weather.test.ts src/world/atmosphere/*.test.ts src/world/lapse.test.ts src/world/lapseLight.test.ts src/world/world.test.ts` (99 pass, including 22 weather + 5 atmosphere); `npx eslint` on all touched/owned files clean; `npx tsc --noEmit` no errors matching weather/atmosphere/sky/WorldFlight/WhatIfVideo/Ground.
- **Cost notes:** the film-tier rain pool drops from 11,600/18,100 lines to 640 drops (cheaper), the 3D noise build is ~0.2 s once per place in Node (production builds it during scene construction, cached; no timing yet on a render worker), and the opt-in dome adds 260+90 texture steps per fragment at film and 60+20 at draft (GPU cost **unmeasured**). The 123 s bar on a fixed 15 s stretch and repeated-render byte hashes of a weather fixture were **not measured** in this pass (no weather fixture spec exists in the repo).
- **Post chain check (read-only, look/* owned by P3/P4, not modified):** `chain.ts` adds `ChromaticAberrationEffect` after the grade with `radialModulation: true, modulationOffset: 0.2` — a full-frame post effect, not composited only onto low-pass/bloom, though radial modulation keeps the centre mostly clean; `CinematicLook` is inside the canvas so grain precedes DOM HUD; bloom thresholds in `presets.ts` range 0.6–1.0 (some outside the 0.88–0.93 rule-28 band). Fringe pixels on a lightning still were not measured.

### Open items / risks

- The opt-in ray-marched dome needs a real WebGL compile + still/contact-sheet check before it can leave opt-in; the detail card/depth occlusion and funnel remain to do.
- Splash routing and lit motes are implemented and tested as pure planners but not rendered; the renderer side needs surface/light queries wired in `GroundWorld`.
- Film-tier rain density (640 capped drops vs legacy 11,600/18,100) is a large reduction; it is cheaper and follows the plan's starting guardrail, but has not been visually calibrated (a higher cap or more layers may be needed after stills).
- Snow gust modifies the wind uniform of the world-fixed snowfall path; frame-to-frame continuity is small at normal speeds but an integrated-gust displacement would be cleaner if it shows as shimmer.
- Wet reflection is a lit-colour sheen (horizon + dimmed key + warm windows), not a reflection of individual lit buildings or lamp sources.
- Kit-stage weather (`compositions/weather.tsx`) is unchanged; only world places use the new tier.
- `FACTORY_WEATHER_FILM=off` gives the exact old world weather path; `FACTORY_WEATHER_RAYMARCH` defaults off so weather-off and default weather scenes never mount the new shader.
