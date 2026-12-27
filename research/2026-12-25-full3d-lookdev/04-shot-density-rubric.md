# 04 — Per-shot density rubric and pass/fail gate (14 shots)

**Purpose:** make “premium, not cheap 3D” checkable per shot, before and during look-dev. Timings follow `power-bill-v4\SPEC.md` (the table sums to **49.0 s = 1,470 frames @ 30 fps**, even though the SPEC intro calls it ~46 s; voice will lock the final cut, so treat durations as guides). All FOVs are **vertical FOV** (`PerspectiveCamera.fov`; on 9:16 the horizontal FOV is ~0.56× the vertical). Pass labels refer to `02-threejs-cinematic-dossier.md`.

**Global conventions**
- **Story colour code:** cyan / blue-white = data centres, AI demand, dedicated new line; amber = home, lamp, warmth; red = cost/warning, bill line, old cost; gold/orange pulses = cost spreading; sodium amber = exterior street/yard practicals; deep blue = night world; green/acid-green = small status/LED accents only. Keep it consistent in all 14 shots.
- **Character:** Rocketbox `Male_Adult_02`, `lod: 'mid'`, only Shots 1, 2, 6, 8 (silhouette), 14; medium/wide or soft-background, never a hero face macro.
- **Every shot:** ≥ 8 distinct readable set objects across FG/MG/BG (the lists below exceed this), ≥ 1 visible practical, ≥ 2 independent secondary motions (targets below are 5–7), one smooth motivated camera move, no label walls. Frame counts at 30 fps in brackets.
- **Master worlds to reuse (build once, dress per shot):** `KITCHEN` (kitchen + own house facade + street), `DC` (exterior + interior cutaway), `GRID` (town + substations + power plant + pylons; inherits KITCHEN street), `YARD` (backup plant + switchyard), `GAUGE` (mounted at YARD gate), `DESK` (law desk + new-build site reused in 13).

| # | Time | Frames | Set / master | Camera move | Subframes (final) | GTAO | Bokeh | Bloom (str/rad/thr) | Reflector / text |
|---:|---|---:|---|---|---|---|---|---|---|
| 1 | 0.0–3.0 | 90 | KITCHEN | Drift in from hall + settle push | 3 | ON (half ok) | OFF / mild | 0.28 / 0.55 / 1.00 | none / in-world only |
| 2 | 3.0–6.5 | 105 | KITCHEN | Push-in with arc + rack focus to bill | 3 | ON | **ON** | 0.32 / 0.55 / 0.96 | none / bill print |
| 3 | 6.5–9.5 | 90 | KITCHEN→GRID | One crane out through window over town to DC | 3 | OFF | OFF | 0.30 / 0.55 / 1.00 | none / none |
| 4 | 9.5–13.0 | 105 | DC exterior | Crane + lateral dolly along facade | 3 | OFF (or half, if cheap) | OFF | 0.32 / 0.55 / 1.02 | optional 1 puddle / none |
| 5 | 13.0–16.0 | 90 | DC interior | Glide down rack aisle | 3 | ON (half ok) | OFF / very mild | 0.30 / 0.55 / 0.98 | none / none |
| 6 | 16.0–18.5 | 75 | KITCHEN | Low table slide + rack focus to face | 3 | ON | **ON** | 0.32 / 0.55 / 0.98 | none / bill + meter digits |
| 7 | 18.5–22.5 | 120 | GRID | Pull back + rise to reveal lit grid | 3 | OFF | OFF | 0.30 / 0.55 / 1.00 | none / none |
| 8 | 22.5–26.0 | 105 | GRID→KITCHEN ext | Crane down along pulse path to kitchen window | 3 | OFF | OFF (optional last 0.4 s) | 0.34 / 0.58 / 1.00 | none / none |
| 9 | 26.0–29.5 | 105 | YARD→GAUGE | Push-in through switchyard toward gauge | 3 | ON half / ON | OFF / mild | 0.30 / 0.55 / 0.98 | optional 1 puddle / in-world signs |
| 10 | 29.5–32.5 | 90 | GAUGE macro | Macro push + tilt up 11.7× bar | **4** | ON full | **ON** (rack/aperture animate) | 0.30 / 0.55 / 1.02 | none / in-world only |
| 11 | 32.5–38.0 | 165 | GRID + DC | Pull up/out to reveal streams + stacks | 3 | OFF | OFF | 0.32 / 0.55 / 1.00 | none / small caveat + in-world $29.4B |
| 12 | 38.0–41.5 | 105 | DESK | Glide across desk, rack focus to mini DC | 3 | ON full | **ON** | 0.30 / 0.55 / 0.98 | none / small caveat + in-world doc |
| 13 | 41.5–44.0 | 75 | DC new + GRID old | Crane across new transformer/line + old red line | 3 | half / OFF | OFF | 0.34 / 0.58 / 1.00 | optional far puddle / none |
| 14 | 44.0–49.0 | 150 | KITCHEN full | One pull-back through window to house + street + grid | 4 | ON (half on exterior) | ON inside → release outside | 0.30 / 0.55 / 1.00 | optional 1 street puddle / none |

Default bloom numbers are starting points; re-tune per set against the “only practicals/emissives bloom” rule. Every subframe uses a time-pure `setTime(t)` and projection jitter (dossier §8).

---

## Shot 1 · Kitchen at night, drift in from hall, settle on table — 0.0–3.0 s (90 f)

**World/continuity:** `KITCHEN`. Establishes the home base and the window/exterior rule for the film. Must feel lived-in, not a cube with a table.

**Required set objects**
- **FG:** hall door jamb / wall edge with coat hooks and keys (camera passes it, soft); edge of counter with kettle or fruit bowl + cookbook/potted herb.
- **MG:** dining table with wood grain, runner or placemat, utility bill (paper with slight curl/thickness), envelope/second paper, ceramic mug with coffee, table lamp (shade + base + pull chain), chair(s), Rocketbox at table, pen, small condiment/salt shaker.
- **BG:** base cabinets + countertop with canisters, upper cabinets, fridge with magnets and a second bill/photo, stove + range hood, tiled backsplash, wall clock, curtain, window opening (real 3D exterior: porch/yard, 2–3 neighbouring houses, streetlight, tree, road, power lines, parked car or passing headlights), wall radiator/plant, pendant light. **Aim 15–18 identifiable objects.**

**Practicals & light:** warm table-lamp key (~2700 K) visible in frame right, soft warm under-cabinet strip, cool deep-blue window spill/rim on character’s shoulder/hair and table edge; streetlight sodium outside. Fridge/window interior cool accent. Lamp emits HDR (~2–6) for bloom; face and paper remain below bloom threshold.

**Secondary motions & atmosphere (target 5–6):** mug steam curling; curtain edge and/or wall calendar paper fluttering; wall-clock second hand; a car’s headlights sweeping through the window across wall/table around 1.2–2.2 s; lamp filament subtle flicker (~1–2 %); tree shadow sway outside; character breathing, one blink, gaze lifting from bill toward lamp then back to bill. Interior warm haze/steam; no fog cloud in kitchen.

**Hero action:** camera reveals the homeowner at the kitchen table with the bill; he looks at it, lamp warm, everything quiet. Final 0.4 s settles on bill + character.

**Camera:** start in hall doorway at ~1.45–1.55 m height, vfov 34→30; move through doorway (door jamb FG wipe) 0.45–0.6 m forward with slight left orbit (4–6°) and descend to ~1.25 m, ease-out settle on table; smooth, no shake; far plane 40 m so exterior is real depth. **Not** a locked-off drift.

**Technical passes:** N=3 subframes; shadow-casting lamp key 2048², PCFSoft, shadow update per subframe (character breathes); GTAO ON (full or half) or OFF only if contact blobs + shadows are excellent; Bokeh OFF (or 0.004 if FG door needs softening); Bloom 0.28/0.55/1.00; no Reflector. Cutaway/opening: window is a real hole in wall geometry with frame; glass only as a thin clear/reflective pane (transparent, not transmission).

**Text:** none beyond in-world print (bill/fridge note; small, not competing). No title card.

