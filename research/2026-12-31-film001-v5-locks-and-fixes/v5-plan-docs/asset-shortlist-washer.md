# Asset shortlist — washer (v5 rebuild)

Scout date: 2026-12-30. Scope: ready-made, human-made PBR front-loading washing machine for the hero exterior AND the cutaway/drum scenes. Rules applied: CC0/CC-BY only, commercial-use friendly, verifiable provenance, public direct download without account; reject paid, login-gated, AI-generated, 2026 catalogue spam, PSX/low-poly, unclear licences. Staged files + hashes + full inspection are in `assets/staging/washer/manifest.json`.

## Bottom line

**No surveyed asset satisfies the full brief** (modern glass-door front-loader with separable glass/bellows/drum/lifters/tub/counterweight/springs/dampers, human-made, CC0/CC-BY, no-login). The strongest **verified** result is **rileyb3d's "Washing Machine" (Riley Brown, CC0-1.0, direct .blend from the official Blender Extensions CDN)**, staged under `assets/staging/washer/rileyb3d-washing-machine/`. It is a usable **worn beige exterior prop** for wide/medium beats, **not** the clean modern glass-door hero and **not** cutaway-capable. Higher-detail human-made CC-BY washers exist on Sketchfab (re1monsen, bulgakov, topfrank2013, etc.) but every Sketchfab download is account/login-gated, so they are blocked by the current rule.

## Candidates (verified / direct-download)

| # | Candidate | Author / provenance | Licence | Download | Geometry / stats | Separable parts | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | **rileyb3d Washing Machine** (asset 9800066) — worn off-white "SUPERSPEED / SUPER-DRY" front-loader, rust + grime, 2 dials, 3 lights, no drawer | Riley Brown (rileyb3d), named human Blender artist; page lists 136–142 hand-built models; asset library published on official Blender Extensions 2026-10-30, v1.0.1 2026-12-01 | **CC0-1.0** (attribution appreciated, not required) | **Direct, no login:** `cdn.extensions.blender.org/asset-libraries/rileyb3d/assets/washing-machine-9800066.blend` (47,850,143 B). rileyb3d.com's own .glb/.blend buttons are account-gated (`/api/library-download/9800066` → 307 `/sign-in`), so the CDN `.blend` is the public path. Scout also exported a corrected derived GLB (4.43 MB, JPEG maps, no AO/Height) for Three.js convenience. | Single mesh object `Washing Machine`: **11,698 tris / 6,154 verts**, 29 loose islands in one mesh, 1 UV, 0 vertex colours, 1 material `Washing Machine / Window`. Size **0.616 × 0.641 × 0.863 m** (W×D×H), origin at floor, front −Y. 6 packed **4096²** maps: BaseColor, Metallic, Roughness, Normal, Height, AO (Principled BSDF, AO mixed into base colour, Normal→Bump→Height). Opens in Blender 4.5.9 with "newer binary" warning; renders correctly. | **None usable.** Door ring is part of the fused mesh (no pivot/hinge); **no glass door** (open dark dish/tunnel baked into mesh + a flat grey rectangle plate inside the ring); no separate bellows; **no drum, lifters, outer tub, counterweight, springs, dampers, feet**. | **TOP VERIFIED — stage as exterior/wide prop only** (or as worn second machine / texture+grime reference). Do not call "realistic hero" or "cutaway-ready". |
| 2 | Grab3D Washing Machine | "Created by grab3d", own manifest: origin **procedural**, "Built procedurally with Blender scripts. The scripts were written with the help of an AI coding assistant" (`ai_content:false`, `ai_assisted_code:true`), created 2026-10-07; "Cozy Interior Kit / Cozy Life Sim Pack" | CC0-1.0 claimed | Direct, no login (`grab3d.com/dl/washing-machine/washing-machine.glb`, 901,472 B; manifest fetched) | 9,190 tris, 2K baked base/normal/rough/metal, 0.600 × 0.644 × 0.850 m; door node hinge-pivoted; stylized rounded white body, sky-blue door ring, mint dial, colourful laundry | Only door + door glass as separate nodes; drum/laundry fused prop dressing; no tub/counterweight/suspension | **Rejected:** AI-assisted procedural catalogue asset, stylized cozy look, not human-authored mesh, not realistic. |
| 3 | tevy.dev Washing Machine | No author/studio name, no creation-method statement. 2026-10 catalogue (cars/trees/guns/skies/materials), GitHub `iruizsalinas/tevy` (created 2026-10-27) is website code only, "Assets are not stored in git" | CC0-1.0 | Direct, no login (`tevy.dev/models/washing-machine/v1/lod0.glb`, 451,188 B, meshopt + KTX2; LOD0/1/2) | 8,582 tris LOD0 (3,502 / 1,742), 0.602 × 0.85 × 0.643 m, `parts: door, drum`. Preview: clean unbranded white modern front-loader with tinted glass door, dial, display, 4 buttons, detergent drawer, kick panel | Claims door + drum as separate nodes only; no glass/bellows/tub/counterweight/springs/dampers listed | **Rejected: unverified human authorship.** Closest modern glass-door exterior among no-login downloads, but provenance fails the human-made test. |
| 4 | mint.gg Front Load Washing Machine | No author; 2026 catalogue with AI tools on-site ("Photo to 3D", "Customize with AI") | CC0 claimed | Direct, no login (1.1 MB GLB) | 18,638 tris, 3 textures, claims **1.36 × 1.93 × 1.34 m** (not realistic for a 600 mm washer) | Unknown, likely fused | **Rejected:** unverified 2026 catalogue, wrong scale, AI-adjacent. |
| 5 | innerscene.com Front-load washing machine | "Original Innerscene model", added 2026-10-16; parts library site also advertises an AI generator | CC0 | Direct, no login (559 KB GLB) | 0.598 × 0.590 × 0.848 m, materials only, no tri count published | Not established | **Rejected:** no human author or creation method; catalogue. |
| 6 | 3dassets.dev "front load washing machine 600" | Unknown; CC0 catalogue, search snippets mention open/close/drum-spin animations | CC0 claimed | **HTTP 522** (origin down) on page + API when checked | n/a | n/a | **Rejected:** unreachable + unverified catalogue. |
| 7 | getcarve.app Washing Machine | "Carve" Home pack | CC0 | Direct, no login (15 KB GLB) | **252 tris** | none | **Rejected:** low-poly, no PBR detail, no internals. |

