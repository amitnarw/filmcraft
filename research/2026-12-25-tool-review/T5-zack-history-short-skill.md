# T5 — Tool review: local skill package `zack-history-short.skill`

**Reviewer:** T5 (tool-review subagent)  
**Date checked:** 25 Dec 2026  
**Film 003 context:** hand-coded 1080×1920 / 30 fps clone of the current 2026 Zack D. Films Short format, Remotion + Three.js; local VoxCPM2 voice only; no AI image/video generation; no paid APIs / cloud TTS; Windows, 16 GB RAM, RTX 3060 6 GB, Node 22, Python 3.11, bundled ffmpeg; Blender not confirmed installed.  
**Source package:** `C:\Users\Narwal\Downloads\zack-history-short.skill` — 20,694,173 bytes, **129 zip entries**, modified 25 Dec 2026 10:40, internal entry timestamps 2026-12-19 14:34–14:41.  
**Method:** safe inspection only. Zip listed and extracted with Python `zipfile` to `C:\Users\Narwal\AppData\Local\Temp\opencode\t5-skill\`; **0 path-traversal entries, 0 symlinks, no zip comment**. Every file was read as text/image; nothing from the package was executed, installed, imported or network-called. Only static checks run: `node --check` on the four `code3d/*.mjs` (all exit 0 on Node v22.23.2) and header parsing of `example4/final_mona_540p.mp4`. I did **not** run `setup.py`, `bake.py`, any Blender script, any mix/assemble script, or the example MP4.

---

## Verdict

> **PARTIALLY USEFUL — borrow patterns and reusable pieces (procedural textures, in-browser post/grade shader, numpy audio-scoring toolkit, deterministic frame harness ideas); do not adopt the skill's pipeline, voice stack, cloud render stack, Blender engine, caption style, or its "Zack style" editorial rules.**

**Confidence:** **High** for contents, structure, provenance/safety scan and the mismatch between `SKILL.md` creative rules and our fresh measured spec. **Medium** for visual-quality judgement of the Three.js engine (contact sheet + one 540p MP4 metadata only; not rendered). **Low / unverified** for GPU headless-Chrome performance on the RTX 3060 / 16 GB machine and for Windows end-to-end reliability of `code3d` (not run).

**One-line:** A recent (19 Dec 2026), ~130-file, two-engine "Zack-style 3D story short" agent skill: a default **Three.js + headless Chrome code engine** (`code3d/`, MakeHuman characters, procedural sets, custom post, 13 long takes, no captions) plus an **older Blender 5.x + MPFB2 + Cycles engine** (`scripts/`, `example2/`, `example3/`, CMU mocap BVH, Poly Haven assets, Modal cloud GPU). Its visual engine is real and competently written; its "Zack format" rules are the old folk model (long takes, slow narrator, short sentences, no captions, −14 LUFS) and conflict almost line-for-line with our 2026 measured spec. The one engine piece that touches an automated human-character/animation stack (MakeHuman CC0 data, CMU BVH) is optional and mostly irrelevant because Film 003 is the no-character technical-explainer variant.

---

## 1. What is inside (file map, 129 entries, 34.34 MB uncompressed)

| Area | Files | Size | What it is |
|---|---:|---:|---|
| `SKILL.md` | 1 | 18 KB, 177 lines | Agent-facing instructions: 3 questions → idea/script → voice (ElevenLabs / upload) → code3d build → Blender fallback → sound → deliver. |
| `code3d/` | 10 | 43 KB (~390 lines) | **Default engine, pure JS/Python, no Blender.** `setup.py` (39 L), `bake.py` (164 L), `char.js` (73 L), `tex.js` (16 dense L), `shoot.mjs` (12), `render.mjs` (10), `stills.mjs` (5), `animatic.mjs` (5), `assemble.py` (18), `words.py` (50). |
| `example4/` | 7 | 4.35 MB | **Mona Lisa** reference (true crime, 36.6 s): `scene_mona.js` (39 KB / 226 dense lines, 13 shots), `cast_mona.py`, `mix_mona.py` (69 L), `vo_mona.mp3` (580 KB), `words_mona.json` (98 words), `assets/monalisa.jpg` (PD painting), `contact_sheet.jpg` (242 KB), **`final_mona_540p.mp4`** (540×960, 36.6 s, 3.75 MB — verified container metadata; not played). |
| `example/` | 21 | 2.2 MB | Blender-era 1582 short (10 days lost, 32 s): `vo.txt`, `words.json`, `shots.json`, 20 JPGs (`c00–c06` cast/set views, `f0020–f0960` frames). No MP4 (removed to fit size). |
| `example2/` | 8 | 1.5 MB | Blender-era "Man Who Cracked One Hand" (61 s): `chars_knuckle.py` 34 KB, `set_knuckle.py` 31 KB, `shots_knuckle.py` 33 KB, `make_props.py`, `mix_knuckle.py`, `words.json`, `shots.json`. |
| `example3/` | 8 | 1.5 MB | Blender-era "Olympic Nap" (1904 marathon): same trio (~33 KB each) + `make_sfx2.py`, `mix_marathon.py`. |
| `reference/blender_engine.md` | 1 | 23 KB, 297 lines | Documentation for the **old Blender engine** (cloud workspace flow, MPFB2, CMU mocap, physics gate, Modal GPU option). |
| `scripts/` | 32 | 320 KB | Old Blender engine + portable helpers. Big: `set1582.py` 40 KB/595 L, `chars1582.py` 35 KB/502 L, `shots1582.py` 35 KB/571 L, `costume.py` 26 KB/409 L, `mocap.py` 16 KB/293 L, `physics.py` 9.8 KB/190 L, `check_setup.py` 7.9 KB, `hair.py` 5.9 KB, `tts_gemini.py` 5.9 KB, `captions.py` 4.2 KB, `make_sfx.py` 1.9 KB, `mix.py` 3.0 KB, `words.py` 1.0 KB, plus `fetch_polyhaven.py`, `cloud_setup.sh`, `modal_render.py`, `render_cloud.py`, `keep_render.sh`, `pack.py`, `finalize.py`, `post.py`, `new_project.py`, `big_iris.py`, `doc_pose.py`, `physics_check.py`, etc. |
| `template/mocap/` | 16 | **20.66 MB (60% of zip)** | CMU BVH clips: walk, brisk/slow/sad/excited walk, jog, run, sit_stand, wave_point, yawn_stretch (7.16 MB), crying, sad, get_up_floor/back, angry_gestures, jump_forward. Useless to Three.js code3d; Blender-only. |
| `template/sfx/` | 14 | 3.3 MB | 5 Wikimedia PD recordings (bell, rooster, clock, fire, crowd) + 9 `kit/` accents (whooshes, booms, riser, faller, bass rumble, foley paper, page turn) + `SOURCES.txt`. |
| `template/tex/` | 6 | 2.3 MB | 3 MakeHuman eye textures, 3 calendar PNGs (1582-specific). |

By extension (uncompressed): `.bvh` 20.66 MB (16) · `.mp4` 3.75 MB (1) · `.jpg` 3.16 MB (22) · `.png` 2.31 MB (6) · `.ogg/.oga` 3.29 MB (14) · `.py` 463 KB (49) · `.js` 56 KB (3) · `.md` 41 KB (2) · `.json` 17 KB (7) · `.mjs` 4.8 KB (4) · `.sh` 2.8 KB (2).

**No LICENSE file, no README, no author/repo metadata, no tests, no CI, no package manifest beyond what `setup.py` writes.**

---

## 2. How it actually works — two engines in one package

### 2.1 Default engine: `code3d/` (Three.js + headless Chrome, no Blender)

1. `setup.py <project>` — checks `node/npm/git/ffmpeg/ffprobe`; `pip install numpy pillow opencv-python-headless`; `npm i three@0.187 puppeteer-core@24`; `git clone --depth 1` MakeHuman repo (CC0 data: body OBJ, targets, rig, weights) and `npm pack makehuman-data` (clothes/hair/skins in three.js JSON format) into `vendor/`; finds local Chrome/Edge or `npx -y @puppeteer/browsers install chrome-headless-shell`; copies `char.js`, `tex.js`, the `.mjs` runners and writes a tiny import-map `scene.html` + `zack.json`.
2. `bake.py cast_<name>.py` — an offline MakeHuman→three.js character baker (numpy only): applies macro/face targets to `base.obj`, applies proxy clothes/hair/eyes/eyebrows/shoes using ref weights, computes skin weights (top-4), expression-unit morphs (MakeHuman expression targets), optional "smock" (long coat) grown from helper tights/skirt; packs one `.json` + `.bin` (positions, normals, uv, indices, skinIndex/Weight, morph deltas) plus copied textures. `exec(open(sys.argv[1]).read())` runs the cast file.
3. `char.js` — `loadChar()` builds `SkinnedMesh`es from the packed buffers; custom material patches: grazing-angle specular fade and wrapped diffuse for skin (`edge()`, `skinify()`), two-tone recolourable clothes (shirt above belt / trousers below), tinted hair/brows with alpha-to-coverage. Class `Char`: bone reset, face morphs, gaze, world-space bone rotations, **2-bone IK** `limb()` for arms/legs, `arm()` with **62% forearm pronation**, `fist()` per-finger 3-joint curl + thumb, `hip()`, `attach()` for hats/props.
4. `tex.js` — seeded PRNG + canvas-texture generators for 1024² PBR-ish maps: `wood`, `parquet`, `plaster`, `wallpaper`, `stone`, `weave`, `gown`, `landscape` (paintings), `paris` (skyline backdrop), `calendar`; `cv(w,h,drawFn,rep,srgb)` generic wrapper, `noise`, `blotch`.
5. `scene.js` = user-written per film, starting from `example4/scene_mona.js` (sets, characters, cloth PBD, post stack, animation helpers, `SHOT[i](t)`, `window.frame(t)`).
6. `shoot.mjs` — local static HTTP server + `puppeteer-core` launcher; `GPU=1` → `--use-angle=default --ignore-gpu-blocklist`, else SwiftShader; `grab()` reads canvas JPEG data-URL. `stills.mjs` (full-size stills at chosen times), `animatic.mjs` (270×480 every step), `render.mjs` (per-shot MP4: calls `frame(t)` per frame in-page, canvas→JPEG→stdin pipe to ffmpeg libx264 CRF 16, **resumable per shot**).
7. `assemble.py` — ffmpeg concat of shot segments, mux `voice/mix.wav`, libx264 CRF 21, AAC 256k, then **flicker QA**: decodes final MP4, flags frame-mean jumps >6/255 with timestamps; writes a 1.2 s tile contact sheet.
8. `words.py` — for uploaded voice: tries `pip install faster-whisper soundfile` + Whisper `base.en` word timestamps; fallback silence detection (`silencedetect=-35dB:0.18`) + DP phrase-to-span alignment.
9. `mix_mona.py` — numpy audio: synthesises a piano-arp + pad score in code (D minor → F major ending), FFmpeg-loaded SFX placed with `put()` (fade, pan), FFT low/high-pass, convolution reverb (synthetic decaying-noise IR), voice gain, **ducking** via smoothed |voice| envelope (−55% bed ×1.3), soft fade, ffmpeg `loudnorm I=-14 TP=-1.5 LRA=11`.

`example4/scene_mona.js` in detail (226 lines, 39 KB): helpers `std/add/box(RoundedBox)/cyl/plane/lathe/spot/pt/frameOf/chair/lamp/trunk/shell/skirting`; 5 sets (bedroom, gallery, empty wall, office, cell) each 15–45 objects with wallpaper/parquet/plaster/stone, window backdrop, curtains, books, paintings; 5 cast types baked (`hero`, `cop1`, `cop2`, `dealer`) + extra clothes variants; **PBD cloth solver** (30×52 grid, 240 Hz sub-steps, 14 iterations, stretch/shear/bend, damping .985, walk-inertia forcing, board + arm-capsule collisions, staged pin release, deterministic `cloth.to(T)` replay from shot start); **post**: `EffectComposer` + `GTAOPass` (AO) → custom half-res depth + `ShaderPass` doing CoC DOF (34-tap golden-angle disc), 14-tap bloom, exposure, warm/cool mix, ACES fit, gamma, saturation/contrast curve, vignette, hash grain, fade; animation helpers `sm`, `n1`, `lerp/L3`, `blink`, `on/stand/sit/walk/head/face/gaze/view/drift/set`; expression presets; 13 `SHOT` functions and `CUT=[0,5.32,…,36.6]`; `window.frame(t)` resets state, dispatches to shot, renders depth pass (shadow autoUpdate once) then composer; `frame(0); window.ready=1`.

### 2.2 Old engine: Blender 5.x + MPFB2 + Cycles (explicitly "optional / only if the user asks")

Documented in `reference/blender_engine.md`; code in `scripts/` and `example2/example3/example/`. Flow: `cloud_setup.sh` (bash; Linux Blender tarball from download.blender.org, MPFB extension via Blender online-mode, MakeHuman CC0 asset packs, pip) → `chars_*.py` (MPFB2 humans, ARKit-style expression keys, age slider) → `set_*.py` (rooms in bpy, Poly Haven glTF props via `fetch_polyhaven.py`, PIL-drawn props) → `shots_*.py` (per-frame `act()`, multi-key camera `path()`, lights, **CMU BVH mocap retarget `mocap.py`** with foot-plant IK, **triangle-vs-triangle contact solvers `physics.py`** + mandatory `physics_check.py` gate) → `preview_cycles.py` → `keep_render.sh` + `render_cloud.py` (Cycles CPU 432×768 12 spp, resumable, restart loop because "Claude's cloud workspace restarts kill jobs") or **`modal_render.py` on up to 10 × Modal L40S GPUs** → `pack.py` → `finalize.py` (ffmpeg lanczos to 1080×1920 + unsharp + soft blend + glow screen + curves + vignette + noise, optional `--captions` via `captions.py`) → `mix.py`.

Portable helpers living in `scripts/`: `mix.py` (ffmpeg `amix` + `sidechaincompress` + loudnorm, hard-coded 32.4 s EV table), `make_sfx.py` (numpy synth: knuckle pops, 120-clapper applause), `captions.py` (ASS generator + ffmpeg `subtitles`), `finalize.py`, `post.py` (PIL soft/glow/vignette/grain still look), `words.py`, `common.py`, `grid.py`, `sheet.py`, `check_setup.py`, `fetch_polyhaven.py`, `new_project.py`.

---

## 3. What is genuinely reusable vs what depends on paid/cloud/AI/Blender

| Module | Dependency class | Notes |
|---|---|---|
| `code3d/{char.js,tex.js,bake.py,setup.py,*.mjs,assemble.py,words.py}` | **Free / local** (three.js MIT, puppeteer-core Apache-2.0, MakeHuman CC0 data, Chrome/Edge, ffmpeg) | `setup.py` auto-installs pip/npm/git-clones; `words.py` auto-`pip install faster-whisper` at runtime. Engine itself is local. |
| `example4/{scene_mona.js,mix_mona.py,cast_mona.py}` | Free / local (numpy, ffmpeg; `monalisa.jpg` public domain) | Reference implementation. |
| `template/mocap/*.bvh` | CMU mocap, "free for any use" (claimed; not independently verified) | **Blender-only** consumption via `mocap.py` (bpy/mathutils). |
| `template/sfx/` | Wikimedia Commons PD + Wyzowl SFX Kit CC0 (per `SOURCES.txt`) | Portable OGG files; content is generic story foley (rooster, bell, crowd, fire, boom, riser, whoosh). |
| `scripts/{chars1582,set1582,shots1582,costume,hair,doc_pose,physics,physics_check,mocap,big_iris,preview_cycles,render_cloud,render_frames_gpu,pack,check_setup,new_project,make_calendar}.py` | **Blender 5.x + MPFB2** (`bpy`, `mathutils`, BVHTree, Cycles) | Blender not confirmed on this PC; scripts are Linux-cloud-first. |
| `scripts/cloud_setup.sh`, `keep_render.sh`, `modal_render.py` | **Cloud / bash / Modal paid GPU** | `modal_render.py` uses `gpu="L40S"`, `max_containers=10` on Modal (README: "~$6 per 30 s"); `cloud_setup.sh` downloads Linux Blender 5.3.1 + MPFB + packs. |
| `scripts/tts_gemini.py` | **Cloud AI TTS (Google Gemini), API key** | Reads `GEMINI_API_KEY` from env or `HKCU\Environment` registry; calls `generativelanguage.googleapis.com`. **Violates VoxCPM2-only rule.** |
| `scripts/fetch_polyhaven.py` | Network download, CC0 assets | 1k glTF + JPG from polyhaven.com. Fine licence-wise; not needed for Film 003 sets. |
| `SKILL.md` voice flow | **ElevenLabs** (paid cloud AI TTS, `eleven_v4`), or user upload | Violates our rule as written; case C (own voice file) is the only compatible path. |
| `scripts/{mix,make_sfx,captions,finalize,post,words,common,grid,sheet}.py`, `example*/make_sfx2.py`, `example*/make_props.py` | Free / local (numpy, soundfile, PIL, ffmpeg) | Portable Python; `make_props.py` hard-codes Linux DejaVu font path (falls back to default font). |
| `example2/`, `example3/`, `example/` | Blender-era | Historical evidence only. |

---

## 4. Evidence and quality

**Claims in `SKILL.md`:** the default code3d engine delivers "real-looking MakeHuman people with faces, hair, clothes and expressions, built sets, a moving camera with depth of field, natural hands, cloth physics, music, SFX and narration"; render ≈2.5 s/frame on 2 cloud CPU cores (~40–70 min for 30–36 s), "few minutes" with `GPU=1`; ends "No AI video, no Blender (old engine only if asked)".

**What I actually saw:**
- `example4/contact_sheet.jpg` (33 tiles, 3 rows): consistent, readable, well-lit stylised 3D tableaux — bedroom with Mona Lisa frame, gallery with guards, empty wall line-up, office deal, cell, night shots. Characters are clearly MakeHuman-derived and read as **stylised/cartoon-realistic (PS3-era / low-poly-ish), not photoreal**: flat/soft faces, simple hair, limited skin shading, plain cloth folds, background figures stiff. Sets are dense and material-rich for hand-coded primitives (parquet, wallpaper, paintings, trunk, lamp, cluster of cops).
- `example/frames/c03.jpg`: Blender-era town square frame strip — similar stylised level, heavier lighting; confirms Blender examples are not superior in style, just different.
- `example4/final_mona_540p.mp4`: 540×960, 36.6 s, 3.75 MB (metadata only).
- `words_mona.json`: 98 words, starts at 0.000 s, last word ends 34.842 s → ~1.76 s tail.
- Code volume: code3d ≈ 390 lines / 43 KB; the reference scene is one 226-line file of very dense one-liners. This is a **compact demonstration engine**, not a hardened framework; there are no tests, no error recovery beyond resumable shots, and formatting is minified-style (hard to maintain/patch).

**Quality gaps against our fresh research spec (important):**

| `SKILL.md` / engine says | 2026 measured target (05/07) | Gap |
|---|---|---|
| "10–13 long moving takes for 30–40 s"; "6–9 long takes per 30–60 s; cut only when place/time changes" (13 shots / 36.6 s in example4) | **31.9 composition changes/min**; 95.8% fast continuous reframes, 1.3% hard cuts; 25 changes in 44.9 s | Skill is the **old long-take/hard-cut model** (~21 takes/min incl. cuts). Code has no snap-reframe helper, no motion-blur/sub-frame accumulation, no impact-frame device. |
| "Short sentences", one CAPS word, "..." pauses, 2.7 wps, 30 s ≈ 80 words | 2026 sentences mean 16.7 words; pace 2.84 wps (delivered 3.02–3.05); 134 tokens/44.9 s | Editorial rules are folk-model and partially reversed. |
| Narrator: ElevenLabs "deep calm documentary narrator" (`eleven_v4`, stability 35–40%) | 154 Hz median, 15.6 st range, 14.2 dB dynamics, expressive mid-pitch; VoxCPM2 local only | Voice path is disallowed; its calm-narrator aesthetic is also off-target. |
| "No captions unless asked"; `captions.py` = Arial Black 3-word uppercase, active word yellow/1.12×, pop-in | Captions from frame 0–0.1 s, 66.7 chunks/min, 2-word median, 99.8% direct swaps, white 2.2–2.5% H fill, near-black outline, static across reframes, no highlight/pop | **Absent in code3d; wrong style in old engine.** Must build our own caption layer from the spec. |
| Loudness −14 LUFS, bed = music ×0.29 + SFX ×0.42, duck 55%, HP 70 Hz, voice 6–9 dB above; boom/whoosh/riser on cuts, bell/rooster/crowd | Delivered −10.84 LUFS, pause floor −30.8 dBFS = 15.8 dB below speech, continuous low/mid pad from 0.00 s at −16±3 dB rel speech, LRA 6–8, TP ≤ −1, no confirmed pause SFX, no high-frequency whoosh, last 150 ms ≤ −50 dBFS | Architecture reusable, numbers and SFX grammar need retargeting. |
| "End on emotion, not a fact", one person, 12–20 props/room | Film 003 is no-character technical explainer (outside-modal variant); 25–28 objects/rich sets | Content formula not applicable; prop density close enough as a floor. |
| Post: GTAO + DOF + bloom + ACES + grade + vignette + grain (no motion blur, no sub-frames) | 1080p post/lens **[unverified]**; motion blur visible in reframes; budget ≤ ~2 s/frame, ≤5.5 GB VRAM, 4 sub-frames only on snap windows | Skill's post is a reasonable *unverified house starting point*, not evidence; its lighting uses many 1024–2048 shadowed spotlights per set (example4: 2–3 shadowed spots + point fills per room), heavier than our 1–2 shadow-light budget. |

**Bottom line on quality:** the engine plausibly produces "good stylised hand-coded 3D story short" tableaux at 540p; it does not claim photoreal, and its outputs sit below the polished 2026 Zack look on faces, hair, lighting and cloth. For Film 003's mostly hard-surface/technical world (bill, desk, meter, data hall, pylons, map, night kitchen), the procedural-primitive + canvas-texture + custom-shader approach is a better fit than its character scenes, and the human-character weakness matters less.

---

## 5. Licences, provenance, security scan

**Licence/attribution statements found:**
- No licence for the skill's own code or `SKILL.md` (no `LICENSE`, no copyright holder, no source URL). Treat code snippets as **unlicensed / all rights reserved by default** — safest is to re-implement patterns, not copy files verbatim into a shipped product without owner sign-off.
- `SKILL.md`: "Everything is free: three.js, MakeHuman CC0 assets, public-domain sounds…". `reference/blender_engine.md` table: MPFB2 "GPL tool, CC0 output"; MakeHuman system assets CC0 (http URL); face units CC0; CMU mocap "free for any use"; Poly Haven CC0; `template/sfx/SOURCES.txt`: 5 Wikimedia Commons PD recordings + "SFX Kit by Wyzowl, CC0 — huggingface.co/datasets/wyzowl/sfx-kit".
- `example4/assets/monalisa.jpg`: public-domain painting (Leonardo da Vinci).
- Third-party packages: three.js (MIT), puppeteer-core (Apache-2.0), Chrome/Edge, numpy/Pillow/OpenCV (BSD-family), faster-whisper (MIT), soundfile, modal client (Apache-2.0), Blender (GPL). Not bundled except small assets.

**Provenance:** anonymous; no author, repo, version, changelog or signature. Text is written as a Claude-style skill for "any agent app (Claude, Claude Code, Antigravity, Muse, Cursor…)", repeatedly references "Claude's cloud workspace"; examples are dated Dec 2026 and zip entries 19 Dec 2026, consistent with a freshly generated package. No evidence of stolen files or bundled copyrighted footage; the Mona Lisa lead image is PD. "Zack D. Films" is used as a style label only; no affiliation is claimed.

**Security scan (grep over all text files + manual read of every network/exec site):**
- **No hardcoded keys, no telemetry, no analytics, no obfuscation, no encoded blobs, no crypto/exfil code.** The only `base64` uses are canvas/JPEG data-URLs (`shoot.mjs`, `render.mjs`) and decoding Gemini audio replies (`tts_gemini.py`).
- **Network endpoints (few, all explainable):** GitHub `makehumancommunity/makehuman` clone, npm (`three@0.187`, `puppeteer-core@24`, `makehuman-data`), `npx @puppeteer/browsers`, pip (numpy/pillow/opencv, faster-whisper/soundfile), `download.blender.org` (Linux Blender 5.2.2/5.3.1), `files.makehumancommunity.org` asset zips — **note `http://` for the main MakeHuman asset pack** in `cloud_setup.sh`, `api.polyhaven.com`, `generativelanguage.googleapis.com` (Gemini TTS), `api.elevenlabs.io` (instruction only, not code), `localhost` static server in `shoot.mjs`.
- **Auto-install:** `setup.py` (pip + npm + git clone + npm pack + npx browser download), `code3d/words.py` (runtime `pip install faster-whisper soundfile` inside try/except), `cloud_setup.sh` (curl + pip `--break-system-packages` + Blender extension online install). Not malicious, but **do not run `setup.py`/`words.py` unmodified** under our rules.
- **Dynamic code:** `code3d/bake.py` line 164 `exec(open(sys.argv[1]).read())` — executes the local cast file by design. Benign in use; replaces with `import`/`runpy` if borrowed.
- **Credential access:** `scripts/tts_gemini.py` reads `GEMINI_API_KEY` from env, and if absent on Windows reads `HKCU\Environment` via `winreg`; the key is only sent as `x-goog-api-key` to Google's endpoint. No other credential/registry/file snooping found.
- **Browser/renderer hardening:** `shoot.mjs` launches Chrome with `--no-sandbox` (standard for containers, weaker isolation) and serves the project directory on localhost with `f.startsWith(ROOT)` path check and no bind-address restriction (default all interfaces). Local-only, low risk, but not a pattern to copy into shared environments.
- **Cloud upload:** `modal_render.py` uploads `modal_src/` (local dir) to Modal cloud, `gpu="L40S"`, `max_containers=10` — paid third-party compute; reject.

