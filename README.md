# Filmcraft

Filmcraft is a local-first, forward-only film studio for **Contact Sheet** short-form explainers: hand-coded Three.js/Remotion picture, a consistent human narrator, licensed or recorded sound, deterministic craft review, and owner-controlled scene and music gates.

This workspace contains only the current new-film standard. Old films, old presets, old dossiers and legacy compatibility paths are intentionally not kept here.

## Non-negotiable standard

1. **Three.js/Remotion picture, no generated pixels.** Frames are assembled in Three.js/Remotion. Human-made CC0/CC-BY textures, HDRIs, glTF models and open-source libraries are allowed with an asset ledger; AI image, video, mesh or other visual-asset generation is not allowed, and unverified assets are rejected. Reuse existing assets/tools before building custom (see `AGENTS.md`, use-the-wheel gate).
2. **One idea, one film.** An ordinary thing, behaving strangely, and the true reason why. Default runtime 45–55 seconds; 60 seconds only when the story earns it.
3. **One consistent human narrator.** Written consent/licence on file, same channel voice across films, no synthetic or placeholder voice in a new film.
4. **Licensed or recorded sound.** Music, ambience and foley come from licensed or recorded sources, with a licence ledger and a human listening gate. No AI audio and no synth-only bed by default.
5. **Owner music choice up front.** Before scenes are built, prepare 3–5 licensed candidates with exact source sections, matched demos and a choice sheet. The owner chooses; only the chosen track enters the final ledger.
6. **One scene at a time.** Lock the global kit, split the film into 5–12 second blocks, build one scene, deliver its review package, and wait for the owner to mark it `APPROVED_LOCKED` before starting the next.
7. **Craft review is evidence, not decoration.** Use the deterministic modules in `templates/threejs/`, run `scripts/craft_review.py` packets per scene and on the final film, and use a blind matched A/B for look or feel changes to an approved scene.
8. **The audio master gate is mandatory.** `scripts/finish.py --audio ...` always runs the bounded audio-master loop. Delivery must measure −14 LUFS ±1 and ≤ −1 dBTP on the decoded file.
9. **Verify before calling anything finished.** Preflight must pass; the owner still does the final watch, listen and loop test.
10. **No paid APIs and no hidden shortcuts.** Everything runs locally or on owned hardware. All facts, assets and credits are traceable.

## Standard workflow

```powershell
# 1. Scaffold a new film (draft brief, ledgers, review/music packs, QA folders)
python scripts/new_film.py --project <project-dir> --film-number 5 --title "Clean title" --working-title "Working title"

# 2. Prepare the music selection pack, owner choice and locked global kit
#    (templates/music-review, templates/scene-review, docs/18-20)

# 3. Build one scene at a time, then run the craft review packet
python scripts/craft_review.py --video review/scene-01/scene-01.mp4 --out review/scene-01/craft-review --brief "<one sentence>" --camera-note "<camera>" --shots <timeline.json>

# 4. Open the local Review-UI (Phase 1) for structured scene controls, preview, versioning, chunk render and QA refresh
node review-ui/server.cjs --project <project-dir> --port 5180

# 5. Sound craft and final finish (finish always runs the audio master gate when --audio is supplied)
python scripts/sound_craft.py --cues audio/review/cues.json --json audio/review/sound_craft.json
python scripts/finish.py --in out/raw/clean.mp4 --audio public/mix.wav --out out/film.mp4 --preset presets/look-new-standard.json --report audio/review/finish-report.json

# 6. Full-film craft review, then preflight
python scripts/craft_review.py --video out/film.mp4 --out qa/craft-review --brief "<one sentence>" --camera-note "<camera>" --shots <timeline.json>
python scripts/validate_film.py --brief <project-dir>/film-brief.json --ledger <project-dir>/sound-licence-ledger.csv --project <project-dir>
```

Use `node review-ui/server.cjs --help` for the Review-UI options. It is local-only, has no paid API dependencies, serves the structured scene editor from `templates/review-ui/`, saves versioned `review/scene-config.json` snapshots, renders only changed scene chunks through a cache, refreshes QA, supports revert, and writes `review/audit-log.jsonl`.

