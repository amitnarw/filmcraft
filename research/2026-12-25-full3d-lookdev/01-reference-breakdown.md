# 01 — What actually makes the Zack D. Films-style short read “premium”

**Research date:** 25 Dec 2026 · **For:** Film 003 v4 (night power-bill film, 14 shots, 9:16, Three.js/WebGL)
**Method:** fetched public pages on 25 Dec 2026, read the measured claims against each other, and inspected nine public maxres YouTube thumbnails (saved in `_refs/`). No claim below is from a private dashboard or from watching whole episodes frame by frame; where the record is thin, it says so.

---

## 1. Evidence ledger — what is strong, weak, or unknown

| Source (fetched 25 Dec 2026) | Type | What it actually gives us | Confidence / limits |
|---|---|---|---|
| [Value Animate — “How to make videos like Zack D. Films: what's known, and my method”](https://valueanimate.com/guides/zack-d-films-style-videos) (28 Nov 2026) | Competing tool vendor; self-reported study of 119 Shorts + 10 frame analyses | Median **82 words / 31 s**, **2.76 words/s**; first sentence median 17 words ending at **6.2 s**; a new view about every **3.0–3.2 s**; **no extra labels beyond captions in 8 of 10** sampled Shorts (median 0% at nouns); hard cuts 0–6/min (6 of 10 had none); brightness ≈0.5 with 4–11% near-black (group medians); 68% contain a “But” turn (first at ~10.3 s); no follow/subscribe asks in 119; music library tracks matched in 8 of 13, sitting 19 LU under voice | **Medium** for format statistics (method and files are described but not independently replicated); **Low–medium** for “his look” because the author explicitly says his own reels do not share the look |
| [Townrule — “How Zack D. Films makes his videos”](https://townrule.com/guides/how-zack-d-films-makes-his-videos) (updated 13 Dec 2026) | Competing tool vendor; 51 Shorts duration census + 4 transcripts | 48 non-fiction Shorts ran **21–59 s**, median **34 s**, middle half **31–37 s**; 4 transcripts have **66–100 words**, read at **2.6–3.0 words/s**; structure = mid-action premise → “But” → 2–3 escalating steps (usually a number) → final “But” punchline; pictures described as **semi-realistic 3D: close-ups of people, the inside of the body, real landmarks, objects, and things falling or toppling** | **Medium** for durations/transcripts; look description is qualitative. Also separates what is *not* public |
| [Quickdraw job call for Zack D. Films contract animators](https://quickdrawanimation.ca/opportunities/job-postings/zack-d-films-animator-wanted) | Job posting quoting the company | Contract 3D animators make **20–45 s clips** with producers; duties: **character animation, camera work, lookdev, shader effects, simulations**; **$1,000 flat fee per project**; 40 projects/week across the team; goal of **8 days** delivery; unpaid 9:16 test | **High** for what the company asks of contractors; undated on page |
| [Blender Artists — Zack_D_Films paid 3D generalist post](https://blenderartists.org/t/paid-3d-generalist-opportunity-1000-per-project-multiple-candidates-welcome/1595106) (May–Jun 2025) | First-party forum post + correction | Same $1,000-first-project / multiple-hire model; correction thread confirms the test is unpaid and the earlier “paid test” wording was a drafting error | **High** for hiring model; note the account used AI to draft the post, which says nothing about the videos |
| [Hollylist repost of the 2026 “3D Generalist” ad](https://www.hollylist.com/job/3d-generalist-XHqR9fNScoYkvejt4) (6 Feb 2026) | Repost of company ad | “20–45 second 3D clips”; “scroll-stopping, top-tier visuals”; high-craft character animation, camera, lookdev, shader effects, simulations; **if the test takes longer than one day at a high standard, the role may not fit**; **Blender proficiency is a major plus**; asks which software the applicant knows best | **High** for stated standards; the live Recruitee page now 404s |
| [Chris Reilly portfolio — Zack D Films](https://supersets.chrisreillyportfolio.com/zackdfilms.php) | One working contractor’s case study | 100+ short films, claimed 3B+ views; uses **Blender, Cascadeur (physics-assisted character animation), BlenderKit, After Effects, EmberGen, Flamenco render manager**; starts from **templates**; combines royalty-free content, custom modelling, character animation, compositing and physics simulation; each film is a historical/scientific/medical topic on a very short turnaround | **Medium–high** for *this one artist’s* workflow; it is **not** proof that every contractor uses this stack |
| [ReelPantry teardown — @zackdfilms (YouTube)](https://www.reelpantry.com/teardown/zackdfilms-youtube) (Oct 2026) | Competing tool vendor; 8 Shorts measured | Median **35 s**, **18.4 cuts/min** (shot every ~3 s); **38% static camera**; framing: medium 36%, close-up 26%, medium-wide 14%, medium close-up 10%, wide 7%; 162 wpm; 63% cold-open story hooks. Its TikTok sibling teardown (8 videos) gives ~2.5 s/shot, 34% static, 39% medium | **Low–medium**: tiny sample, vendor content, and the “static” label conflicts with the marketing claim below; still useful as a corrective to “every shot is a moving camera” |
| [ChannelRecipe — “How to make videos like Zack D Films”](https://channelrecipe.com/how-to-make-videos-like-zack-d-films) | Competing tool vendor; 104 Shorts / 2,046 shots “optical flow” | **99% of shots already moving on first frame**; median shot **1.4 s**; **61% push in/out** (~1.8× subject size change); **4 locations** in a typical Short with one home base | **Low** on exact numbers: “1.4 s median” conflicts with Value Animate & ReelPantry (~3 s), and no method/data is shown. Useful only as directional support for constant motion, push/pull and home-base returns |
| [Saidox AI — “How to Make Zack D Films Style Shorts With Claude + Blender”](https://saidoxai.com/blog/zack-d-films-style-shorts-claude-blender) (30 Nov 2026) | Affiliate tutorial / AI tool marketing | Says a person “looks real”, most shorts use a plain sky-blue background, camera **always moves, never shakes**, one smooth in/out move per shot, transitions land on a word, face carries calm→curious→shocked; claims 13 Shorts checked (7 start “If you”) | **Low**: affiliate post, tiny unverified sample. Its look claim describes only the sky-blue “fact” sub-format, not the interior/medical/bunker shorts |
| [Jayadev Rana — Zack-style shorts in headless Blender](https://jayadevrana.in/work/zack-style-3d-shorts-blender/) | Freelancer portfolio / method write-up | Claims 3,973 Shorts + 50 frame analyses: ~170 wpm, mostly one continuous camera move with median ~1 cut, sky-blue gradient void, semi-realistic humans, colour-coded effects | **Low–medium**; self-promotional and thin on method. Directionally consistent on camera continuity and colour-coded effects |
| [Value Animate's transcript sweep / job-ad links](https://valueanimate.com/guides/zack-d-films-style-videos) | Same as above | Only software named by the company is **Blender** (as a plus); one artist names the wider stack; **AI use, narrator identity, team size, exact renderer, per-video budget are not publicly confirmed** | Use this as the honesty boundary |

**Bottom line on the record:** the format is well documented (length, pace, structure, contractor production, Blender preference, fast turnaround). The *visual craft* is documented mostly by third-party vendors measuring a handful of videos, plus public frames and one contractor’s tool list. There is no published shot-by-shot breakdown by the channel.

---

## 2. What the measurements support — and where they conflict

### 2.1 Confirmed / first-party
- Clips are **20–45 s**, vertical, built by **contract 3D generalists** working with producers; the company screens on a **9:16 test project** and expects fast turnaround (a day for the test at a high standard; 8-day delivery goal on the job call).
- **Blender is preferred**, not the only allowed tool. The only other named tools come from one contractor (Cascadeur, BlenderKit, After Effects, EmberGen, Flamenco).
- The work is explicitly **character animation + camera + lookdev + shader effects + simulations**, not one of those alone. This matches what the viewer sees: a moving camera through built 3D spaces with things happening in them.
- AI use is **not confirmed either way**; treat “AI-made” claims from tool vendors as unverified marketing.

### 2.2 Converted into usable numbers
| Dimension | What the studies roughly agree on | Spread / caveat | What we should design to |
|---|---|---|---|
| Length | 20–45 s clips; studies put typical Shorts around **31–35 s** | Townrule median 34 s; Value Animate median 31 s; ReelPantry 35 s | 46–49 s is slightly longer than his typical Short, but fits the 20–45 s clip + returns/hold rhythm; **do not pad**; keep each shot earning its slot |
| Narration pace | **2.6–3.0 words/s** (155–180 wpm) | Third-party vendor pages say 162–170 wpm; Value Animate 2.76 w/s | Voice is locked elsewhere; picture timing must follow sentence/phrase beats |
| Shot / view turnover | **A new visual beat roughly every 2.5–3.5 s** | Value Animate ~3 s; ReelPantry ~2.5–3 s; ChannelRecipe says 1.4 s (outlier, low trust) | Our 14 shots over 46–49 s average **3.3–3.5 s** — in range. Inside longer shots, add a second visual beat (light change, reveal, pulse, focus pull) at ~1.5–2 s |
| Camera motion | Strong evidence of **constant motivated moves** (push/pull/orbit/crane) in moving-camera studies | ReelPantry labels 34–38% of his shots “static”; ChannelRecipe says 99% moving on frame 1 | Our brief is stricter: **no locked-off frames**. Every shot has displacement or a clear camera move; do not confuse “moving” with “shaky” |
| Moves | 61% push/pull, roughly 1.8× subject size change | Single low-trust study | Use push-ins for bill, gauge, rule, server aisle; cranes for town/grid; we already have this in SPEC |
| Framing | Medium and close-up dominate; wide is rare (~7–14%) | ReelPantry 8-video sample | Mostly medium/close/macro. Wide shots are **earned reveals** (3, 7, 8, 11, 13, 14), not default coverage |
| Locations / world | A small set of connected sets with **one home base** the film returns to | ChannelRecipe says 4 locations, 1 home base; Value Animate says “one 3D world”; ReelPantry samples show real cuts | We already have the right shape: **kitchen home base + data center + backup/gauge + town grid + law desk/street**. Shots 3/8/14 must visibly connect worlds (through window / pull-back) so it feels like one directed world |

### 2.3 The conflict to hold in mind
“One continuous camera move through one world” (Value Animate / Jayadev Rana) and “18 cuts/min, 4 locations, 38% static camera” (ReelPantry / ChannelRecipe) cannot both be literally true of the same sample. The most defensible reading:

> **His films cut often between shots inside a small, recurring 3D world; a large share of shots are moving camera moves, and many cuts are replaced or softened by continuous moves, object wipes and match transitions. He does not use 2D label walls.**

For Film 003 that becomes: **continuous camera moves inside each shot, graphic match cuts between related worlds, home-base returns, and no static establishing cards.**

---

## 3. Visual evidence from nine public thumbnails (`_refs/`)

These are YouTube `maxresdefault` thumbnails pulled on 25 Dec 2026. A thumbnail is a *chosen* frame, not a random sample; use it for style grammar, not statistics.

| File (`_refs/`) | What the frame shows | What it proves about the look |
|---|---|---|
| `ttuKeS5k4Uo-maxresdefault.jpg` | Extreme macro of a stitched forearm; warm skin, black hair, white thread; blue/cyan field at left; dark vignette | **Macro scale + single hero object + warm/cool split + edge falloff.** Real surface texture matters more than polycount |
| `RQ6-QBj-tYE-maxresdefault.jpg` | Pencil-sharpener “impossible internal world”: a giant blurred thumb against a sharp orange rod, a beaver, a worker with an axe, gears, saturated electric-blue interior | **Layered FG/MG/BG occlusion, foreground out of focus, literal impossible-camera world, strong complementary blue/orange palette, tactile textures** |
| `a0P568ldsYk-maxresdefault.jpg` | Helicopter hovering over green parachute cargo in a bright cyan sky above desert ground; caption “drifted over” | **Bright, saturated, clean silhouette read; simple colour blocking; one subject; heavy contrast at object edges** |
| `zBoZkXRHAmI-maxresdefault.jpg` | Pilot in a cockpit with acid-green canopy light, red sweater, green trim, grey panels; caption “around them” | **Game-cinematic characters, not photoreal.** Colour blocking and lighting sell it; a tight vertical frame and environmental practicals do the work |
| `6Ba6kREP1w4-maxresdefault.jpg` | Patient in bed, ribcage/kidney anatomy glowing cyan/pink through the pyjama; caption “you need a kidney” | **Diegetic 3D VFX overlay**, not HUD chips: the explanation is a glowing 3D object *on* the person, cool palette, props/linen texture still visible |
| `xcGZNNWPIA0-maxresdefault.jpg` | Man at a worn wooden table with an open tin can and pale food; green walls, wall lamps, metal bunks, heavy vignette | **Interiors are built and dressed**: textured walls, real furniture, multiple practical lamps, props in front and behind. This is the closest thumbnail to our kitchen/law-desk lighting problem |
| `pfUSXlZd6VE-maxresdefault.jpg` | Two surgeons in saturated green scrubs over a teal-draped patient, cool clinical light, instruments on a tray; caption “so they just removed” | **Bold single-hue costume/scenography**, strong overhead practicals, shallow DOF; semi-stylised faces still read because staging and light are clear |
| `RiGrOXSb8g4-maxresdefault.jpg` | Man in grey shirt crossing his arms on a clean deep-blue studio field; rim light on hair/shoulders; caption “But instead of” | **Studio-clean “void” shot** used as a beat; soft cool key + rim; typography is only the caption; the blue field carries the mood |
| Unviewed extra `UnMNFbVDmOs-maxresdefault.jpg` (in `_refs/`, not analysed) | — | Kept for completeness; not used for claims |

### What the thumbnails contradict
- **“Photoreal” is false.** Several frames are clearly game-cinematic (pilot, patient, blue-background man). The premium impression comes from **composition, lighting contrast, saturated production design, shallow focus, motion, and sound**, not from photoreal humans.
- **“Always sky-blue void” is only one sub-format.** Interiors, bunkers, and operating rooms are dark, warm/cool mixed, and dressed. Our night film should not copy the sky-blue fact-explainer palette.
- **“Always moving camera” cannot be verified from stills**, and one data source says otherwise; our brief’s always-moving rule is a deliberate upgrade, not a claim about his average.

---

## 4. What actually makes it read “premium” (the causal model)

Ranked by how much each one separates his frames from cheap code-3D:

1. **A legible subject doing something literal, framed with intent.** Every sampled frame answers “what is the picture of?” in <1 s. Captions say a few words; the image shows exactly that thing. The camera is close enough that the subject fills a large part of a vertical frame. No frame is a generic wide “and then…” shot.

2. **A camera that behaves like a person in a world, not a slideshow zoom.** Moves are smooth, motivated, single-direction per beat, with foreground parallax and a clear destination. Thumbnails repeatedly use foreground occlusion (blurred thumb, can, arm) to create depth. In our pipeline this is cheap to do well and is the #1 fix for the v3 “static room”.

3. **Rich, populated staging with 3 depth planes.** Even a “void” shot has a rim-lit body and a textured shirt; the interior shots have wall lamps, furniture, props, layered depth. There is almost always something in front of the subject, something behind, and a light source or bright accent in frame.

4. **Bold colour scripting.** Strong single-hue blocks (green scrubs/teal drapes; red sweater/acid green cockpit; warm skin/cyan field; green shirt/warm wood/green walls) plus deep falloff around the subject. The palette is *designed*, not white-balanced. For us: **amber/2700K = home, cost, law, human; cyan/7000K = data centers, AI demand; deep blue = night world; red = bill cost line/warning; gold/cyan streams = money/kWh flow.** Keep those assignments consistent across all 14 shots.

5. **Semi-realistic tactile surfaces at the hero scale.** Skin pores, cloth, tin ribs, wood grain, wall grime, paper, metal. Where models are weaker (side characters, background) they are smaller, softer, darker, or out of focus. **Cheap 3D exposes low-poly toy assets in the foreground with flat lighting.** We do not have semi-realistic prop assets locally, so hero props must be modelled with bevels, layered geometry and generated/CC0 PBR textures.

6. **Explanation is *inside* the 3D world.** A glowing line on a bill, x-ray kidneys on a body, pulses along wires, streams feeding a physical stack, a miniature data centre on a law document. Not callout boxes, not jargon chips, not a diagram overlay. Text beyond captions is almost absent (0% extra labels in 8 of 10 sampled Shorts). Our film permits exactly three small caveat/figure elements (cap, $29.4B + caveat, rulemaking caveat); everything else must be physical.

7. **Scale shock / impossible camera.** The repeatable formula is everyday object → camera goes inside/under/through → a world-scale or miniature mechanism explains it (sharpener gears, body interior, ocean floor, town-as-grid). Our shot list has the same engine: kitchen → city grid from the window → data-centre aisle → gauge macro → town-sized money stacks → law-desk miniature → pull-back to the house. **The transitions and scale contrasts are the spectacle**, not any single model.

8. **The world keeps moving when the subject stops.** Secondary motion is constant: smoke/steam, traffic, glowing pulses, practical lights, cloth, water, things falling. Our SPEC minimum of 2 secondary motions per shot is table stakes; the best shots should have 4–6.

9. **Lens and finish discipline.** Shallow DOF on close-ups, dark vignette, sharp hero + soft surroundings, controlled bloom, bold contrast. Good 3D looks like it was photographed. Bad code-3D looks like a viewport screenshot: everything uniformly sharp, flat ambient light, grey materials, no falloff.

10. **Sound is half the style.** Value Animate’s one clearly measurable sound finding: music sits about 19 LU under the voice, library cues from frame 1; the videos are built to be watched with sound on. (No audio in our look-dev clips; mix is a later department.)

**What is not the secret:** photoreal humans, a particular renderer, an enormous polycount, or AI generation. One contractor does 100+ films in Blender with templates, stock assets and simulations; the channel’s own ads ask for lookdev, camera and simulation craft.

---

## 5. Shot-level style rubric for Film 003

Use this for every shot review. It is deliberately stricter than the observed average (night film, always-moving camera, no labels) while borrowing the grammar above.

### 5.1 Format and cut rhythm
| Rule | Target | Evidence / why |
|---|---|---|
| Shot length | 2.5–5.5 s; our 14-shot plan = 3.3–3.5 s average | Matches 2.5–3.5 s turnover consensus; 5 s shot (11, 14) needs an internal beat at ~2–2.5 s |
| First frame already in motion | Yes, every shot | Moving-camera studies; our non-negotiable #4 |
| Internal beat | At least one extra visual change inside any shot >3 s (focus pull, light state change, reveal, pulse arrival, needle hit) | Keeps picture moving at the edit rhythm while camera continues |
| Transitions | Match cut / continuous move / object wipe preferred; no fade-to-black padding | Home-base returns and “one world” reading |
| Camera move | One dominant move per shot (push, pull, crane, glide, slide + rack focus), eased with a clear start and settle; no shake; handheld micro-drift ≤ 1–2 cm equivalent | “Smooth, never shaking”; fix for v3 static feeling |
| Framing mix across film | Majority medium/close/macro; wide only as reveals (3, 7, 8, 11, 13, 14) | ReelPantry framing mix, adapted to vertical film |

### 5.2 Frame density (hard floor from SPEC, expressed for review)
- **≥ 8 distinct, identifiable set objects** spread over **FG / MG / BG**; at least 2 in FG, 3 in MG, 3 in BG. (SPEC says 8–12+ across foreground/midground/background; aim for 12–18.)
- **≥ 1 foreground framing element** (door jamb, bill corner, fence wire, bokeh bokeh practical, rack upright, bar edge, pen, rooftop) in most shots — this is what makes a move feel 3D.
- **≥ 1 visible practical light source** in frame (lamp, sodium wall-pack, overhead LED strip, gauge backlight, desk lamp) in every interior; exterior unity via lit windows/streetlights/beacons. Bloom must originate from something the audience can see.
- **≥ 2 independent secondary motions** besides the hero action/camera (aim 4–6): steam, fan, LED blink, traffic sweep, tree sway, curtain/paper flutter, blinking beacon, flowing pulse, dust motes, lamp flicker, window lights changing.
- **≥ 3 PBR material classes** in every shot (e.g. rough wood/paper/fabric, metal, wet/glass/gloss, emissive/light, skin). Never a one-material set.

### 5.3 Light and colour
- **Warm/cool split is visible:** warm practical pool ≈2700 K (amber/orange) against cool exterior/ambient ≈7000 K (deep blue/cyan). Exterior night shots can be mostly cool with one warm human window (8, 14) or amber cost pulses.
- **One key + one rim/fill logic per shot.** Key = motivated practical; exterior = sodium flood/moon/rim. Use cool rim on character/hardware to separate from background. No flat ambient-only lighting.
- **Contrast with readable shadows:** propose look-dev gates (calibrate after first stills, not universal truths): mean display luma **0.18–0.42** for night exteriors, **0.28–0.50** for warm interiors; ≤ **1.5%** of pixels near-white except the tiny practical core; shadow luminance not crushed (P5 > ~0.012); the hero subject and its key prop must be readable in a 270-px-wide phone thumbnail.
- **Consistent story colours:** cyan/blue-white = data centre/AI demand; amber/gold = warmth/home and cost flow; red = bill line/warning/price; acid green allowed only as tiny status/indicator accent; no random neon palette.
- **Bloom disciplined:** threshold above lit diffuse surfaces (≈0.9–1.1 linear luminance in HDR), strength 0.15–0.45, radius 0.35–0.65; only lamps/emissives/pulses should halo. If bloom halos paper, skin or sky, it is wrong.

### 5.4 Materials, scale and text
- **Hero props are close enough to inspect** and built with chamfers/bevels, thickness, layered parts, high-res generated or CC0 textures, roughness variation, edge wear, decals/smudges. A flat box with a colour is never a hero prop.
- **Toy-pack rule:** raw Kenney/KayKit/polypizza low-poly assets may only appear as distant, darkened, fog-separated massing or as deliberate diorama-miniature elements; no raw toy asset in a hero close-up. Quaternius Downtown PBR modules are the only local set that can plausibly stand in midground with PBR override + night lighting (see `03`).
- **Windows/doorways are real portals** with parallaxing 3D exterior and visible depth layers; never an emissive picture plane.
- **Text discipline:** only in-world text (bill print, gauge numerals, law document, rolling meter) and the 3 claim-required small overlays (cap/exact figures; $29.4B + Monitoring Analytics / four-auction caveat; rulemaking caveat). No HUD chips, arrows, callout boxes, label walls, stacked stats, or “AI” jargon badges. Captions live in the caption layer, not in the 3D plate.

### 5.5 Motion and simulation
- **Every shot has a “living world” layer** (ambient, continuous) and one **story action** (controlled, timed to voice). They must be separate: a pulse arriving is the story; fans/LEDs/traffic keep running underneath.
- **Motion should have weight and follow-through:** needle overshoots and settles; bar rises with subtle bounce; steam curls and dissipates; car headlights sweep across surfaces, not just a car sliding; paper edge lifts; lamp dims then recovers. Use deterministic easing; avoid linear robot moves.
- **Subframe accumulation** (3 samples final; 4 for hero/fast shots) turns fast camera, fans, needle slam and pulse streaks into true shutter blur rather than harsh 30 fps strobing. It doubles as supersampled AA on thin lines, wire catenaries, LEDs and paper edges.

### 5.6 Pass/fail lens for a 3–5 s look-dev clip (each shot)
A shot **passes** only if **all** are true:
1. **Density:** ≥ 8 distinct set objects across FG/MG/BG; ≥ 3 material classes; ≥ 1 visible practical; nothing floating / clipping / z-fighting in sampled frames.
2. **Life:** camera path shows real translation/rotation/focal change (perspective shift visible between first and last frame); ≥ 2 independent secondary motions are visible without pausing; the story action is unambiguous.
3. **Window/exterior rule:** if a window is in frame, its exterior has 3D parallax (camera move changes relative positions) — no flat emissive plane.
4. **Finish:** controlled bloom only on practicals/emissives; readable shadow and highlight detail; warm/cool split; hero in focus when it matters; DOF only where specified.
5. **Text/label rule:** no label walls; any on-screen text is either in-world or one of the permitted small caveats; legible at phone size.
6. **Technical:** GPU ANGLE renderer logged, zero console/page errors, deterministic re-render hash on 2 sampled frames, 1080×1920 @ 30 fps, passes enabled per rubric.
7. **Style:** a viewer can say what the shot is “of” in one sentence within 1 s, and the image matches the voice line literally.

Any of these is a **fail**: empty midground/background, flat window, static frame, toy asset in hero close-up, over-bloomed practical halo washing the subject, clipped-white skin/paper, text-wall overlay, camera shake, missing secondary motion, or a shot that needs its caption/label to be understood as a 3D scene.

---

## 6. What Film 003 should borrow — and what it should not

**Borrow**
- One literal picture per voice line; camera as a traveler; home-base returns (kitchen).
- Small set of connected worlds; crane/pull-back reveals; push-ins to hero props; macro insert logic; tactile surfaces and practicals.
- Colour-coded explanation inside 3D (red cost line, cyan data feed, pulses on wires, physical stacks, miniature data centre).
- Constant living secondary motion; smooth single-direction moves; strict text minimalism; strong finish.

**Do not borrow**
- Sky-blue fact-explainer void as the default palette (our brief is a night film with warm/cool contrast).
- Uncritical “always static-free” claims or “photoreal” claims; the reference itself mixes game-cinematic frames with stronger ones.
- Catastrophe/body-horror shock subjects or falling-object slapstick; our script is a slow-burn cost reveal.
- Fast whip/cut chaos that hides unclear geometry. Our edit has 14 deliberate shots; clarity beats speed.

**Biggest risks specific to our pipeline**
1. Local assets are stylised toy packs, so hero shots will look cheap unless we model hero objects and texture them (this is the #1 look risk; see `03`).
2. Temptation to use flat labels/diagrams to explain the bill, grid and cap; resist — make the explanation physical.
3. Motion blur/subframe cost and GTAO/DOF stacks on an integrated AMD GPU; benchmark each shot at 1080×1920 early and drop AO/bloom passes where they do not show.
4. Under-lit night scenes that become muddy on phones; test stills downscaled to 270 px wide, not only in the desktop viewer.
5. Screen-space passes (GTAO/Bokeh) can leak or halo across transparent steam/glass; order passes and tune per shot rather than using one global stack blindly.

---

## 7. Source list (all accessed 25 Dec 2026)

1. Gregor / Value Animate — *How to make videos like Zack D. Films: what's known, and my method* — https://valueanimate.com/guides/zack-d-films-style-videos (28 Nov 2026).
2. Townrule — *How Zack D. Films makes his videos* — https://townrule.com/guides/how-zack-d-films-makes-his-videos (updated 13 Dec 2026).
3. Quickdraw Animation Society — *Job Call: 3D Animator Wanted for YouTube Channel* — https://quickdrawanimation.ca/opportunities/job-postings/zack-d-films-animator-wanted.
4. Blender Artists — *Paid 3D Generalist Opportunity – $1000+ Per Project* — https://blenderartists.org/t/paid-3d-generalist-opportunity-1000-per-project-multiple-candidates-welcome/1595106 (27 May–26 Jun 2025).
5. Hollylist — *3D Generalist, Zack D. Films* — https://www.hollylist.com/job/3d-generalist-XHqR9fNScoYkvejt4 (6 Feb 2026).
6. Chris Reilly — *Zack D Films* portfolio — https://supersets.chrisreillyportfolio.com/zackdfilms.php.
7. ReelPantry — *How to make YouTube shorts like Zack D. Films* — https://www.reelpantry.com/teardown/zackdfilms-youtube (updated 3 Nov 2026); sibling TikTok teardown — https://www.reelpantry.com/teardown/zackdfilms92.
8. ChannelRecipe — *How to make videos like Zack D Films* — https://channelrecipe.com/how-to-make-videos-like-zack-d-films.
9. Saidox AI — *How to Make Zack D Films Style Shorts With Claude + Blender* — https://saidoxai.com/blog/zack-d-films-style-shorts-claude-blender (30 Nov 2026).
10. Jayadev Rana — *Zack-Style 3D Explainer Shorts in Headless Blender* — https://jayadevrana.in/work/zack-style-3d-shorts-blender/.
11. Public YouTube thumbnail frames (`i.ytimg.com/vi/<id>/maxresdefault.jpg`), saved in `_refs/`: `ttuKeS5k4Uo`, `RQ6-QBj-tYE`, `a0P568ldsYk`, `zBoZkXRHAmI`, `6Ba6kREP1w4`, `xcGZNNWPIA0`, `pfUSXlZd6VE`, `RiGrOXSb8g4`, `UnMNFbVDmOs` (nine frames; eight described in §3, one filed unviewed). Frames are copyrighted works of their creator, used here only for internal style analysis; do not ship them.
