# Scene 01 — escape-hook (0–11 s) — owner review notes

**Status: APPROVED_LOCKED v5 (2026-12-31).** Owner verdict: "ok this looks good, APPROVED_LOCKED". Locked in `review-log.csv`; do not edit this scene's look.
(v2 superseded v1 after owner `CHANGES_REQUESTED`: harsh light, too few objects beside the washer, models rated 2/10. v3 superseded v2: light too flat vs reference, blob trees, jerky cartoon clothes. v4 superseded v3: clothes read as hard rocks, trees still unrealistic. v5 supersedes v4 after owner feedback: realistic window/ray-trace-like light, real simulated cloth in water, ready-made high-quality washer model, real-life graphics. Owner scope freeze 2026-12-31: current quality is enough; stop researching and finish with what is on disk.)
**Clip:** `scene-01.mp4` (540×960 draft post, silent — voice/music gates open, see below)
**Packet:** `craft-review/` (metrics.json, report.md, packet.png, tiles, series.json)
**Stills:** `stills/frame-0030-draft.png` (frame 30 draft), `stills/frame-0030-final.png` (final-quality frame 30). Garment-motion sheet: `../scene-02-clump/stills/frame-360/450/540/630-draft.png`.

## Shots (ShotComposer lexicon)
- 1A 0–4 s: TR-06 Leading reverse track (`leading`) + AN-05 Worm's Eye + SC-02 Wide, 18mm OP-06 wide, f/5.6, Steadicam, brisk/ease-in. Camera micro-retreats matched to the washer's slow creep so the hero holds size.
- 1B 4–11 s: TR-01 Dolly In 35mm→(fov 90→78) + secondary rack-pull (hose/feet → door), steady. Continuous push to door close-up; no hard cut (0.5 s boundary blends).