**Auto-fail:** window reads as glowing picture/flat plane; character static/not visible at end; room looks sparse/bright-flat; exterior lacks parallax as camera moves; bill is unreadable at settle.

---

## Shot 2 · Closer on bill, red 3D line climbs, lamp reacts — 3.0–6.5 s (105 f)

**World/continuity:** `KITCHEN`, same night, same lamp/bill/mug positions as Shot 1; lamp behaviour begins here and resolves in 14.

**Required set objects**
- **FG:** bill corner/edge with coffee ring, pen (barrel/clip) resting on table, near mug edge (soft depending on focus).
- **MG:** full bill lying at ~20–30° to camera (high-res print, paper geometry slightly bowed, not a flat card), raised 3D red ink line (TubeGeometry bundle: core + glow + halo, anchored to bill surface and following the chart) starting to climb the 12-month bars, glowing pen tip/pen nib at line head, table wood grain + placemat fibre, lamp shade/tassel/chain + warm bulb.
- **BG:** Rocketbox face/torso/hands beyond the bill (soft), chair, backsplash, fridge, window with real street and passing car (soft), wall clock, upper cabinets.

**Practicals & light:** lamp warm key in frame right (slightly overexposed shade rim, HDR bulb); red 3D line HDR (~1.6–2.4 core) with a small red PointLight (~0.2–0.4) spilling onto paper/table; cool window rim on hair/shoulder. As line climbs, lamp visibly reacts: warm intensity dips 8–15 % and filament colour shifts a little cooler/browner in 2–3 short pulses, then recovers partially at 2.6 s. Do not blow skin highlights.

**Secondary motions & atmosphere (target 5–6):** red line draws from 0 → ~45–55 % of chart path with a slight leading glow; lamp flicker/dip; mug steam; one car sweep in window; character’s eyes move from bill to lamp and back, one blink, head tilt 2–3°; dust motes in warm pool (subtle). Focus pull itself is a visual event.

**Hero action:** the bill’s red line is the lead character; bill holds its ink settled (no full path yet). Line geometry must physically sit proud of the paper and cast micro-shadow/spill.

**Camera:** starts medium-close, slightly low (~1.00–1.10 m) at right-front of table, vfov 40→34; pushes 0.35–0.5 m toward bill with 6–10° left arc; focus starts on character/lamp depth (~1.8–2.2 m) and pulls to bill axis distance (~0.85–1.10 m) between shot-local 0.4 s and 1.2 s, then tracks tiny push to hold bill crisp; character soft (but still readable) at end. One smooth move.

**Technical passes:** N=3; GTAO ON full; **BokehPass ON** (aperture ~0.018–0.020, maxblur ~0.016–0.020, focus from `focusDistanceTo()`); Bloom 0.32/0.55/0.96 (red must read crimson/scarlet, not orange — test ACES vs AgX, dossier §1); shadow update per subframe; no Reflector. Hide transparent FX from GTAO/Bokeh G-buffers.

**Text:** printed bill (`POWER BILL`, amount, `+18 %` badge, chart labels) — legible at 1080×1920; red line must not obscure the amount or title. No overlay chip.

**Auto-fail:** bill soft/blurry at settle or line looks like a 2D red drawn stroke floating above paper; line crosses headline/amount; lamp never visually reacts; focus snap instead of eased rack; red reads neon orange/pink.

---

## Shot 3 · Through the window: crane out over town toward glowing data centre — 6.5–9.5 s (90 f)

**World/continuity:** `KITCHEN` exterior (own house roof/yard/street) opening into `GRID` toward `DC`. This is the first “one 3D world” reveal; its house/overall geography must match Shots 7, 8, 14.

**Required set objects**
- **FG (start):** window sash/frame/curtain edge (camera passes through the opening, not a zoom), own roof eave/gutter, chimney/vent pipe, tree branches/leaves, a near power line catenary crossing frame.
- **MG:** own backyard/fence, 10–18 neighborhood houses (varied height/roof, some lit windows warm/cool, some dark), wet street + sidewalks, 5–7 streetlights (bulbs + faint cones), 3–5 utility poles/lattice pylons with sagging catenary wires leading eye right/forward, 3–4 cars (headlight/taillight glows) on roads, trees.
- **BG:** data centre complex on horizon: long low mass with cyan/blue-white roof/yard light lines, cooling steam plumes, red obstruction/beacons, adjacent substation glints, water tower, transmission corridor; far town glow; layered night clouds, moon/star haze, horizon fog. **18–25 objects/instances.**

**Practicals & light:** warm room spill behind camera at start; sodium streetlights, warm/cool house windows, emissive cyan/fresh white data centre lights; car lights; moon/sky cool fill. Ensure sodium vs cyan vs warm windows are three distinct hues.

**Secondary motions & atmosphere (target 6–7):** cooling-tower steam plumes (2–3) drifting; 3–4 red beacons blinking (phase-offset); 3–5 cars moving on roads with light glows; near tree/branch sway; cloud drift; subtle streetlight flicker; catenary wire sway; a few window lights switching. FogExp2 0.006–0.012 + thin low mist; 3–5 soft streetlight cones; light bloom on data centre.

**Hero action:** the crane leaves the home window and the town opens up; the eye lands on the glowing data centre at ~70–85 % of the shot. Power lines are the leading diagonal.

**Camera:** start at/inside the kitchen window on the first floor/upper floor (camera path chosen so it exits cleanly through open sash / above sill, no wall/glass clipping), ~1.4–1.6 m height, vfov 36→31; continuous crane: pulls forward/out 12–18 m, rises 4–6 m, slight clockwise arc; smooth ease-in-out; no cut. At start, window frame and curtain visibly pass FG; by 1.5 s we are above the eaves.

**Technical passes:** N=3; GTAO OFF; Bokeh OFF (deep focus); Bloom 0.30/0.55/1.00; no Reflector (wet streets via low-roughness material + env glints); FogExp2; static shadow map (update once at start; moving trees/steam don’t cast). Depth range up to ~400–800 m; keep near plane ≥ 0.1–0.2 m so depth precision is fine.

**Text:** none.

**Auto-fail:** window behaves like a flat backdrop (no parallax, no frame/curtain pass); data centre not glowing/identifiable; town is toy-coloured/flat-lit; camera only zooms; path clips through window/wall; black flat background.

---

## Shot 4 · Data-centre exterior: chillers, steam, sodium lamps, wet apron, substation next door — 9.5–13.0 s (105 f)

**World/continuity:** `DC` exterior. Long low building in a wet parking apron with substation next door; reuses data centre glow language from Shot 3; the “next door” substation yard can share geometry vocabulary with Shot 9 yard and Shot 13 new-build.

**Required set objects**
- **FG:** chain-link fence posts + mesh panel (soft, at side), curb + gutter, wet apron edge with hero puddle(s), yellow bollards/utility cabinet, low cable tray/conduit, a strip of painted yellow line.
- **MG (hero):** long low data centre facade with 6–10 bays: louver banks, insulated metal panels, loading dock (roll door, bumpers, dock light), glass entry/lobby with cool interior light, building-number sign, conduit runs, exterior cable trays; roof: 8–12 chillers/condensers with visible fan guards + spinning blades, 2–3 exhaust stacks with steam plumes, parapet, catwalk/ladder; 5–7 sodium wall-pack lamps (fixture + bright lens + cones), 3–4 red beacons/security lights, camera dome; **substation next door:** 2–3 transformers with radiators/bushings/conservators, steel gantry + busbars + insulator strings, fence around it, red beacon.
- **BG:** distant town glow, 2–3 transmission pylons, far parking rows/cars with light glows, low fog/cloud ceiling, roof chiller banks receding. **20+ distinct elements.**

**Practicals & light:** sodium wall packs warm orange (visible lenses, emissive HDR 3–8) along the facade + 2–3 additive cones; cool blue-white lobby/entry + cyan roof/yard marker lights; red beacons; wet apron reflects lamp cores and lobby glass; cool moon/sky fill.

