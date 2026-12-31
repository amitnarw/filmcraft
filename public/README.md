# public/

`assets/` here is the **shared Filmcraft runtime picture kit** (GLBs, textures, HDR
lightmaps, cloth cache) used by every film, not just Film 001. It is **gitignored** —
222 MB of CC0/CC-BY downloads and local Blender bake outputs — and is restored/verified
from the committed root manifest `../assets-manifest.json`:

```powershell
# from the repo root
python scripts/fetch_assets.py
python scripts/fetch_assets.py --verify-only
```

`scripts/render-scene.cjs` passes `--public-dir=<repo>/public` to Remotion, and the
gitignored local `projects/remotion/remotion.config.ts` sets `Config.setPublicDir('../../public')`
(add it there on each laptop). Films keep using `staticFile('assets/...')` unchanged. **New
downloads/bakes belong here too**, under `assets/<namespace>/...`, added to the root
`assets-manifest.json` (run `python scripts/fetch_assets.py --verify-only`; it warns about
unlisted files) so every film/laptop shares them the same way. See
`../assets-manifest.json` and `projects/washing-machine-escape/README.md` for what
downloads automatically vs. which derived outputs print a `bake/` rebuild recipe.
Never commit `public/assets/`; commit the manifest + ledger instead.
