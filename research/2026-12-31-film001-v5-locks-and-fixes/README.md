# Film 001 v5 — all scenes locked + Scene 6 fix pass (2026-12-31)

**Status:** All 6 scenes `APPROVED_LOCKED` (v5, owner verdicts 2026-12-31). This addendum
supersedes the "Scene 1 pending / full film still needs integration" lines in
`../2026-12-30-realistic-picture-assets-bake-cloth/README.md`. No new research was done for
this note (owner scope freeze 2026-12-31: current quality is enough, no more research rounds)
— it records work completed the same day so the transfer package is self-contained.

## What shipped (v5, locked)

Shared world for all scenes: human-made CC0/CC-BY room kit (Poly Haven / ambientCG), topfrank2013
washer (CC-BY-4.0, Francesco Coldesina — required credit in `washerAssets.ts` /
`visual-asset-ledger.csv`), offline Cycles v2 path-traced bake sampled in Three.js/Remotion,
Blender 4.5 Cloth bake `FCBLT001` (`laundry_cache.bin`, 4 garments) inside the drum,
MakeHuman CC0/MPFB2 owner figure (`owner_male_b.glb`, ledger row `MH-owner_male_b`).

| Scene | Range | Integration | Owner verdict |
|---|---|---|---|
| 01 escape-hook | 0–11 s | Welded washer normalized 0.85 m, split closed-door hinge, Cycles v2 bake, ExposureLock fix | APPROVED_LOCKED ("ok this looks good") |
| 02 clump | 11–20 s | Cutaway GLB (opaque porthole glass removed in Blender), glass highlight disc, cloth in drum, interior fill | APPROVED_LOCKED |
| 03 orbit-tug | 20–28 s | Same cutaway + cloth 1× over 8 s; camera shots 4 (truck) + 5 (high-angle cheat) | APPROVED_LOCKED |
| 04 resonance | 28–36 s | Same cutaway + cloth 1× over 8 s; shots 6 (telephoto) + 7 (Dutch roll −24°→−10°) | APPROVED_LOCKED |
| 05 walk | 36–43 s | Cutaway + cloth 1× over 7 s + owner figure (lean-in via `ownerAction`) + scuff trail; shot 8 truck + low counter-pan | APPROVED_LOCKED |
| 06 reveal-loop | 43–52 s | Door opens 44–45.5 s, spread 45.5–49.5 s, washer walks back 47–51 s, door closes 49–50 s, full closed-door GLB swap at 50 s; shots 9–11 | APPROVED_LOCKED after fix pass (below) |

## Scene 6 fix pass (owner CHANGES_REQUESTED → APPROVED_LOCKED, same day)

Owner quotes on the first v5 draft: (1) "end position of the machine is not same as before";
(2) "movement of the human is not natural".

1. **Loop endpoint (machine position).** `motion.ts` loop conform, gated to t ≥ 51 s, blends
   `rockX/rockZ`, tub offset and wrapped drum angle onto their frame-0 values, landing at
   51.9667 s. Evidence: `loopstate.ts` probe — `max |f0 − f1559| = 0` on all machine fields,
   per-frame deltas < 0.001 in the last 35 frames. Lossless still diff vs Scene 1 frame 0:
   washer window mean 0.087, max 32, 18 px > 12; residual = caption text band + garden
   foliage AA (sub-frame camera), not geometry.
2. **Human motion.** Scene 6 owner path in `OwnerV5.tsx` rebuilt as a stepped walk:
   3 travel steps + 0.35 s closing step per walk, root moves only mid-slot and holds while a
   foot plants; `thigh_l/r`, `calf_l/r`, `foot_l/r` leg cycle (hip ±0.11 rad, swing knee flex
   0.5 rad, ankle dorsiflexion/push-off roll), body bob 0.012 m, arm counter-swing ±0.18 rad,
   spine weight lean, 0.006 m settle dip. Walk windows 43.05–44.85 s and 45.45–46.95 s;
   watch-return turn 47.3–49.9 s; spots/rotations unchanged. Evidence: max joint step
   6.4°/frame (knee ≈180 °/s), max root travel 1.03 m/s, max body turn 1.66°/frame (50 °/s),
   Scene 5→6 handoff f1289→f1290 = 0.03 mm, leg angles exactly 0 at rest and for all t < 43 s.
   Bugs caught and fixed during the pass: knee flex initially on the wrong leg; close-out step
   caused a 1-frame 6.8° body swivel (progress now continuous).
