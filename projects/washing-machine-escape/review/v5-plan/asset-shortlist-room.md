# Asset shortlist — room, props & materials (Film 001 v5)

Scout: room/props/material workstream · Date: 2026-12-30 · Scope: contemporary laundry/utility room (walls, tiled floor, sink/cabinet, shelves, detergent bottles, wicker baskets, clock, wall picture, lived-in dressing, interior plants) and the garden seen through the rear-left window, plus PBR materials.

**Source policy (obeyed):** free, publicly downloadable, human-made CC0 assets only; no paid assets, no login-gated downloads, no AI-generated/unverified assets. Primary source **Poly Haven** (public API `api.polyhaven.com`, no login): all **522 models / 879 textures / 1088 HDRIs** surveyed by metadata and preview sheets. Supplementary source **ambientCG** (public API + direct CC0 ZIP download): 4 sets added only where clearly better than anything on Poly Haven (brushed steel, matte black plastic, glazed porcelain, textured rubber). No `src/film/`, review-log or status files were touched.

**Delivered files**

- Downloads: `projects/washing-machine-escape/assets/staging/room/<asset-id>/` (66 assets: 31 glTF models at 2K, 32 PBR texture sets at 2K, 3 HDRI preview-only entries). Every asset folder holds its source preview (`preview.webp`).
- Manifest: `projects/washing-machine-escape/assets/staging/room/manifest.json` — id, name, type, group/role, source URL, creator, licence, commercial use, resolution, physical dimensions, maps, files with byte size + **sha256** for every file, kit size, per-asset notes, plus import notes. Totals: **66 assets, 682.6 MB of kit files (686.8 MB incl. previews)**; verified: all files present, all sha256 match, all glTF external references resolve.
- Previews: `projects/washing-machine-escape/review/v5-plan/previews/room/` — 66 per-asset 640 px previews + 6 labelled contact sheets:
  - `contact-sheet-models-1-baskets-bottles-furniture.jpg`
  - `contact-sheet-models-2-clock-plants-garden.jpg`
  - `contact-sheet-textures-1-walls-floors-wood-metal.jpg`
  - `contact-sheet-textures-2-fabric-concrete-garden.jpg`
  - `contact-sheet-textures-3-ambientcg-metal-plastic-porcelain-rubber.jpg`
  - `contact-sheet-hdri-candidates.jpg`

**Licence and provenance (all 66 assets):** CC0 1.0 Universal (public domain) · commercial use: **yes**, no attribution required (credits recorded as courtesy) · Poly Haven licence: <https://polyhaven.com/license> · ambientCG licence statement verified on <https://ambientcg.com/view?id=Metal009>. Creators are taken from each source's API metadata; ambientCG publishes assets under the collective name ambientCG. `creationMethod = Height field photogrammetry` for the four ambientCG sets (not AI). Files are unmodified source downloads.

**Palette intent:** warm beige/cream plaster, terracotta-red and cream glazed tile, honey pine + white distressed paint, cream/taupe/mustard fabrics, charcoal rubber + dark trim, small saturated accents from bottle labels (pink, blue, yellow). Blue towel / gingham / porcelain / steel give controlled contrast.

---

## 1. Recommended picks mapped to the set

