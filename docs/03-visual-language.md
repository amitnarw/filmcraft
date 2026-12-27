# Visual language: film, not dashboard

> **2026-12-25 reference-study update.** For the 2026 Zack D. Films format the dated section at the end supersedes several earlier assumptions here: slow glides with rare cuts, the "one world" travelling camera, 5 to 6 s end holds, soft-shadow-only 42 px Inter captions without outline, and low-motion taste rules. Measured picture grammar is wall-to-wall continuous reframing, multi-location detailed sets, bold outlined captions from frame 0, and dark-impact transitions. Canonical summary: [`09-zack-format-bible.md`](09-zack-format-bible.md) §3 and §4; full spec: [`research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md`](../research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md) §6. The anti-slop banned list still stands; the old type system below applies to Film 001/002, not to a measured-format 2026 Short.

The bar: a frame that could be a still from a film. If a UI designer would call it a "card", "chip" or "stat", it is not allowed.

## The anti-slop banned list (checked on every still)

Source: Sitepeel "AI Slop Website Report 2026" (126 pages: one default font 33%, frosted glass cards 22%, tiny label above every heading 18%, gradient headline word 14%, glowing blobs 13%) and the house audit of v1.

| Banned | Why | Use instead |
|---|---|---|
| Giant ALL-CAPS condensed headline (Archivo Black, 180 px) | Shouts; reads as generated ad | One serif title moment, sentence case, 72–110 px, single colour |
| Gradient-filled words | Decoration standing in for an idea | Solid warm white `#EFEAE0`; amber `#E0A15A` for one accent word if earned |
| Tracked ALL-CAPS overlines (`17–21 DEC 2026 · TWO MISSIONS`) | Tracked caps labels appear 25× more in AI content; eyebrows 14× | Nothing. Let the image open the film |
| HUD chips, leader lines, corner brackets, reticles | "Tech dashboard" costume | Real light, shadow, silhouette |
| Frosted glass cards, rounded panels, icon grids | The single biggest AI-UI tell | The 3D scene itself carries the information |
| Neon bars, glowing floors, 3D columns | Data-viz decoration | Real-world metaphor (81 points of light rising in three waves) |
| Odometer counters, rolling digits, count-up numbers | Stock motion-graphics filler | A year or a number set quietly in serif |
| Accent colours everywhere (blue + gold + red) | No focal point | Lunar greys, warm white, one sunlight amber. Colour comes from the image |
| Caption bars / dark plates / outlined 68 px captions | Cheap "Shorts" look | Inter 500 at 42 px, soft shadow only, sitting in the lower band |

**Motion tells banned as well** (measured from 20 reference shorts in `claude-animated-shorts/references/reports/motion.md`):
- 3-frame snaps, quartic ease-out bursts, flash frames, pops, slams, bounces. Reference camera moves: symmetric ease-in-out, ~10 f in / 10 f out, ~23 f total, median peak 14–16 px/f.
- Dead-static holds. Every hold creeps: push-in 0.14 %/f median (0.15–0.35 %/f in a good short).
- Hand-held sine float. None in the reference. Delete it.
- Impact shake: sign flips every frame (15 Hz), ~3 px, gone in 6–8 f; never a slow 6 Hz wobble.
- No visual change for more than a beat. New line, new image.

## Our type system (v2)

| Role | Face | Size | Setting |
|---|---|---|---|
| Title moment | Playfair Display 400–500 | 72–110 px | sentence case, single colour, max 6 words, letter-spacing −0.01em |
| Year / number | Playfair Display 400 | 88–104 px | tabular, quiet, one per shot |
| Caption | Inter 500 | 42 px | line-height 1.28, `0 2px 14px rgba(0,0,0,0.75)` shadow only, no stroke |
| Attribution / credit | Inter 500 | 26–30 px | uppercase only for real acronyms |

Rules: left-aligned or centred where the composition is symmetric; ≤ 8 words on screen at any moment; text sits inside 9:16 safe area (top 150 px, bottom 300 px); text never over a busy area without a soft gradient scrim; fade in 350–500 ms ease-out, out 300 ms ease-in. Playfair italic is allowed for one word, never for a whole title.

