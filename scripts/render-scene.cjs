#!/usr/bin/env node
/*
 * Filmcraft scene renderer: renders one Review-UI scene chunk to MP4 via
 * the Remotion CLI in projects/remotion (local toolchain, gitignored).
 *
 * This is the real command behind templates/review-ui/render-config.example.json.
 * The Review-UI server spawns it (shell disabled, project dir as cwd) with:
 *   node {repo}/scripts/render-scene.cjs --scene-file {scene_json} --out {out}
 * {scene_json} is the server-exported artifact: globals (fps/width/height/
 * look_tokens) plus one `scene` (start_frame/end_frame are film-global; the
 * chunk renders the scene's local length as frames 0..len-1 of its
 * composition, which is how per-scene compositions are built).
 *
 * Options:
 *   --scene-file <path>   required. Exported scene JSON.
 *   --out <path>          required. Output MP4 (parent dir created).
 *   --entry <path>        Remotion entry (registerRoot file).
 *                         Default: <project>/src/index.ts when the scene file
 *                         sits in a project with one, else the example entry.
 *   --composition <id>    Composition id. Default: TheLastMatch for the
 *                         example entry, else derived from scene.slug.
 *   --scale <n>           Render scale. Default: env FILMCRAFT_SCALE or 0.5
 *                         (preview). Pass 1 for a full-size chunk.
 *   --frames <a-b>        Frame range override (composition-local).
 *   --repo <dir>          Repo root. Default: parent of this script's folder.
 *   --codec <c>           Default h264.
 *
 * Node module resolution: the entry's imports (remotion/three/...) are
 * resolved relative to the entry file. When the entry lives outside
 * projects/remotion, this script ensures a `node_modules` junction next to
 * the entry's project root pointing at projects/remotion/node_modules
 * (created once, gitignored, never overwrites a real directory).
 *
 * Exit 0 only when the CLI succeeds AND {out} is a non-empty file.
 */
"use strict";

const { spawn } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

function parseArgs(argv) {
  const opts = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith("--")) throw new Error(`unexpected argument: ${a}`);
    const key = a.slice(2);
    if (i + 1 >= argv.length) throw new Error(`missing value for ${a}`);
    opts[key] = argv[++i];
  }
  return opts;
}

function fail(msg) {
  console.error(`render-scene: ${msg}`);
  process.exit(1);
}

function ensureNodeModulesJunction(projectRoot, toolchainModules) {
  const link = path.join(projectRoot, "node_modules");
  try {
    const st = fs.lstatSync(link);
    if (st.isSymbolicLink() || st.isDirectory()) return; // junction/dir already there
    return;
  } catch { /* missing: create below */ }
  try {
    fs.symlinkSync(toolchainModules, link, process.platform === "win32" ? "junction" : "dir");
  } catch (e) {
    throw new Error(
      `could not create node_modules junction at ${link} -> ${toolchainModules} (${e.message}). ` +
      `Create it manually, or run: npm install in the folder containing the entry file.`,
    );
  }
}

