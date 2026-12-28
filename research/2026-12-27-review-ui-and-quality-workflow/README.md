# Review UI, edit controls and video-quality workflow — research & recommendation

**Date:** 27 Dec 2026  
**Trigger:** Owner asked whether a front-end UI should replace chat-only review/editing (checking the film, scenes and music choices in a UI, editing small chunks and exporting), whether it should be built at all, and what better alternatives exist for maintaining high-quality, repeatable videos.  
**Scope:** New-standard Contact Sheet films (45-55 s, human narrator, licensed/recorded sound, hand-coded Three.js inside Remotion) and the Filmcraft pipeline.  
**Status:** research complete; **Review-UI Phase 1** delivered locally at `review-ui/` (`docs/22-review-ui-phase1.md`, `review-ui/server.cjs`, `review-ui/public/`, `review-ui/smoke-test.cjs`). Full timeline/NLE editing remains out of scope.

---

## 0. Executive summary

1. **Do not build a full browser NLE (Premiere/CapCut clone) now.** It is a large product, duplicates mature tools, and would not solve our real bottleneck: controlling code-driven Three.js visuals, caption/label systems and claim-safe timing.
2. **Remotion Studio does not fit this workflow.** New-standard films are hand-coded Three.js inside Remotion compositions with a structured `review/scene-config.json`; neither tool edits our scene config, captions/labels, approval log or music choice. Buying Remotion Editor Starter ($600) or migrating to a generic editor would add cost and complexity for edits we do not need.
3. **Build a targeted local Review-UI with structured controls.** Phase 1 is delivered: a local-only browser panel that edits structured config fields, previews overlays, saves versioned snapshots, renders only changed chunks through a hash cache, refreshes QA, and keeps an audit log.
4. **Maintain quality with a structured pipeline, not a monolithic editor:** claim ledger, locked global kit, scene-by-scene owner gates (`APPROVED_LOCKED`), music-selection pack with recorded owner choice, deterministic chunked renders, automated QA (caption/label bounds, loudness/peak, loop seam, faststart, preflight), licence ledgers and human watch/listen gates.
5. **Longer term:** stay on the local structured-panel route. Revisit Remotion/R3F native tools or an open-source timeline editor only if full timeline editing of pre-rendered layers becomes a top priority, after a small proof-of-concept.

---

## 1. What exists in this repo today

| Component | Current capability | Fit for new films |
|---|---|---|
| `review-ui/server.cjs` + `review-ui/public/` | Local-only Node server (`127.0.0.1`) with structured scene editor, preview, validation, claim/gate warnings, save versions, changed-chunk render cache, QA refresh, revert and JSONL audit log. No external dependencies, no outbound network. | **Current Phase 1 deliverable.** |
| `review/scene-config.json` | Structured per-film scene config (scenes, captions, labels, look tokens, music/stems, render chunk keys); scaffolded by `scripts/new_film.py` from `templates/review-ui/scene-config.template.json`. | Source of truth for Review-UI edits. |
| `review/review-log.csv`, `review/status.md` | Owner scene gate (`APPROVED_LOCKED`, `CHANGES_REQUESTED`, `REOPENED`) and review notes. | Review-UI never marks approval; gates stay here. |
| `scripts/validate_film.py` | Project preflight plus `review/scene-config.json` validation. | Exposed through Review-UI QA refresh. |
| `scripts/craft_review.py`, `scripts/sound_craft.py`, `scripts/audio_master.py`, `scripts/finish.py` | Craft review metrics/packet, blind matched A/B, sound-craft checks, mandatory audio master gate, finishing preset. | Referenced by gates and docs; Review-UI shows advisory warnings. |
| `scripts/new_film.py`, `templates/new-film/`, `templates/scene-review/`, `templates/music-review/`, `templates/threejs/` | Clean scaffold, ledgers, checklists, craft modules. | Current new-film pipeline. |

Key local implication: **any editor that cannot re-render or alter our scene code/config cannot change labels, captions, arrows, the wink or load visualization.** Video-only timeline editors can cut/arrange pre-rendered clips but not edit the things we iterate on.

---

## 2. Alternatives researched (27 Dec 2026)