Other no-login sources checked for completeness: **Poly Haven** API — 522 CC0 models, 22 in "Appliances" (vintage_microwave, electric_stove, vintage_electric_kettle, etc.), **zero washer/laundry/dryer and zero springs/dampers/pulleys**. **Blender Extensions** — 8 asset libraries; only rileyb3d has a washer (plus a separate dryer 4537255); Charge / Cube Diorama / Poly Haven Lite / ambientCG Lite have none. **Amazon Berkeley Objects** (CC BY 4.0, artist-made glTF, public S3) — scanned 147,702 listings and 7,953 3D-model rows: no washing machine/dryer (only laundry hamper + "washed" furniture finishes). **ambientCG** "washing" = 0; ShareTextures no washer; Poly Pizza hit is Quaternius low-poly. **Blender Studio** — no standalone washer ("worn-down washing machine drum" from Cosmos Laundromat is subscription-gated and an outdoor prop). **Thingiverse 4160851** "Lifting elements of the washing machine drum" (Evst93) — JSON-LD says CC-BY 4.0, but it is a 3D-print replacement lifter STL with JS-loaded files, not staged.

## Blocked by login gate — high-quality human-made CC-BY on Sketchfab

Sketchfab API `/v3/models/<uid>/download` returns **401** without a bearer token and the web `/models/<uid>/download` route **301s back to the model page** (verified on `67549616…` and `d81d8185…`). Under the no-login rule these are not usable, but they show where the quality ceiling sits if the owner ever permits a free account (multi-query Sketchfab API survey, 10 queries):

