#!/usr/bin/env node
/*
 * Filmcraft Review-UI Phase 1 - local structured scene-control server.
 *
 * Local-only (127.0.0.1), zero external dependencies, no paid APIs.
 * Edits structured scene JSON only (no raw Three.js / free timeline editing),
 * saves versioned snapshots, renders changed scene chunks through a hash
 * cache when a render command is configured, refreshes QA, supports revert
 * and appends every action to review/audit-log.jsonl.
 *
 * Usage:
 *   node review-ui/server.cjs --project <project-dir> [--port 5180]
 *                             [--render-cmd "<cmd> ..."] [--python python]
 */
"use strict";

const http = require("node:http");
const fs = require("node:fs");
const fsp = require("node:fs/promises");
const path = require("node:path");
const crypto = require("node:crypto");
const { spawn } = require("node:child_process");
const { URL } = require("node:url");

const REPO_ROOT = path.resolve(__dirname, "..");
const STATIC_DIR = path.join(__dirname, "public");
const ALLOWED_MEDIA_EXT = new Set([
  ".mp4", ".mov", ".webm", ".m4a", ".mp3", ".wav", ".ogg",
  ".png", ".jpg", ".jpeg", ".webp",
]);
const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".mp4": "video/mp4",
  ".mov": "video/quicktime",
  ".webm": "video/webm",
  ".m4a": "audio/mp4",
  ".mp3": "audio/mpeg",
  ".wav": "audio/wav",
  ".ogg": "audio/ogg",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
};
const MAX_BODY_BYTES = 4 * 1024 * 1024;
const LOOPBACK_HOST = "127.0.0.1";

const HELP = `Filmcraft Review-UI Phase 1 (local, structured scene controls)

Usage:
  node review-ui/server.cjs --project <project-dir> [options]

Options:
  --project <dir>      Film project directory (must contain review/scene-config.json)
  --port <n>           Local port, default 5180; 0 picks a free port
  --render-cmd "<cmd>" Render command template (overrides review/render-config.json).
                       Placeholders: {scene} {scene_id} {slug} {chunk_key} {out}
                       {config} {project} {scene_json} {hash}
                       render-config.json may also declare cache_inputs (source/
                       shader/asset files hashed into every chunk key).
  --python <exe>       Python executable for QA refresh (default: env PYTHON or python)
  --help, -h           Show this help

Endpoints (localhost only):
  GET  /                      Structured editor UI
  GET  /api/state             Current config, validation, versions, clips, QA
  POST /api/validate          Validate a draft config + report change warnings
  POST /api/save              Validate, snapshot and save review/scene-config.json
  GET  /api/versions          List saved snapshots
  POST /api/revert            Restore a snapshot and record it in the audit log
  POST /api/render            Render changed scene chunks through the hash cache
  POST /api/qa/refresh        Run preflight/QA and save review/qa/latest.json
  GET  /api/audit             Recent audit-log entries
  GET  /media?path=<rel>      Project media with HTTP Range support

Security: binds 127.0.0.1 only, no external requests, writes only inside the
project's review/ directory, spawns render/QA commands with shell disabled.
`;

/* ------------------------------------------------------------------ args */

function parseArgs(argv) {
  const opts = {
    project: null,
    port: 5180,
    renderCmd: null,
    python: process.env.PYTHON || "python",
    help: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === "--help" || arg === "-h") opts.help = true;
    else if (arg === "--project" || arg === "--port" || arg === "--render-cmd" || arg === "--python") {
      if (i + 1 >= argv.length) throw new Error(`missing value for ${arg}`);
      const value = argv[++i];
      if (arg === "--project") opts.project = value;
      else if (arg === "--port") {
        const n = Number(value);
        if (!Number.isInteger(n) || n < 0 || n > 65535) throw new Error("--port must be an integer 0-65535");
        opts.port = n;
      } else if (arg === "--render-cmd") opts.renderCmd = value;
      else opts.python = value;
    } else {
      throw new Error(`unknown argument: ${arg}`);
    }
  }
  if (!opts.help && !opts.project) throw new Error("--project is required");
  return opts;
}

function splitCommandString(str) {
  const out = [];
  let cur = "";
  let quote = null;
  let has = false;
  for (let i = 0; i < str.length; i++) {
    const c = str[i];
    if (quote) {
      if (c === quote) quote = null;
      else if (c === "\\" && quote === '"' && i + 1 < str.length) cur += str[++i];
      else cur += c;
    } else if (c === '"' || c === "'") {
      quote = c;
      has = true;
    } else if (/\s/.test(c)) {
      if (has || cur.length) { out.push(cur); cur = ""; has = false; }
    } else {
      cur += c;
      has = true;
    }
  }
  if (quote) throw new Error("unterminated quote in command string");
  if (has || cur.length) out.push(cur);
  return out;
}

function normalizeCommand(value, fieldName) {
  if (value == null) return null;
  let arr;
  if (typeof value === "string") arr = splitCommandString(value);
  else if (Array.isArray(value) && value.every((x) => typeof x === "string")) arr = value.slice();
  else throw new Error(`${fieldName} must be a string or an array of strings`);
  if (!arr.length || !arr[0].trim()) throw new Error(`${fieldName} is empty`);
  return arr;
}

/* ---------------------------------------------------------------- helpers */

function stableStringify(value) {
  if (Array.isArray(value)) return "[" + value.map(stableStringify).join(",") + "]";
  if (value && typeof value === "object") {
    return "{" + Object.keys(value).sort().map((k) => JSON.stringify(k) + ":" + stableStringify(value[k])).join(",") + "}";
  }
  return JSON.stringify(value);
}

function sha256(text) {
  return crypto.createHash("sha256").update(text).digest("hex");
}

function isObject(v) { return v !== null && typeof v === "object" && !Array.isArray(v); }
function isInt(v) { return typeof v === "number" && Number.isInteger(v); }
function isNum(v) { return typeof v === "number" && Number.isFinite(v); }
function isNonEmptyString(v) { return typeof v === "string" && v.trim().length > 0; }

function isoNow() { return new Date().toISOString(); }

function safeName(str) {
  return String(str).replace(/[^A-Za-z0-9._-]+/g, "_").slice(0, 64) || "scene";
}

function withinDir(root, target) {
  const rel = path.relative(root, target);
  return rel === "" || (!rel.startsWith("..") && !path.isAbsolute(rel));
}

async function writeFileAtomic(file, text) {
  await fsp.mkdir(path.dirname(file), { recursive: true });
  const tmp = `${file}.${process.pid}.${Date.now()}.tmp`;
  await fsp.writeFile(tmp, text, "utf8");
  await fsp.rename(tmp, file);
}

/* ------------------------------------------------------------- validation */

const ANCHORS = new Set(["left", "center", "right"]);
const SIDES = new Set(["top", "bottom", "left", "right"]);
const CLAIM_RE = /(\d|%|\$|\u20ac|\u00a3|\b(percent|million|billion|trillion|degrees?|celsius|fahrenheit|watts?|volts?|amps?|hertz|hz|kg|km|mph|lbs?|pounds?|dollars?|metres?|meters?|miles?|seconds?|minutes?|hours?|years?|largest|smallest|fastest|oldest|newest|only|never|always|every|all)\b)/i;

function chunkHash(scene, globals, inputsHash = "") {
  const copy = JSON.parse(JSON.stringify(scene));
  if (copy.render && typeof copy.render === "object") delete copy.render.dirty_note;
  const payload = {
    scene: copy,
    globals: {
      fps: globals.fps, width: globals.width, height: globals.height,
      look_tokens: globals.look_tokens,
    },
  };
  // render_inputs is present only when render-config.json declares
  // cache_inputs, so projects without it keep their existing chunk hashes.
  if (inputsHash) payload.render_inputs = inputsHash;
  return sha256(stableStringify(payload));
}

function normalizeCacheInputs(value) {
  if (value == null) return [];
  if (!Array.isArray(value) || !value.every((x) => typeof x === "string" && x.trim())) {
    throw new Error("cache_inputs must be an array of non-empty strings");
  }
  return value.slice();
}