| Set slot | Recommended pick | Why / alternates |
|---|---|---|
| **Room shell — walls** | `beige_wall_001` (hero, warm beige painted plaster) | Smooth, warm; pairs with warm tile and pine. Alt: `white_plaster_02` (soft mottled white). |
| **Room wall band / splashback** | `long_white_tiles` (weathered white glazed narrow tiles) | Slightly aged white glaze for a utility wainscot/backsplash behind bottles; keeps the room lived-in. |
| **Floor (hero — grout grid = ruler for 5A truck)** | `terracotta_floor_tiles` | Warm red-brown square terracotta, recessed dark grout, ~9×9 tiles per 2080 mm repeat (~230 mm tiles); clear grid for the creep/scuff-trail beat. |
| **Floor alt** | `interior_tiles` (cream glazed, diagonal diamond lattice ~4 tiles per 1900 mm) | Brighter, more contemporary and warmer/glossier; softer grout grid than terracotta. `tiled_floor_001` (worn brown 6×6, 1500 mm repeat) is the lived-in alt; `linoleum_brown` (tan vinyl, no grout) if the floor must read smooth. |
| **Rubber mat / anti-fatigue pad / trim** | `rubber_tiles` | Dark rubber square tiles (2000 mm tile) — mat under washer or utility mat; makes the pale/terracotta floor read stronger. Sheet/pad: `Rubber004`. |
| **Skirting / dark matte trim** | `painted_concrete_02` (charcoal painted concrete) | Dark matte contrast band at floor/wall junction; also door/plinth. |
| **Sink / utility cabinet** | `painted_wooden_cabinet` (hero cabinet stand-in) | White distressed two-door painted cabinet with dark wood top (1195×617×1182 mm); closest free cabinet to a utility/sink base. **No sink basin or faucet model exists on Poly Haven (see gaps).** Build the basin/faucet separately using `Porcelain001` + `Metal009` (with approach note), or approve another CC0/CC-BY model source. Alt cabinet: `drawer_cabinet` (contemporary wood-on-steel drawer tower, 1141×488×1881 mm). |
| **Cabinet / worktop wood** | `kitchen_wood` (clean pine, 600 mm repeat) + `coated_pine` (honey varnished pine, 740 mm) | `kitchen_wood` for worktop/shelf boards, `coated_pine` for a warmer lived-in shelf/top; `plywood` for carcass/interior; `wood_table_worn` for weathered timber. |
| **Neutral metal for fixtures** | `Metal009` (brushed steel) | Fills the brushed-metal gap (faucet, sink rim, hose clamps, utility hooks, washer trim). Poly Haven metal alts: `blue_metal_plate` (painted blue-grey steel), `painted_metal_shutter` (pale ribbed metal); `metal_plate_02` only for aged/corroded accents. |
| **Open shelving** | `steel_frame_shelves_01` (hero, pine shelves on black steel, 1097×502×2140 mm) | Contemporary utility shelving; holds bottles, basket, clock, towels. Alt: `wooden_display_shelves_01` (all-pine cubby shelf, 1078×372×1556 mm), `worn_metal_rack` (worn grey-green utility rack, 915×600×1900 mm). |
| **Detergent / cleaning bottles** | `multi_cleaner_bottle` (white bottle — the shelf bottle that rattles in BG) + `all_purpose_cleaner` (bright pink handled bottle — hero colour accent) + `multi_cleaner_5_litre` (blue 5 L jug with handle) | These three give a believable, varied shelf cluster. Add `plastic_bottle_gallon` (unbranded white gallon — best generic detergent refill), `bleach_bottle`, `drain_cleaner` (utility/plumbing note), `jug_01` + `pot_enamel_01` as warm lived-in extras. Note stylised/older labels — see gaps. |
| **Baskets / hampers** | `wicker_basket_02` (hero round wicker hamper with lid, 375×271×218 mm) | Warm honey wicker with real braided geometry; hero laundry basket for the 3A parallax reveal foreground. Alt: `wicker_basket_01` (rectangular wicker tray, 383×295×117 mm — folded laundry/second basket), `plastic_crate_02` (yellow crate, 506×406×254 mm). `hessian_230` lines a basket. |
| **Clock** | `wall_clock` (round 320 mm white dial, chrome rim) | Contemporary neutral wall clock, 3658 faces; hand nodes are separate so hands can be posed. |
| **Wall picture (crooked-picture wink)** | `hanging_picture_frame_02` (whitewashed frame + sepia bridge art, 752×500 mm) | Fits contemporary warm room; simple to tilt at resonance peaks. Alt: `fancy_picture_frame_02` (ornate gold frame, 661×771 mm, 35k faces) for a warmer period look. |
| **Utility wall fixture** | `power_box_01` (grey fuse/breaker box, 378×418×503 mm) | Credible utility-room wall box near the washer/hoses. |
| **Lived-in dressing** | `rubber_boots` (green wellies, clean + dirty pairs in one glTF) + `watering_can_metal_01` (galvanised can) + `wooden_broom` | Boots by the rear window/door link inside and garden; watering can on sill/floor; broom in utility corner. |
| **Interior plants** | `potted_plant_01` (hero bushy plant in terracotta pot, 1351 mm tall) | Warm terracotta + green next to beige plaster; alt `potted_plant_04` (small aloe in white pot, 267 mm) on shelf; `planter_pot_clay` (weathered empty terracotta pot). Garden 3D foliage can also be reused indoors. |
| **Garden seen through rear-left window — tree** | `island_tree_02` (hero broadleaf garden tree) | Gnarled multi-stem trunk, layered green canopy, 1.76 M source faces; glTF 2K is an optimised export (single mesh, canopy ~4.2 m wide, ~3.4 m tall). Best realistic garden tree that fits a window view; check realtime cost/decimate if needed. |
| **Garden — shrubs / ground** | `shrub_02` (leafy shrub row) + `celandine_01` (dense green mound with small yellow flowers — hedge substitute) + `fern_02` (fern clumps) + `grass_medium_01` (grass tufts) | Layer outside the window: tree behind, `celandine_01`/`shrub_02` mid-ground, ferns/grass at sill level. All are multi-node arrays/LOD0 sets — pick and place individual nodes. |
| **Garden — wall/ground/bark** | `whitewashed_brick` (garden wall) or `white_stucco`; `leafy_grass` (lawn/bed ground); `bark_brown_01` (trunk close-up); `brushed_concrete_03` (sill/path) | Warm overcast-garden palette matching the interior; `white_stucco` doubles as exterior window reveal. |
| **Laundry & fabric materials** | `polar_fleece` (hero cream fleece blanket/towel) | Soft, warm cream pile for the heavy blanket that clumps. Alt blanket: `curly_teddy_natural` (deeper teddy pile). Towels/garments: `cotton_jersey` (taupe jersey garments), `waffle_pique_cotton` (mustard tea towel accent), `terry_cloth` (blue towel contrast), `fabric_pattern_07` (red/cream gingham towel, 3 albedo colourways), `hessian_230` (burlap basket liner). |
| **Lighting / HDRI (preview only)** | `blinds` (warm daylight interior with window blinds) as mood/exposure reference; `lythwood_room` (soft overcast daylight) as second reference | HDR files not downloaded (Cycles bake is primary). Previews saved; 1k HDR would be only ~1.4 MB each if an IBL probe is later wanted. |

