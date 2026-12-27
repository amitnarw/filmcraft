# 00 — Rocketbox character look test (Beat A, quick time-boxed spike)

**Agent:** subagent for the owner (look-test prep)
**Date:** 25 Dec 2026
**Question:** can the Rocketbox-first recommendation in T10 / the 05 Addendum (Phase R) actually be fetched, loaded in our stack and rendered as a Beat A look-test still — and what does the first frame look like?
**Status:** **still rendered — 6 frames, 1080×1920.** **This is NOT a Phase R pass.** Pass/fail is an owner/human judgement against the R5 gates and the 2026 reference tiles; this file only records what was fetched, how it behaved and what the frames show.

**Scope / files touched:**
- New asset cache: `C:\Users\Narwal\Desktop\Filmcraft\assets\characters\rocketbox\` (132.8 MiB, self-ignored via its own `.gitignore` → `*`; no existing `.gitignore` edited).
- New test project: `C:\Users\Narwal\Desktop\projects\remotion\character-looktest\` (`scene.html`, `scene.js`, `server.cjs`, `serve.cjs`, `render.cjs`, `tools-contact-sheet.cjs`, `tools-compare.cjs`, `vendor/rocketbox-threejs/`, `out/`, `README.md`).
- New research folder: this file only.
- **Not touched:** `power-bill/`, existing Filmcraft docs/skills/.gitignore, `node_modules`, Remotion config. `git status` in Filmcraft shows only pre-existing edits by others (docs/, README, presets, older research files); the asset folder does not appear (ignored). No Blender, no browser install, no new npm install into the repo (npm package was fetched to temp only and vendored by copy).

---

## 1. What was downloaded (live, 25 Dec 2026)

Release: `ch-bas/rocketbox-threejs` **v0.3.0** — `https://github.com/ch-bas/rocketbox-threejs/releases/tag/v0.3.0` (release asset list read from `/releases/expanded_assets/v0.3.0`, HTTP 200; GitHub API was rate-limited, HTML used instead). No login, no token.

| Asset | URL | Size | Kept at |
|---|---|---:|---|
| npm package | `https://registry.npmjs.org/rocketbox-threejs/-/rocketbox-threejs-0.3.0.tgz` | 372,197 B unpacked (73 files) | `character-looktest/vendor/rocketbox-threejs/` (`dist/`, `lib/`, `LICENSE`, `README.md`, `package.json`) |
| `rocketbox-threejs-mid.zip` | `https://github.com/ch-bas/rocketbox-threejs/releases/download/v0.3.0/rocketbox-threejs-mid.zip` | 107,382,884 B = **102.4 MiB** (downloaded in 70 s) | extracted → `assets/characters/rocketbox/mid/` — **115 `<Name>.mid.glb`** + `index.json`, `LICENSE-ROCKETBOX.md`, `CREDITS.md` (129.1 MiB extracted) |
| `rocketbox-threejs-animations.zip` | `…/download/v0.3.0/rocketbox-threejs-animations.zip` | 1,834,129 B = 1.75 MiB | `assets/characters/rocketbox/animations/` (`rocketbox-anims-male.glb` 1.53 MB, `rocketbox-anims-female.glb` 1.38 MB, `index.json`, licence/credits) |
| `rocketbox-threejs-thumbs.zip` | `…/download/v0.3.0/rocketbox-threejs-thumbs.zip` | 438,920 B = 0.42 MiB | `assets/characters/rocketbox/thumbs/` (115 × 256×144 WebP, `index.json`, licence/credits) |
| release `index.json` | `…/download/v0.3.0/index.json` | 200,577 B | `assets/characters/rocketbox/index.json` (catalogue: ids, category, gender, bones, per-level bytes/tris/morph counts, archive hashes) |
| release `report.json` | `…/download/v0.3.0/report.json` | 4.9 MB | **not kept** (downloaded to temp only for inspection) |

**Total asset cache: 246 files, 139,283,610 B = 132.8 MiB** (under the ~150 MB cap; includes the duplicated small `index.json`/licence inside each extracted zip).
**Not downloaded:** `low.zip` (38 MB), `high.zip` (331 MB), `full.zip` (118 MB). `high` URLs exist and can be dropped in later if `mid` looks soft on the hero face — see §6.

