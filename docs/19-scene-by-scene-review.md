# 19 — Scene-by-scene review workflow (owner decision, 27 Dec 2026)

**Status:** canonical working rule for every new Contact Sheet film from the renumbered **Film 002** onward, and for any not-yet-uploaded film where feasible.  
**Supersedes:** the whole-film-first pattern (build and render the entire film, then let the owner review the full cut) where it conflicts with this workflow.  
**Companions:** [`18-film004-shortform-playbook.md`](18-film004-shortform-playbook.md) (format/sound/voice/metadata), `skills/ordinary-mystery-short/SKILL.md`, `templates/scene-review/`, and [`research/2026-12-26-film004-shortform/README.md`](../research/2026-12-26-film004-shortform/README.md) §14.

---

## 1. Why this rule exists

Film 002 was first built whole-film-first. Reviewing the complete cut exposed problems that had been cheap to fix earlier: label pills that looked AI-generated, a missing “weird/unexpected” opening beat, a caption/label timing contradiction and audible cabin hiss. Each required a full re-render or re-mix after the fact.

The owner’s decision (27 Dec 2026): **do not build the whole film and then review the whole film. Split the film into scene blocks, build one scene at a time, and have the owner check each scene before the next one is built.**

The goal is faster feedback, fewer full re-renders, higher quality and owner control over the “weird/unexpected” idea and visual taste at the scene level.

---

## 2. The rule

1. **Lock the global kit first** (before any scene is built):
   - the one-idea script, ≤2 questions, reveal timing and first/last loop lines;
   - claim ledger and at least two primary/official sources per factual claim (verify claims before scripting);
   - timing targets / timeline;
   - the locked visual identity kit — palette, fonts, caption style, monochrome callout/overlay system, `cs.` mark, amber-dot rules, recurring motif, visual-wink spec;
   - the audio identity — licensed/recorded music/ambience/foley selection and licence ledger, noise-free bed standard, human audition gate (no un-auditioned homemade synth, no hiss/noise floor);
   - title/description/thumbnail direction and clean metadata rules;
   - the narrator spec / voice gate (one consistent human narrator; no TTS/proxy in final, unless the owner records a dated per-film override — **Film 002 owner override, 27 Dec 2026:** synthetic-local narrator B2 Qwen3-TTS CustomVoice Aiden, local open-weight, synthetic-voice disclosure required; human casting/consent closed for Film 002).
2. **Split the film into review blocks of roughly 5–12 seconds.** A 45–55s film normally has 5–7 blocks. Blocks follow story beats, not arbitrary equal slices. Name each block `scene-01-<slug>`, `scene-02-<slug>`, etc.
3. **Build one scene at a time.** Do not build, render or lock later scenes before the previous scene is approved. Non-dependent prep work (claim ledger, script, audio stems, thumbnail research, QA templates) may run in parallel across agents, but the **owner review gate is sequential**.
4. **Deliver one review package per scene — not the whole film:**
   - `review/scene-XX-<slug>/scene-XX.mp4` — review clip at 1080×1920, 30 fps, H.264 High, with the current audio mix (voice-less bed only while voice is open; clearly labelled preview); exact scene in/out times; include the agreed transition boundary/handle so the next cut is visible where relevant;
   - phone-scale proof `qa/contact-sheet-360.jpg` / key stills at 360 px width and full-res stills;
   - `NOTES.md` — what changed, timings, claim notes, what to look/listen for, known limits and any explicit question for the owner;
   - **craft review packet** from `scripts/craft_review.py` on the scene clip: `craft-review/metrics.json`, `report.md`, `packet.png` (≤8 tiles with burned frame numbers) + tiles; put advisory hook/loop-seam/dip/flash findings in `NOTES.md` (starting thresholds; owner eye decides). Every look/feel change to an approved scene is also delivered as a blind matched A/B (`--ab-old ... --ab-new ... --out qa/ab`); keep `blind/ab-key.json` unopened until the verdict is recorded;
   - `review/status.md` + `review/review-log.csv` updated (see §4).