**Red-flag summary:** no malware-style behaviour found. The real risks are **policy/licence**, not security: unlicensed code, auto-installs/network downloads, cloud AI TTS (Gemini/ElevenLabs), paid cloud GPU (Modal), and an anonymous-source "always works" instruction style that tells the agent to install tools silently and never ask the user.

---

## 6. Windows feasibility (this PC: Win, 16 GB, RTX 3060 6 GB, Node 22, Python 3.11, bundled ffmpeg; Blender unconfirmed)

**`code3d` (plausibly Windows-capable, not run):**
- `setup.py` has a `WIN` branch, lists Chrome/Edge paths under `Program Files`, uses `sys.executable` for pip, `tar xzf` for npm tarball (Windows 10+ bsdtar OK), `/` path joins are accepted on Windows. `node --check` passes on all four `.mjs` (Node 22.23.2).
- Caveats: SKILL.md's commands are bash (`cp`, `&`, `sleep`, `tail`) — trivial PowerShell translation; `render.mjs`/`mix_mona.py` spawn bare `ffmpeg` — needs the bundled ffmpeg dir on PATH; two parallel `render.mjs` processes each drive a headless Chrome with its own WebGL context and 1080×1920 canvas — memory/VRAM behaviour on 6 GB / 16 GB is **unverified**; `GPU=1` uses ANGLE default with SwiftShader fallback; `npm i three@0.187 puppeteer-core@24` and the MakeHuman git/npm downloads were not tested; `example2/make_props.py` hard-codes a Linux DejaVu font path.
- Blockers: none structural for the engine; policy blockers (auto-install, MakeHuman data download ~large) for running `setup.py` as-is.

