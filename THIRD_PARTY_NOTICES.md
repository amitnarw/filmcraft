# Third-party notices

Last updated: 25 Dec 2026. Filmcraft's own code and docs are personal work; this file records external ideas, patterns and text adapted into Filmcraft skills, docs and scripts, with licence and provenance. Nothing in this repo installs packages or calls paid APIs.

## Anthropic Agent Skills (`anthropics/skills`, commit `719bc4d7`, Dec 2026)

Four Filmcraft skills are adapted from `anthropics/skills` at commit `719bc4d770751e89b8937629f83a2f87bcdef070`. Upstream has no root licence; each source skill ships Apache-2.0 (`LICENSE.txt`, "Copyright 2026 Anthropic, PBC") except where noted. Changes: rewritten and condensed for Filmcraft's OpenCode/Claude-style workflow on Windows; trigger descriptions narrowed; upstream scripts and `claude -p`/POSIX-only eval runners were **not** adopted and no upstream script is bundled. Apache-2.0 full text: https://www.apache.org/licenses/LICENSE-2.0 (or upstream `skills/<name>/LICENSE.txt`).

| Filmcraft skill | Adapted from | Upstream licence | Main changes |
|---|---|---|---|
| `skills/skill-authoring/SKILL.md` | `skills/skill-creator/SKILL.md` + `agents/{grader,comparator,analyzer}.md` | Apache-2.0, © 2026 Anthropic, PBC | Condensed; `run_eval.py`/`run_loop.py`/`improve_description.py` (POSIX `select` + `claude -p`) excluded; review prompts inlined; validation checklist for Windows/OpenCode |
| `skills/studio-ui-qa/SKILL.md` | `skills/webapp-testing/SKILL.md` + `scripts/with_server.py` patterns | Apache-2.0, © 2026 Anthropic, PBC | Rewritten for Node/TS + existing `playwright-core` + installed Chrome; Windows process-tree cleanup, HTTP readiness, no `networkidle`, read-only safety rules; Python scripts not copied |
| `skills/ui-frontend-design/SKILL.md` | `skills/frontend-design/SKILL.md` | Apache-2.0, © 2026 Anthropic, PBC | Condensed; mapped to Filmcraft Studio/publish pages and house anti-slop rules |
| `skills/pdf-research/SKILL.md` | `skills/pdf/SKILL.md` | Apache-2.0, © 2026 Anthropic, PBC | Narrowed to research extraction + page-cited claim ledger; pypdf/pip tools documented as installed or absent; untrusted-PDF rule added; page-cited workflow is new |

Not copied: `doc-coauthoring` (unlicensed upstream), `claude-api` (paid API docs), brand/communication skills.

## Patterns borrowed from the 25 Dec 2026 tool review

Pattern-level borrowings only (ideas, formats, QA checks and architecture). No files or code were copied from unlicensed or AGPL sources; those were reimplemented clean-room or recorded as prose ideas.

| Source (review) | Licence / copyright | What was borrowed | Where |
|---|---|---|---|
| `artemnovitckii/claude-animation-skills` (T1) | MIT, © 2026 Artem Novitckii (commit `e225238`) | Caption CSS/chunker, `rippleOverlay`/streak/glow/spark primitives, PMREM/texture patterns (clean-room; renderer and voice stack rejected) | `skills/anti-slop-audit`, `docs/09-zack-format-bible.md`, project shot tools |
| `zack-history-short.skill` local package (T5) | **No licence** (unlicensed; anonymous) | Clean-room patterns only: `frame(t)` deterministic capture, procedural texture toolkit, numpy mix/SFX architecture, QA/contact-sheet ideas | `skills/film-scoring`, `skills/film-finish`, QA scripts, docs |
| `OpenMontageInc/OpenMontage` (T7) | **AGPL-3.0** | Ideas only, clean-room: preflight lint, cue-to-landmark assertions, network-deny QA guard; no code copied or installed | future QA/preflight tooling, docs |
| `serbanghita/plan-critique-skills` (T8) | MIT, © 2026 Serban Ghita | Refute-first `CONFIRMED`/`UNVERIFIED` evidence format, decision/waiver log, two-clean-pass rule | `skills/research-fact-ledger`, `skills/anti-slop-audit` |
| `sickn33/agentic-awesome-skills` (T9) | MIT code, © 2026 Antigravity User; prose CC BY 4.0; upstream MIT, © 2026 Adelaida Diaz-Roa | Subtitles-first fast path, URL validation, provenance frontmatter, symlink-safe writes, untrusted-content boundary wording | `skills/research-fact-ledger`, research scripts |
| `JuneYaooo/rea-video` (T12) | Apache-2.0 | Hard-cut/transition QA cross-check idea; measured/inferred/needs-confirmation evidence schema | QA checklists, docs |
| `CloudAI-X/threejs-skills` (T13) | MIT | Condensed Three.js API card (materials, lighting, post order, instancing, labels, GLSL, loaders, common mistakes) | `docs/09-zack-format-bible.md`, project references |
| `bradautomates/claude-video` (T14) | MIT | Caption provenance, PTS-verified frame timestamps, selective sampler, download path validation | future `extract.py`, caption QA |
| `AustinZ21/cinematic-skills` (T15) | MIT | Sealed camera-move contract, look-alike pairs, failure checklist; `flash_check` tuning idea | `skills/director-pass`, QA scripts |
| `anthropics/skills` (T16) | Per-skill Apache-2.0 (no root licence) | Four adapted skills above; methodology only from other files | see Anthropic section above |
| `ComposioHQ/awesome-claude-skills` -> `webapp-testing` (T17) | Skill folder Apache-2.0, © 2026 Anthropic, PBC (byte-identical re-host of T16); repo has no root licence | Server-lifecycle + recon-then-action patterns via T16; no code taken from Composio | `skills/studio-ui-qa` |

Other sources screened in the reviews and deliberately not adopted (paid/AI services, non-commercial licences, unlicensed repos such as `Anil-matcha/zack-d-films-ai-video-generator`, or installer-bearing repos) are listed with reasons in `research/2026-12-25-tool-review/` and are not part of this repo's code or text.

## Vendor skills

Skills under `skills/vendor/` are git submodules pinned by `.gitmodules`; their licences (MIT, Apache-2.0, etc.) and copyright notices remain with those repositories. Remotion's official skills live in the separate local workspace under `.agents/skills/`.
