# 22 — Review-UI Phase 1 (local structured scene controls)

**Status:** implemented and smoke-tested (27 Dec 2026) for every new-standard Contact Sheet film.
**Scope:** local-only browser panel with structured JSON edits, preview, versioning, changed-chunk render cache, QA refresh, revert and an audit log.
**Non-scope:** no full NLE, no free timeline editing, no raw Three.js/GLSL/source editing, no cloud service, no paid API.

## 1. What it is

`review-ui/server.cjs` is a zero-dependency Node server bound to `127.0.0.1`. It serves the static UI in `review-ui/public/` and reads/writes one project passed with `--project`. Scenes are edited as structured fields in `review/scene-config.json` (scaffolded from `templates/review-ui/scene-config.template.json`), not as pixels or free-form code.

The owner-facing scene review gate (`APPROVED_LOCKED`, `CHANGES_REQUESTED`, `REOPENED`) stays in `review/review-log.csv` and `review/status.md`; the Review-UI never marks a scene approved.

## 2. Run

From the Filmcraft repository root:

```powershell
node review-ui/server.cjs --project <project-dir> --port 5180
# open http://127.0.0.1:5180/
```

Options:

- `--project <dir>` — project directory containing `review/scene-config.json` (required).
- `--port <n>` — local port, default `5180` (`0` picks a free port).
- `--render-cmd "<cmd> ..."` — renderer command template; overrides `review/render-config.json`.
- `--python <exe>` — Python for QA refresh (default `PYTHON` env var or `python`).
- `--help` / `-h`.

The server binds loopback only, has no outbound network calls, writes only inside `<project>/review/`, and spawns renderer/QA commands with the shell disabled.

## 3. UI capabilities

| Area | Behaviour |
|---|---|
| Scene navigation | Lists scenes with frame length, chunk key, cache state and changed-vs-saved markers; add/remove scene blocks (non-overlapping) |
| Global tokens | Film number, title, width/height, fps, palette token, grade tokens, caption sizes, caption safe-zone rectangle |
| Scene fields | Title, slug, chunk key, start/end/handle frames, trim in/out, visibility toggles |
| Look | Look token selector (from grade tokens), opacity, grain, vignette sliders |
| Music | Candidate label, cue name, source in/out, crossfade, master target LUFS, four stem gains |
| Captions | Structured chunks: text, local start/end frames, size token, safe-zone toggle; time-overlap warnings |
| Labels | Structured labels: text, x/y, anchor, side, show, leader, opacity |
| Preview | Select any project video/audio/image (served with HTTP Range) and/or use the structured stage; scrub local frames to see captions, labels, leader lines, safe zone and frame stamp |
| Validate | Live server validation (schema, frame ranges, safe zone, overlaps, tokens) plus claim-sensitive and gate warnings |
| Save | Validates, writes a snapshot `review/versions/vNNNN.json`, atomically updates `review/scene-config.json`, append audit entry |
| Render changed | Hashes each scene chunk, renders only missing/changed chunks through the configured command into `review/render-cache/`, reuses prior hashes including after revert |
| QA refresh | Runs `scripts/validate_film.py --project --json` (or `qa_command`) plus in-process config checks; writes `review/qa/latest.json` |
| Versions / revert | Lists snapshots and restores one after validation; old render-cache hashes are reused on render |
| Audit log | Every save, revert, render and QA refresh appends JSONL to `review/audit-log.jsonl` |

## 4. Structured config (`review/scene-config.json`)

Schema version 1. Scene start/end frames are film-global; caption start/end frames are **local to the scene** (`0..end_frame-start_frame`). Key fields:

```json
{
  "schema_version": 1,
  "film_number": 5,
  "title": "Clean title",
  "fps": 30,
  "width": 1080,
  "height": 1920,
  "look_tokens": {
    "palette": "warm-paper-amber-blueprint",
    "grade": ["neutral", "warm-paper", "blueprint-ink", "amber-noir"],
    "caption_sizes": ["small", "standard", "large"],
    "caption_safe_zone": { "x": 0.08, "y": 0.74, "w": 0.84, "h": 0.14 }
  },
  "scenes": [
    {
      "id": "01",
      "slug": "scene-01",
      "title": "Scene 01 — review block",
      "start_frame": 0,
      "end_frame": 300,
      "handle_frames": 0,
      "trim": { "in": 0, "out": 0 },
      "visibility": { "captions": true, "labels": true, "arrows": true, "wink": false },
      "captions": [
        { "id": "c1", "text": "Spoken chunk", "start_frame": 0, "end_frame": 60, "size": "standard", "safe_zone": true }
      ],
      "labels": [
        { "id": "l1", "text": "Label", "x": 0.5, "y": 0.38, "anchor": "center", "side": "top", "show": true, "leader": true, "opacity": 1 }
      ],
      "look": { "token": "warm-paper", "opacity": 1, "grain": 0.03, "vignette": 0.2 },
      "music": {
        "candidate": "A", "cue": "bed", "source_in_sec": 0, "source_out_sec": 10, "crossfade_sec": 0.8,
        "stems": { "music_db": 0, "ambience_db": -6, "foley_db": -4, "voice_db": 0 },
        "master_target_lufs": -14
      },
      "render": { "chunk_key": "scene-01", "dirty_note": "" }
    }
  ]
}
```

Validation rules enforced by the server:

- positive integer `film_number`; non-empty title; positive fps; positive even width/height.
- non-empty `look_tokens` lists and safe zone inside the frame.
- unique scene ids and chunk keys; non-overlapping scene frame ranges; `end_frame > start_frame`.
- unique caption/label ids per scene; captions fit inside local scene frames and use a declared size token; labels use allowed anchor/side values and 0..1 coordinates/opacity.
- look token is declared, gains/ranges in bounds, music source out > in, master target −24..−8 LUFS.

`render.dirty_note` is excluded from the chunk hash so notes alone do not trigger a re-render. When `review/render-config.json` declares `cache_inputs`, those files' hashes are included too (see §6), so a shader/source/asset edit forces a fresh render even when the scene config is unchanged.

## 5. Warnings (non-blocking)

The panel flags, without blocking save:

- claim-sensitive caption/label text changes (digits, %, currency, units, superlatives, dates) — verify against the claim ledger;
- caption outside the safe zone or overlapping captions;
- labels close to the frame edge;
- look-token changes on existing scenes — a blind matched A/B is required if the scene was already `APPROVED_LOCKED` (`docs/19`);
- music-candidate changes — confirm the owner's `OWNER-CHOICE.md` and licence ledger;
- wink toggle changes — confirm it is claim-safe;
- global look/fps/size changes — all chunk hashes change.

## 6. Render chunks and cache

Per-scene chunk hash = SHA-256 of canonical JSON `{scene (minus render.dirty_note), fps, width, height, look_tokens}` plus, when `render-config.json` declares `cache_inputs`, `render_inputs` = SHA-256 of the sorted `[{path, sha256}]` list for those files. Projects without `cache_inputs` keep their existing hashes/cache entries.

- Cache manifest: `review/render-cache/manifest.json`, keyed by hash.
- Renderer command placeholders: `{scene}`/`{chunk_key}`, `{scene_id}`, `{slug}`, `{out}`, `{config}`, `{project}`, `{scene_json}`, `{hash}`, `{repo}`.
- QA command placeholders: `{project}`, `{repo}`, `{config}`, `{brief}`, `{ledger}`.
- Each pending scene gets an exported `{scene_json}` artifact (scene + globals/look tokens) and an `{out}` path `<key>-<hash12>.mp4`.
- A command is configured via `--render-cmd "<cmd> ..."` or `<project>/review/render-config.json`:

```json
{
  "render_command": ["node", "{repo}/path/to/render-scene.cjs", "--scene-file", "{scene_json}", "--out", "{out}"],
  "qa_command": ["python", "{repo}/scripts/validate_film.py", "--brief", "{brief}", "--ledger", "{ledger}", "--project", "{project}", "--json"],
  "cache_inputs": ["{project}/src", "{project}/cues.json"],
  "timeout_ms": 300000
}
```

