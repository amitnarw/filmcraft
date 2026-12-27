# Review UI, edit controls and video-quality workflow — research & recommendation

**Date:** 27 Dec 2026  
**Trigger:** Owner asked whether a front-end UI should replace chat-only review/editing (checking the film, scenes and music choices in a UI, editing small chunks and exporting), whether it should be built at all, and what better alternatives exist for maintaining high-quality, repeatable videos.  
**Scope:** Film 002 (“Why Airplane Windows Have a Tiny Hole”) and the Filmcraft pipeline for future Contact Sheet films.  
**Status:** research complete; **Film 002 Review Studio** prototype built (`airplane-window-002/review-ui/`) as the first deliverable; edit-control panel and any editor migration remain proposals for owner approval.

---

## 0. Executive summary

1. **Do not build a full browser NLE (Premiere/CapCut clone) now.** It is a large product, duplicates mature tools, and would not solve our real bottleneck: controlling code-driven Three.js visuals, caption/label systems and claim-safe timing.
2. **The current Remotion Studio / What-If dashboard does not edit Film 002.** Those tools are built for the legacy WhatIf Remotion compositions (`WhatIfVideo`, etc.). Film 002 is a standalone Three.js/Playwright film with a DOM overlay; launching Studio/dashboard shows WhatIf projects, not our film. Using the existing Remotion Editor Starter would also require buying it ($600, per its store) and migrating our scenes into Remotion compositions.
3. **Build a targeted local “Film Review Studio” + later a scene-control panel instead.** First deliverable: a local web UI that lets the owner watch Scene 01 at full/360px, read notes, mark APPROVED/CHANGES, listen to music candidates and choose one, inspect full-preview/gates/QA, and read the research. State is saved locally (`review/owner-decisions.json` + `review-log.csv`).
4. **Maintain quality with a structured pipeline, not a monolithic editor:** scene configs/contracts, locked global kit, scene-by-scene owner gates, music-selection pack, deterministic chunked renders, automated QA (text bounds/overlaps, caption text/timing, high-band audio noise floor, loudness/peak, loop seam, faststart, decode, preflight), licence/claim ledgers and human gates.
5. **Longer term:** stay on the standalone Three.js + custom control-panel route for the next films (lowest risk, fastest); revisit Remotion/R3F migration or the open-source Clipkit editor only if full timeline editing becomes a top priority, after a small proof-of-concept. Table stakes: no AI assets, no TTS in final, no paid APIs for film assets, no hiss/noise-floor bed, human narrator/audition gates.

---

## 1. What exists in this repo today (inspected 27 Dec 2026)

| Component | Current capability | Fit for Film 002 |
|---|---|---|
| `npm run studio` (Remotion Studio, Remotion 4.0.551) | Previews compositions registered in `src/Root.tsx`: `WhatIfDemo`, `WhatIfGravityDemo`, `WhatIfVideo`, `WhatIfAudio`, `ScalpTest`. Visual editing of `defaultProps`/Zod schemas, sequence/keyframe dragging, timeline interactivity written back to code (docs: Visual editing, Interactivity). | **No** — Film 002 is not a Remotion composition; it is standalone Three.js + Playwright + DOM overlay + ffmpeg. |
| `npm run ui` (`ui/`, Vite + React, localhost:5177; API 5178) | The old What-If Video Factory dashboard/editor: projects, editor page, settings, styles, help. Built around `ShotSpec` / Remotion `WhatIfVideo`. | **No** — shows WhatIf factory projects; cannot load Film 002 scenes, music candidates, captions, labels or approval log. |
| `@remotion/player` (installed? package list includes Remotion packages; Player available in ecosystem) | Embeddable React video player with custom controls (`renderCustomControls`, playback API). | **Good ingredient** if we choose an embedded React player later; current Review Studio uses a robust native `<video>` wrapper with local Range server. |
| Film 002 picture pipeline (`airplane-window-002/src`, Playwright + Chrome ANGLE + bundled ffmpeg) | Deterministic per-frame Three.js/WebGL scenes, DOM overlay labels/captions, 1080×1920/30fps; full render ~79–99 s render + ~110 s encode in current runs. | **Current production route.** Config values live in `timeline.json`, `overlay.js`, `cutawayScene.js`, `windowScene.js`, audio scripts. |
| QA scripts (`assembly/qa_and_mux.py`, `qa_and_mux.py` patched for loudnorm fallback/faststart/loop; `Filmcraft/scripts/audio_qa.py`, `flash_check.py`, `transition_qa.py`, `validate_film004.py`) | Decoded MP4 loudness/peak, faststart, loop diff, stills/contact sheet, claim/handoff preflight; audio band analysis added during hiss fix. | Good base for scripted QA; can be exposed in UI/CI. |

