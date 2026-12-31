# Scene 06 — reveal-loop (43–52 s) — owner review notes

**Status: APPROVED_LOCKED (owner 2026-12-31).** Locked — no edits to this scene's look/config/source without an owner-recorded reopen. Silent draft; narrator/music/audio-master gates remain OPEN (not part of this scene lock).
History: CHANGES_REQUESTED (owner 2026-12-31) on the first v5 draft with quotes (1) "end position of the machine is not same as before"; (2) "movement of the human is not natural" — both fixed in the fix pass below and the refreshed clip earned `APPROVED_LOCKED`.
(v4 still `frame-1470-draft.png` remains in `stills/`.)
**Clip:** `scene-06.mp4` (540×960 silent draft, 270 frames, 9.00 s; film frames 1290–1559, 30 fps, 2.9 MB)
**Packet:** `craft-review/` (metrics.json, report.md, packet.png, tiles, series.json)
**Stills:** `stills/frame-{1290,1350,1380,1440,1470,1500,1530,1559}-v5-draft.png`; motion sheet `stills/motion-sheet-v5.png`.
**Timeline:** `timeline.json` (6A SC-06 OTS 43–47 s, 6B TR-04 pedestal up 47–51 s, 6C RG-03 settle to loop 51–52 s).

## v5 changes

- **Same locked v5 world as Scenes 1–5:** CC0 Poly Haven/ambientCG laundry room + Cycles v2 baked light (`LightingV5`, `SetV5.buildStaticSet`), locked film camera shots 9–11 (SC-06 OTS, TR-04 pedestal up, RG-03 settle ending exactly at the Scene 1 start pose) and full `machineStateAt` reveal pose: door opens 44–45.5 s, `spreadAmount` 0→1 over 45.5–49.5 s (resonance/rock and walk creep damped, washer walks back from `[-0.5, 0, 0.55]` to origin 47–51 s), door closes 49–50 s, `cutaway` 1→0.45 (48 s)→0 (51 s), `ownerAction` 0.8→0.2, `scuffAmount` 1.
- **Washer, door and cloth:** cutaway GLB (`topfrank-hero-cutaway.glb`, topfrank2013 CC-BY-4.0) with its hinged `WasherDoor` swung by `setWasherDoorOpen` (open 65° at 44–45.5 s, shut 49–50 s); transparent glass highlight disc fades out while the door is open and back in as it shuts; Blender 4.5 Cloth bake `FCBLT001` (`laundry_cache.bin`) tumbling in the drum, mapped 1× over the 9 s window (t 0.05→8.0 s, no wrap); dim warm interior fill. At t = 50 s (frame 1500, door shut) the cutaway model is swapped for the **full closed-door GLB** (`topfrank-hero-separated.glb`) with the door closed — the exact Scene 1 washer — so the last shot settles into the Scene 1 hook look; cloth and interior fill unmount with the swap.
- **Owner figure + scuff trail:** same MakeHuman CC0/MPFB2 figure (`OwnerV5`, ledger row `MH-owner_male_b`) and `ScuffTrailV5` as Scene 5. Scene 6 adds the `t > 43 s` path to `ownerPoseAtV5`: chase spot → over-the-shoulder spot → side spot at the pedestal two-shot, then turns to watch the washer return and leaves frame right before the closing RG-03 close-up. The locked Scene 5 path (t < 43 s) is unchanged.
- **Fix pass 2026-12-31 (owner CHANGES_REQUESTED):**
  - *End position:* `motion.ts` loop conform gated to t ≥ 51 s blends `rockX/rockZ`, `tubOffset` and the wrapped drum angle onto their frame-0 values, landing at `(RUNTIME_FRAMES-1)/FPS = 51.9667 s`. `loopstate.ts`: `max |f0 − f1559| = 0` on all machine fields, per-frame deltas monotone and < 0.001 in the last 35 frames. Lossless loop-end still vs Scene 1 frame 0: washer window (x190–430, y300–700) mean 0.087, max 32, 18 px > 12 (was mean 0.14+ and a visible silhouette shift); whole-frame mean 1.5834. Residual is the caption band (different text) and garden foliage AA from the sub-frame camera position.
  - *Human motion:* Scene 6 walk is now stepped in `OwnerV5.tsx`: 3 travel steps per walk (root moves only in the middle ~68 % of each slot and holds while a foot plants), each slot driving `thigh_l/r`, `calf_l/r`, `foot_l/r` (hip swing ±0.11 rad, swing knee flex 0.5 rad peaking mid-slot, swing ankle dorsiflexion, stance push-off roll), body bob 0.012 m, alternating arm counter-swing ±0.18 rad and spine weight lean. A short close-out step (0.35 s) swings the rear foot up beside the planted one while the root finishes the travel, then a 0.006 m settle dip. Walk windows 43.05–44.85 s (close to 45.20) and 45.45–46.95 s (close to 47.30); final watch-return turn 47.3–49.9 s; spots/rotations unchanged. Probes: max joint step 6.4°/frame (knee, 180 °/s), max root travel 0.0342 m/frame (1.03 m/s), max body turn 1.66°/frame (50 °/s), Scene 5→6 handoff f1289→f1290 0.03 mm, legs exactly 0 at rest and for all t < 43 s.
