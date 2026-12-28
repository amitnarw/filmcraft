---
name: director-pass
description: "Direct the film before building shots: controlling idea, scene contracts, POV and blocking, three frames per beat, key/fill/colour script, artifact pass, Kuleshov pair, 2x cut and test-screening questions."
---

# Director's pass

> **Film 004+ override (26 Dec 2026).** For every new film use `docs/18-film004-shortform-playbook.md` and `skills/ordinary-mystery-short/SKILL.md` first. Film 004+ uses the 45–55s ordinary-mystery beat sheet, 3–5 visual stages, one idea, reveal in the final 10–15s, one silent visual wink + recurring amber-dot/`cs.` motif, first/last frame loop, human narrator, licensed/recorded sound auditioned ≥7/10, ≈−14 LUFS master. The 25 Dec Zack-format rules at the end are historical for Film 003/Zack-format archives where they conflict.
>
> **27 Dec 2026 craft modules for direction (docs/21):** start new films from `templates/threejs/` — `feel.ts` (impact hitstop, decaying camera shake, warm two-frame gain, telegraph, asymmetric entrances/exits, word stagger) and `motionPost.ts` (speed-only aberration zero at settle, centre clean, high-threshold bloom, 2×2 grain before HUD, grade/vignette/selection; no TAA/reprojection/SSR/SSGI) as the default kit, `weather.ts` only for wind/rain/atmosphere beats, `placeDressing.ts` for any place/exterior with measured/seen/guessed evidence tags and the advisory suspects report. Record in the brief which modules the director chose and why. `templates/threejs/craft-integration.example.tsx` is the reference wiring; every constant is a starting value, tuned from stills. Each scene's review package includes a `scripts/craft_review.py` packet; look/feel changes to an approved scene get a blind matched A/B (`--ab-old`/`--ab-new`).

Source: `research/2026-12-24-cinema-grade/03-directing-and-film-craft.md`. Run after the beat sheet and before shot code; re-run after the animatic and again on stills. Direction is interpretation, not coverage.

## 1. Controlling idea

One sentence: a value plus a cause. Film 001: "A rocket you can catch turns the Moon from a visit into a place to stay." Every shot, prop and cut must advance it, reveal character or pay off a motif. If it does none of those, cut it.

## 2. Scene contract (per beat and per 15-30 s block)

Write a row for every beat:

| Block | Whose scene | Want | Obstacle | Audience knows / character doesn't | What turns | Value before -> after |
|---|---|---|---|---|---|---|

- Ban narration that just repeats the image. Voice and picture must add different information.
- Write what is withheld and when it is paid off.
- Every scene changes a value: safe -> exposed, mystery -> understanding, doubt -> trust. If nothing changes, the scene is a slide.
- The last beat pays off what the first beat withheld.

## 3. POV and blocking

- **Whose scene is this?** Choose camera height and focal length to match. A child's-eye scene sits low and slightly wide; a powerful or watched subject sits high and compressed (long lens); an overwhelmed character gets a wide with deep focus.
- **Three frames per beat:** wide (where we are), POV (what they see), detail (what it means). Not every beat needs all three, but know what each one would be.
- **Move only for motivation:** a want, a reveal, a discovery or a loss. Otherwise cut, or let the subject move inside the frame.
- **Blocking:** objects and people have eyelines and screen direction. Keep the 180-degree line unless disorientation is deliberate and paid off.
- **Foreground / midground / background:** at least two planes carry depth; a frame with one flat plane reads as a slide.

## 4. Key / fill / colour script

- For each act write: key source and direction (motivated: window, screen, sun, fire, practical), fill level, rim, shadow shape, and what changes at the turn.
- **Colour script:** 2-3 palette states across the film, each tied to a meaning (warm kitchen vs cold micro world). The shift lands on the turn, not at random.
- A light change lands on the key word or the cut, never idly.
- One accent colour at a time; let the image carry contrast, not the grade.

## 5. Artifact pass

- Pick **5-7 key objects**. Give each: provenance (where it came from), wear/repair (chip, tape, scratch, stain, dust), and one state change that carries a turn (toast falls, timer shatters, stamp lands).
- **Procedural wear:** noise-driven roughness, edge wear, dust, fingerprints, slight asymmetry and off-axis placement. Never pristine defaults.
- The hero object is lit 3D, not flat clip art, and its change syncs to the line.