Key local implication: **any editor that cannot re-render or alter our scene code/config cannot change labels, captions, balloons, arrows, the wink or load visualization.** Video-only timeline editors can cut/arrange pre-rendered clips but not edit the things we actually iterate on.

---

## 2. Alternatives researched (27 Dec 2026)

> All third-party facts were checked on vendor/docs pages on 27 Dec 2026; verify current prices/licences before purchase/adoption. Vendor comparison claims (e.g. Clipkit/RVE) are marked as vendor claims, not independent benchmarks.

| Option | What it gives | Licence / cost | Fit & limits for Film 002 / Contact Sheet | Verdict |
|---|---|---|---|---|
| **A. Remotion Studio** (free/remotion licence) | Visual editing of default props/Zod schema; sequence/keyframe/canvas/easing editing written back to code; preview/timeline; render button. Docs: `remotion.dev/docs/visual-editing`, `/docs/studio/interactivity`. | Included with Remotion; Remotion licence free for individuals/small teams (per Remotion licence FAQ; check company size). | Requires scenes as registered Remotion compositions/interactive components. Film 002's standalone Three.js/Playwright scene isn't registered. Remotion Studio is an authoring/props timeline, not a full multi-track NLE (no generic track inspector for arbitrary text/captions/video clips). | **Not usable as-is.** Good long-term native option if new films are built Remotion-first; migration of Film 002 would be nontrivial/risky. |
| **B. Remotion Editor Starter** | Full in-browser editor kit built on Remotion: tracks, drop assets, trim/split/rolling edits, waveforms, volume/fades, inspector for text/captions/media (font/size/colour/spacing/etc.), undo/redo, save/load, client-side render/codec selector. Docs: `/docs/editor-starter/features`. | **$600 one-time** per store/buy page (included in Enterprise at $500/month+); plus Remotion software licence compliance. Not a free/open-source asset; paid template. | Most complete ready-made timeline UI for Remotion media/text/captions. Still cannot edit Three.js scene logic/labels directly unless each scene is rebuilt as Remotion composition; paid; adds vendor/template dependency. | **Not now.** Revisit only if we migrate to Remotion compositions and want a full timeline editor; $600 not justified for current 45–55s scene-controlled films. |
| **C. `@remotion/player` + custom React controls** | Embeddable Player in any React app; custom control bar; drag-and-drop overlay; player ref API. Docs: `/docs/player/player`, `/custom-controls`. | Free/licensed with Remotion; no NLE UI out of the box. | Excellent for previewing a Remotion composition or custom playback surface inside our Review Studio; doesn't provide editing by itself. Our Review Studio currently uses a lightweight HTML `<video>` wrapper (no Remotion migration needed). | **Useful later** if previews need frame-accurate custom controls or Remotion-native scenes; not required for Phase 1. |
| **D. Clipkit (`@clipkit/editor`, Apache-2.0 UI)** | Open-source React timeline editor: tracks, clips, keyframes, text, shapes, media/captions, GPU preview, WebCodecs MP4 export on user machine; JSON “Clipkit Protocol” (Apache-2.0) that agents/backends can write; local IndexedDB asset store. Vendor claims ~222 fps export on M4 and deterministic GPU compositor. Docs/page: `clipkit.dev/open-source-video-editor`, `/docs`. | Editor/UI/protocol/CLI Apache-2.0. **Runtime/renderer engine is BSL 1.1** (source-available; free dev/test/non-commercial; production free up to 250 output-min/month; converts to Apache-2.0 after 4 years per page). | Real open-source timeline UI with JSON protocol, closest to “agent drafts, human polishes” for **media/text/capture layers**. But it cannot edit our Three.js scene internals/labels; we'd need to pre-render scene clips or layers and describe them as JSON; runtime BSL/free-tier condition; adds a new stack/schema. Good candidate for a **proof-of-concept** if full timeline editing of pre-rendered layers becomes necessary. | **Not adopted now.** Worth a small PoC later; not a substitute for scene-level Three.js controls. |
| **E. Twick** (React video editor library/SDK, canvas + WebCodecs) | Open-source React editor library/sdk: timeline, canvas, captions, MP4 export via WebCodecs in Chrome/Edge. | **Sustainable Use License 1.0** (source-available; commercial terms on request per vendor comparison); free tier/source not permissive OSS. | Editor UI is useful for media/text layers, but not Three.js scenes; licence restrictions/commercial terms need review; browser export Chrome/Edge only. | **Not chosen** — licence friction + scene-internals limit. |
| **F. OpenVideo / React Video Editor / IMG.LY CE.SDK / Shotstack Studio** | Various React video-editor SDKs/templates (WebCodecs/cloud render/canvas/Pixi etc.). Vendor comparison 8 Dec 2026: OpenVideo free ≤3 employees (custom licence); RVE SDK from $149/yr, Pro $149 one-time (commercial licence; Remotion engine); IMG.LY quote; Shotstack SDK free with paid cloud renders from 20¢/min. | Mixed commercial/paid/vendor licences; not free/open generally. | Paid/cloud APIs conflict with no-paid-API working rule; proprietary licences; still can't edit Three.js scene internals. | **Reject for now.** |
| **G. Desktop NLEs — DaVinci Resolve (free), Shotcut/Kdenlive (open source)** | Full manual cutting, color, titles, audio mixing, export NLEs. | Free/open depending on app. | Best for manual editorial cutting/color of footage; poor fit for programmatic Three.js label/caption control, claim-safe repeatability and exact re-renders; hand-edit round-trip breaks versioned automation. Could be optional if we export per-scene clips + separated stems/layers. | **Optional downstream only.** Not the primary workflow. |
| **H. Custom Film Review Studio + Scene Control Panel (our build)** | Local React/HTML UI tailored to our films: scene review clips, 360px proofs, notes/approval, music candidate demos+choice, full preview, QA/gates + research. Phase 1 edit: structured JSON controls, preview, render only changed scene chunk, re-stitch; cache by config hash. | Our code (no licence/cost), uses existing installed deps; no paid APIs. | Exact fit for our pipeline and owner workflow; lower complexity than a general NLE; keeps claim/QA/licence gates; leaves Three.js quality untouched. Needs development time for real edit controls (Review Studio prototype already built). | **Recommended.** Build Phase 1 Review Studio now; Phase 1b scene-control panel after owner approves scope. |

