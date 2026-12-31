# Film 001 v5 — Blender Cloth proof (front-loader laundry)

**Status (updated 2026-12-31):** the Blender Cloth bake `FCBLT001` (`laundry_cache.bin`) is the **final cloth used in locked Scenes 2–6** via `ClothBlenderV5.tsx` (mapped 1× over each scene window). The Rust cloth-water caches (`sim/`, `ClothWaterV5.tsx`) are **NOT used** — rejected, see `research/2026-12-31-realistic-picture-pipeline-reuse.md` §3.

**Verdict: YES — Blender 4.5.9 LTS Cloth reads as soft, smooth, wet-looking laundry tumbling in the drum.**
No shard-like/lumpy silhouettes in 640 px Cycles stills or closeups. This is a physical cloth sim with
**wet-drag/buoyancy proxies** (gravity −6 m/s², Drag field 3.0, air damping 2.0), **not** two-fluid coupling and no water surface.
All outputs here; scripts also in `projects/washing-machine-escape/bake/cloth/`.

## Look
- 8 key stills `still_t0{0,1,2,3,4,5,6,8}s_f*.png` (640², Cycles CPU, 28 spp + OIDN) → `contact_sheet.png`.
- 3 closeups `closeup_*.png` (560²) → `contact_sheet_closeups.png`; glass/hide for closeups only.
- `clip_preview.mp4` (8 s, 320², every 4th frame = 7.5 fps source, encoded 30 fps duplicated frames) + `contact_sheet_clip.png`.
- Preview geometry: base cloth + Subdivision Surface level 1 + Solidify 2.8 mm; smooth shading; PBR maps from
  `public/assets/cloth/{fleece,terry,denim,jersey}/{diff,nor,rough}.jpg` (fleece=blanket, terry=bath towel,
  denim=trousers, jersey=shirt). Render-time wet look: Hue/Sat Value 0.52, Coat Weight 0.32, Coat Roughness 0.10
  (bake blend materials use 0.62 / 0.22 before the render override).
- Drum: visual inner shell r=0.24 m, X∈[−0.18,+0.19], 3 lifters (r_in 0.202, 32 mm wide), back wall, door ring,
  front glass (transparent/glossy mix) at x=0.207, brushed-steel look; neutral daylight (key/fill/top area lights + grey world).

## Simulation (Blender Cloth, headless, Blender 4.5.9 LTS, `build_bake.py`)
- Axis +X (toward camera), YZ cross-section, +Z up. 30 fps, frames 1..301: frame 1 = t −2 s pre-roll,
  frame 61 = t 0 s, frame 301 = t 8 s. Pre-roll: drum rests 1.5 s (settle), then 0.5 s Hermite spin-up.
- Loop drive (periodic, rigid drum + lifters only; **no scripted garment motion**):
  `theta(t) = 1.36 + 2π·(6·(t/8) − 0.4·sin(2π·t/8))` rad ⇒ 6 rev / 8 s, 0.435 rev/s at t=0/8 → 1.064 rev/s at t=4.
  Pre-roll t<−0.5: 0; t∈[−0.5,0]: Hermite 0→(1.36 rad, 2.736 rad/s).
- Garments: **4** connected quad islands in one Cloth object, **4,048 verts / 3,756 quads**, grid spacing ≈11–13 mm
  (denser than the 15–20 mm suggestion to get 4k verts with 4 garments):
  blanket (fleece, 0.32×0.40 m, 1,085 v), bath towel (terry, 0.30×0.34 m, 899 v), trousers (denim, 0.32 waist ×
  0.12 rise + two 0.42 m legs with crotch fork, legs depth-splayed 8 mm, 1,030 v), shirt (jersey, 0.28×0.36 body +
  sleeves folded 14 mm on top, 1,034 v). Initial placement: 4 arcs on the lower drum, radii 0.230/0.198/0.166/0.134 m,
  spread around the arc at different axial centres — not a stack at one spot, not a dense pile.
- Cloth settings: quality(steps)=8, mass=1.2 kg total (≈0.3 kg/garment wet), tension/compression 20, shear 8,
  bending 0.5 (ANGULAR), air_damping 2.0; self-collision ON, self distance 8 mm, self friction 3, collision quality 2;
  object collision distance 6 mm, friction 3, damping 0.2. Collider shell r=0.242 m (thickness 20 mm) and
  X∈[−0.188,+0.186], slightly larger than the visual steel; use_normal=False, use_culling=False.
- Drag force field at origin, strength 3.0 (spherical, unbounded). Scene gravity (0,0,−6) m/s².
- Bake: **929 s** (301 frames, 3.09 s/frame avg; i5-1235U 12 threads). Not re-baked, so byte-level determinism is unverified.