## 6. Edit tests

- **Cut on emotion and eye-trace.** Murch's weights: emotion ~51%, story ~23%, rhythm, eye-trace, spatial continuity. Perfect continuity that cuts on the wrong emotion is a fail.
- **Kuleshov pair:** play the key shot against two different neighbours. If the meaning does not change, the shot is weak.
- **2x cut:** cut a half-length version from the same takes. Whatever still reads is redundant. Write down what was lost so the cut stays honest.
- **Question / answer:** the next shot should answer the question the previous one raised. If it raises a new question, the old one must still be open on purpose.

## 7. Test screening (animatic or early shots)

5-8 outside viewers. No explanation before viewing. Ask:

1. What do you think happens next? (prediction)
2. What did X want here? (intention)
3. Where did you lose interest or get confused? (drop-off)
4. What was the film about, in one sentence? (controlling idea)
5. What do you remember a day later? (stickiness)

Record answers verbatim. Fix the most common confusion first. Do not defend the cut.

## 8. Output

Add to the project `BRIEF.md` before shot code: controlling idea, scene contracts, POV/lens plan per beat, colour script, artifact list. After the animatic add the edit-test notes and screening answers. See `docs/01-story-and-direction.md` and `docs/03-visual-language.md`.

> **Film 004+ override (26 Dec 2026) — this block wins.** For every new film use `docs/18-film004-shortform-playbook.md` and `skills/ordinary-mystery-short/SKILL.md` first. Film 004+ is **not** the 2026 Zack-format 17-stage multi-set grammar by default: use the 45–55s ordinary-mystery beat sheet, 3–5 visual stages, one idea, reveal held to final 10–15s, one silent visual wink + recurring amber-dot/`cs.` motif, first/last frame loop, human narrator, licensed/recorded sound with human audition ≥7/10 and ≈−14 LUFS master. The 25 Dec Zack-format updates below are **historical for Film 003/Zack-format archives** only where they conflict.

## 2026-12-25 update from reference study — HISTORICAL for Film 003/Zack-format archives; Film 004+ uses the 26 Dec override above and docs/18

Source: research/2026-12-24-reference-study (25 Dec 2026, 3 audit rounds pass). Build against `docs/09-zack-format-bible.md` and `research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md` (05 §6–§7); measured detail in `03-zack-picture-motion.md` and `07-frame-level-motion-captions.md`. For 2026 Zack-format films these rules supersede the slower one-move-per-beat assumptions above.

### Measured 2026 picture grammar

