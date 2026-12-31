# ClothWaterV5 — baked cloth + water playback (Film 001 v5)

> **Status (updated 2026-12-31): NOT USED in the locked film.** This README describes the rejected
> Rust XPBD cloth-water playback (`FCWAT001`/`FCWAT002` caches). Scenes 2–6 use the **Blender Cloth**
> bake `FCBLT001` (`public/assets/cloth/laundry_cache.bin`) via `ClothBlenderV5.tsx` — see
> `bake/cloth/README.md` and `research/2026-12-31-realistic-picture-pipeline-reuse.md` §3.

Deterministic Three.js/R3F sampling of the FCWAT001 (v1) and FCWAT002 (v2) bakes.
No rigid garments, no fake cloth motion: per-frame baked positions/normals/wetness
and shallow-water h/u/v(/n) are read straight from the binary.

## Files owned

- `src/film/v5/simBinary.ts` — pure TS parser + frame mapper (`parseSimBinary`,
  `sampleLoop`, `sampleGarmentInto`; FCWAT001 + FCWAT002).
- `src/film/v5/clothMaterials.ts` — garment -> CC0 fabric looks, wetness shading,
  water `MeshPhysicalMaterial` (transmission + depth discard patch).
- `src/film/v5/ClothWaterV5.tsx` — component (cloths, water surface, baked lifters).
- `src/film/v5/ClothWaterPreview.tsx`, `preview-entry.tsx` — proof-only composition
  `ClothWaterProof` (not registered in `src/index.tsx`, Film.tsx untouched).
- `public/assets/sim/cloth_water.bin` (v1, 21.7 MB), `cloth_water_v2.bin` (v2, 98.8 MB).
- `public/assets/cloth/{fleece,terry,gingham,jersey,waffle,denim}/{diff,nor,rough}.jpg`
  — 1024 px JPG q86 (18 files, 5.4 MB). fleece/terry/gingham/jersey/waffle are
  downscaled from `assets/staging/room/*_2k.jpg` (sources untouched, CC0 Poly Haven,
  existing ledger rows); `denim` = Poly Haven `denim_fabric` 1k (Rob Tuytel, CC0,
  https://polyhaven.com/a/denim_fabric) fetched for this work —
  **add a ledger row before release** (source URL, creator, CC0, commercial yes,
  "1k JPG copies in public/assets/cloth/denim").
- `review/v5-plan/cloth-three-proof/` — proof stills + `verify_parser.{ts,py}`.

## Component API

```tsx
<ClothWaterV5
  frame={frame}              // REQUIRED: film-global frame (30 fps, 0..1560)
  startFrame={0}             // film-global frame mapped to window start
  bakeIn={0} bakeOut={240}   // half-open bake-frame window (default: 240 if loop, else frameCount)
  mode="loop"                // 'loop' | 'clamp' (default: loop if bake flags bit0, else clamp)
  rate={1} frameOffset={0}   // bake frames per film frame; extra bake-frame offset
  prefer="v2"                // 'v2' tries cloth_water_v2.bin then falls back to v1; 'v1' forces v1
  binaryUrl={undefined}      // explicit URL / static path override
  showWater showLifters      // default true
  waterTransmission={0.9}
  drumAngleOffset={0}        // extra rotation about local Z for all sim content
  position={[0, 0.52, -0.30]} rotation={[0, 0, 0]} scale={1}   // group transform
/>
```

- **Frame mapping**: `local = (frame - startFrame) * rate + frameOffset`. Loop:
  `k = local mod L` (L = bakeOut - bakeIn), frames `fa = bakeIn + floor(k)`,
  `fb = bakeIn + (floor(k)+1 mod L)`, lerp by fract, seam wraps 239->bakeIn
  (frame 240 == frame 0, so 240 -> frame 0). Clamp: holds `[bakeIn, bakeOut-1]`.
  Integer film frames with default rate are exact baked frames (blend 0).
  Example Scene 2 spin beat (1.0–6.8 s = frames 60..204): `bakeIn={60} bakeOut={205} mode="loop"` (or `clamp`).
- **Zero per-frame allocation** in buffers: geometries/attributes preallocated once,
  updated in `useLayoutEffect` via typed arrays; one small loop-sample object per frame.
- **Loading**: `fetch` + `parseSimBinary` + `TextureLoader` under Remotion
  `delayRender/continueRender`; results cached per URL/fabric (also across frames in a
  page). On asset load the component calls R3F `advance()` once so ThreeCanvas's
  still frame redraws (ThreeCanvas only advances on Remotion frame changes).
  No async work per frame after load; `cancelRender` on load error.
- **Coordinates (drum-local, metres)**: origin = drum centre, axis = +Z, glass door
  at +Z, +Y up, +X = screen right from the door. Mapping from sim world (axis +X,
  gravity -Y, +Z lateral; glass door at +X): `local = (-sim.z, sim.y, sim.x)`
  (proper rotation, rotY -90deg). Water cell: `P = (rho sin a, -rho cos a, x)`,
  `rho = R - h`, `a = i*2pi/na`, `x = -hl + (j+0.5)*2hl/nx`.
- **Wiring into Scene 1**: mount where the drum centre sits in washer-local space
  (v4: `[0, 0.52, -0.30]`), inside the cabinet/tub group but **not** inside a
  rotating drum group (gravity + spin are baked; use `state.tubOffset` parent only):
  ```tsx
  <group position={[state.tubOffset[0], 0.52 + state.tubOffset[1], -0.30 + state.tubOffset[2]]}>
    <ClothWaterV5 frame={frame} startFrame={0} />
  </group>
  ```
  Lifters drawn by the component follow baked phi(frame) = `sampleLoop(...).drumAngle`
  (mod 2pi, shortest-arc between frames). To drive an external drum mesh from the
  same pose, load the bake with `parseSimBinary` + `sampleLoop` (exported from
  `simBinary.ts`) and use `sample.drumAngle`; `drumAngleOffset` rotates all sim
  content if the external drum has fixed rim/rib features to align.
- **Rendering**: 8 separate indexed `BufferGeometry` meshes from binary triangle
  indices (v2 pattern tee/trousers/rect meshes; v1 grid triangles); baked smooth
  vertex normals (fallback `computeSmoothNormals` exported but unused); double-sided
  `MeshPhysicalMaterial` with diffuse/normal/roughness maps, tint, sheen; per-frame
  vertex colours darken/cool by wetness (`WET_DARKEN`), mean wetness lowers roughness
  and raises sheen. v2 UVs used directly (x uvRepeat); v1 uses grid rest UVs.
  Garment -> fabric: blanket=fleece; bath_towel=terry; hand_towel=gingham;
  shirt_a/b + sweatshirt=jersey (cream / pale blue / sage tints); trousers=denim;
  small_towel=waffle (mustard).
- **Water**: dual-grid surface mesh (97x29 vertices, 96x28 quads, cyclic in alpha,
  closed at axial ends) at radius R - max(h, 0.4 mm), height/velocity bilinearly
  averaged from cell centres to cell corners, normals recomputed from the mesh
  (`cross(dP/dx, dP/dalpha)`, inward/up; v2 baked `wn` parsed but not needed).
  Material = `MeshPhysicalMaterial` transmission 0.9, ior 1.333, roughness 0.07,
  clearcoat, aqua attenuation, vertex-colour depth tint (pale film -> teal pool) and
  speed tint toward foam white (from u/v magnitude only). `onBeforeCompile` discards
  fragments where `aWaterDepth < 1.1 mm` (dry cells / hidden thin film). No custom
  post, no TAA/SSR/SSGI. Deterministic. Lifters: 3 metal ribs from binary
  R/halfLength/lifterHeight/lifterHalfThickness at `lifterBase[k] + phi`.

## v1 / v2 status

- **v2 (FCWAT002)** is the default: matches `sim/README.md` FCWAT002 layout; uses
  per-garment rest/UV/triangle tables + water normals (wn parsed; extra 12 B/cell).
  Verified against `sim/render_v2.py` on `cloth_water_v2.bin` (frame 0/120/239 sums
  of positions/normals/wetness/h/u/v/wn, seam 240==0, counts/flags) — OK.
- **v1 (FCWAT001)** supported as fallback/explicit: grid UVs, no water normals.
  Verified against `sim/legacy_v1/render_debug_v1.py` — OK. Rendered proof still OK.
- Parser handles the format's unpadded strings (payloads may be unaligned; aligned
  spans are zero-copy views, unaligned ones are copied once via DataView).
