# Scene 03 — orbit-tug (20–28 s) — owner review notes

**Status: APPROVED_LOCKED by the owner 2026-12-31 (v5, locked — no edits to this scene's look).**
(v4 stills `frame-0660-draft.png`, `frame-0780-draft.png` remain in `stills/`.)
**Clip:** `scene-03.mp4` (540×960 silent draft, 240 frames, 8.00 s; film frames 600–839, 30 fps)
**Packet:** `craft-review/` (metrics.json, report.md, packet.png, tiles, series.json)
**Stills:** `stills/frame-{0600,0660,0720,0780,0839}-v5-draft.png`; motion sheet `stills/motion-sheet-v5.png`.
**Timeline:** `timeline.json` (3A truck 20–24 s, 3B high-angle cheat 24–28 s).

## v5 changes

- **Same locked v5 world as Scene 1 / Scene 2:** CC0 Poly Haven/ambientCG laundry room + Cycles v2 baked light (`LightingV5`, `SetV5.buildStaticSet`), locked film camera and captions (`camera.ts`, `captions.ts`), full `machineStateAt` pose — the washer rocks with `state.rockX/rockZ` (rising with speed) and drifts with the creep offset `state.position/rotationY` (× `walkAmt` 0.22→0.32 over the scene).
- **Cutaway washer + cloth:** reuses the exact Scene 2 cutaway GLB (`topfrank-hero-cutaway.glb`, topfrank2013 CC-BY-4.0, opaque porthole glass removed), transparent glass highlight disc, dim warm interior point light, and the Blender 4.5 Cloth bake `FCBLT001` (`public/assets/sim/laundry_cache.bin`, 4 garments / 4,048 verts) sampled deterministically in the model drum. Scene 3 maps the 8 s cache once at 1× (t = 0.05→8.0 s over 8 s; no wrap) — the wet laundry turns inside the drum through the porthole during the truck and the whole cabinet is seen rocking from high above in the second half.
- **Code:** new `src/film/v5/Scene03Set.tsx` (thin wrapper around `Scene02Set`); `Scene02Set.tsx` gained optional window props (`startFrame/sceneFrames/t0/t1`) with the Scene 2 defaults unchanged; `FilmV5.tsx` branches frames 600–839 to `Scene03Set` (Scene 1 tree unchanged). `tsc` exit 0.
- **Locked-scene checks:** Scene 2 frame 450 re-rendered before/after = pixel-identical (max abs diff 0); Scene 1 frame 30 = pixel-identical to the locked still (max abs diff 0).

## Verified

- `craft_review.py` on `scene-03.mp4`: hook lit=True moving=True readable=True (luma 0.439, flat 0.041, colour 42.2, motion 0.1216); **0 dips / 0 flashes** over 240 frames.
- Motion sheet: 20–24 s parallax truck shows the cutaway porthole with laundry turning while the cabinet rocks; 24–28 s high-angle cheat shows the whole washer with window light patches and caption.

## Known limits (honest, scope frozen 2026-12-31)

- The washer is one welded cabinet mesh (plus hinged door): there is **no separate spinning/off-centre tub or drum ring** and no dollhouse cutaway of the cabinet top in v5 — the "off-centre rotating weight tugging the drum/tub" is carried by the tumbling wet laundry visible through the porthole, the rising rock of the whole cabinet, and narration/captions.
- Cloth cache = 4 tumbling garments (not a single pinned eccentric lump); no per-vertex wetness; no water surface/two-way fluid; model drum lifters static while cloth rotates.
- From the high angle the porthole interior is mostly hidden by the door frame (as on a real closed front-loader).
- Cache stretch is 1× for this 8 s scene; the cache is not loop-closed, so Scene 3→4 cuts rather than wraps.
- Draft silent; narrator/music/audio gates OPEN.

## Owner decision requested

Watch `scene-03.mp4` + `craft-review/packet.png`. Reply `APPROVED_LOCKED` (then Scene 4) or `CHANGES_REQUESTED` with the biggest visible issue. Scope per owner 2026-12-31: current quality is enough; no further research or asset-sourcing rounds.