const CACHE_SKIP_DIRS = new Set(["node_modules", ".git", "render-cache", "versions", "out", ".remotion", "__pycache__"]);

async function hashFileSha256(file) {
  const h = crypto.createHash("sha256");
  for await (const chunk of fs.createReadStream(file)) h.update(chunk);
  return h.digest("hex");
}

/**
 * Hash the render inputs declared in render-config.json `cache_inputs`
 * (files or directories; {project}/, {repo}/ or project-relative paths).
 * Returns { hash, entries: [{path, sha256}], errors: [strings] }.
 * `hash` is "" when no cache_inputs are declared (legacy behaviour).
 */
async function computeRenderInputs(ctx, cacheInputs) {
  if (!cacheInputs || !cacheInputs.length) return { hash: "", entries: [], errors: [] };
  const entries = [];
  const errors = [];
  const seen = new Set();
  async function collect(abs, labelRoot, labelPrefix) {
    let stat;
    try { stat = await fsp.stat(abs); }
    catch { errors.push(`cache_inputs entry not found: ${abs}`); return; }
    if (stat.isFile()) {
      if (!withinDir(labelRoot, abs)) { errors.push(`cache_inputs path escapes its root: ${abs}`); return; }
      const label = labelPrefix + path.relative(labelRoot, abs).split(path.sep).join("/");
      if (seen.has(label)) return;
      seen.add(label);
      entries.push({ abs, label });
      return;
    }
    if (!stat.isDirectory()) return;
    let names;
    try { names = (await fsp.readdir(abs, { withFileTypes: true })).sort((a, b) => a.name.localeCompare(b.name)); }
    catch (e) { errors.push(`cache_inputs unreadable directory ${abs}: ${e.message}`); return; }
    for (const ent of names) {
      if (ent.isDirectory()) {
        if (CACHE_SKIP_DIRS.has(ent.name)) continue;
        await collect(path.join(abs, ent.name), labelRoot, labelPrefix);
      } else if (ent.isFile()) {
        await collect(path.join(abs, ent.name), labelRoot, labelPrefix);
      }
    }
  }
  for (const rawEntry of cacheInputs) {
    let base = ctx.project;
    let prefix = "";
    let rest = rawEntry;
    if (rawEntry.startsWith("{project}/")) { base = ctx.project; rest = rawEntry.slice("{project}/".length); }
    else if (rawEntry.startsWith("{repo}/")) { base = REPO_ROOT; prefix = "repo:"; rest = rawEntry.slice("{repo}/".length); }
    else if (/\{[a-z_]+\}/.test(rawEntry)) { errors.push(`cache_inputs entry uses an unsupported placeholder: ${rawEntry} (supported: {project}/, {repo}/)`); continue; }
    const abs = path.resolve(base, rest);
    if (!withinDir(base, abs)) { errors.push(`cache_inputs entry escapes its root: ${rawEntry}`); continue; }
    await collect(abs, base, prefix);
  }
  entries.sort((a, b) => a.label.localeCompare(b.label));
  const hashed = [];
  for (const e of entries) {
    try { hashed.push({ path: e.label, sha256: await hashFileSha256(e.abs) }); }
    catch (err) { errors.push(`cache_inputs unreadable file ${e.abs}: ${err.message}`); }
  }
  const hash = hashed.length ? sha256(stableStringify({ cache_inputs: hashed })) : "";
  return { hash, entries: hashed, errors };
}

async function inputsHashFor(ctx, renderCfg) {
  const inputs = await computeRenderInputs(ctx, renderCfg && renderCfg.cacheInputs);
  return inputs;
}

function sceneTexts(scene) {
  const out = [];
  for (const c of Array.isArray(scene.captions) ? scene.captions : []) {
    if (c && typeof c.text === "string") out.push({ kind: "caption", id: String(c.id ?? ""), text: c.text });
  }
  for (const l of Array.isArray(scene.labels) ? scene.labels : []) {
    if (l && typeof l.text === "string") out.push({ kind: "label", id: String(l.id ?? ""), text: l.text });
  }
  return out;
}