| Model | Author | Faces | Likes | Published | Licence |
|---|---|---|---|---|---|
| Washing Machine (`d81d81853a9f478ca9fac019eabcf453`) | re1monsen | 21,005 | 808 | 2021-08-26 | CC-BY 4.0 |
| Washing Machine 2 (`e53a2f45d31747a0b692db89ad06a45c`) | re1monsen | 53,936 | 222 | 2021-11-13 | CC-BY 4.0 |
| Washing Machine (new) (`82c91049303f4664a56cc0eaffa8d662`) | nikita.bulgakov | 289,773 | 310 | 2019-12-04 | CC-BY 4.0 |
| Washing Machine (`67549616d13246cfb1a540f9d6969078`) | Francesco Coldesina (topfrank2013) | 34,530 | 168 | 2017-10-22 | CC-BY 4.0 |
| Washing Machine (`a27aa928a6664473a0ebfbe2c7f72b23`) | Zlat (goldie) | 5,168 | 356 | 2019-05-11 | CC-BY 4.0 |
| Washing Machine (`a277b01c778c4053bb06f7903d3544b8`) | szalokiflora | 15,008 | 99 | 2022-10-19 | CC-BY 4.0 |
| Washer Dryer SBS (`79e4cdde40034be5be40eb4d9c9c92a2`) | maimo | 4,192 | 94 | 2021-07-06 | CC-BY 4.0 |
| Samsung Bespoke AI Laundry (`f7e8ba599ac2492fb1ae2ef94b3a406a`) | eltayerkebulan | 372,031 | 54 | 2025-04-04 | CC-BY 4.0 |
| Laundromat Washing Machine (`d33dde734e1042ceaf5e6c4ed1085ffc`) | local.yany | 87,114 | 35 | 2025-08-07 | CC-BY 4.0 |

Rejected inside Sketchfab results: **Horrd "Front Load Washer – Free CC0 3D Model"** (`528babfa7e9846c4a41fdce0b79591ac`, 85.5k faces, 2026-12-23) — page carries Sketchfab's **"Generated with AI"** flag and says "Created in Blender from an AI-assisted design"; CC-BY-NC models (D.art, HoangMinhNguyen, VoidyAssets, SimBytes) are also out; PSX/very low-poly entries ignored. None of these Sketchfab pages exposes internal drum/tub/suspension parts as documented nodes either.

## Other rejected candidates (and why)

- **BlendSwap** (11 washer results, `blendswap.com/3d/washing-machine`): all 2010–2016 low-poly Blender 2.4x–2.8x files with no PBR sets — signguy `/blend/11194` CC0 1.29 MB 2013 (door pivots, soap lid; "holes in drum just an image texture"); viper `/blend/16821` CC0 858 KB HardOps (~2015); Wig42 `/blend/15432` CC-BY 405 KB (front-only archviz); HelloHiHola `/blend/2884`, `/2887` CC-BY low-poly; Ulanbek `/blend/20660` CC0 dryer. Download routes are delay/login-gated.
- **CadNav** (`cadnav.com/3d/washing-machine.html`): manufacturer-branded LG/Samsung/Miele/Siemens/IFB/Zanussi models in legacy `.max/.3ds/.obj`, no CC licence, likely manufacturer-derived → unclear licence.
- **free3d.io** (12 legacy `.gsm/.obj/.3ds` models): download is an **x402-gated paid** service, licence unverified.
- **OpenGameArt "Household Appliances"** (Wes Burke, 2010, CC-BY 3.0): low-poly fridge/stove/dishwasher/microwave set, no washer.
- **itch.io**: PtDesigns "Colorful Laundry & Utility" (CC0 stylized PBR, page now 404); Vuena "Modular Apartment Interior Kit" (paid $10.79, "AI Assisted, Code"); Kado/others stylized/PSX/low-poly.
- **iMeshh Washing Machine 02** (230,423 polys): paid iMeshh plan + sign-in only.
- **freegameui.net / kivloft.com / 3d.freegameui.net**: SEO mirrors/aggregators of the same 2026 CC0 catalogue assets; no original provenance.
- **Thingiverse 2531148** "Mini washing machine" (vektorviktor): CC-BY-NC-SA → non-commercial, rejected.

## Previews (rendered by scout from the staged .blend in Blender 4.5.9 / Cycles CPU)

