#!/usr/bin/env node
/**
 * Filmcraft ui_smoke.mjs - read-only browser smoke test for local web UIs.
 *
 * Usage:
 *   node ui_smoke.mjs [--url http://127.0.0.1:5180] [--out <screenshots-dir>]
 *                     [--timeout 15000] [--help]
 *
 * What it does (one page load, no interaction):
 *   - launches installed Chrome headless via the Remotion repo's existing
 *     playwright-core (no browser download, no Python Playwright stack)
 *   - navigates with waitUntil: "domcontentloaded" + a short settle delay
 *     (deliberately NOT "networkidle": Vite HMR websockets, SSE endpoints and
 *     Remotion Studio keep connections open)
 *   - records console errors/warnings, page errors, failed requests and HTTP
 *     error responses, takes a full-page PNG screenshot, checks HTTP status,
 *     non-empty <title> and non-empty visible body text
 *   - blocks every non-GET/HEAD/OPTIONS request with page.route() and never
 *     clicks, types, fills or submits forms (read-only smoke)
 *   - prints a JSON summary to stdout; exits 0 = pass, 1 = smoke failure,
 *     2 = bad arguments / browser launch failure
 *
 * Server lifecycle (NOT managed here - start and stop servers yourself):
 *   - Start the target first (e.g. `node review-ui/server.cjs --project <project> --port 5180`), then
 *     wait until an HTTP GET on the expected path returns 200 (a bare TCP
 *     connect can be satisfied by a stale process on the port).
 *   - On Windows, redirect server logs to a file, never an undrained PIPE
 *     (noisy Vite/Studio servers can deadlock on a full pipe).
 *   - On Windows, stop the whole process tree with `taskkill /PID <pid> /T /F`
 *     (subprocess terminate()/kill() only kills the shell and can orphan
 *     node/vite/remotion children holding the port).
 *   - Review-UI is local-only on 127.0.0.1 with no paid APIs and no keys;
 *     keep UI smoke runs away from Save/Approve/Delete/Render controls.
 *     This script enforces read-only at the network layer and never
 *     performs UI actions.
 *
 * Attribution / licence:
 *   Pattern adapted (clean-room) from Anthropic's `webapp-testing` skill in
 *   `anthropics/skills` (commit 719bc4d7, 22 Dec 2026), also re-hosted
 *   verbatim by `ComposioHQ/awesome-claude-skills`; Copyright 2026 Anthropic,
 *   PBC; licensed under the Apache License, Version 2.0
 *   (http://www.apache.org/licenses/LICENSE-2.0). See that skill's LICENSE.txt.
 *   Changes for Filmcraft/Windows: Node ESM on the existing `playwright-core`
 *   + installed Chrome instead of Python Playwright + Chromium download;
 *   removed networkidle guidance (T17 caveat: flaky/hangs on HMR/SSE apps);
 *   added JSON reporting, non-GET request blocking, HTTP error capture
 *   and deterministic failure exit codes; server lifecycle left to the caller
 *   with Windows process-tree cleanup documented above.
 */

import { createRequire } from "node:module";
import { existsSync, mkdirSync } from "node:fs";
import os from "node:os";
import path from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";

const DEFAULT_URL = "http://127.0.0.1:5180";
const DEFAULT_TIMEOUT = 15000;
const _SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const REMOTION_PLAYWRIGHT_CORE = path.join(
  _SCRIPT_DIR, "..", "projects", "remotion", "package.json");

const HELP = `Filmcraft ui_smoke.mjs - read-only Playwright smoke test

Usage:
  node ui_smoke.mjs [options]

Options:
  --url <url>        Page to load (default: ${DEFAULT_URL})
  --out <dir>        Screenshot output directory (default: <os.tmpdir()>/filmcraft-ui-smoke)
  --timeout <ms>     Navigation/step timeout in milliseconds (default: ${DEFAULT_TIMEOUT})
  --help, -h         Show this help and exit

Exits: 0 pass, 1 load/console/page/request/basic-check failure, 2 usage or browser launch error.
Servers are not started or stopped by this script; see the header comments for Windows cleanup guidance.
`;

