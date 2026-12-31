# Scene 02 — clump (11–20 s) — owner review notes

**Status: APPROVED_LOCKED by the owner 2026-12-31 (v5, locked — no edits to this scene's look).**
(v4 and earlier superseded by the v5 rebuild; v4 stills remain in `stills/frame-*-draft.png`, motion sheet `motion/f-*.png`.)
**Clip:** `scene-02.mp4` (540×960 silent draft, 270 frames, 9.00 s; frames 330–599 of the film, 30 fps)
**Packet:** `craft-review/` (metrics.json, report.md, packet.png, tiles, series.json)
**Stills:** `stills/frame-{0330,0390,0450,0510,0570,0599}-v5-draft.png`; motion sheet `stills/motion-sheet-v5.png`.
**Timeline:** `timeline.json` (single shot 11–20 s).

## v5 changes

- **Same v5 world as locked Scene 1:** real CC0 Poly Haven/ambientCG laundry room + Cycles v2 baked lighting (`LightingV5`, `SetV5.buildStaticSet`), same camera (`camera.ts` shot 3 CM-03 frame-in-frame dolly 11–20 s, focus rack glass→laundry 16–18 s), same captions and washer rock motion (`motion.ts`).
- **Washer cutaway:** derived CC-BY-4.0 topfrank2013 GLB `topfrank-hero-cutaway.glb` (built by `bake/washer/make_cutaway.py`) — the two opaque porthole glass parts (fixed 4 mm disc in the cabinet, 100 mm door bowl lens) are removed so the model's own perforated drum / lifters / blue gasket interior is visible through the closed door ring. Same hinge, drawer, dials, handle, closed door pose.
- **Porthole glass:** thin `MeshPhysicalMaterial` disc at the original fixed-glass plane (radius 0.1375 m) with a deterministic canvas highlight (diagonal streaks + edge sheen), clearcoat/env reflection; `renderOrder` after cloth.
- **Cloth:** Blender 4.5.9 Cloth bake `FCBLT001` (`public/assets/sim/laundry_cache.bin`, 29.4 MB, 4 pattern garments: blanket/fleece, bath towel/terry, trousers/denim, shirt/jersey; 4,048 verts, 301 frames = 2 s pre-roll + 8 s tumble). `src/film/v5/blenderCloth.ts` + `ClothBlenderV5.tsx` sample the cache deterministically; mapped linearly across the scene t=0.05→8.0 s (8/9 rate, no wrap/seam pop), scaled 0.20/0.24 into the model drum at local `[-0.16, 0.469, 0]`. Real cloth physics baked offline (no scripted garment motion, no in-browser sim); CC0 fabric PBR maps from `public/assets/cloth/*`.
- **Interior light:** one dim warm point light (intensity 0.022, distance 0.6) inside the drum so the laundry reads through the glass under the v2 exposure calibration.
- **Code:** new `src/film/v5/{blenderCloth.ts, ClothBlenderV5.tsx, Scene02Set.tsx}`; `SetV5.tsx` only gained `export` on `buildStaticSet`; `FilmV5.tsx` branches frames 330–599 to `Scene02Set` (Scene 1 tree unchanged). `tsc` exit 0.
- **Locked Scene 1 check:** re-rendered frame 30 after these changes; pixel-identical to `review/scene-01-escape-hook/stills/frame-030-v5-draft.png` (max abs diff 0).

## Verified

- `craft_review.py` on `scene-02.mp4`: hook lit=True moving=True readable=True (luma 0.401, flat 0.073, colour 42.1, motion 0.0195); **0 dips / 0 flashes** over 270 frames. No multi-frame exposure reset bug.
- Motion sheet shows the cloth carried up the drum side and tumbling continuously; camera pushes smoothly from full washer to porthole frame-in-frame.

## Known limits (honest, scope frozen 2026-12-31)

- Cloth is 4 garments tumbling together from the Blender proof cache — not a single heavy blanket plastered on one side with the rest tumbling around it. No per-vertex wetness (uniform wet material); no water surface/free fluid — wet look + physics use material gloss/darkening and drag/buoyancy proxies.
- The model's perforated drum/lifters are static geometry in the single atlas mesh; the cloth cache has its own rotating lifters, so cloth can pass through a model lifter at some angles.
- The porthole is a cutaway hole + transparent highlight disc (no refraction/real glass thickness); the model's grey door-latch square stays on the right of the porthole.
- 8 s cache is stretched over the 9 s scene (rate 8/9); loop not closed so Scene 2→3 will cut, not wrap.
- Draft silent; narrator/music/audio gates OPEN.

## Owner decision requested

Watch `scene-02.mp4` + `craft-review/packet.png`. Reply `APPROVED_LOCKED` (then Scene 3 packet) or `CHANGES_REQUESTED` with the biggest visible issue. Scope per owner 2026-12-31: current quality is enough; no further research or asset-sourcing rounds.
