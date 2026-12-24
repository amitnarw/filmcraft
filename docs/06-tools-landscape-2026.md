# 06 — Tools and skills landscape (surveyed 23 Dec 2026)

> Living document. Re-survey monthly. Rule: adopt the wheel, credit it, build only the missing driver. Stars as seen 23 Dec 2026.

## Installed in `skills/vendor/` (cloned 23 Dec 2026)

| Repo | License | Stars | What it is | What we take from it |
|---|---|---|---|---|
| `mromidev/claude-animated-shorts` | MIT | ~3.9k | Claude skill: 55–70 s vertical animated shorts, Three.js inside Remotion, 2K vertical 1440×2560. Proven short: "The Bridge That Fell for a Song" (67 s) | Post chain order (ink/DOF/bloom → neutral tone map → grade → grain), 2K export `--scale 1.3333`, measured style reports (`references/reports/*.md`), motion grammar numbers, frame QA script, 3.7 words/s timing, "new line, new image" |
| `JamesDimachkie/make-the-film` | Apache-2.0 | ~983 | 57-line agent workflow skill (works with OpenCode). Showcase: sumi-e ink, pixel art, voxels, claymation, fur, ray-marched dragon, all code | The 5-step workflow: two-sentence film → proof the biggest doubt first → workprint with synced sound → look/name/change at the failure points → verify the delivered master by measurement and eye. `TOOLING.md` for renderer facts |
| `Vincentwei1021/video-shotcraft` | Apache-2.0 | ~26.0k | 124 shot recipe cards, 150 previews, Remotion demos, beat sync, sound design, CapCut CN export | Shot cards to lift camera/lighting setups (opening, typography, camera, data, transitions, rhythm, light, outro) |
| `LottieFiles/motion-design-skill` | MIT | ~4.9k | Motion taste: timing, easing, choreography, emotion-to-motion | Easing curves, choreography offsets, "anticipation → action → settle" instead of pops |
| `ANVEAI/motion-pack` | MIT (+CC0 media) | — | 6 connected skills: story-script, frame-design, finishing layers, synthesized SFX, social-video QA | Finishing-layer checklist and synthesized-SFX recipes |
| `realler13/film-skills` | see repo | — | 22 film pre-production skills (film-director, film-hook, film-ideation, film-stills…) | Pre-production gates and hook diagnosis (reference; some skills use image models, which we do not) |

Newer clones from the 23 Dec 2026 X audit (humanizer, world-taste, screenwriting-skills, earshot) are listed in the section after Remotion official skills.

## Remotion official skills
`npx remotion skills add` installs `remotion-dev/skills` (10,113★, 14 skills as of Dec 2026: `remotion-best-practices`, `remotion-markup`, `remotion-create`, `remotion-captions`, `remotion-render`, `remotion-elements`, `remotion-docs`, `remotion-multimedia`, `remotion-maps`, `remotion-studio`, `remotion-interactivity`, `remotion-license`, `remotion-saas`, `remotion-upgrade`). They are documentation-shaped best practices for the exact Remotion version in the repo.
**Status 23 Dec 2026:** installed with `npx remotion skills add` into `projects/remotion/.agents/skills/` (OpenCode detected, non-interactive). `skills-lock.json` lists 13; the installer added 14 (including `remotion-elements` and `remotion-studio`).

## Installed / vendored from the X-skills audit (23 Dec 2026)

Full detail, star counts, licences and sources: `research/x-skills-audit-2026-12-23.md`.