function validateConfig(config, oldConfig, inputsHash = "") {
  const errors = [];
  const warnings = [];
  const err = (m) => errors.push(m);
  const warn = (m) => warnings.push(m);

  if (!isObject(config)) {
    return { valid: false, errors: ["config must be a JSON object"], warnings, changed_scenes: [], hashes: {} };
  }
  if (!isInt(config.schema_version) || config.schema_version < 1) err("schema_version must be a positive integer");
  if (!isInt(config.film_number) || config.film_number < 1) err("film_number must be a positive integer");
  if (!isNonEmptyString(config.title)) err("title must be a non-empty string");
  if (!isNum(config.fps) || config.fps <= 0) err("fps must be a positive number");
  if (!isInt(config.width) || config.width <= 0 || config.width % 2) err("width must be a positive even integer");
  if (!isInt(config.height) || config.height <= 0 || config.height % 2) err("height must be a positive even integer");

  const lt = config.look_tokens;
  let sizes = [];
  if (!isObject(lt)) err("look_tokens must be an object");
  else {
    if (!isNonEmptyString(lt.palette)) err("look_tokens.palette must be a non-empty string");
    if (!Array.isArray(lt.grade) || !lt.grade.length || !lt.grade.every(isNonEmptyString)) {
      err("look_tokens.grade must be a non-empty array of strings");
    }
    if (!Array.isArray(lt.caption_sizes) || !lt.caption_sizes.length || !lt.caption_sizes.every(isNonEmptyString)) {
      err("look_tokens.caption_sizes must be a non-empty array of strings");
    } else {
      sizes = lt.caption_sizes;
    }
    const sz = lt.caption_safe_zone;
    if (!isObject(sz)) err("look_tokens.caption_safe_zone must be an object");
    else {
      for (const k of ["x", "y", "w", "h"]) {
        if (!isNum(sz[k]) || sz[k] < 0 || sz[k] > 1) err(`look_tokens.caption_safe_zone.${k} must be 0..1`);
      }
      if (isNum(sz.x) && isNum(sz.y) && isNum(sz.w) && isNum(sz.h)) {
        if (sz.w <= 0 || sz.h <= 0) err("caption safe zone w/h must be > 0");
        if (sz.x + sz.w > 1.0001 || sz.y + sz.h > 1.0001) err("caption safe zone must fit inside the frame");
      }
    }
  }

  if (!Array.isArray(config.scenes) || !config.scenes.length) {
    err("scenes must be a non-empty array");
    return { valid: errors.length === 0, errors, warnings, changed_scenes: [], hashes: {} };
  }

  const ids = new Set();
  const chunkKeys = new Set();
  const ranges = [];
  config.scenes.forEach((scene, idx) => {
    const tag = isObject(scene) && isNonEmptyString(scene.id) ? `scene ${scene.id}` : `scene #${idx + 1}`;
    if (!isObject(scene)) { err(`${tag} must be an object`); return; }
    if (!isNonEmptyString(scene.id)) err(`${tag}: id is required`);
    else if (ids.has(scene.id)) err(`${tag}: duplicate scene id`);
    else ids.add(scene.id);
    if (!isNonEmptyString(scene.slug)) err(`${tag}: slug is required`);
    if (!isNonEmptyString(scene.title)) err(`${tag}: title is required`);
    if (!isInt(scene.start_frame) || scene.start_frame < 0) err(`${tag}: start_frame must be a non-negative integer`);
    if (!isInt(scene.end_frame) || scene.end_frame < 0) err(`${tag}: end_frame must be a non-negative integer`);
    const len = isInt(scene.start_frame) && isInt(scene.end_frame) ? scene.end_frame - scene.start_frame : 0;
    if (isInt(scene.start_frame) && isInt(scene.end_frame)) {
      if (scene.end_frame <= scene.start_frame) err(`${tag}: end_frame must be greater than start_frame`);
      else ranges.push({ tag, start: scene.start_frame, end: scene.end_frame, id: scene.id });
    }
    if (scene.handle_frames !== undefined && (!isInt(scene.handle_frames) || scene.handle_frames < 0)) {
      err(`${tag}: handle_frames must be a non-negative integer`);
    }
    if (!isObject(scene.trim)) err(`${tag}: trim {in,out} is required`);
    else {
      if (!isNum(scene.trim.in) || scene.trim.in < 0) err(`${tag}: trim.in must be >= 0`);
      if (!isNum(scene.trim.out) || scene.trim.out < 0) err(`${tag}: trim.out must be >= 0`);
      if (isNum(scene.trim.in) && isNum(scene.trim.out) && scene.trim.out < scene.trim.in) {
        err(`${tag}: trim.out must be >= trim.in`);
      }
    }
    if (!isObject(scene.visibility)) err(`${tag}: visibility object is required`);
    else {
      for (const k of ["captions", "labels", "arrows", "wink"]) {
        if (typeof scene.visibility[k] !== "boolean") err(`${tag}: visibility.${k} must be boolean`);
      }
    }

    const capIds = new Set();
    if (!Array.isArray(scene.captions)) err(`${tag}: captions must be a list`);
    else {
      scene.captions.forEach((c, ci) => {
        const ct = `${tag} caption #${ci + 1}`;
        if (!isObject(c)) { err(`${ct}: must be an object`); return; }
        if (!isNonEmptyString(c.id)) err(`${ct}: id is required`);
        else if (capIds.has(c.id)) err(`${ct}: duplicate caption id`);
        else capIds.add(c.id);
        if (!isNonEmptyString(c.text)) err(`${ct}: text is required`);
        if (!isInt(c.start_frame) || !isInt(c.end_frame)) err(`${ct}: start_frame/end_frame must be integers`);
        else if (len > 0 && (c.start_frame < 0 || c.end_frame <= c.start_frame || c.end_frame > len)) {
          err(`${ct}: frames ${c.start_frame}..${c.end_frame} must fit inside local scene frames 0..${len}`);
        }
        if (!isNonEmptyString(c.size)) err(`${ct}: size is required`);
        else if (sizes.length && !sizes.includes(c.size)) err(`${ct}: size "${c.size}" is not in look_tokens.caption_sizes`);
        if (typeof c.safe_zone !== "boolean") err(`${ct}: safe_zone must be boolean`);
        else if (c.safe_zone === false) warn(`${ct} (${c.id}): safe_zone is off; check legibility at 360 px`);
      });
      const sortedCaps = scene.captions.filter((c) => isObject(c) && isInt(c.start_frame) && isInt(c.end_frame))
        .slice().sort((a, b) => a.start_frame - b.start_frame);
      for (let i = 1; i < sortedCaps.length; i++) {
        if (sortedCaps[i].start_frame < sortedCaps[i - 1].end_frame) {
          warn(`${tag}: captions ${sortedCaps[i - 1].id} and ${sortedCaps[i].id} overlap in time`);
        }
      }
    }

    const labIds = new Set();
    if (!Array.isArray(scene.labels)) err(`${tag}: labels must be a list`);
    else {
      scene.labels.forEach((l, li) => {
        const lt2 = `${tag} label #${li + 1}`;
        if (!isObject(l)) { err(`${lt2}: must be an object`); return; }
        if (!isNonEmptyString(l.id)) err(`${lt2}: id is required`);
        else if (labIds.has(l.id)) err(`${lt2}: duplicate label id`);
        else labIds.add(l.id);
        if (typeof l.text !== "string") err(`${lt2}: text must be a string`);
        if (!isNum(l.x) || l.x < 0 || l.x > 1) err(`${lt2}: x must be 0..1`);
        if (!isNum(l.y) || l.y < 0 || l.y > 1) err(`${lt2}: y must be 0..1`);
        if (!ANCHORS.has(l.anchor)) err(`${lt2}: anchor must be left, center or right`);
        if (!SIDES.has(l.side)) err(`${lt2}: side must be top, bottom, left or right`);
        if (typeof l.show !== "boolean") err(`${lt2}: show must be boolean`);
        if (typeof l.leader !== "boolean") err(`${lt2}: leader must be boolean`);
        if (!isNum(l.opacity) || l.opacity < 0 || l.opacity > 1) err(`${lt2}: opacity must be 0..1`);
        if (isNum(l.x) && isNum(l.y) && (l.x < 0.03 || l.x > 0.97 || l.y < 0.03 || l.y > 0.97)) {
          warn(`${lt2} (${l.id}): label sits close to the frame edge`);
        }
      });
    }

    if (!isObject(scene.look)) err(`${tag}: look object is required`);
    else {
      if (!isNonEmptyString(scene.look.token)) err(`${tag}: look.token is required`);
      else if (isObject(lt) && Array.isArray(lt.grade) && lt.grade.length && !lt.grade.includes(scene.look.token)) {
        err(`${tag}: look.token "${scene.look.token}" is not in look_tokens.grade`);
      }
      for (const k of ["opacity", "grain", "vignette"]) {
        if (!isNum(scene.look[k]) || scene.look[k] < 0 || scene.look[k] > 1) err(`${tag}: look.${k} must be 0..1`);
      }
    }

    if (!isObject(scene.music)) err(`${tag}: music object is required`);
    else {
      const m = scene.music;
      if (!isNonEmptyString(m.candidate)) err(`${tag}: music.candidate is required`);
      if (!isNonEmptyString(m.cue)) err(`${tag}: music.cue is required`);
      if (!isNum(m.source_in_sec) || m.source_in_sec < 0) err(`${tag}: music.source_in_sec must be >= 0`);
      if (!isNum(m.source_out_sec) || m.source_out_sec < 0) err(`${tag}: music.source_out_sec must be >= 0`);
      if (isNum(m.source_in_sec) && isNum(m.source_out_sec) && m.source_out_sec <= m.source_in_sec) {
        err(`${tag}: music.source_out_sec must be greater than source_in_sec`);
      }
      if (!isNum(m.crossfade_sec) || m.crossfade_sec < 0 || m.crossfade_sec > 5) err(`${tag}: music.crossfade_sec must be 0..5`);
      if (!isObject(m.stems)) err(`${tag}: music.stems is required`);
      else {
        for (const k of ["music_db", "ambience_db", "foley_db", "voice_db"]) {
          if (!isNum(m.stems[k]) || m.stems[k] < -60 || m.stems[k] > 12) err(`${tag}: music.stems.${k} must be -60..12`);
        }
      }
      if (!isNum(m.master_target_lufs) || m.master_target_lufs < -24 || m.master_target_lufs > -8) {
        err(`${tag}: music.master_target_lufs must be -24..-8`);
      }
    }

    if (!isObject(scene.render)) err(`${tag}: render object is required`);
    else {
      if (!isNonEmptyString(scene.render.chunk_key)) err(`${tag}: render.chunk_key is required`);
      else if (chunkKeys.has(scene.render.chunk_key)) err(`${tag}: duplicate render.chunk_key`);
      else chunkKeys.add(scene.render.chunk_key);
      if (typeof scene.render.dirty_note !== "string") err(`${tag}: render.dirty_note must be a string`);
    }
  });

  ranges.sort((a, b) => a.start - b.start);
  for (let i = 1; i < ranges.length; i++) {
    if (ranges[i].start < ranges[i - 1].end) {
      err(`${ranges[i - 1].tag} and ${ranges[i].tag} overlap in frames ${ranges[i].start}..${Math.min(ranges[i - 1].end, ranges[i].end)}`);
    }
  }

  /* compare against old config for structural warnings and change lists */
  const changedScenes = [];
  const hashes = {};
  const globals = { fps: config.fps, width: config.width, height: config.height, look_tokens: config.look_tokens };
  const oldScenes = new Map();
  if (isObject(oldConfig) && Array.isArray(oldConfig.scenes)) {
    for (const s of oldConfig.scenes) if (isObject(s) && isNonEmptyString(s.id)) oldScenes.set(s.id, s);
  }
  const oldGlobals = isObject(oldConfig)
    ? { fps: oldConfig.fps, width: oldConfig.width, height: oldConfig.height, look_tokens: oldConfig.look_tokens }
    : null;
  const globalChanged = oldGlobals && stableStringify(oldGlobals) !== stableStringify(globals);

  for (const scene of config.scenes) {
    if (!isObject(scene) || !isNonEmptyString(scene.id)) continue;
    const key = isObject(scene.render) && isNonEmptyString(scene.render.chunk_key) ? scene.render.chunk_key : scene.slug || scene.id;
    hashes[scene.id] = chunkHash(scene, globals, inputsHash);
    const old = oldScenes.get(scene.id);
    if (!old) {
      changedScenes.push({ scene_id: scene.id, chunk_key: key, changes: ["new scene"] });
      continue;
    }
    const changes = [];
    if (stableStringify(old) !== stableStringify(scene)) {
      for (const k of ["title", "slug", "start_frame", "end_frame", "handle_frames", "trim", "visibility", "look", "music", "render"]) {
        if (stableStringify(old[k]) !== stableStringify(scene[k])) changes.push(k);
      }
      const oldCaps = new Map((old.captions || []).filter(isObject).map((c) => [c.id, c]));
      const newCaps = new Map((scene.captions || []).filter(isObject).map((c) => [c.id, c]));
      let capDiff = false;
      for (const [id, c] of newCaps) {
        const o = oldCaps.get(id);
        if (!o || stableStringify(o) !== stableStringify(c)) {
          capDiff = true;
          if (!o || o.text !== c.text) {
            if (CLAIM_RE.test(String(c.text || ""))) {
              warn(`scene ${scene.id} caption ${id}: claim-sensitive text changed; verify against the claim ledger and update it if the claim moved`);
            }
          }
        }
      }
      for (const id of oldCaps.keys()) if (!newCaps.has(id)) capDiff = true;
      if (capDiff) changes.push("captions");

      const oldLabs = new Map((old.labels || []).filter(isObject).map((l) => [l.id, l]));
      const newLabs = new Map((scene.labels || []).filter(isObject).map((l) => [l.id, l]));
      let labDiff = false;
      for (const [id, l] of newLabs) {
        const o = oldLabs.get(id);
        if (!o || stableStringify(o) !== stableStringify(l)) {
          labDiff = true;
          if (!o || o.text !== l.text) {
            if (CLAIM_RE.test(String(l.text || ""))) {
              warn(`scene ${scene.id} label ${id}: claim-sensitive text changed; verify against the claim ledger and update it if the claim moved`);
            }
          }
        }
      }
      for (const id of oldLabs.keys()) if (!newLabs.has(id)) labDiff = true;
      if (labDiff) changes.push("labels");

      if ((old.look && old.look.token) !== (scene.look && scene.look.token)) {
        warn(`scene ${scene.id}: look token changed; a blind matched A/B is required if this scene was already APPROVED_LOCKED`);
      }
      if ((old.music && old.music.candidate) !== (scene.music && scene.music.candidate)) {
        warn(`scene ${scene.id}: music candidate changed; verify the owner's music choice and licence ledger`);
      }
      if (old.visibility && scene.visibility && old.visibility.wink !== scene.visibility.wink) {
        warn(`scene ${scene.id}: wink visibility changed; confirm it is claim-safe and matches the approved scene notes`);
      }
      if (changes.length) changedScenes.push({ scene_id: scene.id, chunk_key: key, changes });
    }
  }
  for (const id of oldScenes.keys()) {
    if (!config.scenes.some((s) => isObject(s) && s.id === id)) {
      warn(`scene ${id} was removed; the render cache keeps old chunks until pruned manually`);
    }
  }
  if (globalChanged) {
    warn("global look tokens / fps / size changed; every scene chunk hash changed and needs re-render");
  }
  if (!oldConfig && !changedScenes.length) {
    // initial draft: no warnings
  }

  return { valid: errors.length === 0, errors, warnings, changed_scenes: changedScenes, hashes };
}