## Craft measurements (advisory, owner eye final)
- Hook frame 0 vs 2: lit=True moving=True readable=True (luma 0.354, flat 0.061, colour 27.0, motion 0.0049), no flags. (Contrast held at owner's reference: darker, shadow-modelled, detail held.)
- Dips 0/330, flashes 0. Per-shot motion healthy (1A 0.0135, 1B ~0.018 in v1 measure).
- Loop seam: False on this scene clip alone (expected — first/last frames are different shots; the loop seam is frame 52s↔0s of the full film, tested at final QA).

## Manager fix rounds applied before this packet
1. Exposure/DOF: spot 160→85, hemisphere/point fills down, exposure 1.1→1.0, DoF focusRange 0.85→1.8 (focus-distance overshoot on the dolly fixed in camera.ts).
2. Camera continuity: shots 1B/2/3/4 rewritten as one push-in path (no pull-back whips; hero never shrinks away).
3. Set: ceiling plane (down-facing only), taps lowered behind cabinet, shelf lowered so bottles sit in frame, owner watch moved off-frame right (enters motivated at chase beat), detergent/dryer recolours, door hinge angle 1.55 rad with cabinet hinge barrels, top panel fades with cutaway (Bird's-eye), foreground basket/sock moved behind the high camera.
4. Interior: open tub front + rear cap (drum visible through door), muted faceted clothes (icosahedra, flat shading), lighter drum/rear plate, larger lighter blanket lump, orbit trail trailing the lump, subtler droplets.

## v2 changes (owner feedback round)

- **Blender-equivalent lighting** (`Film.tsx`): Cycles itself cannot run in Remotion/Three.js, so its stack was rebuilt piece by piece — (1) World/HDRI → custom PMREM environment generated from a miniature of our own room+garden (bright window card, garden green, warm/cool bounce cards), so enamel/chrome reflect the real window; (2) Blender area-light-in-window → `RectAreaLight` matched to the window opening; (3) shadows → one directional sun through the window (frame/mullions cast the window pattern), PCF radius 4, `shadow-intensity` 0.85 so shadows never go pitch black; (4) the old 85-intensity spot is gone — tungsten is now a dim pendant practical with a visible fixture; (5) final-quality check `stills/frame-0030-final.png` (AO + grain on) confirms the look.
- **Window + garden**: real opening in the rear wall, left of the washer (x −1.45…−0.55), framed with mullions, sill, sheer side drapes, sill plant; outside: overcast sky, lawn, gravel path, fence, hedge, tree, bushes.
- **Fuller set beside the washer** (owner: "too few objects"): utility sink under the window (wood counter, faucet, soap/sponge/cup, hanging towel), wall clock, folded ironing board, mop bucket, shelf plant; picture moved to the left wall. Researched real dimensions/layouts used as references (full-size front-loaders ≈27″×39″×31″).
- **Model realism pass**: washer gets rounded front corners/edges, curved sphere-cap door glass, ribbed bellows, inner door ring + grip, dial tick ring, hex foot nuts, drawer seam/brand plate; clothes rebuilt as smooth sphere-displaced crumpled lumps (v1's faceted icosahedra read as rocks), muted palette, lighter drum interior; owner reshaped (tapered torso, hem-covered waist, flattened ears, fuller hair coverage, watch, tapered limbs) — he remains off-frame in Scene 1 by design and enters at 36 s. A floor mat added mid-round was removed again (read as a cardboard slab at these cameras).

## v3 changes (owner feedback round 2 + parallel agents)

Built by three parallel agents (garment physics / garden / washer hero), integrated and stills-checked by the manager.

- **Contrast restore (`Film.tsx`)**: key:fill ≈ 4:1 — sun-through-window up to 2.7 with `shadow-intensity` 1.0, window RectArea 7→3.2, bounce card 1.6→0.5, hemisphere 0.35→0.14, PMREM environmentIntensity 0.5→0.3, exposure 1.06→0.96. Window mullions now throw a modelled light pattern across the floor (visible frame 780).
- **Garment physics (`motion.ts` + `Interior.tsx`)**: C¹-smooth speed curve (piecewise-linear kinks removed — the jerk source), visual rev rate 0.5–1.05 rev/s, and a deterministic precomputed garment sim (240 Hz substeps, pile/carried/falling/pinned modes, lifter-sweep entrainment, gravity falls with landing squash, pairwise separation, wall clamp). Story cast: heavy wet blanket (adhesion ramps 11–20 s, pins ~16 s, peels last at redistribution) + jeans, 2 towels, 2 shirts, sweatshirt, undershirt — all inside the drum. Removed: tub-annulus tumblers, amber orbit trail, emissive dot (now a matte amber patch on the blanket), rigid cloth parenting. Self-check: zero wall penetration/NaN over 1561 frames; loop-conform makes frame 1560 poses == frame 0 exactly. Manager fix after first stills: agent's unit-sphere garment scales were drum-sized — rescaled to collision radii and wallR tightened.
- **Washer hero (`Set.tsx`)**: clearcoat powder-coat enamel (MeshPhysicalMaterial), physical door glass, bellows moved to cabinet-static ribbed assembly (door swings alone), extra chrome ring/latch plate, fascia trim + buttons, panel seams, hex nuts on all feet, rear connectors, knurled-knob bump.
- **Garden (`Set.tsx`)**: tree canopy rebuilt as 150 seeded leaf-alpha cards over a reduced dark core; hedge/lawn now carry procedural leaf/grass canvas textures; scene fog (9–26 m) gives aerial depth, sky plane exempt.

## v4 changes (research-backed realism rebuild, 4 parallel agents + manager crop gates)

Research first (three.js sheen docs, Frostbite foliage translucency + canopy-normal transfer, drum tumble physics: critical speed √(g/r)≈61 rpm, release angle, lifter carry; washer anatomy parts; wet-cotton optics: darker albedo, lower roughness). Crop gates in `review/crops-v4/` (drum/window/washer/owner enlargements) were checked before this packet; first-pass failures (floating sleeve tubes, vanishing tree) were rebuilt by the manager before re-render.

- **Clothes**: garment-specific forms with canvas fabric textures (weave/terry/denim/quilt), wet treatment (darkened albedo, roughness 0.52, physical sheen with tinted sheenColor), vertex-colour fold AO. Manager rebuild after agent pass: solid creased masses (ridged-noise displacement) with sleeves/waistband/collar *embedded* — sheet/tube assemblies from the agent pass read as floating parts in crops and were replaced. Physics: story-rpm regime mapping (35→150 rpm; release from cos θ=−ω²r/g + lifter offset), carried/pinned rotation tracks the lifter, fall spin from release velocity. Blanket pins ~16 s; loop-exact at 1560.
- **Trees/garden**: 275 leaf cards with canopy-normal transfer biased toward the house, 3 twig-cluster texture variants with filled puff silhouettes, backlit emissive translucency, textured canopy cores restored under the cards (card-only version vanished edge-on in crops), recursive sub-branches, bark texture, displaced-box hedge raised into the lower panes, weathered fence texture, sun glow in sky.
- **Washer/room/props**: inward-bowl door glass (lathe-correct falloff), bellows retaining bands, drawer compartment grooves, fascia label strip (re-sited to the drawer face during integration), lathe shelf bottles + printed detergent label, 14-slat basket with extra bands, clock numerals, bristle texture, rounded sink cabinet.
- **Owner**: jointed thigh/shin legs (hip height solves planted feet at any crouch amount — verified numerically and in frame-1200 still), fingered hands, elbow spheres, wrist cuffs, brows; sideburn boxes added then removed by manager (read as hanging tags in crop).

## v5 changes (real assets + Cycles-baked lighting; scope frozen 2026-12-31)

Owner feedback on v4: (1) light from the window should look realistic/path-traced; (2) clothes still read as hard rocks, not cloth moving in water — use real physics; (3) washer badly made — use ready-made high-quality models; (4) overall real-life realism. Then owner scope freeze: current quality is enough; stop researching.

- **Real sourced kit (CC0, ledger `visual-asset-ledger.csv`):** Poly Haven / ambientCG room shell materials (`beige_wall_001`, `terracotta_floor_tiles` grout grid, `long_white_tiles`, `painted_concrete_02`), `painted_wooden_cabinet`, `steel_frame_shelves_01` + detergent bottles, `wicker_basket_02`, `wall_clock`, picture, `power_box_01` (open door hidden), plants, `island_tree_02` garden LOD, shrubs/fern; no sink basin/faucet free model (documented gap).
- **Washer hero:** topfrank2013 "Washing Machine" (Francesco Coldesina, Sketchfab, CC-BY-4.0; credit required) — white front-loader with separate glass bowl/door, twin dials, perforated drum/lifters. Welded/normalized to 0.85 m; split into `WasherCabinet` + `WasherDoor` with real hinge pivot; Scene 1 door closed (+65°), open pose available for later cutaway/reveal scenes. Derived GLB `assets/derived/washer/topfrank-hero-separated.glb`.
- **Lighting:** offline Cycles CPU path-traced bake (`bake/lighting/out-v2`): real room + window/mullions + garden, Nishita sky + sun through window (sun patch/mullion cross on tile floor), 1024×512 HDR env, 125 SH L2 probes, five shell GI lightmaps, 29 MB real-set GLB; Three.js samples them via `LightingV5`/`SetV5` with ACES exposure calibration (`LIGHTING_CALIB.v2`: exposure 9.0). No SSR/SSGI/TAA.
- **Cloth/water:** custom Rust XPBD cloth attempts v1–v4 (FCWAT001/002) were not owner-grade (jagged shards/lumps, contact-solver jams). Pivot: Blender 4.5.9 Cloth proof (`review/v5-plan/cloth-proof-blender/`, `FCBLT001` cache, 4 pattern garments, drum/lifters collisions) — soft continuous folds, verdict YES for visuals; water coupling is proxy drag/buoyancy, not two-way fluid; Blender water not yet wired into the film. Three.js FCWAT playback component + water surface exists from the Rust binary (`src/film/v5/ClothWaterV5.tsx`) but is not used in this Scene 1 hook (door closed; drum interior/cutaway for Scenes 2–6).
- **Integration:** `src/film/FilmV5.tsx` wraps existing camera/motion/captions with `LightingV5` + `SetV5`; fixed multi-frame video exposure reset (`ExposureLock`) after frame 0→2 exposure drop.
- **Verified:** craft review DRAFT v5 on 540×960 11 s draft (330 frames): hook lit=True moving=True readable=True (luma 0.336, flat 0.087, colour 39.1, motion 0.0084), dips 0, flashes 0.
- **Known limits:** no sink; some LOD tree and placement/composition gaps; window exterior high-key; washer door glass reads near-black in Three (texture atlas); Scene 1 shows exterior only. Cloth/water proof uses proxies; full film still uses pending per-scene integration. Silent draft; narrator/music/audio gates OPEN.

## Known limitations (draft stage)

## Owner decision requested

Watch `scene-01.mp4` + `craft-review/packet.png`. Reply `APPROVED_LOCKED` (then Scene 2 packet) or `CHANGES_REQUESTED` with the biggest visible issue. Scope per owner 2026-12-31: current quality is enough; no further research or asset-sourcing rounds.
- Silent draft: human narrator + licence, owner music choice, recorded ambience/foley and the audio-master gate are all OPEN (see brief). Timings assume the v2 script read at ~52 s; conform after the real voice recording.
- Draft post quality (AO off, grain off for frame-exactness); final-quality stills will be re-rendered per approved scene.
- Owner figure and drum clothes are improved but still stylized hand-coded forms (no photoreal human/face close-ups in the film; owner is shot at distance, clothes tumble in motion). True Cycles GI/path-tracing is not available in the Remotion/Three.js renderer — the v2 stack approximates it.
- Full-film loop seam + caption glyph calibration at 1080×1920 happen at final QA (docs/18 §9).

## Owner decision requested
Watch `scene-01.mp4` + `craft-review/packet.png`. Reply `APPROVED_LOCKED` (then Scene 2 packet) or `CHANGES_REQUESTED` with the biggest visible issue.
