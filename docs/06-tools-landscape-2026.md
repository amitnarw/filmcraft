# 06 — Tools and skills landscape (surveyed 23 Dec 2026)

> **Film 004+ update (26 Dec 2026).** For new films, free asset/engine guidance is in [`18-film004-shortform-playbook.md`](18-film004-shortform-playbook.md) §7 and `research/2026-12-26-film004-shortform/README.md` §9: Three.js loads free CC0/CC-BY GLB/HDRIs/textures (Poly Haven, Poly Pizza, Quaternius, Kenney, Sketchfab with licence check, NASA 3D, Blender Studio CC-BY, Rocketbox MIT); use a curated consistent kit and asset licence ledger. Blender is optional **only** as headless asset converter/baker (`blender -b -P`) or one hero plate, not a default pipeline switch; no AI-generated meshes/audio/images; no unvetted MCP code execution. Sound default is licensed/recorded music + ambience + foley, not homemade synthesis. The landscape notes below remain for historical/tools context.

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
| `Leonxlnx/earshot` | 7,716 | MIT | `skills/vendor/earshot/` + Python venv `projects/remotion/.tts/earshot/.venv` (extras: listen, measure, images) | Audio listening/QA: describe, compare, ab, timeline, critique, measure; code-synthesised SFX. Optional; first use downloads models. Venv reports earshot 1.0.0 installed but **no `earshot.exe` on PATH**; not needed for Film 002. Re-run `pip install` later if wanted. |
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
- **VoxCPM2 controllable style** is already in the installed model; `moon-film/audio/tts.py` does not pass it yet. `skills/voice-performance` documents the workflow (style tag via `delivery.style`, 3-5 takes on hook/turn/number/landing, take selection, optional ultimate cloning, dialogue post). No video generation at this stage.

## Cinema-grade decisions (24 Dec 2026)

Source: `research/2026-12-24-cinema-grade/`. Adopted into `skills/director-pass`, `skills/film-scoring`, updated `voice-performance`, `voice-direction`, `music-supervisor`, `film-finish`, `anti-slop-audit`, `story-beat-sheet`, and docs 01/02/03/05.

- **Voice: VoxCPM2 only** (owner decision). Qwen3-TTS 1.7B, IndexTTS 2.5, Chatterbox Turbo, ZONOS3-Mini and KittenTTS2 are **not** adopted, even though the dossier lists them as alternatives. VoxCPM2 stays the proven quality ceiling on the RTX 3060 6 GB; gains come from direction, 3-5 takes, ultimate cloning and dialogue post.
- **Three.js:** stay code-first, stylised, on three 0.178/WebGL; render finals on the RTX 3060, previews on the Iris Xe. r188/WebGPU is the future, treated as a separate migration. Path-traced hero stills only (1-3 min/frame on the 3060). Confirm ANGLE/D3D11, not SwiftShader. Blender and HyperFrames stay on the shelf.
- **Directing:** add the director's pass (controlling idea, scene contract, POV/lens, colour script, artifact pass, Kuleshov pair, 2x cut, test screenings).
- **Score and sound:** add `film-scoring` skill; D/M/E stems, speech-band ducking 2-4 dB in 1-4 kHz, voice 8-11 dB over bed, mono bass <100-120 Hz, WAV TP ≤ -1.6 dBTP and decoded MP4 ≤ -1.0 dBTP, -14 LUFS. Code-driven score lanes: hybrid/electronic/ambient/tension/minimal-orchestral. Scott Buckley edits still fine; no generative music.
- **Earshot:** optional listening QA, install incomplete (`earshot.exe` missing); skip unless wanted later.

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
- **Cinema-grade research (24 Dec 2026):** `research/2026-12-24-cinema-grade/` — Three.js r188 capability (WebGPU/TSL, DoF, path tracing, RTX 3060 vs Iris Xe), local TTS landscape (VoxCPM2, KittenTTS2, Qwen3-TTS, ZONOS3-Mini — only VoxCPM2 adopted, see Cinema-grade decisions), directing/film-craft gaps, code-driven score stack (music21, sfizz, VSCO/SSO Discover, Pedalboard) and sound-design/mix gaps.

---

## 2026-12-25 reference-study update: tool review T1 to T10

Sources: `research/2026-12-25-tool-review/` reports (dated 25 Dec 2026) and the summary in `research/2026-12-24-reference-study/00-README.md` §Tool review. **Prior policy stands: no AI image/video/voice generation, no paid tools, no paid asset packs/voices; local VoxCPM2 only; hand-coded Three.js/Remotion/Python/numpy.** Tags: `[verified]` checked by the T-reviews on 25 Dec 2026; `[proposal]` house next step.

### Verdict table

