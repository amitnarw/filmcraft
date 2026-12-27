# Remotion advisory check — 25 Dec 2026

Run in `C:\Users\Narwal\Desktop\projects\remotion` on 25 Dec 2026. No dependency changes made.

## Installed

- `remotion@4.0.536`, `@remotion/cli@4.0.536`, `@remotion/renderer@4.0.536` (also other `@remotion/*` packages pinned to 4.0.536).
- Node 22.23.2, npm 10.9.8, Windows 11.

## `npm audit` result

`27` advisories: **2 critical, 12 high, 13 moderate, 0 low**.

Most relevant to the film render chain:

| Package | Severity | Issue | Fix |
|---|---|---|---|
| `cross-spawn` 7.0.6 (via `@remotion/renderer`) | critical | Command/argument injection on Windows when spawning batch files / unquoted args | upgrade Remotion chain |
| `vite` 8.3.0–8.3.6 | critical | Network-exposed dev server RCE | upgrade Vite |
| `@remotion/cli`, `@remotion/renderer`, `@remotion/studio`, `@remotion/studio-server`, `@remotion/media`, `@remotion/studio-protocol`, `@remotion/elevenlabs`, `@remotion/openai-whisper`, `@remotion/codemods` | high | dependency advisories incl. `ws`, `zod` | `@remotion/*` 4.0.551 |
| `ws` 8.x, `zod` <4.6.6, `body-parser` 2.0–2.3.0 | high | DoS/memory issues | via dependency bump |
| `@remotion/bundler`, `@typescript-eslint/*`, `minimatch`, `semver`, `terser`, `fast-uri`, `postcss-selector-parser` | moderate | various | mostly available via non-major bumps |

`npm audit` reports a non-breaking fix path to **`@remotion/*` 4.0.551** (and updated transitive deps). Exact fix availability should be re-checked before upgrading.

## Recommendation before rendering Film 003

1. Bump **all `@remotion/*` packages together** from 4.0.536 to 4.0.551 in `projects/remotion/package.json` and the Film 003 project (`power-bill`), then `npm install` and `npm audit` again.
2. Do not mix Remotion versions (the bundler/renderer/cli must match). Keep `@remotion/three` / `@remotion/media` / `@remotion/fonts` / `@remotion/zod-types` on the same version.
3. Run a one-frame smoke render (`remotion still` on a simple composition) plus the existing QA scripts before the full rebuild render.
4. The current `projects/remotion` working tree already has unrelated user modifications; do not commit or reset them. This check did not change any package file.

Command used:

```powershell
cd C:\Users\Narwal\Desktop\projects\remotion
npm ls @remotion/cli @remotion/renderer remotion --depth=0
npm audit --json
```