### 2.1 Why not the existing Remotion Studio or What-If dashboard?

- `src/Root.tsx` only registers `WhatIfDemo`, `WhatIfGravityDemo`, `WhatIfVideo`, `WhatIfAudio` and `ScalpTest`. Film 002 is not a Remotion composition and has no Zod schema/registered interactive components. Opening Studio today cannot preview the film, let alone edit it.
- `ui/` is the What-If dashboard with its own API/spec schema. It would require porting Film 002 or building a new page/server route; it cannot simply “open” our project.
- Therefore the first UI we provide is a **bespoke local Film Review Studio** served by a tiny Node server with direct access to project files, JSON state and audio/video media. Later, the same shell can host edit controls.

### 2.2 Why not buy/build a full browser NLE?

- Full multi-track editing (drag-drop, trim, transitions, waveforms, keyframes) is a multi-month product; Clipkit/Remotion Editor Starter already cover that ground.
- The edits the owner actually wants on Contact Sheet films — caption wording/timing, label copy/placement, arrows/visibility, music cue/section, stem levels, scene trim, wink/loop timing — are **structured, finite controls**, not arbitrary footage editing. A dedicated panel can do them with less risk and faster re-renders.
- Full NLEs do not understand our claim ledger, 360px readability rules, noise-floor checks, preflight or scene-approval gates; integrating those in a custom panel is easier.