**Secondary motions & atmosphere (target 6–7):** 10+ cooling fans spinning at varied phases/speeds; 2–3 steam plumes drifting/curling with wind; sodium lamp flicker on one unit; red beacons blinking/rotating; one car crossing far right with headlight sweep on apron; puddle ripples/drips; loose flag/cable or fence sign sway. FogExp2 ~0.010–0.018; steam + cones + wet sheen; low rolling mist over apron optional.

**Hero action:** facade machinery visibly idling; camera passes puddle reflection of sodium lamp and roof fans.

**Camera:** starts low (~1.2 m) near apron edge/fence, vfov 36→40, cranes up to ~4.5–5.5 m while dollying laterally 6–9 m left→right along the facade; ends with full roof chiller row + substation corner in frame; one smooth eased move (~3.5 s), no yaw whiplash. Foreground fence/post and puddle exit frame by ~1.0 s.

**Technical passes:** N=3; GTAO OFF (wide; save perf), Bokeh OFF; Bloom 0.32/0.55/1.02; optional **one** small `Reflector` puddle (e.g. 540×960, puddle-shaped, FG first 1.8 s) or material-only wet look if frame time is high; FogExp2; shadow map static (roof fans/steam don’t cast; update once). Wet asphalt: clearcoat + roughness/normal maps, not a grey plane.

**Text:** in-world sign/building number only, small; no overlay.

**Auto-fail:** roof fans are static or blurred discs; no visible steam; facade is one extruded box with a flat texture; puddles read as grey paint; substation unreadable; sodium lights blow out into white blobs; toy pack used.

---

## Shot 5 · Data-centre interior cutaway: aisle, LEDs, cable trays, fans, rolling meter — 13.0–16.0 s (90 f)

**World/continuity:** `DC` interior, a cutaway/dollhouse view of one aisle (one side open or ceiling slab cut so the audience sees the machine working); cold, machine-like contrast to kitchen. Reuse with Shot 4 exterior geography implied only.

**Required set objects**
- **FG:** cutaway wall/ceiling slab edge passing at start/overhead; near rack upright, door handle, or mesh door edge very close on left/right; overhead cable tray segment with loose dangling patch cord.
- **MG (hero):** 2 rows × 6–8 server racks (12–16 total) with perforated doors, handles, blank panels, top-of-rack switches; glass front panels / cold-aisle doors (transparent glossy, not heavy transmission); server faceplates with drive bays; **instanced LED arrays** (≥ 400–1200 points, green 70 % / blue 20 % / amber 8 % / off, varied rates); 8–12 spinning fans on rear/top units; 2–3 ladder cable trays with cable bundles and zip-tied patch cords; floor tiles + perforated vent tiles; ceiling linear LED strips; wall-mounted **rolling meter** (3D casing, analog dial + digit wheels + small spinning disk); egress/emergency sign; caution floor strip; 1–2 glass doors at end.
- **BG:** aisle vanishing into cool haze: far rack row, CRAC unit/air handler with vent, ceiling cable trays, glass wall reflections, more LED pinpoints. **16–20 distinct sets of objects.**

**Practicals & light:** cool white overhead linear LED strips (visible emissive bars, ~7500 K), green/blue/amber status LEDs, small warm-amber glow from meter/egress sign (tiny accent to avoid a totally monochrome cyan frame), floor specular strips reflecting overhead lights.

**Secondary motions & atmosphere (target 5–6):** LED blink patterns (per-index hash + t, not synchronized); fans spinning; rolling meter digit wheel/analog needle/disk advancing; loose cable/label flutter (subtle); cold-air vapour wisp from a perforated floor tile; moving specular sweep across glass as camera glides. Slight cool haze toward far end; no dense fog inside (keep racks legible).

**Hero action:** the camera glides down the working aisle; the rolling meter ticks upward as it passes, reinforcing “they pay for what they use”.

**Camera:** start near cutaway edge at ~1.55–1.65 m height slightly off-center left, vfov 44→38; dolly forward 3.5–4.5 m down the aisle, gentle rise +0.25–0.4 m and 4–6° yaw toward the rolling meter; rack uprights wipe past in FG for parallax; ease-in-out. End with meter readable and a glass door/aisle depth ahead.

**Technical passes:** N=3; GTAO ON full/half (rack-floor contact and cable tray grounding are essential); Bokeh mild maybe 0.006 or OFF (racks should stay crisp; FG rack edge can be soft naturally by proximity); Bloom 0.30/0.55/0.98 (only LEDs/strips); no Reflector; shadow map static (fans/LEDs/steam don’t cast; meter wheel moving not shadowed) — update once; hide transparent FX from AO.

**Text:** in-world rack labels/meter digits only; no labels calling out “AI”, “server”, “meter”.

**Auto-fail:** LEDs all blink in sync or are static; racks are identical boxes without doors/handles/depth; corridor reads as one-point perspective flat; overhead strips/signs blow the frame to white; glass uses expensive transmission and tanks frame time; meter not visible/legible.

---

## Shot 6 · Back over table: home vs data-centre feed; bill + meter; slide to face — 16.0–18.5 s (75 f)

**World/continuity:** `KITCHEN`, same night, after seeing the data centre; the table now carries a physical comparison: home cost line vs cyan data-centre feed into a home meter.

**Required set objects**
- **FG:** bill corner with red 3D line at a higher point than Shot 2, coffee ring, pen; corner of a small machined home meter or its glass cover edge.
- **MG:** tabletop; bill; home electricity meter (metal/plastic box, glass dome, analog dial/disk, small digital digits, `kWh` tick marks); machined **grid hub puck** (brass/steel, knurled edge, tiny glowing seams) sitting on table between bill and meter; **two physical feed lines** (1) cyan data-centre feed from window side into hub, thicker, braided/tubular with internal glow, (2) amber/red home feed from hub to meter/bill; character’s hands/forearms resting on table; mug.
- **BG:** Rocketbox face/torso (focus lands here), chair, lamp shade/glow, backsplash, fridge, window with real street/neighbour lights. **10–12 distinct objects.**

**Practicals & light:** warm lamp key; cyan HDR pulses in feed (~2–4 core, small cyan spill on table); red line HDR pulse; tiny amber LEDs on meter; cool window rim on hair/face. Overall warm table with cool cyan accent — do not let cyan make skin sickly.

**Secondary motions & atmosphere (target 5–6):** cyan pulse waves run along the data-centre feed into the hub and branch; meter disk spins faster over ~1.6 s, dial/needle advances; red bill line pulses gently; mug steam; character eyes track meter→lens/bill, brow knits, one blink, subtle head tilt; car light sweep in window; lamp subtle flicker. Haze/steam only.

**Hero action:** the cyan data-centre feed visibly feeds the same hub/meter the home is connected to; the meter spins up. Camera lands on the character’s face as the implication lands.

**Camera:** start ~3–5 cm above table near bill corner, vfov 42→36; low slide 0.35–0.5 m along bill edge toward meter/hub while rising 0.12–0.18 m and arcing ~6° toward the face; rack focus from bill/meter (near, ~0.6–0.8 m) to face (~1.5–1.8 m) between shot-local 1.0 s and 1.8 s; end with bill/cyan feed FG soft, face upper-center sharp-ish. One continuous slide, no cut.

**Technical passes:** N=3; GTAO ON full; **BokehPass ON** (focus pull; aperture ~0.018–0.022, maxblur ~0.018); Bloom 0.32/0.55/0.98; no Reflector; shadow update per subframe (character). Make sure meter glass/edges don’t shimmer with GTAO/Bokeh artifacts.

**Text:** in-world bill print + meter digits/ticks only; no arrows/“AI vs YOU” labels.

**Auto-fail:** cyan feed looks like a flat arrow/overlay; face never appears/sharp by end; meter static/not readable as a meter; focus never moves; two lines cross awkwardly or float above table.

---

## Shot 7 · Town/grid diorama: reveal whole lit grid — 18.5–22.5 s (120 f)

**World/continuity:** `GRID` (extends `KITCHEN` street): neighborhood + power plant + substations + pylons + data centre in one continuous world. Must reuse own house/neighborhood placement from Shots 3/8/14.

