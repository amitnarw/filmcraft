# 07 — Production log

## 2026-12-23 · Studio founded · v1 post-mortem

**v1 `moonbase-video/out/moonbase-news.mp4`** (1080×1920, 30 fps, 69.6 s, −14.08 LUFS, −1.09 dBTP, all QA checks passed technically). Rejected on quality by the owner. Diagnosis, confirmed against the 2026 AI-tell research:

| Failure | Evidence | v2 fix |
|---|---|---|
| Bad music (FreePD CC0 cue) | flat arc, placeholder feel | Scott Buckley CC-BY 4.0 score, edited on beats (Aphelion) |
| "AI slop" typography: 180 px Archivo Black hook, gold gradient word, tracked ALL-CAPS overline | tracked caps labels 25×, eyebrows 14×, gradient headline word 14 % in AI-generated pages | Playfair Display 72–110 px, sentence case, one colour; Inter 500 42 px captions; no overlines |
| Glass-bar dashboard section (3D glowing columns, stat cards, odometer, "MISSION MANIFEST") | frosted glass 22 %, glowing blobs 13 %, stat grids 12 % | 81 points of light rising in three waves over a lunar horizon; no cards, no bars |
| Accent overload (blue + gold + red everywhere) | one accent on everything = no focal point | lunar ink / warm white / one amber |
| Over-complicated narration (~165 words, 20+ numbers, em dashes, "not one outpost" construction) | humans speak ~100–140 words per 70 s; em dash is a machine fingerprint | 126 words, 7 linked lines, zero dashes, one idea per line, linter PASS |
| Snap/slam motion | reference camera glides 10 f in / 10 f out | long ease-in-out glides everywhere, creeping holds |
| Game-pack SFX | Kenney ticks/pixel impacts | synthesised sub boom, risers, wind bed, clanks |
| Flat, un-graded digital picture | no finish | Filmcraft `finish.py`: halation, glow, print curve, grade, lens, grain, 2K upscale, ProRes master |

**Fact update (22 Dec 2026, 19:46 UTC):** Ship 43 was caught by the Pad 2 tower after ~22.5 h in orbit. First full recovery of an orbital rocket. Script changed from conditional ("if the ship lands too") to plain fact: "On Tuesday, the ship came back to the tower too. The whole rocket made it home, and nobody has ever done that before."