**Licence (as shipped in the zips):**
- Avatars + animations: **MIT, Copyright (c) 2020 Microsoft** (`LICENSE-ROCKETBOX.md`, `CREDITS.md` in `assets/characters/rocketbox/` and inside each zip folder; every GLB's `asset.copyright`). Redistributable with notice; safe to commit chosen GLBs with the licence text. Upstream `microsoft/Microsoft-Rocketbox` commit pinned by the converter: `0943055db6ec570bcef9f2c8b41c9e5467c808f9`.
- Loader `rocketbox-threejs@0.3.0`: **MIT, Copyright (c) 2026 bassem chagra** (`LICENSE` in `vendor/rocketbox-threejs/`). Not affiliated with/endorsed by Microsoft.
- No account, no click-through, no "no-AI" clause (we still do not train on them). Credits file asks that research users consider citing Gonzalez-Franco et al. 2020 (optional).

**Git-ignore note:** `Filmcraft/.gitignore` only ignores `assets/samples/`, so the new folder ignores itself with `assets/characters/rocketbox/.gitignore` (`*`, `!.gitignore`). `git check-ignore -v` confirms `mid/Male_Adult_01.mid.glb` is ignored. If Beat A/B pass and chosen GLBs are to be committed, either un-ignore just those files or move them next to the composition with `LICENSE-ROCKETBOX.md` + `CREDITS.md` (MIT allows it; T10 R5 item 7).

---

## 2. Package API findings (read from the tarball + live behaviour)

Docs: package `README.md`, `lib/*.ts` sources, and the repo's `docs/api.md` / `docs/catalog.md` (fetched from `raw.githubusercontent.com/ch-bas/rocketbox-threejs/main/`; API reference 65 KB).

**The npm package contains the loader only — no assets.** You must host the GLBs yourself; the README explicitly says so. Asset filenames and layout:

- Avatars: `<baseUrl>/<id>.<lod>.glb`, `lod ∈ high | mid | low | full`; default `mid`. `loadAvatar({ id, lod, baseUrl })` or `loadAvatar(url)`. A bare id containing no `/ . :` is rejected with a hint; a filename ending in `.glb` is rejected (pass id + lod).
- Clips: `clipSetUrl(skeleton, baseUrl)` → `<baseUrl>/rocketbox-anims-<skeleton>.glb`, `skeleton ∈ 'female' | 'male'`; choose by `clipSkeletonFor(avatar)` (children play the set matching their gender; male/female are separate takes, both play on every body).
- `loadClipSet(url)` → `ClipSet`; `clips.clipFor(name, avatar)` returns the clip fitted to that body's proportions (use this, not the raw clip, for correct root travel/leg length). `clips.names` lists the 25 names (confirmed live: 25 clips loaded).
- `avatarUrl(ref)` builds the URL; `defaultAvatarLoader()` returns a shared `GLTFLoader`. `loadAvatar` sets `MeshoptDecoder` on the default loader itself (all GLB use `EXT_meshopt_compression` + `EXT_texture_webp` + `KHR_mesh_quantization`). In our browser page we just mapped `three` and `three/addons/` with an import map; no manual decoder registration was needed.

**What worked, live, in the browser (Chrome + three 0.178.0):**

```js
const avatar = await loadAvatar({ id: 'Male_Adult_03', lod: 'mid', baseUrl: '/assets/mid' });
scene.add(avatar.scene);
const clips = await loadClipSet(clipSetUrl('male', '/assets/animations/'));
const clip = clips.clipFor('sit_table_idle', avatar);
const animator = new AvatarAnimator(avatar, { fade: 0 });
animator.play(clip, { fade: 0, loop: true });     // play() binds the clip for this avatar internally
animator.mixer.setTime(t); animator.update(0);    // deterministic seek, no wall clock
const face = new FaceExpression(avatar);
face.set('surprised', { fade: 0, weight: 1 });    // writes ARKit AK_* weights at once
avatar.setMorph('AK_09_EyeBlinkLeft', 1); avatar.setMorph('AK_10_EyeBlinkRight', 1); // blinks
renderer.render(scene, camera);
```

- **Load:** 0.8 s to ready on this laptop (server on loopback, local files, cold Chrome), including GLB parse, clip-set parse and first frame. No errors; one harmless 404 (browser `favicon.ico`).
- **Avatar facts (live):** `state.bones = 80`, `duration(sit_table_idle, male) = 45.7 s`, `clipCount = 25`, `morphCount = 67`, materials `m004_head`, `m004_body`, `m004_opacity` (MeshStandardMaterial; `m004_opacity` is `transparent: true`, `alphaTest = 0.02` after the loader's default hair handling).
- **Blink shape names are `AK_09_EyeBlinkLeft` / `AK_10_EyeBlinkRight`** (found by filtering the 67 morph names for `/EyeBlink/i`). `EXPRESSIONS` uses only `AK_*` ARKit names; `surprised` = `AK_03_BrowInnerUp` 1, `brows 4/5 OuterUp` 1, `eyes 21/22 Wide` 1, `AK_25_JawOpen` 0.5, `AK_32_MouthFunnel` 0.2; `sad` = `AK_03_BrowInnerUp` 1, `brows 1/2 Down` 0.3, `MouthFrown 30/31` 0.9, `AK_42_MouthShrugLower` 0.5, `EyeSquint 19/20` 0.5; `afraid` similar to surprised with `MouthStretch` and `JawOpen` 0.15.
- **Deterministic seek:** `animator.mixer.setTime(t)` then `animator.update(0)` gives frame-pure poses. Re-render + seek-away-and-back produced **identical canvas hashes** (`319c47c0` × 3, 135×240 downsample FNV hash) — see §3.
- **Bounds:** the animator's default `bounds: true` moves each skinned mesh's bounding sphere with the pelvis, so `frustumCulled = false` is *not* required (we set it anyway in `scene.js`; both work). The API doc's claim that `AvatarAnimator` is not seekable was not tested in Remotion: here the direct `animator.mixer.setTime()` path worked.
- **No `sit` placement needed for the idle loop:** `sit_table_idle` is an in-place loop (male pelvis start [0, 0.5787, 0]); for the first look-test still we simply placed the avatar at the origin facing +Z with a table top at y = 0.76 m and z ≈ +0.24 m front edge. Hands rest right on the table top. `startForEnd`/`placementAfter` (documented for `sit_down_table` 0.65 m forward + −90° heading) are only needed for the sit-down/stand-up transitions, not for this loop.
- **Avatar cast:** the catalogue (`index.json`) has 115 avatars: 40 adults (19 F / 21 M), 4 children, 71 professions. Thumbnails made into contact sheets (`out/thumbs-adults.png`, 40 on one sheet; run `node tools-contact-sheet.cjs professions` for the 71). **We used `Male_Adult_03`** (grey-haired older man, plaid/olive jacket, maroon shirt, dark trousers) — picked from the Adults sheet as a plausible middle-aged/older homeowner; `Male_Adult_14`, `Female_Adult_09`, `Female_Adult_14` are other homeowner-looking candidates seen in the sheet thumbs. **Owner should choose the face** — reviewer is not deciding the cast.

---

## 3. What was rendered

Command: `cd character-looktest && node render.cjs Male_Adult_03 mid` (~25 s total: 0.8 s load + 6 stills + determinism check). Headless Chrome (`C:/Program Files/Google/Chrome/Application/chrome.exe`) via existing `playwright-core`, args `--use-angle=d3d11 --enable-gpu --ignore-gpu-blocklist --enable-webgl`; 1080×1920 deviceScaleFactor 1; JPEG q93.
Renderer reported by Chrome: **`ANGLE (AMD, AMD Radeon(TM) Graphics (0x00001681) Direct3D11 vs_5_0 ps_5_0, D3D11)`** — i.e. this headless launch picked the **integrated AMD Radeon GPU, not the RTX 3060**. Per-frame/timing numbers below are therefore not RTX 3060 numbers and not Remotion numbers.

**Outputs (all under `C:\Users\Narwal\Desktop\projects\remotion\character-looktest\out\`):**

| File | What it is |
|---|---|
| `rocketbox-beatA-neutral.jpg` | **main still** — `sit_table_idle` at clip t = 4.0 s, face `neutral` (hands clasped on table, bill foreground-left, mug right, cool window upper-left, warm lamp wash top-right) |
| `rocketbox-beatA-surprised.jpg` | t = 4.8 s, `FaceExpression.set('surprised', {fade:0})` (mouth opens, brows lift, eyes widen slightly) |
| `rocketbox-beatA-surprised-085.jpg` | t = 4.83 s, `surprised` at weight 0.85 with a 25 % blink — the "+0.8 s mid-fade" candidate |
| `rocketbox-beatA-sad.jpg` | t = 5.0 s, `sad` (brows pinch, mouth corners down) |
| `rocketbox-beatA-afraid.jpg` | t = 5.2 s, `afraid` (wide eyes, open mouth, brows up) |
| `rocketbox-beatA-blink.jpg` | t = 4.3 s, neutral + `AK_09_EyeBlinkLeft` / `AK_10_EyeBlinkRight` = 1 |
| `rocketbox-beatA-compare.jpg` | 5-up strip (neutral / blink / surprised / sad / afraid) at 360 px wide per tile (≈ one-third of phone width) |
| `looktest-state.json` | full state dump (materials, morph names, clip names, hashes, per-shot tris/draw calls/screenshot ms, console log) |
| `thumbs-adults.png` | 40 Adults thumbnails for casting |

**Measured in this harness (still only):** 9,294 triangles, 30 draw calls; page load 0.8 s; WebGL render + page JPEG screenshot **34–53 ms per still**; determinism hashes identical (`319c47c0` on three renders incl. round-trip seek). Not measured: Remotion per-frame time, video encode, final post chain (bloom/halation/DOF/grain/vignette), VRAM/RAM, RTX 3060 performance.

**Scene in `scene.js`:** simple hand-built kitchen-at-night set — dark green wall + backsplash + rail, two upper cabinet blocks, blue night window with frame/mullions and a few bokeh dots (back-left), low chair rails, wood-grain table (procedural canvas texture), procedural "POWER BILL $412.80 + 18 %" paper sheet with bar chart (foreground-left), ceramic mug with coffee, lamp with emissive shade (right, mostly out of frame but its warm wash is visible), ACESFilmic tone mapping, exposure 1.06, one shadow-casting Spotlight as warm key from the lamp, cool blue rim DirectionalLight from back-left, hemisphere + cool fill; a CSS radial overlay adds a warm lamp wash and vignette (cheap 2D stand-in for post; **no bloom, DOF, grain, captions or motion blur**).

---

## 4. Observations vs Phase R gates (R5) — **no pass/fail claimed**

| R5 gate | What the stills show (reviewer observation) | Status |
|---|---|---|
| **1. Read test** ("would I accept this as a silent supporting shot in a 2026 Zack-format Short?") | **For:** it is immediately a real person seated at a table with clasped hands, a bill under his hands, a mug; plaid jacket/red shirt/skin textures are sharp at 1080 px (`mid` 1024 px maps); the face has clear bone structure; the pose reads "quiet worry". **Against:** the face is gaunt/high-contrast and reads as a dated game/NPC character (the T10 "10-year-old mesh" warning is visible); the warm key is harsh orange on the lit side while the other side has blotchy blue rim patches on forehead/temple; hands are large and blocky; the set behind is crude flat boxes, the window is a flat blue rectangle, and the lamp is out of frame. No reference tiles were opened side-by-side in this spike. | **Owner judgement required.** Reviewer's read: the mesh reads as a real person, not a VR blob; whether it passes "2026 Zack" phone-scale acceptance is not something this agent should decide. |
| **2. Living face** (at 480×854 equivalent: expression visible without caption, blinks visible, eyes not painted) | On the 360-px-wide compare tiles, `surprised` (open jaw, slightly raised brows), `sad` (pinched brows, frown) and `afraid` (wide eyes/open mouth) are distinguishable without labels. **`neutral → surprised` is carried mostly by the opening jaw; the brow change is subtle.** A full blink (`blink=1`, both shapes) is **barely visible at the 360 px tile** and subtle at 1080 px. Eyes are dark and not obviously glossy (no separate eye material/highlight; the silhouette-lit eye looks painted). | **Partial / needs owner check at 480×854.** Weight 0.85 + 25 % blink frame exists as an alternative. |
| **3. No artefacts at medium framing** | No hair-sorting pops or alpha slabs seen (short hair, opaque body; `m004_opacity` is transparent with alphaTest 0.02). Hands rest right at table top height and cover the bill's upper-right corner (the "$412.80" is partially covered — a nudge of the bill would clear it; the bill is a lying foreground prop, not hand-attached). No toes visible (cropped by table top / frame). Chair rails sit behind the avatar plausibly. Blotchy blue rim patches on the face (see gate 1) are a look-dev issue, not a crash/sort artefact. | **Mostly OK in stills**; rim patches / bill overlap are fixable look-dev notes. |
| **4. Determinism** | `render(neutral)` → hash `319c47c0`; render something else → render neutral again → `319c47c0`; seek to t = 17.3 s and back to 4.0 s via `mixer.setTime` → `319c47c0`. | **Pass in this harness** (browser page, canvas hash). Remotion `<ThreeCanvas>` path not tested. |
| **5. Performance budget** (≤2.0 s/frame hard, ≤1.5 s/frame avg at 1080×1920 with final post) | 9,294 tris, 30 draw calls, 0.8 s load, 34–53 ms per still screenshot; **on integrated AMD Radeon via ANGLE, without final post, without Remotion**. | **Not assessable here** (no Remotion, no post, no RTX 3060). Expected negligible. |
| **6. Plan integrity** | Not applicable — no power-bill stage, caption, audio or timeline was touched. This was an isolated single-avatar look test (Shot A gateway only). | N/A |
| **7. Licence files shipped** | `LICENSE-ROCKETBOX.md`, `CREDITS.md`, `LICENSE-rocketbox-threejs-MIT.txt`, `index.json` are in the asset cache; vendor package includes its `LICENSE`; `out/looktest-state.json` carries the asset provenance. No Mixamo files involved. | **Ready** for any later commit of chosen GLBs. |

---

## 5. Blockers and gaps (what was NOT done)

- **No video clip / Remotion render** — stills only from a standalone HTML page via Chrome + playwright-core. No `RocketboxStage.tsx`, no `remotion render --gl=angle` timing, no mp4.
- **Shot B** (`Business_Male_0x` / `work_table`, optional Beat B) and **Shot C** (blacked-out silhouette, landing) not attempted; durations/time-box ended after the Beat A stills.
- **`high` LOD** (2048 px textures) not tried — `mid` already looks sharp; download `high.zip` (331 MB) or a single `<id>.high.glb` from the release if the owner wants a hero-face comparison.
- **Final post** (bloom/halation/DOF/grain/vignette) not applied; only a CSS warm-wash + vignette overlay.
- **Blink barely reads** at 360 px tile; needs an owner look at 480×854 (the R5 gate 2 size) and possibly stronger blink weight or a longer closed-eye hold.
- **Rim-light blotches on the face** — likely specular/normal interaction with the harsh range; would need look-dev (material roughness or softer rim) before any pass.
- **GPU note:** headless Chrome here selected the integrated AMD Radeon GPU, not the RTX 3060. When this goes into Remotion, verify the renderer string (`WEBGL_debug_renderer_info`) as T6/T10 planned.

---

## 6. How to reproduce / next steps

**Run:**
```powershell
cd C:\Users\Narwal\Desktop\projects\remotion\character-looktest
node render.cjs Male_Adult_03 mid        # re-render 6 stills + state json (~25 s)
node serve.cjs                           # http://localhost:5179/  (scene.html?avatar=...&lod=mid)
node tools-contact-sheet.cjs adults      # or: professions
node tools-compare.cjs                   # 5-up expression strip
```
Assets live in `C:\Users\Narwal\Desktop\Filmcraft\assets\characters\rocketbox\` (`mid/`, `animations/`, `thumbs/`); `server.cjs` maps them at `/assets/` and the repo's `node_modules/three` at `/three/`. Override the asset folder with env `ROCKETBOX_ASSETS`. No npm install was run inside `character-looktest`.

**Owner decisions next (in order):**
1. **Look at the stills** (`rocketbox-beatA-neutral.jpg`, `rocketbox-beatA-compare.jpg`, and `surprised`/`sad`/`afraid`) side-by-side with the 2026 contact tiles at phone scale — **owner judgement on R5 gates 1–2**; no pass is claimed here.
2. **Pick the cast** from `out/thumbs-adults.png` (or run the professions sheet for the Beat B analyst) — `Male_Adult_03` is only the test pick.
3. **If encouraging:** (a) optional `high` test for `Male_Adult_03` (single-file URL from the release: `…/download/v0.3.0/rocketbox-threejs-high.zip` 331 MB, or ask for just that GLB to be added); (b) port `scene.js` into a small Remotion `RocketboxStage.tsx` on the existing `three@0.178` / R3F 9.2 stack using the same `loadAvatar` + `loadClipSet` + `mixer.setTime(t)` clock (pin `rocketbox-threejs@0.3.0` or keep the vendored copy), verify `--gl=angle` uses the RTX 3060, measure per-frame time with the final post chain, then add captions and render Shot A as a 2 s clip. Only then extend to Shot B (`Business_Male_0x` + `work_table`) and the Shot C silhouette.
4. **If it reads "old game NPC / too subtle" at phone scale:** stop character work per T10 R6 — keep the 05 no-character plan + implied-human silhouette/hand; optionally run the **Phase M Mixamo Remy fallback** (owner personal Adobe ID; Remy FBX + `Typing` / `Sitting Disbelief — Hands On Head` / `Agony — Holding The Head`; raw files never committed; needs owner-approved conversion-only Blender 4.2+ or the `fbx2gltf` + merge spike — not attempted here, Blender absent).
5. **Repo/asset hygiene:** currently the 132.8 MiB cache is self-ignored. If Phase R passes, commit only the chosen `<id>.mid.glb` (or `high`) + `rocketbox-anims-<skeleton>.glb` + `LICENSE-ROCKETBOX.md` + `CREDITS.md` (+ `LICENSE-rocketbox-threejs-MIT.txt` if the vendored loader ships) with the MIT notice, or keep the self-ignored cache local and document the fetch URL + SHA-256 from `index.json`.

**Evidence tags:** sizes, URLs, timings, counts, material names, hashes — measured in this session. Look judgements ("dated game/NPC", "gaunt", "reads as a person") — reviewer observation from the rendered JPEGs, **not** a pass/fail decision.

---

## 7. v2 look-dev iteration (25 Dec 2026, second subagent) — still, 2.5 s clip, compare strip

**Status: v2 look-dev delivered; still NOT a pass — owner judges.** Same test folder (`character-looktest/`); v1 scene/outputs left untouched. All work in new `scene-v2.js`, `scene-v2.html`, `render-v2.cjs`; nothing outside `character-looktest/` and this file was touched.

### 7.1 What changed (v1 → v2)

- **Cast:** switched the test avatar `Male_Adult_03` → **`Male_Adult_02`** (dark-haired man, cream v-neck sweater, fuller/younger face) after a 5-avatar head-crop probe under the v1 lights (`out/cast-probe-v2.png`: 02, 07, 14, 18, 03). 02 read visibly less gaunt / less "NPC"; `Male_Adult_07` (jacket + rust shirt) is the second choice. `mid` LOD kept; `high` was **not** tried (no single-file URL under 50 MB; `high.zip` is 331 MB — skipped per time/size box).
- **Lighting:** removed the 2.9-intensity blue rim DirectionalLight and the 10-intensity orange SpotLight. New rig: soft warm key SpotLight at the lampshade (`0xffd2ac`, 1.85, angle 1.12, penumbra 1.0, single 2048 shadow, radius 8), gentle cool fill from camera-left (`0xa9bdd8`, 0.44), low cool window edge (`0x9dbbdf`, 0.50), hemisphere 0.40, small warm lamp spill onto the table, tiny front beauty light. Head/body material roughness pinned to 1.0 / metalness 0 → the blotchy blue sheen on forehead/temple is **gone** in the v2 frames.
- **Look / post:** real WebGL post chain via `EffectComposer` — RenderPass → UnrealBloomPass (0.24 strength, 0.55 radius, 0.92 threshold: lamp shade, bulb, LED strip, window lights) → OutputPass (ACESFilmic, exposure 0.90) → custom grade ShaderPass (contrast 1.05, cool lifted shadows / warm highlights, saturation 0.965, vignette 0.66, luminance-weighted grain 0.040 with per-frame seed). CSS overlays removed.
- **Eye highlights:** two soft catchlights on a 2D overlay canvas at the projected positions of rig bones `Bip01_LEye` / `Bip01_REye` (fade out with blink). (First pass matched `*EyeBlink*` bones too → 6 dots; fixed to the exact eye bones.)
- **Set:** plaster wall + subway-tile backsplash + wood rail; night window rebuilt as a painted gradient / rooftops / bokeh / rain-streak canvas texture with mullions, sill, rod and two folded curtain panels; shelf with two jars, a potted herb and a framed abstract print; upper cabinet with warm under-cabinet LED strip; **lamp moved to `(0.375, 0.76, 0.30)`** so shade, stem and base are in frame at the right edge (it is the key source); **bill** moved/rescaled (`x=-0.15, z=0.505`, 0.262×0.353 m) with a second sheet underneath, larger type, red "AMOUNT DUE" + "+18%" + "YOUR BILL IS UP 18% FROM LAST DECEMBER" lines, red footer, fold crease — sheet fully in frame, only its right end sits under his hands; mug recentred on a woven runner with a stoneware glaze; chair back widened; table wood now has plank seams.
- **Camera:** base `(0.31, 1.32, 2.98)` → lookAt `(-0.005, 1.0, 0.10)`, fov 28.5 (slightly wider than v1 so lamp, shelf and window can enter frame).

### 7.2 New outputs (all under `character-looktest/out/`)

| File | What it is |
|---|---|
| `rocketbox-beatA-v2.jpg` | **main v2 still** (1080×1920, identical copy of `rocketbox-beatA-v2-neutral.jpg`; neutral, t=4.0 s, push 0) |
| `rocketbox-beatA-v2-neutral.jpg` / `-surprised.jpg` / `-sad.jpg` | v2 expression stills at push 0 / 0.35 / 0.6 |
| `rocketbox-beatA-v2.mp4` | **2.50 s, 30 fps, 75 frames, 1080×1920, H.264 yuv420p tv/bt709, 11.1 MB** (libx264 preset slow, crf 17). Frame-pure: idle clip `t = 4.0 + f/30`; blink f6–f11 (closed f8–9); surprised ramps f14–21; quick blink f24–27; crossfade surprised→sad f32–41; sad holds to f74; continuous smoothstep camera push-in / slight reframe across all 75 frames (z 2.98→2.77, x 0.31→0.282, lookAt shifts slightly left/up) |
| `rocketbox-beatA-v1-v2.jpg` | before/after compare strip (v1 neutral left, v2 neutral right; 2 × 600 px tiles, captions) |
| `cast-probe-v2.png` | 5-avatar head/upper-body probe (02, 07, 14, 18, 03) under v1 light |
| `looktest-state-v2.json` | mats, mat details, bone names, eye bones, still hashes, 75-frame timeline, per-frame ms, console log |
| `_v2frames/` | the 75 source JPEG frames (q95) used to encode the mp4 |

**Measured (this harness: headless Chrome, integrated AMD Radeon via ANGLE — not RTX 3060, not Remotion):** load 1.2–1.4 s; still render + 1080×1920 JPEG screenshot 53–69 ms; video frame render + JPEG screenshot min 47 / avg 54.7 / max 72 ms (75 frames incl. bloom + grade); ffmpeg encode a few seconds. Determinism: still neutral hash `c87f0d14` × 3 identical (re-render, other render, seek away to 17.3 s and back); timeline frame 24 hash `106f3aab` × 3 identical. (`tris`/`calls` in the v2 state read `1` because they are sampled after the composer pass — not meaningful; use v1's 9,294 tris / 30 draw calls + post passes as the load estimate, not re-measured.)

### 7.3 Reviewer read of v2 (observation only — **not** a pass)

- **Improved:** no longer gaunt / "old game NPC" at first glance — 02's fuller face + soft key + cool fill reads as a tired young homeowner in a sweater; the harsh orange lit side and the blotchy blue forehead/temple patches are gone; the frame now has a legible light story (cool night window left, warm lamp right) and lived-in depth (tiles, curtains, shelf, framed print, LED strip, runner); the lamp is in frame; eye catchlights are visible at 1080 px; bill headline, amount and red lines are legible; the compare strip makes the gap obvious; surprised (open mouth, raised brows) and sad (pinched brows, down-turned mouth) both read clearly, and the blink closes the eyes cleanly (f8).
- **Still weak:** it is still a stylised mid-2010s mesh — smooth, slightly waxy skin shading and a slightly doll-like face at 1080 px; eyes a bit wide/staring in neutral; hair is a dark helmet-like cap; hands are still large with simple fingers (but no longer dark/blue and now better lit); the sweater is still near-blown on the lamp-side shoulder; the bill's right end ("ILL" and the +18 % tag) is covered by his hands; the bottom ~250 px foreground is nearly black; plant leaves and curtain read as procedural shapes up close; grain at crf17 costs bitrate (~35 Mbps); the mp4 tags show primaries/trc "unknown" (the bundled ffmpeg lacks `setparams`; matrix/range are bt709/tv); no DOF or motion blur; this is a look-dev idle pose + ARKit blends, not a directed performance.
- **Closer to a 2026 supporting silent shot?** **Closer in lighting, framing and set — not yet there in character fidelity.** At ~480 px phone width it now plausibly reads as "real person at a kitchen table at night" rather than "old game NPC"; at 1080 px the face still reads CG. Honest read: lighting/set/post improved more than the mesh can; `high` LOD would sharpen textures but not change the face style/topology.

### 7.4 Recommendation (owner decides)

1. **If the owner accepts "slightly stylised CG-but-naturalistic" at phone scale → proceed Rocketbox:** adopt the v2 lighting/post recipe, optionally test `high` LOD for `Male_Adult_02` (needs the 331 MB high.zip or a single-GLB fetch — above the quick <50 MB box, not done here), keep `Male_Adult_07` as alternate cast, then port to Remotion and measure RTX per-frame time with the full post chain.
2. **If the v2 face still reads "old game NPC" at 1080 px → try Mixamo Remy (Phase M)** before dropping the character route (owner Adobe ID; needs an owner-approved conversion route, e.g. fbx2gltf / conversion-only Blender; not attempted here).
3. **If neither reads at 2026 Zack phone scale within the time-box → implied-human fallback** (no character: back-of-head / over-the-shoulder silhouette, hands on the bill, lamp/window/table inserts) — the v2 set, lighting, grade and bill/mug/prop work are reusable as-is for that fallback.

**Reproduce:** `cd character-looktest && node render-v2.cjs all Male_Adult_02` (~1 min: stills + 75-frame capture + encode + compare); `node render-v2.cjs quick` = stills only (~15 s); `node serve.cjs` then open `/scene-v2.html?avatar=Male_Adult_02&lod=mid`. Frame-pure capture via chrome + playwright-core (`--use-angle=d3d11`), encode via bundled `node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe` (libx264 present).

---

## 8. Beat C landing/night pull-back (25 Dec 2026, third subagent) — 3.0 s clip + stills, NOT a pass

**Status:** Beat C look-dev delivered — night landing shot, 1080×1920, 30 fps, 90 frames = 3.00 s, H.264 yuv420p, 4.72 MB. **Owner verdict still pending.** Work stayed in `character-looktest/` (new `scene-v3.html`, `scene-v3.js`, `scene-v3-exterior.js`, `render-v3.cjs`, new `out/*` v3 files; v1/v2 untouched) plus this §8; no other docs touched.

### 8.1 What was built

- **Interior layer (reuses v2):** the v2 kitchen scene/rig/lighting/post (`Male_Adult_02`, `sit_table_idle`, soft lamp key + cool fill, ACES + bloom + grade/grain, catchlights) is rendered live and composited as the window content. f0–f8 is a medium/close on the bill + cold mug + warm lamp + seated man (push 0.58), with a subtle sad blend 0→0.50, eyes down toward the bill (`AK_11/12_EyeLookDown*` 0.55), blink f13–19. No new character performance; same idle + blends.
- **Continuous pull-back / crane-out (f8–f72):** the live interior is drawn inside a tall 264×469 px window opening on a procedural night house facade. Layer scales shrink from S=4.09 at f8 (window opening = full 9:16 frame) to S=1 at f72 with smoothstep easing and parallax: sky/data centre ×0.32, mid houses/trees ×0.62, house/ground/street ×1.0, pole/wires ×1.12, foreground weeds ×1.28. The interior camera also eases back (push 0.58→0).
- **Character exit:** live interior holds through f33 (1.10 s), then swaps at f34 (1.13 s) to a procedural empty warm kitchen window (curtains, lamp, bill, mug — no person) under a warm glass-bloom flash peaking f32–35, so there is no ghost dissolve. Character is gone from 1.13 s onward.
- **Wide exterior (procedural 2.5D):** dark clapboard house with gable roof, chimney, attic vent, gutter/downspout, warm mullioned window + trim + sill, front door + porch light, dark side window, hedge, bare tree, wet sidewalk/curb/asphalt with broken warm/cyan reflections, streetlamp, utility pole + crossarm/transformer/wires, neighbour silhouettes, night sky/clouds/stars/rain, distant data-centre silhouette with rows of cyan LEDs and a faint per-frame pulse, low mist, film grain, vignette. f72–f89 = 0.60 s wide hold (only LED pulse + rain move). No text/HUD/logo/captions.
- **Beat A plate:** `out/rocketbox-beatA-plate-v2.mp4` is a byte copy of the existing caption-free 2.5 s `rocketbox-beatA-v2.mp4` (no captions were ever burned into v2; 11.1 MB). No new Beat A render was needed.

### 8.2 Outputs (all under `character-looktest/out/`)

| File | What it is |
|---|---|
| `rocketbox-beatC-night-v1.mp4` | **3.00 s, 90 frames, 30 fps, 1080×1920, H.264 yuv420p tv/bt709, 4,722,099 B (4.72 MB), 12.6 Mbps** (libx264 slow, crf 17; primaries/trc tagged unknown like v2) |
| `rocketbox-beatC-night.jpg` | key close still (f0 look: sad 0.45, eyes down, push 0.50), 459 KB |
| `rocketbox-beatC-night-wide.jpg` | key wide-hold still (f89), 315 KB |
| `rocketbox-beatC-night-strip.jpg` | 6-up review strip f0/f20/f33/f34/f52/f89 (extra review aid, not requested) |
| `rocketbox-beatA-plate-v2.mp4` | 2.50 s caption-free Beat A v2 plate (copy), 11.1 MB |
| `looktest-state-v3.json` | state, 90-frame timeline, per-frame ms, determinism hashes, logs |
| `_v3frames/` | the 90 source JPEG frames (q95) used to encode the mp4 |

New code: `scene-v3.html`, `scene-v3.js`, `scene-v3-exterior.js`, `render-v3.cjs`. **Run:** `cd character-looktest && node render-v3.cjs all Male_Adult_02` (~40–70 s total on integrated AMD Radeon via ANGLE — not RTX 3060, not Remotion); `node render-v3.cjs quick` = stills only.

### 8.3 Measured

- Load 1.4 s; still screenshot 0.09–1.5 s (first still includes texture/warm-up); 90-frame capture avg **77.5 ms/frame**, min 46, max 395 ms; encode a few seconds. Total well under 1 min. Exterior is canvas 2D on CPU (`willReadFrequently`); no new assets or npm installs.
- Determinism: close still raw hash `a5d8c82` × 3 identical (re-render, other render, seek away/back); f30 raw hash identical × 3; f89 structural 36×64 hash identical × 3. **Caveat:** the raw 135×240 hash of wide f89 occasionally differs across repeats (3 raw variants observed; ~1,039 of 2,073,600 px differ, max 49/255, mean 6.6, only on sharp 2D-vector AA edges such as roof ridge/wires), while the 36×64 hash is stable. Animation inputs are frame-pure (fixed f-seeded RNG, no wall clock); bit-exact raw pixels are not guaranteed for the 2D-canvas layer on this Chrome/ANGLE setup.

### 8.4 Remaining weaknesses

- **2.5D, not a true 3D dolly:** the pull-back is a scaled/parallax diorama. At the f33→f34 swap the empty room's bill/mug/curtain layout differs from the live v2 room (hidden by the bloom flash, visible if frame-stepped). Window frame/mullions appear over the character from ~f20 once outside the aperture.
- Character is visible only ~1.1 s (shorter than the 1.5–2.0 s allowance); no new directed performance, and the face is still the v2 stylised mid-2010s mesh.
- Exterior is stylised illustrated procedural 2.5D: clean vector shapes, drawn clapboard/roof, rounded hedge blobs, data centre reads a bit toy-like/bright cyan, plain mailbox silhouette, simple rain lines; no DOF/motion blur; halo/ground reflections are subtle; the wide hold has no camera drift (only LED pulse/rain).
- mp4 primaries/trc tags unknown (bundled ffmpeg lacks setparams), same as v2. Not ported to Remotion; no RTX timing; no audio/captions/final landing hold (added later per plan).

### 8.5 Integration note

- **Beat C usable at landing stage 17** as the 3.0 s night pull-back plate (37.5–44.9 s target window); caption-free and ends on the wide exterior; trim/extend the final hold or freeze in the edit as needed.
- **Beat A v2 usable at stage 2:** `out/rocketbox-beatA-plate-v2.mp4` (2.5 s caption-free copy) + `out/rocketbox-beatA-v2.jpg`.
- **Beat B optional — not done** (no analyst/Business_Male shot attempted).
- **Owner verdict still pending** for v2 and Beat C; no pass claimed.