**Required set objects**
- **FG:** foreground hill/crop/tree cluster + roof/chimney of nearest house (or leg of nearest transmission tower) to frame depth.
- **MG:** neighborhood of 16–28 houses (3–4 variants instanced, varied rotation/tint), 3 streets with sidewalks + 6–10 streetlights, 15–25 trees, 1 distribution substation (2 transformers + busbars + insulators + fence + floodlight), **power plant**: turbine hall + 2–3 hyperboloid cooling towers + 2 stacks (with red/white bands) + steam plumes + switchyard gantry, 4–6 lattice transmission towers + catenary conductors linking plant → substation → town, 5–8 cars on roads (dark silhouettes + headlights/taillights), water tower/silo, small park/pond optional.
- **BG:** far town glow/cluster of window lights, data centre complex far right/behind with cyan light strip + steam, river/hill dark masses, 16–25 lattice pylons marching to horizon, cloud deck + faint stars. **25+ distinct/instanced objects.**

**Practicals & light:** amber streetlights + house windows (most warm, 15–20 % cool TV-blue), plant floodlights/white-yellow, red aviation beacons, cyan data centre glow. Town core warm against cool sky/plant. Keep the frame bright enough to read at thumbnail size.

**Secondary motions & atmosphere (target 6–7):** 3 steam plumes; 8–12 red beacons blinking with phases; 4–6 moving cars with head/tail glows; tree sway (vertex shader or gentle instanced rotation); a few windows change state (2–3 on/off); cloud drift; optional faint cost pulses starting on transmission lines at the very end (tease for Shot 8). FogExp2 ~0.004–0.008 + low river mist; 4–6 streetlight cones; bloom on lamps/windows.

**Hero action:** the pull-back/rise reveals the scale of the grid that has to stay ready — plant, towers, substation, neighborhood, data centre side by side.

**Camera:** starts moderately close/high 3/4 on town center (plant left, streets center-right), vfov 36→40; pulls back 10–16 m and rises 8–12 m while orbiting 10–15° right; ease-out; at 25–35 % of shot the plant/cooling towers swing fully into frame; final composition: plant left-mid, town center, own house cluster FG/right, data centre cyan far right. One continuous crane move.

**Technical passes:** N=3; GTAO OFF; Bokeh OFF (deep focus); Bloom 0.30/0.55/1.00; no Reflector (wet roads via env/clearcoat + lamp glints); shadow map static (update once); instancing mandatory (houses, windows, trees, streetlights, pylons, cars); use FogExp2 to separate layers.

**Text:** none.

**Auto-fail:** reads as a toy board or flat map; plant/substation/lines not identifiable; uniform grid of identical houses; no steam/beacons/moving cars; data centre missing; neon/blue-washed whole frame; foreground empty.

---

## Shot 8 · Cost pulses run along conductors and branch into houses; crane down to the warm kitchen window — 22.5–26.0 s (105 f)

**World/continuity:** starts from Shot 7 end pose (match frame/angle if possible); `GRID` descending to the `KITCHEN` exterior window of the own house. Establishes the cost-spreading idea physically.

**Required set objects**
- **FG:** high gantry/wire cluster or rooftop/hill silhouette passing at start; one cost pulse bead/trail sweeping close to lens at ~0.2–0.5 s (soft).
- **MG:** the same plant + 4–6 pylons + sagging conductors from Shot 7; 1–2 distribution substations; branching feeder lines along streets; service drops to individual houses (thin tubes/catenaries); 16–28 houses; streetlights; cars; target house with porch/gutter/curtains and the kitchen window (lamp + table + Rocketbox silhouette visible inside at the end).
- **BG:** far grid + data centre cyan + clouds; town glow. **20+ elements.**

**Hero action / energy path:** 3–5 staggered **amber-gold cost pulses** (bright HDR head + tapered trail, real 3D tube/ribbon or instanced beads with glow) launch from the power plant at ~0.0–0.5 s, run along transmission conductors → substation busbars → branch into 2–3 street feeders → split down service drops to houses. As each pulse reaches a house, its windows warm up/brighten; the final pulse hits the own house around 2.6–3.0 s and the kitchen window blooms warm, revealing the lamp/silhouette. At 0.0–0.6 s camera holds the Shot 7 composition with a slow drift while pulses launch.

**Practicals & light:** pulses emissive amber-orange HDR (core ~4–8, trail 1–3) + additive halo; streetlights, window lights, plant floods, red beacons, cyan DC glow; warm pulse light on wires/roofs (optional additive spill decals). Target window is the warmest large shape at the end.

**Secondary motions & atmosphere (target 6–7):** the pulses themselves; cascade of window lights; steam plumes; beacons; cars; trees; cloud drift; at the end mug steam inside kitchen. Light haze, bloom on pulses, maybe glowing wire highlight as pulse passes.

**Camera:** from Shot 7 end pose, drift 0.2–0.3 s, then crane down/forward along the grid edge toward the neighborhood: lose ~6–10 m height, push ~12–18 m forward, vfov 40→34, curving so the own house’s kitchen window becomes centered/lower-middle; ease-in-out, final 0.4 s gentle settle outside window at ~2.2–2.8 m above ground (mid-story window view or matching window height). Window fills ~18–25 % of frame width at end. Do not collide with power lines/house.

**Technical passes:** N=3; GTAO OFF; Bokeh OFF (optional very mild 0.006 only in final 0.4 s; simplest keep off); Bloom 0.34/0.58/1.00 (pulses/windows); no Reflector; shadow map static. Pulse meshes must respect depth (occluded by towers/houses when behind, brighten roof when in front) and be integrated into scene depth, not an overlay pass.

**Text:** none.

**Auto-fail:** pulses look like 2D arcs pasted on top; no branching at substation/feeders; all houses light simultaneously; camera doesn’t end on a recognisable kitchen window with warm interior; unclear which house is “ours”; background goes empty.

---

## Shot 9 · Backup power: idling plant + switchyard, push toward large machined 3D price gauge — 26.0–29.5 s (105 f)

**World/continuity:** `YARD` (new set: backup generation + switchyard; distinct from `DC` and `GRID`), gauge mounted on a plinth at yard exit. Shot 10 is its macro. Keep gauge design locked before building either.

**Required set objects**
- **FG:** wet concrete curb + oily puddle, yellow/black hazard bollard or steel handrail, cable trench cover, foreground corner of breaker cabinet (soft, passes out left).
- **MG:** switchyard: 3–5 breaker units (tank/puffer breakers or cabinets with operating arms, counterweights, linkage pipes, analog gauges), 2–3 large transformers (radiator fin banks, conservator tank, HV bushings, surge arresters, cable boxes), steel gantry portal with insulator stacks (disc strings) and drop-down conductors, tubular busbars, chain-link fence + warning plates, concrete pad + gravel border, painted yellow lane markings; **backup plant hall**: long concrete/metal envelope with generator bay open or louvered, 2 exhaust stacks (warm heat plume), roof/side radiator fan bank (visible spinning fans), status beacon, steam/vapour wisps; **large machined price gauge** on a steel/stone plinth at the end of the push path (visible from ~1.2 s, growing to ~25–30 % of frame height).
- **BG:** perimeter fence, 2 transmission towers/pylons, dark hills + distant town glow, cooling-tower silhouettes optional, night clouds. **20+ objects.**

**Practicals & light:** 4–6 sodium/neutral floodlights on gantry/poles (visible lens + faint cone); red rotating beacon on plant stack; amber/cyan instrument LEDs on breaker cabinets; gauge backlight rim (amber/neutral) visible ahead; cool blue sky fill. Wet ground picks up lamp streaks.

**Secondary motions & atmosphere (target 5–6):** exhaust heat plume/steam rising and blowing sideways; radiator fan bank spinning; rotating red beacon sweeping (lighting nearby steel rhythmically); one breaker arm “clunks” home at ~1.6–2.0 s (small snap/bounce); puddle ripples/drips; loose cable/chain sway; gauge needle twitch 1–2° at 2.8 s (pre-echo of Shot 10); optional distant car. FogExp2 ~0.008–0.014; 1–2 soft cones under floods; heat-shimmer card at stack top.

