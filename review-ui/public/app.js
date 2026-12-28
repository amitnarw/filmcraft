/* Filmcraft Review-UI Phase 1 - structured scene editor (no external deps, no innerHTML for data). */
(function () {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const clone = (v) => JSON.parse(JSON.stringify(v));

  let server = null;
  let draft = null;
  let selectedSceneId = null;
  let validation = { valid: false, errors: [], warnings: [], changed_scenes: [], hashes: {} };
  let dirty = false;
  let busy = false;
  let debounceTimer = null;
  let localFrame = 0;
  let selectedMediaPath = "";
  let toastTimer = null;
  let rafId = null;
  let validating = false;
  let pendingValidate = false;

  /* ------------------------------------------------------------ DOM helper */

  function h(tag, props, ...kids) {
    const el = document.createElement(tag);
    let deferredValue;
    let hasDeferredValue = false;
    for (const [k, v] of Object.entries(props || {})) {
      if (v === undefined || v === null) continue;
      if (k === "class") el.className = v;
      else if (k === "text") el.textContent = v;
      else if (k === "dataset") Object.assign(el.dataset, v);
      else if (k === "style") Object.assign(el.style, v);
      else if (k === "value" && (tag === "select" || tag === "textarea")) { deferredValue = v; hasDeferredValue = true; }
      else if (k.startsWith("on") && typeof v === "function") el.addEventListener(k.slice(2).toLowerCase(), v);
      else if (k in el) { try { el[k] = v; } catch (e) { el.setAttribute(k, String(v)); } }
      else el.setAttribute(k, String(v));
    }
    for (const kid of kids.flat(Infinity)) {
      if (kid === null || kid === undefined || kid === false) continue;
      el.append(kid && kid.nodeType ? kid : document.createTextNode(String(kid)));
    }
    if (hasDeferredValue) el.value = deferredValue;
    return el;
  }

  function field(label, control, cls) {
    return h("label", { class: "field" + (cls ? " " + cls : "") }, h("span", { text: label }), control);
  }

  function numInput(value, onNum, opts) {
    opts = opts || {};
    const inp = h("input", {
      type: "number",
      value: value === null || value === undefined ? "" : String(value),
      step: opts.step !== undefined ? String(opts.step) : "1",
      min: opts.min !== undefined ? String(opts.min) : null,
      max: opts.max !== undefined ? String(opts.max) : null,
    });
    inp.addEventListener("input", () => {
      const raw = inp.value.trim();
      onNum(raw === "" ? null : Number(raw));
    });
    return inp;
  }

  function textInput(value, onText, opts) {
    opts = opts || {};
    const inp = h("input", { type: "text", value: value === null || value === undefined ? "" : String(value), placeholder: opts.placeholder || null });
    inp.addEventListener("input", () => onText(inp.value));
    return inp;
  }

  function textArea(value, onText, rows) {
    const ta = h("textarea", { rows: String(rows || 2), value: value === null || value === undefined ? "" : String(value) });
    ta.addEventListener("input", () => onText(ta.value));
    return ta;
  }

  function selectInput(value, options, onChange) {
    const sel = h("select", {}, options.map((o) => {
      const val = typeof o === "string" ? o : o.value;
      const label = typeof o === "string" ? o : o.label;
      return h("option", { value: val, text: label });
    }));
    const values = options.map((o) => (typeof o === "string" ? o : o.value));
    if (value !== undefined && value !== null && !values.includes(String(value))) {
      sel.append(h("option", { value: String(value), text: String(value) }));
    }
    sel.value = value === undefined || value === null ? "" : String(value);
    sel.addEventListener("change", () => onChange(sel.value));
    return sel;
  }

  function checkInput(checked, label, onChange) {
    const inp = h("input", { type: "checkbox", checked: Boolean(checked) });
    inp.addEventListener("change", () => onChange(inp.checked));
    return h("label", { class: "check" }, inp, h("span", { text: label }));
  }

  function rangeInput(value, min, max, step, onNum) {
    const out = h("output", { text: formatNum(value) });
    const inp = h("input", { type: "range", min: String(min), max: String(max), step: String(step), value: String(value) });
    inp.addEventListener("input", () => {
      const n = Number(inp.value);
      out.textContent = formatNum(n);
      onNum(n);
    });
    return h("div", { class: "range-row" }, inp, out);
  }

  function formatNum(v) {
    if (typeof v !== "number" || !isFinite(v)) return "—";
    return Number.isInteger(v) ? String(v) : v.toFixed(2);
  }

  /* ---------------------------------------------------------------- toasts */

  function toast(msg, isError) {
    const el = $("toast");
    el.textContent = msg;
    el.className = "toast" + (isError ? " error" : "");
    el.hidden = false;
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { el.hidden = true; }, isError ? 6500 : 4200);
  }

  function setBusy(flag) {
    busy = flag;
    for (const id of ["btn-validate", "btn-save", "btn-render", "btn-qa", "btn-add-scene"]) {
      const b = $(id);
      if (b) b.disabled = flag;
    }
  }

  /* ----------------------------------------------------------------- state */

  function currentScene() {
    if (!draft || !Array.isArray(draft.scenes)) return null;
    let s = draft.scenes.find((x) => x && x.id === selectedSceneId);
    if (!s) {
      s = draft.scenes[0] || null;
      selectedSceneId = s ? s.id : null;
    }
    return s;
  }

  function sceneLength(scene) {
    if (!scene) return 1;
    const len = Number(scene.end_frame) - Number(scene.start_frame);
    return Number.isFinite(len) && len > 0 ? len : 1;
  }

  function markDirty() {
    dirty = true;
    updateDirtyFlag();
    scheduleValidate();
  }

  function updateDirtyFlag() {
    const el = $("dirty-flag");
    if (!el) return;
    el.textContent = dirty ? "unsaved changes" : "saved";
    el.className = "pill" + (dirty ? " dirty" : " ok");
  }

  function scheduleValidate() {
    if (debounceTimer) clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => { runValidate(false); }, 320);
  }

  async function api(path, options) {
    const opts = Object.assign({ headers: {} }, options || {});
    if (opts.body !== undefined) {
      opts.headers["Content-Type"] = "application/json";
      opts.body = JSON.stringify(opts.body);
    }
    const res = await fetch(path, opts);
    let data = null;
    try { data = await res.json(); } catch (e) { data = { ok: false, error: "server returned non-JSON" }; }
    if (!res.ok && data && data.ok !== false) data.ok = false;
    return { status: res.status, data };
  }

  async function runValidate(showToast) {
    if (!draft) return;
    if (validating) { pendingValidate = true; return; }
    validating = true;
    try {
      const { data } = await api("/api/validate", { method: "POST", body: { config: draft } });
      if (data && Array.isArray(data.errors)) validation = data;
      renderValidationPanel();
      renderSceneList();
      renderCacheList();
      if (showToast) toast(data.valid ? "Config valid" : "Config has errors — see Validation panel", !data.valid);
    } catch (e) {
      toast("Validate failed: " + (e && e.message ? e.message : e), true);
    } finally {
      validating = false;
      if (pendingValidate) { pendingValidate = false; runValidate(false); }
    }
  }

  async function loadState(keepDraft) {
    const { data } = await api("/api/state");
    if (!data || !data.ok) { toast("Could not load state: " + (data && data.error ? data.error : "unknown error"), true); return; }
    server = data;
    if (!keepDraft) {
      draft = data.config ? clone(data.config) : null;
      dirty = false;
    }
    if (!selectedSceneId || !draft || !draft.scenes.some((s) => s.id === selectedSceneId)) {
      selectedSceneId = draft && draft.scenes && draft.scenes[0] ? draft.scenes[0].id : null;
      localFrame = 0;
    }
    validation = data.validation || { valid: false, errors: [], warnings: [], changed_scenes: [], hashes: {} };
    renderHeader();
    renderSceneList();
    renderEditor();
    renderMediaSelect();
    applySelectedMedia(false);
    renderValidationPanel();
    renderQaPanel();
    renderVersions();
    renderAudit();
    renderCacheList();
    renderTimeline();
    updateFrameUi();
    drawOverlay();
  }

  /* ---------------------------------------------------------------- header */

  function renderHeader() {
    $("project-line").textContent = server ? "Project: " + server.project : "No project";
    const badge = $("renderer-badge");
    if (server && server.renderer && server.renderer.configured) {
      badge.textContent = "renderer configured";
      badge.className = "pill ok";
      badge.title = (server.renderer.command || []).join(" ") + " (" + server.renderer.source + ")";
    } else {
      badge.textContent = "no renderer";
      badge.className = "pill warn";
      badge.title = "Pass --render-cmd or add review/render-config.json with render_command";
    }
    updateDirtyFlag();
    $("btn-render").disabled = busy || !draft || dirty;
    $("btn-render").title = dirty ? "Save a version before rendering changed chunks" : "";
  }

  function renderSummary() {
    const box = $("config-summary");
    box.textContent = "";
    if (!draft) { box.append(h("div", { text: "review/scene-config.json not found. Run scripts/new_film.py to scaffold a project." })); return; }
    const scenes = Array.isArray(draft.scenes) ? draft.scenes : [];
    const total = scenes.reduce((acc, s) => acc + Math.max(0, (Number(s.end_frame) || 0) - (Number(s.start_frame) || 0)), 0);
    const fps = Number(draft.fps) || 30;
    const cached = Object.values(server && server.cache ? server.cache : {}).filter((c) => c.cached).length;
    box.append(
      h("div", {}, h("strong", { text: "Film " }), String(draft.film_number || "—")),
      h("div", {}, h("strong", { text: "Title: " }), String(draft.title || "—")),
      h("div", {}, h("strong", { text: "Format: " }), String(draft.width) + "×" + String(draft.height) + " @ " + fps + " fps"),
      h("div", {}, h("strong", { text: "Length: " }), total + " frames · " + (total / fps).toFixed(1) + " s"),
      h("div", {}, h("strong", { text: "Scenes: " }), scenes.length + " · cached chunks: " + cached),
    );
  }

  /* ------------------------------------------------------------ scene list */

  function cacheStatus(scene) {
    if (!scene || !scene.render) return { label: "unknown", cls: "" };
    const key = scene.render.chunk_key;
    const saved = server && server.cache ? server.cache[key] : null;
    const draftHash = validation && validation.hashes ? validation.hashes[scene.id] : null;
    if (saved && saved.cached) {
      if (draftHash && saved.hash && draftHash !== saved.hash) return { label: "changed", cls: "warn" };
      return { label: "cached", cls: "ok" };
    }
    return { label: "not rendered", cls: "" };
  }

  function renderSceneList() {
    const list = $("scene-list");
    list.textContent = "";
    if (!draft || !Array.isArray(draft.scenes)) { renderSummary(); return; }
    const changed = new Map();
    for (const c of validation.changed_scenes || []) changed.set(c.scene_id, c.changes || []);
    // ensure selected exists
    currentScene();
    for (const scene of draft.scenes) {
      if (!scene) continue;
      const cs = cacheStatus(scene);
      const len = Math.max(0, (Number(scene.end_frame) || 0) - (Number(scene.start_frame) || 0));
      const changes = changed.get(scene.id);
      list.append(h("button", {
        type: "button",
        class: "scene-item" + (scene.id === selectedSceneId ? " active" : ""),
        onclick: () => {
          if (scene.id === selectedSceneId) return;
          selectedSceneId = scene.id;
          localFrame = 0;
          renderSceneList();
          renderEditor();
          renderTimeline();
          updateFrameUi();
          drawOverlay();
        },
      },
        h("span", { class: "s-title", text: scene.id + " · " + (scene.title || scene.slug || "untitled") }),
        h("span", { class: "s-meta" }, h("span", { text: len + "f · " + scene.render.chunk_key }), h("span", { class: "pill " + cs.cls, text: cs.label })),
        changes && changes.length ? h("span", { class: "s-change", text: "changed: " + changes.join(", ") }) : null,
      ));
    }
    renderSummary();
  }

  /* --------------------------------------------------------------- editor */

  function rerenderEditorStructural() {
    renderEditor();
    renderSceneList();
    renderTimeline();
    updateFrameUi();
    drawOverlay();
    markDirty();
  }

  function renderEditor() {
    const root = $("editor");
    root.textContent = "";
    const scene = currentScene();
    const titleEl = $("editor-title");
    titleEl.textContent = scene ? "Scene " + scene.id + " — " + (scene.title || scene.slug || "untitled") : "Scene editor";
    if (!draft) {
      root.append(h("p", { class: "empty-note", text: "No scene-config.json loaded. Scaffold a project with scripts/new_film.py or save a valid config via the API." }));
      return;
    }
    root.append(buildGlobalFieldset());
    if (!scene) {
      root.append(h("p", { class: "empty-note", text: "No scenes yet. Use + Scene to add the first review block." }));
      return;
    }
    root.append(buildSceneFieldset(scene));
    root.append(buildVisibilityFieldset(scene));
    root.append(buildLookFieldset(scene));
    root.append(buildMusicFieldset(scene));
    root.append(buildCaptionsFieldset(scene));
    root.append(buildLabelsFieldset(scene));
    root.append(buildRenderFieldset(scene));
  }

  function buildGlobalFieldset() {
    const lt = draft.look_tokens && typeof draft.look_tokens === "object" ? draft.look_tokens : (draft.look_tokens = {});
    const sz = lt.caption_safe_zone && typeof lt.caption_safe_zone === "object" ? lt.caption_safe_zone : (lt.caption_safe_zone = { x: 0.08, y: 0.74, w: 0.84, h: 0.14 });

    const titleInp = textInput(draft.title, (v) => { draft.title = v; markDirty(); });
    const filmNo = numInput(draft.film_number, (v) => { draft.film_number = v; markDirty(); }, { min: 1 });
    const fpsInp = numInput(draft.fps, (v) => { draft.fps = v; markDirty(); previewChanged(); }, { min: 1 });
    const widthInp = numInput(draft.width, (v) => { draft.width = v; markDirty(); }, { min: 2, step: 2 });
    const heightInp = numInput(draft.height, (v) => { draft.height = v; markDirty(); }, { min: 2, step: 2 });
    const paletteInp = textInput(lt.palette, (v) => { lt.palette = v; markDirty(); });

    const gradeInp = textInput((lt.grade || []).join(", "), () => {}, { placeholder: "neutral, warm-paper, blueprint-ink" });
    gradeInp.addEventListener("change", () => {
      lt.grade = gradeInp.value.split(",").map((s) => s.trim()).filter(Boolean);
      rerenderEditorStructural();
    });
    const sizesInp = textInput((lt.caption_sizes || []).join(", "), () => {}, { placeholder: "small, standard, large" });
    sizesInp.addEventListener("change", () => {
      lt.caption_sizes = sizesInp.value.split(",").map((s) => s.trim()).filter(Boolean);
      rerenderEditorStructural();
    });

    const szInput = (key) => numInput(sz[key], (v) => { sz[key] = v; markDirty(); previewChanged(); }, { step: 0.01, min: 0, max: 1 });

    const fs = h("fieldset", { class: "fieldset" },
      h("legend", { text: "Film & look tokens" }),
      h("div", { class: "grid cols-2" },
        field("Film number", filmNo),
        field("Title", titleInp),
        field("Width (px)", widthInp),
        field("Height (px)", heightInp),
        field("FPS", fpsInp),
        field("Palette token", paletteInp),
        field("Grade tokens (comma separated)", gradeInp),
        field("Caption sizes (comma separated)", sizesInp),
      ),
      h("div", { class: "grid cols-4", style: { marginTop: "8px" } },
        field("Safe zone x", szInput("x")),
        field("Safe zone y", szInput("y")),
        field("Safe zone w", szInput("w")),
        field("Safe zone h", szInput("h")),
      ),
    );
    return fs;
  }

  function buildSceneFieldset(scene) {
    const titleInp = textInput(scene.title, (v) => { scene.title = v; markDirty(); renderSceneList(); }, {});
    const slugInp = textInput(scene.slug, (v) => { scene.slug = v; markDirty(); renderSceneList(); });
    const chunkInp = textInput(scene.render.chunk_key, (v) => { scene.render.chunk_key = v; markDirty(); renderSceneList(); renderCacheList(); });
    const startInp = numInput(scene.start_frame, (v) => {
      scene.start_frame = v;
      markDirty();
      previewChanged();
      renderTimeline();
      renderSceneList();
    }, { min: 0 });
    const endInp = numInput(scene.end_frame, (v) => {
      scene.end_frame = v;
      markDirty();
      previewChanged();
      renderTimeline();
      renderSceneList();
    }, { min: 0 });
    const handleInp = numInput(scene.handle_frames, (v) => { scene.handle_frames = v; markDirty(); }, { min: 0 });
    const trimIn = numInput(scene.trim.in, (v) => { scene.trim.in = v; markDirty(); }, { min: 0 });
    const trimOut = numInput(scene.trim.out, (v) => { scene.trim.out = v; markDirty(); }, { min: 0 });

    return h("fieldset", { class: "fieldset" },
      h("legend", { text: "Scene " + scene.id + " · basics" }),
      h("div", { class: "grid cols-2" },
        field("Title", titleInp),
        field("Slug", slugInp),
        field("Chunk key", chunkInp),
        field("Handle frames", handleInp),
      ),
      h("div", { class: "grid cols-4", style: { marginTop: "8px" } },
        field("Start frame", startInp),
        field("End frame", endInp),
        field("Trim in", trimIn),
        field("Trim out", trimOut),
      ),
      h("div", { class: "add-row" },
        h("button", {
          type: "button",
          class: "btn small danger",
          disabled: draft.scenes.length <= 1,
          title: draft.scenes.length <= 1 ? "A film needs at least one scene" : "Remove this scene from the config",
          onclick: () => {
            if (!window.confirm("Remove scene " + scene.id + " from scene-config.json? Saved snapshots keep the old version.")) return;
            draft.scenes = draft.scenes.filter((s) => s !== scene);
            selectedSceneId = draft.scenes[0] ? draft.scenes[0].id : null;
            localFrame = 0;
            rerenderEditorStructural();
            previewChanged();
          },
        }, "Remove scene"),
      ),
    );
  }

  function buildVisibilityFieldset(scene) {
    const v = scene.visibility || (scene.visibility = { captions: true, labels: true, arrows: true, wink: false });
    const keys = [["captions", "Captions"], ["labels", "Labels"], ["arrows", "Arrows"], ["wink", "Wink"]];
    return h("fieldset", { class: "fieldset" },
      h("legend", { text: "Visibility" }),
      h("div", { class: "grid cols-4" },
        keys.map(([key, label]) => checkInput(v[key], label, (checked) => {
          v[key] = checked;
          if (key === "wink" && checked) markDirty();
          previewChanged();
          markDirty();
        })),
      ),
    );
  }

  function buildLookFieldset(scene) {
    const look = scene.look || (scene.look = { token: "", opacity: 1, grain: 0.03, vignette: 0.2 });
    const tokens = (draft.look_tokens && Array.isArray(draft.look_tokens.grade) ? draft.look_tokens.grade : []).slice();
    const tokenSel = selectInput(look.token, tokens.length ? tokens : [look.token], (val) => {
      look.token = val;
      markDirty();
      previewChanged();
    });
    return h("fieldset", { class: "fieldset" },
      h("legend", { text: "Look" }),
      h("div", { class: "grid cols-2" }, field("Look token", tokenSel)),
      h("div", { class: "grid cols-3", style: { marginTop: "8px" } },
        field("Opacity", rangeInput(look.opacity, 0, 1, 0.01, (n) => { look.opacity = n; markDirty(); previewChanged(); })),
        field("Grain", rangeInput(look.grain, 0, 1, 0.01, (n) => { look.grain = n; markDirty(); previewChanged(); })),
        field("Vignette", rangeInput(look.vignette, 0, 1, 0.01, (n) => { look.vignette = n; markDirty(); previewChanged(); })),
      ),
    );
  }

  function buildMusicFieldset(scene) {
    const m = scene.music || (scene.music = {});
    const stems = m.stems || (m.stems = { music_db: 0, ambience_db: 0, foley_db: 0, voice_db: 0 });
    const cands = ["A", "B", "C", "D", "E"];
    const candSel = selectInput(m.candidate, cands, (val) => { m.candidate = val; markDirty(); });
    const cueInp = textInput(m.cue, (v) => { m.cue = v; markDirty(); });
    const inInp = numInput(m.source_in_sec, (v) => { m.source_in_sec = v; markDirty(); }, { step: 0.1, min: 0 });
    const outInp = numInput(m.source_out_sec, (v) => { m.source_out_sec = v; markDirty(); }, { step: 0.1, min: 0 });
    const xfInp = numInput(m.crossfade_sec, (v) => { m.crossfade_sec = v; markDirty(); }, { step: 0.1, min: 0, max: 5 });
    const targetInp = numInput(m.master_target_lufs, (v) => { m.master_target_lufs = v; markDirty(); }, { step: 0.5, min: -24, max: -8 });
    const stemInp = (key) => numInput(stems[key], (v) => { stems[key] = v; markDirty(); }, { step: 0.5, min: -60, max: 12 });
    return h("fieldset", { class: "fieldset" },
      h("legend", { text: "Music & stems (owner choice must be recorded separately)" }),
      h("div", { class: "grid cols-3" },
        field("Candidate", candSel),
        field("Cue", cueInp),
        field("Master target LUFS", targetInp),
        field("Source in (s)", inInp),
        field("Source out (s)", outInp),
        field("Crossfade (s)", xfInp),
      ),
      h("div", { class: "grid cols-4", style: { marginTop: "8px" } },
        field("Music dB", stemInp("music_db")),
        field("Ambience dB", stemInp("ambience_db")),
        field("Foley dB", stemInp("foley_db")),
        field("Voice dB", stemInp("voice_db")),
      ),
    );
  }

  function nextItemId(list, prefix) {
    let max = 0;
    for (const item of list || []) {
      const m = /^([a-z]*)(\d+)$/i.exec(String(item && item.id || ""));
      if (m && m[1].toLowerCase() === prefix.toLowerCase()) max = Math.max(max, Number(m[2]));
    }
    return prefix + (max + 1);
  }

  function buildCaptionsFieldset(scene) {
    if (!Array.isArray(scene.captions)) scene.captions = [];
    const len = sceneLength(scene);
    const sizes = (draft.look_tokens && Array.isArray(draft.look_tokens.caption_sizes) && draft.look_tokens.caption_sizes.length)
      ? draft.look_tokens.caption_sizes : ["standard"];
    const box = h("div", {});
    if (!scene.captions.length) box.append(h("p", { class: "empty-note", text: "No captions in this scene." }));
    scene.captions.forEach((c, idx) => {
      if (!c || typeof c !== "object") return;
      const card = h("div", { class: "item-card" },
        h("div", { class: "item-card-head" },
          h("strong", { text: "Caption " + (c.id || "#" + (idx + 1)) }),
          h("button", {
            type: "button", class: "btn small danger", text: "Remove",
            onclick: () => {
              scene.captions.splice(idx, 1);
              rerenderEditorStructural();
              previewChanged();
            },
          }),
        ),
        h("div", { class: "grid cols-3" },
          field("Text (local frames " + len + " max)", textArea(c.text, (v) => { c.text = v; markDirty(); previewChanged(); }, 2)),
          field("Start frame", numInput(c.start_frame, (v) => { c.start_frame = v; markDirty(); renderTimeline(); previewChanged(); }, { min: 0 })),
          field("End frame", numInput(c.end_frame, (v) => { c.end_frame = v; markDirty(); renderTimeline(); previewChanged(); }, { min: 0 })),
        ),
        h("div", { class: "grid cols-3" },
          field("Size", selectInput(c.size, sizes, (val) => { c.size = val; markDirty(); previewChanged(); })),
          h("div", { class: "field" }, h("span", { text: "Safe zone" }), checkInput(c.safe_zone, "Keep inside caption safe zone", (checked) => { c.safe_zone = checked; markDirty(); previewChanged(); })),
          h("div", { class: "field" }, h("span", { text: "Caption id" }), h("span", { class: "mono", text: String(c.id || "") })),
        ),
      );
      box.append(card);
    });
    const addBtn = h("button", {
      type: "button", class: "btn small", text: "+ Caption",
      onclick: () => {
        const prev = scene.captions[scene.captions.length - 1];
        let start = prev ? Math.min(Number(prev.end_frame) || 0, len - 1) : 0;
        if (start < 0) start = 0;
        let end = Math.min(start + 60, len);
        if (end <= start) { start = 0; end = len; }
        scene.captions.push({ id: nextItemId(scene.captions, "c"), text: "New caption", start_frame: start, end_frame: end, size: sizes[0] || "standard", safe_zone: true });
        rerenderEditorStructural();
        previewChanged();
      },
    });
    return h("fieldset", { class: "fieldset" }, h("legend", { text: "Captions" }), box, h("div", { class: "add-row" }, addBtn));
  }

  function buildLabelsFieldset(scene) {
    if (!Array.isArray(scene.labels)) scene.labels = [];
    const box = h("div", {});
    if (!scene.labels.length) box.append(h("p", { class: "empty-note", text: "No labels in this scene." }));
    scene.labels.forEach((l, idx) => {
      if (!l || typeof l !== "object") return;
      const card = h("div", { class: "item-card" },
        h("div", { class: "item-card-head" },
          h("strong", { text: "Label " + (l.id || "#" + (idx + 1)) }),
          h("button", {
            type: "button", class: "btn small danger", text: "Remove",
            onclick: () => {
              scene.labels.splice(idx, 1);
              rerenderEditorStructural();
              previewChanged();
            },
          }),
        ),
        h("div", { class: "grid cols-2" },
          field("Text", textInput(l.text, (v) => { l.text = v; markDirty(); previewChanged(); })),
          field("Id", h("span", { class: "mono", text: String(l.id || "") })),
        ),
        h("div", { class: "grid cols-4", style: { marginTop: "6px" } },
          field("x (0..1)", numInput(l.x, (v) => { l.x = v; markDirty(); previewChanged(); }, { step: 0.01, min: 0, max: 1 })),
          field("y (0..1)", numInput(l.y, (v) => { l.y = v; markDirty(); previewChanged(); }, { step: 0.01, min: 0, max: 1 })),
          field("Anchor", selectInput(l.anchor, ["left", "center", "right"], (val) => { l.anchor = val; markDirty(); previewChanged(); })),
          field("Side", selectInput(l.side, ["top", "bottom", "left", "right"], (val) => { l.side = val; markDirty(); previewChanged(); })),
        ),
        h("div", { class: "grid cols-4", style: { marginTop: "6px" } },
          h("div", { class: "field" }, h("span", { text: "Show" }), checkInput(l.show, "Visible", (checked) => { l.show = checked; markDirty(); previewChanged(); })),
          h("div", { class: "field" }, h("span", { text: "Leader" }), checkInput(l.leader, "Leader line", (checked) => { l.leader = checked; markDirty(); previewChanged(); })),
          field("Opacity", rangeInput(l.opacity, 0, 1, 0.01, (n) => { l.opacity = n; markDirty(); previewChanged(); })),
        ),
      );
      box.append(card);
    });
    const addBtn = h("button", {
      type: "button", class: "btn small", text: "+ Label",
      onclick: () => {
        scene.labels.push({ id: nextItemId(scene.labels, "l"), text: "New label", x: 0.5, y: 0.4, anchor: "center", side: "top", show: true, leader: true, opacity: 1 });
        rerenderEditorStructural();
        previewChanged();
      },
    });
    return h("fieldset", { class: "fieldset" }, h("legend", { text: "Labels" }), box, h("div", { class: "add-row" }, addBtn));
  }

  function buildRenderFieldset(scene) {
    const r = scene.render || (scene.render = { chunk_key: scene.slug || scene.id, dirty_note: "" });
    const note = textArea(r.dirty_note, (v) => { r.dirty_note = v; markDirty(); }, 2);
    return h("fieldset", { class: "fieldset" },
      h("legend", { text: "Render chunk" }),
      h("div", { class: "grid cols-2" },
        field("Dirty note (excluded from the chunk hash)", note),
        h("div", { class: "field" }, h("span", { text: "Chunk cache" }), h("div", { id: "chunk-cache-note", class: "mono" }, cacheStatus(scene).label)),
      ),
    );
  }

  /* --------------------------------------------------------------- preview */

  function previewChanged() {
    renderTimeline();
    updateFrameUi();
    drawOverlay();
    renderCacheList();
    renderHeader();
  }

  function renderMediaSelect() {
    const sel = $("media-select");
    sel.textContent = "";
    sel.append(h("option", { value: "", text: "Structured preview only (no media clip)" }));
    const media = server && Array.isArray(server.media) ? server.media : [];
    const groups = { video: "Video clips", audio: "Audio", image: "Stills" };
    for (const kind of ["video", "audio", "image"]) {
      const items = media.filter((m) => m.kind === kind);
      if (!items.length) continue;
      const og = h("optgroup", { label: groups[kind] });
      for (const m of items) {
        const label = m.path + "  (" + Math.max(1, Math.round(m.size / 1024)) + " KB)";
        og.append(h("option", { value: m.path, text: label }));
      }
      sel.append(og);
    }
    if (selectedMediaPath && !media.some((m) => m.path === selectedMediaPath)) selectedMediaPath = "";
    sel.value = selectedMediaPath;
  }

  function applySelectedMedia(resetTime) {
    const video = $("preview-video");
    const audio = $("preview-audio");
    const img = $("preview-image");
    const empty = $("stage-empty");
    const media = server && Array.isArray(server.media) ? server.media : [];
    const item = media.find((m) => m.path === selectedMediaPath) || null;
    video.pause();
    cancelAnimationFrame(rafId);
    video.hidden = true;
    audio.hidden = true;
    img.hidden = true;
    if (!item) {
      video.removeAttribute("src");
      audio.removeAttribute("src");
      img.removeAttribute("src");
      empty.hidden = false;
      empty.textContent = "Structured preview: no clip selected. Scrub the frame slider to inspect captions, labels and the safe zone.";
    } else if (item.kind === "video") {
      empty.hidden = true;
      video.hidden = false;
      video.src = item.url;
      video.load();
      if (resetTime) {
        const scene = currentScene();
        const fps = Number(draft && draft.fps) || 30;
        const startAt = $("global-mode").checked && scene ? (Number(scene.start_frame) || 0) / fps : 0;
        video.addEventListener("loadedmetadata", function once() {
          video.removeEventListener("loadedmetadata", once);
          try { video.currentTime = Math.min(startAt, Math.max(0, (video.duration || 0) - 0.01)); } catch (e) { /* ignore */ }
        });
      }
    } else if (item.kind === "audio") {
      empty.hidden = false;
      empty.textContent = "Audio preview: " + item.path;
      audio.hidden = false;
      audio.src = item.url;
      audio.load();
    } else {
      empty.hidden = true;
      img.hidden = false;
      img.src = item.url;
    }
    drawOverlay();
  }

  function syncFromVideo() {
    const video = $("preview-video");
    const scene = currentScene();
    if (!scene || !draft || video.hidden) return;
    const fps = Number(draft.fps) || 30;
    const t = video.currentTime || 0;
    const globalFrame = Math.round(t * fps);
    localFrame = $("global-mode").checked ? globalFrame - (Number(scene.start_frame) || 0) : globalFrame;
    updateFrameUi();
    drawOverlay();
  }

  function videoTick() {
    const video = $("preview-video");
    if (!video.hidden && !video.paused && !video.ended) {
      syncFromVideo();
      rafId = requestAnimationFrame(videoTick);
    }
  }

  function renderTimeline() {
    const box = $("clip-timeline");
    box.textContent = "";
    const scene = currentScene();
    if (!scene) return;
    const len = sceneLength(scene);
    const track = h("div", { class: "timeline-track" });
    const caps = Array.isArray(scene.captions) ? scene.captions : [];
    for (const c of caps) {
      if (!c || typeof c !== "object") continue;
      const a = Math.max(0, Math.min(len, Number(c.start_frame) || 0));
      const b = Math.max(0, Math.min(len, Number(c.end_frame) || 0));
      if (b <= a) continue;
      const bar = h("div", { class: "timeline-cap", title: (c.id || "") + ": " + (c.text || "") });
      bar.style.left = (a / len * 100) + "%";
      bar.style.width = Math.max(0.6, (b - a) / len * 100) + "%";
      track.append(bar);
    }
    const labels = Array.isArray(scene.labels) ? scene.labels : [];
    labels.forEach((l, i) => {
      if (!l || typeof l !== "object") return;
      const tick = h("div", { class: "timeline-label", title: "label " + (l.id || i) + " at x=" + l.x + ", y=" + l.y });
      tick.style.left = Math.max(0, Math.min(100, (Number(l.y) || 0) * 100)) + "%";
      track.append(tick);
    });
    const cursor = h("div", { class: "timeline-cursor", id: "timeline-cursor" });
    track.append(cursor);
    box.append(track, h("div", { class: "timeline-legend" },
      h("span", { text: "Scene " + scene.id + " · local 0.." + len + " frames (" + (len / (Number(draft.fps) || 30)).toFixed(1) + " s)" }),
      h("span", { text: caps.length + " caption(s) · " + labels.length + " label(s)" }),
    ));
  }

  function updateFrameUi() {
    const scene = currentScene();
    const slider = $("frame-slider");
    const label = $("frame-label");
    const cursor = $("timeline-cursor");
    if (!scene) { label.textContent = "no scene"; return; }
    const len = sceneLength(scene);
    slider.min = "0";
    slider.max = String(Math.max(0, len - 1));
    const clamped = Math.max(0, Math.min(len - 1, Number.isFinite(localFrame) ? localFrame : 0));
    slider.value = String(clamped);
    const global = (Number(scene.start_frame) || 0) + Math.round(localFrame);
    const inScene = localFrame >= 0 && localFrame < len;
    label.textContent = "local " + clampLabel(localFrame, len) + " · global " + global + (inScene ? "" : " (outside scene)");
    if (cursor) cursor.style.left = Math.max(0, Math.min(100, (clamped / len) * 100)) + "%";
  }

  function clampLabel(v, len) {
    if (!Number.isFinite(v)) return "0";
    if (v < 0) return v + "/" + len;
    if (v >= len) return v + "/" + len;
    return Math.round(v) + "/" + len;
  }

  function drawOverlay() {
    const canvas = $("overlay-canvas");
    const stage = $("stage");
    const rect = stage.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;
    const cw = Math.max(1, Math.round(rect.width * dpr));
    const ch = Math.max(1, Math.round(rect.height * dpr));
    if (canvas.width !== cw || canvas.height !== ch) { canvas.width = cw; canvas.height = ch; }
    const g = canvas.getContext("2d");
    if (!g) return;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    const w = rect.width || 300;
    const hgt = rect.height || 533;
    g.clearRect(0, 0, w, hgt);
    if (!draft) return;
    const scene = currentScene();
    if (!scene) return;
    const len = sceneLength(scene);
    const frame = Number.isFinite(localFrame) ? localFrame : 0;
    const scale = w / 300;

    // safe zone
    const sz = draft.look_tokens && draft.look_tokens.caption_safe_zone;
    if (sz && [sz.x, sz.y, sz.w, sz.h].every((n) => typeof n === "number" && isFinite(n))) {
      const x = sz.x * w, y = sz.y * hgt, sw = sz.w * w, sh = sz.h * hgt;
      g.save();
      g.strokeStyle = "rgba(240, 217, 189, 0.55)";
      g.lineWidth = 1;
      g.setLineDash([4, 3]);
      g.strokeRect(x + 0.5, y + 0.5, sw - 1, sh - 1);
      g.setLineDash([]);
      g.fillStyle = "rgba(240, 217, 189, 0.75)";
      g.font = Math.max(8, 9 * scale) + "px ui-monospace, Consolas, monospace";
      g.fillText("caption safe zone", x + 3, y - 3);
      g.restore();
    }

    // captions
    const vis = scene.visibility || {};
    if (vis.captions) {
      const sz2 = sz && [sz.x, sz.y, sz.w, sz.h].every((n) => typeof n === "number" && isFinite(n))
        ? sz : { x: 0.08, y: 0.74, w: 0.84, h: 0.14 };
      const caps = (Array.isArray(scene.captions) ? scene.captions : []).filter((c) =>
        c && typeof c === "object" && frame >= Number(c.start_frame) && frame < Number(c.end_frame));
      let slot = 0;
      for (const c of caps) {
        const sizeKey = String(c.size || "standard");
        const base = sizeKey === "small" ? 11 : sizeKey === "large" ? 17 : 14;
        const fontPx = Math.max(9, base * scale);
        const boxX = sz2.x * w;
        const boxW = sz2.w * w;
        const maxH = sz2.h * hgt;
        const pad = 7 * scale;
        g.save();
        g.font = "600 " + fontPx + "px 'Segoe UI', system-ui, sans-serif";
        const words = String(c.text || "").split(/\s+/).filter(Boolean);
        const lines = [];
        let line = "";
        for (const word of words) {
          const test = line ? line + " " + word : word;
          if (g.measureText(test).width > Math.max(20, boxW - pad * 2) && line) {
            lines.push(line);
            line = word;
          } else line = test;
        }
        if (line) lines.push(line);
        if (!lines.length) lines.push("");
        const lineH = fontPx * 1.25;
        const boxH = Math.min(maxH, lines.length * lineH + pad * 1.4);
        const totalH = boxH * caps.length + (caps.length - 1) * 4;
        const startY = Math.max(sz2.y * hgt, sz2.y * hgt + (maxH - totalH) / 2);
        const by = startY + slot * (boxH + 4);
        slot++;
        g.fillStyle = "rgba(22, 19, 14, 0.78)";
        roundRect(g, boxX, by, boxW, boxH, 5 * scale);
        g.fill();
        if (c.safe_zone === false) {
          g.strokeStyle = "#e0a25a";
          g.lineWidth = 1.5;
          g.stroke();
        }
        g.fillStyle = "#fff8ea";
        g.textAlign = "center";
        g.textBaseline = "middle";
        const textTop = by + boxH / 2 - ((lines.length - 1) * lineH) / 2;
        lines.forEach((ln, i) => g.fillText(ln, boxX + boxW / 2, textTop + i * lineH, boxW - pad * 2));
        g.restore();
      }
    }

    // labels
    if (vis.labels) {
      const labels = Array.isArray(scene.labels) ? scene.labels.filter((l) => l && l.show) : [];
      for (const l of labels) {
        if (typeof l.x !== "number" || typeof l.y !== "number") continue;
        const px = l.x * w, py = l.y * hgt;
        const opacity = typeof l.opacity === "number" ? Math.max(0, Math.min(1, l.opacity)) : 1;
        const fontPx = Math.max(9, 11 * scale);
        g.save();
        g.globalAlpha = opacity;
        g.font = "700 " + fontPx + "px 'Segoe UI', system-ui, sans-serif";
        const text = String(l.text || "").trim() || "(label)";
        const tw = g.measureText(text).width;
        const padX = 5 * scale, padY = 3 * scale;
        const bw = tw + padX * 2, bh = fontPx * 1.35 + padY * 2;
        let bx, by;
        const gap = 12 * scale;
        if (l.side === "top") { bx = px - bw / 2; by = py - gap - bh; }
        else if (l.side === "bottom") { bx = px - bw / 2; by = py + gap; }
        else if (l.side === "left") { bx = px - gap - bw; by = py - bh / 2; }
        else { bx = px + gap; by = py - bh / 2; }
        bx = Math.max(3, Math.min(w - bw - 3, bx));
        by = Math.max(3, Math.min(hgt - bh - 3, by));
        // anchor dot + leader
        g.fillStyle = "#e09a4a";
        g.beginPath();
        g.arc(px, py, Math.max(2, 2.6 * scale), 0, Math.PI * 2);
        g.fill();
        if (l.leader !== false) {
          const cx = Math.max(bx, Math.min(bx + bw, px));
          const cy = Math.max(by, Math.min(by + bh, py));
          g.strokeStyle = "rgba(240, 217, 189, 0.9)";
          g.lineWidth = 1;
          g.beginPath();
          g.moveTo(px, py);
          g.lineTo(cx, cy);
          g.stroke();
        }
        g.fillStyle = "rgba(250, 246, 234, 0.94)";
        roundRect(g, bx, by, bw, bh, 4 * scale);
        g.fill();
        g.strokeStyle = "#b45f1d";
        g.lineWidth = 1;
        g.stroke();
        g.fillStyle = "#1d1b16";
        g.textAlign = "left";
        g.textBaseline = "middle";
        g.fillText(text, bx + padX, by + bh / 2, bw - padX * 2);
        g.restore();
      }
    }

    // frame stamp
    g.save();
    g.fillStyle = "rgba(243, 237, 220, 0.78)";
    g.font = Math.max(8, 9.5 * scale) + "px ui-monospace, Consolas, monospace";
    g.textAlign = "left";
    g.textBaseline = "top";
    g.fillText("scene " + scene.id + " · local " + (Number.isFinite(frame) ? Math.round(frame) : 0) + "/" + len, 5 * scale, 5 * scale);
    g.restore();
  }

  function roundRect(g, x, y, w, hgt, r) {
    const rr = Math.min(r, w / 2, hgt / 2);
    g.beginPath();
    g.moveTo(x + rr, y);
    g.arcTo(x + w, y, x + w, y + hgt, rr);
    g.arcTo(x + w, y + hgt, x, y + hgt, rr);
    g.arcTo(x, y + hgt, x, y, rr);
    g.arcTo(x, y, x + w, y, rr);
    g.closePath();
  }

  /* ------------------------------------------------------------- panels */

  function renderValidationPanel() {
    const box = $("validation-panel");
    box.textContent = "";
    if (!draft) {
      box.append(h("div", { class: "v-row error" }, h("span", { class: "tag", text: "ERR" }), h("span", { text: "No scene config loaded." })));
      return;
    }
    const errors = validation.errors || [];
    const warnings = validation.warnings || [];
    if (!errors.length && !warnings.length && validation.valid) {
      box.append(h("div", { class: "v-row ok" }, h("span", { class: "tag", text: "OK" }), h("span", { text: "Config valid · no warnings." })));
    }
    for (const e of errors) {
      box.append(h("div", { class: "v-row error" }, h("span", { class: "tag", text: "ERR" }), h("span", { text: String(e) })));
    }
    for (const w of warnings) {
      box.append(h("div", { class: "v-row warn" }, h("span", { class: "tag", text: "WARN" }), h("span", { text: String(w) })));
    }
    if (validation.changed_scenes && validation.changed_scenes.length) {
      const txt = validation.changed_scenes.map((c) => c.scene_id + ": " + (c.changes || []).join(", ")).join(" | ");
      box.append(h("div", { class: "v-row info" }, h("span", { class: "tag", text: "DIFF" }), h("span", { text: "Changed vs saved config — " + txt })));
    }
    if (validating) box.append(h("div", { class: "v-row info" }, h("span", { text: "Validating…" })));
  }

  function renderCacheList() {
    const box = $("cache-list");
    if (!box) return;
    box.textContent = "";
    const scenes = draft && Array.isArray(draft.scenes) ? draft.scenes : [];
    if (!scenes.length) return;
    for (const scene of scenes) {
      if (!scene) continue;
      const cs = cacheStatus(scene);
      const hash = validation && validation.hashes ? validation.hashes[scene.id] : null;
      const pill = h("span", { class: "pill " + cs.cls, text: scene.render.chunk_key + ": " + cs.label + (hash ? " · " + hash.slice(0, 8) : "") });
      box.append(pill);
    }
    const note = $("chunk-cache-note");
    const scene = currentScene();
    if (note && scene) note.textContent = cacheStatus(scene).label + (validation && validation.hashes && validation.hashes[scene.id] ? " · hash " + validation.hashes[scene.id].slice(0, 12) : "");
  }

  function renderQaPanel() {
    const box = $("qa-panel");
    const pill = $("qa-overall");
    box.textContent = "";
    const qa = server && server.qa ? server.qa : null;
    if (!qa) {
      pill.textContent = "not run";
      pill.className = "pill";
      box.append(h("p", { class: "empty-note", text: "No QA refresh yet. Click Refresh QA to run scripts/validate_film.py --project (plus in-process scene-config checks)." }));
      return;
    }
    pill.textContent = qa.overall || "?";
    pill.className = "pill " + (qa.overall === "PASS" ? "ok" : qa.overall === "WARN" ? "warn" : "fail");
    const counts = qa.counts || { PASS: 0, WARN: 0, FAIL: 0 };
    box.append(h("div", { class: "qa-grid" },
      h("div", { class: "qa-count" }, h("strong", { text: String(counts.PASS || 0) }), h("span", { text: "PASS" })),
      h("div", { class: "qa-count" }, h("strong", { text: String(counts.WARN || 0) }), h("span", { text: "WARN" })),
      h("div", { class: "qa-count" }, h("strong", { text: String(counts.FAIL || 0) }), h("span", { text: "FAIL" })),
    ));
    const meta = "Ran " + String(qa.ran_at || "?") + " · " + (qa.command_source || "") +
      (qa.skipped ? " · skipped: " + qa.skipped : "") + (qa.duration_ms != null ? " · " + qa.duration_ms + " ms" : "");
    box.append(h("div", { class: "qa-meta", text: meta }));
    if (qa.config_warnings && qa.config_warnings.length) {
      box.append(h("div", { class: "qa-meta", text: "Config warnings: " + qa.config_warnings.join(" | ") }));
    }
    if (qa.config_errors && qa.config_errors.length) {
      box.append(h("div", { class: "qa-meta", text: "Config errors: " + qa.config_errors.join(" | ") }));
    }
    const checks = Array.isArray(qa.checks) ? qa.checks : [];
    const nonPass = checks.filter((c) => c.level !== "PASS");
    const shown = (nonPass.length ? nonPass : checks).slice(0, 80);
    if (shown.length) {
      const list = h("div", { class: "check-list" });
      for (const c of shown) {
        const cls = c.level === "FAIL" ? "error" : c.level === "WARN" ? "warn" : "ok";
        list.append(h("div", { class: "v-row " + cls },
          h("span", { class: "tag", text: String(c.level || "") }),
          h("span", { text: String(c.check || "") + ": " + String(c.detail || "") }),
        ));
      }
      box.append(list);
    }
    if (qa.stderr && qa.stderr.trim()) {
      box.append(h("div", { class: "qa-meta", text: "stderr: " + qa.stderr.trim().slice(0, 400) }));
    }
  }

  function renderVersions() {
    const box = $("versions-panel");
    box.textContent = "";
    const versions = server && Array.isArray(server.versions) ? server.versions : [];
    if (!versions.length) {
      box.append(h("p", { class: "empty-note", text: "No saved versions yet. Save versions to snapshot review/versions/vNNNN.json for revert." }));
      return;
    }
    for (const v of versions) {
      box.append(h("div", { class: "version-row" },
        h("div", { class: "v-info" },
          h("strong", { text: v.version }),
          h("span", { class: "v-sub", text: String(v.saved_at || "").replace("T", " ").slice(0, 19) + " · " + (v.scenes ?? "?") + " scene(s) · " + String(v.hash || "").slice(0, 8) }),
        ),
        h("button", {
          type: "button", class: "btn small",
          text: "Revert",
          onclick: () => revertVersion(v.version),
        }),
      ));
    }
  }

  function renderAudit() {
    const box = $("audit-panel");
    box.textContent = "";
    const entries = server && Array.isArray(server.audit) ? server.audit : [];
    if (!entries.length) {
      box.append(h("p", { class: "empty-note", text: "No actions logged yet." }));
      return;
    }
    for (const e of entries.slice(0, 25)) {
      let detail = "";
      if (e.action === "save") detail = "→ " + e.version + " · changed: " + ((e.changed_scenes || []).map((c) => c.scene_id).join(", ") || "none") + " · warnings: " + ((e.warnings || []).length) + (e.note ? " · note: " + e.note : "");
      else if (e.action === "revert") detail = "→ " + e.to_version;
      else if (e.action === "render") detail = "rendered " + (e.rendered || 0) + ", cached " + (e.cached || 0) + ", errors " + ((e.errors || []).length) + (e.renderer_configured ? "" : " (no renderer command)");
      else if (e.action === "qa_refresh") detail = String(e.overall || "") + " " + (e.counts ? JSON.stringify(e.counts) : "") + (e.skipped ? " · skipped: " + e.skipped : "");
      else detail = JSON.stringify(e);
      box.append(h("div", { class: "audit-entry" },
        h("div", { class: "a-head" }, h("span", { class: "a-action", text: e.action || "?" }), h("span", { text: String(e.ts || "").replace("T", " ").slice(0, 19) + "Z" })),
        h("div", { text: detail }),
      ));
    }
  }

  /* ------------------------------------------------------------- actions */

  async function handleValidateClick() {
    if (busy || !draft) return;
    setBusy(true);
    await runValidate(true);
    setBusy(false);
    renderHeader();
  }

  async function handleSave() {
    if (busy || !draft) return;
    setBusy(true);
    try {
      const note = $("save-note").value.trim();
      const { status, data } = await api("/api/save", { method: "POST", body: { config: draft, note } });
      if (status === 422 || !data.ok) {
        const errs = data.errors || [data.error || "save failed"];
        validation = { valid: false, errors: errs, warnings: data.warnings || [], changed_scenes: [], hashes: validation.hashes || {} };
        renderValidationPanel();
        toast("Save refused: " + errs.slice(0, 2).join(" | "), true);
        return;
      }
      $("save-note").value = "";
      await loadState(false);
      await runValidate(false);
      const w = (data.warnings || []).length;
      toast("Saved " + data.version + " (" + String(data.hash).slice(0, 8) + ")" + (w ? " — " + w + " advisory warning(s) recorded in the audit log." : "."));
    } catch (e) {
      toast("Save failed: " + (e && e.message ? e.message : e), true);
    } finally {
      setBusy(false);
      renderHeader();
    }
  }

  async function handleRender() {
    if (busy || !draft) return;
    if (dirty) { toast("Save a version before rendering changed chunks.", true); return; }
    setBusy(true);
    try {
      const { data } = await api("/api/render", { method: "POST", body: {} });
      if (!data || data.ok === false && data.error) {
        toast(String(data && data.error || "Render failed"), true);
        return;
      }
      if (!data.renderer_configured) {
        toast("No renderer configured — hash cache shows " + data.pending + " pending scene chunk(s). Pass --render-cmd or add review/render-config.json render_command.", true);
      } else if (!data.ok) {
        toast("Render finished with errors: " + (data.errors || []).slice(0, 2).join(" | "), true);
      } else {
        toast("Render complete: " + data.rendered + " rendered, " + data.cached + " cache hit(s).");
      }
      await loadState(false);
      await runValidate(false);
    } catch (e) {
      toast("Render failed: " + (e && e.message ? e.message : e), true);
    } finally {
      setBusy(false);
      renderHeader();
    }
  }

  async function handleQaRefresh() {
    if (busy) return;
    setBusy(true);
    try {
      const { data } = await api("/api/qa/refresh", { method: "POST", body: {} });
      if (!data || !data.ok) { toast("QA refresh failed: " + (data && data.error ? data.error : "unknown"), true); return; }
      const r = data.report;
      toast("QA refresh: " + r.overall + " (" + (r.counts.PASS || 0) + " PASS / " + (r.counts.WARN || 0) + " WARN / " + (r.counts.FAIL || 0) + " FAIL)");
      await loadState(false);
      await runValidate(false);
    } catch (e) {
      toast("QA refresh failed: " + (e && e.message ? e.message : e), true);
    } finally {
      setBusy(false);
      renderHeader();
    }
  }

  async function revertVersion(version) {
    if (busy) return;
    if (!window.confirm("Revert review/scene-config.json to " + version + "? The current config is replaced; saved snapshots stay available.")) return;
    setBusy(true);
    try {
      const { status, data } = await api("/api/revert", { method: "POST", body: { version } });
      if (!data || !data.ok) {
        toast("Revert failed: " + ((data && (data.errors || [data.error])) || ["unknown"]).join(" | "), true);
        return;
      }
      await loadState(false);
      await runValidate(false);
      toast("Reverted to " + version + " (" + String(data.hash).slice(0, 8) + ").");
    } catch (e) {
      toast("Revert failed: " + (e && e.message ? e.message : e), true);
    } finally {
      setBusy(false);
      renderHeader();
    }
  }

  function addScene() {
    if (!draft || !Array.isArray(draft.scenes)) return;
    const scenes = draft.scenes;
    const fps = Number(draft.fps) || 30;
    let maxNum = 0;
    for (const s of scenes) {
      const m = /^(\d+)$/.exec(String(s && s.id || ""));
      if (m) maxNum = Math.max(maxNum, Number(m[1]));
      const ms = /(\d+)$/.exec(String(s && s.slug || ""));
      if (ms) maxNum = Math.max(maxNum, Number(ms[1]));
    }
    const num = maxNum + 1;
    const id = String(num).padStart(2, "0");
    const lastEnd = scenes.reduce((acc, s) => Math.max(acc, Number(s && s.end_frame) || 0), 0);
    const len = Math.max(1, Math.round(fps * 8));
    const tokens = draft.look_tokens && Array.isArray(draft.look_tokens.grade) && draft.look_tokens.grade.length ? draft.look_tokens.grade : ["neutral"];
    const sizes = draft.look_tokens && Array.isArray(draft.look_tokens.caption_sizes) && draft.look_tokens.caption_sizes.length ? draft.look_tokens.caption_sizes : ["standard"];
    const newScene = {
      id,
      slug: "scene-" + id,
      title: "Scene " + id + " — new review block",
      start_frame: lastEnd,
      end_frame: lastEnd + len,
      handle_frames: 0,
      trim: { in: 0, out: 0 },
      visibility: { captions: true, labels: true, arrows: true, wink: false },
      captions: [{ id: "c1", text: "New caption", start_frame: 0, end_frame: Math.min(Math.round(fps * 2), len), size: sizes[0], safe_zone: true }],
      labels: [],
      look: { token: tokens[0], opacity: 1, grain: 0.03, vignette: 0.2 },
      music: { candidate: "A", cue: "bed", source_in_sec: 0, source_out_sec: 10, crossfade_sec: 0.8, stems: { music_db: 0, ambience_db: -6, foley_db: -4, voice_db: 0 }, master_target_lufs: -14 },
      render: { chunk_key: "scene-" + id, dirty_note: "" },
    };
    scenes.push(newScene);
    selectedSceneId = id;
    localFrame = 0;
    rerenderEditorStructural();
    previewChanged();
  }

  /* ----------------------------------------------------------------- init */

  function bind() {
    $("btn-validate").addEventListener("click", handleValidateClick);
    $("btn-save").addEventListener("click", handleSave);
    $("btn-render").addEventListener("click", handleRender);
    $("btn-qa").addEventListener("click", handleQaRefresh);
    $("btn-add-scene").addEventListener("click", () => { if (draft) addScene(); });

    $("media-select").addEventListener("change", (ev) => {
      selectedMediaPath = ev.target.value;
      applySelectedMedia(true);
    });
    $("global-mode").addEventListener("change", () => { syncFromVideo(); });

    $("frame-slider").addEventListener("input", (ev) => {
      const scene = currentScene();
      if (!scene) return;
      const v = Number(ev.target.value);
      localFrame = v;
      const video = $("preview-video");
      if (!video.hidden && draft) {
        const fps = Number(draft.fps) || 30;
        const t = ($("global-mode").checked ? (Number(scene.start_frame) || 0) + v : v) / fps;
        try { video.currentTime = t; } catch (e) { /* ignore */ }
      }
      updateFrameUi();
      drawOverlay();
    });

    const video = $("preview-video");
    for (const evt of ["timeupdate", "seeked", "loadedmetadata"]) video.addEventListener(evt, syncFromVideo);
    video.addEventListener("play", () => { cancelAnimationFrame(rafId); rafId = requestAnimationFrame(videoTick); });
    video.addEventListener("pause", () => cancelAnimationFrame(rafId));
    video.addEventListener("ended", () => cancelAnimationFrame(rafId));

    window.addEventListener("resize", () => { drawOverlay(); });
    window.addEventListener("beforeunload", (ev) => {
      if (dirty) { ev.preventDefault(); ev.returnValue = ""; }
    });
    window.addEventListener("keydown", (ev) => {
      if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === "s") { ev.preventDefault(); handleSave(); }
    });
  }

  async function init() {
    bind();
    try {
      await loadState(false);
      if (draft) await runValidate(false);
    } catch (e) {
      toast("Could not connect to Review-UI server: " + (e && e.message ? e.message : e), true);
    }
  }

  init();
})();
