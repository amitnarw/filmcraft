# 03 — Local asset inventory, licences and CC0 gap fillers

**Inspected on disk:** 25 Dec 2026.
**Roots inspected**
- `C:\Users\Narwal\Desktop\projects\remotion\public\assets\{city,nature,props,vehicles,world,characters,acquired}`
- `C:\Users\Narwal\Desktop\Filmcraft\assets\characters\rocketbox`
- `C:\Users\Narwal\Desktop\projects\remotion\character-looktest\vendor\rocketbox-threejs`
- Metadata: `projects\remotion\assets.catalog.json`, `acquired.catalog.json`, `public\assets\world\*\assets.json`, `world-assets.raw.json`, pack `LICENSE`/`README` files.

**Bottom line:** the only semi-realistic local character asset is **Rocketbox** (115 mid-LOD avatars, MIT). Everything else locally is **stylised/low-poly, mostly toy-like**, with one partial exception: **Quaternius Downtown City MegaKit** (153 free PBR-textured glTF modules, CC0) is muted enough to stand in mid/background of the town/grid diorama at night — but it still looks game-like in daylight and should not be a hero close-up. For hero kitchens, data-centre hardware, transformers, cooling towers, gauge metal, law-desk props, wet asphalt, HDRIs and real PBR textures, the film needs **procedural modelling + CC0 textures/HDRIs/models** (Poly Haven, ambientCG) or further CC0 model downloads.

---

## 1. Top-level disk inventory

| Folder | Files (all types) | `.glb` | `.gltf` | Size (MB) | Recorded licence (metadata/files) | Verdict for this film |
|---|---:|---:|---:|---:|---|---|
| `public/assets/acquired` | 16 | 0 | 3 | 6.3 | CC0-1.0 per model (`licence.json`, `License*.txt`): KayKit board-game D6, KayKit medieval hex hills, Quaternius eyebrows | Irrelevant to this film |
| `public/assets/characters` | 178 | 75 | 0 | 38.7 | CC0 (kenney.nl / poly.pizza) per `assets.catalog.json` | Toy/stylised characters; not used (Rocketbox instead) |
| `public/assets/city` | 379 | 176 | 0 | 10.9 | CC0 1.0 (Kenney) per `assets.catalog.json`; no per-pack file inside | Toy low-poly city kits; raw use would make the film look cheap |
| `public/assets/nature` | 2,037 | 397 | 0 | 92.6 | CC0 (Kenney nature-kit; Poly Pizza for `polypizza`) | Stylised/toy trees & props; background silhouettes only after look test |
| `public/assets/props` | 1,280 | 374 | 0 | 8.6 | CC0 (Kenney food/furniture; Poly Pizza) | Toy kitchen/furniture/food; useful as shape/scale reference, not hero props |
| `public/assets/vehicles` | 111 | 57 | 0 | 6.8 | CC0 (Kenney car-kit; Poly Pizza) | Toy cars; only far night-traffic silhouettes |
| `public/assets/world` | 4,476 | 1,491 | 1,466 | 368.9 | Catalog (`world/*/assets.json`, 2,957 entries): **2,928 CC0-1.0, 29 CC-BY-3.0** (all 29 CC-BY are in `landmarks`) | Large mixed bag; one partial exception (Quaternius downtown PBR). Mostly fantasy/toy; see §3 |
| **Total** | **8,477** | **2,570** | **1,469** | **~533 MB** | — | — |