**Hero action:** the yard reads as an expensive, idle, humming machine (visible motion, not text); camera pushes toward the gauge.

**Camera:** starts outside yoke/fence at ~1.45 m, vfov 36→30; pushes forward 6–9 m along the aisle between breakers/transformers, slight right arc (≈4–6°) to bring gauge toward right-of-center; height rises slightly to 1.55 m; ease-in; gauge grows from small to clear. Final composition: gauge right/center, plant + switchyard left/behind, wet reflections FG. Smooth 3.5 s push.

**Technical passes:** N=3; GTAO ON half-res or ON (grounding for breaker feet/transformers); Bokeh OFF at start, optionally enabled with deep aperture 0.007 in last 0.5 s (or keep off for simplicity); Bloom 0.30/0.55/0.98; optional 1 Reflector puddle FG (540×960, seen first 2 s) or clearcoat/env only; shadow map per subframe if breaker arm moves & casts (or update once before arm moves then once after — simpler per subframe); FogExp2. Text: physical warning plates/hazard signs + gauge dial ticks in-world; no overlay.

**Auto-fail:** yard looks toy/clean/grey; no visible machine motion or heat; gauge too small/unreadable/absent; wet ground absent; transformer/breaker shapes not identifiable; camera just zooms toward a flat printed sign.

---

## Shot 10 · Gauge macro: needle slams to cap, digits roll $28.92 → $337.83, 11.7× bar towers — 29.5–32.5 s (90 f)

**World/continuity:** `GAUGE` macro, same gauge seen at end of Shot 9, same yard lights behind. This is the film’s money shot; all numerals must be legible at phone size.

**Required set objects**
- **FG:** gauge bezel/glass rim + tiny screws (macro softness at edges), needle shadow, specular sweep on glass, later the rising bar tower entering FG.
- **MG (hero):** machined gauge body/bezel (LatheGeometry/ExtrudeGeometry turned metal with chamfer, brushed roughness variation, 3–4 screws), enamel dial face with tick marks/numbers/cap marker (high-res 2048px canvas texture + physical tick relief optional), **needle** (tapered steel blade + hub + counterweight, pivot separate mesh so it can rotate and bounce), **glass cover** (transparent clearcoat/hard glossy, not heavy transmission), **odometer bank**: 6 digit wheels behind a machined window showing `$28.92` → `$337.83` (dollar fixed; 2 dollar digits + 2 cent digits, wheels textured with vertical digit strips and rotated with carry), backlight ring around dial; **11.7× bar tower** beside gauge: machined base plate with `1×` reference block and `11.7×` cast/embossed label, stacked 11 full bar segments + a 0.7 segment (or one rigid column with 11.7× height and physical segment seams), top cap with latch/LED, a rail the tower slides up on so the growth reads as engineered, not a scaling UI bar.
- **BG:** switchyard/plant out of focus: sodium bokeh discs, red beacon bokeh, cooling steam, dark gantry silhouette. **10–12 distinct pieces.**

**Hero action / timing (3.0 s)**
- 0.0–0.45 s: needle trembles at $28.92 end (~small scale), backlight steady.
- 0.35–1.0 s: needle **slams** to CAP (fast ease-in), overshoots ~6 %, rebounds ~2 %, settles at cap by ~1.15 s; tiny gauge body/shadow reaction; cap LED at top of dial turns amber/red at ~1.0 s.
- 0.45–1.95 s: odometer wheels roll from `$28.92` to `$337.83` with mechanical carry: cents wheels spin fast then stop, dollar wheels step; final tiny ticks/bounce settle by 2.05 s. Must hold `$28.92` readable for ≥ 0.35 s at start and `$337.83` readable for ≥ 0.7 s at end.
- 1.15–2.65 s: 11.7× bar tower rises along rail; segments latch sequentially (1× block, then 2×, 3×… up to 11, then 0.7 fractional cap block), slight overshoot/settle per latch; top rises out of frame around 2.1 s and settles into final composition at 2.65 s with a small damped bounce.
- 2.3–2.8 s: cap LED pulses once; backlight warms slightly.

**Camera:** macro push + tilt: starts tight on dial/needle/odometer at ~0.35–0.5 m from face, vfov 34→30, pushes in slightly (5–8 cm) and drifts right 3–5 cm during needle slam; from ~1.1 s begins **tilt up + boom/crane up** (camera rises ~0.25–0.35 m, target moves from dial center to top of bar tower) while pulling back slightly (~10–15 cm) to fit full 11.7× bar; vfov ends ~32–34°; one continuous push/tilt, ease-in-out; ends with gauge dial lower-left and full bar tower right/center. Focus follows dial → mid-bar → top numeral.

**Technical passes:** N=4 subframes (hero; 3 acceptable if frame time high but motion is fast); GTAO ON full; **BokehPass ON** — start aperture ~0.020 focus on dial/needle, then as camera tilts up reduce aperture to ~0.012 and shift focus to bar mid/top; maxblur ≤ 0.020; Bloom 0.30/0.55/1.02 (cap LED, metal highlights controlled); no Reflector; glass = transparent hard glossy plane (env reflection sweep), not physical transmission; shadow update per subframe (needle/bar move if they cast on dial — else static plus small contact blobs).

**Text:** all in-world: dial numerals/`CAP`, odometer `$28.92` → `$337.83`, embossed `1×` / `11.7×` on bar base. **No overlay**, no extra caption chips. Font/scale must survive JPEG q95 + H.264 at 1080×1920 (check a phone-size crop).

**Auto-fail:** digits illegible at any hold or roll ambiguously; bar not obviously ~11.7× the 1× reference; needle/bar move linearly with no weight; gauge looks like a printed sticker on a box; glass is a grey semi-transparent slab; final frame cuts off the bar top; bloom melts the numerals.

---

## Shot 11 · Pull up/out over town + grid; data-centre streams feed rising stacks to $29.4B; house small in foreground; caveat — 32.5–38.0 s (165 f)

**World/continuity:** `GRID` + `DC` streams; the own house from Shots 1–8/14 sits small in the foreground as emotional anchor. Reuse the `GRID` world; camera does not need to match Shot 10.

**Required set objects**
- **FG (lower third):** own house roof + chimney + big tree + warm kitchen window (small, ~4–6 % frame height), foreground hill slope/rooftop or gantry silhouette to create depth.
- **MG:** town cluster from Shot 7 (plant, 2 substations, pylons, streets, cars), 5–8 **cyan/white-gold data-centre light streams** (3D ribbons/tubes with flowing pulses + additive glow) rising from 2–3 remote data-centre sites, arcing up and converging toward a central **rising stack monument** of 7–10 machined amber/warm-white blocks (each block a physical metal/glass slab with tiny engraved cost ticks), stacking from the town upward from 0 to ~35–45 % of frame height.
- **BG:** whole grid to horizon, data centre complexes glowing cyan, cooling plumes, far city light field, clouds/stars. **15+ elements.**

**Hero action / timing (5.5 s):** camera pulls up/out; streams flow continuously from the start; blocks rise and lock sequentially between ~1.3 s and ~4.4 s with small settles: 1st at 1.3 s, then accelerating slightly in rhythm, final block at 4.3–4.4 s; final top block carries integrated carved/3D numerals **`$29.4B`** that catch warm light and stay readable until end. Streams should visibly connect source (data centres) → stack, with the last stream pulsing as the top block locks. Hold final composition 0.8–1.0 s with slow drift.

**Practicals & light:** streams cyan/blue-white (HDR core 3–7) with spill/halo; stack blocks warm amber-lit from below + white key from camera side, final `$29.4B` warm-white emissive/relief; house window warm; town streetlights + plant floods + beacons; DC cyan horizon.

**Secondary motions & atmosphere (target 6–7):** multi-phase flowing streams; stack blocks rise/latch; cars; steam plumes; blinking beacons; tree sway; window flicker; drifting clouds. Fog/haze light; bloom on streams/DC horizon; keep stack numerals crisp.