/* --------------------------------------------------------------- project */

function makeProject(projectDir) {
  const project = path.resolve(projectDir);
  return {
    project,
    dir: project,
    reviewDir: path.join(project, "review"),
    configPath: path.join(project, "review", "scene-config.json"),
    versionsDir: path.join(project, "review", "versions"),
    auditPath: path.join(project, "review", "audit-log.jsonl"),
    renderConfigPath: path.join(project, "review", "render-config.json"),
    cacheDir: path.join(project, "review", "render-cache"),
    manifestPath: path.join(project, "review", "render-cache", "manifest.json"),
    qaDir: path.join(project, "review", "qa"),
    qaReportPath: path.join(project, "review", "qa", "latest.json"),
  };
}

async function readJsonSafe(file) {
  try {
    return JSON.parse((await fsp.readFile(file, "utf8")).replace(/^\uFEFF/, ""));
  } catch (e) {
    if (e && e.code === "ENOENT") return null;
    throw e;
  }
}

async function readAudit(ctx, limit = 100) {
  try {
    const text = await fsp.readFile(ctx.auditPath, "utf8");
    const lines = text.split(/\r?\n/).filter((l) => l.trim());
    return lines.slice(-limit).map((l) => { try { return JSON.parse(l); } catch { return { raw: l }; } }).reverse();
  } catch (e) {
    if (e && e.code === "ENOENT") return [];
    throw e;
  }
}

async function appendAudit(ctx, action, detail = {}) {
  await fsp.mkdir(ctx.reviewDir, { recursive: true });
  const entry = { ts: isoNow(), action, actor: "local-review-ui", pid: process.pid, ...detail };
  await fsp.appendFile(ctx.auditPath, JSON.stringify(entry) + "\n", "utf8");
  return entry;
}

async function listVersions(ctx) {
  let names = [];
  try { names = await fsp.readdir(ctx.versionsDir); } catch (e) { if (!e || e.code !== "ENOENT") throw e; }
  const files = names.filter((n) => /^v\d{4,}\.json$/.test(n)).sort();
  const out = [];
  for (const file of files) {
    const full = path.join(ctx.versionsDir, file);
    try {
      const stat = await fsp.stat(full);
      const data = await readJsonSafe(full);
      out.push({
        version: file.replace(/\.json$/, ""),
        file,
        saved_at: stat.mtime.toISOString(),
        size: stat.size,
        hash: data ? sha256(stableStringify(data)) : null,
        scenes: data && Array.isArray(data.scenes) ? data.scenes.length : null,
        title: data && typeof data.title === "string" ? data.title : null,
      });
    } catch {
      out.push({ version: file.replace(/\.json$/, ""), file, error: "unreadable snapshot" });
    }
  }
  return out.reverse();
}

async function nextVersionName(ctx) {
  const versions = await listVersions(ctx);
  let max = 0;
  for (const v of versions) {
    const m = /^v(\d+)$/.exec(v.version || "");
    if (m) max = Math.max(max, Number(m[1]));
  }
  return "v" + String(max + 1).padStart(4, "0");
}

async function readManifest(ctx) {
  const m = await readJsonSafe(ctx.manifestPath);
  return isObject(m) && isObject(m.entries) ? m : { entries: {} };
}

async function loadRenderConfig(ctx, cliRenderCmd) {
  let cfg = {};
  try {
    const parsed = await readJsonSafe(ctx.renderConfigPath);
    if (isObject(parsed)) cfg = parsed;
  } catch (e) {
    throw new Error(`review/render-config.json is not valid JSON: ${e.message}`);
  }
  let renderCommand = null;
  if (cliRenderCmd != null) renderCommand = normalizeCommand(cliRenderCmd, "--render-cmd");
  else if (cfg.render_command != null) renderCommand = normalizeCommand(cfg.render_command, "render_command");
  let qaCommand = null;
  if (cfg.qa_command != null) qaCommand = normalizeCommand(cfg.qa_command, "qa_command");
  let timeout = 300000;
  if (cfg.timeout_ms != null) {
    if (!isInt(cfg.timeout_ms) || cfg.timeout_ms < 1000 || cfg.timeout_ms > 3600000) {
      throw new Error("render-config.json timeout_ms must be an integer 1000..3600000");
    }
    timeout = cfg.timeout_ms;
  }
  const cacheInputs = normalizeCacheInputs(cfg.cache_inputs);
  return { renderCommand, qaCommand, timeoutMs: timeout, cacheInputs };
}