---

## 2. Kit table — Models (31, Poly Haven CC0, glTF 2K with embedded-include 2K JPG textures)

All rows: **Source** `https://polyhaven.com/a/<id>` · **Licence** CC0 1.0 Universal · **Commercial use** yes · **Provenance** Poly Haven (human-made, curated; creator listed) · **Format** glTF 2.0 + .bin + 2K diffuse/normal-GL/ARM textures. "Faces" = Poly Haven reported source polycount; "Dims" = API source dimensions (mm, W×D×H as listed); "Size" = downloaded kit bytes.

| Asset ID | Role | Creator | Quality (faces · dims mm · notes) | 2K glTF size |
|---|---|---|---|---|
| `wicker_basket_01` | secondary wicker tray / folded-laundry basket | Kuutti Siitonen | 22,276 · 383×295×117 · rectangular, tight weave, braided rim | 8.0 MB |
| `wicker_basket_02` | **HERO laundry hamper** | Kuutti Siitonen | 17,850 · 375×271×218 · round hamper + lid (2 nodes) | 9.8 MB |
| `all_purpose_cleaner` | **HERO pink detergent bottle (accent)** | Kuutti Siitonen | 4,624 · 157×117×320 · handled bottle, "Planit" label | 3.0 MB |
| `multi_cleaner_bottle` | **HERO shelf bottle that rattles in BG** | James Ray Cock | 6,792 · 88×90×229 · white bottle, sticker as separate node | 3.9 MB |
| `multi_cleaner_5_litre` | large 5 L blue detergent-style jug | James Ray Cock | 4,332 · 219×106×300 · moulded handle, white cap | 4.0 MB |
| `bleach_bottle` | third shelf bottle (magenta accent) | James Ray Cock | 4,052 · 88×61×294 · slim bottle, teal cap | 3.7 MB |
| `plastic_bottle_gallon` | generic unbranded detergent gallon | Rahul Chaudhary | 13,728 · 166×126×274 · white translucent, worn, handle | 4.2 MB |
| `drain_cleaner` | utility plumbing bottle (yellow accent) | James Ray Cock | 4,338 · 165×56×179 · red cap, "Drain Unblocker" label | 5.7 MB |
| `jug_01` | ceramic pitcher (shelf prop) | Kuutti Siitonen | 5,770 · 275×168×211 · white ceramic, floral decal | 4.6 MB |
| `pot_enamel_01` | enamel storage pot | Kuutti Siitonen | 11,416 · 263×180×178 · brown enamel, flame motif, lid | 5.6 MB |
| `painted_wooden_cabinet` | **HERO sink-base / utility cabinet stand-in** | Kirill Sannikov | 2,227 · 1195×617×1182 · white distressed paint, dark wood top, doors+drawers separate nodes | 6.5 MB |
| `steel_frame_shelves_01` | **HERO open shelving** | James Ray Cock | 4,348 · 1097×502×2140 · pine shelves, black steel frame. **Import scale 0.1** | 5.3 MB |
| `drawer_cabinet` | tall drawer/broom storage tower | Ulan Cabanilla | 26,406 · 1141×488×1881 · wood drawers, black steel frame, drawers separate | 2.0 MB |
| `wooden_display_shelves_01` | pine cubby shelf (warm alt) | James Ray Cock | 3,174 · 1078×372×1556 · square cubbies, pine | 1.3 MB |
| `worn_metal_rack` | worn utility rack | Luca B | 6,372 · 915×600×1900 · grey-green painted metal, 5 shelves | 6.5 MB |
| `wall_clock` | **HERO wall clock** | PierreB3D | 3,658 · 320×47×320 · white dial, chrome rim, hands as nodes | 4.7 MB |
| `hanging_picture_frame_02` | **HERO crooked wall picture (wink)** | James Ray Cock | 3,678 · 752×33×500 · whitewashed wood frame, sepia bridge art | 2.1 MB |
| `fancy_picture_frame_02` | alternate crooked wall picture | Rob Tuytel, Rico Cilliers | 35,102 · 661×89×771 · ornate gold frame, painting | 4.0 MB |
| `rubber_boots` | lived-in laundry/garden prop | L | 35,004 · 891×269×373 · 4 nodes = clean pair + dirty pair | 5.3 MB |
| `watering_can_metal_01` | garden-window prop | Charles Nderitu | 11,837 · 191×452×197 · galvanised metal, worn | 8.6 MB |
| `wooden_broom` | utility corner prop | Balen | 14,258 · 490×112×1454 · wood + bristle head | 10.5 MB |
| `power_box_01` | utility wall breaker box | Rico Cilliers, Yann Kervran | 21,272 · 378×418×503 · grey metal, labels | 8.0 MB |
| `plastic_crate_02` | yellow plastic laundry crate | Fabi_G | 5,840 · 506×406×254 · stackable, vented | 5.0 MB |
| `potted_plant_01` | **HERO interior plant** | Rico Cilliers | 96,030 · 589×637×1351 · bushy plant + terracotta pot | 8.6 MB |
| `potted_plant_04` | small shelf plant | James Ray Cock | 6,097 · 170×186×268 · aloe/succulent in white pot | 6.0 MB |
| `planter_pot_clay` | weathered terracotta pot | Amal Kumar | 3,080 · 266×264×222 · empty, stained clay | 5.7 MB |
| `island_tree_02` | **HERO garden tree (rear-left window)** | Rob Tuytel, Rico Cilliers | 1,762,064 source · API 8486×4079×3409; glTF single mesh, Y-up ≈4.2 m canopy × 3.4 m tall, 3 materials | 56.4 MB |
| `shrub_02` | garden shrub mass | Rico Cilliers | 52,317 · 5341×2061×2070 · 4 shrub nodes in a row | 4.6 MB |
| `fern_02` | garden understory ferns | Rob Tuytel, Rico Cilliers | 6,232 · 1972×1724×428 · 4 fern-clump nodes | 3.2 MB |
| `grass_medium_01` | garden ground cover | Rob Tuytel, Rico Cilliers | 1,606,633 source (glTF optimised) · 7266×1259×1177 · 17 tuft nodes | 7.6 MB |
| `celandine_01` | flowering shrub / hedge substitute | Rob Tuytel, Rico Cilliers | 1,746,764 source (glTF optimised) · 3492×934×935 · 5 LOD0 mound nodes | 4.0 MB |