- `npx tsc --noEmit` (project tsconfig) exits 0.
- Proof stills (Remotion ANGLE stills of `ClothWaterProof`, proof drum shell only):
  `proof-v2-f90-door.png`, `proof-v2-f45-top.png`, `proof-v1-f90-door.png`.
  Render again: `node node_modules/@remotion/cli/remotion-cli.js still
  ../washing-machine-escape/src/film/v5/preview-entry.tsx ClothWaterProof <out.png>
  --frame=90 --props='{"cameraPreset":"door"}' --public-dir=../washing-machine-escape/public
  --gl=angle --overwrite` from `projects/remotion`.

## Honest limits / notes for manager

- **v2 bake quality**: per `sim/README.md` the FCWAT002 bake *fails several quality
  targets* (max particle speed 21.8 m/s, stretch p95 up to 50 %, self/inter-cloth
  particle penetration ~4-5 mm, wall clearance excursions, water CFL 8.6, 1.13 L
  clamped; loop closure edits 7.0–8.0 s). Playback fidelity is good; source physics
  is not yet production quality — decide whether to re-bake before Scene 1 lock.
- Water is a 2D depth-averaged sheet on the DRUM WALL (not a 3D pool volume): at
  rest it appears as water held on the wall/pooled at the bottom per the solver,
  not a horizontal free-surface pool in 3D; no droplets/spray particles/foam mesh.
  Thin-film caustics/refraction are approximated by transmission + tint only.
- Transmission adds a second opaque-pass render per frame in `WebGLRenderer`; not
  yet tested inside the v5 `PostPipeline`/EffectComposer/N8AO stack or behind the
  final washer glass door (proof canvas has no post, proof rim/backplate are
  stand-ins). Depth-of-field/bloom may alter glint look; tune `waterTransmission`
  and env intensity in the real set.
- Cloth grid still shows polygonal silhouettes/self-intersections in close-ups
  (v1 coarse grids; v2 pattern meshes finer but particle self-contact isn't exact).
- Wetness is ~0.93–0.98 for most of the loop, so per-vertex wet darkening is nearly
  uniform after ~3 s; dry-ish start frames show the contrast.
- Proof composition is NOT wired into `src/index.tsx` or `Film.tsx`; public dir must
  be pointed at `projects/washing-machine-escape/public` in Review-UI/Remotion
  (staticFile paths are `assets/sim/...` and `assets/cloth/...`).
