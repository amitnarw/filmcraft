# Realistic-picture reusable recipe (Film 001 v5 → future films)

**What this is:** the one-file "how we made the realistic Film 001 picture" recipe, distilled from
`2026-12-30-realistic-picture-assets-bake-cloth/README.md` (findings) and
`2026-12-31-film001-v5-locks-and-fixes/README.md` (final integration + evidence). Start a new film
from here; go to the evidence docs for the reasoning and failed attempts.

**Hard rules (non-negotiable):** Three.js/Remotion is the renderer; final frames are deterministic
Three.js sampling offline bakes, never a Blender render farm or realtime SSR/TAA/SSGI. Assets are
human-made CC0/CC-BY only, each with a ledger row (URL, creator, licence, commercial use, changes);
AI-generated meshes/images/video/audio and unverified catalogues are forbidden; paid assets only with
explicit owner approval. Free assets first. The owner's eye is final; scope freeze beats polish.

---

## 1. Models & assets (what to use, how to prep)

| Slot | Choice | Licence / credit | Prep that mattered |
|---|---|---|---|
| Room shell, props, textures, garden | Poly Haven API + ambientCG: 66 assets = 31 glTF 2K models + 32 PBR 2K texture sets (Poly Haven; creators in manifest) | CC0 | Kept a manifest (`assets/staging/room/manifest.json`) with creators/URLs/sha256; runtime copies under `public/assets/...` |
| Washer | topfrank2013 "Washing Machine" by **Francesco Coldesina** (Sketchfab, CC-BY-4.0, 34.5k faces). Owner downloaded it (free login). | **CC-BY-4.0 — credit required** (`WASHER_ATTRIBUTION` in `washerAssets.ts`, ledger row) | Welded 32.8k→17k verts at 0.5 raw units, normalized height 0.85 m, floor y=0, split by connected components into `WasherCabinet` + `WasherDoor`, real hinge pivot at GLB-local x=0.112 z=0.140 (source door fixed open 65°, closed by +65°). Cutaway variant removes the opaque porthole-glass parts in Blender (`topfrank-hero-cutaway.glb`) leaving the model's own drum/gasket visible; a transparent highlight disc stands in for the glass. |
| Human figure | MakeHuman CC0 assets + MPFB2 (plugin, GPL tool) generated plain male "owner_male_b" | CC0 assets | 53-bone `game_engine` FK rig, 9 embedded textures, 8 meshes, no morph targets in export (8 macro shape keys zeroed via `morphTargetInfluences.fill(0)` because the body had them and clothes did not). Re-exported `public/assets/character/owner_male_b.glb` (~13.5 MB); ledger row `MH-owner_male_b`. |
| Cloth surface | Poly Haven fabric PBR (fleece, terry, denim, jersey, gingham, waffle) | CC0 (Rob Tuytel etc.; denim row `PH-denim_fabric` added) | Downscaled to 1k JPGs in `public/assets/cloth/<fabric>/{diff,nor,rough}.jpg` |
| What NOT to use | Blender Studio Einar (elderly + robot arm), Snow/Rain (stylized), Human Base Meshes (unrigged); 2026 "AI-assisted" catalogue washers; rileyb3d washer (vintage fused mesh, no door/internals) | — | Logged in shortlists `review/v5-plan/asset-shortlist-{room,washers,character}.md`; no sink-basin/faucet asset was ever found — accept gap honestly |

**Ledger discipline:** every selected asset gets a row in `visual-asset-ledger.csv` before it reaches
`public/`; keep URLs, creators, licence, commercial-use, modifications, attribution. Reject login-gated,
paid, unverified, AI-flagged, or low-detail assets. Credit lines for CC-BY must appear in code
(`WASHER_ATTRIBUTION`) and in the film description.

**Runtime loading:** `AssetLoader.ts` caches GLTFs/HDRI by path (`staticFile('assets/...')`), loads once,
`SkeletonUtils.clone` for skinned characters (never clone the cached GLTF directly). For MakeHuman
material fixes: force opaque depth-write (`transparent=false`, `alphaTest=0.2` cutout on
hair/lashes/eyebrows/eyes/high-poly), `castShadow/receiveShadow=true`, `frustumCulled=false`.

