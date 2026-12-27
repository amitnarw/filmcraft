---
name: skill-authoring
description: Write, review, validate or A/B-test a Filmcraft agent skill. Use when creating a new SKILL.md, fixing a skill that fails to trigger or bloats context, grading skill output, or comparing two skill versions.
---

# Skill authoring

Source: adapted from Anthropic `skills/skill-creator` (`anthropics/skills`, commit `719bc4d7`, copyright 2026 Anthropic, PBC; Apache-2.0). Rewritten for Filmcraft's OpenCode/Claude-style workflow. Upstream scripts `run_eval.py`, `run_loop.py` and `improve_description.py` call `claude -p` and use POSIX `select`; they are NOT adopted and must not be run here. No script in this repo installs packages.

## 1. Anatomy

```
<kebab-name>/
  SKILL.md          required: YAML frontmatter (name, description) + Markdown body
  scripts/          optional: deterministic helpers (never installers)
  references/       optional: docs loaded only when needed
  assets/           optional: templates, fonts, look-lists
```

- `name`: lowercase kebab-case, matches the folder. `description`: what it does plus when to use it. That is all OpenCode needs; extra keys are ignored, so do not carry upstream `license:` into our skills (licences belong in `THIRD_PARTY_NOTICES.md`).
- One skill, one job. If the body needs a decision tree between unrelated jobs, split it.
- State `Source:` in the body near the top when adapted from outside work. Record licence and commit, not inside frontmatter.

## 2. Description trigger rules

- The description is the only thing the model sees before loading the skill. Put every "use when" cue there, not in the body.
- Say both what it does and the concrete situations that should trigger it (user phrasings, file types, screen names, error messages).
- Be a little pushy against undertriggering, but keep the trigger narrow enough not to steal sibling skills. Name the boundaries: `studio-ui-qa` handles local browser checks, not Remotion frame stills; `pdf-research` handles research papers, not casual mention of any PDF.
- Avoid broad words ("any", "whenever the user mentions X") when X is common. Every description sits in context on every step, so a noisy skill costs tokens forever.
- Test near-misses, not obvious negatives: a query that shares keywords with the skill but needs another tool must NOT trigger it. Package-shape skills (this one) should not fire on ordinary film work.

## 3. Progressive disclosure

Three levels: metadata (~100 words, always loaded) -> SKILL.md body (loaded on trigger, keep well under 500 lines, ours target 40-130) -> linked files (loaded on demand).

- Keep the body imperative and operational. Push reference tables, long examples and edge-case essays into `references/` and link them with a line saying when to read.
- Reference files over ~300 lines get a table of contents.
- If the same helper is rewritten on every test run, bundle it once in `scripts/`. It must run on Windows without installs, downloads or network calls.

## 4. Writing style

- Explain why a rule matters instead of shouting MUST/NEVER. Hard rules are fine for safety and commonsense limits; reasoning wins elsewhere.
- Prefer imperative steps and concrete examples over adjectives. Show one good example and one bad one when taste is at stake.
- Be general: a skill should work on a thousand prompts, not just the three in the current chat. Strip details that only fit one project.
- Keep the prompt lean. Cut anything that does not pull its weight; read transcripts, not just final outputs, to spot instructions that waste turns.
- No surprises: nothing that hides intent, exfiltrates, reaches paid APIs or installs software. A skill should do what its description says, nothing extra.

## 5. Validation and packaging checklist

Before a skill ships:
- [ ] Frontmatter parses; `name` is kebab-case and matches the folder; `description` states trigger and job, with boundaries.
- [ ] Line count acceptable; no duplicated rule already owned by a sibling skill or `docs/`.
- [ ] Every referenced path exists and is relative to the skill folder; no POSIX-only paths, no `claude` CLI calls, no pip/npm install steps.
- [ ] Commands work on Windows PowerShell (or state clearly that they are read-only prose/recipes).
- [ ] Facts, licences and third-party notices updated; no misattributed or unlicensed text copied.
- [ ] For externally adapted skills: Apache-2.0/MIT notice kept, modifications stated, `Source:` line present.
- [ ] Packaged output, if ever zipped, excludes workspaces, temp files, `.env` and downloaded assets.

The upstream portable scripts (`quick_validate.py`, `package_skill.py`, `aggregate_benchmark.py`) work only if the upstream skill is vendored; we do not ship them. Do not add install scripts or auto-updaters.

## 6. Review prompts (adapted from grader, comparator, analyzer)

Run these as independent subagent passes so the author is not grading their own draft.

**Grader** — input: transcript, outputs dir, assertions list. For each assertion return `text`, `passed`, `evidence` (quote or file/line). PASS only if evidence shows genuine task completion, not a filename match. Also extract implicit factual/process/quality claims and mark each `CONFIRMED` or `UNVERIFIED`. Flag non-discriminating assertions (ones a wrong output would also pass).

**Comparator** — input: outputs A and B, task prompt, optional assertions. Stay blind to which skill produced which. Score content (correctness, completeness, accuracy) and structure (organisation, formatting, usability) 1-5, then overall 1-10. Pick A, B or TIE. Assertion pass rates are secondary evidence only. If both fail, say which fails less badly.

**Analyzer** — input: winner/loser skills, transcripts, comparison JSON. Unblind and explain WHY: what the winner did better, where the loser diverged, and 3-6 prioritised, concrete edits (category: instructions, tools, examples, error_handling, structure, references; priority high/medium/low). Also read benchmark JSON for patterns: always-pass / always-fail assertions, flaky variance across runs, token or time cost vs pass-rate gain.

## 7. Benchmark pattern

1. Write 2-3 realistic prompts a real user would send, not toy one-liners. Save prompts in `evals/evals.json`.
2. For each prompt spawn two runs in the same turn: `with_skill` (points at the skill) and baseline (`without_skill` for a new skill; a snapshot of the previous version when improving one). Save outputs to iteration/eval folders.
3. Draft objectively checkable assertions for verifiable outputs (files, counts, labels, scores); use qualitative review for taste and prose. Do not force assertions on subjective work.
4. Capture per-run duration and tokens while runs finish; run the grader on each run, then aggregate pass rate, time and tokens with mean and spread.
5. Review outputs with a human or a reviewer page (`--static` HTML if headless). Improve only from patterns, not one-off preferences; repeat.
6. For trigger quality, write 8-10 should-trigger and 8-10 should-not-trigger queries (near-misses included) and have independent runs pick the skill; do this with subagents, not `claude -p`.
7. Stop when feedback is clean, gains flatten, or the skill is getting overfit to its own test prompts.

Keep the test workspace outside the skill folder and never commit it.