---

## 3. Recommendation — phased plan

### Now (delivered with this note): **Film 002 Review Studio**

Location: `airplane-window-002/review-ui/` (Node static+API server, vanilla HTML/CSS/JS; no build step, no external network).
Start command: `node review-ui/server.cjs` → `http://127.0.0.1:5180`.

First-part content:
- film overview + current status/gates;
- **Scene 01** review clip, 360px proof, stills, notes, and real **Approve & Lock / Request Changes** controls persisted to `review/owner-decisions.json`, `review-log.csv` and an owner-decision record;
- **Music** tab reads the Film 002 Music Selection Pack (Cirrus + alternatives) and records the owner's choice;
- **Full preview** tab for the clean voice-less baseline + metrics/loop data;
- **Research & Roadmap** tab: this research's comparison/recommendation, edit-panel scope, quality checklist;
- Scenes 02–07 visibly locked behind Scene 01 approval (sequential gate).

### Phase 1 edit controls (recommended next, after owner go-ahead)

Target: a **per-film Scene Control Panel** using structured JSON config overrides (`review/scene-config.json`) consumed by the existing scene/overlay renderer:

- per-scene: in/out frame range + handle, trim, visibility toggles for optional elements (cottage, arrows, wink, labels);
- captions: text chunks + chunk start/end times, caption size (presets), safe-zone toggle;
- labels: text, anchor target, show/hide, offset/side preference, leader toggle; run collision/bounds QA live;
- look: selected colour/opacity tokens (constrained palette, not free colour chaos); timeline/loop hold;
- music: candidate/cue + source in/out + section crossfade; ambience/foley/voice stem gains; master target;
- backend: save config → hash → render only changed frame range/chunks (headless Chrome workers) → re-encode changed chunk → concat with cached chunks → update QA report; full export when requested;
- audit: every change logged; warnings when a change touches claim-sensitive text/timing; approval state still owned by owner.

Do **not** expose raw Three.js code editing or free pixel-level timeline manipulation in Phase 1; that is where quality breaks and complexity explodes. Keep edits constraining and reversible (versioned config + revert).

### Optional future (only if timeline editing becomes essential)

1. **Remotion-first new films**: author each scene as a Remotion composition / React Three Fiber; use Remotion Studio's native timeline/interactivity; optionally buy Editor Starter ($600) if a full timeline/caption inspector is worth it. Requires a bake-off on one scene for render speed/quality/porting cost.
2. **Clipkit PoC** with pre-rendered scene layers + JSON protocol; keep Three.js for shot rendering; evaluate runtime BSL free tier and export speed against our pipeline. Do not embed paid/cloud render dependencies.
3. **Desktop NLE export kit** (per-scene clips + caption/label-free plate + music/ambience/foley/voice stems + EDL/CSV) if manual polishing in DaVinci/CapCut is ever wanted.

---

## 4. How to maintain and create high-quality videos (operating system)

The research across the last failures and fixes points to a repeatable quality system, not a single tool:

