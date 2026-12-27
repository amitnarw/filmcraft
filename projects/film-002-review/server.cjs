#!/usr/bin/env node
/* Film 002 Review Studio — local-only static + API server (no external network, no auth).
 * Usage: node review-ui/server.cjs   (optional PORT=5181)
 * Serves the UI at http://127.0.0.1:5180/ and persists owner decisions locally in review/owner-decisions.json,
 * review/review-log.csv and scene OWNER-DECISION.md. Media is read from the project root with Range support.
 */
const http = require('http');
const fs = require('fs');
const path = require('path');
const { URL } = require('url');

const UI_DIR = __dirname;
// Film 002 media, audio and review state live in the Remotion project; the dashboard lives in Filmcraft.
const ROOT = process.env.FILM002_ROOT || path.resolve(__dirname, '..', '..', '..', 'projects', 'remotion', 'airplane-window-002');
const PUBLIC_DIR = path.join(UI_DIR, 'public');
const REVIEW_DIR = path.join(ROOT, 'review');
const DECISIONS_FILE = path.join(REVIEW_DIR, 'owner-decisions.json');
const LOG_FILE = path.join(REVIEW_DIR, 'review-log.csv');
const FILM_FILE = path.join(UI_DIR, 'film.json');
const PACK_FILE = path.join(ROOT, 'audio', 'music-candidates', 'pack-metrics.json');
const VOICE_BAKEOFF_FILE = path.join(ROOT, 'audio', 'tts-bakeoff', 'ui-summary.json');
const EMOTION_FILE = path.join(ROOT, 'audio', 'tts-bakeoff', 'emotion-summary.json');
const FINAL_VOICE_FILE = path.join(ROOT, 'audio', 'voice', 'qwen-custom-aiden', 'voice-ui.json');
const PORT = Number(process.env.PORT || 5180);

const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8',
  '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp',
  '.mp4': 'video/mp4', '.m4a': 'audio/mp4', '.wav': 'audio/wav', '.mp3': 'audio/mpeg',
  '.woff2': 'font/woff2', '.md': 'text/markdown; charset=utf-8', '.txt': 'text/plain; charset=utf-8',
  '.svg': 'image/svg+xml'
};

function loadFilm() {
  return JSON.parse(fs.readFileSync(FILM_FILE, 'utf8'));
}

function defaultDecisions() {
  return {
    scene01: { status: 'IN_REVIEW', notes: '', decidedAt: null },
    music: { status: 'OPEN', candidate: null, notes: '', decidedAt: null },
    updatedAt: null
  };
}

function loadDecisions() {
  try {
    const d = JSON.parse(fs.readFileSync(DECISIONS_FILE, 'utf8'));
    const base = defaultDecisions();
    return {
      scene01: { ...base.scene01, ...(d.scene01 || {}) },
      music: { ...base.music, ...(d.music || {}) },
      updatedAt: d.updatedAt || null
    };
  } catch (e) {
    return defaultDecisions();
  }
}

function saveDecisions(d) {
  d.updatedAt = new Date().toISOString();
  fs.mkdirSync(REVIEW_DIR, { recursive: true });
  const tmp = DECISIONS_FILE + '.tmp';
  fs.writeFileSync(tmp, JSON.stringify(d, null, 2) + '\n', 'utf8');
  fs.renameSync(tmp, DECISIONS_FILE);
}

function parseCsvLine(line) {
  const out = []; let cur = ''; let q = false;
  for (let i = 0; i < line.length; i++) {
    const c = line[i];
    if (q) {
      if (c === '"' && line[i + 1] === '"') { cur += '"'; i++; }
      else if (c === '"') q = false;
      else cur += c;
    } else if (c === '"') q = true;
    else if (c === ',') { out.push(cur); cur = ''; }
    else cur += c;
  }
  out.push(cur);
  return out;
}

