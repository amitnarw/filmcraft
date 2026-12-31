# Approach — cloth + water simulation (v5 rebuild)

**Owner decision (2026-12-30):** clothes still read as rocks; need real cloth moving in water, proper physics, not scripted fake motion. High-quality realistic simulation; final picture stays Three.js/Remotion with deterministic baked frames.

## Wheel check (existing before building)

- v4 `src/film/motion.ts` garment sim = precomputed rigid garment mass poses (carry/drop/pin), rejected by owner. Not reused.
- Existing project assets/code: no physics engine, no cloth or fluid code anywhere in `projects/washing-machine-escape/`. Everything under `sim/` is new.
- Toolchain verified on this machine (2026-12-30): `cargo 1.100.1`, `rustc 1.100.1`, Git 2.49, Python 3.13 with numpy 2.3 / Pillow 13, FFmpeg on PATH. No C/C++ compiler on the box (rules out CMake/C++ solvers).
- crates.io reachable; crate downloads are free (no account, no paid API). Crates actually pulled: `glam 0.33.12` (MIT/Apache-2.0, transitive), `libm 0.2.16` (MIT).

## Open-source solver candidates evaluated (source + licence checked)

| Candidate | Source / licence | What it gives | Why chosen / rejected |
|---|---|---|---|
| **rapier-cloth-core 0.4.0** (botrail/rapier-cloth, crates.io 2026-12-08) | crates.io `rapier-cloth-core`; GitHub `botrail/rapier-cloth`; **MIT**; deps: glam only | Engine-independent CPU XPBD cloth: fixed triangle mesh, area-based masses, edge-length + signed-dihedral bending, pins, **per-particle external force**, **`ContactSource` plane-contact interface with friction + moving-surface velocity**, opt-in discrete **self-collision** | **CHOSEN for the cloth solve.** Compiles with installed Rust 1.100.1, no C++ needed, small API. Its documented gaps (no cloth-to-cloth collision, no fluid, no rigid shapes) are the parts supplied by our own `ContactSource` + water module. Vendor patch: minimax `fast_atan2` in `constraints/bend.rs` (Windows std trig measured ~450 ns/call, ~10 ns for the polynomial; dihedral angles run per hinge per iteration). MIT licence kept in the vendored folder. |
| rapier-cloth 0.4.0 (Rapier 3D bridge) | same repo, **MIT**; pulls `rapier3d 0.34` | Adds Rapier rigid colliders/kinematic bodies and attachment grasps | Rejected: drum + lifters are analytic kinematic shapes (plane contacts via `ContactSource`), cloth–cloth and water coupling are not covered by the bridge; Rapier would add weight without solving the missing physics. |
| Rapier 3D 0.36.1 soft-bodies / deformable | `dimforge/rapier`, **Apache-2.0** | Volumetric FEM-style deformables for rigid-attached objects | Rejected: no thin-sheet bending/self-contact cloth model; sheet dynamics and our contact source are needed anyway. |
| libWetCloth (nepluno/libwetcloth, SIGGRAPH 2018) | GitHub `nepluno/libwetcloth`, **MPL-2.0**, C++/CMake, deps Eigen/TBB/libIGL/AntTweakBar/FreeGLUT | Affine-PIC liquid + mixture-theory wet cloth two-way coupling | Rejected on build feasibility: **no C++ compiler on this machine**, legacy GUI app, heavy vendored deps, file-level MPL copyleft. Time-boxed out. |
| Muslin (opencodepers/muslin, v2.1.0) | GitHub `opencodepers/muslin`, **MIT**, Rust/egui | Garment pattern drafting / sewing / avatar drape studio, layered collision | Rejected: design application, not an embeddable solver for a rotating drum; no water model, no coupling API. |
| simbiguity-rivers 0.6.0 (crates.io) | **MIT OR Apache-2.0**, 23 downloads, 2026-12-26 | 2D river/flood shallow water, Audusse reconstruction + HLL + Manning | Checked for water reuse; rejected: river-grid API, no moving-wall drag, periodic drum bed or momentum-source hooks documented; own 2D SWE is ~350 lines. |
| pravash 1.3.0 (crates.io) | **GPL-3.0-only** | generic SPH/fluid helpers | Rejected: GPL-3.0-only is a poor fit for a commercial short; no wet-cloth coupling. |

## What was built (free/open-source only)

- **Cloth engine:** vendored `rapier-cloth-core 0.4.0` (MIT) — XPBD stretch + dihedral bending + optional self-collision.
- **Our modules in `projects/washing-machine-escape/sim/src/`:**
  - `SimContacts` via the crate's `ContactSource`: analytic cylinder wall + rotating end wall/fixed glass + 3 rotating ribs (36 mm × 12 mm, 120° apart, rigid ω×r surface velocity, wetness-scaled friction) + spatial-hash particle contacts between the 8 garments.
  - `water.rs`: shallow-water heightfield on the rotating inner wall (96×28 FV grid, periodic α, HLL + Audusse hydrostatic reconstruction over z_b=−R cos α, moving-wall/lifter Manning drag, locked thin film, light momentum diffusion).
  - Coupling: per-vertex submerged fraction → buoyancy on solid+absorbed volume, absorbed-water weight, implicit anisotropic drag, wetting/drying; cloth displaced volume (0.35×ΔV, wide stencil, clamped) + drip feed the water. Drag-momentum reaction was tested and removed (explicit staggered feedback unstable at this grid).
  - Deterministic bake: 30 fps × 240 frames + seam frame (241), 8 substeps/frame (1/240 s), 5 XPBD iterations, 4 water substeps, 2 s pre-roll, periodic forcing = exactly 8 drum turns / 8 s, loop-closure window 7.0–8.0 s (compliant guide targets → hard pin on the last substep; water relaxation + snap). Binary format `FCWAT001`; metrics JSON; Python/PIL software proof renderer.