async function listMedia(ctx) {
  const media = [];
  const roots = [
    { dir: path.join(ctx.project, "review"), maxDepth: 3, labelPrefix: "" },
    { dir: path.join(ctx.project, "out"), maxDepth: 2, labelPrefix: "" },
    { dir: path.join(ctx.project, "audio"), maxDepth: 3, labelPrefix: "" },
    { dir: path.join(ctx.project, "qa"), maxDepth: 2, labelPrefix: "" },
  ];
  async function walk(dir, depth, found) {
    if (depth < 0) return;
    let entries;
    try { entries = await fsp.readdir(dir, { withFileTypes: true }); } catch { return; }
    for (const ent of entries) {
      if (ent.name.startsWith(".") || ent.name === "node_modules" || ent.name === "render-cache" || ent.name === "versions") continue;
      const full = path.join(dir, ent.name);
      if (ent.isDirectory()) await walk(full, depth - 1, found);
      else if (ent.isFile() && ALLOWED_MEDIA_EXT.has(path.extname(ent.name).toLowerCase())) {
        found.push(full);
      }
    }
  }
  const seen = new Set();
  for (const r of roots) {
    const found = [];
    await walk(r.dir, r.maxDepth, found);
    found.sort();
    for (const full of found) {
      const rel = path.relative(ctx.project, full).split(path.sep).join("/");
      if (seen.has(rel)) continue;
      seen.add(rel);
      const ext = path.extname(full).toLowerCase();
      const stat = await fsp.stat(full).catch(() => null);
      if (!stat) continue;
      media.push({
        path: rel,
        label: r.labelPrefix + rel,
        kind: [".mp4", ".mov", ".webm"].includes(ext) ? "video"
          : [".m4a", ".mp3", ".wav", ".ogg"].includes(ext) ? "audio" : "image",
        size: stat.size,
        url: "/media?path=" + encodeURIComponent(rel),
      });
    }
  }
  media.sort((a, b) => {
    const rank = (m) => m.kind === "video" ? 0 : m.kind === "audio" ? 1 : 2;
    return rank(a) - rank(b) || a.path.localeCompare(b.path);
  });
  return media.slice(0, 120);
}

function runProcess(cmd, args, opts = {}) {
  return new Promise((resolve) => {
    let child;
    try {
      child = spawn(cmd, args, {
        cwd: opts.cwd, shell: false, windowsHide: true,
        stdio: ["ignore", "pipe", "pipe"],
        env: { ...process.env, PYTHONIOENCODING: "utf-8" },
      });
    } catch (e) {
      resolve({ code: -1, stdout: "", stderr: String(e && e.message || e), timed_out: false, spawn_error: true });
      return;
    }
    let stdout = "";
    let stderr = "";
    let timedOut = false;
    let killTimer = null;
    const limit = 2 * 1024 * 1024;
    const cap = (buf, chunk) => buf.length < limit ? buf + chunk.toString("utf8") : buf;
    child.stdout.on("data", (d) => { stdout = cap(stdout, d); });
    child.stderr.on("data", (d) => { stderr = cap(stderr, d); });
    const timer = opts.timeoutMs ? setTimeout(() => {
      timedOut = true;
      try { child.kill("SIGTERM"); } catch { /* ignore */ }
      killTimer = setTimeout(() => { try { child.kill("SIGKILL"); } catch { /* ignore */ } }, 3000);
    }, opts.timeoutMs) : null;
    child.on("error", (e) => {
      if (timer) clearTimeout(timer);
      if (killTimer) clearTimeout(killTimer);
      resolve({ code: -1, stdout, stderr: stderr + "\n" + String(e && e.message || e), timed_out: timedOut, spawn_error: true });
    });
    child.on("close", (code) => {
      if (timer) clearTimeout(timer);
      if (killTimer) clearTimeout(killTimer);
      resolve({ code: typeof code === "number" ? code : -1, stdout, stderr, timed_out: timedOut, spawn_error: false });
    });
  });
}

function substituteArgs(template, vars) {
  return template.map((arg) => arg.replace(/\{([a-z_]+)\}/g, (m, key) => {
    return Object.prototype.hasOwnProperty.call(vars, key) ? String(vars[key]) : m;
  }));
}

/* -------------------------------------------------------------- HTTP utils */

function sendJson(res, status, payload) {
  const body = JSON.stringify(payload, null, 2) + "\n";
  res.writeHead(status, {
    "Content-Type": "application/json; charset=utf-8",
    "Content-Length": Buffer.byteLength(body),
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
  });
  res.end(body);
}

function sendError(res, status, message, extra = {}) {
  sendJson(res, status, { ok: false, error: message, ...extra });
}

async function readBodyJson(req) {
  return new Promise((resolve, reject) => {
    let size = 0;
    const chunks = [];
    req.on("data", (c) => {
      size += c.length;
      if (size > MAX_BODY_BYTES) {
        reject(Object.assign(new Error("request body too large"), { status: 413 }));
        req.destroy();
        return;
      }
      chunks.push(c);
    });
    req.on("end", () => {
      if (!chunks.length) { resolve({}); return; }
      try {
        const data = JSON.parse(Buffer.concat(chunks).toString("utf8"));
        if (!isObject(data)) reject(Object.assign(new Error("JSON body must be an object"), { status: 400 }));
        else resolve(data);
      } catch {
        reject(Object.assign(new Error("request body is not valid JSON"), { status: 400 }));
      }
    });
    req.on("error", (e) => reject(Object.assign(e, { status: 400 })));
  });
}

/* ------------------------------------------------------------- API handlers */

async function handleState(ctx, renderCfg) {
  let config = null;
  let loadError = null;
  try { config = await readJsonSafe(ctx.configPath); }
  catch (e) { loadError = `could not parse review/scene-config.json: ${e.message}`; }
  const oldForValidation = null;
  const inputs = await inputsHashFor(ctx, renderCfg);
  const validation = config ? validateConfig(config, oldForValidation, inputs.hash) : { valid: false, errors: [loadError || "review/scene-config.json not found"], warnings: [], changed_scenes: [], hashes: {} };
  for (const e of inputs.errors) validation.warnings.push(e);
  const versions = await listVersions(ctx);
  const manifest = await readManifest(ctx);
  const qa = await readJsonSafe(ctx.qaReportPath);
  const audit = await readAudit(ctx, 60);
  const media = await listMedia(ctx);
  let renderer = { configured: false, command: null, source: null };
  try {
    if (renderCfg.renderCommand) {
      renderer = { configured: true, command: renderCfg.renderCommand, source: "cli" };
    } else if (renderCfg.configRenderCommand) {
      renderer = { configured: true, command: renderCfg.configRenderCommand, source: "review/render-config.json" };
    }
  } catch { /* handled when loading render config */ }
  const cacheSummary = {};
  if (config && Array.isArray(config.scenes)) {
    const globals = { fps: config.fps, width: config.width, height: config.height, look_tokens: config.look_tokens };
    for (const scene of config.scenes) {
      if (!isObject(scene) || !isNonEmptyString(scene.id)) continue;
      const hash = chunkHash(scene, globals, inputs.hash);
      const hit = manifest.entries && manifest.entries[hash];
      const key = isObject(scene.render) ? scene.render.chunk_key : scene.id;
      let cached = false;
      let output = null;
      if (hit && hit.output) {
        const outPath = path.join(ctx.cacheDir, hit.output);
        if (withinDir(ctx.cacheDir, outPath)) {
          try { await fsp.access(outPath); cached = true; output = hit.output; } catch { /* missing file */ }
        }
      }
      cacheSummary[key] = { scene_id: scene.id, chunk_key: key, hash, cached, output, inputs_hash: inputs.hash || null };
    }
  }
  return {
    ok: true,
    project: ctx.project,
    config_exists: Boolean(config),
    config,
    validation,
    versions,
    cache: cacheSummary,
    cache_inputs: { files: inputs.entries.length, hash: inputs.hash || null, errors: inputs.errors },
    renderer: { configured: renderer.configured, command: renderer.command, source: renderer.source },
    media,
    qa,
    audit,
    paths: {
      config: "review/scene-config.json",
      versions: "review/versions/",
      audit: "review/audit-log.jsonl",
      cache: "review/render-cache/",
      qa: "review/qa/latest.json",
    },
  };
}

