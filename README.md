# Filmcraft

A personal film studio that lives on disk. Every video project reuses the same hard-won rules, scripts, skills and research so nothing is rediscovered or re-invented. Started 23 Dec 2026 after the first Moon Base film (`moonbase-video/`) was rejected for looking and sounding like default AI output.

## House rules (non-negotiable)

1. **No image or video generation.** Picture is 100% hand-coded 3D and motion graphics (Three.js inside Remotion). No AI video, no AI images.
2. **No artificial caps.** No fixed shot count, word cap, duration cap, agent cap, iteration cap or resolution ceiling. The story decides the shots. Platform limits (Shorts up to 3 min, 9:16) are the only fence.
3. **Humans don't talk much.** Sparse narration, child-level vocabulary, one idea. Picture and music carry the film.
4. **Every line is linked to the one before it.** Write the script as one continuous spoken paragraph first, then split it into beats.
5. **Write like a person.** No em dash, no en dash, no "not X but Y", no rule-of-three lists, no inflation phrases, no stock openers, no recap endings. Run `scripts/linter.py` before recording.
6. **No AI-slop design.** No giant ALL-CAPS headlines, no gradient words, no tracked overlines, no HUD chips, no frosted glass, no neon bars, no stat cards, no odometer counters. One restrained type moment per beat.
7. **High-budget finish is mandatory.** Clean render → film finishing pass (halation, glow, print curve, grade, lens character, grain) → 2K vertical export + ProRes master. Audio post: dialogue chain, custom-designed cues, CC-BY music, ducking, −14 LUFS master.
8. **Research first, adopt the wheel.** Check what shipped on X and GitHub in 2026 before building anything. Record every adopted skill here with license, stars and date.
9. **Facts are verified per claim** with a source and date. If a fact changes (e.g. Ship 43 catch), rewrite the line rather than hedging.
10. **Look at the work.** Stills from every shot, A/B before/after the finish, first/last frames, every join, contact sheets of the final master.

## Folder map

| Path | What is in it |
|---|---|
| `docs/` | The studio handbook: principles, story, writing, visual language, post, music, tools, log |
| `skills/` | Our own reusable agent skills (`<name>/SKILL.md`) + `vendor/` cloned reference skills from GitHub |
| `scripts/` | Reusable code: `linter.py`, `finish.py`, `base_audio.py`, `contact_sheet.py` |
| `presets/` | Look presets (`look-lunar-ink.json` with watermark, `look-five-second-rule.json` native 1080p no watermark), grade tokens |
| `research/` | Dated research notes with sources |
| `luts/` | Print-film LUTs (license-checked) |
| `projects/` | One note per film: path, date, what was learned, final numbers; `projects/remotion/` is the local video-laptop workspace (not in git) |
| `assets/samples/` | Local only (not in git): CC0 sample libraries, `VSCO-2-CE/` (SFZ branch) and `VCSL/` |
| `tools/` | Local only (not in git): `sfizz/` 1.2.3 with `bin\Release\sfizz_render.exe` |

## Quick start for a new film

```powershell
# 1. write the script, lint it, synthesize the voice (VoxCPM2)
python C:\Users\Narwal\Desktop\Filmcraft\scripts\linter.py <project>\script.json
# 2. build the timeline from measured voice durations
npx tsx <project>\scripts\build-timeline.mts
# 3. build shots (three.js in Remotion), render clean 1080x1920
npx tsx <project>\scripts\render.mts
# 4. audio: music edit + cues + voice chain + duck + master
python <project>\audio\build-mix.py
# 5. finish to 2K + ProRes master (this folder's script)
python C:\Users\Narwal\Desktop\Filmcraft\scripts\finish.py --in <project>\out\raw\clean.mp4 --audio <project>\public\mix.wav --out <project>\out\film-2k.mp4 --scale 1440:2560 --preset C:\Users\Narwal\Desktop\Filmcraft\presets\look-lunar-ink.json --prores <project>\out\film-master.mov
# 6. QA + contact sheet + publish.md with music credit
```

## House skill list (ours, in `skills/`)

| Skill | Use it when |
|---|---|
| `story-beat-sheet` | Turning facts into a hook → turn → beats → payoff → landing sheet |
| `research-fact-ledger` | Building the claim ledger and counter-case before scripting (new 23 Dec 2026) |
| `human-dialogue-pass` | Rewriting narration so it reads spoken, linked and AI-tell free |
| `script-anti-slop` | Second editing pass for one-line closers, fake-deep sayings, forced triads and other AI tells (new 23 Dec 2026) |
| `voice-performance` | Directing VoxCPM2 like a voice actor: persona, per-line style tags, multiple takes, take selection (new 23 Dec 2026) |
| `anti-slop-audit` | Reviewing stills against the banned-design list before a render (now includes frame/text/audio/research checks) |
| `film-finish` | Running and tuning the finishing pass and the audio master |
| `music-supervisor` | Choosing, licensing, editing and crediting the score |
| `voice-direction` | Preparing lines for VoxCPM2 and checking the takes |

## Vendor skills (in `skills/vendor/`, submodules pinned by `.gitmodules`)

`claude-animated-shorts` (MIT) · `make-the-film` (Apache-2.0) · `video-shotcraft` (Apache-2.0) · `motion-design-skill` (MIT) · `motion-pack` (MIT) · `film-skills` (see repo license) · `humanizer` (MIT, blader) · `world-taste` (MIT, StarKnightt) · `screenwriting-skills` (MIT, jtydhr88; sparse: `sw-dialogue`, `sw-sitcom-comedy`) · `earshot` (MIT, Leonxlnx; env at `projects/remotion/.tts/earshot/.venv`).
Restored on the dev laptop 24 Dec 2026 with `git submodule update --init`, each at the commit already recorded in git (`.gitmodules` added then).
Remotion official skills (14) are installed in `projects/remotion/.agents/skills/` (and `projects/remotion/skills-lock.json`).
Details, stars, licences and decisions: `docs/06-tools-landscape-2026.md` and `research/x-skills-audit-2026-12-23.md`.
Reference only, not cloned: `doorlessai/explainer-video` (MIT, ~292 MB, 132 code styles + readcheck), `zhuyansen/awesome-claude-video-skills` (directory). HyperFrames and Blender are on the shelf; see `docs/06-tools-landscape-2026.md`.

## Research notes

- `research/2026-12-24-five-second-rule/` — Film 002 dossier (24 Dec 2026): claim ledger for the five-second rule (Miranda & Schaffner 2016 and related), Zack D. Films format measurements, sources.
- `research/2026-12-24-cinema-grade/` — cinema-grade dossier (24 Dec 2026): Three.js capability, local TTS landscape, directing/film-craft gaps, code-driven film score, sound design and mix, master sources.
- `research/youtube-growth/` — 134-source YouTube growth dossier (Dec 2026).
- `research/x-skills-audit-2026-12-23.md` — X posts audit, repo verification, VoxCPM2 style control, humanizer, world-taste, earshot, Reddit audience notes, HyperFrames/Blender decision.
- `docs/08-research-and-visual-anti-slop.md` — claim ledger, show/not-show rules, audio/style checks, slop scorecard.