- `review/v5-plan/previews/washer/rileyb3d-3q-front.png` — 3/4 front: worn off-white cabinet, rust bleed at top-left of door, decals, dials, dark open porthole.
- `review/v5-plan/previews/washer/rileyb3d-front.png` — straight front.
- `review/v5-plan/previews/washer/rileyb3d-porthole-cu.png` — porthole close-up: confirms no glass, no drum; dark baked dish + flat grey plate inside ring.

## Gap list — what still has to be sourced or built for cutaway/drum scenes

Nothing in this survey provides usable internals as separate parts. Remaining gaps:

1. **Clean modern hero exterior** with glass porthole door (white/graphite cabinet, dial/display/drawer). Rileyb3d is worn beige and doorless; tevy geometry is modern but provenance-unverified.
2. **Door assembly, separable**: transparent/convex glass pane, bezel ring, handle, hinge pivot (to swing open for reveal "spread load").
3. **Bellows** (folded rubber door gasket ring).
4. **Perforated stainless inner drum + 3 lifters/paddles** (holes can be a texture/normal map; lifters need geometry for blanket contact).
5. **Drum rear spider / axle / pulley** (optional visibility in cutaway).
6. **Outer tub** (two-piece plastic tub) + sump hose.
7. **Counterweight blocks** (concrete top/front weights — simple geometry + Poly Haven concrete/metal PBR texture).
8. **Suspension**: 2–4 top springs + 2–4 bottom friction dampers/shock absorbers (no CC0 matches on Poly Haven).
9. **Optional drive**: belt + motor.
10. **Cutaway cabinet shell** (removable side/front panels or clip-plane-friendly shell) for the parallax/top-down offset-axle reveal.
11. **Wet clumped blanket + loose laundry** (character/garment scout scope).
12. Drum/tub internals would also need PBR materials: stainless steel (perforated normal/alpha), grey rubber, polypropylene plastic, concrete — Poly Haven/ambientCG CC0 textures can cover these; geometry does not exist ready-made.

## Recommended next step

- **Adopt rileyb3d** in the asset ledger now as a CC0 exterior prop (wide/medium beat, or a worn second machine) with its exact attribution line "Riley Brown / rileyb3d, CC0 1.0". Do not treat it as the hero door-camera model.
- **Decision needed from owner/manager** for the hero + cutaway, choose one: (a) allow a free Sketchfab account to obtain a human-made CC-BY glass-door washer (re1monsen 21k / bulgakov 290k / others above — still only exterior + door; internals not documented); (b) accept a provenance-unverified CC0 2026 catalogue mesh (tevy, 8.6k tris, door+drum nodes) as a starting blockout for the exterior and rebuild door glass/bellows/internals; or (c) build/kitbash the hero cabinet + door + internals in-project using Poly Haven CC0 textures, with rileyb3d only as the reference/background prop. All three leave items 2–10 above to build or source.

## Files delivered

- `projects/washing-machine-escape/review/v5-plan/asset-shortlist-washer.md` (this file)
- `projects/washing-machine-escape/assets/staging/washer/manifest.json` (URLs, licences, sha256, sizes, node stats, rejected/blocked lists)
- `projects/washing-machine-escape/assets/staging/washer/rileyb3d-washing-machine/washing-machine-9800066.blend` (47,850,143 B, sha256 `b46a4895…06837b`, as shipped)
- `projects/washing-machine-escape/assets/staging/washer/rileyb3d-washing-machine/washing-machine-9800066-derived.glb` (4,432,404 B, sha256 `bb2d4387…66eec8`, scout conversion, Normal_4096 + BaseColor_4096 + Metallic/Roughness_4096 JPEG q92, AO/Height omitted)
- `projects/washing-machine-escape/assets/staging/washer/rileyb3d-washing-machine/washing-machine-thumb.webp` (vendor thumbnail)
- `projects/washing-machine-escape/review/v5-plan/previews/washer/rileyb3d-3q-front.png`, `rileyb3d-front.png`, `rileyb3d-porthole-cu.png`

No files outside these paths were modified.