async function handleValidate(ctx, body, renderCfg) {
  const oldConfig = await readJsonSafe(ctx.configPath).catch(() => null);
  const config = body.config;
  const inputs = await inputsHashFor(ctx, renderCfg);
  const result = validateConfig(config, oldConfig, inputs.hash);
  for (const e of inputs.errors) result.warnings.push(e);
  return { ok: true, ...result };
}

async function handleSave(ctx, body, renderCfg) {
  const config = body.config;
  const note = typeof body.note === "string" ? body.note.trim() : "";
  const oldConfig = await readJsonSafe(ctx.configPath).catch(() => null);
  const inputs = await inputsHashFor(ctx, renderCfg);
  const result = validateConfig(config, oldConfig, inputs.hash);
  for (const e of inputs.errors) result.warnings.push(e);
  if (!result.valid) {
    return { status: 422, payload: { ok: false, error: "configuration has validation errors", errors: result.errors, warnings: result.warnings } };
  }
  const version = await nextVersionName(ctx);
  const snapshotPath = path.join(ctx.versionsDir, version + ".json");
  const text = JSON.stringify(config, null, 2) + "\n";
  await writeFileAtomic(snapshotPath, text);
  await writeFileAtomic(ctx.configPath, text);
  const hash = sha256(stableStringify(config));
  const audit = await appendAudit(ctx, "save", {
    version,
    config_hash: hash,
    note,
    changed_scenes: result.changed_scenes,
    warnings: result.warnings,
  });
  return {
    status: 200,
    payload: {
      ok: true, version, hash, warnings: result.warnings, errors: [],
      changed_scenes: result.changed_scenes, config, audit,
    },
  };
}

async function handleRevert(ctx, body, renderCfg) {
  const version = typeof body.version === "string" ? body.version.trim() : "";
  if (!/^v\d{4,}$/.test(version)) {
    return { status: 400, payload: { ok: false, error: "version must look like v0001" } };
  }
  const snapPath = path.join(ctx.versionsDir, version + ".json");
  let snapshot;
  try { snapshot = await readJsonSafe(snapPath); }
  catch (e) { return { status: 422, payload: { ok: false, error: `snapshot is not valid JSON: ${e.message}` } }; }
  if (!snapshot) return { status: 404, payload: { ok: false, error: `version not found: ${version}` } };
  const current = await readJsonSafe(ctx.configPath).catch(() => null);
  const inputs = await inputsHashFor(ctx, renderCfg);
  const result = validateConfig(snapshot, current || null, inputs.hash);
  if (!result.valid) {
    return { status: 422, payload: { ok: false, error: "snapshot fails current validation", errors: result.errors } };
  }
  const text = JSON.stringify(snapshot, null, 2) + "\n";
  await writeFileAtomic(ctx.configPath, text);
  const hash = sha256(stableStringify(snapshot));
  const audit = await appendAudit(ctx, "revert", {
    to_version: version,
    from_hash: current ? sha256(stableStringify(current)) : null,
    config_hash: hash,
    warnings: result.warnings,
  });
  return { status: 200, payload: { ok: true, version, hash, config: snapshot, warnings: result.warnings, audit } };
}

async function handleRender(ctx, renderCfg) {
  const config = await readJsonSafe(ctx.configPath);
  if (!config) return { status: 404, payload: { ok: false, error: "review/scene-config.json not found; save a config first" } };
  const inputs = await inputsHashFor(ctx, renderCfg);
  if (inputs.errors.length) {
    return { status: 422, payload: { ok: false, error: "render-config cache_inputs could not be hashed; fix the listed paths before rendering", errors: inputs.errors } };
  }
  const validation = validateConfig(config, null, inputs.hash);
  if (!validation.valid) {
    return { status: 422, payload: { ok: false, error: "current scene-config.json is invalid", errors: validation.errors } };
  }
  const globals = { fps: config.fps, width: config.width, height: config.height, look_tokens: config.look_tokens };
  const manifest = await readManifest(ctx);
  manifest.entries = isObject(manifest.entries) ? manifest.entries : {};
  await fsp.mkdir(ctx.cacheDir, { recursive: true });

  const renderCommand = renderCfg.renderCommand || renderCfg.configRenderCommand || null;
  const results = [];
  const errors = [];
  let rendered = 0;
  let cached = 0;

  for (const scene of config.scenes) {
    const key = scene.render.chunk_key;
    const hash = chunkHash(scene, globals, inputs.hash);
    const existing = manifest.entries[hash];
    let hit = null;
    if (existing && existing.output) {
      const outPath = path.join(ctx.cacheDir, existing.output);
      if (withinDir(ctx.cacheDir, outPath)) {
        try { await fsp.access(outPath); hit = existing; } catch { /* missing file */ }
      }
    }
    if (hit) {
      cached++;
      results.push({ scene_id: scene.id, chunk_key: key, hash, status: "cached", output: hit.output, output_path: path.join(ctx.cacheDir, hit.output) });
      continue;
    }
    if (!renderCommand) {
      results.push({ scene_id: scene.id, chunk_key: key, hash, status: "pending", reason: "no renderer configured (pass --render-cmd or add review/render-config.json render_command)" });
      continue;
    }
    const outFile = `${safeName(key)}-${hash.slice(0, 12)}.mp4`;
    const outPath = path.join(ctx.cacheDir, outFile);
    const sceneJsonPath = path.join(ctx.cacheDir, `${safeName(key)}-${hash.slice(0, 12)}.scene.json`);
    await writeFileAtomic(sceneJsonPath, JSON.stringify({
      schema_version: config.schema_version,
      film_number: config.film_number,
      title: config.title,
      fps: config.fps,
      width: config.width,
      height: config.height,
      look_tokens: config.look_tokens,
      scene,
    }, null, 2) + "\n");
    const vars = {
      scene: key, scene_id: scene.id, slug: scene.slug, chunk_key: key,
      out: outPath, config: ctx.configPath, project: ctx.project,
      scene_json: sceneJsonPath, hash, repo: REPO_ROOT,
    };
    const args = substituteArgs(renderCommand.slice(1), vars);
    const started = Date.now();
    const proc = await runProcess(renderCommand[0], args, { cwd: ctx.project, timeoutMs: renderCfg.timeoutMs });
    const durationMs = Date.now() - started;
    if (proc.code === 0) {
      let exists = false;
      try { const st = await fsp.stat(outPath); exists = st.isFile() && st.size > 0; } catch { /* missing */ }
      if (!exists) {
        const msg = `${key}: renderer exited 0 but did not write a non-empty {out} (${outPath})`;
        errors.push(msg);
        results.push({ scene_id: scene.id, chunk_key: key, hash, status: "error", error: msg, stderr: proc.stderr.slice(-2000) });
      } else {
        rendered++;
        const entry = {
          chunk_key: key, scene_id: scene.id, slug: scene.slug, hash,
          output: outFile, created_at: isoNow(),
          command: renderCommand, duration_ms: durationMs,
          inputs_hash: inputs.hash || null, inputs: inputs.entries,
        };
        manifest.entries[hash] = entry;
        await writeFileAtomic(ctx.manifestPath, JSON.stringify(manifest, null, 2) + "\n");
        results.push({ scene_id: scene.id, chunk_key: key, hash, status: "rendered", output: outFile, output_path: outPath, duration_ms: durationMs });
      }
    } else {
      const msg = `${key}: renderer exited ${proc.code}${proc.timed_out ? " (timed out)" : ""}`;
      errors.push(msg);
      results.push({
        scene_id: scene.id, chunk_key: key, hash, status: "error", error: msg,
        stderr: proc.stderr.slice(-2000), stdout: proc.stdout.slice(-1000),
      });
    }
  }
  await writeFileAtomic(ctx.manifestPath, JSON.stringify(manifest, null, 2) + "\n");
  const audit = await appendAudit(ctx, "render", {
    renderer_configured: Boolean(renderCommand),
    inputs_hash: inputs.hash || null, inputs_files: inputs.entries.length,
    rendered, cached, errors,
    results: results.map((r) => ({ scene_id: r.scene_id, chunk_key: r.chunk_key, hash: r.hash, status: r.status })),
  });
  return {
    status: 200,
    payload: {
      ok: errors.length === 0,
      renderer_configured: Boolean(renderCommand),
      cache_inputs: { files: inputs.entries.length, hash: inputs.hash || null },
      rendered, cached, pending: results.filter((r) => r.status === "pending").length,
      results, errors, audit,
    },
  };
}