**Old Blender engine (not Windows-ready as shipped):** `cloud_setup.sh`/`keep_render.sh` are bash and install a **Linux** Blender tarball into `~/tools`; `modal_render.py`/`render_cloud.py` are Linux cloud paths; `finalize.py` and scripts assume a project layout on Linux; `check_setup.py` searches Windows Blender paths too but MPFB2 + MakeHuman packs + Blender 5.x would have to be installed and the scripts ported. Blender installation is unconfirmed, and Blender is outside our stated "Three.js/Remotion/Python/numpy" constraint.

**Not usable here without change:** Modal cloud GPU, Gemini TTS, ElevenLabs flow, CMU mocap→MPFB retarget, Poly Haven medieval props.

---

## 7. Usefulness for Film 003 — decision table per module

| Module | What it gives | Film 003 fit | Verdict |
|---|---|---|---|
| `SKILL.md` flow (questions, idea search, 3-voice cases, ElevenLabs, "no captions", `-14 LUFS`, long takes) | Agent workflow and house style rules | Conflicts with our spec and voice/API rules | **Reject as spec** (keep only the workspace-check idea: sanity-check node/ffmpeg/Chrome before starting) |
| `code3d/setup.py` | One-shot project bootstrap | Auto pip/npm/git/npx downloads; we already have Remotion project | **Reject as-is**; cherry-pick the manual dependency list if ever needed |
| `code3d/bake.py` + `char.js` | MakeHuman→three.js skinned characters, morph expressions, IK arms/hands/fingers | Film 003 is **no-character** (grid/data centre/bill/kitchen) → near-zero direct use; would matter only if we add a person for the modal 2026 look or future films; requires MakeHuman data and is cartoon-realistic, hand IK not mocap | **Low priority / optional**; borrow `edge()`/`skinify()` material tricks + hand-IK math only if humans are added |
| `code3d/tex.js` | Seeded canvas textures: wood, parquet, plaster, wallpaper, stone, weave, gown, landscape, paris, calendar; `cv/noise/blotch` | Directly reusable ideas for bill paper, wall plaster, wood desk, concrete/stone, fabric, wall charts, night street backdrops; needs new generators for metal rack panels, brushed metal, floor tiles (data hall), graph paper, bill print, map/ledger | **ADOPT patterns** (port & extend; small, licence-clean to re-implement) |
| `example4/scene_mona.js` — primitive/room helpers, `frameOf`, `view/drift/sm/n1/blink`, `set()`, `window.frame(t)` dispatch, per-shot reset | Composition/layout idioms and deterministic frame contract | Great structural reference for our Remotion Three.js scenes: pure `frame(t)`, reset-per-frame, per-shot state, camera `view(p,tg,fov,foc,ap,ex,warm)` with focus pull; adapt to our 25-change continuous-reframe grammar (add snap-reframe/whip functions, no hard cut reliance) | **ADOPT patterns** (do not copy 226-line minified file) |
| `scene_mona.js` post stack (GTAO + single-pass DOF/bloom/ACES/grade/vignette/grain) | In-engine post without extra passes | Useful starting point for the unverified 1080p look; our budget says single half-res post pass — this is one shader pass plus GTAO; check perf on 3060 and reduce AO samples; no motion blur | **ADOPT as starting point, benchmark** |
| `scene_mona.js` cloth PBD | Deterministic position-based cloth with collisions/inertia | Only if a shot needs a hanging sheet/tarp/curtain/tarp over racks; overkill for bill/racks | **Optional / skip for v1** |
| `code3d/{shoot,render,stills,animatic}.mjs`, `assemble.py` | Puppeteer frame capture, resumable per-shot MP4, flicker QA, contact sheet | We render in Remotion; borrow **QA ideas** (brightness-jump report adapted to allowed reframes, 1.2 s contact sheet, animatic at 270×480) | **Reject stack / adopt QA ideas** |
| `code3d/words.py` | Whisper word timestamps + silence-DP fallback | Runtime pip install (network, new model download) and we already have VoxCPM2 timing/alignment work; DP idea is sound | **Reject** (concept only) |
| `example4/mix_mona.py` | numpy score synth + ffmpeg loading + `put()` + FFT lp/hp + noise-IR reverb + envelope ducking + loudnorm | Strong template for our bed/SFX build: replace piano arpeggio with continuous low/mid pad, retarget to **−11±1 LUFS, LRA 6–8, TP ≤ −1, pause floor −16±3 dB rel speech, 0.35–0.5 s fade, last 150 ms ≤ −50 dBFS**, 2 LF turn accents at 6.9 s/37.5 s + optional soft sweep | **ADOPT architecture, rewrite content/targets** |
| `scripts/make_sfx.py`, `example3/make_sfx2.py` | numpy foley synthesis (pops, applause; coins, crunch, growl, steps, cicadas) | Good recipes for paper rustle, clicks, relay ticks, low thumps, electrical hum/buzz; ignore applause/knuckle-specific | **ADOPT patterns** |
| `template/sfx/` OGGs | PD + CC0 story SFX (booms, whooshes, riser, bell, crowd, fire, clock, rooster, paper) | Only `clock`, `fire`, `paper/page-turn` are plausible; whoosh/riser/boom vocabulary conflicts with 2026 measured sound grammar (no high-freq whoosh; 0 confirmed pause SFX; LF accents only) | **Selective, low use** (prefer synthesis; verify each use against 06 spec) |
| `scripts/mix.py` | ffmpeg `amix` + `sidechaincompress` + loudnorm graph | Alternative ffmpeg-only mix; hard-coded 32.4 s table | **Skip** (numpy route is stronger) |
| `scripts/captions.py`, `finalize.py --captions` | ASS word-by-word captions (Arial Black, yellow active word, pop-in) | **Opposite** of 2026 caption grammar (white fill, near-black outline, 2-word direct swaps, frame 0) | **Reject**; build captions in Remotion per 07 spec |
| `scripts/finalize.py` look, `post.py` | ffmpeg/PIL "real camera" soft+glow+curves+vignette+grain | Unverified vs 1080p refs; possible fallback if engine post is disabled | **Optional starting values** |
| `scripts/physics.py`, `physics_check.py` | Blender triangle-overlap contact gate + solvers | bpy/BVHTree — not runnable in Three.js; the *idea* of an automated contact/intersection gate is good | **Reject code, keep idea** |
| `scripts/physics.py`-style contact discipline, SKILL §6 rules (feet planted, hands on objects, prop attached to bone) | Animation craft checklist | Useful QA checklist if any characters/props-with-hands appear | **Adopt as checklist** |
| `scripts/{chars1582,set1582,shots1582,costume,hair,doc_pose,mocap,big_iris,preview_cycles,make_calendar}.py` | Full Blender/MPFB period pipeline (1582 boy/mom/pope, costumes, strand hair, CMU mocap, cycles previews) | History-short-specific (period costumes, crowds, medieval sets) and Blender-only. **Owner decision:** is scripted Blender (procedural meshes, CC0 MakeHuman/MPFB, no AI generation) allowed under "hand-coded 3D in Three.js/Remotion/Python/numpy"? Even if yes: Blender unconfirmed, Linux-first scripts, and not needed for power-bill sets | **Reject for Film 003; escalate Blender question to owner** |
| `scripts/{tts_gemini.py, modal_render.py, render_cloud.py, render_frames_gpu.py, cloud_setup.sh, keep_render.sh, pack.py}` | Cloud/paid/AI stack | Violates VoxCPM2-only, local-only, no-paid-API rules | **Reject** |
| `scripts/fetch_polyhaven.py`, `new_project.py` | Auto-download CC0 Poly Haven props/textures (~90 MB) + scaffold | Not needed for our hard-surface sets; auto-download | **Skip** (owner may manually fetch specific CC0 models later if desired) |
| `example2/example3/example` scripts (knuckle/marathon/shot tables) | Blender-era modern-clothes + act()/path() systems | History/Blender-specific; `act()`/`path()` ideas (per-frame procedural acting, eased multi-key camera) are conceptually relevant to continuous reframes, but code is bpy | **Reference only** |