---

## 3. Kit table — PBR texture sets (32: 28 Poly Haven + 4 ambientCG, all CC0, 2K JPG)

All rows: **Licence** CC0 1.0 Universal · **Commercial use** yes. Poly Haven rows: source `https://polyhaven.com/a/<id>`, 6 maps (diffuse, normal GL, roughness, arm, ao, displacement; `fabric_pattern_07` has 3 colourways instead of one diffuse + no displacement). ambientCG rows: source `https://ambientcg.com/a/<id>`, extracted 2K-JPG zip contents (Color, NormalGL, NormalDX, Roughness, Displacement; Metalness on Metal009) + preview; creator ambientCG (photogrammetry).

### Walls, tile floors, wood, metal, dark trim

| Asset ID | Role / look | Creator | Physical repeat | Size |
|---|---|---|---|---|
| `beige_wall_001` | **HERO wall** — smooth warm beige painted plaster | Dimitrios Savva, Rico Cilliers | 3000×3000 mm | 3.1 MB |
| `white_plaster_02` | alt wall — soft mottled white/cream plaster | Rob Tuytel | 1000×1000 mm | 11.1 MB |
| `long_white_tiles` | wall band/splashback — weathered white glazed narrow vertical tiles | Jenelle van Heerden, Sergej Majboroda | 1270×1270 mm | 11.4 MB |
| `terracotta_floor_tiles` | **HERO floor** — warm red-brown square terracotta, worn edges, dark recessed grout, ~9×9 cells | Dimitrios Savva | 2080×2080 mm | 13.9 MB |
| `interior_tiles` | alt floor — cream glazed tiles laid diagonally (diamond lattice, ~4 cells across) | Charlotte Baglioni | 1900×1900 mm | 10.9 MB |
| `tiled_floor_001` | alt floor — worn warm brown 6×6 glazed tiles with grout | Rob Tuytel, Dimitrios Savva | 1500×1500 mm | 6.4 MB |
| `linoleum_brown` | alt floor — plain warm tan linoleum/vinyl (no grout) | Rob Tuytel | 2000×2000 mm | 13.3 MB |
| `rubber_tiles` | rubber mat — dark charcoal square rubber tiles with seams | Amal Kumar | 2000×2000 mm | 11.1 MB |
| `kitchen_wood` | **worktop/shelf wood** — clean varnished pine boards | Rob Tuytel | 600×600 mm | 19.2 MB |
| `coated_pine` | alt wood — glossy honey pine with knots | Charlotte Baglioni, Rico Cilliers | 740×740 mm | 14.0 MB |
| `wood_table_worn` | alt wood — matte weathered timber boards | Dimitrios Savva, Rico Cilliers | 550×550 mm | 15.7 MB |
| `plywood` | carcass/interior — clean light plywood | Rob Tuytel | 500×500 mm | 18.6 MB |
| `blue_metal_plate` | painted metal — scratched blue-grey steel sheet | Rob Tuytel | 2500×2500 mm | 5.6 MB |
| `painted_metal_shutter` | painted/ribbed light metal — pale grey ribbed sheet | Dario Barresi, Rico Cilliers, Charlotte Baglioni | 2000×2000 mm | 12.0 MB |
| `metal_plate_02` | aged metal — dark corroded steel (accents only) | Rob Tuytel | 2000×2000 mm | 12.2 MB |
| `painted_concrete_02` | dark matte painted surface — charcoal scuffed paint | Rob Tuytel | 4000×4000 mm | 11.4 MB |