5. **Owner review:** the owner replies **APPROVED** or gives specific change notes. Only the owner can mark **APPROVED / LOCKED**. If changes are requested, revise only that scene (and its sound/overlay), then resubmit.
6. **Lock approved scenes.** Once approved, a scene is not touched again unless a later scene reveals a genuine continuity/claim bug. Any change to an approved scene is recorded as `REOPENED` with the reason and the owner is told.
7. **Only after every scene is approved:** assemble the full film, conform the narrator (human by default; Film 002 owner override, 27 Dec 2026: approved synthetic-local B2 read with disclosure) and final sound mix, run final preflight, final QA (decoded MP4 loudness/peak, phone watch, loop ×3, captions, no placeholder, clean metadata) and upload gates. No full-film finish/render sweep before scene approvals.
8. **Global changes after the kit is locked:** the owner may request one, but it must be recorded in `review/status.md`; all approved scenes affected by it are marked `REOPENED` and re-reviewed. Avoid scope creep by pressure-testing the global kit on one hero frame before scene 1.
9. **No fake approvals:** a scene stays `IN_REVIEW` / `CHANGES_REQUESTED` until the owner has actually watched/listened. Automated QA is necessary but not owner approval.

A dated owner waiver may override this workflow for an individual film (for example, a single-shot clip). Record the waiver wording and date in the project note; it does not change the default for future films.

---

## 3. Review package checklist (scene N)

- [ ] Scene range and frame count locked (e.g. 0.00–11.00 s = 0–329 @ 30 fps; state boundary frame convention).
- [ ] Clip exported from the current scene build with current audio bed; no later-scene content except the agreed transition handle.
- [ ] 360 px proof sheet + 3–4 key stills (first frame, the “weird/what?” beat, mechanism/claim frame, last frame/boundary).
- [ ] Caption text and timings checked against script/timeline; labels legible at 360 px; no clipping/overlap.
- [ ] Claim safety checked against `claim-ledger.md` (no shatter/oxygen/fog/policy overclaim, no visual that contradicts the spoken line).
- [ ] Audio check: no hiss/background noise, no clipping, cues synced to this scene; if voice exists, voice line(s) in sync.
- [ ] If scene contains the visual wink or loop seam, check PG/deadpan/mechanism-tied and first/last frame match.
- [ ] Craft review packet delivered: `craft-review/metrics.json`, `report.md`, `packet.png` (+ tiles) from `scripts/craft_review.py --video <scene clip> --out <scene>/craft-review ...`; advisory flags noted in `NOTES.md`; blind A/B sheet + unopened key for look changes to approved scenes (`docs/21-craft-rules.md`).
- [ ] `NOTES.md` and `review/status.md` / `review/review-log.csv` updated; owner asked only about this scene.

---

## 4. Status values and log

| Status | Meaning |
|---|---|
| `NOT_STARTED` | Waiting for previous scene approval and/or build slot |
| `IN_REVIEW` | Review package delivered; waiting for owner |
| `CHANGES_REQUESTED` | Owner asked for specific changes; revise only this scene |
| `APPROVED_LOCKED` | Owner approved; scene frozen |
| `REOPENED` | Approved scene must change due to a recorded continuity/global decision |

Templates:
- `templates/scene-review/scene-review-template.md`
- `templates/scene-review/scene-review-log.csv`
- `templates/scene-review/README.md`

Suggested log columns: film, scene_id, slug, in_sec, out_sec, clip_path, stills_path, status, version, submitted_date, owner_notes, approved_date, locked, reopen_reason.

---

## 5. What stays parallel

Scene **build/approval gates** are sequential, but independent workstreams can still run in parallel across subagents:
- claim ledger / primary-source verification;
- global script/beat-sheet pass and caption/timing plan;
- licensed/recorded music/ambience/foley selection, licence ledger and noise-free stems;
- thumbnail/candidate concepts and channel-kit proof sheets;
- QA scripts, caption/text audits and release paperwork.

Do not use parallel agents to build every scene in advance and then present a finished whole film: that recreates the exact failure mode this rule was made to stop.