function parseArgs(argv) {
  const opts = {
    url: DEFAULT_URL,
    out: path.join(os.tmpdir(), "filmcraft-ui-smoke"),
    timeout: DEFAULT_TIMEOUT,
    help: false,
  };
  const needValue = (flag, i) => {
    if (i + 1 >= argv.length) {
      throw new Error(`Missing value for ${flag}`);
    }
    return argv[i + 1];
  };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === "--help" || arg === "-h") {
      opts.help = true;
      continue;
    }
    let flag = arg;
    let value;
    const eq = arg.indexOf("=");
    if (arg.startsWith("--") && eq !== -1) {
      flag = arg.slice(0, eq);
      value = arg.slice(eq + 1);
    }
    if (flag === "--url" || flag === "--out" || flag === "--timeout") {
      if (value === undefined) {
        value = needValue(flag, i);
        i++;
      }
      if (flag === "--url") {
        opts.url = value;
      } else if (flag === "--out") {
        if (!value.trim()) throw new Error("--out must not be empty");
        opts.out = value;
      } else {
        const n = Number(value);
        if (!Number.isFinite(n) || n <= 0 || !Number.isInteger(n)) {
          throw new Error(`--timeout must be a positive integer (ms), got '${value}'`);
        }
        opts.timeout = n;
      }
      continue;
    }
    throw new Error(`Unknown argument: ${arg}`);
  }
  let parsed;
  try {
    parsed = new URL(opts.url);
  } catch {
    throw new Error(`Invalid --url '${opts.url}'`);
  }
  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
    throw new Error(`--url must be http(s), got '${parsed.protocol}'`);
  }
  opts.out = path.resolve(opts.out);
  return opts;
}

function loadPlaywrightCore() {
  const base =
    process.env.FILMCRAFT_PLAYWRIGHT_CORE || REMOTION_PLAYWRIGHT_CORE;
  if (!existsSync(base)) {
    throw new Error(
      `playwright-core entry point not found at '${base}'. ` +
        "Set FILMCRAFT_PLAYWRIGHT_CORE to <remotion>/package.json or install playwright-core."
    );
  }
  const require = createRequire(base);
  const pw = require("playwright-core");
  if (!pw || !pw.chromium) {
    throw new Error(`playwright-core at '${base}' did not export chromium`);
  }
  return pw;
}

function timestamp() {
  return new Date().toISOString().replace(/[:.]/g, "-");
}

function printJson(obj) {
  process.stdout.write(JSON.stringify(obj, null, 2) + "\n");
}

