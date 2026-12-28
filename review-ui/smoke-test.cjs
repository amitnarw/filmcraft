#!/usr/bin/env node
/*
 * Filmcraft Review-UI Phase 1 smoke test (Node stdlib only, no Playwright needed).
 *
 * Scaffolds a temp project with scripts/new_film.py, starts the local server on
 * an ephemeral port, and exercises: static UI, state, validate, save versions,
 * claim warning, validation error fixture, render + cache hit, version revert
 * cache reuse, QA refresh, media Range + path traversal guard, audit log.
 *
 * Usage: node review-ui/smoke-test.cjs
 */
"use strict";

const { spawn, spawnSync } = require("node:child_process");
const fs = require("node:fs");
const fsp = require("node:fs/promises");
const os = require("node:os");
const path = require("node:path");

const REPO_ROOT = path.resolve(__dirname, "..");
const PYTHON = process.env.PYTHON || "python";

function assert(cond, msg) {
  if (!cond) throw new Error("ASSERT FAILED: " + msg);
}

async function post(base, p, body) {
  const res = await fetch(base + p, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body || {}),
  });
  const data = await res.json();
  return { status: res.status, data };
}

async function getJson(base, p) {
  const res = await fetch(base + p);
  return { status: res.status, data: await res.json() };
}

async function waitReady(child, timeoutMs = 15000) {
  return new Promise((resolve, reject) => {
    let buf = "";
    let err = "";
    const timer = setTimeout(() => reject(new Error("server did not become ready\nstdout: " + buf + "\nstderr: " + err)), timeoutMs);
    const onData = (d) => {
      buf += d.toString("utf8");
      const m = /REVIEW_UI_READY (\{.*\})/.exec(buf);
      if (m) {
        clearTimeout(timer);
        try { resolve(JSON.parse(m[1])); } catch (e) { reject(new Error("bad ready line: " + m[1])); }
      }
    };
    child.stdout.on("data", onData);
    child.stderr.on("data", (d) => { err += d.toString("utf8"); });
    child.on("exit", (code) => {
      clearTimeout(timer);
      reject(new Error(`server exited before ready (${code})\nstdout: ${buf}\nstderr: ${err}`));
    });
  });
}

