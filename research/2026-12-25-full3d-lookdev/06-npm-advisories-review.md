# Remaining npm advisories review — Remotion root (25 Dec 2026)

Read-only review of `C:\Users\Narwal\Desktop\projects\remotion` after the Remotion 4.0.551 bump. No `package.json` / `package-lock.json` edits, no `npm install`, no `npm audit fix` applied, and no source files touched. Only temp files under `C:\Users\Narwal\AppData\Local\Temp\opencode\` and this report were written.

- Date/time: 2026-12-25 18:05 +05:30
- Environment: Node v22.23.2, npm 10.9.8, Windows 11
- State verified: all 9 `@remotion/*` packages at **4.0.551**; `@types/react` and `@types/react-dom` both exact **19.2.7**; root `zod` exact **4.5.4**; `vite` spec `^8.3.4` (installed 8.3.4)
- Context checked: `Filmcraft/docs/16-remotion-advisory-check.md`, `Filmcraft/docs/07-production-log.md`, `Filmcraft/research/2026-12-25-remotion-bump/00-README.md`
- Root working tree already had unrelated user modifications/untracked folders before this review; they were not touched. `git status --short -- package.json package-lock.json` still shows only the pre-existing 4.0.551 bump modifications.

## 1. Summary

`npm audit --json` reports **8 vulnerable packages**: **2 critical, 2 high, 4 moderate, 0 low**.

`npm audit --omit=dev --json` reports **7**: **1 critical, 2 high, 4 moderate** (only direct devDependency `vite` drops out).

| Severity | Total packages | In `--omit=dev` (prod graph) | Excluded by `--omit=dev` |
|---|---:|---:|---:|
| Critical | 2 | 1 (`cross-spawn`) | 1 (`vite`) |
| High | 2 | 2 (`body-parser`, `zod`) | 0 |
| Moderate | 4 | 4 | 0 |
| **Total** | **8** | **7** | **1** |

Notes on counting:
- npm counts **vulnerable packages**, not GHSA records. The 8 packages contain **13 GHSA records** (cross-spawn has 3; fast-uri has 4, including two low-severity records rolled up into fast-uri's moderate package severity; the other six packages have 1 each). npm's metadata still reports `low: 0` because no package has low overall severity.
- `npm audit` output lists GHSA IDs only; **no CVE identifiers were included** in this audit output, so none are asserted here.

Actual role vs npm prod/dev classification:
- **Dev-server-only (devDependency, excluded by `--omit=dev`):** `vite` (1 package).
- **Server/runtime direct:** `body-parser` (Express API server), `zod` (root direct dependency used by generator/AI SDK/server schemas).
- **Render-time / Windows spawn path:** `cross-spawn` (also in dev via eslint; prod graph through `@remotion/renderer` and `@react-three/drei`).
- **Build/bundle-time only (still in prod graph because `@remotion/cli`/`@remotion/bundler` are listed in `dependencies`):** `fast-uri`, `postcss-selector-parser`, `semver`, `terser`.

After the 4.0.551 bump the audit dropped from 27 to 8. The Remotion-chain advisories (`ws`, Remotion workspace/protocol/cli packages, etc.) are gone; what remains is cross-spawn via Remotion's `execa@5.1.1` plus webpack/css-loader/Babel transitive packages, and the repo's own `vite`, `zod`, and `express`/`body-parser` pins.

`fixAvailable` in `npm audit --json`:
- `true` for `body-parser`, `cross-spawn`, `fast-uri`, `postcss-selector-parser`, `semver`, `terser`, `vite`.
- Object for `zod`: `{ "name": "zod", "version": "4.6.7", "isSemVerMajor": false }`, but because root pins `"zod": "4.5.4"` exactly, readable audit says only `npm audit fix --force` fixes it ("Will install zod@4.6.7, which is outside the stated dependency range"). A non-force `npm audit fix --dry-run` did **not** propose changing `zod`.

## 2. Advisory list and fixes

### 2.1 Package-level detail

| Package | Package severity | Installed | Audit vulnerable range | Direct / transitive | Path from root (representative; single hoisted node where noted) | Fix available |
|---|---:|---:|---|---|---|---|
| `body-parser` | high | 2.3.0 | `2.0.0 - 2.3.0` | transitive | root -> `express@5.3.0` (direct prod dep) -> `body-parser@2.3.0` | fixed in >=2.4.0; `npm audit fix` (dry-run: `body-parser 2.3.0 => 2.4.0`) |
| `cross-spawn` | critical | 7.0.6 | `7.0.0 - 7.1.0` | transitive | root -> `@remotion/renderer@4.0.551` -> `execa@5.1.1` -> `cross-spawn@7.0.6`; root -> `@react-three/drei@10.7.9` -> `cross-env@7.0.3` -> `cross-spawn`; root -> `eslint@9.39.5` (dev) -> `cross-spawn` (deduped at `node_modules/cross-spawn`) | fixed in >=7.1.1 (audit aggregate range 7.0.0-7.1.0); `npm audit fix` (dry-run: `7.0.6 => 7.1.2`) |
| `fast-uri` | moderate | 3.1.8 | `3.0.0 - 3.1.8` | transitive | root -> `@remotion/bundler@4.0.551` -> `webpack@5.105.0` -> `schema-utils@4.6.0` -> `ajv-formats@3.0.1` / `ajv@8.20.0` -> `fast-uri@3.1.8` (also via `terser-webpack-plugin@5.6.1` -> `schema-utils`) | fixed in >=3.1.9; `npm audit fix` (dry-run: `3.1.8 => 3.1.9`) |
| `postcss-selector-parser` | moderate | 7.1.6 | `7.0.0 - 7.1.7` | transitive | root -> `@remotion/bundler@4.0.551` -> `css-loader@7.1.4` -> `postcss-modules-local-by-default@4.2.0` / `postcss-modules-scope@3.2.1` -> `postcss-selector-parser@7.1.6` | fixed in >=7.1.8; `npm audit fix` (dry-run: `7.1.6 => 7.2.1`) |
| `semver` | moderate | 6.3.1 (two nested copies) | `6.0.0 - 6.3.1` | transitive | root -> `@remotion/cli@4.0.551` -> `@remotion/studio-server@4.0.551` -> `@svgr/core@8.1.0` -> `@babel/core@7.29.7` -> `semver@6.3.1` (nested at `node_modules/@babel/core/node_modules/semver` and `node_modules/@babel/helper-compilation-targets/node_modules/semver`; hoisted `semver@7.8.6` is not affected) | fixed in >=6.3.2; `npm audit fix` (dry-run: `6.3.1 => 6.3.2` for both copies) |
| `terser` | moderate | 5.51.2 | `5.0.0 - 5.51.2` | transitive | root -> `@remotion/bundler@4.0.551` -> `webpack@5.105.0` -> `terser-webpack-plugin@5.6.1` -> `terser@5.51.2`; also `peerOptional` of `vite@8.3.4` (dev) | fixed in >=5.51.3; `npm audit fix` (dry-run: `5.51.2 => 5.51.4`) |
| `vite` | critical | 8.3.4 | `8.3.0 - 8.3.6` | **direct** (devDependency) | root -> `vite@8.3.4`; peer of `@tailwindcss/vite@4.3.3` and `@vitejs/plugin-react@6.1.2` (both dev) | fixed in >=8.3.7; `npm audit fix` (dry-run: `8.3.4 => 8.4.6`, allowed by spec `^8.3.4`) |
| `zod` | high | 4.5.4 | `<4.6.6` | **direct** (dependency, exact pin `"4.5.4"`) | root -> `zod@4.5.4` (root `node_modules/zod`); peer/usage by `ai@7.0.143`, `@ai-sdk/anthropic@4.0.82`, `@ai-sdk/google@4.0.99`, `@ai-sdk/openai@4.0.96`, `@ai-sdk/provider-utils@5.0.62`, and dev `eslint-plugin-react-hooks@7.1.1` via `@remotion/eslint-config-flat`. Nested `@remotion/*` copies (e.g. `@remotion/studio-protocol@4.0.551`, `@remotion/studio@4.0.551`) are already `zod@4.6.7` and are not flagged. | fixed in >=4.6.6; audit fixAvailable `zod@4.6.7`, `isSemVerMajor: false`, but **only via `npm audit fix --force`** because it is outside the exact `4.5.4` pin. Non-force `npm audit fix` leaves zod alone. |

### 2.2 Exact GHSA records (quoted from `npm audit --json`)

| Package / GHSA (source) | GHSA severity | Advisory title | Vulnerable range | CWE | CVSS (as reported) |
|---|---|---|---|---|---|
| `body-parser` / GHSA-27r3-jxmh-p828 (1243074) | high | "body-parser vulnerable to Denial of Service via trailing bytes after a compressed request body" | `>=2.0.0 <2.4.0` | CWE-248 | 7.5 — `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H` |
| `cross-spawn` / GHSA-ghv9-86vm-4v8m (1250823) | critical | "cross-spawn: Command injection on Windows when spawning batch files" | `>=7.0.0 <7.1.0` | CWE-78 | 0 (vector null in audit output) |
| `cross-spawn` / GHSA-m6qr-m48x-3xhh (1251546) | high | "cross-spawn: Argument injection on Windows via backslashes before a double quote" | `>=7.0.4 <7.1.0` | CWE-88 | 0 (vector null in audit output) |
| `cross-spawn` / GHSA-w3gc-668g-rf8f (1251581) | high | "cross-spawn: Command injection on Windows when the command is not a plain program name or path" | `>=7.0.0 <7.1.1` | CWE-78 | 8.1 — `CVSS:3.1/AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:H` |
| `fast-uri` / GHSA-w74x-v6f9-j3xg (1243098) | moderate | "fast-uri vulnerable to URI scheme spoofing via percent-encoded scheme decoding" | `>=3.0.0 <3.1.9` | CWE-172, CWE-180 | 6.1 — `CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N` |
| `fast-uri` / GHSA-xhq7-xmqj-769h (1243101) | low | "fast-uri vulnerable to improper path equivalence in relative reference normalization" | `>=3.0.0 <3.1.9` | CWE-41 | 3.7 — `CVSS:3.1/AV:N/AC:H/PR:N/UI:N/S:U/C:N/I:L/A:N` |
| `fast-uri` / GHSA-wjr9-j795-jxcr (1243104) | moderate | "fast-uri vulnerable to host confusion via unchecked WHATWG host canonicalization" | `>=3.1.3 <3.1.9` | CWE-20, CWE-436 | 4.8 — `CVSS:3.1/AV:N/AC:H/PR:N/UI:N/S:U/C:L/I:L/A:N` |
| `fast-uri` / GHSA-333x-w4r6-6crp (1243107) | low | "fast-uri vulnerable to scheme injection via an unescaped first-segment colon in suffix references" | `>=3.0.0 <3.1.9` | CWE-41, CWE-116 | 3.7 — `CVSS:3.1/AV:N/AC:H/PR:N/UI:N/S:U/C:N/I:L/A:N` |
| `postcss-selector-parser` / GHSA-67xj-gfww-g738 (1254466) | moderate | "postcss-selector-parser: Quadratic complexity in selector parsing allows CPU exhaustion" | `>=7.0.0 <7.1.8` | CWE-407, CWE-1333 | 5.9 — `CVSS:3.1/AV:N/AC:H/PR:N/UI:N/S:U/C:N/I:N/A:H` |
| `semver` / GHSA-rfgr-cjwv-66j6 (1253089) | moderate | "node-semver has Regular Expression Denial of Service (ReDoS) in range parsing" | `>=6.0.0 <6.3.2` | CWE-400, CWE-770 | 6.2 — `CVSS:3.1/AV:L/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H` |
| `terser` / GHSA-6jpm-p5cq-9q44 (1251040) | moderate | "Terser: Input sourcemap sourcesContent leaks, revealing input source code" | `>=5.0.0 <5.51.3` | CWE-540 | 5.3 — `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N` |
| `vite` / GHSA-p4f5-76q4-ffq7 (1253290) | critical | "Vite: Network-exposed development server permits remote code execution" | `>=8.3.0 <8.3.7` | CWE-116 | 0 (vector null in audit output) |
| `zod` / GHSA-mrhx-c7xc-m3w5 (1243066) | high | "Zod can exhaust memory while validating oversized constrained collections" | `<4.6.6` | CWE-770 | 7.5 — `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H` |

### 2.3 What non-force `npm audit fix --dry-run` proposed (not applied)

Dry-run summary: `added 102, removed 1, changed 13` (metadata in the dry-run audit block still describes the current pre-fix tree; the change list is what it would apply):

- Fixes: `cross-spawn 7.0.6 => 7.1.2`, `body-parser 2.3.0 => 2.4.0`, `fast-uri 3.1.8 => 3.1.9`, `postcss-selector-parser 7.1.6 => 7.2.1`, `terser 5.51.2 => 5.51.4`, `vite 8.3.4 => 8.4.6`, `semver 6.3.1 => 6.3.2` (both nested copies).
- Collateral changes in the same resolution: `rolldown 1.2.14 => 1.6.0`, `postcss 8.5.30 => 8.5.35`, `source-map-js 1.2.2 => 1.3.0`, `@rolldown/binding-win32-x64-msvc 1.2.14 => 1.6.0`, `@oxc-project/types 0.154.0 => 0.164.0`, remove `cssesc 3.0.0`, and add platform/optional binding entries (including `@rspack/binding-*`, `lightningcss-*`, `@rolldown/binding-*`, `@esbuild/*`, etc.).
- It does **not** change `zod` (still 4.5.4 pinned).

## 3. Risk assessment for Film 003 release

### Deliverable reality

- The Film 003 v4 deliverable is the rendered video (Three.js scenes + Playwright/Chrome capture + bundled ffmpeg). The MP4 contains no npm package, server, or JS runtime, so **none of these 8 advisories can change or contaminate the rendered video/upload itself**. They are risks in the repo/tooling that produces it and in the existing Root app if run or published.
- Current local exposure is limited by how the project is run: `server/index.ts` binds Express to `127.0.0.1:5178` (`app.listen(PORT, "127.0.0.1", ...)`), and `ui/vite.config.ts` sets port 5177/proxy to localhost without a `server.host` override (Vite default is local). So the server-DoS (`body-parser`) and Vite RCE issues are not internet-exposed in the default local workflow. That mitigates practical risk; it does not remove the advisories.
- The one directly relevant to the Windows render workflow is `cross-spawn` 7.0.6: Remotion's `@remotion/renderer@4.0.551` still pulls `execa@5.1.1 -> cross-spawn@7.0.6`, and the advisories are Windows command/argument injection when spawning batch files/commands. Local renders invoke trusted project scripts, so exploitability is low in this workflow, but it is the right package to fix first on a Windows host.

### 3.1 Uploading the Film 003 video (YouTube/deliverable only)

- **Verdict: none of the 8 advisories block uploading/releasing the video.** The encoded MP4 is independent of the dependency tree; if the video was rendered from trusted local scripts, there is no new exposure in the uploaded file.
- Remaining hygiene while finishing Film 003 locally: keep the API server on `127.0.0.1`, do not run Vite with `--host`/expose port 5177 to a network, and don't feed untrusted payloads/commands through the local server/generator/render scripts. `cross-spawn` is the desktop-render-path advisory to prioritize if any non-essential dependency work is done before the render.
- Acceptable known risk for upload-only: yes, as a documented risk with local-only mitigations. It is **not** a fix for the repo.

### 3.2 Publishing the repo / code (Root repo app + Remotion project)

- **Verdict: fix all 8 before public release of the repo/code (or before shipping the existing Root app/server to any untrusted network/user).** A published source repo with this lockfile installs known-vulnerable versions; users running `npm install`, `npm run dev`/`ui`, the server, or the generator would inherit them. Source-only publication without `node_modules` still reproduces them through the committed lockfile.
- Priority order before public code release:
  1. **`cross-spawn` (critical, 3 GHSAs, Windows command/argument injection)** - present in the renderer/CLI chain and prod graph; non-breaking fix (`7.1.2`).
  2. **`vite` (critical, network-exposed dev-server RCE)** - dev-only and currently localhost-bound, but non-breaking fix (`8.4.6` via `^8.3.4`; minimum fixed `8.3.7`) and relevant to anyone running the UI dev server.
  3. **`body-parser` (high, DoS on compressed request bodies)** - Express server runtime; localhost-bound today, but trivial transitive fix (`2.4.0` via `express`'s `^2.3.0`).
  4. **`zod` (high, memory exhaustion on oversized constrained collections)** - direct runtime/generator/AI-SDK dependency; requires an explicit exact-pin bump to `4.6.7` (outside the current `"zod": "4.5.4"` pin) and verification. Note that Remotion's nested studio/protocol/media packages already use `zod@4.6.7`; bumping root likely also removes the known non-fatal `@remotion/zod-types` wants `zod@4.6.7` warning, but must be tested.
  5. **Four moderate build/bundler transitives** (`fast-uri`, `postcss-selector-parser`, `semver`, `terser`) - low practical exploitability in a local build pipeline, but non-breaking fixes exist and should go in before publishing.

### 3.3 Existing Root app vs dev/build tooling

| Package | Affects existing Root app? | Component / exposure |
|---|---|---|
| `body-parser` | Yes - server runtime (local Express API) | `server/index.ts` on `127.0.0.1:5178`; untrusted HTTP body parsing is the trigger |
| `zod` | Yes - app/generator runtime | Root direct schema dependency across `src/generator`, server/API validation, and AI SDK peers; untrusted oversized schema input is the trigger |
| `cross-spawn` | Yes - render/CLI path + dev lint | `@remotion/renderer` -> `execa`; `@react-three/drei` -> `cross-env`; also `eslint` (dev). Windows batch/argument spawning is the trigger |
| `fast-uri` | Build/bundle only | `@remotion/bundler` -> `webpack` -> `schema-utils`/`ajv` |
| `postcss-selector-parser` | Build/bundle only | `@remotion/bundler` -> `css-loader` -> postcss-modules plugins |
| `semver` | Build/studio-tooling only | `@remotion/cli` -> `@remotion/studio-server` -> `@svgr/core` -> `@babel/core` -> `semver@6.3.1` |
| `terser` | Build/bundle only | `@remotion/bundler` -> `webpack` -> `terser-webpack-plugin`; also Vite peerOptional (dev) |
| `vite` | Dev server / UI build only (devDependency) | `npm run ui` (`vite --config ui/vite.config.ts`) and `ui:build`; not part of Express API or rendered film |

## 4. Recommended remediation options (NOT applied - for owner approval)

Constraints to preserve: exact `@types/react@19.2.7` and `@types/react-dom@19.2.7` (the earlier ERESOLVE blocker), all 9 `@remotion/*` packages at `4.0.551` (keep bundler/renderer exact; others caret), no unrelated root repo changes, no commit/reset of existing user modifications. Back up `package.json` and `package-lock.json` before any install (as was done for the bump attempts) and re-run the smoke render after any dependency change.

### Option A (recommended before public repo/code release): `npm audit fix` (non-force) + explicit zod bump

1. **Transitive non-breaking fixes:** run `npm audit fix` (no `--force`, no `--legacy-peer-deps`).
   - Expected from the read-only dry run: fixes 7 of 8 packages (`cross-spawn`, `body-parser`, `fast-uri`, `postcss-selector-parser`, `semver` x2, `terser`, `vite`), reaching versions listed in section 2.1 / 2.3.
   - Risk: not just security patches - dry-run shows `vite` minor bump `8.3.4 -> 8.4.6`, `rolldown 1.2.14 -> 1.6.0`, `postcss 8.5.30 -> 8.5.35`, `source-map-js 1.2.2 -> 1.3.0`, removal of `cssesc`, and ~102 added optional/platform binding entries. This can change UI, Vite, or Remotion bundling behavior; lockfile diff will be large on top of the existing 4.0.551 lockfile diff. Re-verify with `npx tsc --noEmit`, tests, UI build/first-frame smoke, and a one-frame Remotion smoke render.
2. **Zod explicit bump (owner decision):** `npm install zod@4.6.7 --save-exact`.
   - This replaces the exact `4.5.4` pin in `package.json` deliberately, instead of relying on `npm audit fix --force`.
   - Risk: minor version bump (4.5.4 -> 4.6.7) in a direct runtime dependency could change generator/schema validation or AI SDK integration behavior; however Remotion's own nested packages already pin 4.6.7 and the earlier `@remotion/zod-types` version warning points at 4.6.7. Run typecheck, tests, a generator dry/unit pass, and the smoke render before accepting.
   - Avoid `npm audit fix --force` as the zod route: it bypasses the exact-pin constraint implicitly and may apply outside-range changes less controllably.
3. Expected end state: 0 vulnerabilities from `npm audit` (re-check; new advisories may appear), clean `npm ls --depth=0`, Remotion still 4.0.551, both `@types/react*` still 19.2.7.

### Option B (narrower churn, more manual): targeted updates / overrides for the 7 non-zod packages + explicit zod

- Try `npm update --dry-run cross-spawn body-parser fast-uri postcss-selector-parser semver terser vite` (all current specs allow the fixed versions: `^2.3.0` -> 2.4.0, `^7.0.1`/`^7.0.6` -> 7.1.2, `^3.0.1` -> 3.1.9, `^7.0.0` -> 7.2.1, `^6.3.1` -> 6.3.2, `^5.31.1` -> 5.51.4, `^8.3.4` -> 8.4.6), then apply if the dry run is acceptable; optionally `overrides` in `package.json` for transitive pins. Then `npm install zod@4.6.7 --save-exact`.
   - Risk: overrides diverge from Remotion's tested dependency ranges and create future maintenance; npm may still re-resolve parts of the tree. Benefit: may avoid the 102 optional-binding additions and unrelated rolldown/postcss changes seen in `npm audit fix --dry-run`. Verify the dry run before applying.

### Option C (upload-only / defer code changes): accepted risk register, no package edits now

- For uploading Film 003 only, keep the current 4.0.551 tree, do not expose the local API/Vite servers beyond `127.0.0.1`, use only trusted local inputs, and record these 8 advisories as known/deferred. Do **not** publish the repo/code in this state.
- Risk: local Windows render/CLI still runs vulnerable `cross-spawn` 7.0.6; dev server remains vulnerable if accidentally network-exposed; repo remains non-compliant for public release. This is a release scoping decision, not a remediation.

### Not recommended

- `npm audit fix --force` as a blanket command: forces the zod bump outside the exact pin, less controlled than Option A step 2.
- `--legacy-peer-deps` / `--force` on install: not needed; risks reintroducing peer mismatch around `@types/react*` that blocked the first bump attempt.
- Changing pinned `@types/react` / `@types/react-dom` away from matching 19.2.7: unnecessary for any fix here.

## 5. Verification commands (after an approved change, or to re-check current state read-only)

```powershell
cd C:\Users\Narwal\Desktop\projects\remotion

# Audit (expect 0 vulnerabilities after full remediation; current state: 8 total)
npm audit
npm audit --json
npm audit --omit=dev --json

# Installed versions and tree health
npm ls --depth=0
npm ls body-parser cross-spawn fast-uri postcss-selector-parser semver terser vite zod --all
node -e "for (const p of ['body-parser','cross-spawn','fast-uri','postcss-selector-parser','terser','vite','zod','@remotion/cli','@remotion/renderer','@remotion/bundler','remotion','@types/react','@types/react-dom']) console.log(p, require('./node_modules/'+p+'/package.json').version)"
node -e "for (const p of ['node_modules/@babel/core/node_modules/semver','node_modules/@babel/helper-compilation-targets/node_modules/semver']) console.log(p, require('./'+p+'/package.json').version)"

# Typecheck and smoke render (into non-deliverable folder as used for the 4.0.551 bump)
npx tsc --noEmit
npx tsx power-bill/scripts/still.mts --frames 0 --name remotion-smoke-post-audit --out ../power-bill-v2-animatic/out

# Optional app checks if generator/server deps changed (especially zod or body-parser)
npm test
npm run lint
npm run ui:build

# Confirm no unintended source changes on top of the existing working tree
git status --short
git status --short -- package.json package-lock.json
```

Expected for a clean remediation: `npm audit` reports `found 0 vulnerabilities`; `npm audit --omit=dev` also 0; `npm ls --depth=0` shows no `invalid`/`extraneous` entries; all 9 `@remotion/*` entries remain `4.0.551`; `@types/react@19.2.7` and `@types/react-dom@19.2.7`; root `zod@4.6.7`; smoke still produces a 1080x1920 PNG (and JPG conversion if needed) with exit code 0; `git status` shows only the intended dependency-file changes plus the pre-existing unrelated working-tree items.

## Sources / context notes

- `Filmcraft/docs/16-remotion-advisory-check.md`: initial 4.0.536 check found 27 advisories (2 critical, 12 high, 13 moderate) and recommended bumping all `@remotion/*` together to 4.0.551; also warned not to touch unrelated root working-tree modifications.
- `Filmcraft/research/2026-12-25-remotion-bump/00-README.md`: attempt 1 blocked by `@types/react-dom@19.3.0` peer requiring `@types/react@^19.3.0` while root pinned `19.2.7`; attempt 2 set exact `@types/react-dom@19.2.7` and bumped all 9 Remotion packages to 4.0.551 successfully; smoke render passed; audit fell 27 -> 8 (2 critical, 2 high, 4 moderate).
- `Filmcraft/docs/07-production-log.md` (25 Dec entries): records the 4.0.551 bump, the 8 remaining advisories, and the v4 Film 003 production state; remaining human gates include owner screening/claim sign-off/voice anchor and the 8 npm advisories.
- Raw command artifacts from this read-only review are in `C:\Users\Narwal\AppData\Local\Temp\opencode\remotion-audit.json`, `remotion-audit-prod.json`, `remotion-audit.txt`, `remotion-audit-fix-dry.json`, and `explain-*.txt/json` (temp only; not part of the repo).