### 1.1 Restoring runtime assets (fresh clone / laptop switch)

Runtime assets under the repo-root `public/assets/` (222 MB) are **gitignored** — shared by every
Filmcraft film; never commit them, transfer zips, staging kits, bake caches or proof scratch.
Commit instead the 61 KB root `assets-manifest.json` (schema `filmcraft.runtime-assets.v1`:
`path`, `bytes`, `sha256`, `origin.type` = `url` / `polyhaven-resize` / `derived` + rebuild note).

```powershell
python scripts/fetch_assets.py               # restore + verify (idempotent)
python scripts/fetch_assets.py --verify-only # check only, no downloads
python scripts/fetch_assets.py --force       # repair mismatched files
```

- **135 files, 222.0 MB** in the shared manifest: **108 direct Poly Haven CC0 URLs** + **15
  `polyhaven-resize` cloth maps** (Pillow: source 2K JPG -> RGB, resize 1024x1024 LANCZOS, save JPEG
  quality 86 progressive = byte-identical to the locked textures) = **138 MB auto-downloaded** and
  SHA-256 verified; **12 derived Filmcraft outputs (84 MB)** cannot be downloaded: LOD tree
  (`projects/washing-machine-escape/src/film/v5/README-set.md`), washer GLBs
  (`projects/washing-machine-escape/bake/washer/make_cutaway.py` + CC-BY topfrank manual source),
  MakeHuman figure (`projects/washing-machine-escape/review/v5-plan/asset-shortlist-character.md`),
  Cycles v2 light bake (`projects/washing-machine-escape/bake/lighting/README.md`), Blender Cloth
  cache (`projects/washing-machine-escape/bake/cloth/README.md`). The script prints each recipe for
  missing derived files; both film laptops already have them from the transfer kit (or rebuild with
  Blender 4.5.9 via the `bake/` scripts).
- **Laptop migration (any machine):** on an older checkout with
  `projects/<film>/public/assets/`, run `git pull origin new-film` then
  `python scripts/fetch_assets.py` **without `--verify-only` first**. Restore adopts
  hash-matching legacy files into root (including derived outputs), downloads/repairs the rest
  and removes empty legacy folders; `--verify-only` only checks and reports legacy files as
  missing. `--dest` disables legacy adoption so fresh-restore tests never move real project files.
  `npm run assets` / `npm run assets:verify` in the Film 001 project call the same script.
- **Adding new assets (shared too):** put any newly downloaded/baked runtime asset under root
  `public/assets/<namespace>/...` (never `projects/<film>/public/...`), append its entry (`path`,
  `bytes`, `sha256`, `origin` = `url` / `polyhaven-resize` / `derived` + `recipe_doc`) to root
  `assets-manifest.json`, run `python scripts/fetch_assets.py --verify-only`, and commit the
  manifest + film ledger row only. Restore handles every manifest entry generically, so new files
  behave exactly like the existing kit on every laptop; `--verify-only` warns about unlisted
  files under `public/assets/` that still need a manifest entry. All films resolve them with
  `staticFile('assets/...')` from repo-root `public/` (`scripts/render-scene.cjs` passes
  `--public-dir=<repo>/public`; local gitignored `projects/remotion/remotion.config.ts` sets
  `Config.setPublicDir('../../public')`).
- Verified by full clean restore into a temp dir: 123/123 downloadable files exact SHA-256, 12
  derived reported, 0 errors (~1 min); `--verify-only` on the root kit: 135/135 ok.

## 2. Light (path-traced bake → Three.js sampling)

**Bake (Blender 4.5.9 LTS, portable, not on PATH):**
`C:\Users\admin\tools\blender-4.5.9-windows-x64\blender.exe --background --factory-startup -P script.py`

- Build the real set (sourced kit + washer + garden), not a blockout, for the production bake (`bake/lighting/out-v2`).
- Cycles CPU, v2 targets/stats (i5-1235U, ~20 min total): 540×960 targets, 128 spp, AgX Base Contrast +4.7 EV; 1024×512 HDR equirect env; 125 SH L2 irradiance probes; 5 shell diffuse GI lightmaps (floor/ceiling/left/right/back wall) 160 spp, σ3 px; 29.4 MB real-set GLB. Lightmap correction: **E = π·bake** (no albedo division).
- Outputs consumed at runtime: `env_equirect.hdr`, `probes_sh_l2.json`, `lm_*.hdr`, `bake_metadata.json`. Details in `bake/lighting/README.md`.

