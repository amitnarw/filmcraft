# Approach — assets (v5 rebuild)

**Owner decision (2026-12-30):** stop hand-building static objects; use ready-made high-quality human-made models. Free CC0/CC-BY only; no paid assets; no AI-generated images/video/meshes or unverified assets. Every final asset needs a ledger row (source, creator, licence, commercial use, changes). Owner does not need to pre-approve shortlist; manager selects on quality and cutaway/rig readiness and shows previews/proof stills.

## Wheel check (existing before sourcing)

- Existing v4 set/props/garments in `src/film/Set.tsx` / `Interior.tsx` are hand-built and rejected by owner for the washer/realism (v4 record: `review/scene-01-escape-hook/NOTES.md`).
- Project asset folders contain no sourced 3D models.
- Free libraries to survey: Poly Haven (CC0 models, textures, HDRIs via API), Blender Studio open assets, other CC0/CC-BY human-made sources with verifiable provenance.

## Required outputs

- Washer scout: `review/v5-plan/asset-shortlist-washer.md` + files under `assets/staging/washer/`. Requirements: PBR front-loader, separable door glass/bellows/drum/tub/lifters/counterweight/springs/dampers or clean cutaway; human-authored provenance; CC0/CC-BY; no login/payment. If none has usable internals, combine best exterior with separately sourced/modelled authentic internals.
- Room/props scout: `review/v5-plan/asset-shortlist-room.md` + files under `assets/staging/room/`. Sink/cabinet, bottles, wicker basket, clock, shelving, laundry props, foliage/tree assets, wall/floor/wood/metal/fabric PBR materials (Poly Haven-style CC0), interior HDRI if useful.
- Character/garment scout: `review/v5-plan/asset-shortlist-character.md` + files under `assets/staging/character/`. Rigged human figure usable for crouch/reach/door work + cloth garment models/patterns only if simulation-usable.

## Rejection rules

- Reject anything explicitly AI-generated, auto-generated web catalogue spam, unclear provenance/licence, login-gated, paid, or low-detail "PSX/low-poly" quality.
- Do not edit `src/film/` or reviewer-owned gate files from scout work.

## Runtime assets (2026-12-31)

Runtime copies under the shared repo-root `public/assets/` are **not committed** (gitignored).
The repo root commits `assets-manifest.json` (135 files, 222 MB: SHA-256, bytes, upstream URL or
derived rebuild recipe) and `scripts/fetch_assets.py` restores/verifies it like `npm install`:
108 Poly Haven direct URLs + 15 cloth maps resized from Poly Haven 2K with Pillow (byte-identical)
download automatically (138 MB); 12 derived outputs (LOD tree, washer GLBs, MakeHuman figure,
Cycles v2 light bake, Blender Cloth cache) print their repo-relative `bake/` recipe and are
already on the film laptops from the transfer kit.
Run `python scripts/fetch_assets.py` from the repo root (`--verify-only` to check).
Source staging kit (`assets/staging/`, 2.7 GB) was local-only and deleted; its small provenance
manifests are kept in `research/asset-manifests/`.
