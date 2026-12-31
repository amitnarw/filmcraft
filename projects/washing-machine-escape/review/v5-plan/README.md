# Film 001 v5 rebuild plan — owner decisions (2026-12-30)

Owner verdict on v4: **CHANGES_REQUESTED** (recorded in `review/review-log.csv`).

## Locked direction

1. **Assets first.** Stop hand-modelling static objects. Use ready-made, human-made, high-quality CC0/CC-BY assets only: free, publicly downloadable, no login-gated or paid files, no AI-generated assets. Manager selects on quality and cutaway/rig readiness; licence/provenance ledger is mandatory (`visual-asset-ledger.csv`). Show previews/proof stills to the owner.
2. **Baked path-traced lighting.** Offline Cycles (free Blender LTS) bakes daylight/window light transport from the actual room. Final frames remain Three.js/Remotion. No TAA/SSR/SSGI in realtime. Blender is an offline conversion/bake tool only.
3. **Real cloth + water simulation.** Replace rigid garment masses. Evaluate existing open-source simulators first; bake deterministic vertex frames + water state offline; Three.js samples cached frames. Clumping/lifting/dropping/plastering must emerge from physics.
4. **Proof gates before a new scene packet:**
   - asset shortlists + chosen kit (washer, room/props/materials, character/garments)
   - Cycles target vs Three.js baked-light proof still
   - 6–8 s cloth+water proof clip with deformation/wireframe evidence
   - only then Scene 1 v5 packet; remaining scenes inherit the kit.

## Wave 1 workstreams (parallel)

| Workstream | Owner outputs |
|---|---|
| Washer asset scout | `review/v5-plan/asset-shortlist-washer.md`, `assets/staging/washer/` |
| Room/props/material scout | `review/v5-plan/asset-shortlist-room.md`, `assets/staging/room/` |
| Character/garment scout | `review/v5-plan/asset-shortlist-character.md`, `assets/staging/character/` |
| Cloth+water solver proof | `sim/`, `review/v5-plan/cloth-water-proof/`, `research/approach-cloth-water.md` |
| Lighting bake proof | `bake/lighting/`, `review/v5-plan/lighting-proof/`, `research/approach-lighting.md` |

## Non-negotiable guardrails

- Final picture = Three.js inside Remotion; 1080×1920, 30 fps, 1560 frames; story/script v2 and shot plan remain unchanged unless owner asks.
- No AI image/video/mesh generation; no paid assets/APIs; no copied photos.
- Owner gates, human narrator and music gates unchanged.
- Frame-pure Remotion: all animation/camera/baked samples are deterministic functions of frame; loop seam 1560 == 0 must be verified after integration.