1. **One story/idea, locked script, claim ledger first** — facts and claim guards verified before scripting; every caption/label/visual must match the ledger.
2. **Global design kit before scenes** — fonts, palette, callout/HUD rules, caption system, `cs.`/amber rules, one visual wink, loop rules; pressure-test on a hero frame. No per-scene style drift or AI-looking pill/chip templates.
3. **Scene-by-scene contracts + owner gates** (`docs/19`) — 5–12 s review blocks; clip + 360px proof + notes; owner APPROVED/CHANGES; approved scenes locked; no full-film finish before all approved.
4. **Music selection pack + owner listening gate** (`docs/20`) — 3–5 licensed candidates, exact source sections, level-matched demos, candidate licence ledger, owner chooses from the start.
5. **Clean-audio standard** — licensed/recorded stems only; measure band-energy/noise floor as well as LUFS/peak; ambience must not add audible hiss/static in foley-free windows; human audition ≥7/10 on phone/earbuds/laptop is blocking; re-audition after any audio change.
6. **Human narrator gate** — one consistent human voice, written consent, dry raw takes, no TTS/cloning/placeholders in final; timings re-lock to actual voice.
7. **Deterministic pipeline + automated QA** — every scene render deterministic; golden frame test; automated checks for caption/timeline text equality, label collisions/safe zones, 360px proof, flash/loop first/last diff, decode/faststart, loudness/peak, noise-floor bands, licence/credit presence, preflight. Numeric QA is necessary, not sufficient; human watching/listening still decides.
8. **Asset/licence/version discipline** — licence ledger for every music/ambience/foley/font/asset candidate; hashes and render-state JSON; keep stills/contact sheets; never overwrite approved masters; record decisions in production log.
9. **Small-chunk rendering/caching** — render scenes independently, cache approved scene chunks, only re-render changed scenes; final assembly by concat/re-encode. This is what makes the UI edit panel fast and keeps experimentation cheap.
10. **One source of truth per layer** — script/timeline JSON, scene config JSON, music candidate ledger, owner decisions JSON, QA report JSON. UI, agents and QA scripts all read/write these instead of hard-coded duplicate values.
11. **Human final gates** — owner picture sign-off, 3× loop test on phone, final captions/metadata/source links check, preflight PASS, Studio check at 72h.
12. **No quality shortcuts** — no paid/AI-generated assets; no un-auditioned synth; no silent whole-film rebuilds after review without re-opening affected scenes.

---

## 5. Sources

- Remotion — Edit default props visually: https://www.remotion.dev/docs/visual-editing (checked 27 Dec 2026)
- Remotion — Studio Interactivity: https://www.remotion.dev/docs/studio/interactivity (checked 27 Dec 2026)
- Remotion — Editor Starter features: https://www.remotion.dev/docs/editor-starter/features (checked 27 Dec 2026)
- Remotion — Buy Editor Starter ($600): https://remotion.dev/docs/editor-starter/buy and store https://remotion.dev/store/editor-starter (checked 27 Dec 2026)
- Remotion — Player: https://www.remotion.dev/docs/player/player and custom controls https://www.remotion.dev/docs/player/custom-controls (checked 27 Dec 2026)
- Remotion — License & Pricing: https://remotion.dev/docs/license/pricing (checked 27 Dec 2026)
- Clipkit — The open-source video editor for the web (Apache-2.0 editor; BSL 1.1 runtime, free tier): https://www.clipkit.dev/open-source-video-editor (checked 27 Dec 2026)
- Clipkit — Clipkit vs Remotion comparison (vendor; conflict-of-interest caution): https://clipkit.dev/compare/clipkit-vs-remotion (checked 27 Dec 2026)
- React Video Editor — Video editor SDKs for React compared (vendor comparison, facts checked 8 Dec 2026): https://www.reactvideoeditor.com/compare (checked 27 Dec 2026)
- Twick repo/licence (Sustainable Use License 1.0) as cited by RVE comparison; OpenVideo/IMG.LY/Shotstack pricing/licences as cited there — verify before adoption.
- BulkMarket example of third-party editorial comparison of Remotion alternatives: https://img.ly/blog/remotion-alternatives (checked 27 Dec 2026)
- Local inspection: `src/Root.tsx`, `ui/src/App.tsx`, `airplane-window-002/src/*`, `airplane-window-002/review/`, `airplane-window-002/qa/final-audit-clean.md`, `Filmcraft/docs/18–20`.

**No external paid tools were purchased, installed or adopted for this research.**