## Palette: "lunar ink"

| Token | Hex | Use |
|---|---|---|
| ink | `#08090B` | space, shadow base |
| lunar grey | `#8C8A85` | regolith mid-tones |
| warm white | `#EFEAE0` | titles, captions, Earth clouds, steel highlights |
| sunlight amber | `#E0A15A` | sunrise rim, engine heat, the one accent |
| blueprint blue | `#3E6B8C` | Earth ocean, thin link arcs (used sparingly) |

The 3D shots stay close to photographic: dusk navy-to-amber for the tower scenes, hard black sky and grey regolith for the Moon, thin blue atmosphere for Earth. No neon. No saturated gold gradients.

## Shot grammar

- **Open on the most dramatic image already moving.** The hook is visual + voice + (tiny) text inside the first second. Our cold open: a booster falling out of dusk into steel arms.
- **One thread carries the film.** The booster → "that rocket has a job" → the Moon base it enables → the whole rocket coming home → footprints vs a place to stay.
- **Camera:** long ease-in-out glides (18–40 f), creeps on every hold, slow orbital push-ins instead of cuts. Cuts only when the place or time changes.
- **Scale contrast:** wide establishing → intimate detail → wide. Alternate.
- **Let the end hold.** Final image and title stay 5–6 s, fade to black, music resolves.
- **Depth:** atmospheric falloff, foreground silhouettes, rim light from a single sun. A shallow, dark, quiet frame is more expensive-looking than a bright busy one.

## Review procedure (A6 Art Director)

For every shot still: (1) is there any banned device? (2) would a child understand what is happening without the voice? (3) is there one clear focal point? (4) is text legible at phone size? (5) does it look like film? Any no → fix before render.

---

## Additions from the skills audit (23 Dec 2026)

Sources: `research/x-skills-audit-2026-12-23.md` §6-7; `vendor/world-taste` (MIT); `doorlessai/explainer-video` (MIT, reference only).

### Before building a world: the declare block

Before writing shot code, write down:

- the place and time of day;
- the one hero shot people will remember;
- the art direction (our Film 001 look C / `lunar-ink-v2`; Film 002 decides its own);
- the camera height and lens feel;
- the realism / density / life dials;
- what real reference (if any) each camera is checked against.

`vendor/world-taste` provides 20 numbered art directions with concrete sun angle, sun colour, hemisphere fill, fog, exposure, palette and signature detail. Use it as a reference for browser 3D worlds; do not copy its natural-world recipes into a paper/industrial film. Reference photos are for looking, never for pasting into the film.

### Frame and text checks

- **Frame 0** is lit, moving and readable at 320 px. No black frame, no fade-in title, no empty space.
- **Readable at 320 px** is a separate check from "looks good at full size". Shrink the still to 180x320 and look.
- **Text overlap check** (the `readcheck` idea from `explainer-video`): no piece of text may touch another text block, leave the safe area, or sit on busy detail without a scrim.
- **Fixed camera names** (hero / wide / detail / away / motion) if we adopt a browser preview; take the same screenshots after every change.
- **Reference next to the frame:** lay the camera still beside its reference (photo or film still) on the contact sheet and fix the biggest difference. Never copy the reference's content.

### What to show / not show (short version)

Show the physical referent of the line, the mechanism, one number made visual, real names and real values on real maps. Hero objects are lit 3D, not clip art.

Do not show glowing brains, robots, circuit-board AI spin, binary rain, frosted cards, HUDs, odometers, fake logos, invented documents, stock-photo collages, or any data that is not in the claim ledger.

### Review loop additions

- Fresh reviewer who did not build the shot; corrections in four fields: where / what is wrong / what changes / what stays fixed.
- Blind A/B for look changes; keep the new one only if it wins.
- Contact sheet at every beat, then a motion strip for animation; look at them.
- Optional audio second opinion: `skills/vendor/earshot` (describe / compare / timeline / critique).
- Full scorecard: `docs/08-research-and-visual-anti-slop.md` §5.

---

## Cinema-grade camera, light and Three.js limits (24 Dec 2026)