> All third-party facts were checked on vendor/docs pages on 27 Dec 2026; verify current prices/licences before purchase/adoption. Vendor comparison claims (e.g. Clipkit/RVE) are marked as vendor claims, not independent benchmarks.

| Option | What it gives | Licence / cost | Fit & limits for Contact Sheet films | Verdict |
|---|---|---|---|---|
| **A. Remotion Studio** (free/remotion licence) | Visual editing of default props/Zod schema; sequence/keyframe/canvas/easing editing written back to code; preview/timeline; render button. Docs: `remotion.dev/docs/visual-editing`, `/docs/studio/interactivity`. | Included with Remotion; Remotion licence free for individuals/small teams (per Remotion licence FAQ; check company size). | Requires scenes as registered Remotion compositions/interactive components. Not a full multi-track NLE; cannot edit our structured `scene-config.json`, claim warnings or gates. | **Not used as the primary editor.** |
| **B. Remotion Editor Starter** | Full in-browser editor kit built on Remotion: tracks, drop assets, trim/split/rolling edits, waveforms, volume/fades, inspector for text/captions/media, undo/redo, save/load, client-side render/codec selector. Docs: `/docs/editor-starter/features`. | **$600 one-time** per store/buy page (included in Enterprise at $500/month+); plus Remotion software licence compliance. Paid template. | Most complete ready-made timeline UI for Remotion media/text/captions, but still not our structured scene controls; paid; adds vendor/template dependency. | **Not now.** Revisit only if a full timeline editor becomes essential. |
| **C. `@remotion/player` + custom React controls** | Embeddable Player in any React app; custom control bar; drag-and-drop overlay; player ref API. | Free/licensed with Remotion; no NLE UI out of the box. | Good preview surface if we later need frame-accurate custom controls; not required for Phase 1 (native `<video>` with Range server is enough). | **Useful later; not required.** |
| **D. Clipkit (`@clipkit/editor`, Apache-2.0 UI)** | Open-source React timeline editor: tracks, clips, keyframes, text, shapes, media/captions, GPU preview, WebCodecs MP4 export on user machine; JSON “Clipkit Protocol” (Apache-2.0); local IndexedDB asset store. Vendor claims ~222 fps export on M4 and deterministic GPU compositor. | Editor/UI/protocol/CLI Apache-2.0. **Runtime/renderer engine is BSL 1.1** (source-available; free dev/test/non-commercial; production free up to 250 output-min/month; converts to Apache-2.0 after 4 years per page). | Real open-source timeline UI with JSON protocol, closest to “agent drafts, human polishes” for media/text/capture layers, but cannot edit Three.js scene internals or our structured config; runtime licence/free-tier condition; new stack/schema. | **Not adopted now.** Possible PoC only if timeline editing of pre-rendered layers becomes necessary. |
| **E. Twick** (React video editor library/SDK, canvas + WebCodecs) | Open-source React editor library/sdk: timeline, canvas, captions, MP4 export via WebCodecs in Chrome/Edge. | **Sustainable Use License 1.0** (source-available; commercial terms on request per vendor comparison). | Media/text layers only; licence restrictions; browser export Chrome/Edge only. | **Not chosen.** |
| **F. OpenVideo / React Video Editor / IMG.LY CE.SDK / Shotstack Studio** | Various React video-editor SDKs/templates. Vendor comparison 8 Dec 2026: OpenVideo free ≤3 employees (custom licence); RVE SDK from $149/yr, Pro $149 one-time; IMG.LY quote; Shotstack paid cloud renders from 20¢/min. | Mixed commercial/paid/vendor licences; not free/open generally. | Paid/cloud APIs conflict with the no-paid-API rule; proprietary licences; still cannot edit scene internals. | **Reject for now.** |
| **G. Desktop NLEs — DaVinci Resolve (free), Shotcut/Kdenlive (open source)** | Full manual cutting, colour, titles, audio mixing, export NLEs. | Free/open depending on app. | Best for manual editorial work on footage; poor fit for programmatic Three.js control, claim-safe repeatability and exact re-renders; round-trip breaks versioned automation. | **Optional downstream only.** |
| **H. Custom local Review-UI + structured scene controls (our build)** | Local HTML/JS panel: structured JSON edits, preview, validation, claim/gate warnings, versions/revert, changed-chunk render cache, QA refresh, audit log. | Our code (no licence/cost), Node built-ins only, no paid APIs. | Exact fit for our pipeline and owner workflow; lower complexity than a general NLE; keeps claim/QA/licence gates; leaves Three.js quality untouched. | **Recommended and implemented (Phase 1).** |

