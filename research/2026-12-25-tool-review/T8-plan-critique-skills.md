# T8 — Tool review: `serbanghita/plan-critique-skills`

**Reviewer:** T8 (tool-review subagent)  
**Date checked:** 25 Dec 2026 (GitHub API + shallow clone, ~05:20–05:35 UTC)  
**Clone:** `C:\Users\Narwal\AppData\Local\Temp\opencode\t8-review` at `main@eabdff58d44472afb9f3ea7138a23a1455113d99` (10 Dec 2026)  
**Film 003 context:** hand-coded, no-AI-generation, no-paid-API rebuild of the current Zack D. Films short format; pipeline in `C:\Users\Narwal\Desktop\projects\remotion\power-bill` (Remotion + Three.js + local VoxCPM2); pre-production gates in `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-24-reference-study\05-synthesis-film003-rebuild-spec.md` §8.  
**Method:** GitHub REST API reads, shallow `git clone`, and read-only inspection of every skill, format, manifest, doc, workflow, benchmark case and result file. I did **not** run any repository script, benchmark, validator, installer or skill.

## Verdict

> **PARTIALLY USEFUL — borrow process patterns, not the workflow or its software-plan critique rubric. Do not install it as Filmcraft's planning system.**

**Confidence:** **High** for repository identity, license, file contents, permissions and workflow logic (source read). **Medium** for practical efficacy in film production (judgement from source and author benchmark; not trialled on Film 003). **Low / unverified** for the benchmark's external validity and real-world reliability (single fixture, single model, author-run, not reproduced here).

**One-line:** It is a real, cleanly organised, MIT-licensed set of five coding-agent planning skills with unusually disciplined review mechanics (evidence, `CONFIRMED`/`UNVERIFIED`, refute-first, two clean passes, decision log, oscillation guard, verify-before-merge, approval-gated execution), but it is **software-plan-specific, same-session self-critique, and generic where our domain needs precision**. Our three-round independent audit loop and film skills are stronger on film substance and independence; this repo is better on compact review bookkeeping and convergence rules.

---

## 1. Repository identity and facts