### Which parts move us toward the 2026 Zack look (vs history-short-specific)

- **Towards the look:** procedural texture generator style (`tex.js`), dense hand-built set composition with 15–45 primitives per room, motivated warm/cool lighting with baked-ish GTAO, one-pass DOF/bloom/ACES/grade/grain shader, per-frame stateless `frame(t)` architecture with hand-designed camera moves, animation helper vocabulary (`sm`, `drift`, `view` focus pulls), numpy score+SFX layering with ducking, QA-by-contact-sheet + flicker report.
- **History-short-specific (not for power bill):** period costumes (`costume.py`), strand hair/beards (`hair.py`), CMU mocap walking/gesture clips, MPFB medieval/shop props, calendar textures, 1582 story scripts, crowd/bell/rooster/fire SFX, prison/cell/church sets, "one person + emotional ending" script formula.
- **Generic but human-centric (optional):** MakeHuman character baker and `Char` IK. Our film's cast is the bill, the meter, the rack, the pylon, the auction gauge, the law document, the map, the kitchen — none of them need a face. Per 05 finding #6, Film 003 deliberately occupies the no-character technical-explainer variant; judge it against that variant, and only reopen characters if the owner wants the modal 2026 template.

---

## 8. Safest high-value pieces to borrow (ranked)