### 2.1 Why not Remotion Studio?

- New-standard films keep picture code in the project and editable values in `review/scene-config.json`; Studio edits component props, not that config, and knows nothing about our claim ledger, review log or music owner-choice gate.
- Filmcraft's source of truth per layer is explicit: script/claim ledger, `review/scene-config.json`, music candidate ledger, owner decisions, QA report. A tailored panel reads and writes those directly.

### 2.2 Why not buy/build a full browser NLE?

- Full multi-track editing (drag-drop, trim, transitions, waveforms, keyframes) is a multi-month product; Clipkit/Remotion Editor Starter already cover that ground.
- The edits the owner actually wants on Contact Sheet films — caption wording/timing, label copy/placement, arrows/visibility, music cue/section, stem levels, scene trim, wink/loop timing — are **structured, finite controls**, not arbitrary footage editing. A dedicated panel can do them with less risk and faster re-renders.
- Full NLEs do not understand our claim ledger, 360px readability rules, noise-floor checks, preflight or scene-approval gates; integrating those in a custom panel is easier.

---

## 3. Delivered: Review-UI Phase 1

Canonical doc: `docs/22-review-ui-phase1.md`.

- **Location:** `review-ui/` (server, static UI, smoke test). No npm installs, no Playwright requirement, no external requests.
- **Run:** `node review-ui/server.cjs --project <project> --port 5180` → `http://127.0.0.1:5180/`.
- **Structured edits:** global format/look tokens, scene ranges/trim/visibility, look tokens and sliders, music candidate/cue/stem gains, caption chunks (local frames), labels (position/side/leader/opacity), render chunk key and dirty note.
- **Preview:** structured canvas overlay of captions, labels, leader lines, safe zone and frame stamp, optionally synced to a selected project video/audio/still served over HTTP Range.
- **Validation and warnings:** schema and range errors block save; claim-sensitive text changes, safe-zone/overlap issues, look-token changes on approved scenes, music candidate changes, wink changes and global format changes produce explicit non-blocking warnings.
- **Save/versions/revert:** valid saves write `review/versions/vNNNN.json` and atomically update `review/scene-config.json`.
- **Changed-chunk render and cache:** chunk hash = SHA-256 of scene JSON (minus `render.dirty_note`) plus fps/width/height/look tokens; manifest at `review/render-cache/manifest.json`; unchanged hashes (including after revert) are cache hits. Renderer command is supplied via `--render-cmd` or `review/render-config.json`; no configured renderer honestly reports pending chunks with no fake outputs.
- **QA refresh:** runs in-process config validation plus `scripts/validate_film.py --project` (or configured `qa_command`) and saves `review/qa/latest.json`.
- **Audit:** append-only JSONL at `review/audit-log.jsonl` for `save`, `revert`, `render`, `qa_refresh`.
- **Hard boundary:** no raw Three.js/GLSL/source editing, no free timeline dragging, no owner approval button. Owner approval stays in `review/review-log.csv`; claims, licences and final watch/listen gates stay human.

## 4. Optional future (only if timeline editing becomes essential)

1. **Remotion-native preview:** embed `@remotion/player` in the panel if frame-accurate composition preview is needed. Keep `scene-config.json` as the edit surface.
2. **Project renderer binding:** ship per-project renderer templates matching the structured config so changed-chunk rendering works out of the box.
3. **Clipkit PoC** with pre-rendered scene layers + JSON protocol if full timeline assembly of layers is ever wanted; evaluate runtime BSL free tier first. Do not embed paid/cloud render dependencies.
4. **Desktop NLE export kit** (per-scene clips + caption/label-free plate + stems + EDL/CSV) if manual polishing in DaVinci/CapCut is ever wanted.

---

## 5. How to maintain and create high-quality videos (operating system)

The research across the last failures and fixes points to a repeatable quality system, not a single tool:

1. **One story/idea, locked script, claim ledger first** — facts and claim guards verified before scripting; every caption/label/visual must match the ledger.
2. **Global design kit before scenes** — fonts, palette, callout/HUD rules, caption system, `cs.`/amber rules, one visual wink, loop rules; pressure-test on a hero frame. No per-scene style drift or AI-looking pill/chip templates.
3. **Scene-by-scene contracts + owner gates** (`docs/19`) — 5–12 s review blocks; clip + 360px proof + notes; owner APPROVED/CHANGES; approved scenes locked; no full-film finish before all approved.
4. **Music selection pack + owner listening gate** (`docs/20`) — 3–5 licensed candidates, exact source sections, level-matched demos, candidate licence ledger, owner choice recorded before stems lock.
5. **Clean-audio standard** — licensed/recorded stems only; measure band-energy/noise floor as well as LUFS/peak; ambience must not add audible hiss/static in foley-free windows; human audition ≥7/10 on phone/earbuds/laptop is blocking; re-audition after any audio change.
6. **Human narrator gate** — one consistent human voice, written consent, dry raw takes, no TTS/cloning/placeholders in final; timings re-lock to actual voice.
7. **Deterministic pipeline + automated QA** — every scene render deterministic; golden frame test; automated checks for caption/timeline text equality, label collisions/safe zones, 360px proof, flash/loop first/last diff, decode/faststart, loudness/peak, noise-floor bands, licence/credit presence, preflight. Numeric QA is necessary, not sufficient; human watching/listening still decides.
8. **Asset/licence/version discipline** — licence ledger for every music/ambience/foley/font/asset candidate; hashes and render-state JSON; keep stills/contact sheets; never overwrite approved masters; record decisions in `review/audit-log.jsonl` and project notes.
9. **Small-chunk rendering/caching** — render scenes independently, cache scene chunks by content hash, only re-render changed scenes; final assembly by concat/re-encode. This is what makes the Review-UI fast and keeps experimentation cheap.
10. **One source of truth per layer** — script/timeline JSON, `review/scene-config.json`, music candidate ledger, owner decisions JSON, QA report JSON. UI, agents and QA scripts all read/write these instead of hard-coded duplicate values.
11. **Human final gates** — owner picture sign-off, 3× loop test on phone, final captions/metadata/source links check, preflight PASS, Studio check at 72h.
12. **No quality shortcuts** — no paid/AI-generated assets; no un-auditioned synth; no silent whole-film rebuilds after review without re-opening affected scenes.

---

## 6. Sources

- Remotion — Edit default props visually: https://www.remotion.dev/docs/visual-editing (checked 27 Dec 2026)
- Remotion — Studio Interactivity: https://www.remotion.dev/docs/studio/interactivity (checked 27 Dec 2026)
- Remotion — Editor Starter features: https://www.remotion.dev/docs/editor-starter/features (checked 27 Dec 2026)
- Remotion — Buy Editor Starter ($600): https://remotion.dev/docs/editor-starter/buy and store https://remotion.dev/store/editor-starter (checked 27 Dec 2026)
- Remotion — Player: https://www.remotion.dev/docs/player/player and custom controls https://www.remotion.dev/docs/player/custom-controls (checked 27 Dec 2026)
- Remotion — License & Pricing: https://www.remotion.dev/docs/license/pricing (checked 27 Dec 2026)
- Clipkit — The open-source video editor for the web (Apache-2.0 editor; BSL 1.1 runtime, free tier): https://www.clipkit.dev/open-source-video-editor (checked 27 Dec 2026)
- Clipkit — Clipkit vs Remotion comparison (vendor; conflict-of-interest caution): https://clipkit.dev/compare/clipkit-vs-remotion (checked 27 Dec 2026)
- React Video Editor — Video editor SDKs for React compared (vendor comparison, facts checked 8 Dec 2026): https://www.reactvideoeditor.com/compare (checked 27 Dec 2026)
- Twick repo/licence (Sustainable Use License 1.0) as cited by RVE comparison; OpenVideo/IMG.LY/Shotstack pricing/licences as cited there — verify before adoption.
- BulkMarket example of third-party editorial comparison of Remotion alternatives: https://img.ly/blog/remotion-alternatives (checked 27 Dec 2026)

**No external paid tools were purchased, installed or adopted for this research.**