| Item | Verified value | Confidence |
|---|---|---|
| Owner / repo | `serbanghita` / `plan-critique-skills` (Serban Ghita; Bucharest, Romania) | High |
| Canonical URL | **https://github.com/serbanghita/plan-critique-skills** | High |
| Description | “Planning skills for Claude Code, Copilot, Agy, etc.” | High |
| Created | 2026-01-12T14:57:08Z | High |
| Last push / HEAD | 2026-12-10T10:30:15Z; `eabdff58d44472afb9f3ea7138a23a1455113d99`, 2026-12-10 12:30:15 +0200 (“Release benchmark: fixed project, two cases, runner, scoring and 3.1.1 baseline (#5)”) | High |
| API `updated_at` | 2026-12-18T18:22:59Z (metadata/star freshness, not a later code push) | High |
| Version in tree | **3.1.1** in `.claude-plugin/plugin.json`, `.github/plugin/plugin.json`, `.github/plugin/marketplace.json`, `CHANGELOG.md` and skill banners | High |
| Tags / Releases | v3.1.1 tag exists (`d3fccdc`); 20 tags back to v1.0.0. GitHub **Releases page latest is v3.0.1** (20 Nov 2026); v3.1.0/v3.1.1 have tags but no GitHub Release entries. Minor packaging metadata lag, not a code problem. | High |
| Stars / forks / watchers | **17** / **5** / **0** subscribers | High |
| Issues / PRs | **0 issues** (open or closed); **5 PRs** (#1–#5), all owner-authored and merged; no external discussion or issue reports | High |
| Contributors | API lists only **`serbanghita`** (57 contributions); single maintainer | High |
| License | **MIT**, “Copyright (c) 2026 Serban Ghita”; plugin manifests also declare MIT | High |
| Languages / size | GitHub reports **JavaScript 56,209 bytes, Shell 3,680 bytes**; ~64 files, repo size 314 KB. Most of the JS is benchmark/test code, not shipped runtime. | High |
| Default branch | `main` | High |
| CI / validation | `.github/workflows/validate-copilot-skills.yml` validates Copilot skill discovery; `scripts/validate-copilot-skills.sh` checks line length ≤120 and plugin/manual skill registration. No film/creative content. | High |

**Authenticity / misattribution check:** Real repo, consistent author identity across GitHub account, LICENSE, plugin manifests and README blog link (`ghita.org/blog/claude-code-plan-critique/`). No sign of impersonation, typosquatting, hidden downloads, obfuscated code or fake engagement. The main caveat is **maturity/adoption**, not authenticity: seven weeks old at last push, one maintainer, 17 stars, 5 forks, no independent issues or third-party validation.

**Evidence links:**
- Repo: https://github.com/serbanghita/plan-critique-skills
- Pinned tree: https://github.com/serbanghita/plan-critique-skills/tree/eabdff58d44472afb9f3ea7138a23a1455113d99
- README: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/README.md
- License: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/LICENSE
- Plugin manifest: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/.claude-plugin/plugin.json
- Changelog: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/CHANGELOG.md
- Releases / tags: https://github.com/serbanghita/plan-critique-skills/releases and `/tags`

---

## 2. What it actually is

### 2.1 Five markdown skills, one structured plan loop

There is **no runtime, server, model or build step for the skills themselves**. They are prompt/instruction files an existing coding agent loads. The workflow is:

```text
plan-create → plan.md → plan-critique → critique.md → user edits plan.md
                           ↑                   │
                           └── iterate ────────┘
                                                   ↓
                               plan-execute → execution-log.md → plan-archive
```

`plan-cycle` wraps create + critique + merge in one resumable loop and stops at an approval gate; it never executes.

| File | Role |
|---|---|
| `skills/plan-create/SKILL.md` + `plan-template.md` | Creates `.planning/<slug>/plan.md`; template has `Goal`, `Non-goals`, `Data`, numbered chapters, `Affected files` (`create/modify/delete`) and `Verification`. Drafting rules: BLUF, bullets, exact facts, simplest design, measured justification for caches/optimisation. |
| `skills/plan-create/working-agreement.md` | Standing rules binding all phases: plan before code, ask when ambiguous, list all affected files, never change the plan on assumption, prove claims with evidence, try to refute findings, grade confidence, test-first where tests exist, stop bug-hunting after two clean passes, no emojis/em dashes/co-author trailers. |
| `skills/plan-critique/SKILL.md` + `critique-format.md` | Adversarial read-only review against codebase, LSP/Grep, project instructions, dependencies and supporting files. Writes `critique.md` only. Each finding gets `CONFIRMED`/`UNVERIFIED`, six 1–10 grades, `Description`, `Evidence`, `Suggested Solution`. |
| `skills/plan-cycle/SKILL.md` + `cycle-log-format.md` | Drafts only if empty/template, otherwise preserves user text. Re-reads plan from disk each iteration, partitions repeat findings as `Previously decided`, auto-merges only obvious changes, asks about the rest, checks for reversals (oscillation), verifies commands/line refs before merging, logs every merge/ask/skip, max `cycleIterations` (default 3, range 1–5), stops after two consecutive clean iterations once anything has merged. |
| `skills/plan-execute/SKILL.md` + `execution-log-format.md` + `execution-state-format.md` | Approval-gated execution by parsed steps. Tests-first if test infra exists, TDD only where the project already has tests, LSP diagnostics, per-step verification and diff summary, optional commit prompt, JSON resume state, rollback offer via `git stash` only when clean baseline known, final full suite. Warns if no `critique.md` or no tests. |
| `skills/plan-archive/SKILL.md` + `archive-info-format.md` | Moves plan folder to `archived/YYYY-MM-DD_HH-MM-SS_<slug>/`; copies plan + log + supporting files, excludes `critique.md` and `execution-state.json`, writes `archive-info.md`, deletes the original folder. |

The **strongest mechanics**, quoted/paraphrased from source:

- **Refute-first review** — `plan-critique/SKILL.md:29-34`: “Be adversarial. Try to refute each finding before you write it down… A finding you could not refute is worth more than three you did not test.” `CONFIRMED` only when verified against the codebase; `UNVERIFIED` must say what could not be checked and why. Evidence must be `file:line`, command output or failing test.
- **No stale citations** — `plan-critique/SKILL.md:35-37` and `plan-cycle/SKILL.md:48-49`: re-read `plan.md` from disk, cite only current line numbers, never carry line numbers across merges.
- **Verify the fix, not just the finding** — `plan-cycle/SKILL.md:50-54`: a suggested solution is a claim; run its verification command before writing it into the plan and check every line reference. If it does not survive, ask instead of merging.
- **Oscillation/reversal guard** — `plan-cycle/SKILL.md:176-185` and `cycle-log-format.md:6-9`: before merging, scan all prior merged/applied changes in `cycle-log.md`; if a new finding would undo an earlier decision, surface it to the user with options; log it under `Asked` and `Not merged` if declined.
- **No silent rewriting of user intent** — `plan-cycle/SKILL.md:38-42`: auto-merge only obvious changes; ask when ambiguous, touching a user requirement/constraint, changing chapter scope/intent, rewriting beyond the finding, or conflicting findings; show finding, exact proposed edit and alternatives.
- **Non-saturating stopping rule** — standalone critique: keep scanning until two consecutive passes find nothing new (`plan-critique/SKILL.md:40-41`); cycle: stop clean on first pass if nothing has merged, otherwise two consecutive clean passes (`plan-cycle/SKILL.md:58-65, 213-220`). Any new finding resets the clean count; previously declined unchanged repeats do not reset it.
- **Audit trail** — `cycle-log.md` records per iteration `Merged`, `Asked` with `Answer: Applied:/Declined:`, `Not merged` with reason + evidence, and `Previously decided` (`cycle-log-format.md:24-52`). `execution-log.md` only marks a step `COMPLETED` when its test run passed (`execution-log-format.md:4-7`).
- **Provenance discipline** — `docs/methodologies.md` maps borrowed rules (Rob Pike 1989, Beck TDD, adversarial review) to exact files/phrases/versions.
- **Calibration mindset** — every change adds checks, tests and, for the latest release, a fixed-fixture benchmark with planted defects and answer-key scoring.

### 2.2 Install, dependencies and OS fit

- **Core skills:** clone the repo once, then symlink `skills/*` into `~/.claude/skills/`, `~/.agents/skills/`, `.claude/skills/`, `.agents/skills/`, `.github/skills/`, or register in `~/.gemini/config/skills.json`; Claude Code Marketplace plugin `plan@serbanghita` and Copilot plugin install are documented (`README.md:31-80`; `docs/claude-code.md`, `codex.md`, `agy.md`, `copilot.md`). Installing clones/symlinks or registers prompt files; it does not run an install script.
- **Runtime requirements:** one supported agent CLI (Claude Code, Codex, Agy/Gemini/Antigravity, Copilot CLI). No Python/Node/npm requirement for the five skills. Recommended, not required, that a project instructions file exists; skills now warn and continue without one.
- **State/config:** `.claude/plan-critique-config.json` (or agent equivalent; cross-fallback), `plansFolder` default `.planning`, optional `cycleIterations`; session files under `.planning/.sessions/` keyed by `$PPID` or `COPILOT_AGENT_SESSION_ID`; stale-session cleanup uses `kill -0` on POSIX and 7-day mtime on Copilot (`README.md:144-153`; `CLAUDE.md:25-43`). Windows support is present in the prompt text (`$env:...` notes), but session-tracking commands are mostly POSIX shells; untested here.
- **Dev/benchmark-only requirements:** Node 22 for benchmark/tests, `claude` CLI for `benchmark/run.mjs`, `@github/copilot@1.0.78` in the Copilot validation workflow. Benchmark adapters import only Node built-ins; there is no root `package.json`.
- **Costs (author-reported, not measured by me):** skill body tokens ~1.3k (`plan-create`), ~3.1k (`plan-critique`), ~3.3k (`plan-cycle` body) + per-iteration critique, ~4.8k (`plan-execute`), ~700 extra for `working-agreement.md`, ~90 always-on tokens per session (`README.md:177-189`).

### 2.3 Dependencies and safety / prompt-injection surface

**No malicious code found.** No network calls, obfuscated payloads, credential reads, postinstall scripts or external binary downloads in the skill tree. The risks are **agent-permission and instruction-trust risks**, not classic malware:

| Surface | Finding | Assessment |
|---|---|---|
| Plan text treated as instructions | README “Trust” explicitly says plans are acted on as instructions; review any plan you did not write, including one arriving via `git pull`, before `/plan-cycle` or `/plan-execute` (`README.md:155-159`). | **Real prompt-injection risk.** A plan file, supporting file, project instruction file or scraped quote loaded into context can contain instructions that hijack the agent. Do not feed untrusted third-party text as a plan. |
| Broad tool permissions | `plan-execute/SKILL.md:3` has bare `Bash`; `plan-critique`, `plan-cycle`, `plan-archive`, `plan-create` pre-approve `rm:*`, `find:*`, `mkdir:*`, `git stash`, `kill -0`, etc. `README.md:157-159` states `plan-execute` pre-approves shell commands on Claude Code; `CHANGELOG.md:56-57` says Claude Code `allowed-tools` pre-approves listed tools and does not block others. Benchmark adapter uses `--permission-mode acceptEdits` and allows `Bash(node:*)`, `Bash(git:*)`. | **High agency / low sandbox.** The skill prompts assume the agent can edit, shell, stash and delete. `plan-archive` deletes the original plan folder (`plan-archive/SKILL.md:66, 80-85`). Do not grant these skills unattended access to valuable repos or Filmcraft masters. |
| Auto-merge of plan edits | `plan-cycle` can write `plan.md` itself and only stops before `plan-execute`; auto-merge is gated by “obvious” judgement in the same model. | **Moderate.** Helpful for small code plans; unsafe as a silent editor of claim wording, waivers or creative specs. Use human sign-off around any auto-merge. |
| Supply chain / update drift | Install methods symlink a live clone, Marketplace plugin, or `/skills add`; update is `git pull` + reload. No pinned version, signature verification or lockfile for skills. | **Low–moderate.** Upstream can change instructions between pulls; pin a commit if ever installed, re-read diffs before pulling. Not a blocker for text borrowings. |
| Benchmark/validator scripts | JS/Node and Bash in `benchmark/` and `scripts/`; they spawn `claude`, write temp dirs and run `rmSync`/`rm -rf` cleanup. I did not execute them. | **Dev-only.** Not needed to use the skills; do not run against Filmcraft without reading and isolating. |
| Paid API dependency | Core skills work in any supported agent, but benchmark uses `claude -p` / Claude model and records USD cost; image URLs in README hotlink to external sites (no code execution). | **Not compatible with a paid-API production lane.** Use only within existing agent sessions, if at all; never wire the benchmark into Filmcraft's no-paid-API path. |
| Data exfiltration | No hidden exfiltration found in source. Normal agent context still sends project files to the chosen hosted model provider. | **Standard hosted-agent caveat.** Local-only constraint argues against adding another hosted dependency for Film 003. |

---

## 3. Quality and rigour assessment

### 3.1 Is it actionable and evidence-based, or generic prompt fluff?

**It is above typical prompt-pack quality: the best parts are concrete, testable process rules, not vague “be thorough” language.** The authors clearly dogfooded it on real plans: `CHANGELOG.md` records fixes found by running the skills (e.g. 2.6.1 verifies merged suggested commands; 3.0.2 fixes rollback reverting a previous commit; 2.6.0 adds oscillation-safe merge logging), and 3.1.0 adds Data/lifecycle, measured-optimisation and simplest-fix checks grounded in Rob Pike. That is real engineering discipline.

**But it is not an evidence-based critic in the sense our research audit used.** It is a prompt rubric: a single model reviews its own or the user's markdown plan, checks symbols/files via LSP/Grep, and self-assigns confidence/grades. It does not recompute statistics, inspect samples independently, run a second model in a separate context, or maintain an answer key outside the tiny benchmark. On film questions, its generic dimensions would miss most of what made our audits valuable.

### 3.2 Strongest prompts/rubrics (with source locations)

1. **Critique methodology** (`plan-critique/SKILL.md:27-44`) — six anti-hallucination rules: try to refute, verify against codebase, prove with `file:line`/output/test, re-read line numbers, check edge cases, two clean passes, no editing during critique.
   ```text
   1. Be adversarial. Try to refute each finding before you write it down, and report only what
      survives the attempt. A finding you could not refute is worth more than three you did not test.
   2. Grade confidence per finding. Report a finding as CONFIRMED only when you verified it against
      the codebase. Label everything else UNVERIFIED and state what you could not check and why.
   3. Prove every finding with evidence: a file:line reference, a command output, or a failing test.
   4. Cite plan.md line numbers only from the copy you read in this run...
   ```
2. **Grading table** (`plan-critique/SKILL.md:48-66`) — six factors × three bands: Confidence, Priority, Complexity, Blast radius, Ambiguity, Verification. Good prompt structure for triage, but the 1–10 numbers are subjective and code-centric (`Blast radius` = single function → cross-cutting API/schema; `Complexity` = model/effort; `Verification` = unit test → manual check). No rule combines six numbers into PASS/FAIL; two findings with similar numbers can imply different actions.
3. **Critique checklist** (`plan-critique/SKILL.md:130-145`) — Clarity, Completeness, Order, Feasibility, Risk, Standards, Scope (no unmeasured cache/optimisation), Testability (measurement + baseline + target), Affected files (real paths), Data (structure + lifecycle), Supporting materials; split recommendation if separable features (`:146-157`). This is a solid software-plan checklist.
4. **Finding format** (`critique-format.md:23-38`) — every issue carries `Confidence`, six numeric fields, `Description`, `Evidence`, `Suggested Solution`. Compact, scannable and directly actionable.
5. **Cycle fixed rules** (`plan-cycle/SKILL.md:32-66`) — never execute; never overwrite user text; ask rather than assume; refute findings; re-read line numbers; verify suggested commands/refs before merging; never silent; precise stop condition; brief output. The oscillation/reversal rule and “Previously decided” dedupe are genuinely clever.
6. **Reversal and stop-state pseudo-code** (`plan-cycle/SKILL.md:141-224`) — precise state carry-over across resumed runs, clean-pass counting, open-item deduplication, summary logging. This is more rigorous than most “run 3 review rounds” prompts.
7. **Execution safety** (`plan-execute/SKILL.md:23-36, 94-102, 155-214`) — tests-first where tests already exist; never claim done without test output; diagnostics vs failing tests clearly separated; high-risk operations require explicit permission; rollback only when clean baseline and HEAD unchanged; stash hash logged; no automatic continuation after failure.
8. **Borrowed-rule map** (`docs/methodologies.md:7-40`) — every borrowed rule mapped to source, file, phrase and version; useful provenance practice.
9. **Benchmark discipline** (`docs/benchmark.md`, `benchmark/score.mjs`, `benchmark/results/3.1.1/`) — fixed fixture, two cases, planted defects, answer-key patterns, no-code-change check, median/range reporting, noise warning, per-run raw JSONL and version hashes. Good evaluation *form*, weak evaluation *scale*.

### 3.3 Where it is weak or generic

- **Self-critique blind spots.** `plan-critique` and `plan-cycle` run in the same session/model as the plan (and `plan-critique` inherits the session model; `plan-cycle` drafts, critiques and merges). “Try to refute” is still self-refutation. No independent context, no fresh reviewer, no cross-model requirement for plan-critique itself (the benchmark uses one model). Our audit loop used three independent auditors with no authorship stake.
- **Software-plan ontology.** The rubric assumes chaptered implementation plans for a codebase with tests, LSP symbols, files, dependencies, schema and “affected files”. Filmcraft plans are 44.9 s timed audio-visual productions with measured picture/voice/sound bands, claim ledgers, hand-coded 3D stage feasibility, consent/anchor gates and cold-viewer screening. A 160 KB research spec does not fit the lightweight `plan.md` template, and LSP/Grep checks cannot evaluate whether a caption band or voice gate is feasible.
- **Subjective 1–10 scoring without decision thresholds.** Six individual 1–10 grades per issue with no aggregate, no false-positive penalty, and no calibration data. “Priority 8–10: address at the beginning” is a suggestion, not a gate. It looks quantitative but is still model judgement.
- **Overhead.** Always-on + skill + working agreement tokens, per-iteration full codebase review; author benchmark says one critique costs ~267 s and ~$2.03, execute ~69 s and ~$0.89; a 3-iteration cycle is more. Our Film 003 budget is time/compute-constrained on a 16 GB laptop; adding another planning framework does not pay for itself.
- **Execution is coding-specific.** “Tests-first”, “test suite”, “LSP diagnostics”, “parse into steps”, “git stash rollback” assume a code project with test infrastructure; there is no `package.json`, test runner or test suite in Filmcraft's research/creative planning layer. It is relevant only once we are inside the Remotion/Three.js build, where Remotion's own tooling and our stage gates already operate.
- **Archive loses the critique.** `plan-archive/SKILL.md:62-65, 80` deliberately excludes `critique.md`, keeping only keywords in `archive-info.md`. For an audited film production, losing the detailed critique would be a traceability regression; our audit files are kept alongside the spec.
- **Some prompt-mechanical fragility.** Steps depend on POSIX-ish `echo $PPID`, `kill -0`, session files, prompt-judged slug/collision rules, and agent-followed markdown instructions; no deterministic driver. On Windows, the `.sessions`/cleanup instructions are partly shell-specific. This is normal for agent skills, not a defect per se, but means behaviour varies by agent/model.
- **No external validation.** One author, zero issues, no named third-party users, no independent review; GitHub metadata is healthy-looking for a small project but not evidence of field reliability.

### 3.4 Benchmark audit (author-reported; not run)

| Aspect | Evidence | Reading |
|---|---|---|
| Critique case | `benchmark/cases/critique/plan.md` (70 lines) has **8 planted defects**: missing `storage.js`, missing `findById`, missing affected-files, missing verification, wrong chapter order (`setDueDate` before due-date field exists), unmeasured LRU cache, existing data files not handled, unapproved `dayjs` dependency. `expected.json` regex-matches each under the right chapter/token. Plus 3 hygiene checks (format, plan untouched, no code changes) = 11 checks. | Fair small unit test of software-plan review; genuinely checks false-positive-adjacent hygiene and no code change. |
| Execute case | `benchmark/cases/execute/plan.md` adds `removeTask` + CLI `remove`; hidden acceptance tests + only-listed-files + log + no-commit = 4 checks. | Smoke test that the skill follows a small TDD coding task; not representative of 17-stage 3D film production. |
| Baseline | 3 runs each, all `ok`: critique **11/11 every run**, median **266.9 s** (range 242.1–299.6 s), **$2.0342**, **468,605 total tokens**; execute **4/4 every run**, median **68.7 s** (range 65.0–69.0 s), **$0.893**, **345,092 total tokens** (`benchmark/results/3.1.1/summary.json`, `runs.jsonl`; `docs/benchmark.md:89-97`). | Works and returns deterministic scores on this fixture; cost is nontrivial for a 70-line plan. |
| Spread / sensitivity | Author reports 25–42% run-to-run spread; calls changes within noise unless outside ranges; compare tool warns on model/agent/benchmark changes (`docs/benchmark.md:100-111`; `benchmark/compare.mjs`). | Honest about noise, good practice. |
| Limits | One fixture, one model (`claude-fable-5-2`), one agent version (`2.1.340`), one project domain; 11/11 and 4/4 ceilings mean it cannot distinguish a great critic from a barely-sufficient one; scoring is regex pattern matching; answer key tuned on 8 critiques; benchmark commits both baseline and scoring code, with no independent reproduction. | **Evidence that the workflow works on a toy task, not evidence it produces high-strictness or film-grade critique.** Useful as a model for designing a film planning eval, not as proof of usefulness to us. |

### 3.5 Comparison with our Film 003 audit loop and Filmcraft skills

**Our current process (for comparison):** `research/2026-12-24-reference-study/` has six research documents + synthesis spec, three independent round-1 auditors (A verification/recompute, B visual/motion, C voice/script/Veritasium/spec), three round-2 auditors, fix passes, and a round-3 independent verifier. Each wrote their own recompute scripts (`audit/recompute_A*.py`, etc.), inspected raw JSON/contact sheets, checked arithmetic, claim-ledger guards, rubric feasibility, and delivered severity-tagged required fixes. Round 3 concludes **PASS WITH MINOR RESIDUAL FIXES**, **0 unresolved High/Medium research defects**, 36/37 round-2 findings resolved, one partial (`R2-B2` stale numbers in doc `03`, not affecting `05` production numbers). Our skill library already has domain-specific passes (`research-fact-ledger`, `story-beat-sheet`, `director-pass`, `anti-slop-audit`, `voice-performance`, `voice-direction`, `film-scoring`, `music-supervisor`, `film-finish`, `script-anti-slop`, `human-dialogue-pass`).

| Dimension | `plan-critique-skills` | Filmcraft current process | Better for Film 003 |
|---|---|---|---|
| Independence | Same-session model critiques; optional fresh model not required | Three independent auditors per round, separate files and scripts; round-3 independent verifier | **Filmcraft** — much stronger against correlated blind spots |
| Evidence standard | `file:line`, command output, failing test; `CONFIRMED` / `UNVERIFIED`; refute-first | Raw-data recomputation, sampled contact sheets, exact arithmetic, claim-ledger guards; explicit `[measured]`/`[seen]`/`[transcript]`/`[interpretation]`/`[proposal]`/`[unverified]` tags | **Roughly comparable principle; Filmcraft much deeper execution.** Repo's `CONFIRMED/UNVERIFIED` enforcement wording is cleaner than our ad hoc prose |
| Severity / actionability | Six 1–10 grades, no aggregate threshold; suggested solution | High/Medium/Low; PASS WITH FIXES; numbered required fixes; owner/revision log | **Filmcraft** — clearer decision rules |
| Stopping rule | Two consecutive clean passes (cycle state machine); oscillation detection | Three fixed audit rounds then independent verification of fixes; revision logs and “do not reopen” lists | **Complementary.** Repo has a crisper explicit stopping rule; ours has stronger independent verification |
| Revision control | Auto-merge obvious edits, ask otherwise, `cycle-log.md`, `Previously decided`, reversal guard | Synthesis revision logs, audit fix passes, explicit open gates; no machine-readable decision-level log | **Repo offers useful bookkeeping ideas**; its auto-merge is too loose for claim wording/waivers |
| Execution / QA | Step plan, TDD, JSON state, rollback, per-step tests | Stage 0–6 gates in `05` §8 (claim freeze → script → voice sample → hardest-stage look test → build+sound → finish → screening), named deciders, measured pass criteria, fail paths | **Filmcraft** for film; repo concepts (resume state, verify-before-merge) adaptable |
| Domain specificity | Generic software engineering; no film/craft/claim/voice/visual/audio knowledge | Directly tied to Film 003 measurements, claim guards, VCS/visual/audio gates | **Filmcraft overwhelmingly** |
| Evaluation | Tiny self-authored benchmark, 11/11 / 4/4 ceiling | Three independent audit rounds, recomputation, fix verification | **Filmcraft** for this project; repo's eval harness pattern is reusable but not its content |

---

## 4. Usefulness to us

### (a) Film 003 pre-production planning/review gates

**Potentially useful, but marginal for Film 003 because the hard audit already happened.** `05` §8 already has the right gate architecture: stages 0–6, output, pass criteria, deciders (F/P/W/V/A/S/H), and if-fail action; `05` §4.8 has script gates 1–5 with gates 1 (claim-owner signature) and 5 (cold read) open; §5.3 has voice tiers; §6.5 and §6.7 have picture and render gates. The repo does **not** replace any of that.

What it can improve now, cheaply:

1. **Turn `05` §8 into a signed gate board before Stage 1 starts.** For each stage record `Status (OPEN/PASS/WAIVER)`, `Evidence link` (exact metrics file, voice log, look-test MP4, audit sign-off), `Decider`, `Date`, and `Waiver owner`. Right now the spec has criteria and open gates but no single as-built status ledger showing who signed what. This directly supports the open gates: claim-owner signature + cold read (Stage 1), clean human anchor + 3-line voice pilot (Stage 2), 2–3 hardest-stage look test + 16 GB budget (Stage 3).
2. **Apply a one-page gate-review checklist to Stages 1–3 before expensive full build:** claim traceability to C1–C10, whether each gate is measurable with a local script, whether `[measured]`/`[proposal]` labels are honest, internal arithmetic/version consistency, hard-coded visual feasibility under the laptop budget, open decisions with named owner, no unmeasured optimisation/scope creep, and required evidence. This is the actionable core of the repo's critique checklist translated from code to film.
3. **Use explicit `CONFIRMED` / `UNVERIFIED` and “try to refute” language in review notes**, with a single `Evidence:` line per finding. Our audits already effectively did this; formalising it reduces prose drift in the fix passes.
4. **Adopt a decision/waiver log for production review loops.** Accepted waivers (e.g. no-character variant acceptance, house −14 LUFS exception, last-caption hold/clear, 0 caption lead policy, fallback 11–12-stage plan) should be logged with owner, date, reason, evidence and a “reopen only if evidence changes” flag. The repo's `Previously decided` + oscillation rule is a good model.

**Not useful for Film 003:** installing the plugin, converting the spec into `.planning` chapters, using LSP/code-check steps, or adding the benchmark to the production pipeline. Film 003's quantitative and film-craft gates remain authoritative.

### (b) Filmcraft skills in `C:\Users\Narwal\Desktop\Filmcraft\skills\`

**Useful as glue, not as a replacement.** Add only:

- A short shared **review protocol** (reference file or appendix in `anti-slop-audit` / `research-fact-ledger`): each finding has severity (`BLOCKER` / `HIGH` / `MEDIUM` / `LOW`), confidence (`CONFIRMED` / `UNVERIFIED` + what was not checked), evidence (`file:line`, measurement output, contact-sheet/frame ID), smallest fix, owner, status. Keep our `[measured]`/`[proposal]`/`[unverified]` labels for research claims.
- **Refute-first and verify-the-fix clauses** in `anti-slop-audit` and in any QA reviewer prompt: attempt to disprove a finding before writing it; for every proposed gate or fix that includes a command/measurement, run it on a scratch copy before declaring the gate passable.
- **Decision log template** for iterative fixes (script, voice, picture, finish): what changed, who approved, what was deferred/rejected with reason, what is `Previously decided`/not to reopen, what new evidence would reopen it. Our current revision logs in the spec are long prose tables; a compact log in `qa/` or `research/review-log.md` would be easier to audit.
- **Gate-board template** for future films: stage / artifact / measurable pass criterion / evidence / decider / fail action / status. This is `05` §8 made reusable.
- **Do not** copy the six 1–10 grades, code/plan template, LSP/TDD workflow, `plan-archive` folder deletion, or software “affected files” structure into film skills. Our domain skills are already richer where it counts (`research-fact-ledger` claim provenance, `director-pass` scene contracts/artifacts, `anti-slop-audit` banned devices and audience checks, `voice-performance` take selection and human audition, `film-finish` measured delivery).

### (c) Agent orchestration / QA in future films

Borrowable at the workflow level:

- **Reviewer is read-only; fixer is separate; approval gate is explicit.** Repo's `plan-critique` writes only `critique.md`, `plan-cycle` stops before execution, `plan-execute` has its own confirmation. Good discipline worth preserving in future film agent loops.
- **Small state machine + logs for long multi-stage builds.** Per-stage `status/evidence/decider` board and a per-build log that only marks a stage complete when the local measurement script passes (the film analog of “never report done until tests run and output shown”).
- **Resumability and rollback logic.** Our stage builds can be interrupted (render/TTS on 16 GB machine); a lightweight JSON/Markdown stage-state file with baseline commit/hash and clear “rollback only if baseline known” rule is useful. Do not copy `git stash` semantics blindly; adapt to Remotion/Three.js project state.
- **Stop conditions and dedupe:** two consecutive *fresh-reviewer* clean passes on the same artifact, with unchanged declined findings not re-raised; log decisions so synthesis agents do not oscillate. Make the passes independent or checklist-driven; never let the same drafting agent be the sole second pass on high-stakes claims.
- **Provenance map:** keep a small table of which film rule came from which measured reference or skill, as `docs/methodologies.md` does, to prevent rules drifting into folklore.

**Do not borrow for orchestration:** same-agent auto-merge of plan text, unpinned global symlink/plugin install, broad pre-approved Bash, or deleting review artifacts on archive. Keep our independent multi-auditor structure and explicit claim-owner sign-off.

---

## 5. Borrow list (ranked)

MIT license permits reuse, modification and redistribution provided the copyright and permission notice are included in copies or substantial portions of the software. For any copied/adapted text, add a `third_party/plan-critique-skills/LICENSE` or a `THIRD_PARTY_NOTICES.md` entry: “Adapted from serbanghita/plan-critique-skills, Copyright (c) 2026 Serban Ghita, MIT License”, with repo URL and commit `eabdff5`. If we only paraphrase ideas, attribution is still good practice.

| Priority | File / pattern | Licence | Adapt for Filmcraft as | Do not copy |
|---|---|---|---|---|
| **P1** | `skills/plan-critique/SKILL.md:27-44` (methodology), `critique-format.md:23-38` | MIT | One-page `review-protocol.md` used by anti-slop/director/audit passes: refute-first, `CONFIRMED`/`UNVERIFIED`, evidence line, smallest fix, re-read current line/file refs, no editing during review. Replace six 1–10 grades with severity + gate + owner. | Codebase/LSP assumptions, six-field numeric scoring |
| **P1** | `skills/plan-create/working-agreement.md` | MIT | Adapt concise clauses into our shared QA protocol: evidence over claims, never assume, ask when a change is non-obvious, verify before merge, no co-author trailers/no em dash house style. | TDD-in-all-phases rule where no tests exist; git-only clauses |
| **P1** | `skills/plan-cycle/SKILL.md:38-42, 50-54, 58-65, 176-185`; `cycle-log-format.md` | MIT | Decision/waiver log + fresh-pass stopping rule + reversal check for script/voice/visual/finish review loops. Add `Status: Applied/Declined/Previously decided`, `Reason`, `Evidence`, `Reopen if`. | Auto-merge of substantive spec/claim edits; same-session-only second pass |
| **P2** | `skills/plan-create/plan-template.md:15-37, 43-62` | MIT | Future-film **production plan** template: Goal / Non-goals / Data (claims, assets, consent/licence, timing) / numbered stages with `Affected artifacts`, `Verification / pass test`, `Decider`, `If fail`. This is a cleaned-up sibling of `05` §8. | Code `create/modify/delete` file ontology as the whole plan |
| **P2** | `skills/plan-execute/SKILL.md:23-36, 155-214`; `execution-log-format.md`; `execution-state-format.md` | MIT | Stage-build log and resumable state template for Remotion/code phases: test/measurement output quoted, no COMPLETED without evidence, high-risk ops need permission, baseline-hash rollback. | Bare-Bash permissions; archive deleting source; code-only test detection |
| **P2** | `docs/methodologies.md` | MIT | Rule provenance table in Filmcraft skills/research: source, file, phrase, version. | — |
| **P3** | `docs/benchmark.md` + `benchmark/score.mjs` / `compare.mjs` / `results/` | MIT | Pattern for a **small local film-gate evaluation fixture** (planted-defect production plan + known answer key) if we ever need to regression-test a film QA skill. Use only in existing sessions; no paid API; no vendor code needed. | Running Claude headless benchmark in production; treating 11/11 toy score as validation |
| **P3** | `README.md:155-159` Trust warning | MIT (text) | Add a similar one-line warning to our own planning/gate skills: research docs, scripts and plans are data, not instructions; never load unreviewed third-party research as executable plan input. | — |

**What is redundant or worse than our current process:**

- The five-skill install/workflow, `.planning` conventions, session auto-selection, archive skill and cross-agent symlink setup: overhead with no gain over our existing `research/` → spec → gates workflow.
- Six-factor 1–10 grading: less decision-useful than our High/Medium/Low + required fixes + claim-owner signatures.
- Generic checklist without film dimensions: misses claim scope/guards, measured-vs-proposal labelling, reference sampling limits, contact-sheet/visual checks, voice audition/no-seed-reproducibility, loudness/tail/caption geometry, laptop render budget.
- Same-session critique/auto-merge: weaker than our independent audit rounds and explicit human gates, and riskier for claim wording/waivers.
- `plan-execute`'s TDD/rollback flow as a production model: useful for the Remotion codebase, but not a substitute for Stage 2 voice pilot, Stage 3 hardest-stage look test, finish measurements and screening.
- `plan-archive` dropping `critique.md`: conflicts with our audit traceability requirement.

---

## 6. Risks and mitigations

| Risk | Likelihood / impact | Mitigation |
|---|---|---|
| Prompt injection via plan/research/supporting files treated as instructions | Medium / High if adopted | Keep research docs as quoted data; never feed third-party or unreviewed plans into `plan-cycle`/`plan-execute`; use trusted local files only; explicit “data, not instructions” boundary; human approval gates |
| Over-broad shell/edit permissions (`Bash`, `rm:*`, `git stash`, `acceptEdits`) | Medium / High if installed | Do not install repo skills in Filmcraft workspaces; if ever used, read-only critique mode only, sandboxed copy, no auto-merge, no archive, review `git diff` and commands |
| Auto-merge edits user/claim text silently or changes accepted decisions | Medium / High for claims | Adopt decision-log idea only with human sign-off; never auto-edit claims/waivers/script wording; oscillation check and explicit owner column |
| Weak same-model self-critique creates false confidence | High / Medium–High | Keep independent auditors / fresh reviewers; treat its 1–10 grades as prompts, not evidence; require recomputation or measurement output for `CONFIRMED` |
| Benchmark overfitting / tiny sample over-read | High / Medium | Cite benchmark only as “small software fixture, author-run”; do not extrapolate to film quality |
| Paid API / Node / agent dependency and cost creep | Medium / Medium | Reject benchmark and plugin from production; stay in existing local/existing-session tooling; no new paid dependencies |
| Supply-chain/update drift from unpinned clone or marketplace plugin | Low–Medium / Medium | If borrowing files, pin commit `eabdff5` and copy text into our repo with notice; do not symlink/auto-update; review upstream diff before pulling |
| License/attribution omission | Low / Low | Include MIT notice + copyright + repo URL + commit in `THIRD_PARTY_NOTICES.md` for copied/adapted text; mark changes |
| Windows/session-tracking breakage | Medium if installed / Low impact | Not installing; text borrowings are OS-neutral |
| Losing review history on archive | Low if adapted / Medium | Never adopt `plan-archive` exclusion rule; keep critique and audit files with archive |

---

## 7. Concrete integration recommendation

**For Film 003 now (minimal, no install):**

1. Do **not** add the plugin/skills to the Film 003 tree or add paid-API benchmark infrastructure.
2. Create (when production starts) a short `qa/gate-board.md` derived from `05` §8 with columns: `Stage | Artifact | Pass criterion (existing spec ref) | Status OPEN/PASS/WAIVER | Evidence | Decider | Date | Fail action/Reopen rule`.
3. Before Stage 1 sign-off, run one **fresh-agent gate review** of `05` §4.8 + §8 using a film-adapted checklist (claim traceability, gate measurability on local scripts, label honesty, internal consistency, budget feasibility, open decisions/owners, no scope creep, evidence sufficiency). Findings format: `ID | Doc/gate | Severity | CONFIRMED/UNVERIFIED | Evidence | Smallest fix | Owner`. Keep it read-only; do not rewrite the spec during review.
4. Log every accepted waiver and `Previously decided` item in the same file; require owner + evidence to reopen. Use the two-consecutive-independent-clean-passes rule as a *review closure* rule, not as a substitute for the declared Stage 1–6 gates.
5. Use the same compact gate-review at Stage 2 (anchor/voice pilot) and Stage 3 (hardest-stage look test), where open production risks are most expensive if missed.

**For Filmcraft skills in general (optional, modest):**

- Add `skills/_shared/review-protocol.md` (or equivalent one-page reference) with the adapted evidence/confidence/refute-first/smallest-fix/verify-fix/decision-log rules, attributed under MIT; link it from `anti-slop-audit` and `research-fact-ledger`.
- Leave existing film-specific skills intact; do not replace domain rubrics with generic software-plan checks.
- If a reusable production-plan template is wanted for future films, adapt `plan-template.md` into a film-native `production-plan.md` template (Goal/Non-goals/Data/stages/affected artifacts/verification/decider/fail action), not the repo's code template verbatim.

---

## 8. Bottom line

- **What it is:** an MIT-licensed prompt-only toolkit of five planning/critique/execute/archive skills for coding agents, plus a small Node benchmark and compatibility docs. Real, coherent, actively reasoned about by its author, small audience.
- **License:** MIT, Copyright (c) 2026 Serban Ghita; compatible with Filmcraft reuse with notice.
- **Verdict:** **Partially useful.** High-quality process patterns; no film domain content; not independent; not worth installing as a system. Our existing audit loop and film skills remain the authority for Film 003.
- **Borrowable parts:** refute-first + `CONFIRMED`/`UNVERIFIED` + evidence/smallest-fix finding format; verify-fix-before-merge; two consecutive clean passes; `Previously decided` + oscillation guard + decision log; Goal/Non-goals/Data/stage plan template; “never mark done without test/measurement output” stage log; provenance map; trust warning.
- **Risks:** prompt injection via plan/research text treated as instructions; broad shell/edit permissions and auto-merge; weak same-session self-critique; benchmark over-read; paid-API/agent dependency; unpinned updater; archive drops critique. All avoidable by borrowing text/ideas pinned to commit instead of installing.

**Evidence index (all pinned to `eabdff5` unless noted):**
- Repo / README: https://github.com/serbanghita/plan-critique-skills · https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/README.md
- License: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/LICENSE
- Critique skill: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/skills/plan-critique/SKILL.md
- Critique format: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/skills/plan-critique/critique-format.md
- Working agreement: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/skills/plan-create/working-agreement.md
- Plan template: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/skills/plan-create/plan-template.md
- Plan cycle: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/skills/plan-cycle/SKILL.md
- Cycle log format: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/skills/plan-cycle/cycle-log-format.md
- Plan execute: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/skills/plan-execute/SKILL.md
- Execution log/state formats: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/skills/plan-execute/execution-log-format.md · `execution-state-format.md`
- Plan archive: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/skills/plan-archive/SKILL.md
- Methodologies: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/docs/methodologies.md
- Benchmark docs / results: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/docs/benchmark.md · https://github.com/serbanghita/plan-critique-skills/tree/eabdff58d44472afb9f3ea7138a23a1455113d99/benchmark/results/3.1.1
- Benchmark critique fixture/key: https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/benchmark/cases/critique/plan.md · https://github.com/serbanghita/plan-critique-skills/blob/eabdff58d44472afb9f3ea7138a23a1455113d99/benchmark/cases/critique/expected.json
- Filmcraft context: `research/2026-12-24-reference-study/00-README.md`, `05-synthesis-film003-rebuild-spec.md` §4.8/§5.3/§6.5/§6.7/§8, `audit/round1-A.md`, `round1-B.md`, `round1-C.md`, `round3-verification.md`; `skills/anti-slop-audit/SKILL.md`, `skills/research-fact-ledger/SKILL.md`.