**Three.js integration (`LightingV5.tsx`, `SetV5.tsx`):**
- `LightingV5` sets `scene.environment` (PMREM from equirect), `environmentIntensity`, `environmentRotation`, adds shadow sun + probe `HemisphereLight`, forces `PCFSoftShadowMap`.
- `SetV5` binds the five `lm_*.hdr` lightmaps via planar `uv1` (`lightMap.channel = 1`); `LightingV5`/`SetV5` must use the same `version`.
- Exposure is **not** owned by LightingV5: pass `LIGHTING_CALIB.v2.exposure = 9.0` to `<PostPipeline exposure=...>` (v4's 0.96 is wrong for this radiometric data).
- Both components `delayRender()`, load via cached promises, commit, call R3F `advance()` twice, then `continueRender()`. Never capture before mount.
- **ExposureLock:** wrap `useFrame(() => { gl.toneMappingExposure = value })` inside `<PostPipeline>` children (in `FilmV5.tsx`). Without it R3F prop reconciliation resets exposure between video frames → bright frame 0, ~10× darker rest (2 flashes / 1 dip → 0/0 after fix). Check video, never only stills.

**Gotchas:**
- Cycles AgX targets ≠ Three ACES output (targets are lighting references, not pixel-matched finals).
- Lightmaps baked with the open-door washer / garden tree LOD differ slightly from the closed-door final set.
- Remotion CLI run from `projects/remotion` uses `--public-dir=..\..\public` (shared repo-root `public/`; `scripts/render-scene.cjs` passes `<repo>/public`; add `Config.setPublicDir('../../public')` to the gitignored local `projects/remotion/remotion.config.ts` to omit the flag, as on this laptop).
- Long renders exceed the default 30 s frame timeout: `--timeout=300000`; if a Chrome tab throws `Cannot read properties of null (reading 'alpha')` at `--concurrency=2`, rerun `--concurrency=1`. `VALIDATE_STATUS false` shader lines are benign.

## 3. Cloth (Blender Cloth bake → Three.js playback)

**Use Blender Cloth** (`bake/cloth/`, `build_bake.py`): 4 pattern garments in one cloth object
(blanket, bath towel, trousers with crotch fork, folded-sleeve shirt), 4,048 verts / 3,756 quads,
~11–13 mm spacing, inside a visual drum r=0.24/0.36 m with 3 lifters. Periodic 8 s rigid-drum drive
`θ(t) = 1.36 + 2π(6·(t/8) − 0.4·sin(2πt/8))` rad ≈ 6 rev/8 s, 0.435→1.064 rev/s, 2 s pre-roll
(1.5 s settle + 0.5 s Hermite spin-up) + 8 s cache = 15.5 min bake. Self-collision 8 mm, 8 steps,
collision quality 2, Drag 3.0, gravity −6 m/s², air damping 2.0 (wet-drag/buoyancy proxies).
Cache `FCBLT001` → `public/assets/sim/laundry_cache.bin` (~29 MB), played by `ClothBlenderV5.tsx`
mapped 1× over each scene window (t 0.05 → 7/8 s, no wrap; loop not closed: mean pose diff 0.224 m
t=0→8, acceptable because each scene shows it once).

**Do NOT reuse the Rust XPBD cloth-water solver** (`sim/`, `ClothWaterV5.tsx` FCWAT001/2 caches):
particle-sphere barriers + coarse XPBD do not converge for ~10k wet self-colliding verts in a rotating
drum (p95 stretch 15–20%, worst 76–112% / shards). `src/film/v5/README-cloth.md` documents that
rejected playback only — final film uses `ClothBlenderV5.tsx`. Limits accepted: no two-way fluid
coupling, no water surface, 4 simplified garments.

**Cutaway / closed-door restore:** Scene 1 uses the welded closed-door washer; Scenes 2–6 use the
cutaway GLB until the shut-door moment, where the full closed-door GLB replaces it (`FULL_MODEL_FRAME`).
Cheap, deterministic, and the last shot matches the Scene 1 loop look.

## 4. Camera, owner motion, loop seam (what made the picture "not slide")

- **Owner walk (Scene 6):** stepped root (move only the middle ~68 % of each step slot, hold on
  plant) + leg cycle on rig bones `thigh_l/r`, `calf_l/r`, `foot_l/r` (hip swing ±0.11 rad,
  swing-knee flex 0.5 rad peaking mid-slot, ankle dorsiflexion + stance push-off roll), body bob,
  arm counter-swing, spine lean, and a 0.35 s close-out step bringing the rear foot beside the planted
  one. Sign convention: bone-local +X rotation; figure faces +Z → negative = leg forward. Keep
  `amp` zero for all locked t (guard the rotate calls with exact 0) so earlier scenes stay
  byte-identical. Probes: `ownerlegs.ts`, `legjumps.ts`, `turnprobe.ts`, `ownersteps.ts`.
- **Loop seam:** `machineStateAt` loop conform gated to the last second (t ≥ 51 s): blend
  `rockX/rockZ`, `tubOffset`, wrapped drum angle to their frame-0 values landing at
  `(RUNTIME_FRAMES-1)/FPS`. Probe `loopstate.ts` (`max |f0 − f1559| = 0`). For pixel checks render
  a *lossless still* of the last frame and diff against Scene 1 frame 0 — comparing an H.264 frame to
  a PNG inflates noise (mean ~5 vs true ~1.6; caption band + foliage AA are expected residuals).
- **Locked-scene safety:** any shared-module change → re-render one still per locked scene and
  pixel-diff (`lockdiff.py`, max abs diff must be 0). Never touch locked scene config/source without an
  owner-recorded reopen; the owner alone marks `APPROVED_LOCKED` in `review/review-log.csv`.

## 5. Verify & commands (copy-paste)

Workdir `projects/remotion` (render) and repo root (python). Restore gitignored shared assets first (root):
```powershell
python scripts\fetch_assets.py --verify-only   # or without --verify-only to restore/adopt
```
```powershell
# still (0.5 scale draft)
node node_modules\@remotion\cli\remotion-cli.js still ..\washing-machine-escape\src\index.tsx <comp> <out.png> ^
  --frame=<localFrame> --scale=0.5 --timeout=300000 ^
  --props=..\washing-machine-escape\review\render-cache\props-draft.json ^
  --public-dir=..\..\public --overwrite
# clip (540x960 silent draft)
node node_modules\@remotion\cli\remotion-cli.js render ..\washing-machine-escape\src\index.tsx <comp> <out.mp4> ^
  --codec=h264 --scale=0.5 --frames=0-269 --concurrency=1 --timeout=300000 ^
  --props=..\washing-machine-escape\review\render-cache\props-draft.json ^
  --public-dir=..\..\public --overwrite
# craft review + stills from clip
python scripts\craft_review.py --video <mp4> --out <dir> --brief "<line>" --camera-note "<note>" --shots <timeline.json>
ffmpeg -y -v error -i <mp4> -vf "select=eq(n\,<local>)" -frames:v 1 <png>
```
Compositions/lengths: `escape-hook` 0–329 (330), `clump` 330–599 (270), `orbit-tug` 600–839 (240),
`resonance` 840–1079 (240), `walk` 1080–1289 (210), `reveal-loop` 1290–1559 (270); `RUNTIME_FRAMES=1560`,
30 fps, 1080×1920 design, drafts at `--scale=0.5` (540×960).

**Gates:** craft review lit/moving/readable + 0 dips/0 flashes; audio master `scripts/finish.py --audio`
(no bypass); narrator must be a real approved human; music owner choice + audition sign-off before
locks. `tsc --noEmit` clean before renders (in `projects/washing-machine-escape`).

## 6. Cost & pitfalls (honest)

- Blender Cloth bake 15.5 min (i5-1235U); Cycles v2 bake ~20 min; draft still ~1–3 min (startup
  dominated), 270-frame draft clip ~5 min at concurrency 1.
- 4–5 failed custom solver/bake iterations preceded the "use the wheel" pipeline; record the reuse
  check in `research/approach-<topic>.md` before any custom build.
- Byte-level purity is a habit: guard new motion behind `t` conditions and exact-zero checks, diff
  locked stills after every shared edit, and never call a proof final.