- **Tempo:** ~31.9 composition changes/min (p10–p90 26.7–35.6; one every ~1.4 s; 238 changes in 457.6 s across 12 clips). Split: 95.8% fast continuous reframes, 2.5% brightness-extreme/dark-impact transitions, 0.4% dissolve, only 1.3% strict hard cuts (only 2/12 clips had any) = **98.7% non-hard**. Build **17 stages + 8 named internal reframes (IR1–IR8) = 25 changes over ~44.9 s (33.4/min)**; **0–1 hard cut ideal** (≥95% continuous; ≤5 only as a logged fallback/deviation); no dissolves. Every stage also carries 1–2 micro-changes (graphic pop, prop action, glow, LED flicker); those are not counted as composition changes.
- **Camera never static:** no locked-off holds. Every setup gets a continuous move (push, orbit, crane/tilt, top-down slide) plus low-amplitude stabilised drift, and 0.1–0.4 s snap/whip reframes between views. Only 2.7% of 2026 reference flow samples sit <1 px; gross flow is 28.3 %H/s raw and 5.12 px/step (160-px extractor). Camera motion is our house way to generate measured displacement; camera-vs-subject share is unmeasured.
- **Cold open in-world at frame 0:** frame 0 is already the first illustration/set in motion — bill with red line drawing, meter dial spinning, or a character/table action. No logo, title card, host or pre-roll. Speech and audio start at 0.00 s; first caption on screen by ≤0.10 s (target frame 0).
- **Multi-set, not one diorama:** 2026 refs use 8–20 setups per clip (median 13; p10–p90 10–16) across 1–12 locations/time-worlds (median 4; 15/25 visit ≥3). A one-world or 11–12-stage film is a deliberate slower variant and must be logged.
- **People / characters:** 24/25 viewed 2026 reference sheets contain human-like characters; the only human-free sheet is animals. A no-character technical explainer is an **outside-modal minority variant**, not the modal template. Keep no-character only as a signed choice, or add a stylised character / implied human (in-world hands, silhouette, customer, worker) and run a separate **character look-test track**: 1–3 characters per setup, doll-like readable faces, broad poses, crowds as tinted duplicates. Do not promise reference-grade humans (see capability ceiling).
- **Lighting, exposure, colour and detail targets (clip-level 2026 p10–p90):** brightness 78.6–142.3 (median 101.6; house aim 100–115), contrast 40.9–54.2 (47.1), brightness span p90–p10 42.6–91.5 (70.2; 07 p95–p5 median 95.7), saturation 61.2–129.7 (100.1), colourfulness 29.3–82.5 (51.8), warm/cool −0.277…+0.219 (−0.061), edge density 0.054–0.098 (median 0.0755; true ≈0.081–0.083 after 144p bias; macro inserts 0.10–0.12). Grade **per metric against the p10–p90 band, never an all-pass point box** (only 5/25 refs pass all 10 bands; target ≥7/10 and none below p10 on motion, edge density, brightness, raw 1-s tile change). High-key clean saturated sets or low-key warm-practical night sets; every stage 3 depth layers, 25–60 objects/instances, procedural PBR wear, motivated practicals/emissives, no flat untextured black fields. Per-stage lighting bands are house proposals, not measured.
- **Per-stage beat → visual landmark mapping:** every stage/reframe maps to a spoken beat and one visible in-world landmark/graphic anchored to a 3D object (bill line, meter dial, rack LED, map label, gauge cap, ledger stack, signature, circled line). Every line gets a new image or visible change on its key word; every number/date/name on screen is a large in-world chip visible ≥1.5 s. In-world counters, numbers, arrows, warning triangles and flow lines are legitimate when anchored to 3D objects; no generic HUD/rounded cards/reticles.
- **Endings:** no closing logo/end card (25/25). End on the final illustration; last caption clears 0.30–0.45 s before the end or holds to the final frame (house choice); audio tail 0.55–0.65 s, fade 0.35–0.45 s, last 150 ms ≤−50 dBFS; no CTA.
- **16 GB render budget / benchmark:** 16 GB laptop, RTX 3060 6 GB class. Stage 3 look test must render the hardest 2–3 stages (data hall, map/ledger desk or auction/cap, night pull-back/kitchen) at 1080×1920 30 fps with final post/captions/sub-frame blur: **≤1.5 s/frame average, ≤2.0 s/frame hard**, ≤60 min final, RAM ≤12 GB, VRAM ≤5.5 GB, disk ≤15 GB; fallback is reduced subframes/objects or 11–12 stages, logged. No concurrent VoxCPM2 GPU run.
- **Capability ceiling (honest):** hand-coded Three.js can close camera/timing/lighting/graphic-caption craft on hard-surface technical worlds, but there is **no 65–75% guarantee** — the old 65–75% overall / camera 90–95% figures are untested forecasts and are withdrawn. No-character technical explainer is outside-modal; organic characters/animals/cloth/fluid are low; judge on the Stage 3 look test and measured gates, not a percentage.

### Direction rules changed or retired for this format

- "Move only for motivation; otherwise cut" → primary tool is continuous motivated **reframing inside the move**; do not park on a static hold. One hard cut maximum.
- "Three frames per beat" still works as an internal shot list, but finished picture needs ~1 composition change per 1.4 s (25 changes / 44.9 s), not 3 slow shots per beat.
- "One accent colour at a time" → 2026 refs use several saturated in-world accents (yellow/cyan/red/green) tied to 3D objects; keep overall palette discipline and colourfulness in band, but allow multi-colour diegetic graphics.
- Character track: if characters are used, budget a separate look test; no-character is valid only as a recorded waiver.