---

## 6. How this applies to Film 002 now

Film 002 was built under the earlier whole-film-first pattern and reached a usable **picture-lock candidate** (12:50 render) and a clean **voice-less preview** (`out/airplane-window-002-preview-1080x1920.mp4`, hiss fixed). Do **not** throw that baseline away. Instead:

- keep the current full preview as the working baseline / reference (not upload-ready; owner final B2 read listening, mix and sound audition remain open);
- split the film into the **7 review blocks below**;
- send the owner **Scene 1 only** first; wait for `APPROVED` or change notes;
- then unlock Scene 2, and so on;
- if a scene changes after approval, re-cut/re-review that block and re-assemble once all seven are approved.

| Scene | In–out (s) | Frames @30 | In this scene | Review focus |
|---|---:|---:|---|---|
| 01 · window-hook | 0.00–11.00 | 0–329 | Opening window; balloon-lifted cottage wonder beat 0.50–3.88 s; tiny breather hole + amber dot; lines 1–2; whoosh into cutaway | Hook/“wait, what?”, cottage originality/readability at 360 px, hole clarity, captions, no hiss, loop-friendly first frame |
| 02 · three-panes | 11.00–18.10 | 330–542 | Exploded three-pane cutaway; `01 SCRATCH PANE` / `02 BACKUP PANE` / `03 OUTER PANE`; fixed top-centre header; line 3 | Label readability/zero collisions at 360 px, pane order/roles, acrylic/premium look, claim clarity |
| 03 · no-hole | 18.10–22.90 | 543–686 | Hole close-up; frosted flush no-hole closure + dashed marker; `SEALED`; lines 4–5 | Counterfactual reads as “no hole” not a plug; edge/context; claim safety; caption sync |
| 04 · pressure-load | 22.90–35.10 | 687–1052 | 35,000 ft HUD, thin amber load arrows, `GAP SEALED`, `BACKUP TAKING LOAD`; lines 6–7; middle pane takes *some* load | Number pronunciation/timing, arrows readable but not clip-art, ≤25% load on middle, no shatter/explosion, no hiss |
| 05 · bridge | 35.10–39.90 | 1053–1196 | Load lifting off backup; `LOAD HELD AT HOLE`; line 8; lead-in to reveal | Bridge clarity, transition into reveal, pacing |
| 06 · reveal-wink | 39.90–46.65 | 1197–1399 | Cabin air → gap → equalised; gauges; outer pane load; **amber-dot wink 43.60–44.60**; line 9 | Mechanism truth, gauge/arrow/label legibility, single PG deadpan claim-safe wink, no competing labels |
| 07 · idle-fail-loop | 46.65–53.00 | 1400–1589 | Middle idle; outer fail test 50.38–50.98; backup takeover 50.72–51.98; loop iris 51.80–52.24; hold 52.24–53.0; line 10 | Caption/label sync (idle → “until the outer one fails.” → takeover), non-violent fail cue, loop seam ×3, tail/no CTA, end frame = start frame |

**Film 002 scene status:** see `airplane-window-002/review/status.md` and `review/review-log.csv` in the project. Scene 01 is the first review gate; scenes 02–07 stay `NOT_STARTED` for owner-review sequencing even though the baseline preview already contains a full-film reference.

---

## 7. Source triggers

- Playbook: [`18-film004-shortform-playbook.md`](18-film004-shortform-playbook.md) §9.
- Craft rules and review tools: [`21-craft-rules.md`](21-craft-rules.md) (`scripts/craft_review.py`); new-film scaffold/checklist: `scripts/new_film.py`, `templates/film004-shortform/new-film-checklist.md`.
- Skill: `skills/ordinary-mystery-short/SKILL.md`.
- Templates: `templates/scene-review/`.
- Research record: `research/2026-12-26-film004-shortform/README.md` §14.
- Film 002 project: `C:\Users\Narwal\Desktop\projects\remotion\airplane-window-002\` — `README.md`, `BRIEF.md`, `review/`.