1. **Post/grade shader + `view()`/`drift()`/`sm()`/`n1()` helpers** (`example4/scene_mona.js` lines ~144–179): port concept into our Remotion Three.js scene — GTAO + half-res depth DOF/bloom/ACES/grade/vignette/grain, camera helper with per-shot focus/exposure/warmth, smoothstep/ease utilities. Benchmark on RTX 3060; keep one post pass; drop shadowed-spot count to ≤2.
2. **`tex.js` canvas texture toolkit** (seeded `R()/reseed`, `cv`, `noise`, `blotch`, `wood`, `plaster`, `stone`, `weave`): re-implement in our scene and add power-bill-specific generators — bill paper + printed line-item text, graph/ledger paper, brushed rack metal, perforated/grating panels, LED dot panels, concrete floor, utility-grid map texture, gauge dial face. Zero network, deterministic, tiny.
3. **`mix_mona.py` + `make_sfx.py`/`make_sfx2.py` numpy audio architecture**: ffmpeg `f32le` loader, `put()` with fades/pan, FFT filters, noise-IR reverb, additive `note()` synth, envelope ducking — rebuild a continuous low/mid pad from 0.00 s, two LF accents at the two storyboarded pauses/turns, −11 LUFS/TP ≤ −1/LRA 6–8, fast fade 0.35–0.5 s, last 150 ms ≤ −50 dBFS. This is the biggest implementation shortcut for the sound gap in 06.
4. **Physics-craft checklist** (`SKILL.md` §6) + **flicker/contact-sheet QA ideas** (`assemble.py`, `stills.mjs`, `animatic.mjs`): adapt as our own automated checks (brightness jumps only at allowed reframe times; 270×480 animatic sheets; zoomed stills at the hardest stages).
5. **Optional, only if a shot needs it:** PBD cloth solver for a hanging tarp/banner; `char.js` skin/cloth shader tricks (`edge()`, `skinify()`, two-tone recolour) if humans ever enter.
6. **Documentation-style lessons:** "mistakes already made" lists (feet skating, floating hands, camera through walls, lens inside heads, time-lapse strobe at >1.2 cycles/s) are a useful pre-render QA checklist even for a human-free film (camera never inside geometry, contact points, motion continuity).