3. **Locked-scene safety.** After the edits, Scene 2 f450 and Scene 5 f1080/f1185/f1289
   re-rendered pixel-identical to locked references (`lockdiff.py`: max abs diff 0, 0 differing
   pixels). The loop conform is gated to Scene 6 (t ≥ 51 s); the Scene 5 owner branch
   (t < 43 s) is byte-identical.
4. **Craft review (refreshed clip):** lit/moving/readable True (luma 0.265, flat 0.129,
   colour 35.0, motion 0.0884), 0 dips / 0 flashes over 270 frames; seam 0.173 = shot 8→9 cut.

## Known limits carried into the lock (owner accepted)

Door "cutaway" restore is a GLB swap at the shut-door frame; cloth keeps its baked tumble
(no literal re-laying into a spread load); owner walk is procedural (no mocap/lip-sync),
head cropped in the OTS beat; scuff trail shrinks with the walk offset; no free sink
basin/faucet asset was ever found.

## Still OPEN (finishing, done on the other laptop)

- Human narrator: name/approval/licence missing; voice recording + caption/timing conform after real voice.
- Owner music choice + audition scores/sign-off (`OWNER-CHOICE.md`); sound licence ledger rows.
- Audio-master gate `scripts/finish.py --audio`.
- Final full-res render: draft clips are 540×960 (`--scale=0.5`); composition is 1080×1920@30 fps,
  render at scale 1 from `projects/remotion` with `--public-dir=..\..\public` (shared repo-root kit).

## Artefacts

- **Reusable recipe for future films:** `../2026-12-31-realistic-picture-pipeline-reuse.md` (models/assets, light bake → Three.js, Blender Cloth, owner walk + loop seam, commands, §1.1 asset restore via `scripts/fetch_assets.py` + root `assets-manifest.json`). Linked from `AGENTS.md` "Start here", `docs/06`, `docs/18` and `skills/ordinary-mystery-short`.
- **Runtime assets are shared at repo root** (`public/assets/`, gitignored, 222 MB): `python scripts/fetch_assets.py` restores/verifies 135 files from the committed root `assets-manifest.json` (108 Poly Haven URLs + 15 cloth resizes auto-download; 12 derived bake outputs print their `bake/` recipes; legacy `projects/*/public/assets/` copies are adopted automatically). Local staging kit, sim, bake outputs and proof scratch deleted; small provenance manifests kept in `projects/washing-machine-escape/research/asset-manifests/`.
- **Project how-to docs copied here:** `docs/bake-lighting-README.md`, `docs/bake-cloth-README.md`, `docs/README-set.md`, `docs/README-cloth-README.md`
- Verdicts: `projects/washing-machine-escape/review/review-log.csv`, `review/status.md`
- Per-scene: `review/scene-0X-*/{NOTES.md, timeline.json, craft-review/, stills/, scene-0X.mp4}`
- Probes: `review/v5-plan/{loopstate.ts, ownersteps.ts, ownerlegs.ts, legjumps.ts, turnprobe.ts, lockdiff.py, loopdiff.py}`
- Approach notes: `projects/washing-machine-escape/research/approach-{assets,lighting,cloth-water}.md`
- Predecessor research: `../2026-12-30-realistic-picture-assets-bake-cloth/README.md`
- Transfer-zip exclusions (kept on origin PC): `projects/washing-machine-escape/assets/` (2.7 GB
  downloaded staging kit), `sim/` (rejected Rust XPBD solver), `bake/` caches,
  `review/v5-plan/` heavy proof binaries, all `node_modules/`. Runtime-complete set is `public/`.