- **Not used:** paid APIs, AI models, scripted garment poses/pins, rigid garment motion, SSR/SSGI/TAA. Final Remotion picture stays frame-pure Three.js sampling baked frames; `src/film/` untouched.

## Proof result (2026-12-30)

Proof folder: `projects/washing-machine-escape/review/v5-plan/cloth-water-proof/`

- `clip_proof.mp4` — 8.0 s, 30 fps, 960×720 looped clip with water surface, 2D cross-section + unwrapped depth insets and wetness bars.
- `contact_sheet.png` — 8 shaded key frames (0 / 1.5 / 3.0 / 4.0 / 5.0 / 5.67 / 6.5 / 7.5 s).
- `still_front_f*.png` (1280×960 key stills), `still_closeup_f*.png` (macro), `still_top_f150.png`, `wire_f*.png`, `wire_sheet.png` (actual grid deformation).
- `cloth_water.bin` (21.7 MB, FCWAT001), `metrics.json` (per-frame metrics, seam, summary).
- Rebuild: `sim/README.md` (commands, timings, binary format, Three.js sampling notes, limits).

Key verified numbers: bake 53 s single-thread; seam frame 240 vs 0 = 0.0 for positions/normals/wetness/water h/u and 0 rad drum phase; second full bake byte-identical (SHA-256 `f56758f7…caf`); max particle speed 3.97 m/s (4.0 numeric cap); max wet KE 3.34 J; wetness 0.93–0.98 at 3 s; 174.7 g absorbed water at frame 0 → ~216 g at spin; water 3.97–4.35 L, hmax 0.091 m, max water speed 3.61 m/s; no NaN / solver failure.

Honest limits (fuller list in `sim/README.md`): per-cloth self-collision disabled (crate's experimental mode threw `InitialSelfIntersection` on the blanket in pre-roll → some single-cloth self-intersections and faceted close-ups); coarse 20 mm cloth grids, rectangular garments; cloth–cloth is particle-based sequential collision with 2 neighbours → transient overlap, stretch outliers (abs max 0.67, p95 ≤ 0.137) and 4.0 m/s velocity cap + extra damping as numerical stabilisers at peak spin; wall clearance worst transient −8.3 mm at frame 146 (208/241 frames ≥ −5 mm); shallow-water is 2D depth-averaged on the wall (no radial flow/droplets/co-rotating annulus; local CFL 3.4, 0.19 L clamped at spin phase; lifters are rough moving vane gates), drag reaction momentum omitted; last 1.0 s is loop closure (guide targets at τ≈0.966 still 0.08 m from frame-0 pose), free phase 7.0 s; Python renderer is a debug rasteriser, not final look.

- **v2 iteration (2026-12-30, in progress, not owner-ready):** pattern garments + UVs (12,265 verts / 23,044 tris; FCWAT002 with rest+UV+indices+water normals), renderer v2 (`sim/render_v2.py`), water surface normals stored. Outputs in `review/v5-plan/cloth-water-proof-v2/` (98.8 MB bin, metrics_v2, stills, tracked closeups, wireframes, UV check/layout). Seam frame240==frame0 exact. BUT particle-thickness self/inter contacts still fail targets at peak spin: p95 stretch ≤50 %, worst edge 814 %, max speed 21.8 m/s, wall −8 mm, same-cloth penetration 4.8 mm (effectively complete particle overlap), CFL 8.6. Crate's experimental self-collision unusable; vertex–triangle prototype too slow/tunnelled and was dropped. Needs a proper efficient VF/EE collision+CCD and contact/iteration retune before it can be called production quality.

## Next integration steps (for manager, not done here)

1. Review `clip_proof.mp4` / `contact_sheet.png`; if the look is accepted as v5 proof direction, owner decides on finer meshes / higher iterations / re-enabling single-cloth self-collision with a safer initial state (or continuous self-collision) for hero close-ups — budget ≥ 3–5× bake time.
2. Three.js loader for `FCWAT001` (parse header/garment table/directory, per-frame BufferAttributes or DataTexture; water surface from h/u/v; drum pose φ for lifters) and deterministic sampling at `localFrame/30` with 240→0 wrap (notes in `sim/README.md`).
3. Scene 2 (clump/plaster beat, 11–20 s) can sample the spin-phase range of the 8 s loop (e.g. 2.0–6.8 s ≈ frames 60–204) as a sub-range of the free phase; keep the loop seam for the film's first/last frame only if cloth appears at both ends.
4. Asset-ledger rows for `rapier-cloth-core 0.4.0` (MIT, vendored+patched), `glam 0.33.12`, `libm 0.2.16` before any release packaging.

## Status

- [x] cargo/toolchain verified (cargo 1.100.1)
- [x] solver candidates evaluated with source/licence notes
- [x] 8 s proof bake + shaded/debug clip + metrics (proof folder above; limits documented)