function csvEscape(v) {
  const s = String(v == null ? '' : v);
  return /[",\r\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
}

function readLog() {
  if (!fs.existsSync(LOG_FILE)) return { header: [], rows: [] };
  const lines = fs.readFileSync(LOG_FILE, 'utf8').replace(/^\uFEFF/, '').split(/\r?\n/).filter((l) => l.trim().length);
  const header = parseCsvLine(lines[0] || '');
  const rows = lines.slice(1).map((l) => {
    const vals = parseCsvLine(l);
    const row = {}; header.forEach((h, i) => { row[h] = vals[i] == null ? '' : vals[i]; });
    return row;
  });
  return { header, rows };
}

function writeLog(header, rows) {
  const lines = [header.map(csvEscape).join(',')];
  for (const row of rows) lines.push(header.map((h) => csvEscape(row[h] || '')).join(','));
  fs.writeFileSync(LOG_FILE, lines.join('\n') + '\n', 'utf8');
}

function today() {
  const now = new Date();
  const y = now.getFullYear(), m = String(now.getMonth() + 1).padStart(2, '0'), d = String(now.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
}

function applySceneDecision(decision, notes) {
  const d = loadDecisions();
  const status = decision === 'APPROVED_LOCKED' ? 'APPROVED_LOCKED' : decision === 'CHANGES_REQUESTED' ? 'CHANGES_REQUESTED' : 'IN_REVIEW';
  const date = today();
  d.scene01 = { status, notes: String(notes || '').trim(), decidedAt: new Date().toISOString() };
  saveDecisions(d);
  const { header, rows } = readLog();
  const row = rows.find((r) => String(r.scene_id).trim() === '01' || String(r.scene_id).trim() === '1');
  if (row) {
    row.status = status;
    row.owner_notes = d.scene01.notes;
    row.approved_date = status === 'APPROVED_LOCKED' ? date : '';
    row.locked = status === 'APPROVED_LOCKED' ? 'true' : 'false';
    if (status === 'CHANGES_REQUESTED' && !row.version) row.version = 'v1';
    writeLog(header, rows);
  }
  // human-readable decision sidecar in the scene folder
  const sceneDir = path.join(REVIEW_DIR, 'scene-01-window-hook');
  fs.mkdirSync(sceneDir, { recursive: true });
  const label = status === 'APPROVED_LOCKED' ? 'APPROVED / LOCKED' : status === 'CHANGES_REQUESTED' ? 'CHANGES REQUESTED' : 'IN REVIEW';
  fs.writeFileSync(path.join(sceneDir, 'OWNER-DECISION.md'),
    `# Scene 01 — owner decision\n\n**Decision:** ${label}  \n**Decided at:** ${d.scene01.decidedAt} (${date})  \n**Recorded via:** Review Studio UI\n\n**Owner notes:**\n\n${d.scene01.notes || '_None._'}\n`, 'utf8');
  return d;
}

function loadMusicPack() {
  if (!fs.existsSync(PACK_FILE)) return { ready: false, candidates: [], error: 'pack-metrics.json not found' };
  let pack;
  try { pack = JSON.parse(fs.readFileSync(PACK_FILE, 'utf8')); } catch (e) { return { ready: false, candidates: [], error: String(e.message || e) }; }
  const labels = ['A', 'B', 'C', 'D'];
  const candidates = labels.map((lab) => {
    const c = (pack.candidates || {})[lab];
    if (!c) return null;
    const demoRel = c.demo && c.demo.path ? c.demo.path : null;
    const mockRel = c.mockup && c.mockup.path ? c.mockup.path : null;
    const exists = (rel) => !!rel && fs.existsSync(path.join(ROOT, rel));
    return {
      label: lab,
      title: c.title || lab,
      slug: c.slug || lab.toLowerCase(),
      attribution: c.attribution || '',
      pageUrl: c.page_url || '',
      mp3Url: c.mp3_url || '',
      sourceIn: c.source_in_s,
      sourceOut: c.source_out_s,
      sourceFile: c.source_file || '',
      entryMode: c.entry_mode || '',
      demoUrl: exists(demoRel) ? '/media/' + demoRel.replace(/\\/g, '/') : null,
      demoPath: demoRel,
      demoDuration: c.demo && c.demo.duration_s != null ? c.demo.duration_s : null,
      demoLufs: c.demo && c.demo.ffmpeg_loudnorm ? c.demo.ffmpeg_loudnorm.input_i_lufs : (c.demo ? c.demo.python_integrated_lufs : null),
      demoPeak: c.demo && c.demo.ffmpeg_loudnorm ? c.demo.ffmpeg_loudnorm.input_tp_dbtp : (c.demo ? c.demo.python_true_peak_dbtp : null),
      mockupUrl: exists(mockRel) ? '/media/' + mockRel.replace(/\\/g, '/') : null,
      mockupPath: mockRel,
      mockupLufs: c.mockup ? (c.mockup.integrated_lufs_python != null ? c.mockup.integrated_lufs_python : (c.mockup.ffmpeg_loudnorm ? c.mockup.ffmpeg_loudnorm.input_i_lufs : null)) : null,
      lifts: c.lifts || null,
      sourceSection: c.source_in_s != null && c.source_out_s != null ? `${Number(c.source_in_s).toFixed(3)}–${Number(c.source_out_s).toFixed(3)} s` : ''
    };
  }).filter(Boolean);
  return { ready: candidates.length > 0 && candidates.every((c) => c.demoUrl), candidates, targets: pack.targets || null };
}

function applyMusicChoice(candidate, notes) {
  const d = loadDecisions();
  const pack = loadMusicPack();
  const label = candidate && pack.candidates.some((c) => c.label === candidate) ? candidate : null;
  d.music = {
    status: label ? 'CHOSEN' : 'OPEN',
    candidate: label,
    notes: String(notes || '').trim(),
    decidedAt: new Date().toISOString()
  };
  saveDecisions(d);
  if (pack.candidates.length) {
    const dir = path.join(ROOT, 'audio', 'music-candidates');
    if (fs.existsSync(dir)) {
      const chosen = label ? pack.candidates.find((c) => c.label === label) : null;
      const choiceFile = path.join(dir, 'OWNER-CHOICE.md');
      const templateFile = path.join(dir, 'OWNER-CHOICE-TEMPLATE.md');
      if (fs.existsSync(choiceFile) && !fs.existsSync(templateFile)) {
        try { fs.copyFileSync(choiceFile, templateFile); } catch (e) { /* best-effort preserve */ }
      }
      fs.writeFileSync(choiceFile,
        `# Film 002 — Music Selection Pack · Owner choice\n\n**Status:** ${chosen ? 'CHOSEN' : 'OPEN (no candidate chosen / rejected all)'}  \n**Chosen candidate:** ${chosen ? chosen.label + ' — ' + chosen.title : '—'}  \n**Decided at:** ${d.music.decidedAt} (${today()})  \n**Recorded via:** Review Studio UI\n\n**Candidate detail:**\n\n- Track: ${chosen ? chosen.title + ' — Scott Buckley' : '—'}\n- Licence: CC-BY 4.0\n- Attribution: ${chosen ? chosen.attribution : '—'}\n- Source section: ${chosen ? chosen.sourceSection : '—'}\n- Demo: ${chosen && chosen.demoPath ? chosen.demoPath : '—'}\n\n**Owner notes:**\n\n${d.music.notes || '_None._'}\n`, 'utf8');
    }
  }
  return d;
}

function buildState() {
  const film = loadFilm();
  const decisions = loadDecisions();
  const { rows } = readLog();
  const logBy = {};
  rows.forEach((r) => { logBy[String(r.scene_id).trim()] = r; });
  const scene1Row = logBy['01'] || logBy['1'] || {};
  const scenes = film.scenes.map((s) => {
    const row = logBy[s.id] || {};
    let status = row.status || (s.id === '01' ? 'IN_REVIEW' : 'NOT_STARTED');
    if (s.id === '01') status = decisions.scene01.status;
    const clipExists = !!s.clip && fs.existsSync(path.join(ROOT, s.clip));
    return {
      ...s,
      status,
      locked: s.id === '01' ? status === 'APPROVED_LOCKED' : true,
      clipUrl: clipExists ? '/media/' + s.clip : null,
      proofUrl: s.proof && fs.existsSync(path.join(ROOT, s.proof)) ? '/media/' + s.proof : null,
      notesUrl: s.notes && fs.existsSync(path.join(ROOT, s.notes)) ? '/media/' + s.notes : null,
      built: clipExists,
      unlockedForBuild: s.id === '01' || decisions.scene01.status === 'APPROVED_LOCKED',
      version: row.version || (s.id === '01' ? 'v1' : ''),
      ownerNotes: s.id === '01' ? decisions.scene01.notes : (row.owner_notes || '')
    };
  });
  const pack = loadMusicPack();
  let voiceBakeoff = { ready: false, models: [] };
  try {
    if (fs.existsSync(VOICE_BAKEOFF_FILE)) voiceBakeoff = { ready: true, ...JSON.parse(fs.readFileSync(VOICE_BAKEOFF_FILE, 'utf8')) };
  } catch (e) { /* leave not ready */ }
  let emotionAudition = { ready: false, models: [] };
  try {
    if (fs.existsSync(EMOTION_FILE)) emotionAudition = { ready: true, ...JSON.parse(fs.readFileSync(EMOTION_FILE, 'utf8')) };
  } catch (e) { /* leave not ready */ }
  let finalVoice = { ready: false };
  try {
    if (fs.existsSync(FINAL_VOICE_FILE)) finalVoice = { ready: true, ...JSON.parse(fs.readFileSync(FINAL_VOICE_FILE, 'utf8')) };
  } catch (e) { /* leave not ready */ }
  const scene1Approved = decisions.scene01.status === 'APPROVED_LOCKED';
  return { film, decisions, scenes, scene1Approved, musicPack: pack, voiceBakeoff, emotionAudition, finalVoice, generatedAt: new Date().toISOString() };
}

function sendJson(res, code, obj) {
  const body = Buffer.from(JSON.stringify(obj), 'utf8');
  res.writeHead(code, { 'content-type': 'application/json; charset=utf-8', 'content-length': body.length, 'cache-control': 'no-store' });
  res.end(body);
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    let data = '';
    req.on('data', (ch) => { data += ch; if (data.length > 200000) { reject(new Error('body too large')); req.destroy(); } });
    req.on('end', () => { try { resolve(data ? JSON.parse(data) : {}); } catch (e) { reject(e); } });
    req.on('error', reject);
  });
}