## Metrics (`cache_metrics.json`, `cache_meta.json`)
- Clip frames 61..301 (241 states): **no NaN**; r_max ≤ **0.230 m** (inside collider r=0.242, ≥10 mm inside visual wall 0.240);
  |x| ≤ 0.173; max vertex speed ≤ **1.83 m/s**, peak mean speed 1.35 m/s, min mean speed (t=7 s) 0.23 m/s;
  p95 edge stretch median 18.7% / max 20.4%, max edge stretch 0.72 (rubbery, 8 steps; not visible as shards).
  All 4 garment centroids travel 0.50–0.55 m per loop (real lift/carry/drop, not scripted).
- Pre-roll transient frames 3–19: early self-collision settling, max edge stretch up to 4.1, r_max up to 0.249 for 5 frames
  (hidden behind steel before t=0); clean from frame ~20.
- **Loop closure: cloth is NOT loop-closed.** Drum/lifters match at t=0 and t=8; cloth pose differs
  (mean vertex displacement 0.224 m, max 0.382 m). Same drum phase gives similar "bundle at bottom" state, not identical.

## Cache format `FCBLT001` (`laundry_cache.bin`, 29.4 MB) + loader sketch `loader_fcblt001.js`
Little-endian: `"FCBLT001"` | int32 n_frames=301, n_verts=4048, n_faces=3756, json_len | JSON meta (same as
`cache_meta.json`: garment vertex ranges, quad layout, fps, frames, rest params) | per frame: Float32[n_verts*3]
positions, Float32[n_verts*3] normals (evaluated base cloth mesh, **after Cloth only**, no subsurf/solidify; world metres) |
Int32[n_faces*4] quad indices | Float32[n_verts*2] rest UVs | Float32[n_verts*3] rest positions.
Garment vertex ranges: blanket 0..1085, bath_towel 1085..1984, trousers 1984..3014, shirt 3014..4048.
Verified: header/size parse (`29,387,203` bytes = expected).
- Three.js: parse header, upload positions/normals/uv, triangulate quads (a,b,c, a,c,d), smooth normals; split draw groups
  per garment for the 4 fabric materials (textures already tile via rest UV); sample at 30 fps or lerp between states and
  renormalize normals; sync lifters rigidly with `drumTheta(t)` (same formula above; shell rotationally symmetric).
- **Scaling to the 52 s film timeline:** the film never bakes cloth in-engine. Cache index `i = frame−1`; clip state
  for film-local seconds `τ`: `frame = 61 + ((τ mod 8)+8 mod 8)·30` (use 61..300, i.e. 240 states, for an 8 s loop;
  301 duplicates drum phase). Pre-roll `τ∈[−2,0)`: `frame = 61 + 30τ` for a settle→spin-up shot. For a scene longer than
  8 s, re-enter the loop (accept 0.22 m pose pop or crossfade ~0.3 s at the seam) or bake more frames linearly
  (≈3.1 s/frame ⇒ 52 s ≈ 1560 frames ≈ 80 min; not done). Scene 2 (11–20 s in the 52 s cut) can sample the spin-phase
  range t=2–6.8 s (frames 121–265) and/or the pre-roll.

## Rebuild (from `projects/washing-machine-escape/bake/cloth/`)
```
blender.exe -b --factory-startup -P build_bake.py                                   # 15.5 min, writes blend+meta
blender.exe -b <out>/cloth_blender.blend -P render_stills.py -- --mode stills --res 640 --samples 28
blender.exe -b <out>/cloth_blender.blend -P render_stills.py -- --mode closeup --closeups "211:bath_towel,181:trousers,301:bath_towel" --res 560 --samples 24
blender.exe -b <out>/cloth_blender.blend -P render_stills.py -- --mode clip --step 4 --start 61 --end 300 --res 320 --samples 10
blender.exe -b <out>/cloth_blender.blend -P export_cache.py                          # 0.9 s, writes FCBLT001+metrics
python make_sheet.py contact_sheet.png 4 400 still_*.png
ffmpeg -y -framerate 7.5 -i clip_frames/c_%04d.png -vf fps=30 -c:v libx264 -pix_fmt yuv420p -crf 18 clip_preview.mp4
```
Renders: stills 44–66 s each, closeups 21–29 s each, clip 60 frames ≈ 4.3 min (i5-1235U CPU, 12 threads).
Blender is free/open-source (GPL-3.0; bake tool only, not shipped in the Three.js runtime); PBR maps are existing project assets.

## Residual limits / known gaps
- Cloth only: no water surface, no two-way fluid coupling, no wetness/droplets; wet look = material gloss/darkening + physics proxies.
- 4 garments, simplified flat patterns (boxy tee with folded sleeves, straight trousers with fork); no collars/cuffs/buttons; colors read pastel after wet override.
- 8 mm self distance + 6 mm wall distance + 20 mm collider thickness are tuned for stability at collision quality 2 / 8 steps; p95 stretch ~19% means cloth is stretchier than real wet cotton.
- Pre-roll transient stretch (frames 3–19) is hidden before t=0; initial drop of inner layers is part of the settle.
- Not loop-closed for cloth; determinism not re-verified by a second bake; camera/lights/steel/glass are a neutral proof rig, not the film's final look.
- Blender per-frame blend 45 MB; cache 29.4 MB; closeup camera hides the glass by design.