async function main() {
  let opts;
  try {
    opts = parseArgs(process.argv.slice(2));
  } catch (err) {
    console.error(`ui_smoke: ${err.message}`);
    console.error("Try: node ui_smoke.mjs --help");
    return 2;
  }
  if (opts.help) {
    process.stdout.write(HELP);
    return 0;
  }

  let chromium;
  try {
    ({ chromium } = loadPlaywrightCore());
  } catch (err) {
    printJson({
      ok: false,
      url: opts.url,
      error: `playwright-core load failed: ${err.message}`,
    });
    return 2;
  }

  const startedAt = Date.now();
  const summary = {
    ok: false,
    url: opts.url,
    finalUrl: null,
    timestamp: new Date().toISOString(),
    httpStatus: null,
    loadError: null,
    title: null,
    titleOk: false,
    bodyTextLength: 0,
    bodyOk: false,
    consoleErrors: [],
    consoleWarnings: [],
    pageErrors: [],
    failedRequests: [],
    httpErrors: [],
    httpWarnings: [],
    blockedRequests: [],
    checkFailures: [],
    screenshot: null,
    screenshotError: null,
    durationMs: 0,
  };

  let browser = null;
  try {
    browser = await chromium.launch({ channel: "chrome", headless: true });
  } catch (err) {
    summary.error = `Chrome launch failed: ${err.message}`;
    summary.durationMs = Date.now() - startedAt;
    printJson(summary);
    return 2;
  }

  let exitCode = 1;
  try {
    const context = await browser.newContext({
      viewport: { width: 1440, height: 900 },
      ignoreHTTPSErrors: false,
    });
    const page = await context.newPage();
    page.setDefaultTimeout(opts.timeout);
    page.setDefaultNavigationTimeout(opts.timeout);

    // Read-only guard: allow only safe, non-mutating methods.
    await page.route("**/*", async (route) => {
      const req = route.request();
      const method = req.method().toUpperCase();
      if (method === "GET" || method === "HEAD" || method === "OPTIONS") {
        try {
          await route.continue();
        } catch {
          /* page/context may be closing */
        }
        return;
      }
      summary.blockedRequests.push({
        method,
        url: req.url(),
        resourceType: req.resourceType(),
      });
      try {
        await route.abort("blockedbyclient");
      } catch {
        /* page/context may be closing */
      }
    });

    page.on("console", (msg) => {
      const type = msg.type();
      const loc = msg.location();
      const entry = {
        type,
        text: msg.text(),
        url: loc && loc.url ? loc.url : undefined,
        line: loc && Number.isFinite(loc.lineNumber) ? loc.lineNumber : undefined,
      };
      if (type === "error") {
        summary.consoleErrors.push(entry);
      } else if (type === "warning") {
        if (summary.consoleWarnings.length < 50) summary.consoleWarnings.push(entry);
      }
    });
    page.on("pageerror", (err) => {
      summary.pageErrors.push({
        name: err && err.name ? err.name : "Error",
        message: err && err.message ? err.message : String(err),
        stack: err && err.stack ? String(err.stack).split("\n").slice(0, 6).join("\n") : undefined,
      });
    });
    page.on("requestfailed", (req) => {
      const failure = req.failure();
      const errorText = failure && failure.errorText ? failure.errorText : "unknown";
      if (errorText.includes("ERR_BLOCKED_BY_CLIENT")) return; // already in blockedRequests
      summary.failedRequests.push({
        method: req.method(),
        url: req.url(),
        resourceType: req.resourceType(),
        failure: errorText,
      });
    });
    page.on("response", (resp) => {
      const status = resp.status();
      if (status < 400) return;
      const entry = {
        status,
        url: resp.url(),
        resourceType: resp.request().resourceType(),
      };
      let pathname = "";
      try {
        pathname = new URL(resp.url()).pathname;
      } catch {
        /* ignore */
      }
      if (status === 404 && pathname === "/favicon.ico") {
        summary.httpWarnings.push(entry);
      } else {
        summary.httpErrors.push(entry);
      }
    });

    try {
      const response = await page.goto(opts.url, {
        waitUntil: "domcontentloaded",
        timeout: opts.timeout,
      });
      if (!response) {
        summary.loadError = "Navigation returned no HTTP response";
      } else {
        summary.httpStatus = response.status();
        summary.finalUrl = page.url();
        if (!response.ok()) {
          summary.loadError = `HTTP ${response.status()} ${response.statusText() || ""}`.trim();
        }
      }
    } catch (err) {
      summary.loadError = `Navigation failed: ${err.message}`;
    }

    // Best-effort settle for late console/page errors; never networkidle.
    if (!summary.loadError) {
      await page
        .waitForLoadState("load", { timeout: Math.min(opts.timeout, 5000) })
        .catch(() => {});
      await page.waitForTimeout(500);
    }

    // Basic checks (tolerant if the page is a Chrome error document).
    try {
      const title = await page.title();
      summary.title = title;
      summary.titleOk = typeof title === "string" && title.trim().length > 0;
    } catch (err) {
      summary.checkFailures.push(`Title check failed: ${err.message}`);
    }
    try {
      const bodyText = await page.evaluate(() => {
        if (!document.body) return "";
        return (document.body.innerText || "").trim();
      });
      summary.bodyTextLength = typeof bodyText === "string" ? bodyText.length : 0;
      summary.bodyOk = summary.bodyTextLength > 0;
    } catch (err) {
      summary.checkFailures.push(`Body check failed: ${err.message}`);
    }
    if (!summary.titleOk) summary.checkFailures.push("Page title is missing or empty");
    if (!summary.bodyOk) summary.checkFailures.push("Page body has no visible text");

    // Screenshot (full page, PNG).
    try {
      mkdirSync(opts.out, { recursive: true });
      const shotDir = opts.out;
      const shotPath = path.join(shotDir, `smoke-${timestamp()}.png`);
      await page.screenshot({ path: shotPath, fullPage: true, type: "png" });
      summary.screenshot = shotPath;
    } catch (err) {
      summary.screenshotError = err.message;
      summary.checkFailures.push(`Screenshot failed: ${err.message}`);
    }

    summary.ok =
      !summary.loadError &&
      summary.consoleErrors.length === 0 &&
      summary.pageErrors.length === 0 &&
      summary.failedRequests.length === 0 &&
      summary.httpErrors.length === 0 &&
      summary.titleOk &&
      summary.bodyOk &&
      summary.checkFailures.length === 0;
    exitCode = summary.ok ? 0 : 1;
  } catch (err) {
    summary.error = `Smoke run crashed: ${err && err.stack ? err.stack : String(err)}`;
    exitCode = 1;
  } finally {
    summary.durationMs = Date.now() - startedAt;
    try {
      if (browser) await browser.close();
    } catch {
      /* ignore close errors */
    }
  }

  printJson(summary);
  return exitCode;
}

main()
  .then((code) => {
    process.exitCode = code;
  })
  .catch((err) => {
    printJson({
      ok: false,
      error: `Unhandled error: ${err && err.stack ? err.stack : String(err)}`,
    });
    process.exitCode = 2;
  });