### Fabrics, concrete, garden surfaces (Poly Haven)

| Asset ID | Role / look | Creator | Physical repeat | Size |
|---|---|---|---|---|
| `polar_fleece` | **HERO blanket/towel** — cream fluffy fleece | colormass, Rico Cilliers | 273×271 mm | 15.0 MB |
| `curly_teddy_natural` | alt blanket — natural beige teddy/plush fleece | colormass, Rico Cilliers | 335×330 mm | 13.0 MB |
| `cotton_jersey` | garments/towels — taupe matte cotton jersey | colormass, Rico Cilliers | 263×263 mm | 20.5 MB |
| `waffle_pique_cotton` | tea towel — warm mustard waffle cotton | colormass, Rico Cilliers | 280×276 mm | 17.7 MB |
| `terry_cloth` | towel — blue terry loop pile (controlled cool contrast) | colormass, Rico Cilliers | 367×363 mm | 20.8 MB |
| `fabric_pattern_07` | tea towel — red/cream gingham check; 3 albedo colourways (col_1/col_2/col_03), no displacement | Rob Tuytel | 400×400 mm | 14.0 MB |
| `hessian_230` | basket liner — natural burlap/hessian | colormass, Rico Cilliers | 268×267 mm | 19.3 MB |
| `brushed_concrete_03` | warm brushed utility concrete (sill/path/plinth) | Amal Kumar | 2000×2000 mm | 17.4 MB |
| `white_stucco` | white stucco exterior render (garden wall/window reveal) | Amal Kumar | 1998×1998 mm | 12.4 MB |
| `bark_brown_01` | warm furrowed tree bark | Rob Tuytel | 1000×1000 mm | 11.1 MB |
| `leafy_grass` | lush green mossy grass ground cover | Charlotte Baglioni | 2000×2000 mm | 22.8 MB |
| `whitewashed_brick` | whitewashed aged brick garden wall | Charlotte Baglioni | 2000×2000 mm | 13.0 MB |

### Supplementary ambientCG CC0 sets (2K-JPG zip contents extracted, previews saved)

| Asset ID | Role / look | Creator / provenance | Maps | Size |
|---|---|---|---|---|
| `Metal009` | **brushed metal** — brushed silver steel, light scratches/bumps (faucet/sink/clamps/trim) | ambientCG — height-field photogrammetry, CC0 | Color, NormalGL, NormalDX, Roughness, Displacement, Metalness, preview | 15.7 MB |
| `Plastic012A` | **dark plastic** — matte black smooth plastic (panels, plugs, hose ends, bin lids) | ambientCG — height-field photogrammetry, CC0 | Color, NormalGL, NormalDX, Roughness, Displacement, preview | 25.2 MB |
| `Porcelain001` | **white glazed porcelain** — basin/tub ceramic for a sink build | ambientCG — height-field photogrammetry, CC0 | Color, NormalGL, NormalDX, Roughness, Displacement, preview | 7.7 MB |
| `Rubber004` | **dark textured rubber** — anti-vibration pad/rubber sheet | ambientCG — height-field photogrammetry, CC0 | Color, NormalGL, NormalDX, Roughness, Displacement, preview | 28.7 MB |

ambientCG does not expose a physical tile size in its API; treat as generic tileable PBR and check texel scale on the target object. The 2K-JPG zips were kept only in temp; extracted files and zip sha256 are recorded in `manifest.json`.

---

## 4. HDRI candidates — previews only (HDR/EXR not downloaded)