Sources: `research/2026-12-24-cinema-grade/01-threejs-capability.md` and `03-directing-and-film-craft.md`; method in `skills/director-pass/SKILL.md`.

### Focal length and POV grammar

- **Declare the focal length (35 mm equivalent) per shot** in the brief and shot code: wide ~18-28 mm (environment, isolation, low child's height), normal ~35-50 mm (neutral, observational), long ~85-150 mm (compression, watching, pressure), macro (tiny worlds, shallow focus).
- Camera height is a point of view: low for a child or an object, eye level for a peer, high for power or overview. Choose per scene; do not default to eye-level medium every time.
- **Three frames per beat:** wide (where), POV (what they see), detail (what it means). Cut between them; do not let a single locked camera carry a whole scene unless it is motivated.
- Move the camera only for a want or reveal. Otherwise the subject moves inside the frame.
- At least two depth planes; lead the eye with foreground shape and light, not UI.
- Depth of field and focus pulls are storytelling tools: focus on the key noun on the key word, keep the rest soft, check at phone size.

### Key, fill and colour script

- Every light is motivated by the world (window, sun, screen, fire, practical). Write the key direction, fill level and rim per act; the turn changes the light.
- Colour script: 2-3 palette states tied to meaning; the shift lands on the turn (Film 002: warm kitchen -> cold teal micro world). One accent colour at a time.
- Procedural wear and asymmetry: noise-driven roughness, edge wear, dust, fingerprints, slight off-axis placement. Pristine defaults read as plastic.
- Half-res DoF/bloom budgets and a declared max light count; measure before adding more. Path-traced hero stills are possible on the RTX 3060 (roughly 1-3 min/frame); sequences are not.

### What Three.js can and cannot carry

| Can (code-first, stylised) | Cannot (move to a DCC/offline path tracer if a film truly needs it) |
|---|---|
| Focal-length cameras, motivated PBR/IBL lighting, DoF and focus pulls, motion blur, fog, particles, instancing, modest physics, procedural sets and props | Authored human characters, production cloth/hair/fluid/destruction, physically exact area-light GI, reliable long photoreal sequence rendering |

- Stay on the pinned **three 0.178 / WebGL** stack for now. Three.js r188 (Dec 2026) with WebGPU/TSL is the future path, but upgrading is a migration (r183+ post-processing/light-probe removals); do not mix the upgrade into a film.
- Headless Chromium defaults to software WebGL (SwiftShader) on these laptops. `remotion.config.ts` sets `Config.setChromiumOpenGlRenderer('angle')`; log the renderer probe and confirm it is ANGLE/D3D11, not SwiftShader.
- Render finals on the RTX 3060; use the Iris Xe for previews and light shots. Blender stays on the shelf until a specific shot needs photographic GI, a hero character or a material Three.js cannot sell.

---

## 2026-12-25 reference-study update: measured motion, look and captions

Sources: `research/2026-12-24-reference-study/` studies 03, 05, 07 and audit round 3; summary in [`09-zack-format-bible.md`](09-zack-format-bible.md) §3 and §4. Measured `[measured]` unless tagged `[seen]`, `[proposal]`, `[unverified]`.

### Motion and transitions (what replaced slow glide and rare cuts)

- **2026 refs average 31.9 composition changes per minute** (p10 to p90 26.7 to 35.6; 12 clips, 238 changes, frame-level 30 fps): **95.8% fast continuous reframes (228)**, 2.5% brightness-extreme/dark-impact transitions (6, black/impact spikes, not fade ramps), 0.4% dissolve (1), **1.3% strict hard cuts (3)**; 10/12 clips have zero hard cuts. Non-hard 98.7%.
- **Raw motion 28.3 %H/s** median (p10 to p90 22.3 to 29.9), 21.7 excluding transitions, 21.1 10%-trimmed, local residual 8.8 px/step. "Camera share" 0.61 excluding transitions is an affine-vs-residual magnitude index, not an energy decomposition. Transition steps are 19.1% of 0.1 s steps and carry 37.6% of raw motion.
- **1 s raw tile jumps 47.6/min** median (81.6% of seconds; upper 85% of frame 47.4/min), a coarse alias of the ~1.4 s reframing rhythm, not an edit count. 0.25 s histogram "cuts" (5.2/min) are a 5.4x undercount and 0/44 are hard cuts; saturating local peaks near 19/min are not an edit rate.
- **Old Film 003:** 4.2 changes/min, 6 changes in 85.6 s, 6/6 hard cuts, median interval 8.43 s, 22 s quiet stretch, raw motion **3.0 %H/s** (about 9.4x less than 2026), 1 s jumps 6.3/min.
- **Old rules corrected:** "camera glides 18 to 40 frames and cuts only on place/time change", "slow orbital push-ins instead of cuts", "stills/dioramas", "one world travelling camera" and "let the end hold 5 to 6 s" do not describe the 2026 format. The format uses multiple locations (1 to 12, median 4; 15/25 visit 3 or more) and setups (8 to 20, median 13), continuous base camera motion, snap zooms/pans/whips/motion-blur matches between locations, and a short tail. The anti-slop rule against sloppy pops still applies: fast reframes are designed camera/transition moves, not random shake or flash.
- **Film 003 build target** `[proposal; 05 §6]`: **17 stages + 8 named internal reframes (IR1 to IR8) = 25 changes over 44.9 s = 33.4/min**; **0 or 1 hard cut ideal**, up to 5 only as a documented fallback (80% or more continuous); no dissolves; every stage has a continuous base move plus 1 to 2 micro-changes (graphics/prop/action) so 1 s tile jumps reach 40/min or more; raw flow 20 to 30 %H/s; local residual 7 to 11 work-px. Judge on frame-level composition changes, transition class, 1 s jumps and flow, not cuts/min.
- **Motion measurement caveat:** gross displacement includes camera, subject, FX and graphics; camera-vs-subject attribution and fast-reframe sub-classes (whip vs snap-zoom vs crop-reframe) are `[interpretation]`/unmeasured.

### Look, lighting and detail

| Metric (2026 n=25 unless noted) | p10 | Median | p90 | Old Film 003 |
|---|---:|---:|---:|---:|
| Brightness mean | 78.6 | **101.6** | 142.3 | 61.9 |
| Contrast mean | 40.9 | **47.1** | 54.2 | 49.1 |
| Brightness span (frame p90 to p10) | 42.6 | **70.2** | 91.5 | 111.9 |
| Saturation mean | 61.2 | **100.1** | 129.7 | - |
| Edge density mean | 0.0536 | **0.0755** | 0.0979 | 0.0523 |

- **Two lighting families:** high-key, clean, saturated, smooth stylised 3D for most topics (brightness median 101.6; high-key sets 130 to 185), or low-key warm-practical/cool-ambient night for true stories (brightness 58 to 93). Practical motivation is visible: fluorescent ceiling grids, cabin strips, sodium streetlight through taxi windows, monitor glow, warning beacons. Contrast stays narrow (p10 to p90 40.9 to 54.2) while brightness span varies. Old Film 003 sat at the 5th percentile for brightness and edge density and had bimodal black/cream swings (span 111.9, CV 0.81).
- **Detail gap is wider than raw numbers:** a 1080p to 144p transcode depresses edge density 7.3%, contrast 1.4%, colourfulness 1.7%, motion 4.8%, and inflates histogram diffs 16 to 19%; bias-corrected reference edge median is about 0.081 to 0.083. Environments are dressed (shelves, posters, furniture, ceiling grids, racks, signage, props), with 25 to 60 objects per stage target and macro/cross-section detail hits every few beats. Edge density measures clutter/detail, not quality; the cleanest high-key explainers sit at 0.036 to 0.06.
- **House targets** `[proposal; 03 §4.2, 05 §6.5]`: grade per metric against p10 to p90 bands (never an all-pass point box: 0/25 refs pass all 10 point gates, 5/25 pass all 10 bands); brightness span 55 to 90; clip mean brightness about 95 to 120 via duration-weighted stage mix (high-key 115 to 155, dusk 85 to 115, low-key 65 to 90, at most one stage below 65); edge density goal about 0.075 or more; contrast 42 to 54.
- **Humans and ceiling:** **24/25 viewed 2026 sheets contain human-like characters**; only `68QZgeWnMYo` (animals) has none; no pure no-character 2026 clip remains in the 25; 2025 `KpxhAYKfZFE` is the nearest no-character reference. A no-character technical explainer is an outside-modal variant; judge the look test against that variant and record it. **All closeness percentages are untested forecasts** (the old "65 to 75%" was withdrawn); Three.js forecasts are high for motion, captions/UI, maps and graphics, medium-high for lighting mood and hard-surface technical worlds, medium for lived-in interiors, low for faces/acting, animals, cloth/hair and organic simulation `[interpretation]`. Use implied humans (silhouette, gloved hands, lived-in props) if a human trace helps.
- **16 GB laptop budget** `[proposal]`: 1.5 s/frame average or less, 2.0 s/frame hard, 60 min total or less, RAM 12 GB or less, VRAM 5.5 GB or less, disk 15 GB or less; 4 sub-frames only on snap windows (1.5 to 2.5 s total), velocity blur elsewhere, instancing, 1 to 2 shadow lights, baked contact shadows, atlases 2K or less, one half-res post pass. Stage 3 look test must use the hardest 2 to 3 stages (data hall, map/ledger, night pull-back) with final post, captions and motion blur. No concurrent TTS and 3D render (VoxCPM2 peak 6214/6441 MB).

### Captions (replace the old type-system caption row)

- **2026 measured (12 clips, 480x854):** first onset **0.10 s or less** in all 12 (4 at 0.000, 7 at 0.033, 1 at 0.100); present 98.9% of duration; **66.7 chunks/min** (p10 to p90 62.2 to 70.4); **2 words per chunk** median (mean 2.50, max 5); chunk **0.867 s** median (p10 to p90 0.533 to 1.301); **99.8% direct swaps** (gap median 0, max 0.266 s); **white fill 2.22 to 2.58% H** (median 2.22, about 19 to 22 px at 854); **outline-inclusive envelope 2.93 to 3.16% H** (median 2.93); **centre 77.46 to 78.40% H**; width 42.5 to 55.2% W; one line; white RGB 253 to 255 (mostly 255,255,255), near-black outline about (17,14,14) plus soft shadow; no box, highlight colour or opacity fade.
- **Old house caption row superseded for this format:** Inter 500 at 42 px, soft shadow only, no stroke, 3 to 4 words, 38 to 42 chunks, 4.5 to 6% glyph height and 0.5 s first caption are withdrawn. Use white fill + dark outline + soft shadow, 2 to 3 words per chunk. The old 03 "68 px captions = cheap Shorts look" objection is not supported by the measured 2026 format: bold outlined white captions are the format grammar, while generic HUD/card decoration stays banned.
- **Film 003 target** `[proposal; 05 §6.4]`: 48 to 52 chunks for 134 tokens / 44.9 s (about 64 to 70/min), 2 to 3 words per chunk, direct swaps, first caption 0.10 s or less (target frame 0), fill 2.2 to 2.8% H, envelope 2.9 to 3.2% H, centre 77.5 to 78.4%, switch error 0.10 s median or less. Last caption clears 0.3 to 0.4 s before the end or holds (record the house choice); no serif end line, no closing card, no CTA. Old Film 003: first onset 1.30 s, 36 chunks (25.2/min), 1.53 s chunks, 0% direct swaps, fill 1.17%, warm off-white fill, last caption ends 7.07 s before the end.
- **Still unverified at 1080p:** exact font family, stroke weight beyond +/-3 px, shadow depth, pop-in, bloom, halation, DOF, grain, vignette and lens; treat house values as starting points until a 1080p reference pass. In-world legible text is not echoed in captions; captions transcribe speech only `[seen]`.

### Clean shot list reminder

New line, new image still holds, but "image" means a new composition or a strong internal reframe, not a new card. Show real referents (grid, plant, auction, monitor, law, bill, kitchen); do not show HUD chips, frosted cards, odometers, fake documents or any claim not in the ledger. Full measured stage blueprint: [`05-synthesis-film003-rebuild-spec.md`](../research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md) §6 and [`09-zack-format-bible.md`](09-zack-format-bible.md) §3, §4, §7.