| Repo | Stars | Licence | Where | Use |
|---|---:|---|---|---|
| `blader/humanizer` | 83,830 | MIT | `skills/vendor/humanizer/` | Source of 26 AI-writing patterns (one-line closers, fake-deep sayings, forced triads, etc.). Read and folded into our linter/skills. |
| `StarKnightt/world-taste` | 460 | MIT | `skills/vendor/world-taste/` | 3D world art direction: declare block, 20 directions with numbers, Wikimedia references, Playwright camera check. Reference only; natural-world recipes not used for paper/industrial films. |
| `jtydhr88/screenwriting-skills` | 2,409 | MIT | `skills/vendor/screenwriting-skills/` (sparse: `sw-dialogue`, `sw-sitcom-comedy` only) | Dialogue as action / said-unsaid; comedy mechanics, punch word last. Bodies in Chinese; output follows the user's language. |
| `Leonxlnx/earshot` | 7,716 | MIT | `skills/vendor/earshot/` + Python venv `projects/remotion/.tts/earshot/.venv` (extras: listen, measure, images) | Audio listening/QA: describe, compare, ab, timeline, critique, measure; code-synthesised SFX. Optional; first use downloads models. |
| `doorlessai/explainer-video` | 5,722 | MIT | Not cloned (~292 MB) | Reference only: 132 code-made styles (Vox, Fern, Kurzgesagt, etc.) and `readcheck` text-overlap idea. No renderer switch. |

Evaluation notes (what we skipped and why):

| Repo | Stars | Why not installed now |
|---|---:|---|
| `Vincentwei1021/anything2explainer` | 4,247 | Overlaps our Remotion pipeline |
| `bangtutorial/bang-motion` | 3,918 | Browser motion skill; overlaps |
| `nateherkai/herk-edit-kit` | 3,758 | Needs HyperFrames; not installed |
| `iart-ai/motion-skills` | 3,586 | 56 motion skills; overlaps |
| `Alisa0808/vox-director` | 3,722 | Vox paper-collage end-to-end on cloud; style-copy risk |
| `JohnHeibel/ClaudeAnimationBase` | 3,780 | 31 acted emotions for 2D characters; future story films only |
| `haidrrrry/claude-remotion-skill` | 1,956 | Redundant with official Remotion skills |
| `charlie947/motion-graphics-skills` | 1,108 | Overlaps |
| `CK42BB/vox-explainer-skill` | 505 | Vox-style cloud pipeline; skip |
| `zhuyansen/awesome-claude-video-skills` | 4,189 | Directory of 737 repos; scout list, not a skill |
| ComfyUI / Wan 2.1 / HunyuanVideo / LTX-Video / MMAudio | — | Generative video/audio; excluded by house rule |

**Reality check:** the awesome-list end-to-end test (16 skills, Oct 2026) found all 16 and no-skill produced playable films; 6 of 16 looked close to the default. Skills earn their place with a look, a workflow or footage to edit. Do not hoard them.

## Tool decisions: HyperFrames and Blender (23 Dec 2026)

- **HyperFrames** (`heygen-com/hyperframes`, 112,701★, Apache-2.0): real, active, permissive HTML-to-MP4 engine with 10 skills, 450+ blocks, Studio. **Not better for us now.** We already have Remotion 4.0.536 + Three.js 0.178 + `finish.py` native-2K/ProRes/delivery encode working. Switching adds a new renderer, skill set and timing conventions. Revisit for a future kinetic-type/motion-graphics film.
- **Blender 5.2 + MCP** (`ahujasid/mcp-for-blender`, 40,931★, GPL-3.0): Blender is not installed here. Cycles at 2K on the 6 GB GPU is slow and it would be a second render stage. **Not for Film 002.** Revisit only when a shot needs photographic GI, a hero character or a material Three.js cannot sell; then render that shot in Blender and feed it into `finish.py`.
- **VoxCPM2 controllable style** is already in the installed model; `moon-film/audio/tts.py` does not pass it yet. `skills/voice-performance` documents the plan (style tag, 1-3 takes on hook/landing, take selection). No video generation at this stage.