function main() {
  let opts;
  try {
    opts = parseArgs(process.argv.slice(2));
  } catch (e) {
    fail(e.message);
  }
  const sceneFile = opts["scene-file"];
  const outFile = opts.out;
  if (!sceneFile) fail("--scene-file is required");
  if (!outFile) fail("--out is required");

  const repo = path.resolve(opts.repo || path.join(__dirname, ".."));
  const toolchain = path.join(repo, "projects", "remotion");
  const toolchainModules = path.join(toolchain, "node_modules");
  const cliJs = path.join(toolchainModules, "@remotion", "cli", "remotion-cli.js");
  if (!fs.existsSync(cliJs)) {
    fail(
      `Remotion CLI not found at ${cliJs}. The shared toolchain lives in projects/remotion ` +
      `(local, gitignored): run "npm install" there once, then re-run.`,
    );
  }

  let sceneJson;
  try {
    sceneJson = JSON.parse(fs.readFileSync(path.resolve(sceneFile), "utf8"));
  } catch (e) {
    fail(`could not read --scene-file ${sceneFile}: ${e.message}`);
  }
  const scene = sceneJson.scene || sceneJson;
  const startFrame = Number.isInteger(scene.start_frame) ? scene.start_frame : 0;
  const endFrame = Number.isInteger(scene.end_frame) ? scene.end_frame : startFrame;
  const len = endFrame - startFrame;
  if (!(len > 0)) fail(`scene ${scene.id || "?"} has no positive frame length (start_frame=${scene.start_frame}, end_frame=${scene.end_frame})`);

  // Entry default: prefer <project>/src/index.ts relative to the scene file's
  // project (scene files exported by the Review-UI live in
  // <project>/review/render-cache/), else the shipped example.
  const exampleEntry = path.join(repo, "examples", "the-last-match", "src", "index.ts");
  let entry = opts.entry ? path.resolve(opts.entry) : null;
  if (!entry) {
    // Walk up from the scene file looking for a sibling src/index.ts entry.
    let dir = path.dirname(path.resolve(sceneFile));
    for (let depth = 0; depth < 6 && dir !== path.dirname(dir); depth++) {
      const candidate = path.join(dir, "src", "index.ts");
      if (fs.existsSync(candidate)) { entry = candidate; break; }
      dir = path.dirname(dir);
    }
  }
  if (!entry) entry = exampleEntry;
  if (!fs.existsSync(entry)) fail(`entry file not found: ${entry} (pass --entry)`);

  const isExampleEntry = path.resolve(entry) === path.resolve(exampleEntry);
  const composition = opts.composition
    || (isExampleEntry ? "TheLastMatch" : (scene.slug || "TheLastMatch"));

  let scale = 0.5;
  if (process.env.FILMCRAFT_SCALE) {
    const envScale = Number(process.env.FILMCRAFT_SCALE);
    if (Number.isFinite(envScale) && envScale > 0) scale = envScale;
  }
  if (opts.scale != null) {
    const s = Number(opts.scale);
    if (!Number.isFinite(s) || s <= 0) fail(`--scale must be a positive number, got ${opts.scale}`);
    scale = s;
  }

  const frames = opts.frames || `0-${len - 1}`;
  if (!/^\d+-\d+$/.test(frames)) fail(`--frames must look like <start>-<end>, got ${frames}`);

  // Project root for the junction: walk up from the entry to the folder that
  // holds package.json (entry src/..), falling back to the entry's folder.
  let projectRoot = path.dirname(entry);
  for (let depth = 0; depth < 4; depth++) {
    if (fs.existsSync(path.join(projectRoot, "package.json"))) break;
    const parent = path.dirname(projectRoot);
    if (parent === projectRoot) break;
    projectRoot = parent;
  }
  try {
    ensureNodeModulesJunction(projectRoot, toolchainModules);
  } catch (e) {
    fail(e.message);
  }

  const outAbs = path.resolve(outFile);
  fs.mkdirSync(path.dirname(outAbs), { recursive: true });

  const args = [
    cliJs, "render",
    entry,
    composition,
    outAbs,
    `--codec=${opts.codec || "h264"}`,
    `--scale=${scale}`,
    `--frames=${frames}`,
    `--public-dir=${path.join(repo, "public")}`,
    "--overwrite",
  ];

  console.error(`[render-scene] ${composition} frames ${frames} scale ${scale} -> ${outAbs}`);
  const child = spawn(process.execPath, args, {
    cwd: toolchain, // remotion.config.ts (ANGLE) lives here
    shell: false,
    windowsHide: true,
    stdio: "inherit",
    env: { ...process.env },
  });
  child.on("error", (e) => fail(`could not spawn Remotion CLI: ${e.message}`));
  child.on("close", (code) => {
    if (code !== 0) fail(`Remotion CLI exited ${code}`);
    let ok = false;
    try {
      const st = fs.statSync(outAbs);
      ok = st.isFile() && st.size > 0;
    } catch { /* missing */ }
    if (!ok) fail(`renderer exited 0 but did not write a non-empty ${outAbs}`);
    console.error(`[render-scene] wrote ${outAbs} (${fs.statSync(outAbs).size} bytes)`);
    process.exit(0);
  });
}

main();