Notes:
- `public/assets/characters` GLB breakdown: `blocky-characters` 18 (1.95 MB), `mini-characters` 26 (3.26 MB), `polypizza` 31 (32.3 MB). Previews are PNG; some duplicate texture folders.
- `city + nature + props + vehicles + characters` = 1,079 GLBs on disk vs **1,073 catalog entries** in `assets.catalog.json`. Discrepancy: `nature/polypizza` has 68 GLBs on disk but only 62 catalog records. No missing-file blocker; any automated selector keyed on the catalog simply ignores six files.
- `assets.catalog.json` lists its sources as Kenney (`https://kenney.nl/assets`, CC0 1.0) and Poly Pizza / Quaternius (`https://poly.pizza`, CC0 1.0), records licence per asset (`CC0 (kenney.nl)` ×939, `CC0 (poly.pizza)` ×134), **but the Kenney city/nature/props/vehicles folders on disk contain no copy of the Kenney licence text**. The licence is clean (Kenney's own pages and the license records state CC0), but for a production licence log, save a screenshot/PDF of the source pages. `world/kenney/*/License.txt` and `world/kaykit/*/LICENSE.txt` and `world/quaternius/*/License_Standard.txt` are present.
- `world` entries include **both** `.glb` and `.gltf` files. Composition: KayKit 203 GLB + 858 glTF (39.4 MB), Kenney 1,255 GLB (31.2 MB), Quaternius 1 GLB + 608 glTF (273.5 MB), Landmarks 32 GLB (23.6 MB).

---

## 2. What the packs actually look like (visual inspection)

I opened the shipped preview sheets / official preview images where present. Sample passes:

| Pack(s) | What I saw | Apparent realism | Fit for night film |
|---|---|---|---|
| `city/city-kit-commercial` (41 GLB), `city-kit-suburban` (40), `city-kit-roads` (95) | Preview sheets: bright white/blue/green buildings with flat saturated roofs, rounded toy cars, big chunky road tiles; same clean low-poly kit style throughout | **Toy / mobile-game** | **No for hero.** Could serve as rough layout massing for the grid, but final town should be rebuilt/retextured; raw use in Shots 3, 7, 8, 11, 13, 14 will read toy |
| `props/furniture-kit` (140), `props/food-kit` (200), `nature/nature-kit` (329), `vehicles/car-kit` (50) | Kenney preview sheets: flat bright colours, no PBR maps (palette texture / vertex colour), simplified silhouettes (e.g. green toy pickups, flat-colour trees) | **Toy** | Not for hero kitchen, gauge, law desk or any close-up. Toy food/furniture would immediately undercut the Rocketbox character |
| `nature/polypizza` (68 GLB, 85.1 MB), `props/polypizza` (34, 0.92 MB), `vehicles/polypizza` (7, 1.17 MB), `characters/polypizza` (31, 32.3 MB) | No preview sheet in folder; file sizes suggest some detail (dead_tree ~2.5 MB, bush ~0.8 MB) but props/vehicles are tiny (10–180 KB = low-poly). Sourced via Poly Pizza (mostly Poly-by-Google / Quaternius-style CC0). Catalog tags describe them as generic animated/rigged low-poly assets | **Low-poly / stylised** (not photoreal) | Background foliage silhouettes or far traffic only; test one before use; not for hero props |
| `world/quaternius/downtown-city-megakit` (153 glTF, 87.8 MB; free standard subset of 315 models) | Official preview: muted brown/grey/red-brick NYC/Boston-style tenements, 4–6 storeys, shopfronts, brick/trim/slate/asphalt with **BaseColor + Normal + ORM** texture sets; much less toy than Kenney. Still has simplified windows/roofs and a game-asset look in flat light | **Stylised semi-realistic / game city** | **Best local town candidate** for mid/background of Shots 3, 7, 8, 11, 13, 14: dim, fog, wet roofs, lit windows, no close-ups. Windows in the free set are mostly dark/static textures (Source version has fake-interior shaders) → add our own emissive window instances |
| `world/quaternius/stylized-nature-megakit` (68 glTF, 45.1 MB; free 68/116) | Explicitly stylised low-poly trees, pines, bushes, rocks, flowers; PBR-ish textures but chunky silhouettes | **Stylised** | Dark silhouettes at the edge of the town / behind fences; never hero |
| `world/quaternius/medieval-village-megakit` (176 glTF, 57.6 MB), `fantasy-props-megakit` (94, 41.9 MB), `sushi-restaurant-kit` (117, 39.9 MB), `lowpoly-desert-props` (1 GLB) | Medieval/fantasy kits, books/candles/barrels, restaurant props; wrong period/scale or unverified stylised props | **Toy/fantasy** | Skip for this film. (Sushi kit was not visually inspected; do not assume realism — folder is stylised Quaternius) |
| `world/kaykit/*` (10 packs: city-builder-bits, dungeon-remastered, forest-nature-pack, furniture-bits, halloween-bits, holiday-bits, medieval-hexagon-pack, resource-bits, restaurant-bits, space-base-bits) | KayKit signature chunky stylised look, palette texture per pack; hex tiles/holiday/dungeon clearly off-brief | **Toy/chibi** | Skip raw. Dungeon/holiday/space irrelevant; city/furniture bits too toy for premium night |
| `world/kenney/*` (14 packs incl. city-kit-industrial 37 GLB, modular-buildings 108, retro-urban-kit 124, etc.) | Official preview of **City Kit (Industrial)**: white/blue-purple flat facades, toy cooling tower & tanks, bright orange/blue containers — same toy language as `public/assets/city` | **Toy** | **Do not use raw.** City Kit Industrial is useful only as a checklist of industrial silhouette ideas (cooling tower, chimneys, tanks, containers, solar) for procedural rebuilding |
| `world/landmarks` (32 GLB, 23.6 MB) | 29 landmarks under **CC-BY-3.0** (credit lines in `CREDITS.txt`) + 3 CC0 (church, colosseum, lighthouse) | Mixed low-poly landmarks | None needed for this film; if used, must carry CC-BY credit lines in description |
| `acquired` (3 glTF) | D6 die, medieval hex hill, eyebrows | Toy/irrelevant | Skip |
| `characters` (Kenney blocky/mini, Poly Pizza) | Blocky/mini game characters; Poly Pizza characters incl. man/woman in suits/casual, worker, etc., stylised | **Toy/low-poly** | Not used. Mixing them with Rocketbox would break scale/realism |

### Why the local packs still matter
They are useful for **scale checks, rough blockouts and silhouette references** (e.g. power poles, streetlights, fences, dumpsters, road tiles, solar panels, windmills, industrial building footprint). They are not credible hero assets for a semi-realistic night film. The owner’s rejection of v3 as “static / not enough 3D” is not fixed by dropping Kenney packs into the frame; it would create a different failure (“toy diorama”).

---

## 3. Quaternius Downtown City MegaKit — the one nuanced case

| Fact | Detail |
|---|---|
| Path | `public\assets\world\quaternius\downtown-city-megakit\` |
| Contents on disk | 153 `.gltf` + `.bin` + 25 PNG PBR maps (~87.8 MB): BaseColor, Normal, ORM for `Concrete`, `Concrete_Asphalt`, `Dirt`, `MarbleFloor`, `MetalConcrete`, `Ornaments`, `RedBrick`, `RoofSlate`, `Trim`; plus `T_Dirt_Normal` etc. 7 example pre-built buildings are **not** in this free subset (preview shows only individual modules: `Building_Large_2`, `Building_Medium_2_001`, `Building_Small_1`). |
| What is in the free set | Modular brick walls, window insets/frames, cornices, roofs, doors, metal first-floor wall/window, sidewalks, 2/4-lane street tiles, road decals (crosswalk, arrows, lines), props (AC unit, bollard, manhole, drain, planter). No animations. |
| Source / licence | Quaternius page: 315 models total, **free Standard version contains 153**; licence **CC0 1.0**. Local `License_Standard.txt` confirms CC0. Fetched page: https://quaternius.com/packs/downtowncitymegakit.html |
| Honest verdict | **Usable for the town/grid mid/background** if (a) viewed at night with fog and shallow/medium detail, (b) windows are replaced/overlaid with our own emissive lit-window instances, (c) wet roofs/asphalt get our clearcoat/reflection treatment, and (d) no building module fills the frame in a hero angle. In flat daylight it reads as a 2010s game city, not a photo. |
| Best use | Shots 3 (crane over town), 7 & 8 (neighborhood clusters), 11 (town foreground/mid), 13 (old town in background), 14 (distant houses/grid). |
| Not for | Kitchen exterior close-up (Shot 1/2/14 hero house should be custom-built facade so window, porch, curtains and interior line up), law desk, data centre, gauge, substation hero. |

**Texture handling note:** `downtown` ships PBR maps (BaseColor/Normal/ORM), but `T_*_BaseColor` files are sRGB; ORM must stay linear. If loading the glTF via GLTFLoader, verify how ORM is wired before using `aoMap`/`roughnessMap`/`metalnessMap`; do not recolour the whole thing blue. Test one module at 1080×1920 under night lighting before committing the grid agent to it.

---

## 4. Rocketbox characters (the premium anchor)

**Locations**
- Assets: `C:\Users\Narwal\Desktop\Filmcraft\assets\characters\rocketbox`
- Loader (vendored npm package, unmodified): `C:\Users\Narwal\Desktop\projects\remotion\character-looktest\vendor\rocketbox-threejs` (MIT, `rocketbox-threejs@0.3.0`; `dist/` built JS + `lib/` TS sources)
- Prior look-test: `character-looktest\README.md` and `Filmcraft\research\2026-12-25-character-look-test\`

| Asset facts | Detail |
|---|---|
| Avatars on disk | **115 `.mid.glb`** files in `mid/` (118 files incl. 3 non-model files), 129.3 MB, + 118 thumbnails (0.6 MB) + `index.json` (200 KB). Only the **mid LOD** files are present locally (index lists high/low/full variants, but they are not downloaded). Use `lod: 'mid'`. |
| Avatar categories (mid) | `Male_Adult` 23, `Female_Adult` 21 (= 44 generic adults), `Business` 11, `Fire` 10, `Construction` 9, `Police` 8, `Military` 8, `Medical` 8, `Sports` 6, `Pilot` 5, `Security` 2, plus `Wood`, `Gardener`, `Chef`, `Delivery` (1 each). |
| `Male_Adult_02` | `mid/Male_Adult_02.mid.glb` = **1.04 MB**; index: **7,312 triangles, 4,576 vertices, 67 morph targets, 80 bones, 7 textures**; thumbnail `thumbs/Male_Adult_02.webp`. (High LOD would have 175 morph targets, not present.) |
| Animations | `animations/rocketbox-anims-male.glb` (1.46 MB) and `-female.glb` (1.32 MB), 30 fps, **25 shared clips**: idle, idle_breathe, idle_look_around, yawn, walk, stroll, walk_start, walk_stop, turn_left_90, turn_right_90, sit_down_chair, sit_chair_idle, stand_up_chair, sit_down_table, **sit_table_idle**, stand_up_table, talk, listen, wave, phone_talk, phone_text, drink, newspaper, knock_door, work_table. `animations/index.json` holds clip metadata. |
| Runtime API (seen in vendor + v3) | `loadAvatar({ id, lod, baseUrl })`, `loadClipSet`, `AvatarAnimator` (use `animator.mixer.setTime(t); animator.update(0);` for deterministic seeking), `EXPRESSIONS`, `avatar.setMorph('AK_11_EyeLookDownLeft', v)`, etc. `AvatarAnimator` also supports crossfades, but v3 bypassed fade state with `setTime` for frame-pure rendering. |
| Licence | **Avatars + animations: MIT** (Microsoft Rocketbox, © 2020 Microsoft; archived Oct 2026); **loader: MIT** (bassem chagra, 2026). Files: `LICENSE-ROCKETBOX.md`, `LICENSE-rocketbox-threejs-MIT.txt`, `CREDITS.md`. Research citation requested (not required): Gonzalez-Franco et al. 2020, *The Rocketbox Library…*, doi:10.3389/frvir.2020.561558. Not affiliated/endorsed by Microsoft. |
| Honest quality verdict | **Best local human asset, and the right anchor for the homeowner.** Mid-LOD face/body at 3/4 medium shots with warm key + cool rim looks like a believable game-cinematic adult; it does **not** hold up as a photoreal hero close-up (eyes/morphs static-ish, skin shading flat-ish, no lip-sync). SPEC already limits it to kitchen/night street, mid/wide, never hero face close-up — correct call. v3 proof demonstrated it at `mid` LOD in a 3/4 medium shot. |
| Blockers / cautions | High/full/low LOD files absent; don't request them. The character is 7k tris; face/clothing detail must come from lighting, DOF, grade and staging, not geometry. Because the vendor folder is read-only reference, serve it read-only via `/rocketbox/` and `/assets/` routes (v3 `server-proof.cjs` pattern). |

---

## 5. Licences — what is clean and what needs a note

| Asset group | Licence status | Attribution duty | Action for film |
|---|---|---|---|
| Rocketbox avatars + animations | MIT (Microsoft) | Keep copyright/licence notice with files; credit in docs (optional research citation) | Ship `LICENSE-ROCKETBOX.md` alongside any copied asset; record in film credits/licence log |
| `rocketbox-threejs` loader | MIT | Keep licence text | Already vendored with LICENSE; read-only |
| Kenney packs (`public/assets/{city,nature,props,vehicles}` + `world/kenney`) | CC0 1.0 | None required | Clean. City/nature/props/vehicles lack local licence file — archive source-page evidence in licence log |
| Poly Pizza packs (`polypizza` in nature/props/vehicles/characters) | CC0 (poly.pizza) per `assets.catalog.json` | None required | Clean per local record; if any single asset was actually CC-BY on Poly Pizza, local record would be wrong — spot-check downloaded source if a specific model matters |
| Quaternius packs (world + acquired) | CC0 1.0; licence files present except sushi kit where a note records source page | None required | Clean |
| KayKit packs (world + acquired) | CC0 1.0; LICENSE.txt present | None required | Clean |
| `world/landmarks` | **29 CC-BY-3.0**, 3 CC0 | **Yes for the 29** — use `CREDITS.txt` credit lines verbatim in video description/credits | Avoid entirely in this film (not needed) |
| `assets.catalog.json` / `acquired.catalog.json` | Internal metadata | n/a | Do not treat catalog as a licence grant for files not listed there; check each new download |

No GPL/NC/ND/SA assets were found in the inspected local folders. No AI-generated assets were found in these packs.

---

## 6. Coverage map: what we have vs what each shot needs

| Need (shots) | Local fit | Gap / recommendation |
|---|---|---|
| Homeowner character (1, 2, 6, 8 silhouette, 14) | **Rocketbox `Male_Adult_02` mid**, strong | None. Keep mid/wide, warm key + cool rim, 3D set around him |
| Dressed kitchen, cabinets, fridge, range, table, lamp, mug, bill, curtains, wall clock, dishes | None semi-realistic. Kenney Furniture/Food are toy | Procedural set with bevels + Canvas PBR (wood, tile, paint, paper, ceramic, metal) + Poly Haven/ambientCG textures. Poly Haven models like `vintage_electric_kettle`, `vintage_microwave`, `desk_lamp_arm_01`, `hanging_industrial_lamp` are dressing candidates but have vintage/industrial look — inspect before use |
| Real 3D street through window (houses, trees, streetlight, road, wires, car pass) | Kenney/KayKit/Quaternius toy or game modules | Build hero house facade + street procedurally; background houses from Quaternius downtown modules (night, fog, custom emissive windows) or simple custom massing; streetlight/utility boxes from Poly Haven (`street_lamp_01/02`, `utility_box_*`) or procedural |
| Data-centre exterior: long facade, louvers, loading dock, roof chillers with fans, steam stacks, sodium floods, warning lights, wet apron, fence, substation next door (3–4, 13) | None realistic. Kenney industrial is toy | Procedural: RoundedBox/Extrude/lathe/instanced fans; ambientCG corrugated metal/concrete/asphalt + custom puddle roughness; Poly Haven `portable_generator`, `utility_box_01/02`, `power_box_01`, `modular_electric_cables`, `modular_electricity_poles` as dressing; steam = procedural particles |
| Data-centre interior cutaway: racks, LEDs, glass, cable trays, fans, rolling meter (5) | None | Procedural + instancing + Canvas PBR. Poly Haven `circuit_board`, `classic_laptop` as small dressing only |
| Backup plant + switchyard: generator hall, exhausts, transformers, breakers, gantry, insulators, gauge pedestal (9, 10, 13) | None realistic; Kenney industrial has toy tanks/chimneys only | Procedural (cylinders/disc stacks for insulators, RoundedBox cabinets, lathe/torus for hub, truss from cylinders). Poly Haven infra props as dressing. For real transformer close-ups, either build carefully or source a specific CC0 Sketchfab model (verify licence) |
| Machined 3D price gauge: dial, bezel, needle, odometer wheels, 11.7× bar tower, backlight (9–10) | None | 100% procedural: Lathe/Extrude/RoundedBox/Tube geometry + 2K dial/digit textures + glass/clearcoat lens. This is a hero object; no short cuts |
| Town/grid diorama: neighborhood, substation, cooling tower plant, pylons, sagging wires, lit windows, cars (3, 7, 8, 11, 13, 14) | **Quaternius downtown = best background fit**; Kenney city/suburban/industrial & KayKit = toy; polypizza nature = stylised foliage | Quaternius downtown for town fabric (retexture/lit windows); cooling towers/plant/pylons/substation procedural; trees = dark procedural/Quaternius silhouettes; cars = instanced dark silhouettes + headlight sprites at distance |
| Law desk macro: document, wax/embossed seal, fountain pen, lamp, wood grain, blotter, books, miniature data centre (12) | None (fantasy book props are wrong style) | Procedural desk/paper/pen/seal/lamp; Canvas print at 1536×2172; ambientCG wood (`WoodFloor064`, `Planks040`, `American_Walnut` equiv) or generated wood; Poly Haven `desk_lamp_arm_01`, `hanging_industrial_lamp`, `binder_notebook`, `book_encyclopedia_set_01` as optional dressing |
| Wet asphalt, puddles, reflections | No textures locally | ambientCG `Asphalt033`/`Asphalt031`/`Road012A`, `Concrete049`, `Rubber004` etc.; procedural roughness/puddle masks; PMREM env or Poly Haven night HDRI |
| HDRIs / environment maps | **None local** (no `.hdr`/`.exr` found in asset folders) | Poly Haven CC0 night HDRIs (see §7) or procedural PMREM env (dossier §2) |
| Glass, water, steam, smoke sprites | No textures | Procedural Canvas textures/instanced particles |

---

## 7. Free CC0 candidates for the gaps (no large packs downloaded; names + URLs)

Licence terms verified on the vendors’ pages on 25 Dec 2026 unless noted. Download only what is needed; log every source + licence in the producing shot folder README.

### 7.1 Poly Haven — all assets CC0 (no attribution required)
Licence: https://polyhaven.com/license (“All assets … are licensed as CC0”). Asset pages: `https://polyhaven.com/a/<id>`; HDRIs can be fetched as 2K `.hdr`, models as glTF with textures, textures as 1K/2K maps. Verified live through the public metadata API on 25 Dec 2026.

**Night / urban HDRIs** (use 2K; environment only or dim background):
| id | Name / tags | Use |
|---|---|---|
| `cobblestone_street_night` | Cobblestone Street Night — city street, cobblestone, dark, lamp, Germany | Wet street reflections / cool ambient |
| `courtyard_night` | Courtyard Night — brick, house, moon, lamp | Suburban house exterior env |
| `blaubeuren_night` | Blaubeuren Night — town, path, park, tree, high contrast | Town/grid exterior env |
| `blue_lagoon_night` | Blue Lagoon Night — lamp, ocean, city, promenade, high contrast | Cool cyan/blue night fill |
| `clark_bay_beach_night` | Clark Bay Beach Night — beach, coastal, apartment lights | Distant town glow |
| `dikhololo_night` | Dikhololo Night — bush, road, veld, clear, low contrast | Dark rural/outer-grid fill |
| `aarfontein_night` | Aarfontein Night — stars, Milky Way, dark sky | Sky/rim fill for wide city reveals |

**Industrial / street / desk models** (glTF, CC0; inspect scale/tri counts before use; these are real-looking, not toy):
`street_lamp_01`, `street_lamp_02`, `utility_box_01`, `utility_box_02`, `power_box_01`, `portable_generator`, `modular_electricity_poles`, `modular_electric_cables`, `hanging_industrial_lamp`, `industrial_wall_lamp`, `industrial_pipe_lamp`, `desk_lamp_arm_01`, `metal_office_desk`, `classic_laptop`, `circuit_board`, `vintage_microwave`, `vintage_electric_kettle`, `fire_hydrant`, `WetFloorSign_01`, `binder_notebook`, `book_encyclopedia_set_01`, `Concrete Road Barrier`, `covered_car` (category source: Poly Haven API metadata, 25 Dec 2026). Poly Haven also has generic furniture, food & kitchen, and plant categories for dressing.

**Textures:** `asphalt_01`…`asphalt_07`, `aerial_asphalt_01`, `anti_slip_concrete`, `american_walnut_veneer`, `ash_veneer`, etc. (878 textures total).

### 7.2 ambientCG — all assets CC0 (no attribution required)
Licence: https://ambientcg.com/license — “All ambientCG assets are provided under the Creative Commons CC0 1.0 Universal License” (asset files and previews). Asset URL: `https://ambientcg.com/a/<ID>`. Download 1K-JPG or 2K-JPG zips manually; no account needed for CC0 files. Verified IDs via API 25 Dec 2026:

| Need | Verified free IDs (starting points) |
|---|---|
| Wet asphalt / road | `Asphalt033`, `Asphalt031`, `Road012A`, `Road007`, `Concrete049` |
| Concrete / plaster | `Concrete049`, `Concrete048`, `Concrete034`, `Plaster001`, `Plaster007` |
| Painted / corrugated metal (data centre, chiller casings, gauge body) | `PaintedMetal004`, `PaintedMetal006`, `CorrugatedSteel005`, `MetalPlates006`, `Metal027` |
| Wood (law desk, table, floor) | `Planks040`, `WoodFloor064`, `WoodFloor051`, `Planks037A` |
| Fabric / rubber / tile / brick | `Fabric087`, `Rubber004`, `Tiles141`, `Bricks113A` |

Resource page: https://ambientcg.com/ (browse by category). Each 1K/2K zip includes Color, NormalGL, Roughness, Metalness, AO, Displacement/Opacity maps for most materials; use NormalGL, not NormalDX.

### 7.3 Quaternius — CC0 (already local)
- **Downtown City MegaKit** (free Standard, 153 models) — https://quaternius.com/packs/downtowncitymegakit.html — local at `public/assets/world/quaternius/downtown-city-megakit`; optional paid Source version includes all 315 models and custom window/wear shaders, **but no paid assets are needed and paid downloads are out of scope**.
- Universal Base Characters / Animation Library (CC0) — not needed; toy-like, character is Rocketbox.
- No additional Quaternius download recommended.

### 7.4 Kenney — CC0
- https://kenney.nl/assets — all local Kenney packs are CC0; other free packs exist (e.g. City Kit Industrial source page: https://kenney.nl/assets/city-kit-industrial, 40 assets, CC0). Not recommended for hero use; useful only for non-rendered blockouts/silhouettes.

### 7.5 Poly Pizza — CC0 / CC-BY low-poly
- https://poly.pizza/ — 10,800+ low-poly models; licences vary CC0/CC-BY per model (the local `polypizza` folders are catalogued as CC0). Only for background/toy silhouettes; never hero. Verify licence and author on each model page.

### 7.6 Sketchfab — per-model CC0 (free account required)
- Search: https://sketchfab.com/3d-models?features=downloadable (filter to downloadable; **check the model’s own licence field for CC0** and keep a screenshot of the model page/licence). Download needs a free Sketchfab account; quality/scale vary wildly; some uploads are mislabelled or AI-generated. Not a bulk source. Use only if a specific missing hero object (e.g. a modern **distribution transformer**, **chiller**, or **street lamp** model) cannot be modelled or sourced from Poly Haven, and only after verifying CC0 + geometry/UVs; log URL, author, licence snapshot, and file hash.

### 7.7 Other CC0 sources (low priority / not recommended)
- **NASA 3D Resources / NASA images**: public domain (check individual item notes) — not needed for this film.
- **Smithsonian Open Access 3D**: CC0 — museum artefacts, not needed.
- **OpenGameArt CC0**: mixed quality; not needed.
- **BlenderKit free assets**: custom royalty-free licence, not CC0, requires account/Blender; avoid due licence complexity.
- **Free3D / CGTrader / TurboSquid free tiers**: mixed licences, attribution/no-redistribution traps; avoid.

---

## 8. Concrete buying / building plan (per look-dev owner)

| Owner | Build procedurally (priority order) | Optional CC0 download (only if time allows) |
|---|---|---|
| Kitchen | Room shell + cabinets + window opening; table, bill, mug, lamp, chair, curtain, wall clock, range hood; exterior house facade + street + 2 neighbour houses + streetlight + wires; hero tree silhouette | ambientCG wood/plaster/tile/metal; Poly Haven `vintage_electric_kettle`/`vintage_microwave`/lamps if style fits; night HDRI for env only |
| Datacenter | Facade + louvers + dock, roof chillers + instanced fan blades, steam stacks/plumes, sodium lamp posts, fence, apron with clearcoat/puddles, substation transformers/breakers/insulators; interior racks/LEDs/cable trays/rolling meter | ambientCG corrugated metal/concrete/asphalt; Poly Haven `utility_box_*`, `power_box_01`, `portable_generator`, `modular_electric_cables`, `street_lamp_01`; ambientCG `PaintedMetal004` |
| Grid | Reuse kitchen street + town; cooling tower plant (2 towers), turbine hall, substation, lattice transmission towers + catenary wires, instanced neighbourhood + emissive windows, pulses (shader flow), physical rising stacks, $29.4B numbers | Quaternius downtown modules (local) for background town; `stylized-nature` trees as dark silhouettes; Poly Haven poles/lamps; ambientCG concrete/asphalt |
| Gauge | Switchyard set + generator hall; gauge body/bezel (Lathe/RoundedBox), needle, odometer digit wheels, 11.7× bar tower, backlight, glass lens | ambientCG painted metal/concrete; Poly Haven infra props, night HDRI for env |
| Law-street | Law desk, document, seal, pen, lamp, books as shapes, miniature DC + dedicated line; new data centre + new transformer + dedicated line; reuse old town/red line | ambientCG wood/concrete/metal; Poly Haven `desk_lamp_arm_01`, `metal_office_desk`, `binder_notebook`, `book_encyclopedia_set_01` |

**Rule of thumb:** if an asset would occupy more than ~5% of the frame height in a hero shot, it must be custom-built or a proven CC0 photoreal-ish model with PBR maps and bevels. Local toy packs are for background silhouettes, fogged far massing, and blockout only.