function serveFile(req, res, file, cache = false) {
  let stat;
  try { stat = fs.statSync(file); } catch (e) { res.writeHead(404, { 'content-type': 'text/plain' }); return res.end('not found'); }
  if (!stat.isFile()) { res.writeHead(404, { 'content-type': 'text/plain' }); return res.end('not found'); }
  const ext = path.extname(file).toLowerCase();
  const type = MIME[ext] || 'application/octet-stream';
  const range = req.headers.range;
  if (range) {
    const m = /^bytes=(\d*)-(\d*)$/.exec(range);
    if (!m) { res.writeHead(416, { 'content-range': `bytes */${stat.size}` }); return res.end(); }
    let start = m[1] === '' ? null : Number(m[1]);
    let end = m[2] === '' ? null : Number(m[2]);
    if (start === null && end !== null) { start = Math.max(0, stat.size - end); end = stat.size - 1; }
    if (start === null) start = 0;
    if (end === null || end >= stat.size) end = stat.size - 1;
    if (start > end || start >= stat.size) { res.writeHead(416, { 'content-range': `bytes */${stat.size}` }); return res.end(); }
    res.writeHead(206, {
      'content-type': type, 'content-length': end - start + 1, 'content-range': `bytes ${start}-${end}/${stat.size}`,
      'accept-ranges': 'bytes', 'cache-control': cache ? 'public, max-age=120' : 'no-store'
    });
    fs.createReadStream(file, { start, end }).pipe(res);
  } else {
    res.writeHead(200, { 'content-type': type, 'content-length': stat.size, 'accept-ranges': 'bytes', 'cache-control': cache ? 'public, max-age=120' : 'no-store' });
    fs.createReadStream(file).pipe(res);
  }
}