| Review | Target | Verdict | What to take / reject |
|---|---|---|---|
| T1 | `artemnovitckii/claude-animation-skills` (`zach-d-films`, MIT, real, about 3.8k stars) | Partially useful, reference/toolkit only; not a drop-in engine | Borrow MIT-licensed ideas: ripple/impact contour shader, energy-flow/impact FX primitives (`glowSprite`, `sparks`, `streak`, `surfaceHit`), caption chunk logic and CSS metrics (tune to our 48 to 52 chunks / 134 tokens), PMREM/procedural material patterns. Do not borrow the edit recipe (720p starter, hard-cut recipe), `render.mjs`, installer, Kokoro/Parakeet, `-14 LUFS` ffmpeg or armour props. Never run its installer on the production laptop. |
| T2 | `joshpocock/explainer-3d` (MIT, tiny, author reports 3/10 render) | Reference and engineering-idea source only | Conflicts with measured format (Blender + AI hybrid, stale style rules). Keep Three.js/Remotion as primary; at most an isolated Blender pilot for 2 to 3 hardest shots only if the owner reopens Blender; no renderer switch. |
| T3 | `Anil-matcha/zack-d-films-ai-video-generator` and `J-StaR-Films-Studios/VibeCode-Protocol-Suite` (`zack-higgsfield`) | Not usable as pipelines | Anil is a paid MuAPI/Veo/nano-banana AI pipeline with mock outputs and no licence at HEAD. VibeCode is paid Higgsfield/Google Flow AI (ISC). Only beat/shot-plan schema fields and edit-grammar ideas are reference; do not run, install or copy. |
| T4 | Market cross-check and open-source alternatives | Shortlist for later review; no engine switch now | Ranked: (1) HyperFrames, Apache-2.0, most mature local HTML-to-video substrate; (2) `mromidev/claude-animated-shorts`, MIT code, Three.js + Remotion workflow with measured style/QA ideas, watch Remotion licence and 1.3 GB bundle trap; (3) Golden Temple, MIT, sub-frame accumulation, DOF/bloom/AgX grade, camera/luma/flicker QA ideas; (4) cinematic-3d-video, MIT, lightweight Chrome+ffmpeg renderer/QA/SFX ideas. vithree and rcnsh/reel are watch-only; Blender route deferred; paid/AI tools out. Keep Remotion 4.0.536 + Three.js 0.178 for now. |
| T5 | Local `zack-history-short.skill` (no licence attached) | Partially useful; licence risk | Borrow patterns from `code3d/`/`example4`: post/grade shader + `view()/drift()/sm()` helpers, seeded canvas texture toolkit (`tex.js`), numpy audio architecture (`mix_mona.py`, `make_sfx*.py`) for continuous pad and accents, flicker/contact-sheet QA and "mistakes already made" checklist. Ignore old Zack rules (2.7 words/s, long takes, cut on place/time), ASS/Arial Black captions, Gemini/ElevenLabs TTS, Modal cloud, auto-install bootstrap and the Blender/MPFB/CMU mocap chain. Do not copy code verbatim without owner sign-off because no licence is attached. |
| T6 | Adobe Mixamo and character alternatives | Partially useful, optional time-boxed character-layer pilot | Mixamo is live, free with a personal Adobe ID, commercially usable in monetised films, no raw-file redistribution, no AI/ML use. About 114 rigged characters (20 to 25 usable semi-realistic humans) and 2,317+ body animation clips, 30 fps FBX, zero facial animation; dated 2014 to 2015 look, static faces. Could add 2 or 3 silent medium/medium-full human "witness" shots (about 4 to 7 s) only after a look test, not a character-led rewrite or close-ups. FBX to GLB conversion friction (Blender not installed); our existing skinned-GLB + AnimationMixer pattern fits. **Rocketbox** is the licence-clean fallback: MIT, 115 avatars, 417 animations, facial blendshapes, older look, GLB conversions at `ch-bas/rocketbox-threejs` (about 10 GB source). Quaternius CC0 is a toy-stylised fallback; Ready Player Me is dead; Reallusion is paid and rejected; avoid Sketchfab "CC0" Mixamo re-uploads. Default remains the 05 no-character technical variant; implied humans (silhouette, gloved hands, lived-in kitchen props) are the low-risk middle path. |
| T7 | `OpenMontageInc/OpenMontage` (AGPL-3.0, very active) | Reference/idea source only; do not install or vendor | Strong copyleft; AI-agent orchestration with about 138 tools/providers and network installs. Clean-room borrow ideas only: atelier-style art-direction/preflight doctrine, cue-to-visual alignment checking, structured gate report/transcript-vs-script comparison, network-deny QA guard. Do not copy code, skills, schemas or stock assets without AGPL review. |
| T8 | `serbanghita/plan-critique-skills` (MIT) | Partially useful; process patterns only | Borrow review bookkeeping: refute-first, `CONFIRMED`/`UNVERIFIED` labels, evidence/smallest-fix findings, verify-fix-before-merge, two consecutive clean passes, decision log and oscillation guard, provenance map. Do not install as Filmcraft's planning system; keep our independent multi-auditor loop and film substance. |
| T9 | `sickn33/agentic-awesome-skills` -> `skills/ingest-youtube` | Partially useful; do not adopt as extraction pipeline | Borrow subtitles-first fast path, URL canonicalisation, symlink-safe/exclusive writes and provenance frontmatter. It is a stale/divergent fork with cleanup bugs (backslash-escaped punctuation, stripped speaker tags/timestamps, auto-translated caption risk); keep our extractor. |
| T10 | Mixamo/Rocketbox character follow-up | Character candidates, decision pending | T10 ranks Microsoft Rocketbox via `ch-bas/rocketbox-threejs` (MIT, 115 avatars as GLB, 25 clips, ARKit face shapes) first for a look test; Mixamo Remy is runner-up (licence clean for modified rendered monetised video; no raw-file redistribution, no AI/ML training). See the Tool review section below; default stays the no-character variant. |