- The command runs with the project directory as cwd, the shell disabled, and a timeout (default 300 s). Exit 0 must produce a non-empty `{out}` file or the chunk is reported as an error.
- With no command configured the server still lists pending hashes (no fake renders), and the UI shows the `no renderer` badge.
- Unchanged chunks (including chunks from earlier versions after revert) are cache hits. Old cache files are kept until pruned manually.
- `cache_inputs` entries are files or directories (hashed recursively, sorted; `node_modules`, `.git`, `render-cache`, `versions`, `out` skipped). Paths are project-relative or prefixed `{project}/` / `{repo}/`; paths escaping their root are refused. If a declared input cannot be read, render refuses with the listed paths instead of silently serving a stale chunk; manifest entries and the audit log record `inputs_hash` + the hashed file list.
- Example: `templates/review-ui/render-config.example.json` wires the real renderer (`scripts/render-scene.cjs` → Remotion CLI in `projects/remotion`) for the shipped runnable example `examples/the-last-match/` (replace `--entry`/`--composition` for a real project). Verify previews yourself with the one-command loop: `python scripts/check_scene.py --project <project>`.

## 7. QA refresh

`POST /api/qa/refresh` runs:

1. in-process validation of `review/scene-config.json`;
2. `qa_command` if set in `render-config.json`, otherwise `python scripts/validate_film.py --brief <project>/film-brief.json --ledger <project>/sound-licence-ledger.csv --project <project> --json`.

The result is saved to `review/qa/latest.json` and shown in the panel (PASS/WARN/FAIL counts, non-PASS checks first, config warnings/errors, command source, timing). If the brief/ledger are missing, the report records why the validator was skipped and still shows config validity. A `FAIL` overall is expected on a draft scaffold — it is a gate, not a blocker for editing. Human viewing/listening and the owner's verdict remain mandatory.

## 8. Versions, revert and audit

- Save snapshots are `review/versions/v0001.json`, `v0002.json`, ... (plain validated config JSON).
- Revert validates the snapshot before replacing `review/scene-config.json`.
- Audit entries in `review/audit-log.jsonl`:

```json
{"ts":"2026-12-27T12:00:00.000Z","action":"save","actor":"local-review-ui","version":"v0001","config_hash":"…","note":"…","changed_scenes":[…],"warnings":[…]}
```

Actions recorded: `save`, `revert`, `render`, `qa_refresh`.

## 9. API summary (localhost only)

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Static structured editor UI |
| GET | `/api/health` | Server identity and project |
| GET | `/api/state` | Config, validation, versions, cache summary, renderer, media list, QA report, audit |
| POST | `/api/validate` | Validate a draft config + change/claim warnings (`{config}`) |
| POST | `/api/save` | Validate, snapshot, save (`{config, note}`) |
| GET | `/api/versions` | List saved snapshots |
| POST | `/api/revert` | Restore snapshot (`{version}`) |
| POST | `/api/render` | Render pending chunks through the cache |
| POST | `/api/qa/refresh` | Run preflight/QA and save `review/qa/latest.json` |
| GET | `/api/audit` | Recent audit entries (`?limit=`) |
| GET | `/media?path=<rel>` | Project media with Range support (allowed media extensions only, project-confined) |

Write requests require `Content-Type: application/json`; cross-origin `Origin` headers are refused. Bodies are capped at 4 MiB. Media paths are realpath-checked against the project directory; symlink escapes and non-media extensions are refused.

## 10. Smoke test

```powershell
node review-ui/smoke-test.cjs
```

Uses only Node built-ins (no Playwright/browser download). It scaffolds a temp project with `scripts/new_film.py`, starts the server on an ephemeral port, and checks: static UI serving, state, validation (including out-of-range caption rejected), claim-sensitive warning, dirty-note hash stability, save versions `v0001`/`v0002` + snapshots, changed-chunk render + cache hits, revert + cache reuse, QA refresh report, media Range serving + traversal guard, and audit log entries.

## 11. Boundaries and next steps

- Phase 1 edits structured config and overlays; actual rendered compositing is the project's renderer via `render_command`. The panel never edits raw Three.js code, shader source or arbitrary timeline clips.
- Preview overlay uses the config values; it is a structured check, not a colour-accurate render or audio mix.
- Owner approval, claim verification, licences and final watch/listen gates remain outside the UI.
- Phase 2 candidates (only if the owner asks): bound renderer templates for new films, richer label-bound checks, owner-decision editing with explicit lock control, and thumbnail/metadata review.