**v2 project:** `projects/remotion/moon-film/` → `C:\Users\Narwal\Desktop\projects\remotion\moon-film\`.

### Environment findings
- VoxCPM2 load failed twice with `OSError 1455: paging file is too small` (commit limit 24.4 GB, 7.4 GB free, pagefile could not grow because C: had 5.8 GB free). Fix: `npm cache clean --force` freed 15 GB → 20.4 GB free → load succeeds.
- No system ffmpeg; always use the bundled Remotion binary (supports libx264 / prores_ks / aac / loudnorm).
- Playfair Display variable woff2 + Inter variable woff2 fetched from Google Fonts into `moon-film/public/fonts`.

## 2026-12-23 · The Moon Gets a Blueprint (v2)

**Story in two sentences:** SpaceX caught both halves of its rocket at the same tower. This week NASA showed the Moon base that rocket will build, and the film shows the plan, the habitat, the launch count and the year people land.

**Script v4 (126 words, 7 lines, linter PASS 0 errors):**
1. On Monday, SpaceX caught a falling rocket booster with a pair of steel arms.
2. That rocket has a job. This week, NASA showed us what it is.
3. They want to build a base on the Moon. It won't be one building. More like a chain of small outposts, spread across the surface. NASA calls them island chains.
4. Italy is building the first place to live up there, and a crew could stay for thirty days.
5. Getting it all there takes eighty-one launches.
6. And astronauts are meant to land in twenty twenty-eight. On Tuesday, the ship came back to the tower too. The whole rocket made it home, and nobody has ever done that before.
7. So Apollo left footprints. This time, we're building a place to stay.

### Build record

**Voice (VoxCPM2, narrator-discovery; 3 attempts because of commit memory, freeing 15 GB of npm cache fixed it).** 7 lines, 38.88 s total: L1 4.48 · L2 3.68 · L3 9.60 · L4 5.12 · L5 2.72 · L6 9.12 · L7 4.16. Pause analysis (`audio/analyze_voice.py`) found sentence breaths: L3 [2.198, 3.772, 7.442], L4 [2.616], L6 [2.687, 5.51, 7.237], L7 [1.823]. These gave exact mid-line cuts for s3→s4 and s7→s8→s9 without a word aligner.

**Timeline (`scripts/build-timeline.mts`, 60.43 s, 1813 frames, 10 shots).** Fixed points: first word 1.35 s (cold-open pre-roll), line gap 0.85 s + the previous shot's hold, shot lead 0.55 s, final hold 8.0 s. Shot holds: s1 1.0, s2 0.5, s4 0.6, s5 0.8, s6 2.2, s9 2.0. Shots are contiguous (end = next start). Result: s1 0–7.13 · s2 7.13–12.16 · s3 12.16–16.48 · s4 16.48–23.21 · s5 23.21–29.98 · s6 29.98–35.75 · s7 35.75–38.99 · s8 38.99–41.81 · s9 41.81–47.72 · s10 47.72–60.43.

**Picture (5 parallel agents, each owned one shot file, stills reviewed and iterated 3–12 rounds):**
- `TowerCatch.tsx` + `TowerCatch.world.ts`: s1 booster catch (arms close local 2.70, engines cut 3.00, "21 December" 5.5–6.9) and s9 ship catch (arms close local 2.19 = abs 44.0, "22 December" 3.9–5.4).
- `MoonOrbit.tsx/.tex.ts/.gl.ts`: s2 reveal, s3 orbital push, s4 island chains (6 amber lights wake 0.25–2.40, 5 blueprint arcs draw 1.85–3.56, "island chains" 3.77–6.74). s3→s4 share one continuous `orbitPose`.
- `LunarSurface.tsx`: s5 habitat (sun crests rim 0.6–1.8, "thirty days" 3.15–6.0), s7 "2028" (in 1.70, holds to cut), s10 footprints + title (title 5.2 → fade 11.64→end). Polish rounds: Earth rewritten darker with terminator, s7 and s5 foreground rims replaced by smooth dark dunes, Earth moved away from the sun in s5.
- `ScaleLights.tsx`: s6 25/27/29 lights in three rising flocks (0.62–2.57), italic numerals 25/27/29, "81 launches" 3.52–5.47.
- `ShipReentry.tsx`: s8 Ship 43 belly-first re-entry, plasma ignition local 0→2.8, Earth dusk limb.
- Captions (`components/Captions.tsx`): Inter 500 42 px, balanced word-aware chunks (≤ ~40 chars), soft shadow only.

**Audio (`audio/build-mix.py`, 2 passes).** Aphelion 4-phrase edit: A track 0.748–15.15 → film 0–15.15; B 63.85–88.30 → 13.85–38.30; C 106.90–123.70 → 36.90–53.70 (swell track 111.8–117.4 → film 41.8–47.4, catch at 44.0); D epilogue 379.20–387.53 → 52.10–60.43 fading to exact zero. Equal-power crossfades 1.3/1.4/1.6 s. Cues: boom+clank at 2.70 and 44.00, risers 7.45→9.05 and 50.70→52.90, lunar wind beds, plasma roar 38.99–41.81, shimmer 18.3–22.3 and 30.6–33.4. Duck 5.5 dB (+2 dB in the swell) → voice +7.2 to +12.1 dB over bed. Rev 2 raised the no-voice beats: peak −21.49 dBFS at 44.75 s, 33.5–35.8 −25.74, title 53–57 −26.70, tail −67 dB. Final **−14.02 LUFS, −1.24 dBTP, LRA 8.9**, 48 kHz stereo PCM_24.

**Clean render.** Remotion 4.0.536, 1080×1920, 30 fps, 1813 frames, 16 Mbps → `out/raw/video-silent.mp4` in 92 s. Finish input is the silent video (muxing with `-shortest` trimmed 4 frames from an earlier shorter mix).

**Finish pass findings (bundled ffmpeg).** No rawvideo muxer/demuxer: decode through `-f image2pipe -vcodec rawvideo`, encode input through `-f image2pipe -vcodec png`; the `select` filter expression fails to parse, so clips use `-ss` + `-frames:v`. LUT grade (uint8 → float32 3×256 LUTs), 1/4-res halation + 1/8-res glow, soft highlight shoulder, chroma CA, vignette, low-res-resized grain (luma + cheap chroma), dither; 2K Lanczos + x264 medium CRF 15 maxrate 20M in ffmpeg; ProRes 422 HQ master.

(Finish timing, final QA numbers, deliverables and contact sheet are appended below once the pass completes.)

### Final QA and deliverables (23 Dec 2026)

**Delivered file** moon-film/out/moon-film-2k.mp4: 1440×2560, H.264 High yuv420p, 30 fps, 1813 frames, 60.433 s, ~20.2 Mbps, AAC 48 kHz stereo 320 kbps, 155 MB. QA on the decoded file: **7/7 PASS** (resolution, codec, fps, audio format, duration, **−14.04 LUFS**, **−1.00 dBTP**). out/report.json holds the checks plus production block.

**Master** moon-film/out/moon-film-master.mov: ProRes 422 HQ (profile 3), yuv422p10le, 1440×2560, 1813 frames, 60.433 s, 8.39 GB (silent; audio lives in the delivery file and public/mix.wav).
**Raw** moon-film/out/raw/video-silent.mp4 (1080×1920, 1813 frames) + out/raw/clean.mp4 (with mix) for re-finishing.
**Audio** public/mix.wav (48 kHz stereo PCM_24, 60.43 s), stems public/stems/{voice,music,cues}.wav, out/audition-mix.m4a (AAC 256k), udio/report.json, udio/MIX-NOTES.md.
**Stills/QA** qa/final-sheet.jpg (20 frames from the delivered file), qa/clean-sheet.jpg, qa/audit.md, per-shot still sets in qa/stills/, qa/cand-*.png, qa/linter.json.
**Publish** out/publish.md (title, description, verified facts, sources, CC-BY credit), out/thumb.jpg (1080×1920), out/thumb-16x9.jpg (1280×720), out/thumb-catch.jpg.

**Timing lessons:** clean render 92 s / 1813 frames at 1080p with 4 workers; finish pass 1170 s (19.5 min, ~1.6 fps at 1080p processing + PNG pipe + 2K x264 medium + ProRes 8.4 GB). Total film build (studio + docs + voice + 10 shots + audio + finish + QA) done in one session on 23 Dec 2026.

## Rev 3 — film-level finish, in-film watermark, quieter score, sound design (23 Dec 2026)

User request: make the post-production "movie level", add the channel watermark into the video itself, cut the background music "a lil bit", and build proper sound effects nobody can replicate. All of it was done on the same 10 shots, voice takes and score edit.

**1. Motion blur (`moon-film/src/components/Canvas3D.tsx`, `theme.ts`, `Main.tsx`, `Root.tsx`, `still.mts`, `render.mts`).** 6 sub-frames over a centred 180-degree shutter averaged per frame. The first attempt accumulated with 2D canvas `lighter` + `globalAlpha = 1/6`: the proof showed a +0.7 LSB brightness bias and visible contour banding in dark sky gradients. Replaced with `gl.readPixels` + premultiplied integer accumulation into `ImageData` (exact, unbiased, ~200 ms/frame CPU). Composition prop `motionBlur` (default true), `still.mts --no-blur` for A/B. Render switched to PNG intermediates and 18M/24M/36M: `out/raw/video-silent.mp4`, 1813 frames in 234.6 s. Proof `qa/motion-blur-proof.jpg` on the three fastest frames (Moon reveal 8.30 s, surface + 2028 37.20 s, tower catch 44.30 s, picked by measured frame-to-frame difference on the crisp raw).

**2. Native-2K finish + look selection (`Filmcraft/scripts/finish.py`, `presets/look-lunar-ink.json`).** Per-frame Lanczos prescale to 1440x2560 before processing; new `diffusion` stage (wide screened Pro-Mist veil of mids/highs); halation/glow radii rescaled x1.333 vs 1080p. Three-look proofs (`moon-film/scripts/build-finish-proofs.py` -> `qa/finish-variants-1.jpg`, `-2.jpg`, `finish-variants-crops.jpg`, 6 hero frames + 100 % crops): A control (v2 look at 2K, no diffusion; mean luma catch .168 / moon .119 / habitat .183 / scale .066 / reentry .147 / title .257), B softer print (diffusion 0.12/104, contrast 0.27, halation 0.50; +0.007..+0.009 luma, hazier shadows), C deeper contrast (diffusion 0.07/92, halation 0.56/38, toe 0.010, contrast 0.36, saturation 1.06, grain 0.022/1.40; luma .164/.118/.182/.061/.145/.259). C chosen and written to the preset as `lunar-ink-v2`.

**3. In-film watermark (`build-channel-brand.py` -> `out/channel/film-watermark-{paper,ink}.png`; `finish.py` `Watermark`).** 108 px wide at 2K, top-left (96, 200) inside the film's Shorts safe area, 68 % opacity, 0.5 s fade-in, composited after lens/vignette and before grain so the grain passes over it. Adaptive paper/wax vs ink/burnt from mean luma under the mark (+18 px pad, 0.40/0.62 thresholds, smooth 0.22/frame, `force: auto|paper|ink` for proofs). Film 001's top-left corner never exceeds mean luma 0.03 (scanned every 0.5 s), so every frame uses the paper mark; ink state proved on a forced bright tile. Proof `qa/watermark-film-proof.jpg`. The uploaded YouTube Branding watermark (`watermark-300.png`) stays for the long-form player.

**4. Audio rev 3 (`audio/build-mix.py`, 38 cues).** Score stem trim -10 dB (from -8), global duck 6.0 dB (from 5.5), lift extra 2.0 unchanged; rides/tucks/lifts/fade unchanged. Per-line voice-over-ducked-music: 10.28 / 14.16 / 10.84 / 10.45 / 10.42 / 9.51 / 11.05 dB (min 9.51, was 7.22 at L6), pooled 10.62 dB. Music 0.5 s RMS peak -23.49 dBFS at 44.75 s, title bed -28.70, no-voice "81 launches" -27.74 dBFS; arc shape intact (build - opening +3.73, swell - build +3.43 dB). Sound design, numpy/scipy only: film-air room tone, 9 cut-air whooshes, two 8-layer catch stacks (sub boom, 11-mode modal steel body into open-air IR tail, clamp clank, hydraulic servo, stick-slip steel groan, steam + grit), descent beds (0.25 s breath before 44.00), reveal bloom, arc draw, sunrise pad, 81 individual micro-bells, lift swell + low boom at 33.50, G3 date bell at 38.45, re-entry crackle (rewritten after the impulse version hit a 31 dB crest / -7.3 dBFS peak), **title stamp ident at 52.90**, 3-layer moving wind. Master bus: glue (-15 dB, 1.5:1) + tanh tape k 0.9, RMS -0.76 dB. Delivered mix: **-14.03 LUFS, -1.24 dBTP, LRA 11.5**, last 0.3 s -69.5 dBFS. Proofs: `audio/audio-map.png` (new `--map-only` redraw), `audio/report.json` rev 3, `MIX-NOTES.md` rev 3, audition rebuilt.

**5. Subtitles (`scripts/build-srt.mts`).** 24 cues mirroring `Captions.tsx` cards exactly -> `out/moon-film-en.srt` (1.35-52.43 s, monotonic, within duration).

**Finish run and the commit/pagefile incident.** Three attempts were needed. (1) `-bits_per_mb 8000` with x264 + prores_ks in one pass: Windows auto-managed pagefile grew ~14.3 -> 22.9 GB within minutes, C: fell to 1.5 GB free; killed at frame 451. (2) ProRes retargeted to 4400 in the same two-encoder pass: pagefile stayed flat through frame ~600 then grew again; the pass died at ~frame 1,150 with 0.15 GB free and numpy `ArrayMemoryError` (42 MB). Diagnosis: Python finisher is flat at ~1.1-1.4 GB private; test encodes show prores_ks / x264 each bounded (0.3-1.3 GB) and fast; the machine itself sits at ~24-27 GB committed against a ~30-31 GB commit limit (15.2 GB RAM + auto pagefile), so the second encoder's commit tips Windows into expanding the pagefile by ~8 GB. (3) Final flow: single **ProRes-only pass** (no x264; `-bits_per_mb 1500 -threads 4`, measured 4.8 GB for 1813 frames at ~635 Mbps, above Apple's ~390 Mbps ProRes 422 HQ reference) then `Filmcraft/scripts/encode_delivery.py` (H.264 High CRF 15 maxrate 20M + AAC 320k from the master + mix). Steady state: python 1.3 GB, decode 0.33 GB, prores 0.26-0.5 GB, commit ~26.5 GB, pagefile flat at ~15 GB. Final pass: 1813 frames, 2269 s (0.80 fps), master 4.68 GB, mp4 155.4 MB. QA 7/7 on the delivered file: -14.05 LUFS, -1.39 dBTP (video 1440x2560 h264, 30 fps, AAC 48k stereo, 60.433 s). New contact sheet `qa/final-sheet.jpg`; `out/report.json` production block rev 3; `out/finish-report.json`. Files added: `Filmcraft/scripts/encode_delivery.py`; finish.py `--out` is now optional when `--prores` is given.

**Docs updated.** `docs/04-post-production.md`, `docs/05-music-and-sound.md`, `projects/moon-film.md`, `projects/contact-sheet-channel.md`, `projects/README.md`, `moon-film/out/channel/channel-kit.md`, `moon-film/out/publish.md`, `moon-film/audio/MIX-NOTES.md`.

**Post-delivery verification (rev 3).** First delivery encode read -0.85 dBTP on decoded AAC (WAV was -1.24 dBTP) -> failed the <= -1.0 dBTP gate; the mix guard was lowered to -1.70 dBFS (WAV -14.02 LUFS / -1.69 dBTP / LRA 11.3) and the MP4 re-encoded from the same master in 87 s -> QA 7/7 (-14.05 LUFS, -1.39 dBTP). Delivered MP4: 155.4 MB, 1440x2560, 1813 frames, 60.433 s, 20.24 Mbps video + 328 kbps AAC; master: 4,906,741,549 bytes, ProRes 422 HQ (profile 3) yuv422p10le, 1813 frames, 649.5 Mbps. qa/final-sheet.jpg rebuilt from the delivered file (20 tiles, watermark visible on every tile); qa/delivered-watermark-check.jpg shows 100% top-left crops from the decoded MP4 at catch / moon / habitat / re-entry / title / 60.40 s end frame. out/report.json production block rev 3 updated.

## 2026-12-23 - Skills, X audit and dialogue research (no video generated)

**X posts checked:** m4lkxx "Claude Opus 5.6: How to Build a 3D Motion Studio" (22 Dec 2026, 239k views) and Y0urDumble "How to build a 2.5D motion studio" (27 Oct 2026, 2.02M views), both via the public fxtwitter API. Star counts of the 20-repo list verified through the GitHub API: sum ~1.05M, accurate. Link fixes: anime.js -> `juliangarnier/anime`; blender-mcp -> `ahujasid/mcp-for-blender`; Remotion skills repo 404 -> real one `remotion-dev/skills`. The AI-video repos (ComfyUI, Wan, Hunyuan, LTX, MMAudio) are excluded by house rule.

**Adopted:** workflow rules (one clock, fresh reviewer + blind A/B, automated colour/overlap/seam/onset/loudness checks, "make visuals look better" only on the look pass, frame 1 lit/moving/readable at 320 px, block-light-dress, sources in `ref/`, never invent facts/logos). 2.5D reference: 150-170 words for ~65 s, one shot per idea, last line pays off first, hero prop in 3D, "dinner fact".

**VoxCPM2 finding:** controllable voice cloning takes a style tag in parentheses before the text, keeping the reference timbre. Our Film 001 `tts.py` does not pass it. Documented in `skills/voice-performance` and `docs/02`; no video or audio generated in this pass. Plan: add `delivery.style` support and 2-3 takes for hook/turn/landing in Film 002.

**Skills installed/vendored:** `blader/humanizer` (MIT, 83,830 star), `StarKnightt/world-taste` (MIT, 460 star), `jtydhr88/screenwriting-skills` (MIT, 2,409 star; sparse `sw-dialogue`, `sw-sitcom-comedy` only), `Leonxlnx/earshot` (MIT, 7,716 star; vendored + venv at `projects/remotion/.tts/earshot/.venv`), Remotion official skills 14 via `npx remotion skills add` into `projects/remotion/.agents/skills/`. Reference only (not cloned): `doorlessai/explainer-video` (~292 MB), `zhuyansen/awesome-claude-video-skills`.

**Tool decisions:** HyperFrames (112,701 star, Apache-2.0) and Blender + MCP (40,931 star, GPL-3.0, Blender not installed) are not better for us now; stay on Remotion + Three.js + `finish.py`. Revisit HyperFrames for a future kinetic-type film and Blender only for a shot needing photographic GI/hero work.

**Own skills added:** `voice-performance`, `script-anti-slop`, `research-fact-ledger`. Updated: `voice-direction`, `human-dialogue-pass`, `story-beat-sheet`, `anti-slop-audit`.

**Docs added/updated:** `research/x-skills-audit-2026-12-23.md` (new), `docs/08-research-and-visual-anti-slop.md` (new), `docs/06-tools-landscape-2026.md`, `docs/02-human-voice-style-guide.md`, `docs/01-story-and-direction.md`, `docs/03-visual-language.md`, `README.md`. Audience research from Reddit threads recorded in the audit. Film 002 script and claim ledger not yet frozen; no files in `moon-film/` changed.

## 2026-12-24 - Cinema-grade research dossier, skills restored, video laptop set up

**Research dossier added:** `research/2026-12-24-cinema-grade/` (7 files, 5 parallel agents, live sources checked 24 Dec 2026):
- `00-README.md` (index + bottom line), `01-threejs-capability.md` (Three.js r188, WebGPU/TSL, DoF, path tracer, RTX 3060 vs Iris Xe), `02-voice-local-tts.md` (TTS leaderboards 24 Dec 2026: VoxCPM2 stays best proven local on 6 GB; Qwen3-TTS 1.7B, IndexTTS 2.5, Chatterbox Turbo, ZONOS3-Mini audition; KittenTTS2 is draft-only), `03-directing-and-film-craft.md` (direction as interpretation; 8 prioritized gaps from Hitchcock/Spielberg/Cameron/Nolan and audience research), `04-code-driven-score.md` (code + free sample libraries: music21, sfizz/Pedalboard, VSCO 2 CE/VCSL CC0, Spitfire SSO Discover; full orchestral realism needs live players), `05-sound-design-and-mix.md` (P0 stems/loudness and speech-bass separation; real rooms and self-recorded foley; cinema vs streaming specs), `06-sources.md` (live pages and caveats).
- `README.md` research notes and `docs/06-tools-landscape-2026.md` updated to point at the dossier.

**Skills restored on the dev laptop (i5-1235U / Iris Xe):**
- `.gitmodules` added (was missing, so `git submodule update --init` failed earlier). All 10 vendor submodules cloned at the exact commits recorded in git: claude-animated-shorts, earshot, film-skills, humanizer, make-the-film, motion-design-skill, motion-pack, screenwriting-skills (sparse: `sw-dialogue`, `sw-sitcom-comedy`), video-shotcraft, world-taste.
- Remotion official skills 14/14 installed via `npx skills add remotion-dev/skills` into `projects/remotion/.agents/skills/` with `projects/remotion/skills-lock.json` (includes the previously missing `remotion-elements`).
- Earshot venv built at `projects/remotion/.tts/earshot/.venv` (earshot 1.0.0, extras listen/measure/images, torch 2.16 CPU, librosa 1.1.0; earshot doctor healthy; two audio models ~1.1 GB not yet cached). `.gitignore` added for `node_modules/`, `.tts/`, `out/`, `.remotion/`.

**Video laptop setup (voice will be rendered on the RTX 3060 laptop, this laptop is video-only):**
- Node v24.5.0 / npm 9.9.2 present. Global Python 3.13.15 now has scipy 1.18.1 and soundfile 0.14.0 added (numpy 2.3.0, Pillow 13.0.0 already there). System scoop ffmpeg 9.1 full build + ffprobe on PATH (libx264, libx265, prores_ks, aac, loudnorm, ebur128, sidechaincompress) - `finish.py` and `encode_delivery.py` fall back to it from PATH. All 5 `scripts/*.py` pass `--help`.
- New workspace `projects/remotion/` with `package.json`, `tsconfig.json`, `remotion.config.ts`, `src/index.ts`, `src/Root.tsx`, `src/Smoke.tsx`, `README.md`. Pinned stack installed: remotion/@remotion cli, renderer, bundler, three 4.0.536; three 0.178.0; @react-three/fiber 9.2.0; @react-three/postprocessing 3.0.4; postprocessing 6.39.5; react/react-dom 19.2.3; typescript 5.9.3; tsx 4.23.15. Note: `@types/react` had to be `^19.3.0` (plain 19.2.7 conflicted with `@types/react-dom` 19.3.0).
- **Headless Chrome defaults to software WebGL (SwiftShader)** on this laptop. `remotion.config.ts` sets `Config.setChromiumOpenGlRenderer('angle')`; probe then reports `ANGLE (Intel, Intel(R) Iris(R) Xe Graphics (0x000046A8) Direct3D11 vs_5_0 ps_5_0, D3D11)`. Also set PNG image format and overwrite.
- Smoke results: `tsc --noEmit` PASS. Still 1080x1920 OK. 30-frame 1080x1920 H.264 render of a simple R3F scene: 30 frames in 11.6 s wall (~0.39 s/frame incl. startup/bundle/encode); ffprobe h264 1080x1920 30 fps 30 frames 1.000 s. No motion blur/postprocessing/heavy scene yet; measure the first real shot with 6-subframe motion blur.
- Not on this laptop yet: the film project source (`moon-film` etc.), watermark PNGs, voice WAVs. No TTS models here (VoxCPM2/KittenTTS2 stay on the other laptop).

**Audio toolkit for code-driven score + mix (installed 24 Dec 2026, kept local/ignored):**
- Python 3.13 global: `music21 10.5.3`, `pretty_midi 0.2.11.post0`, `mido 1.3.3`, `pyloudnorm 0.2.0` (plus numpy 2.3.0, scipy 1.18.1, soundfile 0.14.0, Pillow 13.0.0). Imports and a test MIDI write verified.
- `sfizz 1.2.3` (Windows x64 release) at `tools/sfizz/`; `sfizz_render.exe` on user PATH. `--help` OK.
- CC0 sample libraries cloned shallow into `assets/samples/`: `VSCO-2-CE` (SFZ branch, 75 SFZ files, ~5.1 GB incl. .git) and `VCSL` (~9.5 GB incl. .git, 4,231 WAV/FLAC). Both CC0 1.0.
- Render test: 2 s test MIDI (C-E-G-C chord/notes) through `assets/samples/VSCO-2-CE/UprightPiano.sfz` via `sfizz_render --samplerate 48000 --use-eot` -> WAV pcm_s16le, 48 kHz stereo, 2.005 s, peak -21.9 dBFS, RMS -35.8 dBFS, -33.9 LUFS (non-silent).
- Git hygiene: `.gitignore` now excludes `projects/remotion/`, `assets/samples/`, `tools/`, `out/`, `.remotion/`. Only docs, research, `.gitignore`, `.gitmodules` are shared; nothing large or machine-specific is pushed.

## 2026-12-24 - Film 002: The Five-Second Rule (Zack D. Films-style short, 1080p only)

**Topic + research:** the five-second rule (picked-up dropped food). Dossier `research/2026-12-24-five-second-rule/` (00-README, 01-claim-ledger, 02-zack-style-breakdown, 03-sources) built from Miranda & Schaffner, *Appl Environ Microbiol* 2016 (doi:10.1128/AEM.01838-16), Rutgers release, Dawson et al. 2007, Consumer Reports 2023; style measurements from public 2025-2026 Zack D. Films analyses (median ~34 s, ~2.7 wps, cold open, "But" turn, ~3 s views, calm "you" voice, no subscribe ask).

**Script:** 85 words, 8 linked lines, 34.0 s; `scripts/linter.py` PASS (0 errors, 0 warnings). Voice is recorded later on the RTX 3060 laptop against printed slots (`timing.json`, `VOICE-PASS.md`); captions/SRT are driven from the same slots.

**Picture (hand-coded Three.js in Remotion, local workspace `projects/remotion/src/five-second-rule/`):** 11 shots, 2.2-4.55 s each: S01 Counter, S02 Fall, S03 Impact, S04 Scoop, S05 FloorDive, S06 Bridge, S07 Climb, S08 WetDry, S09 Surfaces, S10 Timer, S11 Punchline. Warm kitchen act (procedural toast, plate, kitchen, toy hand, tile) -> cold teal micro world (moisture bridge meniscus, flagellated bacteria, watermelon vs gummy bear, steel/tile/wood/carpet row, shattering timer, hero bacterium + serif end line "Bacteria don't count." + study credit). Fonts: Playfair Display + Inter variable TTF downloaded locally (`public/fonts/`). Built by six parallel agents + one release-text agent, all DeepSeek V4.1 Flash 1214 (opencode-go), plus a lead review/fix pass (L8 caption overlapping end card removed). `npx tsc --noEmit` PASS.

**Audio (`five-second-rule/audio/build_audio.py`, numpy/scipy + sfizz/VSCO CC0 piano/cello):** `music.wav` -24.5 LUFS, `sfx.wav` -21.0 LUFS, `bed.wav` **-20.0 LUFS / -2.3 dBTP**, 48 kHz stereo 24-bit, exactly 34.000 s; 31 SFX cues within +/-40 ms; 7 music stems + 11 SFX group stems; `voice_duck.json` per-line duck plan. No voice in bed.

**Render/finish:** clean render 1080x1920 at 60 fps (2,040 frames, H.264 CRF 8) in **14.1 min** (845 s), 93.4 MB -> ffmpeg `tmix` frame-pair blend to 30 fps (`five-second-rule-30.mp4`, 51.4 MB) for 180-degree-shutter motion blur. `finish.py` single-process was 0.39 fps (~44 min ETA), so added `finish_parallel.py` (6 workers, chunks concatenated with stream copy, AAC bed muxed). New preset `presets/look-five-second-rule.json`: native 1080p, halation 0.38, glow 0.13, diffusion 0.055, contrast 0.30, grain 0.017, **watermark disabled**, no 2K upscale. QA script `qa_check.py` checks spec/loudness/frames and builds contact sheet.

**Transfer:** `film-002-handoff.zip` (467.5 MB) built with source, fonts, raws (60 fps + 30 fps), audio (stems/work), scripts (`build_video.py`, `finish_parallel.py`, `qa_check.py`), preset, research/docs, stills; excludes node_modules, `.tts`, sample libraries, sfizz, finish chunks, not-yet-complete final mp4. Finish + QA can run on the other laptop via `build_video.py --skip-blend --workers 6` then `qa_check.py` (HANDOFF.md). Zip is gitignored, not pushed.
