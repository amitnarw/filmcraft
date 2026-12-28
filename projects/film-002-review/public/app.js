/* Film 002 — Review dashboard. Soft gray canvas, white cards, orange accent, line-by-line voice comparison. */
(() => {
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  const esc = (v) => String(v == null ? '' : v).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const fmt = (v, d = 1) => (v == null || Number.isNaN(Number(v)) ? '—' : Number(v).toFixed(d));

  let STATE = null;
  let busy = false;
  let notesDraft = null;
  let openMore = new Set();

  const EXPECTED = [
    { key: 'qwen-base', label: 'Qwen3-TTS Base clone', letter: 'A' },
    { key: 'qwen-custom-aiden', label: 'Qwen3-TTS CustomVoice Aiden', letter: 'B' },
    { key: 'voxcpm2', label: 'VoxCPM2 2B Ultimate', letter: 'C' },
    { key: 'phonon-31m', label: 'Phonon 31M', letter: 'D' },
    { key: 'ming-3.0', label: 'Ming 3.0 TTS', letter: 'E' }
  ];
  const SHORT = { 'qwen-base': 'Qwen Base', 'qwen-custom-aiden': 'Qwen Custom', 'voxcpm2': 'VoxCPM2', 'phonon-31m': 'Phonon', 'ming-3.0': 'Ming' };

  const ICONS = {
    play: '<svg class="icon icon-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.2v13.6a1 1 0 0 0 1.52.85l11-6.8a1 1 0 0 0 0-1.7l-11-6.8A1 1 0 0 0 8 5.2Z"/></svg>',
    pause: '<svg class="icon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="4.5" width="4.2" height="15" rx="1.2"/><rect x="13.8" y="4.5" width="4.2" height="15" rx="1.2"/></svg>',
    chevron: '<svg class="icon chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>',
    check: '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7"/></svg>',
    x: '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.7" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>',
    arrowUpRight: '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7"/><path d="M8 7h9v9"/></svg>',
    trendUp: '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 16.5 9.5 11l3.5 3.5L20 7.5"/><path d="M14.5 7.5H20V13"/></svg>',
    clock: '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></svg>',
    film: '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3.5" y="5" width="17" height="14" rx="3"/><path d="M10 9.2v5.6l4.7-2.8Z" fill="currentColor" stroke="none"/></svg>',
    headphones: '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 13v-1a8 8 0 0 1 16 0v1"/><rect x="3.5" y="12.5" width="4" height="6.5" rx="1.8"/><rect x="16.5" y="12.5" width="4" height="6.5" rx="1.8"/></svg>',
    music: '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18V6l11-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/></svg>',
    sliders: '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/></svg>',
    dot: '<svg class="icon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/></svg>',
    wave: '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 12h2M8 8v8M12 5v14M16 9v6M20 11v2"/></svg>'
  };

  const SPARKS = [
    { line: 'M0 54 C 20 49, 30 32, 50 39 C 68 45, 80 54, 98 42 C 114 31, 126 34, 144 43 C 160 51, 176 48, 192 32 C 206 18, 218 24, 228 36 C 233 40, 237 32, 240 26', area: 'M0 54 C 20 49, 30 32, 50 39 C 68 45, 80 54, 98 42 C 114 31, 126 34, 144 43 C 160 51, 176 48, 192 32 C 206 18, 218 24, 228 36 C 233 40, 237 32, 240 26 L 240 64 L 0 64 Z' },
    { line: 'M0 47 C 18 40, 30 44, 48 35 C 64 27, 78 43, 96 40 C 116 36, 128 25, 146 31 C 162 37, 178 48, 194 38 C 208 29, 220 27, 230 35 C 235 39, 238 34, 240 25', area: 'M0 47 C 18 40, 30 44, 48 35 C 64 27, 78 43, 96 40 C 116 36, 128 25, 146 31 C 162 37, 178 48, 194 38 C 208 29, 220 27, 230 35 C 235 39, 238 34, 240 25 L 240 64 L 0 64 Z' },
    { line: 'M0 49 C 22 42, 34 35, 52 41 C 70 47, 84 50, 102 38 C 118 27, 132 35, 150 41 C 166 46, 178 42, 194 34 C 208 27, 220 36, 232 30 C 236 28, 239 25, 240 21', area: 'M0 49 C 22 42, 34 35, 52 41 C 70 47, 84 50, 102 38 C 118 27, 132 35, 150 41 C 166 46, 178 42, 194 34 C 208 27, 220 36, 232 30 C 236 28, 239 25, 240 21 L 240 64 L 0 64 Z' }
  ];

  /* ---------------- helpers ---------------- */
  function toast(msg, err = false) {
    const el = $('#toast');
    if (!el) return;
    el.textContent = msg;
    el.className = 'toast' + (err ? ' err' : '');
    el.hidden = false;
    clearTimeout(toast._t);
    toast._t = setTimeout(() => { el.hidden = true; }, 3600);
  }

  async function loadState() {
    const res = await fetch('/api/state', { cache: 'no-store' });
    if (!res.ok) throw new Error('Could not load the page data.');
    STATE = await res.json();
    if (notesDraft === null) notesDraft = (STATE.decisions.scene01 && STATE.decisions.scene01.notes) || '';
  }

  async function api(url, body) {
    const res = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || 'Something went wrong.');
    return data;
  }

  function shortLicence(s) {
    const l = String(s || '').toLowerCase();
    if (!l) return 'Licence not recorded';
    if (l.includes('non-commercial') || l.includes('research')) return 'Research-only licence';
    if (l.includes('apache')) return 'Apache 2.0';
    if (l === 'mit' || l.includes(' mit')) return 'MIT';
    return String(s);
  }

  function sparkSvg(id, idx, dark = false) {
    const s = SPARKS[idx % SPARKS.length];
    return `<svg class="spark" viewBox="0 0 240 64" preserveAspectRatio="none" aria-hidden="true">
      <defs><linearGradient id="sp${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E8562B" stop-opacity="${dark ? '0.32' : '0.18'}"/><stop offset="1" stop-color="#E8562B" stop-opacity="0"/></linearGradient></defs>
      <path d="${s.area}" fill="url(#sp${id})"/>
      <path d="${s.line}" fill="none" stroke="#E8562B" stroke-width="2.1" stroke-linecap="round"/>
    </svg>`;
  }

  function orderedModels() {
    const vb = STATE.voiceBakeoff || { models: [] };
    const ready = new Map((vb.models || []).map((m) => [m.key, m]));
    const order = EXPECTED.map((e) => e.key);
    (vb.models || []).forEach((m) => { if (!order.includes(m.key)) order.push(m.key); });
    return order.map((key, i) => {
      const m = ready.get(key);
      const exp = EXPECTED.find((e) => e.key === key) || { letter: String.fromCharCode(65 + i), label: key };
      return m ? { ...m, letter: exp.letter, short: SHORT[key] || exp.label } : { key, pending: true, letter: exp.letter, label: exp.label, short: SHORT[key] || exp.label };
    });
  }

  /* ---------------- shared audio player ---------------- */
  const audioEl = document.getElementById('player-audio');
  const playerbar = document.getElementById('playerbar');
  let currentSrc = null;
  let currentKey = '';
  let currentTitle = '';

  function fmtTime(t) {
    if (!Number.isFinite(t) || t < 0) return '0:00';
    const m = Math.floor(t / 60);
    const s = Math.floor(t % 60);
    return `${m}:${String(s).padStart(2, '0')}`;
  }

  function syncPlayerUi() {
    if (!audioEl) return;
    const playing = !!currentSrc && !audioEl.paused && !audioEl.ended;
    $$('[data-play].table-play, [data-play].cmp-play').forEach((btn) => {
      const current = btn.dataset.play === currentSrc;
      const on = current && playing;
      btn.innerHTML = on ? ICONS.pause : ICONS.play;
      btn.classList.toggle('is-current', current);
      btn.setAttribute('aria-label', on ? 'Pause' : 'Play');
    });
    $$('[data-play].chip-play').forEach((btn) => {
      btn.classList.toggle('is-current', btn.dataset.play === currentSrc);
    });
    $$('.v-row[data-key]').forEach((row) => row.classList.toggle('is-current', row.dataset.key === currentKey && !!currentSrc));
    $$('.bar-col[data-key]').forEach((bar) => bar.classList.toggle('is-current', bar.dataset.key === currentKey && !!currentSrc));
    const toggle = $('#player-toggle');
    if (toggle) toggle.innerHTML = playing ? ICONS.pause : ICONS.play;
    if (playerbar) playerbar.hidden = !currentSrc;
  }

  function playAudio(src, title, key) {
    if (!src || !audioEl) return;
    if (currentSrc === src) {
      if (audioEl.paused || audioEl.ended) audioEl.play().catch(() => toast('Could not play this audio.', true));
      else audioEl.pause();
      return;
    }
    currentSrc = src;
    currentKey = key || '';
    currentTitle = title || 'Audio';
    audioEl.src = src;
    const titleEl = $('#player-title'); if (titleEl) titleEl.textContent = currentTitle;
    const seek = $('#player-seek'); if (seek) { seek.value = '0'; seek.style.setProperty('--fill', '0%'); }
    const cur = $('#player-current'); if (cur) cur.textContent = '0:00';
    const dur = $('#player-duration'); if (dur) dur.textContent = '—:—';
    if (playerbar) playerbar.hidden = false;
    audioEl.play().catch(() => toast('Could not play this audio.', true));
    syncPlayerUi();
  }

  function closePlayer() {
    if (!audioEl) return;
    audioEl.pause();
    audioEl.removeAttribute('src');
    audioEl.load();
    currentSrc = null; currentKey = ''; currentTitle = '';
    if (playerbar) playerbar.hidden = true;
    syncPlayerUi();
  }

  function setupAudio() {
    if (!audioEl) return;
    const seek = $('#player-seek');
    const cur = $('#player-current');
    const dur = $('#player-duration');
    const toggle = $('#player-toggle');
    const close = $('#player-close');
    if (toggle) toggle.addEventListener('click', () => {
      if (!currentSrc) return;
      if (audioEl.paused || audioEl.ended) audioEl.play().catch(() => toast('Could not play this audio.', true));
      else audioEl.pause();
    });
    if (close) close.addEventListener('click', closePlayer);
    if (seek) seek.addEventListener('input', () => {
      if (!Number.isFinite(audioEl.duration) || audioEl.duration <= 0) return;
      audioEl.currentTime = (Number(seek.value) / 100) * audioEl.duration;
    });
    const tick = () => {
      const d = audioEl.duration;
      const t = audioEl.currentTime || 0;
      if (cur) cur.textContent = fmtTime(t);
      if (dur) dur.textContent = Number.isFinite(d) ? fmtTime(d) : '—:—';
      if (seek && Number.isFinite(d) && d > 0) {
        const pct = Math.max(0, Math.min(100, (t / d) * 100));
        if (document.activeElement !== seek) seek.value = String(pct);
        seek.style.setProperty('--fill', pct + '%');
      }
    };
    audioEl.addEventListener('play', syncPlayerUi);
    audioEl.addEventListener('playing', syncPlayerUi);
    audioEl.addEventListener('pause', syncPlayerUi);
    audioEl.addEventListener('ended', () => { syncPlayerUi(); tick(); });
    audioEl.addEventListener('timeupdate', tick);
    audioEl.addEventListener('loadedmetadata', tick);
    audioEl.addEventListener('durationchange', tick);
    audioEl.addEventListener('error', () => { if (currentSrc) toast('This audio file could not be loaded.', true); });
  }

  /* ---------------- blocks ---------------- */
  function summaryMarkup(models) {
    const ready = models.filter((m) => !m.pending);
    const allowed = ready.filter((m) => m.commercial).length;
    const pace = (m) => (m.full && Number(m.full.wps) ? Number(m.full.wps) : null);
    const bars = models.map((m) => {
      const w = pace(m);
      const h = w == null ? 18 : Math.max(18, Math.min(100, 18 + ((w - 2.5) / 1.5) * 82));
      const cls = m.pending ? 'peach' : (m.commercial ? '' : ' peach');
      const title = w == null ? `${m.label}: preparing` : `${m.label}: ${w.toFixed(2)} words/sec`;
      return `<a class="bar-col${m.pending ? ' is-pending' : ''}" ${m.key ? `data-key="${esc(m.key)}"` : ''} href="#voice" title="${esc(title)}">
        <span class="bar-track"><span class="bar${cls}" style="--h:${h.toFixed(0)}%"></span></span>
        <span class="bar-letter">${esc(m.letter)}</span>
      </a>`;
    }).join('');
    return `<section class="summary-card card-head-wrap">
      <div class="card-head">
        <div><h2>Summary</h2><p class="sub">Round 2 · documented setups · raw audio.</p></div>
        <span class="mini-pill">Film 002 pick · B2 Qwen Custom Aiden + bespoke score v2</span>
      </div>
      <div class="summary-inner">
        <div class="summary-metrics">
          <div class="s-metric"><span class="s-icon">${ICONS.trendUp}</span><div><span class="s-label">Voices ready</span><span class="s-value">${ready.length}<small>/ ${models.length}</small></span></div></div>
          <span class="s-divider"></span>
          <div class="s-metric"><span class="s-icon">${ICONS.check}</span><div><span class="s-label">Film-ready voices</span><span class="s-value">${allowed}<small>/ ${models.length}</small></span></div></div>
        </div>
        <div class="bar-chart" aria-label="Reading pace per voice">${bars}</div>
        <p class="chart-note">Reading pace · words per second — an engineering fact, not a quality rating. Bars A–E match the voice table.</p>
      </div>
    </section>`;
  }

  function sceneShortStatus() {
    const st = (STATE.decisions.scene01 || {}).status;
    if (st === 'APPROVED_LOCKED') return { text: 'Approved and locked', cls: '' };
    if (st === 'CHANGES_REQUESTED') return { text: 'Changes requested', cls: '' };
    return { text: 'Waiting for your OK', cls: '' };
  }

  function tilesMarkup(models) {
    const ready = models.filter((m) => !m.pending);
    const allowed = ready.filter((m) => m.commercial).length;
    const sc = sceneShortStatus();
    const f = STATE.film || {};
    return `<div class="tiles-grid">
      <div class="tile">
        <div class="tile-top"><span class="tile-icon">${ICONS.clock}</span><span>Scene 1 clip</span></div>
        <div class="tile-delta">${ICONS.arrowUpRight}<span>${esc(sc.text)}</span></div>
        <div class="tile-value">0:11</div>
      </div>
      <div class="tile">
        <div class="tile-top"><span class="tile-icon">${ICONS.film}</span><span>Film length</span></div>
        <div class="tile-delta">${ICONS.arrowUpRight}<span>Target 45–55 s</span></div>
        <div class="tile-value">0:53</div>
      </div>
      <div class="tile">
        <div class="tile-top"><span class="tile-icon">${ICONS.check}</span><span>Film-ready voices</span></div>
        <div class="tile-delta">${ICONS.arrowUpRight}<span>${allowed} of ${models.length} can use</span></div>
        <div class="tile-value">${allowed}<small>/ ${models.length}</small></div>
      </div>
      <div class="tile">
        <div class="tile-top"><span class="tile-icon">${ICONS.music}</span><span>Music</span></div>
        <div class="tile-delta">${ICONS.arrowUpRight}<span>New score next</span></div>
        <div class="tile-value">Next</div>
      </div>
    </div>`;
  }

  function performanceMarkup(models) {
    const ready = models.filter((m) => !m.pending).length;
    const total = models.length || 5;
    const sc = sceneShortStatus();
    return `<div class="perf-head">
        <div><h2>Performance</h2><p class="sub">Key review signals.</p></div>
        <div class="round-links">
          <a class="round-btn" href="#voice" aria-label="Jump to voice library">${ICONS.sliders}</a>
          <a class="round-btn" href="#film" aria-label="Jump to full film">${ICONS.arrowUpRight}</a>
        </div>
      </div>
      <div class="perf-grid">
        <article class="perf-card">
          <div class="perf-top"><span class="perf-icon">${ICONS.headphones}</span><span>Voices ready</span></div>
          <div class="perf-delta">${ICONS.trendUp}<span>${ready} of ${total} local</span></div>
          <div class="perf-value">${ready}<small>/ ${total}</small></div>
          ${sparkSvg(1, 0)}
        </article>
        <article class="perf-card">
          <div class="perf-top"><span class="perf-icon">${ICONS.film}</span><span>Scene 1 clip</span></div>
          <div class="perf-delta">${ICONS.trendUp}<span>${esc(sc.text)}</span></div>
          <div class="perf-value">0:11</div>
          ${sparkSvg(2, 1)}
        </article>
        <a class="perf-card perf-dark" href="#voice">
          <div class="perf-top"><span class="perf-icon">${ICONS.wave}</span><span>Next step</span></div>
          <div class="perf-delta">${ICONS.arrowUpRight}<span>Pick a voice</span></div>
          <div class="perf-value">Step 1</div>
          ${sparkSvg(3, 2, true)}
        </a>
      </div>`;
  }

  function voiceRow(m, index) {
    const key = m.key;
    if (m.pending) {
      return `<article class="v-row is-pending">
        <div class="c-name"><span class="v-letter">${esc(m.letter || String.fromCharCode(65 + index))}</span><div class="v-name-wrap"><span class="v-name">${esc(m.label)}</span><span class="v-lic">Preparing</span></div></div>
        <div class="c-rights"><span class="v-pending-pill"><span class="pulse-dot"></span>Preparing</span></div>
        <div class="c-pace">—</div><div class="c-made">—</div>
        <div class="c-listen"></div>
      </article>`;
    }
    const full = m.full || {};
    const fitUrl = full.fit_url || full.raw_url;
    const pace = full.wps != null ? full.wps : null;
    const made = full.gen_seconds != null ? `${Math.round(full.gen_seconds)} s` : '—';
    const rights = m.commercial
      ? `<div class="c-rights allowed"><span class="dot green"></span>Allowed</div>`
      : `<div class="c-rights testonly"><span class="dot red"></span>Test only</div>`;
    const lineChips = (m.lines || []).map((l) => `<button class="chip-play" type="button" data-play="${esc(l.url)}" data-title="${esc(m.label)} · Line ${esc(l.id)}" data-key="${esc(key)}">${ICONS.play}<span>Line ${esc(l.id)}</span></button>`).join('');
    const rawChip = (full.raw_url && full.fit_url) ? `<button class="chip-play" type="button" data-play="${esc(full.raw_url)}" data-title="${esc(m.label)} · raw full read" data-key="${esc(key)}">${ICONS.play}<span>Raw read · ${fmt(full.audio_seconds, 1)} s</span></button>` : '';
    const testChip = (full.test_url) ? `<button class="chip-play" type="button" data-play="${esc(full.test_url)}" data-title="${esc(m.label)} · line 1 test" data-key="${esc(key)}">${ICONS.play}<span>Line 1 test</span></button>` : '';
    const notes = (m.notes || []).map((n) => `<li>${esc(n)}</li>`).join('');
    const open = openMore.has(key);
    return `<article class="v-row" data-key="${esc(key)}">
      <div class="c-name"><span class="v-letter">${esc(m.letter || String.fromCharCode(65 + index))}</span><div class="v-name-wrap"><span class="v-name">${esc(m.label)}</span><span class="v-lic">${esc(shortLicence(m.licence))}</span></div></div>
      ${rights}
      <div class="c-pace">${pace != null ? fmt(pace, 2) : '—'}<small>wps</small></div>
      <div class="c-made">${esc(made)}</div>
      <div class="c-listen">
        ${fitUrl ? `<button class="table-play" type="button" data-play="${esc(fitUrl)}" data-title="${esc(m.label)} · full read" data-key="${esc(key)}" aria-label="Play ${esc(m.label)} full read">${ICONS.play}</button>` : ''}
        <button class="chev-btn" type="button" data-expand="${esc(key)}" aria-expanded="${open}" aria-controls="more-${esc(key)}" aria-label="More about ${esc(m.label)}">${ICONS.chevron}</button>
      </div>
      <div class="v-more" id="more-${esc(key)}" ${open ? '' : 'hidden'}>
        <div class="v-more-box">
          <p class="more-label">Short tests</p>
          <div class="chip-row">${lineChips}${rawChip}${testChip}</div>
          <p class="more-label">Notes</p>
          <ul class="more-notes">
            <li>Licence · ${esc(m.licence || 'not recorded')}${m.commercial ? ' (commercial use allowed)' : ' (test comparison only, not for the film)'}</li>
            ${full.gen_seconds != null ? `<li>Time to make the full read · ${fmt(full.gen_seconds, 0)} s on this laptop${m.load_seconds != null ? ` · load ${fmt(m.load_seconds, 1)} s` : ''}</li>` : ''}
            ${notes}
          </ul>
        </div>
      </div>
    </article>`;
  }

  function voiceTableMarkup(models) {
    const rows = models.map((m, i) => m.pending ? voiceRow(m, i) : voiceRow(m, i)).join('');
    return `<section class="card table-card" id="voice">
      <div class="table-head">
        <div><h2>Voice library</h2><p class="sub">Round 2: each model run the documented way, raw untouched output. Press play on a row for the full read.</p></div>
        <span class="mini-pill">Same script · 154 words</span>
      </div>
      <div class="v-head">
        <span class="c-name">Voice</span>
        <span class="c-rights">Use in film</span>
        <span class="c-pace">Pace</span>
        <span class="c-made">Made in</span>
        <span class="c-listen">Listen</span>
      </div>
      <div class="voice-rows">${rows}</div>
    </section>`;
  }

  function compareMarkup(models) {
    const ready = models.filter((m) => !m.pending);
    const lineSource = ready.find((m) => (m.dialog || []).length) || null;
    const lines = lineSource ? lineSource.dialog : [];
    if (!lines.length) return '';
    const headVoices = models.map((m) => `<div class="cmp-voice${m.commercial === false ? ' is-testonly' : ''}">
        <span class="v-letter">${esc(m.letter)}</span>
        <span class="cmp-voice-name${m.commercial === false ? ' testonly' : ''}">${esc(m.short || m.label)}</span>
      </div>`).join('');
    const rows = lines.map((ln) => {
      const cells = models.map((m) => {
        if (m.pending) return `<div class="cmp-cell is-missing">preparing</div>`;
        const d = (m.dialog || []).find((x) => x.id === ln.id);
        if (!d) return `<div class="cmp-cell is-missing">—</div>`;
        return `<div class="cmp-cell"><button class="cmp-play" type="button" data-play="${esc(d.url)}" data-title="${esc(m.label)} · Line ${esc(ln.id)}" data-key="${esc(m.key)}" aria-label="Play ${esc(m.label)} line ${esc(ln.id)}">${ICONS.play}</button><span class="cmp-dur">${fmt(d.audio_seconds, 1)} s</span></div>`;
      }).join('');
      return `<div class="cmp-row">
        <div class="cmp-line"><b>Line ${esc(ln.id)}</b><span>${esc(ln.text)}</span></div>
        ${cells}
      </div>`;
    }).join('');
    const fullCells = models.map((m) => {
      if (m.pending) return `<div class="cmp-cell is-missing">preparing</div>`;
      const full = m.full || {};
      const url = full.fit_url || full.raw_url;
      if (!url) return `<div class="cmp-cell is-missing">—</div>`;
      return `<div class="cmp-cell"><button class="cmp-play" type="button" data-play="${esc(url)}" data-title="${esc(m.label)} · full read" data-key="${esc(m.key)}" aria-label="Play ${esc(m.label)} full read">${ICONS.play}</button><span class="cmp-dur">${full.fit_seconds != null ? fmt(full.fit_seconds, 1) + ' s' : (full.audio_seconds != null ? fmt(full.audio_seconds, 1) + ' s' : '')}</span></div>`;
    }).join('');
    return `<section class="card compare-card" id="compare">
      <div class="compare-head">
        <div><h2>Same dialogue, every voice</h2><p class="sub">Round 2 · documented setups. One row per line; press any circle to hear that model say that exact line. Every clip is raw output — no time-stretching, no loudness squash.</p></div>
        <div class="compare-legend">
          <span class="legend-item"><span class="dot green"></span>Allowed in film</span>
          <span class="legend-item"><span class="dot red"></span>Test only</span>
        </div>
      </div>
      <div class="compare-scroll">
        <div class="cmp-table">
          <div class="cmp-headrow"><div class="cmp-line-head">Line</div>${headVoices}</div>
          ${rows}
          <div class="cmp-row is-fullread">
            <div class="cmp-line"><b>Full read</b><span>All 10 lines · raw, untouched output</span></div>
            ${fullCells}
          </div>
        </div>
      </div>
    </section>`;
  }

  function sceneMarkup() {
    const d = STATE.decisions.scene01 || {};
    const s1 = (STATE.scenes || []).find((s) => String(s.id) === '01') || {};
    const clipUrl = s1.clipUrl || '/media/review/scene-01-window-hook/scene-01.mp4';
    const proofUrl = s1.proofUrl || '/media/review/scene-01-window-hook/qa/contact-sheet-360.jpg';
    const poster = '/media/review/scene-01-window-hook/qa/still-3-t01.8s-360w.jpg';
    const st = d.status || 'IN_REVIEW';
    let pillClass = 'waiting';
    let pillText = 'Waiting for your check';
    let title = 'Is Scene 1 good?';
    let copy = 'Watch the 11-second clip. If the picture and sound look right, approve it. If something is wrong, tell us what to change.';
    if (st === 'APPROVED_LOCKED') {
      pillClass = 'approved'; pillText = 'Approved and locked';
      title = 'Scene 1 is locked in.';
      copy = 'You are happy with this clip. Scene 2 can be shown next. You can still ask for changes later.';
    } else if (st === 'CHANGES_REQUESTED') {
      pillClass = 'changes'; pillText = 'Changes requested';
      title = 'We have your change note.';
      copy = 'Scene 1 will be revised using your note and shown to you again. You can edit the note and send it again if needed.';
    }
    const notes = notesDraft === null ? (d.notes || '') : notesDraft;
    const openBox = st === 'CHANGES_REQUESTED';
    const approved = st === 'APPROVED_LOCKED';
    return `<section class="card lower-card scene-card" id="scene">
      <div class="card-head">
        <div><h2>Scene 1 review</h2><p class="sub">The first 11 seconds · approve it or ask for changes.</p></div>
      </div>
      <div class="scene-body">
        <div class="scene-media">
          <div class="media-frame"><video controls playsinline preload="metadata" poster="${esc(poster)}" src="${esc(clipUrl)}"></video></div>
          <a class="still-link" href="${esc(proofUrl)}" target="_blank" rel="noopener">Still sheet ↗</a>
        </div>
        <div class="decision-panel">
          <div class="status-line"><span class="status-pill ${pillClass}"><span class="dot"></span>${esc(pillText)}</span></div>
          <h3 class="decision-title">${esc(title)}</h3>
          <p class="decision-copy">${esc(copy)}</p>
          <div class="decision-actions">
            <button id="btn-approve" class="btn primary" type="button" ${busy || approved ? 'disabled' : ''}>${ICONS.check}<span>${approved ? 'Scene 1 approved' : 'Looks good — lock Scene 1'}</span></button>
            <button id="btn-changes-toggle" class="btn soft" type="button" aria-expanded="${openBox}">Request changes</button>
          </div>
          <div id="change-box" class="change-box" ${openBox ? '' : 'hidden'}>
            <label class="field-label" for="scene-notes">What should we change?</label>
            <textarea id="scene-notes" placeholder="Example: the hole is hard to see at 0:04. Make it bigger.">${esc(notes)}</textarea>
            <div class="change-actions">
              <button id="btn-send-changes" class="btn amber" type="button" ${busy ? 'disabled' : ''}>Send change request</button>
              <button id="btn-cancel-changes" class="btn quiet" type="button">Cancel</button>
            </div>
          </div>
          <p class="fineprint">Approving locks Scene 1 and unlocks <strong>Scene 2</strong>. Scenes 3–7 stay locked until each earlier scene is approved.</p>
        </div>
      </div>
    </section>`;
  }

  function filmMarkup() {
    const f = STATE.film || {};
    const fv = STATE.finalVoice || {};
    const voiceReady = !!fv.ready && !!fv.previewUrl;
    const previewSrc = voiceReady ? fv.previewUrl : '/media/' + ((f.preview && f.preview.path) || 'out/airplane-window-002-preview-1080x1920.mp4');
    const sceneOk = (STATE.decisions.scene01 || {}).status === 'APPROVED_LOCKED';
    const cands = (STATE.musicPack && STATE.musicPack.candidates) || [];
    const todos = [
      voiceReady
        ? { state: 'todo', title: 'B2 read + mix draft ready to hear', hint: 'Qwen Custom Aiden is selected. Listen to the new read and provisional mix; final approval is still open.' }
        : { state: 'todo', title: 'A voice you like', hint: 'Listen to the voices and tell us your favourite.' },
      { state: sceneOk ? 'done' : 'todo', title: sceneOk ? 'Scene 1 approved' : 'Your OK on Scene 1', hint: sceneOk ? 'Scene 1 is locked.' : 'Watch Scene 1 and approve it or ask for changes.' },
      { state: 'todo', title: 'Bespoke score v2 — listen + approve', hint: 'New hand-coded score replaces the rejected Cirrus bed. Listen solo or in the mix; owner approval is still open.' },
      { state: 'todo', title: 'Finished sound mix', hint: 'Mixed and checked on phone, earbuds and laptop.' },
      { state: 'stop', title: 'Ready to upload', hint: 'Not yet. Everything above needs to be finished first.' }
    ];
    const rows = todos.map((t) => `<li class="todo-row"><span class="todo-icon ${t.state}">${t.state === 'done' ? ICONS.check : (t.state === 'stop' ? ICONS.x : ICONS.dot)}</span><span class="todo-text"><b>${esc(t.title)}</b><small>${esc(t.hint)}</small></span></li>`).join('');
    const oldRows = cands.map((c) => c.demoUrl ? `<div class="old-row"><div class="old-name">${esc(c.label)} · ${esc(c.title)} <span>· old option</span></div><button class="old-play chip-play" type="button" data-play="${esc(c.demoUrl)}" data-title="${esc(c.label)} · ${esc(c.title)} (old option)">${ICONS.play}<span>Play</span></button></div>` : '').join('');
    return `<section class="card lower-card film-card" id="film">
      <div class="card-head">
        <div><h2>Full film</h2><p class="sub">${voiceReady ? 'B2 voice + provisional mix · 53 seconds · not final' : 'Silent preview · 53 seconds · not final.'}</p></div>
      </div>
      <div class="film-body">
        <div class="film-media">
          <div class="media-frame small"><video controls playsinline preload="metadata" src="${esc(previewSrc)}"></video></div>
          <span class="film-caption">${esc(voiceReady ? (fv.previewCaption || 'B2 voice + provisional mix · not final') : 'No voice yet')}</span>
        </div>
        <div class="film-info">
          <ul class="todo-list">${rows}</ul>
          ${cands.length ? `<details class="old-box"><summary>Hear old music options (reference only)</summary><div class="old-list">${oldRows}</div><p class="old-note">The old four songs did not fit the story. You do not need to choose one.</p></details>` : ''}
        </div>
      </div>
    </section>`;
  }

  function finalVoiceMarkup(data) {
    if (!data || !data.ready || !data.lines || !data.lines.length) return '';
    const rows = data.lines.map((l) => `<div class="fv-line">
        <span class="fv-num">${esc(String(l.id).padStart(2, '0'))}</span>
        <div class="fv-main">
          <div class="fv-top"><b>${esc(l.slug || l.beat || '')}</b><span class="fv-beat">${esc(l.beat || '')}</span><span class="fv-time">${esc(l.speechStart || '')}–${esc(l.speechEnd || '')} s</span></div>
          <p class="fv-text">${esc(l.text || '')}</p>
          <p class="fv-dir">${esc(l.direction || '')}</p>
        </div>
        <button class="cmp-play" type="button" data-play="${esc(l.rawUrl)}" data-title="${esc('B2 final read · Line ' + l.id + ' · ' + (l.slug || ''))}" data-key="final-voice" aria-label="Play B2 final line ${esc(l.id)}">${ICONS.play}</button>
        <span class="cmp-dur">${fmt(l.speechSeconds, 1)} s</span>
      </div>`).join('');
    const clips = [
      data.mixUrl ? `<button class="chip-play fv-primary" type="button" data-play="${esc(data.mixUrl)}" data-title="${esc(data.mixTitle || 'B2 provisional mix')}" data-key="final-mix">${ICONS.play}<span>${esc(data.mixLabel || 'Provisional mix · B2 voice + bespoke score')}</span></button>` : '',
      data.scoreUrl ? `<button class="chip-play" type="button" data-play="${esc(data.scoreUrl)}" data-title="${esc(data.scoreTitle || 'Bespoke score v2')}" data-key="final-mix">${ICONS.play}<span>${esc(data.scoreLabel || 'Bespoke score only · 53 s')}</span></button>` : '',
      data.stemUrl ? `<button class="chip-play" type="button" data-play="${esc(data.stemUrl)}" data-title="${esc('B2 voice stem solo · 53 s')}" data-key="final-mix">${ICONS.play}<span>Voice stem solo</span></button>` : ''
    ].join('');
    return `<section class="card final-voice-card" id="final-voice">
      <div class="compare-head">
        <div><h2>${esc(data.title || 'Film 002 voice · B2')}</h2><p class="sub">${esc(data.subtitle || '')}</p></div>
        <div class="compare-legend"><span class="mini-pill">${esc(data.badge || 'Selected for Film 002')}</span></div>
      </div>
      <div class="fv-brief"><b>Config</b> ${esc(data.configLine || '')}</div>
      ${data.disclosure ? `<div class="fv-brief"><b>Disclosure</b> ${esc(data.disclosure)}</div>` : ''}
      <div class="fv-actions">${clips}</div>
      <div class="fv-list">${rows}</div>
      <p class="chart-note">${esc(data.notes || '')}</p>
    </section>`;
  }

  function emotionMarkup(data) {
    if (!data || !data.models || !data.models.length) return '';
    const cols = [];
    data.models.forEach((m) => {
      (m.modes || []).forEach((mode, i) => {
        cols.push({ model: m, mode, code: (m.letter || '') + (i + 1) });
      });
    });
    const colHeads = cols.map((c) => `<div class="emo-voice${c.model.commercial === false ? ' is-testonly' : ''}">
        <span class="v-letter">${esc(c.code)}</span>
        <span class="cmp-voice-name${c.model.commercial === false ? ' testonly' : ''}">${esc(c.model.short || c.model.name)}</span>
        <span class="emo-mode">${esc(c.mode.label || '')}</span>
      </div>`).join('');
    const rows = (data.emotions || []).map((em) => {
      const cells = cols.map((c) => {
        const clip = c.mode.clips && c.mode.clips[em.key];
        if (!clip || !clip.url) return `<div class="cmp-cell is-missing">${esc(c.mode.missingNote || 'not generated')}</div>`;
        return `<div class="cmp-cell"><button class="cmp-play" type="button" data-play="${esc(clip.url)}" data-title="${esc((c.model.short || c.model.name) + ' · ' + em.label + ' · ' + (c.mode.label || ''))}" data-key="${esc(c.model.key)}" aria-label="Play ${esc((c.model.short || c.model.name) + ' ' + em.label + ' ' + (c.mode.label || ''))}">${ICONS.play}</button><span class="cmp-dur">${fmt(clip.audio_seconds, 1)} s</span></div>`;
      }).join('');
      return `<div class="emo-row">
        <div class="cmp-line"><b>${esc(em.label)}</b><span>${esc(em.text)}</span><small class="emo-dir">${esc(em.direction || '')}</small></div>
        ${cells}
      </div>`;
    }).join('');
    const capCards = (data.models || []).map((m) => `<div class="emo-cap${m.commercial === false ? ' is-testonly' : ''}">
        <div class="emo-cap-head"><span class="v-letter">${esc(m.letter || '')}</span><span class="emo-cap-name">${esc(m.name || m.key)}</span><span class="emo-lic">${m.commercial === false ? 'TEST ONLY' : esc(m.licence || '')}</span></div>
        <p>${esc(m.capability || '')}</p>
      </div>`).join('');
    const anchors = (data.anchors || []).map((a) => `<button class="chip-play" type="button" data-play="${esc(a.url)}" data-title="${esc(a.label)}">${ICONS.play}<span>${esc(a.label)}</span></button>`).join('');
    return `<section class="card emotion-card" id="emotion">
      <div class="compare-head">
        <div><h2>${esc(data.title || 'Emotion / delivery audition')}</h2><p class="sub">${esc(data.subtitle || '')}</p></div>
        <div class="compare-legend">
          <span class="legend-item"><span class="dot green"></span>Film candidate</span>
          <span class="legend-item"><span class="dot red"></span>Test only</span>
        </div>
      </div>
      <div class="emo-brief"><b>Voice brief:</b> ${esc(data.voiceBrief || '')}</div>
      <div class="emo-caps">${capCards}</div>
      ${anchors ? `<div class="emo-anchors"><p class="more-label">Shared anchor clips (25yo US male)</p><div class="chip-row">${anchors}</div></div>` : ''}
      <div class="compare-scroll">
        <div class="emo-table">
          <div class="emo-headrow"><div class="cmp-line-head">Line · target emotion</div>${colHeads}</div>
          ${rows}
        </div>
      </div>
      <p class="chart-note emo-note">${esc(data.notes || '')}</p>
    </section>`;
  }

  function extrasMarkup(extras) {
    if (!extras || !extras.length) return '';
    const groups = extras.map((g) => {
      const items = (g.items || []).filter((it) => it.url).map((it) =>
        `<button class="chip-play" type="button" data-play="${esc(it.url)}" data-title="${esc(it.title)}">${ICONS.play}<span>${esc(it.title)}${it.meta ? ' · ' + esc(it.meta) : ''}</span></button>`
      ).join('');
      return `<div class="extra-group"><h3>${esc(g.title)}</h3><p class="sub">${esc(g.note || '')}</p><div class="chip-row">${items}</div></div>`;
    }).join('');
    return `<section class="card extras-card" id="extras">
      <div class="card-head">
        <div><h2>All Round 2 runs</h2><p class="sub">Every other documented config, screen take and auditioned voice — raw files, press to play.</p></div>
        <span class="mini-pill">Raw audio</span>
      </div>
      <div class="extras-list">${groups}</div>
    </section>`;
  }

  /* ---------------- render & bind ---------------- */
  function render() {
    const app = $('#app');
    if (!app || !STATE) return;
    const models = orderedModels();
    app.innerHTML = `<div class="dash">
        <div class="col-left">
          ${summaryMarkup(models)}
          ${tilesMarkup(models)}
        </div>
        <div class="col-right">
          ${performanceMarkup(models)}
          ${voiceTableMarkup(models)}
        </div>
      </div>
      ${finalVoiceMarkup(STATE.finalVoice)}
      <div class="lower-grid">
        ${sceneMarkup()}
        ${filmMarkup()}
      </div>
      ${compareMarkup(models)}
      ${emotionMarkup(STATE.emotionAudition)}
      ${extrasMarkup((STATE.voiceBakeoff || {}).extras)}`;
    bind();
    syncPlayerUi();
  }

  function bind() {
    $$('[data-play]').forEach((b) => b.addEventListener('click', () => playAudio(b.dataset.play, b.dataset.title, b.dataset.key)));
    $$('[data-expand]').forEach((b) => b.addEventListener('click', () => {
      const key = b.dataset.expand;
      const panel = document.getElementById('more-' + key);
      if (!panel) return;
      const opening = panel.hidden;
      panel.hidden = !opening;
      b.setAttribute('aria-expanded', String(opening));
      if (opening) openMore.add(key); else openMore.delete(key);
    }));

    const sceneNotes = $('#scene-notes');
    if (sceneNotes) sceneNotes.addEventListener('input', () => { notesDraft = sceneNotes.value; });

    const approve = $('#btn-approve');
    if (approve) approve.addEventListener('click', async () => {
      if (busy) return;
      if (!confirm('Lock Scene 1?\n\nThis means the picture and sound look good to you, and Scene 2 can be shown next.')) return;
      busy = true;
      try {
        STATE = await api('/api/scene/01/decision', { decision: 'APPROVED_LOCKED', notes: notesDraft || '' });
        notesDraft = (STATE.decisions.scene01 && STATE.decisions.scene01.notes) || '';
        busy = false;
        toast('Saved — Scene 1 is locked.');
        render();
      } catch (e) { busy = false; toast('Could not save: ' + e.message, true); }
    });

    const toggleBtn = $('#btn-changes-toggle');
    if (toggleBtn) toggleBtn.addEventListener('click', () => {
      const box = $('#change-box');
      if (!box) return;
      const opening = box.hidden;
      box.hidden = !opening;
      toggleBtn.setAttribute('aria-expanded', String(opening));
      if (opening && sceneNotes) { sceneNotes.focus(); sceneNotes.scrollIntoView({ behavior: 'smooth', block: 'center' }); }
    });

    const cancel = $('#btn-cancel-changes');
    if (cancel) cancel.addEventListener('click', () => {
      const box = $('#change-box');
      const st = (STATE.decisions.scene01 || {}).status;
      if (!box) return;
      if (st === 'CHANGES_REQUESTED') { toast('This scene already has a change request. Edit the note and send it again to replace it.', false); return; }
      box.hidden = true;
      if (toggleBtn) toggleBtn.setAttribute('aria-expanded', 'false');
    });

    const send = $('#btn-send-changes');
    if (send) send.addEventListener('click', async () => {
      if (busy) return;
      const notes = (sceneNotes ? sceneNotes.value : notesDraft || '').trim();
      if (!notes) {
        toast('Write what you want to change first.', true);
        if (sceneNotes) sceneNotes.focus();
        return;
      }
      busy = true;
      try {
        STATE = await api('/api/scene/01/decision', { decision: 'CHANGES_REQUESTED', notes });
        notesDraft = (STATE.decisions.scene01 && STATE.decisions.scene01.notes) || notes;
        busy = false;
        toast('Saved — change request sent.');
        render();
      } catch (e) { busy = false; toast('Could not save: ' + e.message, true); }
    });
  }

  async function init() {
    setupAudio();
    try {
      await loadState();
      render();
      if (location.hash && $(location.hash)) $(location.hash).scrollIntoView();
    } catch (e) {
      $('#app').innerHTML = `<div class="loading-card">Could not load the review page: ${esc(e.message)}</div>`;
    }
  }

  document.addEventListener('DOMContentLoaded', init);
})();