**Camera:** starts at mid-high 3/4 (near Shot 8 end height, looking across town with house FG lower-left), vfov 38→44; pulls up + back 15–25 m/units and rises 10–16 m, slight right orbit 8–12°, ease-out; at ~2.5 s the stack and DC streams become the dominant centerpiece; final frame: house small FG lower-left, town/grid mid, streams arcing upper half, stack center-right, `$29.4B` top. One continuous move (no cut), 5.5 s.

**Technical passes:** N=3; GTAO OFF; Bokeh OFF (deep focus; optional 0.004 only to slightly soften distant grid); Bloom 0.32/0.55/1.00; no Reflector; shadow update once (stacks moving could cast on town? avoid dynamic shadows; use baked/dark side + stacking occlusion). Streams should be depth-correct 3D tubes/dashes with occlusion by towers and houses; glow halos additive but anchored to 3D geometry.

**Text / overlay:**
- In-world: `$29.4B` carved/lit on final block (must be readable at phone size, ~≥ 34–44 px tall at 1080×1920).
- On-screen caveat (small, tasteful): e.g. `Monitoring Analytics · four auctions, 2025/26–2028/29` (exact final wording from main/legal; optionally prefix `Source:`) — ≤ 26–28 px type height at 1080 width, 2 lines max, lower-left or lower-center above the caption safe zone, off-white ~85 % opacity with a faint shadow/dark gradient only if contrast needs it. Appears at ~1.4 s (once stacks rise) and stays; coordinate exact position with captions. Never larger than 2.5 % of frame height per line; no box, no icon, no “AI” badge.

**Auto-fail:** streams are 2D composited arcs that ignore pylons/houses; stack is a flat bar chart or scaling rectangle; `$29.4B` unreadable/blown out; house missing from FG; caveat oversized/buried; camera static; too dark/foggy to see grid.

---

## Shot 12 · Law desk macro: document, seal, pen, lamp, grain; mini data centre lights its own dedicated line; rulemaking caveat — 38.0–41.5 s (105 f)

**World/continuity:** `DESK` (warm interior macro; wood/paper/brass palette is the “law” world). Mini data centre + dedicated cyan line establishes the visual language reused in Shot 13.

**Required set objects**
- **FG:** out-of-focus lamp shade edge or brass arm, fountain-pen barrel/clip crossing frame, curling paper corner, dust motes.
- **MG (hero):** dark mahogany desk with rich visible wood grain + slight sheen; leather desk blotter/ink pad (stitched edge); **law document** (3D paper with thickness + one corner curl, high-res print: header/agency-style title, `PUBLIC UTILITY COST ALLOCATION` style headline, numbered sections and clause paragraphs, margins, signature line — real typeset text, not lorem ipsum/greeking); **wax seal** (deep red embossed disc + ribbon, 3D relief + embossed ring, sitting on/beside the paper); **fountain pen** (turned resin/black barrel, gold band, steel/gold nib, clip, lying at 20–30° across page); **brass desk lamp** (arm + green/amber glass shade + visible warm bulb, in frame upper-left or right); reading glasses/paper clip/ink bottle as extra dressing; **miniature data centre** (2–3 mini server racks with LED rows, tiny roof fan, base plinth, ~10–14 % frame height) sitting on the document/lower-right; **new transformer block** (small ceramic bushings + coil + concrete plinth, ~1/6 size of mini DC) at the document’s edge; **dedicated cyan line** (physical insulated conduit/tube with glowing core) running from transformer to mini DC; **old red cost line** (dimmer, partly under seal/edge) still pulsing.
- **BG:** dark wood-panelled/study wall, blurred shelf of law books/binders, warm lamp halo, maybe night window cool blue far behind. **15–18 distinct objects.**

**Practicals & light:** brass desk lamp warm key (~2700 K, visible bulb + shade) with soft cone and circular pool on paper; cyan dedicated line/mini DC LEDs as cool accent on paper/wax; faint cool window blue fill on books/desk edge; deep red wax reflection. No neon.

**Hero action / timing:** 0.0–0.9 s camera glides over wood grain/pen toward seal/document; ~0.8 s focus racks to seal; cyan pulse starts from new transformer at ~1.2 s, travels along dedicated line, reaches mini DC at ~1.9 s; mini DC LEDs wake row-by-row (1.9–2.6 s), roof fan spins up, cool light pools on paper; old red line gives one slow faint pulse at ~2.8 s (still there, unpaid). Camera ends holding on mini DC + dedicated line, document headline/seal readable around it.

**Secondary motions & atmosphere (target 5–6):** cyan pulse travel; mini DC LEDs waking sequentially + tiny fan spin; dust motes drifting in lamp pool; paper corner breathing/flutter; lamp filament subtle shimmer/cone dust; old red line slow pulse; wax seal/specular highlights glide as camera moves. Warm interior haze/dust; no fog wall.

**Camera:** low oblique macro glide across desk: start near wood grain + pen nib/old red line at ~0.12–0.18 m above desk, vfov 36→32; track right/forward ~0.3–0.4 m (camera arcs 8–12° around desk to keep perspective, no flat top-down), from ~0.7 s focus moves from pen/seal to mini DC/line; ends 3/4 close with mini DC + cyan line sharp, document headline/part of seal in midground, lamp glow FG edge. Duration 3.5 s, slow ease-out final hold.

**Technical passes:** N=3 (or 4 if texture detail/time allows); GTAO ON full (paper thickness, wax seal, pen, mini racks contact are key); **BokehPass ON** strong macro (aperture ~0.020, maxblur ~0.018, focus rack); Bloom 0.30/0.55/0.98; no Reflector; shadow update per subframe if mini DC / fan / pulse move; textures: document 1536×2172, wood 1024 tile + roughness/normal, wax/brass high-frequency detail. Watch GTAO on transparent mini-DC glow cards — hide FX from G-buffer.

**Text / overlay:**
- In-world: law document headline/clauses/seal text (a few words legible — e.g. header + `COST ALLOCATION` / `NEW LOAD` clause — rest believable fine print), mini rack labels tiny.
- Small on-screen rulemaking caveat, e.g. `Rulemaking on new cost allocation is still in progress — not final.` (final wording from main/legal), ≤ 24–26 px type height, 2 lines max, appears ~1.3 s, stays to end, lower-left/above caption safe zone, off-white 85 % on faint dark gradient only if needed. Must not compete with the document; no box/chip.

**Auto-fail:** document looks like blank paper/squiggles/illegible at its focal moment; seal/pen are flat textures; mini DC looks like a toy block or is too large; no visible cyan pulse/energisation; flat top-down view; caveat dominates the frame; lamp not visible or cool light only.

---

## Shot 13 · New data centre + new transformer + dedicated line light up while old red line to town stays lit; crane across both — 41.5–44.0 s (75 f)

**World/continuity:** new-build corner adjacent to `GRID`/old town (or new campus next to old substation); reuse `DC` architectural language (modern low building) and `DESK` colour semantics (cyan dedicated new line vs old red cost line). Distinct from Shot 4: brand-new equipment, clean concrete pad, separate transformer and line.

**Required set objects**
- **FG:** wet gravel/concrete edge + puddle reflection, chain-link/scaffold corner, new transformer radiator fin/bushing soft at left, cable trench cover.
- **MG:** **new data centre**: 2–3 bay low modern building, insulated metal panel + glass entry with cool white lobby, loading dock, roof condensers, cyan/white facade strip lights, visible fans; **new transformer + switchgear bay** on bright clean concrete pad: fresh transformer (radiators, 3 HV bushings, conservator, surge arresters), new disconnect/breaker, cable trench, yellow/black bollards, small “new” concrete colour contrast; **dedicated new line**: fresh steel poles/new gantry carrying 3 conductors from new transformer into new DC, initially dark; **old side**: old substation yard (reuse Shot 9 yard props) + old red line/cost pulses on old towers/poles heading into old town, clearly still lit and moving.
- **BG:** old town cluster (15–25 windows warm/cool), distant plant cooling towers/steam, data centre glow, hills, clouds, transmission corridor. **18+ elements.**