async function handleQaRefresh(ctx, renderCfg) {
  const config = await readJsonSafe(ctx.configPath).catch(() => null);
  const configCheck = config ? validateConfig(config, null) : { valid: false, errors: ["review/scene-config.json not found"], warnings: [] };
  const briefPath = path.join(ctx.project, "film-brief.json");
  const ledgerPath = path.join(ctx.project, "sound-licence-ledger.csv");
  let command = renderCfg.qaCommand;
  let commandSource = command ? "review/render-config.json qa_command" : null;
  if (!command) {
    command = [renderCfg.python, path.join(REPO_ROOT, "scripts", "validate_film.py"),
      "--brief", briefPath, "--ledger", ledgerPath, "--project", ctx.project, "--json"];
    commandSource = "scripts/validate_film.py --project";
  }
  const started = Date.now();
  let skipped = null;
  let proc = null;
  if (!renderCfg.qaCommand) {
    const briefExists = await fsp.access(briefPath).then(() => true, () => false);
    const ledgerExists = await fsp.access(ledgerPath).then(() => true, () => false);
    const scriptExists = await fsp.access(path.join(REPO_ROOT, "scripts", "validate_film.py")).then(() => true, () => false);
    if (!briefExists || !ledgerExists || !scriptExists) {
      skipped = !scriptExists ? "scripts/validate_film.py not found"
        : !briefExists ? "film-brief.json not found in project"
        : "sound-licence-ledger.csv not found in project";
    }
  }
  if (!skipped) {
    const qaVars = {
      project: ctx.project,
      repo: REPO_ROOT,
      config: ctx.configPath,
      brief: briefPath,
      ledger: ledgerPath,
    };
    proc = await runProcess(command[0], substituteArgs(command.slice(1), qaVars), { cwd: ctx.project, timeoutMs: 180000 });
  }
  let parsed = null;
  if (proc && proc.code === 0 || (proc && proc.stdout.trim().startsWith("{"))) {
    const text = proc.stdout;
    const i = text.indexOf("{");
    const j = text.lastIndexOf("}");
    if (i !== -1 && j > i) {
      try { parsed = JSON.parse(text.slice(i, j + 1)); } catch { parsed = null; }
    }
  }
  let overall = configCheck.valid ? "WARN" : "FAIL";
  let counts = { PASS: 0, WARN: 0, FAIL: 0 };
  let checks = [];
  if (parsed && (parsed.overall || parsed.checks)) {
    overall = parsed.overall || overall;
    counts = parsed.counts || counts;
    checks = Array.isArray(parsed.checks) ? parsed.checks : [];
    if (!configCheck.valid) overall = "FAIL";
  } else if (skipped) {
    checks = [{ level: configCheck.valid ? "PASS" : "FAIL", check: "review_ui.scene_config", detail: configCheck.valid ? "scene config valid; validator skipped: " + skipped : configCheck.errors.join("; ") }];
    counts = {
      PASS: configCheck.valid ? 1 : 0,
      WARN: 0,
      FAIL: configCheck.valid ? 0 : 1,
    };
    overall = configCheck.valid ? "WARN" : "FAIL";
  } else {
    checks = [{ level: "FAIL", check: "qa.run", detail: `QA command failed to produce JSON (exit ${proc ? proc.code : "n/a"})` }];
    counts = { PASS: 0, WARN: 0, FAIL: 1 };
    overall = "FAIL";
  }
  const report = {
    ran_at: isoNow(),
    overall,
    counts,
    checks,
    config_valid: configCheck.valid,
    config_errors: configCheck.errors,
    config_warnings: configCheck.warnings,
    command,
    command_source: commandSource,
    exit_code: proc ? proc.code : null,
    timed_out: proc ? proc.timed_out : false,
    duration_ms: Date.now() - started,
    skipped: skipped || null,
    stderr: proc ? proc.stderr.slice(-4000) : "",
  };
  await writeFileAtomic(ctx.qaReportPath, JSON.stringify(report, null, 2) + "\n");
  const audit = await appendAudit(ctx, "qa_refresh", {
    overall, counts, command_source: commandSource, skipped: report.skipped, exit_code: report.exit_code,
  });
  return { status: 200, payload: { ok: true, report, audit } };
}

/* -------------------------------------------------------------- media */

async function handleMedia(ctx, req, res, urlObj) {
  const rel = urlObj.searchParams.get("path") || "";
  if (!rel || rel.includes("\0") || path.isAbsolute(rel)) { sendError(res, 400, "invalid media path"); return; }
  const target = path.resolve(ctx.project, rel);
  if (!withinDir(ctx.project, target)) { sendError(res, 403, "path outside project"); return; }
  if (!ALLOWED_MEDIA_EXT.has(path.extname(target).toLowerCase())) { sendError(res, 403, "file type not allowed"); return; }
  let realProject, realTarget;
  try { realProject = await fsp.realpath(ctx.project); realTarget = await fsp.realpath(target); }
  catch { sendError(res, 404, "media not found"); return; }
  if (!withinDir(realProject, realTarget)) { sendError(res, 403, "path escapes project"); return; }
  let stat;
  try { stat = await fsp.stat(realTarget); } catch { sendError(res, 404, "media not found"); return; }
  if (!stat.isFile()) { sendError(res, 404, "media not found"); return; }
  const type = MIME[path.extname(realTarget).toLowerCase()] || "application/octet-stream";
  const headers = {
    "Content-Type": type,
    "Accept-Ranges": "bytes",
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
  };
  const range = req.headers.range;
  if (range) {
    const m = /^bytes=(\d*)-(\d*)$/.exec(String(range).trim());
    if (!m) {
      res.writeHead(416, { "Content-Range": `bytes */${stat.size}` });
      res.end();
      return;
    }
    let start, end;
    if (m[1] === "" && m[2] !== "") {
      const suffix = Number(m[2]);
      start = Math.max(0, stat.size - suffix);
      end = stat.size - 1;
    } else {
      start = m[1] === "" ? 0 : Number(m[1]);
      end = m[2] === "" ? stat.size - 1 : Math.min(Number(m[2]), stat.size - 1);
    }
    if (!Number.isFinite(start) || !Number.isFinite(end) || start > end || start >= stat.size) {
      res.writeHead(416, { "Content-Range": `bytes */${stat.size}` });
      res.end();
      return;
    }
    res.writeHead(206, {
      ...headers,
      "Content-Range": `bytes ${start}-${end}/${stat.size}`,
      "Content-Length": end - start + 1,
    });
    if (req.method === "HEAD") { res.end(); return; }
    fs.createReadStream(realTarget, { start, end }).on("error", () => res.destroy()).pipe(res);
    return;
  }
  res.writeHead(200, { ...headers, "Content-Length": stat.size });
  if (req.method === "HEAD") { res.end(); return; }
  fs.createReadStream(realTarget).on("error", () => res.destroy()).pipe(res);
}

/* -------------------------------------------------------------- static */