| Asset ID | Creator | Look | Preview | HDR sizes available (if later needed) | Verdict |
|---|---|---|---|---|---|
| `blinds` | Greg Zaal | Indoor, morning–afternoon natural light; warm orange/amber kitchen with window blinds, medium contrast | saved (`previews/room/blinds.webp`) | 1k HDR 1.4 MB · 1k EXR 1.3 MB · 2k HDR 5.5 MB | Primary mood/exposure reference for warm window daylight; dated interior, not a literal room match. |
| `lythwood_room` | Greg Zaal | Indoor, midday overcast, low contrast; beige living room with large window | saved | 1k HDR 1.4 MB · 1k EXR 1.2 MB · 2k HDR 5.6 MB | Second reference for soft overcast daylight; neutral/soft. |
| `residential_garden` | Greg Zaal, Rico Cilliers | Outdoor, midday overcast, low contrast; lawn, residential blocks, pavilion | saved | 1k HDR 1.6 MB · 2k HDR 6.2 MB | Mood reference for garden view only; preview only. |

Lighting bake remains Cycles (see `research/approach-lighting.md`); none of these HDRs were downloaded because previews + metadata are sufficient to choose. Each 1k HDR is only 1.4–1.6 MB if the lighting lead wants a probe.

---

## 5. Candidate audit — surveyed, not downloaded (Poly Haven API unless noted)

**Models checked and rejected for this kit** (sizes are 2K glTF incl. textures from `/files/<id>`):

- Clocks: `alarm_clock_01` (4.5 MB, vintage twin-bell alarm), `mantel_clock_01` (6.6 MB, wooden mantel clock), `vintage_telephone_wall_clock` (8.8 MB, 1967 phone clock), `vintage_grandfather_clock_01` (6.8 MB, 2.19 m tall) — all wrong era for a contemporary utility room.
- Cabinets/shelves: `painted_wooden_cabinet_02` (5.9 MB, blue narrow country shelf), `vintage_cabinet_01` (4.8 MB, ornate dark mahogany, 61k faces), `modern_wooden_cabinet` (7.8 MB, 2440 mm slatted low sideboard), `steel_frame_shelves_02` (1.5 MB, 593 mm narrow shelving — could be a cheap extra), `steel_frame_shelves_03` (12.6 MB, 2351 mm wide table+shelves), `Shelf_01` (2.4 MB, 182 faces grey ladder shelf, low-detail), `painted_wooden_shelves` (8.0 MB, red-brown arched wall shelf), `wooden_bookshelf_worn` (9.8 MB), `vintage_wooden_drawer_01` (6.6 MB, orange wood 6-drawer cabinet), `CoffeeCart_01` (3.7 MB), `industrial_storage_cart` (7.8 MB, green industrial cart).
- Containers/props: `wooden_bucket_01` (8.1 MB), `wooden_bucket_02` (8.2 MB, wide tub), `plastic_container` (3.8 MB, black tote), `cardboard_box_01` (6.4 MB), `wooden_stool_02` (9.2 MB), `metal_stool_02` (9.3 MB), `folding_wooden_stool` (7.7 MB), `dustpan` (8.2 MB), `garden_gloves_01` (10.3 MB), `wooden_spoon` (7.1 MB), `wooden_cutting_board` (7.7 MB), `trashbag` (5.0 MB), `fire_alarm` (6.4 MB), `utility_box_01` (6.7 MB), `caged_hanging_light` (8.6 MB), `mounted_fluorescent_lights` (4.9 MB), `pull_chain_light_socket` (5.9 MB), `lightbulb_led` (3.6 MB), `rubber_duck_toy` (2.1 MB), `throw_pillows_01` (4.3 MB), `leather_cleaner_can` (2.9 MB), `lubricant_spray` (5.3 MB), `cleaner_tin_01` (6.2 MB), `modified_thermos` (6.8 MB), `plastic_thermos` (5.2 MB), `vintage_electric_kettle` (7.2 MB), `ornate_mirror_01` (1.3 MB, 486×744 mm arched gold mirror — cheap optional extra), `ceramic_vase_01` (0.7 MB), `ceramic_vase_02` (2.0 MB), `antique_ceramic_vase_01` (1.1 MB), `ceramic_pot` (5.4 MB).
- Plants/garden: `potted_plant_02` (4.7 MB, elephant-ear in terracotta — strong optional extra), `seeding_tray_01` (6.3 MB), `planter_box_01/02/03` (7.6/7.7/7.8 MB wooden garden boxes), `shrub_01` (10.3 MB), `shrub_03` (4.3 MB), `shrub_04` (4.2 MB), `periwinkle_plant` (4.9 MB), `dandelion_01` (6.0 MB), `nettle_plant` (5.8 MB), `grass_medium_02` (1.7 MB), `fir_sapling` (33.0 MB conifer sapling), `jacaranda_tree` (219 MB, 24 m wide, 312k faces), `tree_small_02` (110 MB, 4.65 M faces, 4.6 m), `fir_tree_01` (487 MB, 7.85 M faces) — too heavy/large or wrong species for a narrow garden view. Poly Haven has **no hedge model**; `celandine_01` is the hedge-mass substitute.