### Next actions `[proposal]`

- **Remotion advisory and licence check to do.** T4 notes Remotion is not OSI open source: free for individuals, non-profits, for-profit orgs of 3 or fewer employees, and evaluators; larger entities need a company licence. Confirm which tier Filmcraft is in before any commercial distribution, and record the decision in the finish report. Before any rebuild render, run `npm audit` in `projects/remotion`: T7 flagged advisories affecting `@remotion/cli` up to 4.0.550 (workspace specifies `^4.0.536`). Treat any dependency update as a separate maintenance task, not inside a film build.
- Treat T1, T5, T6, T7, T8 and T9 as idea/pattern sources only; keep attribution notices for any MIT/ISC/OFL code actually copied. No new dependency is installed by this note.
- Character decision: keep the no-character technical variant unless the owner accepts a time-boxed Rocketbox or Mixamo look test (1 character, 6 to 8 clips, 1 day conversion and look test, 2 to 3 medium shots). T10's ranking is in the Tool review section below. Do not commit raw Mixamo or Rocketbox files; keep conversion assets out of the repo.
- Remotion remains the renderer for Film 003; HyperFrames, Golden Temple and the other alternatives stay on the review watch list. Local VoxCPM2 remains the only voice engine; no AI video/image/audio generation and no paid APIs.

## Tool review (25 Dec 2026)

Source: `research/2026-12-25-tool-review/` (T1-T10 reports). Nothing AI or paid adopted; no new skills vendored; patterns only, clean-room. HyperFrames and Blender remain on the shelf; no renderer switch.

- `artemnovitckii/claude-animation-skills` (`/zach-d-films`, MIT): partially useful. Caption CSS/chunker, ripple/streak/glow/spark effects and PMREM pattern; reject its 720p Playwright renderer, hard-cut shot recipe, Kokoro/Parakeet voice and -14 LUFS mux.
- `joshpocock/explainer-3d` (MIT, 1 star): reference only. Toy Blender template plus separate paid AI route; wrong format defaults. Optional scripted-Blender pilot only with owner sign-off.
- `Anil-matcha/zack-d-films-ai-video-generator` (`zackd-director`) and `J-StaR-Films-Studios/VibeCode-Protocol-Suite` (`zack-higgsfield`): **rejected (paid AI)**. MuAPI/Veo/nano-banana and Higgsfield/Google Flow generation; Anil has no LICENSE at HEAD, VibeCode is ISC. Ideas only (shot-plan schema, locked package).
- local `zack-history-short.skill` (no licence): partially useful. Borrow `tex.js` texture toolkit, post/grade shader and numpy audio architecture patterns, QA ideas; reject ElevenLabs/Gemini TTS, Modal cloud, Blender/mocap chain and its old Zack editorial rules.
- `OpenMontageInc/OpenMontage` (AGPL-3.0): idea source only (atelier preflight, cue-to-landmark assertions, content QA gate, network-deny guard). Do not install or copy code.
- `serbanghita/plan-critique-skills` (MIT): partially useful (refute-first evidence format, decision log, two-clean-pass rule); do not install.
- `sickn33/agentic-awesome-skills` (`ingest-youtube`, MIT code / CC BY 4.0 docs): partially useful (subtitles-first fast path, URL validation, provenance frontmatter); bugs not adopted.
- Adobe Mixamo and Rocketbox: character candidates. T10 puts Microsoft Rocketbox via `ch-bas/rocketbox-threejs` (MIT, 115 avatars as GLB, 25 clips, ARKit face shapes) first for a look test; Mixamo Remy is runner-up (licence clean for modified rendered monetised video; no raw-file redistribution, no AI/ML training). Character trial decision pending; default stays the no-character variant.
- T4 shortlist for future review only: HyperFrames (Apache-2.0), `claude-animated-shorts` (MIT code), Golden Temple (MIT), `cinematic-3d-video` (MIT).

Also: the per-film VoxCPM2 voice protocol is now one clean anchor + one style session, no per-line style prompts (`research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md`, `docs/09-zack-format-bible.md`). Before any rebuild render, run `npm audit` in `projects/remotion`: T7 flagged advisories affecting `@remotion/cli` up to 4.0.550 (workspace specifies `^4.0.536`).
