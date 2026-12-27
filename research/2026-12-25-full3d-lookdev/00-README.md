# Film 003 v4 — full-3D look-dev research (25 Dec 2026)

Research pack for the 14-shot, ~49 s vertical film (`power-bill-v4\SPEC.md`). Written for the five look-dev agents and the owner. Everything here is inside `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-full3d-lookdev\`; nothing outside was modified, and no video was rendered.

## Files

| File | What it is | Read it if you… |
|---|---|---|
| [`01-reference-breakdown.md`](01-reference-breakdown.md) | What the Zack D. Films / premium 3D-short style actually is, from fetched sources + nine public thumbnails; evidence ledger, conflicts, causal model, style rubric, “what’s not public” | need to know what “premium” means beyond vibes, or need to defend a creative call |
| [`02-threejs-cinematic-dossier.md`](02-threejs-cinematic-dossier.md) | Implementation-ready Three.js r178 WebGL techniques: colour/ACES vs AgX, PMREM/IBL, light rig, shadows/contact, GTAO/SAO/baked AO, BokehPass, UnrealBloom, subframe accumulation, wet reflections, volumetric haze/cones/steam, instancing, Canvas/SVG PBR, determinism, performance/parallel render setup, priorities, tested skeleton | are about to write or debug a shot |
| [`03-asset-inventory-licences.md`](03-asset-inventory-licences.md) | Disk inventory with counts/sizes, per-pack visual verdicts, licence audit, Rocketbox facts, gap map, specific CC0 Poly Haven / ambientCG candidates (not downloaded) | are choosing assets or need the licence log |
| [`04-shot-density-rubric.md`](04-shot-density-rubric.md) | Per-shot required objects/layers/practicals/secondary motions/camera/passes/text, 7-row pass/fail gate, anti-patterns, hand-off checklist for all 14 shots | own a shot folder or review a look-dev clip |
| [`05-tool-repos-x-thread.md`](05-tool-repos-x-thread.md) | Review of the 10 3D agent repos from @mikenevermiss's 24 Dec X post (all real; metadata/licences checked 25 Dec) + the concrete process/QA ideas we adopt from them (pass ladder, comparison sheets, world-check, 0.25× motion rules, telemetry, section-cut grammar, per-frame animation checks) and the AI-generation repos we exclude | want the tooling/QA upgrades or the "why not use repo X" answer |
| `_test/` | Runnable r178 smoke test for the recommended HDR accumulation chain (GTAO Default + Bokeh + 3 subframes + bloom + OutputPass + grade), `run.cjs`, still `accum-test.png` | want to see the pattern working before copying it |
| `_refs/` | Nine public YouTube `maxresdefault` thumbnails used for visual analysis, plus two Quaternius preview images and Kenney industrial preview. Copyrighted reference only; do **not** ship in the film | need visual evidence for `01` / `03` |

## Headline recommendations — the 8 things that separate premium from cheap 3D in our pipeline

1. **Make the camera travel through one joined world, not a set of postcards.**
   Build four-to-six master worlds (`KITCHEN` + house/street, `DC` ext/int, `GRID` + plant, `YARD` + gauge, `DESK` + new-build) and connect them with match moves: window crane-out (3), grid crane-down (8), gauge hand-off (9→10), window pull-back (14). One smooth motivated move per shot, with a foreground wipe/occluder and real parallax. A 1–2 % drift is not a move. This is the direct fix for the v3 “static room” rejection.

2. **Populate depth in every frame: 8–12+ objects across FG / MG / BG, with practicals in frame.**
   Cheap 3D looks empty. Each shot rubric in `04` lists 12–25 concrete objects; use the FG object (door jamb, bill corner, fence wire, rack upright, gauge bezel, pen) for parallax, the MG for hero action, and the BG as a living world. At least one visible practical light source in every interior; no flat ambient-only sets.

3. **Ban raw toy packs from hero frames; build hero props with bevels and PBR.**
   Locally, only Rocketbox is semi-realistic. Kenney city/nature/props/vehicles, KayKit and Poly Pizza are flat, bright toy assets; using them raw will make the film look like a mobile game. Quaternius **Downtown City MegaKit** (153 PBR-textured modules) is acceptable only as night/fog mid/background town fabric, with our own lit windows. Everything that fills > ~5 % of a hero frame (kitchen, bill, lamp, data-centre facade/chillers/racks, transformer/breaker, gauge, law desk, seal, pen, own house, streetlamps) is **procedural + Canvas PBR + CC0 textures/models** (`03` §7; `02` §12).

4. **Light like a cinematographer: warm 2700 K interiors against cool 7000 K night, with motivated contrast.**
   One warm motivated key (practical lamp/flood in frame), one cool rim/fill, darkness elsewhere. Keep bloom only on HDR practicals/emissives (threshold ~0.9–1.1 linear when lit paper/skin sit below it; strength 0.15–0.45). Use ACES or AgX consistently via `OutputPass`, then a restrained display-space grade (contrast, split tone, vignette, grain, optional halation). Protect saturated reds: ACES pushes HDR red toward orange/salmon (v3 observed this), so keep red emissive modest or test AgX for the gauge/bill families.

5. **Accumulate 3–4 subframes in linear HalfFloat HDR — true motion blur + supersampled AA in one pass.**
   For each output frame, render N time samples across a 180° shutter with subpixel projection jitter, add HDR results into a HalfFloat accumulator, then bloom once → `OutputPass` → grade. This turns fast cranes, fans, needle slam, rolling digits, pulses and wires from strobing 30 fps CG into photographed motion, and cleanly resolves thin lines. Default N=3, N=4 for Shots 10 and 14. The chain is already validated in `_test/accum.js` (AMD iGPU, D3D11, zero errors). Do not use TAARenderPass or post velocity blur as the primary.

6. **Ground and lens the frame: shadows + contact AO/GTAO + DOF only as a story beat.**
   One shadow-casting key with PCFSoft + tight bias, plus blob contact shadows/seam strips under props. GTAO `OUTPUT.Default` (never `Denoise` — that is a debug AO-only view) in close-up interiors/aisles, half-res or OFF on wide cranes. BokehPass only on 2, 6, 10, 12 and the inside half of 14, with focus on the camera axis and eased rack focus; OFF on wides. Hide transparent FX cards from GTAO/Bokeh depth passes (documented patch in `02` §5–6). Wet exteriors: clearcoat + dark roughness maps + env/reflection streaks; at most one small `Reflector` puddle where budget allows.

7. **Put the explanation inside the 3D world and animate it.**
   Red raised 3D ink line on the bill; cyan data feed and home meter as physical tabletop objects; cost pulses as glowing 3D beads/ribbons travelling on real catenary wires, branching at substations and warming windows; gauge needle/digits/11.7× bar as machined moving parts; data-centre streams feeding real rising blocks; miniature data centre and its dedicated line on the law document. Every shot needs 2+ secondary motions besides the hero action (aim 4–6: steam, fans, LED hashes, traffic sweeps, beacons, sway, dust, lamp flicker). No HUD label walls: only in-world text + the two small claim caveats (`$29.4B` caveat in 11, rulemaking caveat in 12), never boxes or chips.

8. **Run it as a deterministic, measured factory.**
   Each scene is a pure `setTime(t)` function: seeded PRNG only at build, Rocketbox via `animator.mixer.setTime(t); animator.update(0)`, closed-form pulses/steam/LEDs, grain seed = frame. Headless Chrome ANGLE/D3D11 with the GPU string logged, 4 pages, one page per shot, warm-up frames, frame screenshots, deterministic hash on 2 frames, then x264 High CRF 17–18 yuv420p bt709 faststart. Budget: 1.5–4.5 s/frame target with full stack; if a shot runs > 5 s/frame, half-res GTAO, drop Bokeh on wides, reduce subframes, one Reflector max. Review every shot with the 7-row gate in `04` and fix FAILs before calling it done.

## Evidence in one paragraph

Public evidence is solid on the **format and production model** (20–45 s clips contracted to 3D generalists; Blender preferred; $1,000/project; 8-day goal; no public confirmation of AI use, narrator, team size or a single toolchain) and reasonable on **pacing** (median ~31–35 s, 2.6–3.0 words/s, a new visual beat every ~2.5–3.5 s). It is weak/conflicting on exact camera statistics (one vendor says 99 % moving shots, another labels 34–38 % static) and overclaims “photoreal” or “AI-made”. The nine public thumbnails show a **game-cinematic, heavily colour-blocked, macro/layered, vignetted look**, not photorealism: warm/cool contrast, strong single-hue production design, shallow focus, and diegetic 3D effects carry the “premium” read. Our night palette deliberately departs from his frequent sky-blue fact-explainer backgrounds while copying the grammar.

## Gaps and blockers to watch

| Gap / risk | Impact | Mitigation |
|---|---|---|
| **No semi-realistic local props, environments, HDRIs or PBR texture library** beyond Rocketbox and Quaternius Downtown | Hero shots built from local assets alone will fail the toy-look gate | Procedural modelling + Canvas PBR; targeted CC0 Poly Haven/ambientCG downloads per `03` §7; log every source/licence |
| **Rocketbox only `mid` LOD present** (high/full/low files missing); ~7.3k tris, 67 morph targets, static-ish face | Not a hero-close-up actor | Use `lod:'mid'` in medium/soft-background shots as SPEC says; light and stage around him |
| **1080×1920 timing of the full stack unmeasured on heavy sets** (v3 baseline 0.22 s/frame; `_test` only 540×960, no timing captured) | Could run 6–10 s/frame with 3 subframes + GTAO + Bokeh + Reflector on AMD iGPU | Benchmark 5 frames per set before final; follow budget fallbacks; 4 pages only if GPU memory allows |
| **Reference data is third-party and partly contradictory**; no direct frame-rate/transcript audit by us | Overfitting to vendor stats or copying the wrong palette | Use the causal model + rubric, not any single number; treat stated metrics as directional |
| **Claim caveats wording/placement** for Shots 11/12 not final in this pack | Text could collide with captions or become a label wall | Main/legal to lock exact wording; keep ≤ 2 lines, ≤ 26–28 px, lower-left above caption safe zone, no box |
| **Voice timing will lock final cut** | Shot durations (currently 3.0–5.5 s, 1470 frames = 49.0 s) will shift slightly | Design actions with eased windows and holds near the end; re-time via shot-local `t` constants, not rebuilds |
| **Licence evidence gap for `public/assets/{city,nature,props,vehicles}`** | No local Kenney licence file in those folders (catalog says CC0) | Archive Kenney source/licence pages in the licence log; do not use CC-BY landmarks without credits |
| **Font availability** for Canvas/SVG-printed bill, law doc and gauge | Text metrics/rendering can differ across machines | Pin fonts installed on this machine, `await document.fonts.ready`, keep textures/atlases prebuilt |
| GTAO/Bokeh transparent-FX depth artifacts; ACES red shift; bloom overreach | Subtle but real quality failures | Patches + checks in `02` §1/§5/§6/§7 and `04` anti-patterns |

## Practical starting points per look-dev owner

- **Kitchen:** read `04` Shots 1, 2, 6, 14; copy the `/rocketbox/` + `/assets/` mounts and `animator.mixer.setTime` pattern from `power-bill-v3-proof/server-proof.cjs` & `scene-proof.js`; rebuild window wall + exterior first, then lighting, then accumulation.
- **Datacenter:** read `04` Shots 4, 5; use r178 instancing + cheap glossy glass (not transmission) and the `Reflector` budget note; exterior crane & interior glide are separate pages/sets.
- **Gauge:** read `04` Shots 9, 10; lock gauge dial/digit/bar design before modelling yard; Shot 10 is N=4 + Bokeh rack + GTAO full.
- **Grid:** read `04` Shots 3, 7, 8, 11; get the Quaternius Downtown modules and night window/PBR treatment working early; pulses must be real 3D curves with depth.
- **Law-street:** read `04` Shots 12, 13, 14; reuse the KITCHEN house/street world for 14 and the cyan/red line semantics from 12/13; law desk is N=3–4 + Bokeh + GTAO.

**Definition of done for the research pack:** all five deliverables written; local assets counted and classified; licence positions stated; recommended r178 stack smoke-tested; per-shot gates and CC0 gap fillers named. Actual 1080×1920 shot benchmarks, final claim wording, and voice-locked timings remain with the shot owners / main session.
