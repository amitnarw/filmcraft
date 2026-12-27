# T16 - Tool review: `anthropics/skills` (Anthropic Agent Skills repo)

**Reviewer:** T16 (tool-review subagent)
**Date checked:** 25 Dec 2026 (GitHub REST API + shallow clone)
**Clone:** `C:\Users\Narwal\AppData\Local\Temp\opencode\t16-review` at `main@719bc4d770751e89b8937629f83a2f87bcdef070` (22 Dec 2026, "Update claude-api skill: Claude Opus 5.6 ...")
**Filmcraft / Film 003 context:** hand-coded Three.js + Remotion studio on Windows (16 GB, RTX 3060), own skills in `C:\Users\Narwal\Desktop\Filmcraft\skills\`; no AI image/video generation, no paid APIs, VoxCPM2-only voice. Needs: SKILL authoring/QA, Remotion/React/Three code help, Studio/UI testing, doc/spreadsheet/PDF handling, maybe MCP/agent workflow help.
**Method:** read every `SKILL.md` frontmatter, read the relevant skills and sampled their scripts. Nothing was installed or executed; this was read-only. Local environment spot-check only (Python 3.11.9, Node 22.23.2; `playwright` module, `pypdf`, `PIL`, `PyYAML`, `lxml`, `defusedxml` present; `openpyxl`, `python-docx`, `python-pptx`, `pandas`, `pdfplumber`, `reportlab`, `markitdown`, `pdf2image` absent; LibreOffice, Pandoc, Poppler, and the `claude` CLI not found).

## Verdict

> **USEFUL - selectively.** This is the reference implementation of Agent Skills and the highest-authority source for skill authoring and quality. 4 skills are directly worth borrowing (`skill-creator`, `webapp-testing`, `frontend-design`, `pdf`), 4 are conditional (`mcp-builder`, `docx`/`xlsx`/`pptx`), and 11 can be ignored. Do **not** install the repo wholesale: it assumes Anthropic's sandbox (preinstalled pip/npm packages, Linux bash, LibreOffice/Pandoc/Poppler, `claude -p`), and several descriptions trigger far too broadly.

**Confidence:** High for repo facts, licences, structure, file contents and code-level evidence. Medium for practical payoff in Filmcraft/OpenCode (nothing was run; Windows failures below are inferred from source). Low for aesthetic efficacy of the prompt-only design skills (no benchmark exists in the repo).

---

## 1. Repository identity (API, fetched 25 Dec 2026)

| Item | Verified value |
|---|---|
| Owner / repo | `anthropics` / `skills`, https://github.com/anthropics/skills |
| Description | "Public repository for Agent Skills" |
| Stars / forks / open issues | 212,029 / 24,715 / 1,674 |
| Created / last push / HEAD | 2025-09-22 / 2026-12-22T19:50Z / `719bc4d7...`, 2026-12-22T19:49:57Z |
| API `updated_at` | 2026-12-25T06:47:55Z (metadata freshness, not a later push) |
| Size | ~6.7 MB (`size` 6714 KB); `canvas-design` alone is 5.4 MB (OFL fonts), `claude-api` 3.1 MB |
| Root licence | **None** - GitHub API `license` is null; no root `LICENSE` file. Licences are per skill (below) |
| Plugin bundles | `.claude-plugin/marketplace.json`: `document-skills` (xlsx, docx, pptx, pdf), `example-skills` (12), plus single-skill `claude-api`, `academy-guide`, `discernment-nudge` |
| Other root files | `README.md`, `THIRD_PARTY_NOTICES.md` (46 KB), `.gitignore`; no CI, no hooks, no settings files |

## 2. Structure and licensing

- **Layout:** `skills/<kebab-name>/SKILL.md` plus optional `LICENSE.txt`, `scripts/`, `references/` (or `reference/`), `examples/`, `agents/`, `assets/`, `templates/`. Canonical progressive-disclosure pattern (metadata -> SKILL.md body -> linked files).
- **`spec/agent-skills-spec.md`:** one line pointing to https://agentskills.io/specification - not a local spec. **`template/SKILL.md`:** 6-line skeleton.
- **Licensing:** 18 of 19 skills ship an Apache-2.0 `LICENSE.txt` and `license: Complete terms in LICENSE.txt` in frontmatter. Most say "Copyright 2026 Anthropic, PBC."; `docx`, `pdf`, `pptx`, `xlsx` leave Apache's `Copyright [yyyy] [name of copyright owner]` placeholder and `frontend-design` has no copyright line (still Apache-2.0 text). `skill-creator` has a `LICENSE.txt` but no `license:` field. **`doc-coauthoring` has neither a licence file nor a licence field** - treat as unlicensed (ideas only, do not copy). `canvas-design` fonts are OFL with per-family licence files.
- **README caveat:** skills are "for demonstration and educational purposes only ... test skills thoroughly in your own environment".

## 3. All 19 skills

| Skill | One-line purpose (size) | Filmcraft fit |
|---|---|---|
| `skill-creator` | Create/improve skills; eval loop with grader/comparator/analyzer agents, benchmark aggregator, HTML review viewer, description optimiser; packager/validator (18 files, 225 KB) | **High** - skill authoring/QA |
| `webapp-testing` | Playwright patterns + `with_server.py` for driving/screenshotting local web apps, console logs (6 files, 22 KB) | **High** - Studio/UI QA |
| `frontend-design` | Opinionated visual-design guidance: tokens, type, layout, anti-"AI default" critique, UI copy (9.2 KB, prompt only) | **Medium-High** - Studio/UI, publish pages |
| `pdf` | PDF read/merge/split/rotate/forms/create/OCR guide + form scripts using pypdf, pdfplumber, reportlab, poppler/qpdf/tesseract (12 files, 69 KB) | **Medium** - research PDF reading |
| `mcp-builder` | Build MCP servers (TS SDK v2 guide 35 KB, v1, Python), best practices, evaluation harness (11 files, 160 KB) | **Conditional** - only if we build MCP servers |
| `docx` | Word create/edit/read; docx-js + OOXML gotchas, comments, tracked changes, XSD validator scripts (61 files, 1.2 MB) | **Conditional** - publish docs |
| `xlsx` | Spreadsheet create/edit/read; openpyxl formula gotchas, LibreOffice `recalc.py`, financial-model conventions (53 files, 1.2 MB) | **Conditional** - budgets/trackers |
| `pptx` | Slide decks via pptxgenjs + OOXML editing, thumbnails, theme/validate scripts (58 files, 1.2 MB) | **Low-Conditional** - pitch decks |
| `doc-coauthoring` | 3-stage human-in-the-loop doc workflow: context dump, section brainstorming, fresh-agent reader test (16 KB, SKILL.md only) | **Low**; ideas only (unlicensed) |
| `canvas-design` | Write a "design philosophy" manifesto, then produce a poster/PDF/PNG; bundles 30+ OFL fonts (83 files, 5.4 MB) | **Low** - fonts only maybe |
| `algorithmic-art` | p5.js seeded generative-art sketches + interactive viewer (4 files, 60 KB) | **None** (p5.js, no video output) |
| `web-artifacts-builder` | Scaffold React 18 + Vite + Tailwind 3 + shadcn artifact via bash/pnpm; bundle to single HTML (5 files, 45 KB) | **None** - wrong stack, POSIX, old pins |
| `theme-factory` | 10 preset colour/font themes + showcase PDF for docs/decks/HTML (13 files, 141 KB) | **Low** - generic palettes |
| `slack-gif-creator` | Pillow/numpy GIF toolkit with Slack size limits and easing/frame helpers (7 files, 44 KB) | **None** - Remotion can render GIFs |
| `internal-comms` | Anthropic-style 3P updates, newsletters, FAQs, incident reports | **None** |
| `brand-guidelines` | Applies Anthropic's brand colours/typography | **None** - wrong brand |
| `discernment-nudge` | Appends 2-3 follow-up questions to substantive answers, once per conversation | **None** - noise in agent loops |
| `academy-guide` | Recommends Claude Academy courses for "how do I use Claude" questions | **None** |
| `claude-api` | Anthropic API/SDK reference (132 files, 3.1 MB; updated 22 Dec 2026) | **None** - conflicts with no-paid-API rule; huge always-on trigger |

## 4. The keepers in detail

### 4.1 `skill-creator` - highest value, needs runner surgery
- **Quality:** Strong. Teaches progressive disclosure, "pushy" trigger descriptions, `compatibility` field, why-based instructions, eval loop with with-skill vs baseline, objective assertions for verifiable outputs and qualitative review for subjective ones, variance/blind-comparison options. Companion agents (`grader.md`, `comparator.md`, `analyzer.md`) and `references/schemas.md` are reusable.
- **Dependencies:** Python 3; `quick_validate.py` needs PyYAML (present). Viewer is stdlib-only. **No Anthropic API key** for `claude -p` (uses Claude Code session auth) - but that CLI is not installed here.
- **Windows / OpenCode blockers:** `run_eval.py` imports `select` and calls `select.select([process.stdout], ...)` (POSIX-only; fails on Windows pipes) and creates `.claude/commands/` to invoke `claude -p`; `improve_description.py`/`run_loop.py` also shell out to `claude`. So the description optimiser and trigger eval harness are unusable as shipped here. `quick_validate.py`, `package_skill.py`, `aggregate_benchmark.py`, `generate_report.py`, `generate_review.py` (has `--static` for headless HTML) and the `agents/` prompts are portable.
- **Adaptation:** keep the methodology and portable scripts; replace the runner with OpenCode (`opencode run`) or subagent-based evals in our own thin wrapper. `quick_validate.py`'s allowed keys (`name, description, license, allowed-tools, metadata, compatibility`) are looser than OpenCode's (which only needs name/description and ignores the rest).

### 4.2 `webapp-testing` - small, directly reusable
- **Quality:** Concise 96-line skill; good decision tree (static vs dynamic, server already running?), "reconnaissance-then-action" (wait for `networkidle`, screenshot/DOM inspect, then act), and a genuinely handy `with_server.py` (starts N servers, polls ports, runs a command, terminates servers). 220 lines of Python, no exotic deps beyond Playwright.
- **Dependencies:** Python `playwright` (module present; `ms-playwright` browser cache is empty, so `python -m playwright install chromium` is a one-time ~150 MB download). Important: this Remotion repo already ships `playwright-core` as a devDep and uses it in `src/methods/{animation,cinematic,lemo}/renderer.ts` (`chromium.launch({ channel: "chrome" })`, installed Chrome) to step canvases frame by frame. For Studio/UI QA, prefer a small Node/TS harness on that existing dependency (no browser download, no second Python Playwright runtime); keep the Python recipe only as fallback.
- **Windows caveats:** `shell=True` works, but examples use `cd X && ...` (cmd.exe accepts `&&`); `process.terminate()` on Windows kills only the shell, not the Node child -> use `taskkill /T /F` or `psutil`. Port polling works. Not run.
- **Adaptation:** make this the core of a Filmcraft `studio-ui-qa` skill with our specific targets: `npm run dev` / Remotion Studio, the repo's `ui/` Vite app, 9:16 preview at fixed frames, save screenshots under `research/` or temp, assert zero console errors. Add the anti-slop UI checks from `frontend-design`/`anti-slop-audit`.

### 4.3 `frontend-design` - borrow the critique, not the verbosity
- **Quality:** 2026 rewrite (last touched 2026-09-03). Good, specific "tells of a generated page" list (cream/serif/terracotta, near-black + acid green, broadsheet, SaaS card kit, eyebrow labels, `->` arrows), typography rules, UI copy rules, and a two-pass plan-then-build workflow. Prompt-only; subjective; no scripts.
- **Use:** add a "UI/web" section to `anti-slop-audit` or create `ui-design-pass` that applies it to Studio, the `ui/` app, and HTML publish kits. Our current `anti-slop-audit` targets shot stills; none of our 12 skills covers web UI taste. Keep its own caveat: the brief's explicit direction wins.

### 4.4 `pdf` - useful for research inputs, thin the deps
- **Quality:** Broad practical guide: pypdf basic ops, pdfplumber tables, reportlab creation (with a useful warning about Unicode sub/superscripts in built-in fonts), poppler `pdftotext`/`pdfimages`, qpdf merge/split, OCR via pytesseract; plus `FORMS.md` and 9 form scripts. Scripts are simple and readable.
- **Dependencies:** `pypdf` and `PIL` present; `pdfplumber`, `reportlab`, `pdf2image` absent; poppler, qpdf, tesseract absent (Windows binary installs needed for those paths). pypdf pipelines work today after `pip install pdfplumber` only if tables are needed.
- **Use:** research PDF ingestion into fact ledger; maybe publish-kit PDF assembly. Narrow the description if installed so it does not trigger on every casual mention of "pdf".

### 4.5 `mcp-builder` - good reference, not needed for Film 003
- **Quality:** High; current (TS SDK v2 guide added 2026-10-28). Four-phase workflow, rich reference docs (streamable HTTP vs stdio, Zod/Pydantic schema design, annotations, pagination, error messages, evaluation rubric). `evaluation.py` drives a Claude model - ignore that file (paid API).
- **Use:** only when we want a local MCP server (e.g., wrap VoxCPM2, render queue, fact-ledger lookup, archive). Keep as reference, not an always-advertised skill.

### 4.6 Office trio `docx` / `xlsx` / `pptx` - strong content, heavy Windows port
- **Quality:** Impressively detailed and clearly battle-tested in Anthropic's runtime: docx-js gotchas, OOXML run-merging/comments/tracked changes, shared XSD validators (`scripts/office/validate.py`, pure Python with `defusedxml`), xlsx formula/recalc rules, pptxgenjs pitfalls and theme application. Recently rewritten (references "this runtime's LibreOffice", pptxgenjs theme scripts).
- **Reality gap:** all three assume packages "preinstalled - do not run pip install first" and a POSIX shell (`zip -d`, `rm -f`, `cd unpacked && zip ...`, `pdftoppm`, `pandoc`). None of the required pip/npm packages, LibreOffice, Pandoc or Poppler are installed here. `scripts/office/soffice.py` is Linux-specific (LD_PRELOAD shim, bare `soffice` on PATH), so the recalc/convert/render-QA flows fail on Windows without edits. Pure-Python validation and text scripts are the portable parts.
- **Use:** defer. Only pull in if Filmcraft actually produces a Word/Excel/PPT deliverable (budget sheet, sponsor one-pager/pitch deck). If so, install LibreOffice first and test; start with `xlsx` (budget/tracker), then `docx`; `pptx` least useful.

## 5. Concrete adopt / adapt list (Apache-2.0, keep `LICENSE.txt`, note changes, cite `anthropics/skills@719bc4d7`)

1. **Now - vendor `skill-creator` as a reference under `Filmcraft/skills/vendor/anthropic-skills/skill-creator/`** (or keep out of discovery via `opencode/autoinvoke: false`). Use its writing guide, `agents/*.md`, `references/schemas.md`, `scripts/quick_validate.py`, `package_skill.py`, `aggregate_benchmark.py`, `eval-viewer/generate_review.py --static`. Write our own OpenCode/Windows-safe description-eval runner or do subagent A/B evals; do not copy `run_eval.py`/`run_loop.py`/`improve_description.py` unmodified.
2. **Now - build `studio-ui-qa`** from `webapp-testing`'s patterns (server lifecycle + recon-then-act screenshot flow; attribution kept). Prefer reusing `playwright-core` + installed Chrome already wired into `src/methods/*/renderer.ts`; Python Playwright is the fallback but needs `python -m playwright install chromium`. Fix Windows process cleanup. First tests: Studio loads, timeline controls, 1080x1920 preview stills, `ui/` app routes, no console/page errors. Fresh value: we have no automated UI QA skill today.
3. **Now - borrow `frontend-design`** into `anti-slop-audit` (new web/UI section) or a small new `ui-design-pass` skill; keep the generic tells list and UI copy rules, drop the lengthy framing.
4. **Soon - vendor/adapt `pdf`** for research PDFs (trim trigger description to film research/PDF extraction; add `pdfplumber`). Leave poppler/qpdf/OCR paths documented as optional Windows installs.
5. **Later - `mcp-builder` reference only**, if a local MCP server becomes useful; strip `evaluation.py` and Claude model IDs before use.
6. **Defer - `docx`/`xlsx`/`pptx`** until a document deliverable is real; then mirror, adapt, and test scripts on Windows. Do not install all three speculatively.
7. **Optional - fonts:** take a few OFL font families from `canvas-design/canvas-fonts/` for publish-kit graphics, with their `-OFL.txt` files; skip the poster-philosophy skill. (5 MB if whole folder.)

## 6. Compatibility with OpenCode and our setup

- **OpenCode discovery** (docs checked 25 Dec 2026): global `~/.config/opencode/skills`, `~/.claude/skills`, `~/.agents/skills`; project `.opencode/skills`, `.claude/skills`, `.agents/skills`; plus a `skills` array in `opencode.json`. This Remotion project uses `.agents/skills` for 14 official Remotion skills; `.claude/skills` exists but is empty. Filmcraft's 12 skills live outside this repo. Easiest route: copy only selected folders into `Filmcraft/skills/vendor/anthropic-skills/<name>/SKILL.md` and reference that folder via the `skills` array (or copy to `.opencode/skills/`). IDs come from folder names; all 19 folders are already lowercase kebab-case and unique against our skills.
- **Frontmatter:** compatible. OpenCode uses `name`/`description` and ignores `license`/`compatibility`; V2 does not enforce name==dir. Relative paths in SKILL.md scripts resolve from the skill's base dir as the files expect. Descriptions count against context every model step, so a subset matters; installing `claude-api` alone adds a giant trigger string.
- **Overlap with our skills/vendor:** no overlap in film craft. Remotion skills (`.agents/skills`) and `skills/vendor/` (claude-animated-shorts, make-the-film, film-skills, earshot, humanizer, motion-design, etc.) own video/motion; this repo has **no video, audio, Three.js or Remotion skill at all**. Only `frontend-design` brushes against `anti-slop-audit`/`script-anti-slop` (UI and copy, complementary), and `pdf`/office skills complement `research-fact-ledger` (document inputs). `skill-creator` and `webapp-testing` fill real gaps (skill QA, UI QA): `playwright-core` is already a devDependency and drives installed Chrome inside three method renderers (`src/methods/{animation,cinematic,lemo}/renderer.ts`), so the browser automation dependency exists, but there is no UI QA harness or skill for Remotion Studio or the `ui/` app yet.

## 7. Ignore list (with reasons)

- **Do not install:** `claude-api` (paid-API docs, 3.1 MB, triggers on any Claude/Anthropic mention, would misfire constantly), `brand-guidelines` (Anthropic's brand - wrong identity and trademark risk), `academy-guide`, `internal-comms`, `discernment-nudge` (activation noise), `slack-gif-creator`, `theme-factory`, `web-artifacts-builder` (bash + pnpm -g, React 18/Tailwind 3/Parcel, claude.ai artifact output, duplicates our React 19/Vite 8/Tailwind 4 stack), `algorithmic-art` (p5.js, static sketches), `canvas-design` as a skill (manifesto style, 90% visual poster prompt; fonts only).
- **Read ideas only, do not copy:** `doc-coauthoring` (unlicensed; its "reader testing" idea is already covered by `skill-creator` evals and our review agents). `spec/` and `template/` add nothing over OpenCode docs.

## 8. Risks and caveats

- **Security: Low for read-only; Medium if scripts are run blindly.** No obfuscated code, no hooks, no auto-run, no exfiltration found. Network/install references are confined to docs and scripts (`web-artifacts-builder` runs `pnpm create vite`, `npm install -g pnpm`, Parcel installs; `mcp-builder` uses `npx`, pip, and a Claude API eval; `canvas-design` says "download fonts" - bundled fonts are local). `skill-creator` spawns `claude -p` subprocesses with session auth and edits project `.claude/commands/`. Office scripts ingest untrusted documents: the validators use `defusedxml` and explicit safe-extract helpers, but document-processing workflows still expand the attack surface; keep them out of default discovery unless needed.
- **Windows/portability risk:** covered above - `select` in skill-creator's eval runner, `claude` CLI absence, bash-only instructions and missing LibreOffice/Pandoc/Poppler/pip packages for Office skills, `soffice.py` Linux LD_PRELOAD shim, Python Playwright browser build absent (Node `playwright-core` + installed Chrome is already used in-repo and is the better route).
- **Trigger/context risk:** broad "whenever the user ..." descriptions (pdf, docx, xlsx, claude-api, discernment-nudge, academy-guide) will displace our film skills in OpenCode's advertised list and waste tokens. Narrow descriptions when adapting.
- **Licence hygiene:** keep per-skill `LICENSE.txt` and copyright lines, state modifications, do not use Anthropic marks; exclude `doc-coauthoring`. `canvas-design` fonts are OFL (attribution/licence file required if redistributed).
- **Quality caveat:** README itself labels these examples/demonstrations. Eval claims in `skill-creator` are process guidance, not published results; design-heavy skills are opinionated prompts. Treat them as strong starting material, verify on our machine.

## 9. Bottom line for Film 003

**Top borrows, in order:** (1) `skill-creator`'s authoring rules + grader/comparator/analyzer prompts + portable validator/benchmark/viewer scripts (rewrite the runner); (2) `webapp-testing`'s server-lifecycle + recon-then-act pattern, turned into a Filmcraft `studio-ui-qa` skill reusing the repo's existing `playwright-core` + installed Chrome; (3) `frontend-design`'s anti-default UI critique and copy rules for Studio, `ui/`, and publish pages; (4) `pdf` for reading research PDFs; (5) hold `mcp-builder` as a reference and `docx`/`xlsx`/`pptx` until a real document deliverable appears. Do not install the repo as a bundle, do not touch the Claude/Anthropic-branded or paid-API skills.

*Evidence: `README.md`, `LICENSE.txt` per skill, `.claude-plugin/marketplace.json`, `spec/agent-skills-spec.md`, `template/SKILL.md`, all 19 `skills/*/SKILL.md`, `skills/skill-creator/{SKILL.md,scripts/*,eval-viewer/*,agents/*}`, `skills/webapp-testing/{SKILL.md,scripts/with_server.py}`, `skills/frontend-design/SKILL.md`, `skills/pdf/{SKILL.md,scripts/*}`, `skills/{docx,xlsx,pptx}/SKILL.md` + `scripts/office/*`, `skills/mcp-builder/SKILL.md`, `skills/doc-coauthoring/SKILL.md`, `skills/canvas-design/canvas-fonts/*`; GitHub REST API `repos/anthropics/skills` + commits-per-path (rate-limited after 7 paths); https://opencode.ai/docs/skills/ (25 Dec 2026); local environment spot-check of Python packages and project `package.json`.*