const server = http.createServer(async (req, res) => {
  try {
    const u = new URL(req.url, `http://127.0.0.1:${PORT}`);
    const pathname = decodeURIComponent(u.pathname);
    if (pathname === '/api/state' && req.method === 'GET') return sendJson(res, 200, buildState());
    if (pathname === '/api/scene/01/decision' && req.method === 'POST') {
      const body = await readBody(req);
      const decision = String(body.decision || '');
      if (!['APPROVED_LOCKED', 'CHANGES_REQUESTED', 'IN_REVIEW'].includes(decision)) return sendJson(res, 400, { error: 'invalid decision' });
      if (decision === 'APPROVED_LOCKED' && !fs.existsSync(path.join(ROOT, 'review', 'scene-01-window-hook', 'scene-01.mp4'))) return sendJson(res, 400, { error: 'Scene 01 clip not built' });
      applySceneDecision(decision, body.notes || '');
      return sendJson(res, 200, buildState());
    }
    if (pathname === '/api/music/choice' && req.method === 'POST') {
      const body = await readBody(req);
      applyMusicChoice(body.candidate || null, body.notes || '');
      return sendJson(res, 200, buildState());
    }
    if (pathname === '/' || pathname === '/index.html') return serveFile(req, res, path.join(PUBLIC_DIR, 'index.html'));
    if (pathname === '/app.js') return serveFile(req, res, path.join(PUBLIC_DIR, 'app.js'));
    if (pathname === '/styles.css') return serveFile(req, res, path.join(PUBLIC_DIR, 'styles.css'));
    if (pathname === '/film.json') return sendJson(res, 200, buildState());
    if (pathname.startsWith('/fonts/')) {
      const rel = pathname.slice('/fonts/'.length);
      return serveFile(req, res, path.join(ROOT, 'public', 'fonts', rel), true);
    }
    if (pathname.startsWith('/assets/')) {
      const rel = pathname.slice('/assets/'.length);
      return serveFile(req, res, path.join(PUBLIC_DIR, rel), true);
    }
    if (pathname.startsWith('/media/')) {
      const rel = pathname.slice('/media/'.length);
      const file = path.resolve(ROOT, rel);
      const base = path.resolve(ROOT);
      if (file !== base && !file.startsWith(base + path.sep)) { res.writeHead(403); return res.end('forbidden'); }
      return serveFile(req, res, file, false);
    }
    res.writeHead(404, { 'content-type': 'text/plain' });
    res.end('not found: ' + pathname);
  } catch (err) {
    res.writeHead(500, { 'content-type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify({ error: String(err && err.message ? err.message : err) }));
  }
});

server.listen(PORT, '127.0.0.1', () => {
  console.log(`Film 002 Review Studio: http://127.0.0.1:${PORT}/  (project: ${ROOT})`);
});
