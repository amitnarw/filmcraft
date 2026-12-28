# 16 — Remotion/toolchain advisory check

Run this check whenever the Remotion packages, Node/npm or the render environment changes, and before relying on a new `projects/remotion/` setup for production.

## Commands

```powershell
cd D:\amit\filmcraft\projects\remotion
node --version
npm --version
npm ls remotion @remotion/cli @remotion/renderer @remotion/bundler @remotion/three --depth=0
npm audit --json
npx tsc --noEmit
```

## Rules

- Keep all `@remotion/*` packages on the same version. Do not mix bundler, renderer and CLI versions.
- Review `npm audit` results before a production render; if a fix requires a version bump, update all Remotion packages together and re-run the type check and a one-frame smoke render.
- `remotion.config.ts` keeps the OpenGL backend on `angle`; do not switch to software rendering for final output.
- Do not commit `node_modules/` or project-specific render outputs.
- This workspace keeps the shared toolchain only. Old compositions and film outputs are not part of this repo.

## Current known stack

See `projects/remotion/package.json` for exact versions. The ffmpeg/ffprobe fallback is the Remotion compositor binary under `node_modules/@remotion/compositor-win32-x64-msvc/` or `ffmpeg` on `PATH`. Python finishing/QА requires `numpy`, `scipy`, `Pillow` (and `soundfile` where used by audio scripts).
