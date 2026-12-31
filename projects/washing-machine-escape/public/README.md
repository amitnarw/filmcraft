# public/

`assets/` here holds the runtime picture kit (GLBs, textures, HDR lightmaps, cloth cache).
It is **gitignored** — 222 MB of CC0/CC-BY downloads and local Blender bake outputs — and is
restored/verified from the committed manifest at `../assets-manifest.json`:

```powershell
# from the repo root
python scripts/fetch_assets.py --film washing-machine-escape
```

Or from the project folder: `npm run assets` (`npm run assets:verify` to check only).
See `../README.md` for what downloads automatically vs. which derived outputs print a `bake/`
rebuild recipe. Never commit `public/assets/`; commit the manifest + ledger instead.
