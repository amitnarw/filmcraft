---
name: studio-ui-qa
description: Read-only browser smoke checks for the local Filmcraft UI and Remotion Studio on Windows using existing playwright-core and installed Chrome. Use when verifying a UI change renders, routes work, stills preview, or console/network errors appear.
---

# Studio UI QA

Source: adapted from Anthropic `skills/webapp-testing` (`anthropics/skills`, commit `719bc4d7`, copyright 2026 Anthropic, PBC; Apache-2.0), with the server-lifecycle and recon-then-action patterns; the Composio re-host (T17) added no code. Rewritten for Node/TS and installed Chrome. Do not use Python Playwright or download Chromium.

## Stack and targets

Repo: `C:\Users\Narwal\Desktop\projects\remotion`. `playwright-core@1.65.1` is already a devDependency and launches installed Chrome with `chromium.launch({ channel: "chrome", headless: true })` in `src/methods/*/renderer.ts`.

| Surface | Command / URL | Notes |
|---|---|---|
| Custom UI | `npm run ui` -> `http://127.0.0.1:5177` | Vite app in `ui/`; primary smoke target |
| Express API | `npm run server` -> `http://127.0.0.1:5178` | Open CORS, **no auth**, real `.env` keys; read-only GET only |
| Remotion Studio | `npm run dev` -> `http://localhost:3000` | Optional, non-gating boot/canvas check |

Rules: never click Generate/Retry/Delete/Publish/Synthesize. Never call paid or AI APIs. No auth bypass or credential guessing. Do not touch `.env`. For UI checks block non-GET requests at the browser (`page.route('**/*', ...)` abort POST/PUT/PATCH/DELETE) and use dummy env keys when starting the server. Frame-accurate checks stay with `scripts/self-review.ts` / `method-check.ts` / `qa.mts`; this skill is for DOM, routes, console and visual sanity only.

## Server lifecycle (Windows)

- Check the port is free first: `Get-NetTCPConnection -LocalPort 5177 -State Listen -ErrorAction SilentlyContinue`. If occupied, stop and report; never reuse or kill an unknown process. Prefer a test-only port for the API (e.g. `PORT=5278`).
- Spawn with Node `child_process.spawn`, `shell: true`, `windowsHide: true`, and **redirect stdout/stderr to log files** (never unread `PIPE`; Vite/Studio output fills pipes and deadlocks).
- Readiness is an HTTP GET returning 200 on the expected path, with a 30 s timeout and logged last error; not a bare TCP connect.
- In `finally`, kill the whole tree: `taskkill /PID <pid> /T /F` (with `execFile`/`spawnSync`). `child.kill()` orphans `npm`/vite/remotion under cmd.exe.
- Write logs, screenshots and recon dumps under `out/qa/ui/` (or session temp); never commit them.

## Recon, then act

1. Launch Chrome (`channel: "chrome"`, headless). New context at 1080x1920 or 1440x900 as fits the screen. Collect every `console` message, `pageerror`, `requestfailed` and HTTP status >= 400.
2. Navigate with `waitUntil: "domcontentloaded"` and wait for one explicit app-ready selector (e.g. `main`, `[data-testid=...]`). **Do not use `networkidle`**: Vite HMR, SSE and Studio websockets keep it pending and flaky.
3. Recon run: screenshot full page, dump visible buttons/links/inputs/roles and text as JSON, inspect the DOM. Use that to choose stable selectors (`getByRole`, label, `data-testid`, visible text). Re-run recon after UI changes; do not guess selectors.
4. Smoke run: 3-5 read-only flows, e.g. shell renders with no ErrorBoundary, route/tab opens, a run opens and `/media` preview renders, status/log panel appears, a bad id shows a readable error. Wait for explicit visible state, timeouts 10-15 s per step.
5. Assertions: no `pageerror` or `console.error`; expected headings/controls/states visible; screenshot each key state and a final still. Save failure screenshot + logs to `out/qa/ui/`.
6. Optional Studio smoke: assert composition list contains `WhatIfVideo` and a canvas exists; report as diagnostic, not a gate.

## Checks and output

- Report pass/fail per flow with selector used, screenshot path, console/page/network errors and the exact server log tail on startup failure.
- Visual checks: layout not clipped or overflowing, preview aspect is 9:16, text legible, no stuck loading/empty error state, no default unstyled controls.
- Keep any harness script under `scripts/` as a small `.mts` run with `npx tsx`, reusing `playwright-core`; no new dependencies unless the owner approves. Clean up browsers and servers in `finally`.
