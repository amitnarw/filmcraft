---
name: studio-ui-qa
description: Read-only browser smoke checks for local Filmcraft UIs (Review-UI Phase 1) and Remotion Studio on Windows using already-installed browser tooling. Use when verifying a UI change renders, routes work, previews stills, or console/network errors appear.
---

# Studio UI QA

Source: adapted from Anthropic `skills/webapp-testing` (`anthropics/skills`, commit `719bc4d7`, copyright 2026 Anthropic, PBC; Apache-2.0), with the server-lifecycle and recon-then-action patterns; the Composio re-host (T17) added no code. Rewritten for local Filmcraft tools and installed Chrome. Do not use Python Playwright or download Chromium.

## Stack and targets

This repository is local-first: Review-UI server (`report-ui` below means `review-ui/`) and the Remotion toolchain in `projects/remotion/` use only what is already installed. Do not install packages for a smoke test.

| Surface | Command / URL | Notes |
|---|---|---|
| Review-UI Phase 1 | `node review-ui/server.cjs --project <project> --port 5180` → `http://127.0.0.1:5180/` | Primary local UI. Structured scene editor, preview, versions, QA, audit. |
| Review-UI smoke test | `node review-ui/smoke-test.cjs` | Built-in Node-only API/HTTP test; run this first, no browser needed. |
| Remotion Studio (if used) | `npm run studio` in `projects/remotion/` → `http://localhost:3000` | Optional preview of the project's compositions; check the actual registered IDs from the project source first. |

Rules: never click Save/Approve/Delete/Render/Publish unless the test asks for it. Prefer read-only GETs and dummy temp projects for write tests. Never call paid or AI APIs. No auth bypass or credential guessing. Do not touch `.env`. For browser checks block non-GET requests (`page.route('**/*', ...)`) except against a disposable temp project. Frame-accurate picture and audio checks stay with `scripts/craft_review.py`, `scripts/audio_qa.py`, `scripts/craft_review.py --ab-old/--ab-new`; this skill is for DOM, routes, console and visual sanity only.

## Server lifecycle (Windows)

- Check the port is free first: `Get-NetTCPConnection -LocalPort 5180 -State Listen -ErrorAction SilentlyContinue`. If occupied, stop and report; never reuse or kill an unknown process. Use `--port 0` to get an ephemeral port for tests.
- Review-UI prints one machine-readable line `REVIEW_UI_READY {json}` on stdout when bound. Wait for that line (or do an HTTP GET returning 200 on `/api/health` with a 30 s timeout), not a bare TCP connect.
- Spawn with Node `child_process.spawn`, `shell: false` for Review-UI, `windowsHide: true`; redirect stdout/stderr to log files instead of leaving pipes unread for long runs.
- In `finally`, kill the whole tree: `taskkill /PID <pid> /T /F` (with `execFile`/`spawnSync`). `child.kill()` can orphan `npm`/vite/remotion under cmd.exe.
- Write logs, screenshots and recon dumps under the project's `review/qa/ui/` or session temp; never commit them.

## Recon, then act

1. Launch Chrome (`channel: "chrome"`, headless) with existing `playwright-core` only if present in the local toolchain; otherwise use the Node HTTP smoke test (`review-ui/smoke-test.cjs`) as the gate. New context at 1080x1920 or 1440x900 as fits the screen. Collect every `console` message, `pageerror`, `requestfailed` and HTTP status >= 400.
2. Navigate with `waitUntil: "domcontentloaded"` and wait for one explicit app-ready selector (e.g. `main`, `#editor`, `[data-testid=...]`). Do not use `networkidle`: Remotion Studio websockets and polling keep it pending.
3. Recon run: screenshot full page, dump visible buttons/links/inputs/roles and text as JSON, inspect the DOM. Use that to choose stable selectors (`getByRole`, label, `data-testid`, visible text). Re-run recon after UI changes; do not guess selectors.
4. Smoke run: 3-5 read-only flows, e.g. shell renders with no ErrorBoundary, scene list loads, preview media selector and overlay canvas draw, validation panel updates, versions/QA/audit panels render, a bad config shows a readable error, and the server refuses cross-origin writes.
5. Assertions: no `pageerror` or `console.error`; expected headings/controls/states visible; no inline user data injected via `innerHTML`; screenshot each key state and a final still. Save failure screenshot + logs to the project's `review/qa/ui/` or temp.
6. Optional Remotion Studio smoke: assert the expected project composition IDs from the project source load and a canvas exists; report as diagnostic, not a gate.

## Checks and output

- Report pass/fail per flow with selector used, screenshot path, console/page/network errors and the exact server log tail on startup failure.
- Visual checks: layout not clipped or overflowing, preview aspect is 9:16 for vertical films, text legible at 360 px width, no stuck loading/empty error state, no default unstyled controls.
- Keep any harness script under `scripts/` or `review-ui/` as a small, dependency-free Node `.cjs` script where possible; no new dependencies unless the owner approves. Clean up browsers and servers in `finally`.
