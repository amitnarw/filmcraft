# T17 - Tool review: `ComposioHQ/awesome-claude-skills` -> `webapp-testing`

**Reviewer:** T17 (tool-review subagent)  
**Date checked:** 25 Dec 2026 (GitHub REST/raw + shallow clone `C:\Users\Narwal\AppData\Local\Temp\opencode\t17-review`, read-only; nothing executed/installed)  
**Clone:** `master@be2a4069` ("Update README.md", 24 Jul 2026); repo `pushed_at` 2026-09-18; path `webapp-testing/` last touched 2025-10-22 (`5380239`, never updated since)  
**Film 003 context:** hand-coded Remotion 4.0.536 + Three.js rebuild, custom UI (`ui/` Vite :5177) and Express API (`server/` :5178), Remotion Studio; existing QA is `power-bill/scripts/qa.mts`, `scripts/self-review.ts`, `scripts/method-check.ts`, `scripts/still-preview-check.ts`, `node:test` units; no browser test harness. Windows 16 GB, no paid APIs.

## Verdict

> **PARTIALLY USEFUL - borrow the server-lifecycle + recon-then-action patterns (and only for the custom app UI). It adds nothing for Remotion frame QA, and the skill folder is a byte-identical re-host of Anthropic's official `webapp-testing` skill, so use T16's official copy if the skill text is wanted.**

**Confidence:** **High** for repo identity, licence, provenance/copy check, file contents and local repo facts. **Medium** for the usefulness judgement.

**One-line:** A real but untouched copy of Anthropic's small Playwright starter skill (SKILL.md + 106-line `with_server.py` + 3 Linux-sandbox examples) inside an 82k-star curated list that has no root licence and 1,997 open issues; low risk, low innovation, genuinely useful only as a pattern for smoke-testing our Vite UI.

---

## 1. Repository identity and facts

| Item | Verified value | Confidence |
|---|---|---|
| Owner / repo | `ComposioHQ` / `awesome-claude-skills` (GitHub org) | High |
| URL | https://github.com/ComposioHQ/awesome-claude-skills | High |
| Created | 2025-10-17T07:15:01Z | High |
| Stars / forks / watchers | **82,210 / 10,538 / 485** (list-level; not skill-level endorsement) | High |
| Open issues | 1,997; no releases/tags used by the skill | High |
| Last push / HEAD | pushed 2026-09-18; clone HEAD `be2a4069` 24 Jul 2026 | High |
| Root licence | **none** (`license: null`; no root `LICENSE` file) | High |
| Skill licence | `webapp-testing/LICENSE.txt` = Apache-2.0, "Copyright 2026 Anthropic, PBC." | High |
| Repo shape | Curated README links + ~35 bundled skill folders, many copied from `anthropics/skills` with Anthropic `LICENSE.txt` retained | High |
| README entry | line 152: "Webapp Testing" -> `./webapp-testing/`; **no author/source attribution** (unlike neighbouring third-party entries) | High |

## 2. What the `webapp-testing` skill contains

Only 6 files, no manifest, no `requirements.txt`, no test runner, no CI, no dependencies file:

- `SKILL.md` (3,913 B / 96 lines): decision tree (static HTML -> read selectors; dynamic -> start server or recon-then-act), `sync_playwright` snippet, "Reconnaissance-Then-Action" loop (screenshot + `page.content()` + `locator('button').all()`, then pick selectors), "Common Pitfall: wait for `networkidle`", best practices.
- `scripts/with_server.py` (106 lines): starts N shell servers (`subprocess.Popen(shell=True, stdout=PIPE, stderr=PIPE)`), polls TCP connect on each `--port` (30 s default), runs the test command, then `terminate()`/`kill()` in `finally`.
- `examples/element_discovery.py` (40 lines): lists buttons/links/inputs, saves `full_page` screenshot to `/tmp/...`.
- `examples/console_logging.py` (35 lines): `page.on("console")` collector, clicks `text=Dashboard`, writes to `/mnt/user-data/outputs/console.log`.
- `examples/static_html_automation.py` (33 lines): `file://` URL, screenshot/click/fill flow, writes to `/mnt/user-data/outputs/`.

**What it actually does:** browser navigation, DOM/selector inspection, click/fill actions, console-log capture, PNG screenshots, Python-playwright scripting.  
**What it does NOT do:** no screenshot baseline/pixel-diff regression, no network/request interception example, no accessibility checks, no fixtures/runner/retries/report, no Remotion/frame awareness.

