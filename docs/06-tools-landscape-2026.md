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

## Remotion official skills
`npx remotion skills add` installs `remotion-dev/skills` (14 skills as of Dec 2026: `remotion-best-practices`, `remotion-markup`, `remotion-create`, `remotion-captions`, `remotion-render`, `remotion-elements`, `remotion-docs`, `remotion-multimedia`, `remotion-maps`, `remotion-studio`…). They are documentation-shaped best practices for the exact Remotion version in the repo.

## Evaluated, not installed yet (future options)
| Repo | License | Stars | Why it is on the watch list |
|---|---|---|---|
| `heygen-com/hyperframes` | Apache-2.0 | ~110.6k | HTML → deterministic MP4, 9 agent skills, 150+ blocks, Studio editor, Three/WebGL/GSAP. Good for graphics-led explainers; keep for a future film where HTML motion fits better than Remotion |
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