## Laptop setup (shared runtime assets)

Runtime picture assets (GLBs, textures, HDR lightmaps, cloth cache) are **shared by every film** at
repo-root `public/assets/` and are gitignored like `node_modules/` — never inside a project folder.
The committed root `assets-manifest.json` records every file's SHA-256, size and origin. On any
clone or laptop switch, run from the repo root **without `--verify-only` first**:

```powershell
git pull origin new-film
python scripts/fetch_assets.py   # adopts old projects/<film>/public/assets/ into root first, then downloads/verifies
```

Restore moves hash-matching legacy per-project copies (including non-downloadable derived bake
outputs) into root, downloads/rebuilds the rest (108 Poly Haven URLs + 15 cloth resizes; 123 files
/ 138 MB), and reports the 12 derived outputs with their repo-relative `bake/` rebuild recipes.
`python scripts/fetch_assets.py --verify-only` checks only; if run on an old laptop before restore
it will report legacy files as missing. On each laptop add `Config.setPublicDir('../../public');`
to the local gitignored `projects/remotion/remotion.config.ts` (or pass `--public-dir=..\..\public`)
so Remotion resolves `staticFile('assets/...')` from the shared root. Full details:
`AGENTS.md` step 3, `docs/18-new-film-playbook.md`, `public/README.md`, and
`research/2026-12-31-realistic-picture-pipeline-reuse.md` §1.1.

**New downloads/bakes follow the same shared rule:** put any new runtime asset in root
`public/assets/<namespace>/...` (never in a project folder), append its entry (`path`, `bytes`,
`sha256`, `origin` = `url` / `polyhaven-resize` / `derived` + `recipe_doc`) to root
`assets-manifest.json`, run `python scripts/fetch_assets.py --verify-only` (it warns about
unlisted files), and commit the manifest + licence ledger row only — then every laptop restores
it automatically and every film can use it via `staticFile('assets/...')`.

## Workspace map

| Path | Purpose |
|---|---|
| `docs/` | Current canonical guides (start with `docs/18-new-film-playbook.md`, `19`, `20`, `21`) |
| `scripts/` | Python build, review, audio, finishing and validation tools; `review-ui/server.cjs` is the local Review-UI server |
| `templates/new-film/` | Scaffold templates: brief, ledgers, checklist, cue sheet |
| `templates/scene-review/`, `templates/music-review/` | Owner review and music-selection templates |
| `templates/threejs/` | Clean-room deterministic Three.js/Remotion craft modules |
| `templates/review-ui/` | Structured Review-UI scene-config template |
| `presets/look-new-standard.json` | Default new-film finishing preset |
| `examples/the-last-match/` | Runnable 10 s example shot (brief, cues, references) + `scripts/check_scene.py` one-command check loop; start agents at `AGENTS.md` |
| `skills/` | Agent skills for research, scripting, direction, sound, finishing and UI QA |
| `research/` | Current research records; old dossiers are not kept |
| `projects/remotion/` | Remotion toolchain (packages and config; old film content removed) |
| `public/assets/` | Shared gitignored runtime picture kit for all films; restored with `scripts/fetch_assets.py` from root `assets-manifest.json` (never committed) |

## Core documents

- [`docs/18-new-film-playbook.md`](docs/18-new-film-playbook.md) — format, sound, voice, metadata and workflow gates
- [`docs/19-scene-by-scene-review.md`](docs/19-scene-by-scene-review.md) — sequential owner scene review
- [`docs/20-music-selection-and-review.md`](docs/20-music-selection-and-review.md) — music pack and owner listening gate
- [`docs/21-craft-rules.md`](docs/21-craft-rules.md) — craft modules, review tools and audio master gate

## House rules for agents

- Read `docs/18`–`21` and the relevant skill before changing a film.
- Never edit or approve a locked scene without recording the reason; only the owner marks `APPROVED_LOCKED`.
- Never invent facts, licences, audition scores or owner decisions. Placeholders belong only in draft scaffolds.
- Never bypass the audio master gate, the human narrator rule or the scene gate.
- Commit explicit filenames only; do not use `git add -A`.