**Textures checked (2K map totals from API) and not downloaded:** `beige_wall_002` (painted plaster 3000 mm, 1.0 MB — cheap alternate wall), `painted_plaster_wall` (2000 mm, 17.9 MB, cooler lilac-grey), `yellow_plaster` (7.7 MB, stronger yellow), `concrete_wall_004` (19.6 MB, painted concrete block), `dirty_tiles` (2259 mm, 13.6 MB, dark red worn tiles), `brown_floor_tiles` (1700 mm, 12.4 MB), `patterned_terracotta_tiling` (2151 mm, 11.4 MB, decorative inserts), `worn_tile_floor` (2000 mm, 18.2 MB, very dark grunge), `old_linoleum_flooring_01` (12.4 MB, patterned vintage), `dashed_anti_skid_tiles` (1799 mm, 16.8 MB, beige textured), `wood_table_001` (1500 mm, 5.4 MB, red varnished), `dark_wood` (14.7 MB), `fine_grained_wood` (6.9 MB), `wood_cabinet_worn_long` (9.2 MB), `wooden_panels` (12.0 MB), `dark_paneled_wood` (18.6 MB), `lacquered_cherry_wood` (11.6 MB), `green_metal_rust` (5.0 MB, green painted industrial), `weathered_pvc_tank` (11.8 MB, white plastic), `metal_plate` (17.3 MB, diamond checker plate), `rough_linen` (26.7 MB, blue linen), `knitted_fleece` (26.2 MB, dark brown knit), `wool_boucle` (29.4 MB), `terlenka` (25.5 MB), `stretch_poplin` (21.9 MB, green), `fabric_pattern_05` (9.7 MB, green plaid), `smooth_concrete_floor` (17.1 MB), `worn_concrete_floor` (18.9 MB), `concrete_floor_worn_001` (4.7 MB, grey concrete), `bark_willow` (23.2 MB, dark bark), `grass_ground` (26.5 MB, olive dry grass), `red_bricks_02` (12.3 MB).

**ambientCG alternates (API checked, not downloaded):** `Metal011` (2K-JPG 15.0 MB, brushed steel variant), `Metal051A` (9.1 MB, circular aluminium), `Plastic006` (15.9 MB, glossy black), `Plastic012B` (26.8 MB, scratched black), `Plastic001` (19.7 MB, dark blue-black scratched), `Rubber001` (30.3 MB, black gym rubber), `Porcelain002` (8.6 MB, white with smear), `Porcelain003` (8.2 MB, black porcelain). Searches of the ambientCG API for `sink` and `faucet` returned no assets.

---

## 6. Explicit gaps not covered by these free assets

1. **Sink basin + faucet/tap (biggest gap).** Full Poly Haven model list (522) has no sink, basin, tap/faucet, or laundry sink, and an ambientCG API search for sink/faucet returned no assets; ambientCG supplied materials only (the four sets above, all material/PBR downloads). Current free coverage: `painted_wooden_cabinet` as cabinet/stand-in plus materials `Porcelain001` + `Metal009` for a separately built basin and faucet. Options: (a) custom basin+faucet build with the required `research/approach-*.md` note, or (b) manager approves another CC0/CC-BY model source. No model ID was invented.
2. **Contemporary plain-label detergent packaging.** The believable bottles carry stylised/older labels ("Planit Super Cleaner", "Handy Randy Multi-Cleaner", "Drain Unblocker", bleach label art). Only `plastic_bottle_gallon` is unbranded. If the room must read strictly contemporary, swap the label texture for a generic one when integrating (record as change in the ledger); otherwise they read as lived-in utility products.
3. **Hedge / ivy / leaf-card foliage atlas.** Poly Haven has bark, grass, brick, stucco surfaces but no hedge, ivy or leaf-card alpha atlas, and no hedge model. The garden view relies on 3D models (`island_tree_02`, `shrub_02`, `celandine_01`, `fern_02`, `grass_medium_01`) plus `leafy_grass`/`bark_brown_01`/`whitewashed_brick` surfaces. `celandine_01` is a flowering low mound, not a trimmed hedge. For a soft background through glass this should hold; a close, fully filled hedge wall would need extra sourcing/building.
4. **Window / door / curtains / blinds / radiator / vents / sockets / switches / towel rail / hooks / ironing board / mop / buckets / detergent boxes / pod tubs.** No matching models in the Poly Haven list (searched names, tags, categories). Only wall fixture is `power_box_01` (fuse box). Window frame/glass, radiated trim, sockets/hooks and any curtain are set geometry, not covered by this kit. Washing machine/dryer is out of scope here (washer scout, `assets/staging/washer/rileyb3d-washing-machine/`).
5. **Cloth meshes for the wet-blanket sim.** This kit supplies fabric PBR textures only; garment/cloth meshes are the character/cloth workstreams' scope.
6. **Dedicated dark ABS plastic / brushed stainless in Poly Haven.** Poly Haven's metal sets are painted/scratched steel, ribbed shutter metal, or corroded plate; no clean brushed stainless and no clean dark plastic. Covered by the 4 supplementary ambientCG sets (`Metal009`, `Plastic012A`, `Porcelain001`, `Rubber004`); Poly Haven-only fallbacks are `rubber_tiles`, `painted_concrete_02`, `blue_metal_plate`.
7. **HDRI realism.** Previews only; `blinds` is a warm orange-lit lived-in kitchen (older style), `lythwood_room` a beige living room — exposure/mood references, not contemporary laundry rooms. No full-size HDRIs downloaded (Cycles bake primary).