async function handleStatic(req, res, pathname) {
  if (req.method !== "GET" && req.method !== "HEAD") { sendError(res, 405, "method not allowed"); return; }
  let rel = pathname === "/" ? "index.html" : pathname.replace(/^\/+/, "");
  if (!/^[A-Za-z0-9._-]+$/.test(rel)) { sendError(res, 404, "not found"); return; }
  const full = path.join(STATIC_DIR, rel);
  if (!withinDir(STATIC_DIR, full)) { sendError(res, 404, "not found"); return; }
  let data;
  try { data = await fsp.readFile(full); } catch { sendError(res, 404, "not found"); return; }
  const type = MIME[path.extname(full).toLowerCase()] || "application/octet-stream";
  res.writeHead(200, {
    "Content-Type": type,
    "Content-Length": data.length,
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    "Content-Security-Policy": "default-src 'self'; media-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
    "Referrer-Policy": "no-referrer",
  });
  if (req.method === "HEAD") res.end(); else res.end(data);
}

/* --------------------------------------------------------------- server */

function createServer(ctx) {
  const renderCfg = { renderCommand: null, configRenderCommand: null, qaCommand: null, timeoutMs: 300000, cacheInputs: [], python: ctx.python };
  let renderCfgError = null;

  async function loadAllRenderConfig() {
    let raw = {};
    try {
      const parsed = await readJsonSafe(ctx.renderConfigPath);
      if (isObject(parsed)) raw = parsed;
    } catch (e) {
      renderCfgError = `review/render-config.json is not valid JSON: ${e.message}`;
    }
    try {
      const cliCmd = ctx.cliRenderCmd != null ? normalizeCommand(ctx.cliRenderCmd, "--render-cmd") : null;
      const cfgCmd = raw.render_command != null ? normalizeCommand(raw.render_command, "render_command") : null;
      const qaCmd = raw.qa_command != null ? normalizeCommand(raw.qa_command, "qa_command") : null;
      let timeout = 300000;
      if (raw.timeout_ms != null) {
        if (!isInt(raw.timeout_ms) || raw.timeout_ms < 1000 || raw.timeout_ms > 3600000) throw new Error("timeout_ms must be 1000..3600000");
        timeout = raw.timeout_ms;
      }
      renderCfg.renderCommand = cliCmd;
      renderCfg.configRenderCommand = cfgCmd;
      renderCfg.qaCommand = qaCmd;
      renderCfg.cacheInputs = normalizeCacheInputs(raw.cache_inputs);
      renderCfg.timeoutMs = timeout;
      renderCfg.python = ctx.python || process.env.PYTHON || "python";
      if (!renderCfgError) renderCfgError = null;
    } catch (e) {
      renderCfgError = e.message;
    }
  }

  const server = http.createServer(async (req, res) => {
    try {
      // A leading "//" would be parsed as a scheme-relative URL; collapse it first.
      const rawUrl = (req.url || "/").replace(/^\/+/, "/");
      const urlObj = new URL(rawUrl, `http://${LOOPBACK_HOST}`);
      const pathname = decodeURIComponent(urlObj.pathname);

      if (req.method === "GET" || req.method === "HEAD") {
        if (pathname === "/api/health") {
          sendJson(res, 200, { ok: true, app: "filmcraft-review-ui", phase: 1, project: ctx.project, now: isoNow() });
          return;
        }
        if (pathname === "/media") { await handleMedia(ctx, req, res, urlObj); return; }
        if (pathname === "/api/state") {
          await loadAllRenderConfig();
          const state = await handleState(ctx, renderCfg);
          state.renderer_error = renderCfgError;
          sendJson(res, 200, state);
          return;
        }
        if (pathname === "/api/versions") {
          sendJson(res, 200, { ok: true, versions: await listVersions(ctx) });
          return;
        }
        if (pathname === "/api/audit") {
          const limit = Math.max(1, Math.min(500, Number(urlObj.searchParams.get("limit") || 100)));
          sendJson(res, 200, { ok: true, audit: await readAudit(ctx, limit) });
          return;
        }
        await handleStatic(req, res, pathname);
        return;
      }

      if (req.method === "POST") {
        const origin = req.headers.origin;
        const host = req.headers.host;
        if (origin && origin !== `http://${host}`) { sendError(res, 403, "cross-origin request refused"); return; }
        const ctype = String(req.headers["content-type"] || "");
        if (!ctype.toLowerCase().startsWith("application/json")) {
          sendError(res, 415, "Content-Type: application/json required");
          return;
        }
        let body;
        try { body = await readBodyJson(req); }
        catch (e) { sendError(res, e.status || 400, e.message); return; }

        if (pathname === "/api/validate") {
          await loadAllRenderConfig();
          sendJson(res, 200, await handleValidate(ctx, body, renderCfg));
          return;
        }
        if (pathname === "/api/save") {
          await loadAllRenderConfig();
          const out = await handleSave(ctx, body, renderCfg);
          sendJson(res, out.status, out.payload);
          return;
        }
        if (pathname === "/api/revert") {
          await loadAllRenderConfig();
          const out = await handleRevert(ctx, body, renderCfg);
          sendJson(res, out.status, out.payload);
          return;
        }
        if (pathname === "/api/render") {
          await loadAllRenderConfig();
          if (renderCfgError && !renderCfg.renderCommand && !renderCfg.configRenderCommand) {
            sendError(res, 200, `renderer config error: ${renderCfgError}`, { ok: false });
            return;
          }
          const out = await handleRender(ctx, renderCfg);
          sendJson(res, out.status, out.payload);
          return;
        }
        if (pathname === "/api/qa/refresh") {
          await loadAllRenderConfig();
          const out = await handleQaRefresh(ctx, renderCfg);
          sendJson(res, out.status, out.payload);
          return;
        }
        sendError(res, 404, "unknown API route");
        return;
      }

      sendError(res, 405, "method not allowed");
    } catch (e) {
      const status = e && e.status ? e.status : 500;
      if (!res.headersSent) sendError(res, status, String(e && e.message || e));
      else try { res.end(); } catch { /* ignore */ }
    }
  });

  // expose for tests
  server._ctx = ctx;
  server._renderCfg = renderCfg;
  return server;
}

async function main() {
  let opts;
  try { opts = parseArgs(process.argv.slice(2)); }
  catch (e) {
    console.error(`Error: ${e.message}\n\n${HELP}`);
    process.exit(2);
  }
  if (opts.help) { process.stdout.write(HELP); return; }
  const project = path.resolve(opts.project);
  let stat;
  try { stat = await fsp.stat(project); }
  catch { console.error(`Error: project directory not found: ${project}`); process.exit(1); }
  if (!stat.isDirectory()) { console.error(`Error: project is not a directory: ${project}`); process.exit(1); }

  const ctx = makeProject(project);
  ctx.cliRenderCmd = opts.renderCmd;
  ctx.python = opts.python;
  const server = createServer(ctx);

  server.on("error", (e) => {
    console.error(`Error: ${e.code === "EADDRINUSE" ? `port ${opts.port} is already in use` : e.message}`);
    process.exit(1);
  });

  server.listen(opts.port, LOOPBACK_HOST, () => {
    const addr = server.address();
    const url = `http://${LOOPBACK_HOST}:${addr.port}/`;
    console.log(`Review-UI Phase 1 listening on ${url}`);
    console.log(`Project: ${project}`);
    console.log(`Config:  ${ctx.configPath}`);
    console.log("Local only (127.0.0.1). Press Ctrl+C to stop.");
    console.log("REVIEW_UI_READY " + JSON.stringify({ url, port: addr.port, project }));
  });

  const shutdown = () => { try { server.close(() => process.exit(0)); } catch { process.exit(0); } setTimeout(() => process.exit(0), 1500).unref(); };
  process.on("SIGINT", shutdown);
  process.on("SIGTERM", shutdown);
}

if (require.main === module) {
  main().catch((e) => { console.error(`Fatal: ${e && e.stack || e}`); process.exit(1); });
}

module.exports = { validateConfig, chunkHash, stableStringify, splitCommandString, createServer, makeProject, nextVersionName, computeRenderInputs, normalizeCacheInputs };