async function main() {
  const tmpRoot = await fsp.mkdtemp(path.join(os.tmpdir(), "filmcraft-review-ui-smoke-"));
  const project = path.join(tmpRoot, "project");
  let child = null;
  let ok = false;
  const steps = [];
  const step = (name) => { steps.push(name); console.log("  ok  " + name); };

  try {
    const scaffold = spawnSync(PYTHON, [
      path.join(REPO_ROOT, "scripts", "new_film.py"),
      "--project", project, "--film-number", "9", "--title", "Smoke Test Film", "--working-title", "Smoke Test Working",
    ], { encoding: "utf8", env: { ...process.env, PYTHONIOENCODING: "utf-8" } });
    if (scaffold.status !== 0) throw new Error("new_film.py failed: " + scaffold.stderr + "\n" + scaffold.stdout);
    assert(fs.existsSync(path.join(project, "review", "scene-config.json")), "scaffold created scene-config.json");
    step("scaffold temp project via scripts/new_film.py");

    // deterministic test renderer: writes a non-empty file to {out}
    const renderCfg = {
      render_command: [
        "node", "-e",
        "const fs=require('fs');let a=process.argv.slice(1);fs.writeFileSync(a[0],'chunk:'+a[1]);",
        "{out}", "{hash}",
      ],
      timeout_ms: 30000,
      cache_inputs: ["{project}/src"],
    };
    await fsp.writeFile(path.join(project, "review", "render-config.json"), JSON.stringify(renderCfg, null, 2) + "\n", "utf8");
    // shader-only cache fixture: editing this file must invalidate the chunk hash
    await fsp.mkdir(path.join(project, "src"), { recursive: true });
    await fsp.writeFile(path.join(project, "src", "flame.glsl"), "void main() { /* shader v1 */ }\n", "utf8");

    // sample media + traversal fixtures
    await fsp.mkdir(path.join(project, "review"), { recursive: true });
    await fsp.writeFile(path.join(project, "review", "sample.mp4"), Buffer.from("0123456789", "utf8"));

    child = spawn(process.execPath, [path.join(__dirname, "server.cjs"), "--project", project, "--port", "0"], {
      cwd: REPO_ROOT, stdio: ["ignore", "pipe", "pipe"], windowsHide: true,
    });
    let stderrBuf = "";
    child.stderr.on("data", (d) => { stderrBuf += d.toString("utf8"); });
    const ready = await waitReady(child);
    const base = ready.url.replace(/\/$/, "");
    assert(ready.project === project, "ready line project matches");
    assert(base.startsWith("http://127.0.0.1:"), "bound to loopback");
    step("start local server on 127.0.0.1 ephemeral port");

    // static UI
    let res = await fetch(base + "/");
    let html = await res.text();
    assert(res.status === 200 && html.includes("Review-UI") && html.includes("Phase 1") && html.includes("/app.js"), "index.html served: " + res.status + " " + html.slice(0, 120));
    res = await fetch(base + "/app.js");
    const js = await res.text();
    assert(res.status === 200 && js.includes("Filmcraft Review-UI Phase 1"), "app.js served");
    res = await fetch(base + "/styles.css");
    assert(res.status === 200, "styles.css served");
    step("serve static UI (/, /app.js, /styles.css)");

    // health + state
    let r = await getJson(base, "/api/health");
    assert(r.status === 200 && r.data.ok === true && r.data.phase === 1, "health ok");
    r = await getJson(base, "/api/state");
    assert(r.data.ok && r.data.config_exists, "state has config");
    assert(r.data.renderer.configured === true, "renderer configured from review/render-config.json");
    assert(r.data.config.scenes.length === 1, "one scaffold scene");
    const originalConfig = r.data.config;
    step("GET /api/state reports config, renderer and scene list");

    // validate: no changes
    const cfg1 = JSON.parse(JSON.stringify(originalConfig));
    r = await post(base, "/api/validate", { config: cfg1 });
    assert(r.status === 200 && r.data.valid === true, "scaffold config valid: " + JSON.stringify(r.data.errors));
    assert(r.data.changed_scenes.length === 0, "no changes vs saved config");

    // validation error fixture: caption outside scene length
    const badCfg = JSON.parse(JSON.stringify(cfg1));
    badCfg.scenes[0].captions[0].end_frame = 999999;
    r = await post(base, "/api/validate", { config: badCfg });
    assert(r.data.valid === false && r.data.errors.some((e) => /fit inside local scene frames/.test(e)), "caption out-of-range error reported");
    step("validate valid config and reject out-of-range caption");

    // save v0001
    const cfgNote = JSON.parse(JSON.stringify(cfg1));
    cfgNote.scenes[0].title = "Scene 01 — smoke first version";
    r = await post(base, "/api/save", { config: cfgNote, note: "first save" });
    assert(r.status === 200 && r.data.ok && r.data.version === "v0001", "saved v0001: " + JSON.stringify(r.data));
    assert(fs.existsSync(path.join(project, "review", "versions", "v0001.json")), "v0001 snapshot exists");
    const saved1 = JSON.parse(fs.readFileSync(path.join(project, "review", "scene-config.json"), "utf8"));
    assert(saved1.scenes[0].title === "Scene 01 — smoke first version", "config written");
    step("save version v0001 + snapshot + audit");

    // render v0001 -> rendered 1
    r = await post(base, "/api/render", {});
    assert(r.data.ok && r.data.rendered === 1 && r.data.cached === 0, "first render rendered 1: " + JSON.stringify(r.data));
    assert(r.data.results[0].output && fs.existsSync(r.data.results[0].output_path), "render output written");
    assert(fs.readFileSync(r.data.results[0].output_path, "utf8").startsWith("chunk:"), "renderer output content");
    step("render changed chunk for v0001");

    // render again -> cached
    r = await post(base, "/api/render", {});
    assert(r.data.ok && r.data.rendered === 0 && r.data.cached === 1, "second render cache hit");
    step("cache hit on unchanged chunk");

    // edit claim-sensitive caption + title -> validate warnings -> save v0002
    const cfg2 = JSON.parse(JSON.stringify(saved1));
    cfg2.scenes[0].captions[0].text = "AI data centres use 42% more power in 2026.";
    cfg2.scenes[0].render.dirty_note = "notes only";
    r = await post(base, "/api/validate", { config: cfg2 });
    assert(r.data.valid === true, "edited config valid");
    assert(r.data.changed_scenes.length === 1 && r.data.changed_scenes[0].changes.includes("captions"), "caption change reported");
    assert(r.data.warnings.some((w) => /claim-sensitive/.test(w)), "claim-sensitive warning reported");
    // dirty_note only must not change hash
    const cfgNoteOnly = JSON.parse(JSON.stringify(saved1));
    cfgNoteOnly.scenes[0].render.dirty_note = "just a note";
    const rNoteOnly = await post(base, "/api/validate", { config: cfgNoteOnly });
    assert(rNoteOnly.data.hashes["01"] === (await post(base, "/api/validate", { config: saved1 })).data.hashes["01"], "dirty_note excluded from chunk hash");
    r = await post(base, "/api/save", { config: cfg2, note: "claim text edit" });
    assert(r.data.ok && r.data.version === "v0002", "saved v0002");
    assert(r.data.warnings.some((w) => /claim-sensitive/.test(w)), "save response carries claim warning");
    step("claim-sensitive edit warning + save v0002");

    // render v0002 -> rendered 1 (changed hash)
    r = await post(base, "/api/render", {});
    assert(r.data.ok && r.data.rendered === 1 && r.data.cached === 0, "changed chunk re-rendered");
    const outV2 = r.data.results[0].output_path;
    assert(outV2 && fs.existsSync(outV2), "v2 output written");
    r = await post(base, "/api/render", {});
    assert(r.data.ok && r.data.cached === 1 && r.data.rendered === 0, "v2 cache hit");
    step("changed chunk re-render + cache for v0002");

    // revert v0001 -> render should hit old cache
    r = await post(base, "/api/revert", { version: "v0001" });
    assert(r.status === 200 && r.data.ok && r.data.config.scenes[0].title === "Scene 01 — smoke first version", "revert restored v0001");
    r = await getJson(base, "/api/state");
    assert(r.data.config.scenes[0].captions[0].text === "Replace with the first caption chunk.", "revert restored original caption");
    assert(r.data.versions.some((v) => v.version === "v0001") && r.data.versions.some((v) => v.version === "v0002"), "both snapshots listed");
    r = await post(base, "/api/render", {});
    assert(r.data.ok && r.data.cached === 1 && r.data.rendered === 0, "reverted chunk reuses cache");
    step("revert to v0001 + old chunk served from cache");

    // cache_inputs: unchanged scene hits cache; shader-only edit forces fresh render
    r = await getJson(base, "/api/state");
    assert(r.data.cache_inputs && r.data.cache_inputs.files >= 1 && r.data.cache_inputs.hash, "state reports cache_inputs hash: " + JSON.stringify(r.data.cache_inputs));
    const cfgNow = r.data.config;
    const hashBefore = (await post(base, "/api/validate", { config: cfgNow })).data.hashes["01"];
    r = await post(base, "/api/render", {});
    assert(r.data.ok && r.data.cached === 1 && r.data.rendered === 0, "unchanged scene+inputs cache hit: " + JSON.stringify(r.data));
    await fsp.writeFile(path.join(project, "src", "flame.glsl"), "void main() { /* shader v2 — edited, config untouched */ }\n", "utf8");
    const hashAfter = (await post(base, "/api/validate", { config: cfgNow })).data.hashes["01"];
    assert(hashAfter && hashBefore && hashAfter !== hashBefore, "shader-only edit changes chunk hash");
    r = await post(base, "/api/render", {});
    assert(r.data.ok && r.data.rendered === 1 && r.data.cached === 0, "shader-only edit forced fresh render: " + JSON.stringify(r.data));
    assert(r.data.cache_inputs && r.data.cache_inputs.hash, "render payload reports cache_inputs hash");
    r = await post(base, "/api/render", {});
    assert(r.data.ok && r.data.cached === 1 && r.data.rendered === 0, "edited inputs cache hit again");
    step("cache_inputs: unchanged hits cache, shader-only edit re-renders");

    // QA refresh
    r = await post(base, "/api/qa/refresh", {});
    assert(r.status === 200 && r.data.ok, "QA refresh ok");
    const report = r.data.report;
    assert(report.config_valid === true, "QA report says config valid");
    assert(Array.isArray(report.checks) && report.checks.length > 0, "QA report has checks");
    assert(report.counts.FAIL >= 1, "draft scaffold reports FAIL checks as expected: " + JSON.stringify(report.counts));
    assert(fs.existsSync(path.join(project, "review", "qa", "latest.json")), "QA report file saved");
    r = await getJson(base, "/api/state");
    assert(r.data.qa && r.data.qa.ran_at, "state includes QA report");
    step("QA refresh writes review/qa/latest.json with validator checks");

    // media Range + traversal
    res = await fetch(base + "/media?path=" + encodeURIComponent("review/sample.mp4"), { headers: { Range: "bytes=2-5" } });
    const body = await res.text();
    assert(res.status === 206 && body === "2345", "media Range request returns partial bytes: " + res.status + " " + body);
    res = await fetch(base + "/media?path=" + encodeURIComponent("../../etc/passwd"));
    assert([400, 403, 404].includes(res.status), "traversal rejected: " + res.status);
    step("media Range serving + path traversal refused");

    // audit log
    const auditLines = fs.readFileSync(path.join(project, "review", "audit-log.jsonl"), "utf8").trim().split(/\r?\n/).map((l) => JSON.parse(l));
    const actions = auditLines.map((a) => a.action);
    for (const needed of ["save", "render", "revert", "qa_refresh"]) {
      assert(actions.includes(needed), "audit log contains " + needed);
    }
    assert(auditLines.every((a) => a.ts && a.actor === "local-review-ui"), "audit entries timestamped/attributed");
    r = await getJson(base, "/api/audit");
    assert(r.data.audit.length >= 4, "audit API returns entries");
    step("audit log has save/render/revert/qa_refresh entries");

    ok = true;
    console.log("\nReview-UI Phase 1 smoke test PASSED (" + steps.length + " checks).");
  } finally {
    if (child) {
      try { child.kill(); } catch (e) { /* ignore */ }
      await new Promise((resolve) => {
        const t = setTimeout(() => { try { child.kill("SIGKILL"); } catch (e) { /* ignore */ } resolve(); }, 1500);
        child.once("exit", () => { clearTimeout(t); resolve(); });
      });
    }
    try { await fsp.rm(tmpRoot, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch (e) { /* leave temp dir if locked */ }
  }
  if (!ok) process.exit(1);
}

main().catch((err) => {
  console.error("\nReview-UI Phase 1 smoke test FAILED:");
  console.error(err && err.stack ? err.stack : err);
  process.exit(1);
});