---

## 9. What to ignore

- The whole **ElevenLabs / Gemini TTS** voice layer and the "deep calm narrator" voice direction.
- **Modal / cloud render / `cloud_setup.sh` / `keep_render.sh` / `render_cloud.py`** and any auto-install bootstrap.
- The **Blender + MPFB2 + CMU mocap** engine for Film 003 (history-specific, unconfirmed install, outside stack) — unless the owner explicitly rules that scripted Blender is in scope.
- The skill's **"Zack style" editorial rules** (2.7 wps, short CAPS sentences, one-person emotional story, 6–13 long takes, cut only on place/time change), **caption tool**, and **loudness/SFX mix numbers** (−14 LUFS, bed 0.29/0.42, boom/whoosh/riser per cut). They are the pre-2026 folk model and contradict 05/06/07.
- `setup.py`, `words.py` (runtime pip install), `fetch_polyhaven.py`, `new_project.py`, `tts_gemini.py`, `bake.py`'s `exec(open(...))`.
- Do not copy code verbatim into deliverables without owner sign-off: **no licence is attached to the skill's own code**.

---

## 10. Open questions for the owner

1. **Licence:** the package carries no licence for its own code. Is borrowing *patterns/re-implementations* enough (recommended safe default), or does the owner want a clean-room rewrite note in the repo?
2. **Blender scope:** `05` fixes the stack as "hand-coded 3D in Three.js/Remotion/Python/numpy". Does scripted Blender 5.x + MPFB2 (CC0 assets, procedural mesh code, no AI generation, no paid assets) count as allowed if installed locally? T5's recommendation is **no need** for Film 003 and no install without a separate decision.
3. **Characters in Film 003:** 24/25 viewed 2026 refs contain human-like characters, while Film 003 is a deliberate no-character technical variant. If the owner later wants a human witness/homeowner in the kitchen finale, `bake.py` + `char.js` rises from "optional" to "worth a time-boxed test" — but Windows/MakeHuman data setup and the stylised look would need validating on the RTX 3060.
4. **Headless-Chrome GPU performance (unverified):** code3d's own renderer is not our Remotion renderer; if we port its post shader into Remotion we still need our own benchmark against the ≤2 s/frame budget (not tested here).
5. **Post look:** the skill's GTAO/DOF/bloom/grade/grain is a plausible 1080p house look but the 2026 references are 480×854 and post is `[unverified]`; any adoption should be labelled a house choice, not measured grammar.
6. **SFX assets:** template OGGs are labelled PD/CC0 by file header only; provenance was not independently verified online (no network calls made for this review). Prefer synthesis or owner-verified files.
7. **Why it exists / trust:** anonymous, no repo, no tests, no signature. Treat as an untrusted author's prototype: read-and-borrow, never run unmodified (the skill's own instruction to auto-install pip/npm/git/Chrome and never ask is itself contrary to our rules).

---

*End of T5 review.*