## 3. Upstream source, attribution, licence (provenance)

- **Verbatim upstream copy**, not a Composio modification. GitHub blob/tree SHAs are identical to `anthropics/skills` `skills/webapp-testing/`: `SKILL.md` `4726215301db...`; `examples` tree `d18b45ecc...`; `scripts` tree `7266adeb...`; `with_server.py` `431f2eba...`.
- `LICENSE.txt` is Apache-2.0; Composio copy carries "Copyright 2026 Anthropic, PBC." (upstream file still has the template placeholder line). Licence is retained in the folder - legally clean; README credit is missing.
- Only touch in Composio history: `5380239` by contributor `Prat011` (Prathit-tech), 22 Oct 2025, "add multiple new skills ... including document skills, PDF handling, PPTX processing, and GIF creation". No later changes, no fixes.

## 4. Dependencies and Windows compatibility

- Requires **Python 3 + `pip install playwright`** + a Playwright Chromium build (`playwright install chromium`, ~150 MB). Not declared in the skill.
- On this PC: Python 3.11.9 with `playwright 1.66.0` is installed, but its Chromium binary (`ms-playwright\chromium-1259\...`) is **missing** -> examples fail until a browser download.
- Our repo already has `playwright-core@1.65.1` (`node_modules`) and drives installed Chrome via `chromium.launch({channel:"chrome"})` in `src/methods/*/renderer.ts` - a second Python Playwright stack + browser is pure duplication.
- Windows breakages in the examples: hardcoded `/mnt/user-data/outputs/` and `/tmp/` paths; `file://` built by string concat from a Windows path (needs `Path.as_uri()`); placeholder `text=Dashboard`/`#name` selectors.
- `with_server.py` on Windows: `terminate()` kills only `cmd.exe`, orphaning `npm`/vite/remotion children and holding the port; `stdout/stderr=PIPE` is never drained, so noisy dev servers (Studio, Vite) can deadlock on a full pipe; readiness is a bare TCP connect, so a stale process on the port counts as "ready" and wrong-port/HTTP-error cases pass.

## 5. Security review

