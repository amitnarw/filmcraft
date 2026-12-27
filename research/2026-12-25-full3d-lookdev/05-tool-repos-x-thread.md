# 05 — X thread tool repos: what exists and what we can actually use

*Added 25 Dec 2026. Source: X post by **@mikenevermiss (MIKE)** — <https://x.com/mikenevermiss/status/2136052445700632610>, posted 24 Dec 2026, "10 repos that make your AI agent way better at 3D !!", with an attached @claudeai promo video.*

*Checked live on 25 Dec 2026 via GitHub API + raw READMEs / docs (files cached during review in `C:\Users\Narwal\AppData\Local\Temp\opencode\repos-research\`; not part of the film).*

## Verdict in one paragraph

**All 10 repos exist and match their names/descriptions.** The list is real; the claim "make your AI agent **way better** at 3D" is the poster's opinion — there is no shared benchmark, and every speed/quality number is self-reported in each repo's README. Several repos are only days-to-weeks old with unusually fast star growth (e.g. `wrong-nebula/sculta`: created 2 Dec 2026, 37.9k stars by 25 Dec), so star counts are hype signals, not quality proof. For Film 003 v4 (hand-coded Three.js r178 + Playwright/Chrome + ffmpeg, no paid APIs, **no AI-generated images/video/meshes**), the adoptable material is mostly **process and QA discipline** from `img2threejs`, `world-taste`, `open-3d-skills`, `dream-loop` and `blender-skills`; two repos are AI mesh/image generators and are **not allowed** under our rules (recorded below, not rejected as fake). Nothing was installed, copied or added to the film pipeline by this review.

## The 10 repos at a glance (GitHub API, 25 Dec 2026)

| # | Repo | What it actually is | Stars | Created | Licence | Use for Film 003 v4 |
|---|---|---|---:|---|---|---|
| 1 | [`wrong-nebula/sculta`](https://github.com/wrong-nebula/sculta) | Pure-Rust headless 3D modelling engine for agents: Sculta-Pipe language, B-rep/polygon CSG, CLI + MCP, zero-GPU 4-view preview, ~2.96 MB WASM | 37.9k | 2026-12-02 | GPL-3.0 | **Optional offline prop route** (CLI/WASM → GLB); not in the browser render loop. Licence review before shipping any derived asset. |
| 2 | [`img2threejs/img2threejs`](https://github.com/img2threejs/img2threejs) | Skill that rebuilds one reference photo as a **code-only procedural Three.js model** with staged passes, gates, vision review, runtime hierarchy | 23.8k | 2026-07-15 | Apache-2.0 | **Adopt process now**: staged pass names, pre-render geometric gates, comparison sheet + independent vision review, self-correction actions, runtime pivots/sockets. Optional skill install later. Optional Hyper3D/Tripo GLB route = external generators, **do not use**. |
| 3 | [`Bndrwe/bob`](https://github.com/Bndrwe/bob) | Single-file (1.25 MB) Python 3D modelling/lighting/path-tracing engine for agents; watertightness checks; procedural PBR shaders; per-frame scripted animation, GIF/Y4M/PNG render | 4.0k | 2026-12-18 | MIT | **Optional offline prop/look-dev tool**: quick hard-surface props or still reference renders if a Three.js procedural prop is not reading well; output GLB/OBJ is usable in Three.js. Not required. |
| 4 | [`EL4CTEO/blender-skills`](https://github.com/EL4CTEO/blender-skills) | 28 Blender 5.3 agent skills (hard-surface, PBR, baking, geometry nodes, rigging, export QA) + `check_export` verifier | 7.5k | 2026-10-14 | MIT | **Concept + optional offline Blender route**: hard-surface hero props (transformer, gauge casing, chiller) if ever needed; **adopt its animated-delivery verification idea** (sample every frame, worst-frame error, position tol). Requires installing Blender 5.3. |
| 5 | [`lightningpixel/modly`](https://github.com/lightningpixel/modly) | Desktop app for local AI image-to-3D mesh generation (open-source models on local GPU) | 9.2k | 2026-03-17 | MIT | **Not used** — AI-generated meshes break the hand-coded/no-AI-generation rule. |
| 6 | [`achimala/dream-loop`](https://github.com/achimala/dream-loop) | Agent skill: AI generates a target screenshot → build → separate AI critic compares live screenshot → loop (≤ rounds) | 2.9k | 2026-09-07 | MIT | **Adopt the loop only**: separate critic + round cap + "dream target" replaced by **CC0 reference photos / approved look frames**. Its image-generation step is **not used**. |
| 7 | [`Tencent-Hunyuan/Hunyuan3D-2.1`](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1) | Tencent image-to-3D AI model (shape + PBR texture) | 4.9k | 2025-06-13 | custom / NOASSERTION | **Not used** — AI-generated assets + heavy GPU + licence. |
| 8 | [`gokayfem/image-to-sculpt`](https://github.com/gokayfem/image-to-sculpt) | Skill: fits a watertight 3D sculpt to one image's normals/outline/depth, generated extra views, Blender replay + timelapse | 701 | 2026-11-08 | MIT | **Not used for generation** (AI generated views/Blender sculpt). **Adopt one idea**: per-view metrics + held-out view check for "does the render match the reference from every camera". |
| 9 | [`Moh4696/open-3d-skills`](https://github.com/Moh4696/open-3d-skills) | Nine Three.js / web-3D agent skills: threejs-scene, scroll-film, motion-assets, alpha-cutout, cursor-rig, exploded-view, render-reel, site-check, frame-capture | 854 | 2026-10-31 | MIT | **Adopt several**: 8 fps timing pass first, virtual-clock frame capture (`window.__recordFrame(t)`), `--ready`, `preserveDrawingBuffer`, telemetry (ms/frame, draw calls, triangles, blank canvas), exploded/section-cut grammar for data-center/transformer shots. `motion-assets` (AI image/clip gen) **not used**. |
| 10 | [`StarKnightt/world-taste`](https://github.com/StarKnightt/world-taste) | Agent skill that gives coding agents taste for 3D worlds: 21 art directions with numbers, reference photos, systems/motion/check recipes, kit | 475 | 2026-11-17 | MIT | **Adopt heavily**: fixed-camera browser check (hero/wide/ground/away/motion) + measurements + contact sheet; 0.25× slow-motion test; motion rules (idle never frozen, secondary lag/settle, planted contact); night-rain art-direction targets; independent critic loop. |

Notes on licence/age: licences are as reported by GitHub at check time. `sculta` is **GPL-3.0** — using its CLI to export a mesh is generally fine (output is not a derivative of the tool), but treat that as unverified until a licence review; nothing GPL is linked into the film. `Hunyuan3D` is not OSI-standard. `img2threejs` optional GLB route names Hyper3D and Tripo (external, paid, and generative) — not used.

---

## What we can use from each repo (concrete extraction)

### 1. img2threejs — staged sculpting pipeline + gates

From README + `docs/ARCHITECTURE.md` (fetched 25 Dec 2026):

- **Staged pipeline, one pass unlocks the next only after review:**
  `blockout → structural-pass → form-refinement → material-pass → surface-pass → lighting-pass → interaction-pass → optimization-pass`.
  Each pass has its own acceptance criteria; `continue` needs a **real render**, a **comparison sheet**, a **vision score ≥ threshold**, and every identity-defining feature at threshold.
- **Deterministic gates run before any render** (bald patch, self-intersection, chirality, attachment/parenting, material bindings, rig payload). "A pass is never spent rendering geometry that was already wrong."
- **Routing can refuse:** below 0.82 confidence on subject type it returns `request-input` rather than guessing.
- **One action after every pass:** `continue` | `refine-spec` | `refine-code` | `request-input` | `stop` (bounded correction counts). Fix the spec if the plan was wrong; fix the code if the spec was right.
- **Runtime hierarchy**: exports `root.userData.sculptRuntime` with pivots, sockets, colliders — "animation-ready, not an inert lump".
- **Material identity is an executable sub-pipeline:** named component → verified crop → reference-derived PBR maps → multi-angle zoom/microscope capture → per-region comparator → material gate; "never decides from colour alone".
- **Honesty about limits:** one photo cannot establish depth/hidden surfaces; expects stylized characters, best on hard-surface objects. (Matches our Rocketbox finding: environments/hard-surface are our strength, faces are not.)
- **Optional skill install:** `npx skills add img2threejs/img2threejs` then let the agent audit the install; the repo supports Claude Code, Codex, OpenCode, Hermes. *Not installed now.*

**Adopt now:** (a) label every shot agent's README/report with the same pass ladder (`blockout → structural → form → material → surface → lighting → interaction → optimization`) and state which pass the clip reaches; (b) require a **side-by-side comparison sheet** (reference/target frame | our render) for every look-dev review; (c) gate obvious geometry/animation errors (intersections, floating props, clipping, broken UVs/materials) **before** spending render time; (d) use `request-input` when a look decision is ambiguous instead of guessing; (e) make 3D explainer props expose pivots/sockets (gauge needle/bar/digits, bill line path, pulses) so re-timing to voice is trivial.

### 2. world-taste — taste + browser check + motion rules

Fetched `README.md`, `references/art-directions.md`, `references/motion.md`, `references/check.md`, `references/systems.md` (25 Dec 2026):

- **The process:** declare the world and the one shot people will remember → pick one of 21 art directions → collect real reference photos → build in order → browser check → slop list → ship.
- **21 art-direction presets with real numbers** (sun angle/colour, sky, fog, exposure, palette). Directly relevant entry names: **"Neon night street (after rain)"**, **"Lakeside cabin evening"**, **"Old Japanese street at blue hour"** — useful targets for our wet-street, warm-window, blue-hour night palette.
- **Fixed-camera browser check (`scripts/world-check.mjs`):** shots every run from `hero`, `wide`, `ground`, `away` (looks away from the sun — "the side most builds forget to light"), `motion`, each with refs in `refs/<camera>/`; writes a report + **contact sheet**; flags blank frames, crashes, missing assets, camera under terrain, **flat or blown-out light, crushed blacks, one green across every plant, oversaturation, frames far off the references, rendering below full resolution, motion that freezes or falls apart at 0.25×**. Hook `installWorldTaste({ camera, cameras, setTimeScale, beforeShot })` and `?cam=hero`; `refs.mjs` pulls 2–3 free-licence reference photos per camera from Wikimedia Commons with credits.
- **Motion rules (for Rocketbox and every moving prop):**
  - **0.25× slow-motion test** — if it falls apart in slow motion (popping, limbs through body, jitter), it is not done.
  - Feet stay planted; speed = stride × cadence; weight dip/rise; riders sit from hips; lean into turns; heads lead.
  - **Idle is never frozen** — breathing, weight shifts, small gestures; a frozen idle reads as a statue.
  - **Secondary motion** — hair/cloth/straps lag and settle (simple spring per chain).
  - **Ground alignment** — feet on terrain; partial slope alignment.
  - Keep the camera kind: 3/4 side view, slightly low; if motion is weak after two rounds, keep the hero shot on the environment.
- **Critic loop:** a separate critic compares screenshots to references and lists what looks fake or ugly; fix and repeat; max 5 rounds. Use a real goal line (end state) and a round cap.

**Adopt now:** (a) build a `world-check`-style QA for our shots: fixed cameras + fixed times per shot (including a frame facing away from the key light), measurements (mean luminance, % clipped whites, % crushed blacks, colour saturation, % of frame at full resolution, blank detection), contact sheet, and **0.25× slow-mo strips** of the moving elements; (b) add the motion rules to Kitchen's Rocketbox beats and every fan/needle/pulse/steam animation; (c) use the night entries as numeric colour/fog targets when grading exteriors; (d) keep the independent-critic loop with a hard round cap for every scene review; (e) reference photos from Wikimedia Commons for lighting targets (credits logged, never shipped).

### 3. open-3d-skills — capture, telemetry, explainer grammar

Fetched README + `skills/threejs-scene/SKILL.md`, `skills/frame-capture/SKILL.md`, `skills/site-check/SKILL.md` (25 Dec 2026):

- **`frame-capture`:** records a page frame-exact on a **virtual clock**; make a **fast timing pass first (8 fps)** to choreograph, then render the full clip. Key rules:
  - Time comes from `performance.now()`/rAF timestamp, never `setTimeout`/`setInterval`.
  - Expose `window.__ready = true` after first real frame and pass `--ready`; hide dev UI/hints/cursors under record mode.
  - If WebGL frames are black/stale, set `preserveDrawingBuffer: true` in record mode.
  - Serve with a Range-capable server (not `python -m http.server`).
  - Page-driven choreography: `window.__recordFrame = (t) => { ... }` behind `?record=1`.
  - Fetches frames at the moments that matter (first, every stop, last) and looks at them.
  - `compare.py` builds labelled side-by-side/stacked comparison videos.
- **`site-check`:** headless Chromium **and WebKit** at 1440/768/390; per-shot PNG + `report.json` + `sheet.jpg`; exits 1 on page error/failed request/blank canvas; measures **ms/frame**, **draw calls/triangles** via `window.__app.renderer`, `ready_s`; checks phone crop, text contrast, lighting crushed/blown, WebKit colour/font differences.
- **`threejs-scene`:** real-time 3D from code: sky/sun presets that blend, soft fitted shadows, AO, bloom, instancing, profile sweeps, shader patches, camera flights, quality tiers, 60 fps starter.
- **`exploded-view`:** staged explode, **x-ray, section cut**, labels with leader lines, picking — "interactive explainers of how machines work".
- **`render-reel`:** reads any reference video into **contact sheets, cuts and a pace chart**; fast "3D motion in process" reels beat-for-beat to a reference.
- **`scroll-film`:** seam checker for joins; **`alpha-cutout`:** transparent video from key plates; **`cursor-rig`:** painted character; **`motion-assets`:** AI image/clip generation **— not used**.

**Adopt now:** (a) fast 8 fps timing pass before any full clip (agents already do partial; make it standard); (b) virtual-clock/`window.__shotFrame(t)`, `--ready`, `preserveDrawingBuffer`, Range server discipline in every `render.cjs`; (c) log `renderer.info.render.calls/triangles` + ms/frame + `ready_s` in scene READMEs; (d) borrow **section-cut / x-ray** language for the data-center interior cutaway and transformer/gauge explainers (geometry cut-open, no label walls); (e) build a **pace chart + contact sheet** from any reference clip we study (analysis only, not shipped); (f) `compare.py`-style labelled A/B videos for owner reviews (e.g. old vs new kitchen).

### 4. blender-skills — offline Blender route + verification of animated delivery

Fetched README (25 Dec 2026):

- 28 skills covering modelling, UV/retopo, PBR materials, texture baking (normals, AO, curvature, IDs), geometry nodes, rigging, shape keys, animation, export pipelines and QA; npm package `@el4cteo/blender-skills`; 45 helper scripts (per README badges); MIT.
- **Concrete QA pattern — `check_export`:** compares a `.blend` source with an exported GLB across frames (`--source-objects Body --require skin animation --frames 1-25 --track-vertices --position-tol 0.0001`); reads `positions.worst_frame` and `positions.max_error_m`. README example: rest-pose check passed, but **motion sampling caught the error on 23 of 25 frames**.
- **What we'd use if we ever install Blender 5.3:** hard-surface hero props via Python (transformer fins/bushings, gauge casing, chiller units, cooling tower) → export GLB → load in our Three.js scenes; bake AO/normal/curvature maps to Canvas/PBR texture slots.
- **Adopt without installing:** the **"check the exported/animated delivery every frame, report the worst frame and error magnitude"** idea — for us: sample each moving 3D object's transform per frame (needle angle, bar height, pulse position, bill-line draw progress, Rocketbox bone positions) and verify continuity, expected range and no jumps between adjacent frames.

### 5. bob — optional single-file offline engine

Fetched README (25 Dec 2026): boxes/cylinders/cones/tori, revolve/extrude/tubes/terrain/gears/screw threads, sweeps, lofts, splines/Bezier, deforms, instancing, **3D text**, primitives + exact booleans, bevel/shell/subsurf/mirror/array/radial; **self-checks** (watertightness, non-manifold edges, shell count, genus, volume, bbox); Principled-style materials (metal, roughness, glass, clearcoat, sheen, emission, brushed metal, smudges, subsurface, procedural wood/marble), water/glass; `render(frames=48, fps=24)` with `t`/`frame` for motion; GIF/Y4M/PNG output; loads/exports common formats; MIT.

**Adopt now:** none required. **Keep on the bench** for: quick path-traced still key art / lighting reference (e.g. gauge or desk), or a hard-surface prop (transformer, valve, cap) exported as GLB if a procedural Three.js version fails the density/look gate. Its "every part reports watertightness/bbox/normals" check is a good reminder for our procedural props.

### 6. sculta — optional offline Rust modelling engine (GPL-3.0)

Fetched README (25 Dec 2026): Sculta-Pipe declarative language with semantic selectors (`top_rim`, `sides`, `vertical`), watertight manifold CSG booleans, `bevel`, `shell`, `subsurf`, `sweep`, `loft`, `text3d`, `pattern_linear/radial`; **assertable spatial contracts** (`| on(base)`, `align`, `assert clearance(a,b)`, `grounded`, `connected`, `section`, `volume`), deterministic lint/critique with contact graph (INTERSECTING/CONTACT/NEAR_GAP/DISJOINT); **zero-GPU 4-view / blueprint preview**; CLI converts STEP/STL/OBJ/GLB/DXF/VOX and 2D SVG→3D; MCP server; ~2.96 MB WASM via npm `sculta-3d` / native Windows binary; GPL-3.0. A `world-taste` example (old Japanese street) was modelled in Sculta.

**Adopt now:** none required. **Bench option** if we need complex precision hard-surface geometry (lattice gantry, transformer, gauge casing, lattice tower) with guaranteed watertightness: write a Sculta-Pipe script, export GLB, load in Three.js. **Caveat:** GPL-3.0 — get a licence sanity check before shipping assets exported from it; prefer pure procedural Three.js for hero props where feasible.

### 7. dream-loop — the loop concept only

Fetched README: 5-step closed loop — (1) AI "dreams" a target screenshot via image generation, (2) build toward it, (3) separate critic compares live screenshot to target and gives feedback, (4) loop until critic satisfied, (5) optionally re-dream a better target. Tested with Codex + image-gen; MIT. Requires image generation — **not allowed** for us.

**Adopt now:** (a) keep the **target → build → independent critic (screenshot vs target) → fix → repeat** loop with a round cap; (b) replace the "dream" step with a **real target**: CC0 reference photo(s) from Wikimedia/Poly Haven or an approved look frame; (c) critic must be a **different agent** from the builder (we already use parallel agents — make it explicit in review hand-offs). This is already recommended in `00-README.md`; dream-loop is independent confirmation of the pattern.

### 8–10. Not used (recorded for completeness)

- **modly** (local AI image→3D desktop app, MIT) — generative mesh; breaks hand-coded/no-AI rule. Not needed: procedural + optional offline exact modelling cover our props.
- **Hunyuan3D-2.1** (Tencent AI image→3D, custom licence) — same; plus heavy GPU and non-OSI licence.
- **image-to-sculpt** (MIT) — uses generated views + Blender sculpt replay; generation side not used. One idea adopted: **"check against a held-out view"** — when reviewing a 3D set, compare renders from a camera we did *not* design the set against (e.g. `away` camera) so gaps the hero angle hides get caught.

---

## Concrete adoption list (what changes in our work)

Added to the look-dev review discipline for the current six agents' outputs and the full film:

1. **Pass ladder in every shot README/report:** `blockout → structural → form → material → surface → lighting → interaction → optimization` — say which pass the delivered clip reaches, and what remains.
2. **Comparison sheet per shot:** labelled pair/triple — reference target (CC0 photo or approved frame) vs our render, best frame + weakest frame; no reviewer grades their own shot without a second agent's critique.
3. **Pre-render geometry/animation gates:** floating props, interpenetration, missing materials/textures, broken normals, objects outside frame, static camera, flat window — check before full render (cheap screenshot pass at 8 fps / stills).
4. **Fixed-camera world-check + slow-mo:** per shot capture `hero` + `away` (opposite the key light) + `motion` frames, log mean luma, % clipped whites (<1–2 %), % crushed blacks, saturation, and a 0.25× strip of moving elements (fans, steam, pulses, needle, Rocketbox idle) to catch frozen/popping motion.
5. **Motion rules for Rocketbox and props:** idle never frozen (breathing, weight shift, head micro-move, blink), secondary motion (steam, cloth/curtain, sway) with lag/settle, no sliding contact, subtle anticipation before the needle slam / bar rise.
6. **Render telemetry in READMEs:** `renderer.info.render.calls` + triangles, ms/frame, load time (`ready_s`), frame count, encode stats. Keep the existing determinism hash on two frames.
7. **Borrow section-cut/x-ray grammar:** data-center cutaway (open side wall/roof strip), transformer bushings/core visible in cutaway, gauge internals (spring/gear) visible through the glass — diegetic, no label walls.
8. **Animated-delivery verification (from `blender-skills`):** sample moving object transforms per frame and report worst-frame continuity error (needle angle, bar height, digit roll, pulse positions, bill draw progress, character bones); fail on jumps.
9. **Held-out camera review (from `image-to-sculpt`):** every set gets at least one review still from a camera not used in the hero path (`away`/`wide`), so "good from one angle only" sets get caught.
10. **Night art-direction numbers (from `world-taste`):** when grading exteriors, set targets from the "Neon night street (after rain)" / "blue hour" entries (deep blue sky, warm 2700 K windows, wet low-roughness ground, restrained bloom) before tuning by eye.
11. **Bench options (only if a hero prop fails):** `bob` (quick path-traced stills), `sculta` (watertight hard-surface GLB, GPL caveat), `blender-skills` (Blender 5.3 offline prop). None installed; none needed for the current look-dev wave.
12. **Optional skill installs later (not now):** `img2threejs`, `world-taste`, `open-3d-skills` support agent skill installers (`npx skills add ...`); we can vendor specific reference docs instead if we want their checklists without adding tools to the repo. No AI-generation skill (`motion-assets`, `dream-loop` step 1) is to be installed for Film 003.

## Things in these repos we are NOT taking

- Any AI-generated images, video, clips, meshes or textures (modly, Hunyuan3D, image-to-sculpt views, dream-loop image-gen, open-3d-skills motion-assets, img2threejs optional Hyper3D/Tripo).
- Paid APIs / hosted generators.
- Blender/Cascadeur/EmberGen-style toolchain adoption right now (offline bench only if needed).
- Copying any repo code or assets into the film. The research notes above are paraphrased summaries with pointers; no code was copied.

## Verification notes

- GitHub API metadata read 25 Dec 2026 (stars/created/licence as shown). Star counts move daily.
- Benchmark/quality numbers in `sculta`, `bob`, `img2threejs` READMEs are self-reported and unverified by us.
- `img2threejs` README/first-party docs fetched; no install, no run. `world-taste` and `open-3d-skills` reference docs fetched and read; no install, no run. `blender-skills`, `bob`, `sculta`, `dream-loop`, `image-to-sculpt`, `modly`, `Hunyuan3D` READMEs fetched and read.
- Nothing from these repos was needed to make the wave-1 look-dev clips; they are process/QA upgrades and optional offline-prop routes.

## Source URLs

- Tweet: <https://x.com/mikenevermiss/status/2136052445700632610> (via fxtwitter API, since X blocks unauthenticated fetches)
- Repos: <https://github.com/wrong-nebula/sculta> · <https://github.com/img2threejs/img2threejs> · <https://github.com/Bndrwe/bob> · <https://github.com/EL4CTEO/blender-skills> · <https://github.com/lightningpixel/modly> · <https://github.com/achimala/dream-loop> · <https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1> · <https://github.com/gokayfem/image-to-sculpt> · <https://github.com/Moh4696/open-3d-skills> · <https://github.com/StarKnightt/world-taste>
- Extra docs read: `img2threejs/docs/ARCHITECTURE.md`; `world-taste/skills/world-taste/references/{art-directions,motion,check,systems}.md`; `open-3d-skills/skills/{threejs-scene,frame-capture,site-check}/SKILL.md`.
