# Scene 05 — walk (36–43 s) — owner review notes

**Status: APPROVED_LOCKED by the owner 2026-12-31 (v5, locked — no edits to this scene's look).**
(v4 stills `frame-1200-draft.png`, `frame-1290-draft.png` remain in `stills/`.)
**Clip:** `scene-05.mp4` (540×960 silent draft, 210 frames, 7.00 s; film frames 1080–1289, 30 fps, 2 MB)
**Packet:** `craft-review/` (metrics.json, report.md, packet.png, tiles, series.json)
**Stills:** `stills/frame-{1080,1140,1185,1200,1260,1289}-v5-draft.png`; motion sheet `stills/motion-sheet-v5.png`.
**Timeline:** `timeline.json` (5A truck + low counter-pan, roll settles −10°→0° over 36–38 s).

## v5 changes

- **Same locked v5 world as Scenes 1–4:** CC0 Poly Haven/ambientCG laundry room + Cycles v2 baked light (`LightingV5`, `SetV5.buildStaticSet`), locked film camera shot 8 (TR-03 truck x −1.05→1.05 at z 2.45 + AN-05 low counter-pan, fov 100, roll settling −10°→0°), full `machineStateAt` pose — `walkAmt` 0.52→1.0 (washer creeps out offset / rotationY −0.18), rock from resonance + speed, `ownerAction` 0.35→1.0, `scuffAmount` 0.35→1.0.
- **Washer + cloth:** reuses the locked Scene 2/3/4 cutaway GLB (`topfrank-hero-cutaway.glb`, topfrank2013 CC-BY-4.0) + transparent glass highlight disc + dim warm interior light + Blender 4.5 Cloth bake `FCBLT001` (`laundry_cache.bin`), mapped 1× over the 7 s scene (t 0.05→7.05 s, no wrap).
- **Owner figure (new):** MakeHuman CC0 system assets + MPFB2 generated male (`owner_male_b.glb`, 13.5 MB in `public/assets/character/`; ledger row `MH-owner_male_b` — MakeHuman CC0 packs + MPFB2 CC0 output; plain white tee + jeans + sneakers + short hair, 53-bone rig, zero morphs, 9 embedded textures). A-pose flattened to a standing/leaning pose (arms down at the sides, slight elbow bend, torso lean and small right-arm reach driven by `ownerAction`), staged on the free floor right of the washer watching it then stepping in; casts/receives shadows. No animation clip — pose is a pure function of film time.
- **Scuff trail (new):** two rows of dark drag streaks (`ScuffTrailV5`) revealed along the walked path by `scuffAmount`, lying on the tile floor behind the creeping cabinet.
- **Code:** `src/film/v5/OwnerV5.tsx`, `ScuffTrailV5.tsx`, `Scene05Set.tsx` (thin wrapper over `Scene02Set` with `startFrame=1080, sceneFrames=210, t0=0.05, t1=7.05, showOwner, showScuff`); `Scene02Set` gained optional `motion`/`showOwner`/`showScuff`/`extraPreload` props default off; `FilmV5.tsx` branches frames 1080–1289 to `Scene05Set`. `tsc` exit 0.
- **Locked-scene checks:** Scenes 1–4 re-rendered after shared-module edits = pixel-identical to their locked stills (frame 30, 450, 720, 1050 max abs diff 0 each).

## Verified

- `craft_review.py` on `scene-05.mp4`: hook lit=True moving=True readable=True (luma 0.238, flat 0.084, colour 33.1, motion 0.0774); **0 dips / 0 flashes** over 210 frames. Seam 0.109 is the truck/counter-pan move, not a loop.
- Motion sheet: low truck across the terracotta grout grid with sun patches; cutaway washer creeps/tilts while the owner leans toward it and the captions read "The rocking / unloads / in turn; / when the sideways / tug beats friction, / the machine creeps walk, / by walk / across the tiles."

## Known limits (honest, scope frozen 2026-12-31)

- Owner figure is a posed rigged mesh with no keyframed animation (no walk cycle / no lip sync); hands sit slightly forward as a "leaning in" read; starts at the right frame edge as the truck opens.
- Single welded washer mesh: no separate spinning tub; cloth = 4 tumbling garments; no water surface/two-way fluid; cache not loop-closed.
- Scuff trail is floor planes (reads as dark drag streaks on the terracotta) rather than geometry displacement.
- Draft silent; narrator/music/audio gates OPEN.

## Owner decision requested

Watch `scene-05.mp4` + `craft-review/packet.png`. Reply `APPROVED_LOCKED` (then Scene 6) or `CHANGES_REQUESTED` with the biggest visible issue. Scope per owner 2026-12-31: current quality is enough; no further research or asset-sourcing rounds.