- **Code:** `src/film/v5/Scene06Set.tsx` (new); `Scene02Set.tsx` only exports existing constants/`makeGlassMaterial` (no behaviour change); `OwnerV5.tsx` Scene 6 path; `FilmV5.tsx` branches frames 1290–1559 to `Scene06Set`. `tsc` exit 0.
- **Locked-scene checks (after the fix pass):** Scene 2 f450 (clump, local 120) and Scene 5 f1080/f1185/f1289 (walk, local 0/105/209) re-rendered = pixel-identical to their locked references (max abs diff 0, 0 differing pixels; `lockdiff.py`). Scenes 1/3/4 do not render `OwnerV5` and their latest lockchecks remain unchanged (loop conform is gated to t ≥ 51 s, i.e. Scene 6 only).
- **Loop endpoint:** Scene 6 last frame (local 269, film 1559) rendered next to Scene 1 frame 0 = same framing, closed-door washer at origin, no cloth, no owner, no scuff trail; residual pixel diff is the caption change (last caption vs opening caption) and the sub-frame camera/rock delta, no geometry pop.

## Verified

- `craft_review.py` on the refreshed `scene-06.mp4` (270 frames, 540×960, 30 fps, 9.00 s): hook lit=True moving=True readable=True (luma 0.265, flat 0.129, colour 35.0, motion 0.0884); **0 dips / 0 flashes** over 270 frames. Seam 0.17318 is the shot 8→9 hard cut at 43 s, not a loop.
- Motion sheet: 43–47 s owner in right-foreground over-the-shoulder as the porthole door swings open on the tumbling laundry; 47–51 s pedestal up shows the owner beside the washer, drum visible through the open door, door closing as the cabinet walks back to the wall, closed-door washer at 50 s; 51–52 s RG-03 settles into the Scene 1 close-up with captions "It was never escaping… / …the culprit was the load, not a broken machine / Same washer, same wall, smooth and silent — right where it started."

## Known limits (honest, scope frozen 2026-12-31)

- Door open + closed-door restore is done on the topfrank model's hinged door; "cutaway" fade is the Scene 1 full GLB replacing the cutaway GLB at the shut-door frame rather than an animated side panel (the v5 cutaway is the opaque porthole glass removed, not a removed cabinet panel).
- Owner figure is a rigged mesh with a hand-keyed procedural walk (stepped root + thigh/knee/ankle cycle + arm swing + bob, no mocap clip, no lip-sync); in the OTS beat his head is cropped by the top of frame and much of his body sits at the right frame edge. Scene 5's locked owner path remains the original smooth slide (not touched).
- `spreadAmount` is carried by the state damping the rock/resonance and the washer walking back — the Blender cloth cache keeps its baked tumble (no literal re-laying of garments into a spread load); single welded washer mesh; no water surface/two-way fluid.
- Scuff trail shrinks away as the washer returns to origin (tied to the walk offset) rather than staying on the tiles.
- Draft silent; narrator/music/audio gates OPEN.

## Owner decision

**APPROVED_LOCKED (owner 2026-12-31)** after reviewing the refreshed `scene-06.mp4` + `craft-review/packet.png`. Scene 06 is locked; no edits to this scene's look/config/source without an owner-recorded reopen. Scope per owner 2026-12-31: current quality is enough; no further research or asset-sourcing rounds.