**Hero action / timing (2.5 s):** at ~0.25 s new breaker arm closes; new transformer bushings/arresters flicker/energise at ~0.45 s; dedicated line pulses begin at ~0.55 s and travel left→right into the new DC; at ~1.3–1.8 s new DC glass/LED facade lights wake bay-by-bay, roof fans spin up, a wisp of steam starts; new line settles to a steady cyan-white glow with moving pulses. Meanwhile old red line on the right continues pulsing toward town throughout (never dims to off). Final frame holds both.

**Practicals & light:** cool white LED floods/canopy on new DC (visible fixtures), cyan-white dedicated line (HDR 3–6), clean cool lobby glow; old yard sodium lights + red cost pulses/old red line (HDR 2–4), warm town windows; cool night fill. Strong semantic split: left/new = crisp cyan-white; right/old = warm amber/red.

**Secondary motions & atmosphere (target 5–6):** breaker close; new line pulse travel + steady flow; new DC lights waking bay-by-bay; new roof fans spin-up; old red pulses moving to town; puddle ripples/reflection; distant car; steam/beacon. FogExp2 ~0.008–0.012 + light cone on new pad; wet apron glints.

**Camera:** crane across both: starts low/close (~1.6 m) on new transformer pad looking slightly right, vfov 36→40; cranes up + arcs/dollies right 4–7 m over ~2.5 s to a high 3/4 view with new transformer/DC on left-center and old red line + town on right; ease-in-out; both systems clearly in final frame for ≥ 0.5 s.

**Technical passes:** N=3; GTAO half-res / OFF (wide); Bokeh OFF (or very mild 0.006); Bloom 0.34/0.58/1.00; optional small Reflector puddle FG (budget) or wet clearcoat/env only; FogExp2; shadow static (update once; breaker arm negligible). Line pulses depth-correct 3D.

**Text:** none (semantics must be carried by geometry/colour/action, not labels).

**Auto-fail:** looks like Shot 4 with a recoloured light; old red line/old town not visible or goes dark; new equipment not visibly new/distinct; line lights up instantly static; camera ends on only one system.

---

## Shot 14 · Return to kitchen, pull-back through window to whole 3D house + street + grid; bill line settles — 44.0–49.0 s (150 f)

**World/continuity:** full `KITCHEN` world (kitchen + own house facade + street + neighborhood + grid + distant data centre), matching Shots 1/2/6 and Shot 3 exterior. Final emotional anchor: one warm window in a big grid.

**Required set objects**
- **FG (as camera exits):** bill corner with red 3D line, pen, mug edge, table edge; then window sash/mullions/curtain passing FG; then roof eave/gutter and tree branches.
- **MG:** kitchen table + chair + mug + lamp; Rocketbox at table (turns head from bill toward window/camera, concerned/resigned); **own house facade** (siding/brick, porch, roof, gutters, lit kitchen window with warm interior + lamp silhouette, porch light, mailbox, driveway, shrubs, 2–3 trees, maybe parked car); wet front path/street with puddles.
- **BG:** street + 2–4 streetlights with cones; 4–8 neighbor houses (varied, lit/unlit windows); power poles + sagging wires with faint residual amber pulses; distant data centre cyan glow + steam; cooling towers/plant silhouettes; town light field; night clouds/moon. **18–22 distinct elements.**

**Hero action / timing (5.0 s):**
- 0.0–0.8 s: inside kitchen close on bill; red 3D line makes final eased step to its full +18 % endpoint with one small damped overshoot and settles; pulse glow decays to steady; lamp brightness returns to its normal warm level (recover from Shot 2 dip) by ~1.0 s.
- 0.8–2.2 s: camera pulls back past character and exits through the window opening; character looks from bill up toward window/camera, blinks, holds; window frame/mullion passes FG.
- 2.2–4.0 s: camera continues outside, rising and pulling back to reveal house facade, porch, wet street, neighbors, wires, grid; passes above eave/front-yard tree.
- 4.0–5.0 s: slow ease-out drift; final wide 3/4 of own warm house + street + grid + cyan DC glow. Hold at least 0.8 s; red line/pulse settled, still.

**Practicals & light:** kitchen lamp warm key (heart of frame), porch light, sodium streetlights + soft cones, warm/cool neighbour windows, wet asphalt reflections (lamp cores, warm window streak), distant cyan DC glow, red beacons, one passing car light sweep at ~3.2–4.2 s. Exposure transition from warm interior to cool exterior must be smooth (auto-exposure is not available; pre-tune per-shot exposure and maybe animate exposure slightly over t if needed, e.g. −0.1 to +0.05, so interior doesn’t blow when exterior appears).

**Secondary motions & atmosphere (target 6–8):** red line final settle + pulse decay; mug steam; lamp settle; character head turn/blink; curtain/paper flutter as camera passes; tree leaves sway; passing car headlight sweep on wet street/house; faint pulses moving on far wires; steam plumes at DC/plant; cloud drift; beacons blinking. Interior warm steam → exterior cool haze/light cones/wet sheen.

**Camera:** one continuous pull-back: start inside at bill + character, ~1.2–1.4 m from table at ~1.0 m height, vfov 32; pull back along a clear path through the open window (choose window height/table placement so the lens clears sash/frame and curtain by ≥ 8–10 cm; no clipping through glass/mullions), exit at ~2.0–2.3 s, then continue outward 7–10 m and rise ~3–4 m while arcing ~10° to a 3/4 exterior; vfov opens 32→40 as outside; ease-in-out with slow final drift. End pose 3/4 showing house + street + grid, matches Shot 3 world geography. Any lens/mullion near-pass is deliberate and clean.

**Technical passes:** N=4 (or 3 if frame time high); GTAO ON inside; keep ON half-res or full throughout (or tie AO toggle to camera distance/time if budget requires, but avoid a visible pop); **BokehPass ON inside** (aperture ~0.018, focus on bill→face), then release outside around exit time by ramping aperture →0.004 and focus to house facade (no hard pop; ramp over ~0.5 s; can keep pass enabled whole shot with changing uniforms); Bloom 0.30/0.55/1.00; optional single Reflector puddle in street FG at end (budget) or wet clearcoat+env streaks; FogExp2 exterior; shadow update per subframe while character animates, then once per frame (camera only) after exit if cheap; window glass must not create a visible plane/reflection artifact as camera passes through (make sash open or slide glass fully aside).

**Text:** none in 3D beyond bill print; captions handled by main compositor.

**Auto-fail:** camera clips wall/window/curtain; outside house doesn’t match Shot 3/kitchen window; exterior is a sparse flat facade/toy street; line keeps climbing or jumps at settle; character unseen/aliased awkwardly during exit; exposure jumps at window exit; no grid/data-centre horizon; final frame has empty sky; camera stops moving awkwardly early.

---

## Global pass/fail gate (per 3–5 s look-dev clip, then per shot in final)

A shot is **PASS** only if all seven rows are yes. Use the shot’s key stills (start/mid/end) + frame triplets 0.4 s apart + `render-state.json` as evidence.

| # | Gate | Pass condition | Evidence |
|---|---|---|---|
| 1 | **Density** | ≥ 8 distinct readable set objects across FG/MG/BG (list them in the shot README); ≤ 2 objects total means automatic FAIL | Annotated still or checklist |
| 2 | **Camera & life** | Camera has measurable move (translation/rotation/focal change with visible FG parallax) across the clip; ≥ 2 independent secondary motions visible without hero action; none frozen | Compare first/last frames + 0.4 s triplets; note motions |
| 3 | **Window & world truth** | Any window/doorway shows a real 3D exterior that changes with camera parallax; no flat emissive/drawn window; no clip/intersection/z-fighting/floaters | Contact sheet + 2 crops across time |
| 4 | **Light & materials** | ≥ 1 visible practical source in frame; readable warm/cool split; PBR material variety (≥ 3 classes); shadows + contact grounding (no floating objects) | Still + histogram |
| 5 | **Finish** | Bloom only on practicals/emissives, no blown hero highlights/paper/skin; shadow detail holds; grain/vignette present but subtle; DOF per plan; text/numerals crisp at phone size | 100 % still + 270 px-wide phone preview |
| 6 | **Text & narrative** | The shot reads in one sentence without labels; no label walls/chips; only permitted claims/figures/caveats (≤ 2 lines, small) + in-world text | Still review |
| 7 | **Technical** | GPU ANGLE logged (not SwiftShader); zero console/page errors; deterministic hash on 2 frames (away-frame + round-trip); 1080×1920 @ 30 fps; passes/subframes per plan; runtime logged | `render-state.json` + hash log |

