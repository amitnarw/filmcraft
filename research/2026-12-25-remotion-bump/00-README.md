# Remotion 4.0.536 → 4.0.551 bump — 25 Dec 2026

## Status: BLOCKED, rolled back cleanly

The audited Remotion patch bump was attempted in `C:\Users\Narwal\Desktop\projects\remotion` and **rolled back** after `npm install` failed at dependency resolution. No package files remain modified; Remotion stays at **4.0.536**.

## Versions

| Package | Before | After (actual) | Intended |
|---|---|---|---|
| `remotion` | 4.0.536 | 4.0.536 | 4.0.551 |
| `@remotion/cli` | 4.0.536 | 4.0.536 | 4.0.551 |
| `@remotion/renderer` | 4.0.536 | 4.0.536 | 4.0.551 |
| `@remotion/bundler` | 4.0.536 | 4.0.536 | 4.0.551 |
| `@remotion/three` | 4.0.536 | 4.0.536 | 4.0.551 |
| `@remotion/media` | 4.0.536 | 4.0.536 | 4.0.551 |
| `@remotion/fonts` | 4.0.536 | 4.0.536 | 4.0.551 |
| `@remotion/zod-types` | 4.0.536 | 4.0.536 | 4.0.551 |
| `@remotion/eslint-config-flat` | 4.0.536 | 4.0.536 | 4.0.551 |

All 9 entries in root `package.json` were updated to 4.0.551 (preserving `^` vs exact pins; `@remotion/bundler` and `@remotion/renderer` exact).

## Blocker

`npm install --no-audit --no-fund` exited with `ERESOLVE` before modifying `node_modules`:

```
While resolving: @types/react-dom@19.3.0
Found: @types/react@19.2.7
Could not resolve dependency:
peer @types/react@"^19.3.0" from @types/react-dom@19.3.0
Conflicting peer dependency: @types/react@19.3.4
```

Root `package.json` pins `@types/react` to `19.2.7` while `@types/react-dom` is `^19.3.0` (resolves to `19.3.0`), a pre-existing mismatch unrelated to Remotion. No `--legacy-peer-deps`/`--force` fallback was attempted.

## Rollback

- Backup: `C:\Users\Narwal\AppData\Local\Temp\opencode\remotion-bump-backup-20261225-134102\` (`package.json`, `package-lock.json`).
- Restored both files byte-for-byte (SHA-256 matches backup):
  - `package.json`: `0DF67265BAFFC77F140134097E2DD34523398C47D535A916B231342E004E18BB`
  - `package-lock.json`: `B59F6543A42D88EEB8E2D8D057CDA12061E9FD49C0CE8A88CDD7026B2A59A0D7`
- `npm ls @remotion/cli @remotion/renderer remotion @remotion/bundler @remotion/three @remotion/media @remotion/fonts @remotion/zod-types --depth=0` is clean, all at 4.0.536.
- `git status --short` shows no new or changed files from this attempt. No unrelated modifications were touched.

## Audit counts

| When | Total | Critical | High | Moderate | Low |
|---|---:|---:|---:|---:|---:|
| Before | 27 | 2 | 12 | 13 | 0 |
| After rollback (same state) | 27 | 2 | 12 | 13 | 0 |

`npm audit` still reports the original 27 advisories, including the Remotion-chain high advisories and `cross-spawn` critical advisory documented in `Filmcraft/docs/16-remotion-advisory-check.md`. `npm audit fix` was not run.

## Smoke render

Not run: the bump was rolled back, so 4.0.551 was never installed. The existing `power-bill/scripts/still.mts` harness resolves `@remotion/*` from root `node_modules`; running it now would only test the old 4.0.536 stack.

## Next step

1. Separately resolve the pre-existing `@types/react` 19.2.7 vs `@types/react-dom` 19.3.0 peer mismatch (align the two `@types/react*` versions or regenerate the lockfile consistently), with owner approval since it touches dependencies outside Remotion.
2. Re-apply the 9-package bump to 4.0.551, run `npm install --no-audit --no-fund`, and confirm clean `npm ls` + reduced `npm audit`.
3. Run the one-frame `power-bill/scripts/still.mts` smoke into a non-deliverable folder (e.g. `power-bill-v2-animatic/out/remotion-smoke/`) before a longer render/QA pass for Film 003.

---

## Attempt 2 — 25 Dec 2026 (SUCCESS)

**Status: BUMPED to Remotion 4.0.551; clean install, clean `npm ls`, smoke render passed.**

### Peer fix
- `@types/react` unchanged at exact `19.2.7`.
- `@types/react-dom` changed from `^19.3.0` to exact `19.2.7` (latest `19.2.x`; its peer is `@types/react@^19.2.0`, verified via `npm view @types/react-dom@19.2.7 peerDependencies`). Exact pin prevents caret from resolving back to `19.3.0`.

### Install
- All Remotion packages bumped from 536 to **4.0.551**: root `package.json` updated (caret/exact pins preserved: `@remotion/bundler` and `@remotion/renderer` exact; others `^`), plus `remotion` and `@remotion/eslint-config-flat`.
- Backup (attempt 2): `C:\Users\Narwal\AppData\Local\Temp\opencode\remotion-bump-backup2-20261225-134815\` (`package.json`, `package-lock.json`).
- `npm install --no-audit --no-fund` exited 0: `added 29 packages, removed 13 packages, and changed 48 packages in 4m`.

### Installed versions (`npm ls --depth=0`, exit 0, no invalid/extraneous)
- `remotion@4.0.551`
- `@remotion/bundler@4.0.551`
- `@remotion/cli@4.0.551`
- `@remotion/fonts@4.0.551`
- `@remotion/media@4.0.551`
- `@remotion/renderer@4.0.551`
- `@remotion/three@4.0.551`
- `@remotion/zod-types@4.0.551`
- `@types/react@19.2.7`
- `@types/react-dom@19.2.7`

Note: `npx remotion --version` prints `@remotion/cli 4.0.551` (and help text), exit 0, with a non-fatal version warning that `@remotion/zod-types` wants `zod@4.6.7` while root pins `zod@4.5.4` (pre-existing unrelated pin; not changed, install/render unaffected).

### Audit counts
| When | Total | Critical | High | Moderate | Low |
|---|---:|---:|---:|---:|---:|
| Before | 27 | 2 | 12 | 13 | 0 |
| After bump | 8 | 2 | 2 | 4 | 0 |

`npm audit --json` only; `npm audit fix` not run.

### Smoke render (new Remotion 4.0.551)
- Ran `npx tsx power-bill/scripts/still.mts --frames 0 --name remotion-smoke-551 --out ../power-bill-v2-animatic/out` (exit 0; Remotion downloaded Chrome Headless Shell 158.0.8127.2 on first run).
- Script emitted PNG: `C:\Users\Narwal\Desktop\projects\remotion\power-bill-v2-animatic\out\remotion-smoke-551-f0000.png` (1080x1920, 1,276,075 bytes).
- Converted (quality 90) to requested JPG: `C:\Users\Narwal\Desktop\projects\remotion\power-bill-v2-animatic\out\remotion-smoke-551.jpg` (1080x1920, 129,381 bytes).
- Existing deliverables untouched; no app source files modified.

### Rollback
- Not needed; bump retained. No git reset/checkout/commit performed.