**Known quality / integration caveats (not gaps, but facts to respect):**

- `steel_frame_shelves_01` glTF is **10× too large** (raw accessor height 21.4 units vs 2.14 m real height): scale 0.1 on import. Most other glTFs are Y-up metres matching API mm dimensions (checked against accessor bounds).
- `island_tree_02` source is 1.76 M faces / API spread 8.5 m; the 2K glTF is an optimised single-mesh export (canopy ≈4.2 m × 3.4 m tall, 56.4 MB). Still likely needs decimation/LOD or a background-card strategy for realtime; it sits outside the window, so silhouette and backlit leaf texture matter more than trunk detail.
- Foliage glTFs are multi-node arrays/LOD0 sets (`grass_medium_01` 17 nodes, `celandine_01` 5, `shrub_02` 4, `fern_02` 4): split/pick nodes and check real-world scale against the window opening.
- Multi-part models (separate nodes): `wicker_basket_02` base+lid; `multi_cleaner_bottle` body+sticker; `wall_clock` hands; `painted_wooden_cabinet` doors/drawers; `drawer_cabinet` drawers; `hanging_picture_frame_02` frame+art; `power_box_01`; `potted_plant_01`; `rubber_boots` clean pair + dirty pair (four nodes).
- `painted_wooden_cabinet` is distressed white farmhouse paint with dark wood top — warm/lived-in, not sleek. `blue_metal_plate` is blue-grey, not neutral. `metal_plate_02` is corroded, accent use only. `fabric_pattern_07` has three albedo colourways and no displacement map; `beige_wall_001` total map size is only 3.1 MB at 2K (smooth painted surface, expected).
- Fabric PBR sets on Poly Haven also offer anisotropy/Metal/spec maps; not downloaded (not needed for Three.js standard/Physical without anisotropy; available from the API if the shader needs them).
- No approach note was edited by this scout; the asset-reuse gate for custom builds (e.g. sink/faucet) is still the manager's step before building anything custom.

---

## 7. Integration notes (verified from downloaded files)

- **glTF layout:** in each `assets/staging/room/<id>/`, the main file is `<id>_2k.gltf` with sibling `<id>.bin` and `textures/` (3–6 JPGs: diffuse, normal GL, ARM, sometimes spec/emission). All external URIs resolve locally.
- **Texture layout:** Poly Haven sets live in `<id>/` as separate 2K JPGs (`*_diff_2k.jpg`, `*_nor_gl_2k.jpg`, `*_rough_2k.jpg`, `*_arm_2k.jpg`, `*_ao_2k.jpg`, `*_disp_2k.jpg` or `*_displacement_2k.jpg`); `arm` packs AO/Roughness/Metalness. `fabric_pattern_07` ships `col_1`, `col_2`, `col_03` albedo colourways. ambientCG sets live in `<id>/` as `<id>_2K-JPG_Color.jpg`, `_NormalGL`, `_NormalDX`, `_Roughness`, `_Displacement`, `_Metalness` (Metal009 only), plus `preview.webp`; DX normals can be ignored for Three.js.
- **UV scale cues:** `terracotta_floor_tiles` 2080 mm repeat with ~9×9 tiles (~230 mm squares) gives the strongest ruler-like grout grid for the 5A ground truck; `tiled_floor_001` 1500 mm repeat with ~6×6 tiles (~250 mm); `interior_tiles` 1900 mm repeat, diagonal lattice ~4 cells across (~475 mm diagonal pitch); `rubber_tiles` 2000 mm repeat with large dark squares; walls `beige_wall_001` 3000 mm, `white_plaster_02` 1000 mm, `long_white_tiles` 1270 mm.
- **Re-run / verify:** manifest holds sha256 per file; totals 31 models + 28 Poly Haven textures + 4 ambientCG textures + 3 HDRI previews = 66 assets, 682.6 MB kit (686.8 MB incl. previews). Every asset also has `review/v5-plan/previews/room/<id>.webp` and a matching copy at `assets/staging/room/<id>/preview.webp` for source-evidence tagging.
