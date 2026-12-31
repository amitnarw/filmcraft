# Filmcraft — agent guide

Local-first studio for Contact Sheet shorts: Three.js/Remotion picture, one
consistent human narrator, licensed/recorded sound, owner scene/music gates.
Non-negotiables live in `README.md`; principles in `docs/00`; visual language
in `docs/03`; tools in `docs/06`; craft rules in `docs/18`–`21`;
Review-UI/cache behaviour in `docs/22`.

## Start here (mandatory before planning or editing a film)

1. **Read the rules:** `README.md`, `docs/00-principles.md`,
   `docs/03-visual-language.md`, `docs/06-tools-landscape-2026.md`, the
   relevant docs in `docs/18`–`22`, and the relevant skill files under
   `skills/*/SKILL.md` (`ordinary-mystery-short` always; `director-pass` and
   `anti-slop-audit` for picture work). For a realistic picture (sourced
   CC0/CC-BY kit, path-traced light bake, physical cloth) also read
   `research/2026-12-31-realistic-picture-pipeline-reuse.md` (reusable recipe)
   and its evidence `research/2026-12-30-realistic-picture-assets-bake-cloth/`
   + `research/2026-12-31-film001-v5-locks-and-fixes/`.
2. **Read the project:** its `film-brief.md` / `film-brief.json`, `research/`,
   review notes and current verdicts. The current active film is
   `projects/washing-machine-escape/`. (There is no runnable example under
   `examples/`; it was removed.)
3. **Restore shared runtime assets (like `npm install`):** repo-root `public/assets/` is never
   committed to git and is shared by every film. On any clone or laptop switch run
   `git pull origin new-film`, then `python scripts/fetch_assets.py` **without `--verify-only`
   first** — restore adopts hash-matching legacy `projects/<film>/public/assets/` copies
   (including derived outputs) into root `public/assets/` and removes the empty legacy folder,
   then downloads/verifies the rest from the committed root `assets-manifest.json` (idempotent:
   SHA-256 verified; upstream CC0 files download and resized textures rebuild; derived bake
   outputs print their repo-relative `bake/` rebuild recipe or come from the film transfer kit).
   `--verify-only` only checks and reports legacy files as missing. On each laptop add
   `Config.setPublicDir('../../public');` to the gitignored local
   `projects/remotion/remotion.config.ts` (or pass `--public-dir=..\..\public`). Never commit
   heavy assets/zips; commit the small manifest + ledger instead.
   **New assets are shared too:** download/bake any new runtime asset into root
   `public/assets/<namespace>/...` (never `projects/<film>/public/...`), append its entry to root
   `assets-manifest.json` (`path`, `bytes`, `sha256`, `origin` = `url` / `polyhaven-resize` /
   `derived` + `recipe_doc`), run `python scripts/fetch_assets.py --verify-only`, and commit the
   manifest + licence ledger row only. Every laptop's next restore picks it up automatically and
   all films use it via `staticFile('assets/...')`; `--verify-only` warns about unlisted files
   under `public/assets/` that are not yet in the manifest.
4. **Use-the-wheel gate:** before building any custom object, asset, lighting
   rig, physics solver or post effect, record the reuse check in
   `projects/<film>/research/approach-<topic>.md`: existing project code/assets
   checked, free CC0/CC-BY candidates checked, open-source tools/libraries
   checked, what was chosen, its licence/provenance and why. No approach note,
   no custom build.
5. **Reuse and assets:** Three.js/Remotion is the renderer. Human-made CC0/CC-BY
   textures, HDRIs, glTF models and open-source libraries are allowed with
   asset-ledger rows (source URL, creator, licence, commercial use, changes).
   AI-generated images, video or meshes are forbidden; unverified assets are
   rejected. Free assets first; paid assets or tools only with explicit owner
   approval. Deterministic offline bakes sampled by Three.js are allowed; no
   TAA, velocity reprojection blur, SSR, SSGI or other history-dependent
   realtime tricks.
6. **Claims and evidence:** every factual claim needs its ledger row before
   scripting; craft review is evidence, never decoration; the owner's eye and
   ear are final.

## Project check commands

Use the active project's documented render command (for this film, renders run
from `projects/remotion` because `remotion.config.ts` selects ANGLE; see
`projects/washing-machine-escape/review/scene-01-escape-hook/NOTES.md` and the
Review-UI render config). `scripts/check_scene.py --project <project-dir>`
applies only where a project supplies `cues.json` and a `render_command`.

Editing source, shader or asset files listed in `cache_inputs`
(`review/render-config.json`) automatically invalidates the Review-UI
render cache — no config change needed to force a fresh preview.
`render.dirty_note` edits alone do not.

## Revise loop

1. **Inspect the render** — compare the biggest visible gap against the brief,
   references and, for lighting, the path-traced target; inspect enlarged
   crops, not just the contact sheet.
2. **Fix one visible issue** — the biggest difference you can name.
3. **Re-render and compare** — verify with stills and, where motion matters, a
   clip before packaging. Repeat.

## Gates (preserve)

- Scenes are built and reviewed **one at a time**. Only the owner marks
  `APPROVED_LOCKED` in `review/review-log.csv`. **Never edit a locked
  scene's config or source**; if it must change, that is an owner-recorded
  reopen (`CHANGES_REQUESTED`/`REOPENED`) first, and look/feel changes to
  an approved scene need a blind matched A/B.
- Never bypass the audio-master gate (`scripts/finish.py --audio`), the
  human-narrator rule, or the owner music choice. Never invent facts,
  licences, audition scores or owner decisions.
- Never call a stock/simple placeholder "realistic" or "locked"; name known
  limits in the scene notes.
- Commit explicit filenames only; never `git add -A`.