Optional **numeric look gates** (calibrate once from accepted stills, then enforce):
- Night exterior mean display luma 0.16–0.34; warm interior 0.26–0.46; no frame with > 3 % pixels at 250–255 luma (excluding tiny specular cores — measure after 1-px erosion); P5 shadow luma ≥ ~0.012 so blacks are not crushed; hero subject and key prop readable in a 270-px-wide thumbnail.
- At least 3 of the shot’s 5–7 secondary motions remain visible with the hero action masked/mentally removed.

**Status levels:** `PASS` = all 7 + plan-level polish; `CONDITIONAL` = scene content passes but one finish/technical row fails and is fixable without rebuild; `FAIL` = any of rows 1, 2, 3, 6 fails, or visual read is “toy/static/empty”. Only `PASS` shots go into the final cut.

---

## Anti-patterns (with detection and fix)

| Anti-pattern | How it shows up | Fix / rule |
|---|---|---|
| **Flat static window** | Exterior reads as a pasted image; no parallax as camera moves; evenly bright rectangle | Real exterior geometry outside window; real opening; curtain/frame/reflection; car/light sweep; test by parallax crop between two camera poses |
| **Static frame / fake motion** | 1–2 % drift is the only change; FG and BG move together like a 2.5D card; no parallax | Add a real camera move with FG/MG/BG relative shift; add a reveal/dolly/crane beat; check first vs last frame |
| **One or two things in a void** | Character + table only, empty walls/background; featureless desk; single facade box | Push object count across FG/MG/BG to 12–18; add wall/ceiling details, practicals, outside world, reflections, cables, clutter with purpose |
| **Toy-asset look** | Raw Kenney/KayKit flat bright plastic, chunky proportions, untextured props in close-up | Hero assets custom-built with bevels + PBR; local toy packs only as distant silhouettes/blockout; Quaternius downtown only in night/fog midground; never mix Rocketbox with toy characters |
| **Flat lighting / grey world** | Uniform ambient, no shadow direction, no practical visible, night so dark it reads muddy | One motivated key + rim + fill; visible practical with HDR emission; night exposure raised; histogram check; warm/cool split |
| **Over-bloom** | Glow fog around lamps washes subject; white paper/skin glowing; halo > 15–20 % frame width | Raise bloom threshold above lit diffuse (> 0.9–1.0 linear); reduce strength 0.30→0.15–0.2; reduce emissive areas; keep white print/face < threshold |
| **Blown highlights** | Clipped white blobs on skin, shoulder, bill, lamp shade, windows, gauge numerals | Lower key/rim intensity or exposure; darker albedo; check 250–255 luma ≤ 3 %; lamp bulb core alone may clip, not shade/face |
| **Label walls / HUD chips** | Stacks of text boxes, arrows, “AI” pills, metric cards, corner data readouts | Only 3 claim elements allowed (cap/figures; $29.4B + Monitoring Analytics four-auction caveat; rulemaking caveat), small and plain; all other explanation must be physical/3D |
| **Floating props** | Mug/bill/boxes hover; feet/chairs/cabinet bases lack contact shading | Contact blobs + shadow map + GTAO; verify at lowest camera angle; sink 1–2 mm where needed |
| **Plastic/one-material look** | Everything same roughness (0.5), no maps, primitives with hard edges | Add roughness variance + normal maps + subtle wear; metalness only on metals; chamfer/RoundedBox; env map |
| **Additive cone as solid geometry** | Hard-edged bright triangle/cylinder; visible open bottom rim on floor | Use view-facing soft shader (dossier §10.2), low intensity 0.04–0.14, floor glow patch, hidden from GTAO/Bokeh depth |
| **DOF everywhere / on wides** | Far town and house facades blurred; bokeh cost high; GTAO/Bokeh halo around steam | Bokeh only Shots 2, 6, 10, 12, 14 (inside); off wides; keep maxblur ≤ 0.02; hide transparent FX from depth passes |
| **GTAO overdone / FX AO artifacts** | Black dirty corners around everything; dark bands at transparent cards/steam | `OUTPUT.Default` only, blendIntensity 0.6–0.8, radius by scene scale; hide transparent FX in GTAO G-buffer (dossier §5) |
| **8-bit accumulation / wrong grade order** | Banding in night sky, clipped motion blur, grain before output → washed colours | Accumulate in HalfFloat linear; OutputPass once; grade after OutputPass; no double tone map |
| **Non-deterministic render** | Same frame hashes differ across pages; character pose depends on load time; grain flickers/static | `setTime(t)` pure; mixer.setTime + update(0); seeded PRNG build-only; seed grain from f; hash test |
| **Subframe cost blowout** | 8 s/frame, 40 min per shot, memory crash with 4 pages | Honor budget table: GTAO half-res/off on wides, Bokeh off wides, 3 subframes default, one Reflector max, fewer texture sizes, close pages between shots |
| **Camera clipping** | Lens passes through walls, glass pane, curtain, table, pylons | Previs camera splines against set bounds; keep clearances; open sash/no glass plane for window pass shots (3, 14) |
| **Z-fighting / shimmer** | Paper/decals flicker on table, lane lines on road, signs on walls | Offset decals 2–5 mm + polygonOffset + depthWrite false; avoid coplanar quads; bend/curve paper above table |
| **Synchronised robotic motion** | All fans/LEDs at same phase/speed; all bars snap together | Per-instance phases/hash; stagger pulses/cascades; damped overshoot/physical easing; hand/animate with weight |
| **Pulses/lines as 2D overlay** | Glowing lines ignore occlusion, never light nearby surfaces, same pixel width at all distances | Real 3D tubes/ribbons + additive halo + depth test; spawned point/area spill lights; wire pulses occlude behind towers/houses |
| **Toy-town layout** | Grid of identical houses at same spacing/rotation; no terrain; roads floating | Varied footprint/height/rotation/roof, clustered organic streets, rivers/trees/empty lots, instancing with variants, fog layers |
| **Colour chaos** | Random neon pinks/greens; data centre and cost flows same colour | Enforce story colour code: cyan=data/DC, amber/red=cost/home, sodium=street/yard, deep blue=night |
| **Text illegible / over-sharpened** | Dial/digits blur or alias; captions/caveats burn into glass; law doc looks like squiggles | 2K textures for hero numerals, crisp odometer wheels, 3 subframes + N=4 shot 10, test phone-size crop; keep overlays to main compositor layer |
| **Grain/vignette excess** | Visible static noise, dark corners eating detail | Grain ≤ ~0.045, luminance-weighted, new seed per frame; vignette 0.65–0.80 edge multiplier only |
| **Dead final frames** | Camera reaches end pose early and sits; pulse/light action finishes before cut | End beats within last 0.4–0.8 s; ease-out slow drift; red line settles in last 0.6 s of 14; hold final stack/bar ≥ 0.7 s for readability |

---

## Hand-off checklist for each look-dev owner

1. Build/reuse the master world for your shots; list the FG/MG/BG objects in your README against this rubric (aim above the floor).
2. Implement `setTime(t)` pure animation; export `window.__<name>.renderFrame(f)`; warm up shader compile; expose GPU string + hash.
3. Render 1080×1920 stills at start/mid/end + 2 off-beat frames; inspect at 100 % and downscaled to 270 px.
4. Render the 3–5 s silent clip per set with the pass table; log avg/min/max ms/frame on this machine and GPU string; run determinism hash; clean up frame cache.
5. Fill the 7-row gate table for each shot in the README (pass/conditional/fail + honest weaknesses). Fix anything that fails rows 1/2/3/6 before calling it done; hand off conditional finish issues explicitly.
