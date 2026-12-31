# Scene 04 — resonance (28–36 s) — owner review notes

**Status: APPROVED_LOCKED by the owner 2026-12-31 (v5, locked — no edits to this scene's look).**
(v4 stills `frame-0960-draft.png`, `frame-960-draft.png` remain in `stills/`.)
**Clip:** `scene-04.mp4` (540×960 silent draft, 240 frames, 8.00 s; film frames 840–1079, 30 fps)
**Packet:** `craft-review/` (metrics.json, report.md, packet.png, tiles, series.json)
**Stills:** `stills/frame-{0840,0900,0960,0990,1020,1050,1079}-v5-draft.png`; motion sheet `stills/motion-sheet-v5.png`.
**Timeline:** `timeline.json` (4A telephoto locked 28–32 s, 4B Dutch roll 32–36 s).

## v5 changes

- **Same locked v5 world as Scenes 1–3:** CC0 Poly Haven/ambientCG laundry room + Cycles v2 baked light (`LightingV5`, `SetV5.buildStaticSet`), locked film camera and captions, full `machineStateAt` pose — the resonance window: rock amplitude peaks (`resonanceAmp`), creep offset `state.position/rotationY` grows (`walkAmt` 0.32→0.52).
- **Cutaway washer + cloth:** reuses the exact Scene 2/3 cutaway GLB (`topfrank-hero-cutaway.glb`, topfrank2013 CC-BY-4.0, opaque porthole glass removed), transparent glass highlight disc, dim warm interior point light, and the Blender 4.5 Cloth bake `FCBLT001` (`public/assets/sim/laundry_cache.bin`, 4 garments / 4,048 verts) sampled deterministically in the model drum. Scene 4 maps the 8 s cache once at 1× (t = 0.05→8.0 s; no wrap).
- **Camera (locked from `camera.ts`):** shot 6 OP-07 telephoto locked (fov 34, z 2.6, near-static x drift −0.08→0.08) at 28–32 s — the cabinet, cutaway porthole and tumbling laundry fill the frame and visibly rock; shot 7 RT-04 Dutch roll at 32–36 s — the whole room tilts to −24° at 35.5 s and eases back to −10° by 36 s while the camera pushes in (z 2.55→2.0, fov 95) with the washer rocking/creeping in frame.
- **Code:** new `src/film/v5/Scene04Set.tsx` (thin wrapper around `Scene02Set` with window `startFrame=840, sceneFrames=240, t0=0.05, t1=8.0`); `FilmV5.tsx` branches frames 840–1079 to `Scene04Set` (Scene 1 tree and Scene 2/3 branches unchanged). `tsc` exit 0.
- **Locked-scene checks:** Scene 1 frame 30, Scene 2 frame 450 and Scene 3 frame 720 re-rendered after the edits = pixel-identical to locked stills (max abs diff 0 each).

## Verified

- `craft_review.py` on `scene-04.mp4`: hook lit=True moving=True readable=True (luma 0.331, flat 0.131, colour 41.0, motion 0.1005); **0 dips / 0 flashes** over 240 frames. Seam metric 0.161 is the intended telephoto→Dutch shot change, not a loop.
- Motion sheet: 28–32 s telephoto shows the cutaway porthole with wet laundry turning and the cabinet rocking; 32–36 s Dutch roll tilts the room with window light and caption.

## Known limits (honest, scope frozen 2026-12-31)

- Single welded washer mesh: no separate spinning/off-centre tub or drum ring; "the shake peaks" is carried by the rising rock of the whole cabinet, the tumbling wet laundry and narration/captions.
- Cloth cache = 4 tumbling garments (not a pinned lump); no per-vertex wetness; no water surface/two-way fluid; model drum lifters static while cloth rotates.
- Scene 4 restarts the cache at t = 0.05 s (cache is 8 s and not loop-closed); across the 28 s camera blend the laundry phase resets.
- Draft silent; narrator/music/audio gates OPEN.

## Owner decision requested

Watch `scene-04.mp4` + `craft-review/packet.png`. Reply `APPROVED_LOCKED` (then Scene 5) or `CHANGES_REQUESTED` with the biggest visible issue. Scope per owner 2026-12-31: current quality is enough; no further research or asset-sourcing rounds.