- Scripts are tiny, local-only, no network calls beyond `localhost`, no telemetry, no install hooks, no obfuscation. Static read completed. Risk: **low**.
- Skill prose encourages agents to run bundled scripts **before reading their source** ("black boxes", "can be very large") - bad for this repo's review discipline (the script is 106 lines).
- Repo-level hygiene is weak: no root licence, 1,997 open issues, community-contributed folders, README advertises external `npx skills add ...` links. Do not install the repo wholesale.
- Local target risk (not the skill's fault): `server/index.ts` uses `app.use(cors())`, binds `127.0.0.1:5178` with **no auth**, and exposes job/publish/render endpoints with real keys in `.env`. Blind UI automation that clicks Generate/Retry/Delete/Publish could trigger real (paid) LLM/TTS jobs or destructive deletes. Use read-only fixtures and block non-GET requests in tests.

## 6. Quality assessment

- **Good:** concise, readable SKILL.md; recon-then-action is the right mental model for agent-driven browser work; `with_server.py --help` CLI is simple; Apache-2.0 licence kept.
- **Weak / wrong for us:** `networkidle` is prescribed as "CRITICAL", but Playwright discourages it and it hangs/is flaky on HMR websocket/SSE apps - Remotion Studio, Vite :5177 and our SSE endpoints all qualify; typos ("abslutely"); stale sandbox output paths; no screenshot diffing despite being sold for "screenshot testing"; no network inspection, retries, runner or reporting; Windows lifecycle bugs above; effectively unmaintained snapshot (Oct 2025).

## 7. Usefulness for Filmcraft / Film 003

| Target | Value of this skill | Why |
|---|---|---|
| Deterministic frame checks of Remotion compositions | **None** | `npx remotion still` / `@remotion/renderer` + `scripts/self-review.ts`, `scripts/method-check.ts`, `scripts/method-clip.ts` already extract exact frames; `src/methods/*/renderer.ts` already drives Chrome via `playwright-core` stepping `window.renderAt(t)`. A browser screenshot of the preview is less deterministic than the renderer. |
| Remotion Studio UI | **Marginal (optional smoke)** | Useful only to confirm Studio boots, lists `WhatIfVideo`, shows a canvas, and logs no errors; DOM is unstable dev-tool markup, not worth gating. Studio skill (`remotion-studio/SKILL.md`) only asks to verify it loads. |
| Custom UI (:5177) + API (:5178) | **Yes - main borrow target** | Today only `node:test` units + HTTP-level `scripts/still-preview-check.ts`; nothing exercises React rendering, routing, error boundary, console errors, or the `/media` preview <Player>. Browser E2E smoke fills a real gap. |
| vs existing QA scripts | Partial | Adds DOM/console/interaction checks for app UI only; does not replace ffprobe/loudness/frame gates. |
| vs T16 official Anthropic skill | **No advantage** | Byte-identical content; Composio only adds stars/forks and a re-host. Take official `anthropics/skills` (T16) if the skill text is desired. |

## 8. Concrete borrow / use steps (Film 003)

1. **Do not add the Composio skill** to `.agents/skills`/`skills-lock.json` or install the repo. If agents need the prose, copy from T16 (`anthropics/skills`) or vendor a short in-repo `docs/qa/ui-testing.md` with our Windows-corrected version.
2. **Reuse `playwright-core@1.65.1` + installed Chrome** in TypeScript: new `scripts/ui-smoke.mts` (tsx), `chromium.launch({channel:"chrome", headless:true})`. No Python package, no ~150 MB Chromium download.
3. **Borrow `with_server.py` lifecycle, fixed for Windows/TS:** spawn `npm run server` + `npm run ui` with logs going to a file (not unread PIPE); readiness = HTTP GET returning 200 on the expected path, not TCP; fail if port is already occupied; in `finally` kill the process tree (`taskkill /PID <pid> /T /F`, or detached process group) on Windows. Use a test-only `PORT` (e.g. 5278) and Vite's fixed 5177.
4. **Borrow recon-then-action:** one `scripts/ui-recon.mts` run that opens `http://127.0.0.1:5177`, dumps visible buttons/links/inputs/test ids as JSON and writes `out/qa/ui/recon.png`; then write explicit `getByRole`/text selectors into the smoke script. Re-run recon when UI changes.
5. **Collect `console` (error/warning), `pageerror`, `requestfailed`;** fail the gate on `pageerror`/`console.error`, save a screenshot on failure to `out/qa/ui/`. No `networkidle`: use `domcontentloaded` + one explicit ready selector and 10-15 s step timeouts.
6. **Scope 3-5 read-only flows** against a pre-existing fixture run (e.g. `one existing run`): shell loads with no ErrorBoundary, run opens and `/media` preview renders, status/log panel appears, bad run id shows readable error, no console errors. Route-abort or block POST/PUT/DELETE (`page.route`) and use dummy env keys so no paid job or TTS/render can start.
7. **Optional Studio smoke (non-gating):** `npx remotion studio --no-open --port 3000`, assert composition list contains `WhatIfVideo` and canvas present, screenshot `out/qa/studio.png`; failures are diagnostic only.
8. **Keep frame/video gates as-is:** `power-bill/scripts/qa.mts`, `scripts/method-check.ts`, `scripts/self-review.ts` remain the authority for deterministic frames, loudness, codec and duration. Integrate `ui-smoke.mts` into `npm run lint`/CI-style pre-delivery only as an optional script (e.g. `npm run ui:smoke`).

## 9. Risks / caveats

- Running the examples as-is fails on Windows (sandbox output paths, `file://` path) and `with_server.py` can deadlock on pipe output or leave orphan dev servers holding ports.
- Following the skill's `networkidle` advice will make tests flaky/hanging on our Vite HMR, SSE endpoints and Studio.
- Extra Python Playwright + Chromium adds ~150 MB and a second version (1.66 Python vs 1.65.1 node) on a 16 GB/disk-tight box.
- Unauthenticated, CORS-open local API (:5178) + real `.env` keys makes careless UI automation potentially expensive/destructive.
- Provenance/trust: no root licence, missing README attribution, 1,997 open issues, no updates since Oct 2025 - do not pull the repo via skills installers.

## 10. Bottom line for the tool map

`webapp-testing` (Composio re-host) is **Partially useful**: treat it as the same official Anthropic skill as T16, not a new tool. Adopt no software; copy two ideas (managed server lifecycle, recon-then-action with console collectors) into one small `playwright-core` TS smoke harness for the custom UI (:5177), using installed Chrome. Do not use it for Remotion frame QA - renderer stills and existing `qa.mts` already cover that deterministically.