## Evaluated, not installed yet (future options)
| Repo | License | Stars | Why it is on the watch list |
|---|---|---|---|
| `heygen-com/hyperframes` | Apache-2.0 | 112.7k (23 Dec 2026) | HTML → deterministic MP4, 10 agent skills, 450+ blocks, Studio editor, Three/WebGL/GSAP. Good for graphics-led explainers; **kept on the shelf** for a future film where HTML motion fits better than Remotion |
| `Iziedking/motion-film-skill` | — | — | "One clock, one design system", anti-flat QA gates |
| `arhen/motion-film` | — | — | Finishing conventions: one grade + grain pass, ProRes master, per-platform encodes, safe-zone checks |
| `synthixx/motion-graphics-master-skill` | — | — | Energy, pacing and motion QA |
| `Phantom-Con-Artist/unparalleled-motion-design` | — | — | "Same dark card slideshow" failure test, used by our anti-slop audit |
| `vargHQ/awesome-ai-video-agents`, `ZanePoe/awesome_ai_video_creation`, `alfaris/full-production-studio` | — | — | Indexes, updated daily. Monthly scan starting points |

## Film-emulation tools (research for the finishing pass)
| Tool | Type | What it does |
|---|---|---|
| `AllastorV/Fixer` | OpenFX (DaVinci Resolve), free | 42 film stocks from manufacturer datasheets: print film, grain, halation, bloom, reference-image grade matching |
| `spektrafilm` | physics reference | Film grain, halation, tone-curve modelling |
| `postfx`, `film-lab`, `Latent`, `vfx-grain-lavfi` | numpy / WebGL / ffmpeg | Open implementations of halation, gate weave, grain |

Our `finish.py` implements the portable subset in numpy/scipy so it runs headless on Windows with no Resolve licence.

## Stack facts (verified in this repo)
- Remotion 4.0.536, three 0.178, @react-three/fiber 9.2.0, @react-three/postprocessing 3.0.4 (same pin as `claude-animated-shorts`), postprocessing 6.39.5, React 19.2.3.
- Bundled ffmpeg at `node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe`: has libx264, libx265, prores_ks, aac, libfdk_aac; ~50 filters only (no sidechaincompress/afade/ebur128); `loudnorm` works with `-vn`; ffprobe sits beside it. Filter complex audio in Python.
- VoxCPM2 local engine at `.tts/voxcpm2/.venv` (RTX 3060 6 GB, bf16, ~100 s load, 10–45 s/line, 48 kHz mono, quiet output ~−32 dB RMS). Needs ~7+ GB free commit: keep C: free (npm cache cleaned 23 Dec 2026: 15 GB freed).
- Python (venv): numpy 2.4.6, scipy 1.18, soundfile 0.14, Pillow 12.3.
- **Audio toolkit on the video laptop (24 Dec 2026, global Python 3.13, local-only):** music21 10.5.3, pretty_midi 0.2.11, mido 1.3.3, pyloudnorm 0.2.0; `tools/sfizz/` 1.2.3 (`sfizz_render.exe` on PATH); CC0 sample libraries `assets/samples/VSCO-2-CE/` (SFZ branch, 75 SFZ) and `assets/samples/VCSL/` (4,231 WAV/FLAC). Test render through `UprightPiano.sfz` OK (48 kHz stereo, non-silent). These are gitignored and live inside the repo folder only.
- **Film 002 pipeline (24 Dec 2026):** `research/2026-12-24-five-second-rule/` dossier (claim ledger + Zack D. Films style breakdown + sources); `presets/look-five-second-rule.json` native 1080p no watermark; local Remotion film under `projects/remotion/src/five-second-rule/` (gitignored) with 11 hand-coded Three.js shots, 60 fps render -> 30 fps frame-pair blend, `finish_parallel.py` multi-worker 1080 finish, `qa_check.py` QA/contact sheet, `build_audio.py` score/SFX bed (sfizz + numpy), `film-002-handoff.zip` for the other laptop (gitignored).
- **Cinema-grade research (24 Dec 2026):** `research/2026-12-24-cinema-grade/` — Three.js r188 capability (WebGPU/TSL, DoF, path tracing, RTX 3060 vs Iris Xe), local TTS landscape (VoxCPM2, KittenTTS2, Qwen3-TTS, ZONOS3-Mini), directing/film-craft gaps, code-driven score stack (music21, sfizz, VSCO/SSO Discover, Pedalboard) and sound-design/mix gaps.
