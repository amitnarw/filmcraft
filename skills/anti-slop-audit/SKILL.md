---
name: anti-slop-audit
description: Art-director pass over shot stills before render and Film 004+ QA. Checks banned design, story clarity, focal point, text legibility, one visual wink, loop seam, human narrator, licensed/recorded sound audition and clean metadata.
---

# Anti-slop audit

> **Film 004+ override (26 Dec 2026) — this block wins.** For every new film use `docs/18-film004-shortform-playbook.md` and `skills/ordinary-mystery-short/SKILL.md`. Add these audits to the usual still checks: 45–55s one-idea structure, reveal in final 10–15s, no CTA, **one silent PG visual wink + recurring amber-dot/`cs.` motif** (claim-safe), **loop seam first frame = last frame** (test three back-to-back plays on phone), **human narrator / no placeholder**, **licensed/recorded music/ambience/foley** with licence ledger, **human sound audition ≥7/10 on phone speaker, earbuds and laptop** (not just −11 LUFS numbers), default master **≈−14 LUFS / TP≤−1 dBTP**, clean title/no hashtags, no placeholder-voice note in final. The old −11±1 LUFS / "never dry" wall-to-wall synth bed / 2026 Zack-format checks in the dated section below apply **only to Film 003/Zack-format archives**, not Film 004+.
>
> **27 Dec 2026 craft review gate (docs/21):** audit the program review packet, not just stills — `scripts/craft_review.py` must have produced `metrics.json`, `report.md`, `packet.png` (≤8 tiles with burned frame numbers) for every scene and the full film; note hook lit/moving/readable, loop seam vs motion range, brightness dips/flashes (advisory starting thresholds). Any look/feel change to an approved scene needs a blind matched A/B (`--ab-old`/`--ab-new`), key unopened until the verdict. The `sound_craft.py` report (onset 0..+1 frame late, take rotation, hit 3–6 dB over bed) and `audio_master.json` (`applied: true`, decoded −14 LUFS ±1, TP ≤−1 dBTP; `scripts/finish.py` default) must exist; `validate_film004.py --project` must PASS before sign-off. Program checks never replace the owner's eye/ear.

Run on a contact sheet of every shot (start, middle, key beat, end), then on full-res stills of anything doubtful.

## Banned devices (any hit = fix)
House anti-slop taste rules. For 2026 Zack-format films, the dated update at the end lists where the measured reference legitimately differs (in-world graphics, outlined captions, multi-colour accents, snap reframes) — use those exceptions rather than false-failing the reference grammar.

- Giant ALL-CAPS condensed headline; gradient-filled text; tracked ALL-CAPS overlines; eyebrow labels above headings.
- HUD chips, reticles, corner brackets, leader lines, "telemetry" micro-labels.
- Frosted glass cards, rounded panels, icon grids, stat cards, odometer/count-up numbers, neon 3D bars, glowing floors.
- More than one accent colour; accent used on everything; neon cast.
- Outlined/plated captions; captions over busy detail without a scrim; text outside safe area (top 150 px, bottom 300 px at 1080×1920).
- More than 8 words on screen at once (captions count).
- Motion: 3-frame snaps, slams, bounces, flash frames, static holds, hand-held float (check sequence, not one still).

## Five questions per shot
1. Would a child say what is happening here without the voice?
2. Is there one clear focal point, and is it where the line's key word lands?
3. Does the frame look like a film still (light, atmosphere, depth) rather than a slide or UI?
4. Is the type quiet, legible at phone size, and no larger than it needs to be?
5. Is there anything that reads as generic AI output?

## Output
A table: shot · verdict (PASS/FIX) · issues numbered by severity · the exact file and change. Max two fix rounds per shot, then re-audit. Record the final verdicts in `qa/audit.md`.

## Additions from the skills audit (23 Dec 2026)

Expanded checklist and scorecard: `docs/08-research-and-visual-anti-slop.md` §3-5.

### Frame checks
- Frame 0 is lit, moving and readable at 320 px (shrink the still to 180x320 and look).
- Text overlap: no text block touches another, leaves the 9:16 safe area, or sits on busy detail without a scrim.
- Fixed camera names (hero / wide / detail / away / motion) if a browser preview is used; compare the same shots after every change.
- Reference beside the frame: lay the camera still next to a real reference (photo or film still) and fix the biggest difference. Never paste or copy the reference.
- Hero object is lit 3D, not flat clip art. Show the physical referent of the line.

### Content checks
- Every number, name, date and logo on screen is in the claim ledger (`skills/research-fact-ledger`). No invented documents, maps, logos or quotes.
- No glowing brains, robots, circuit-board AI imagery, binary rain, frosted cards, HUDs, odometers, stock-photo collages.
- The visual explains the same thing the line says; a child can say what is happening without the voice.
- The key noun of the line is visible, and the visible change lands on the key word.

### Direction checks (24 Dec 2026)
- Controlling idea written; every shot advances it, reveals character or pays off a motif.
- Scene contract present for every beat: whose scene, want, obstacle, audience knows vs character doesn't, what turns.
- Camera height and focal length chosen on purpose; movement motivated by a want or reveal.
- Key/fill and colour script: light and palette carry the emotional turn; shift lands on the turn, not at random.
- Artifact pass done: 5-7 key objects with provenance, procedural wear/repair and one state change that carries a turn.
- Edit tests run: Kuleshov pair on the key shot, 2x cut, question/answer between cuts.
- Test screening with 5-8 outside viewers at animatic or early-shot stage; answers recorded verbatim.
- Full method: `skills/director-pass/SKILL.md`.

### Dialogue, audio and research checks
- Script ran `human-dialogue-pass` + `script-anti-slop` + linter PASS.
- Voice persona consistent; pace and pauses vary; no monotone read; style tags present per line. VoxCPM2 only; 3-5 takes on key lines; dialogue post done (see `skills/voice-performance`).
- No whoosh on every cut; music resolves on the last image; at least one quiet or silent passage; motif transforms rather than looping one cue.
- Stems kept (D/M/E); duck only 2-4 dB in 1-4 kHz during speech; voice 8-11 dB over the ducked bed.
- Sync on the encoded MP4: cue onsets within 0 to +1 frame; loudness and true peak measured on the decoded file, not the WAV.
- Counter-case acknowledged in the film, description or pinned comment.
- Fresh reviewer who did not build the shot; corrections in four fields: where / what is wrong / what changes / what stays fixed. Blind A/B for look changes.

### Review order
Facts, story, readability, timing, visual detail. Never detail first. Max two fix rounds per shot, then re-audit.

## 2026-12-25 update from reference study — HISTORICAL for Film 003/Zack-format archives; Film 004+ uses the 26 Dec override above and docs/18

Source: research/2026-12-24-reference-study (25 Dec 2026, 3 audit rounds pass). Reference for 2026 Zack-format films: `docs/09-zack-format-bible.md` and `research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md` (05 §6–§7); measured detail in `03-zack-picture-motion.md`, `06-zack-sound-music-sfx.md`, `07-frame-level-motion-captions.md`. Audit against measured 05 gates, not generic stills or taste alone. House anti-slop rules above remain unless the measured reference legitimately differs below.

### Where the 2026 reference legitimately differs (do not false-fail it)
- **In-world explanatory graphics are allowed:** floating 3D counters/numbers (e.g. "59,000,000,000 Calories"), arrows/arcs, warning triangles, glow flow lines, map pins, scan/X-ray panels, annotated screens/documents. Must be tied to a 3D anchor in the scene (so they move with the camera), flat saturated yellow #FFD23F / cyan #35D6FF / red #FF3B30 / green #39D353, thick stroke + soft glow, slight overshoot. Not allowed: generic HUD, rounded UI cards, name plates, reticles, corner brackets, telemetry micro-labels. A count-up is legitimate only as an in-world 3D object/diegetic annotation, not a dashboard odometer.
- **Captions:** white fill (≥253 RGB; #FFFFFF in most refs), extra-bold grotesque sans, near-black outline ≈(17,14,14) + soft shadow, no box/scrim/highlight/karaoke, 1 line, centred at **77.5–78.4% H**; fill **2.2–2.8% H**, outline-inclusive envelope **2.9–3.2% H**, width 42–55% typical; 2–3 words/chunk (median 2, mean 2.50, max 5). The house "no outlined/plated captions" rule is a different house style; for 2026 Zack format outlined white + shadow is the reference grammar. Captions intentionally sit over lower torso/table/floor at 77.5–78.4% H — check legibility, not avoidance of that band.
- **Multiple saturated in-world accents are allowed** when tied to motivated objects (yellow/cyan/red/green); keep clip saturation/colourfulness inside the measured p10–p90 bands and 60/30/10 discipline; reject neon global cast.
- **Fast snap reframes / motion blur / brief black-impact spikes are grammar:** 95.8% fast continuous reframes, 2.5% brightness-extreme/dark-impact, 0.4% dissolve, 1.3% hard cuts. Allow ≤1 black impact spike (1–5 frames) inside a snap reframe and 0–1 white flash total per 05 §6.5. Still reject static holds, unmotivated handheld float and per-cut flash templates.
- **No dry/silent passage:** 2026 sound is a continuous wall-to-wall low/mid bed; "quiet passage" means lower/calmer bed, never silence (see sound checks).

### Measured reference checks (add to every audit)
1. **Compare against 05 gates, not generic stills.** Every failed metric records its measured value and reference band. Also compare frame beside a real reference still and fix the biggest difference; never paste/copy reference.
2. **Frame-level motion / tempo:** 31.9 composition changes/min median (p10–p90 26.7–35.6; 238 changes in 457.6 s); 2026 build target **25 changes / 44.9 s = 33.4/min** (17 stages + IR1–IR8), **0–1 hard cut ideal**, **98.7% non-hard** (≥95% continuous), no dissolves; raw 1-s tile jumps **≥40/min**, longest quiet stretch ≤3 s; 07 flow targets: raw 20–30 %H/s, excl-transition ≥18, 10%-trimmed ≥16, local residual ≥7 work-px, camera index 0.55–0.65, transition steps 15–29% carrying 27–56% energy. Report per-metric pass counts; never require all-pass. Check each setup has a continuous camera move and micro-change; no static holds.
3. **Look / lighting / colour / detail percentile gates (validated on 25 refs):** score each clip metric against 2026 p10–p90 bands — brightness **78.6–142.3**, contrast **40.9–54.2**, brightness span p90–p10 **42.6–91.5** (07 p95–p5 51.3–110.5, CV 0.25), saturation **61.2–129.7**, colourfulness **29.3–82.5**, warm/cool **−0.277…+0.219**, edge density **0.0536–0.0979** (true ref ≈0.058–0.106 after 144p bias; house aim 0.075–0.090; macro 0.10–0.12; no stage <0.060), 160-px motion mean 4.18–6.17 px / p90 6.90–9.07 / strong 0.314–0.723 / <1 px <10% / cut share <10%. Pass rule: **≥7 of 10 look metrics inside p10–p90, and none below p10 on motion mean, edge density, brightness, raw 1-s tile change** (below p10 = signed waiver, not pass). Point gates at medians reject 0/25 refs; an all-10-band box passes only 5/25 — never fail a faithful film for missing an all-pass box. Per-stage lighting bands, post/bloom/DoF/grain/vignette are house proposals; 1080p post/lens is unverified (refs 480×854).
4. **Caption presence / cadence from frame 0:** first caption onset **≤0.10 s** (target frame 0; ref 4 at frame 0, 7 at 0.033 s, 1 at 0.100 s); present **≥98%** of duration; **48–52 chunks** for 134 tokens / 44.9 s (ref median 66.7 chunks/min; p10–p90 62.2–70.4; range 59.1–70.5); 2–3 words typical; median chunk 0.85–0.95 s (~0.867 ref); direct swaps **100%** (ref 99.8%, gap max 0.266 s), no fades; fill **2.2–2.8% H**, envelope **2.9–3.2% H**, centre **77.5–78.4% H**, width 42–55% typical; white fill + near-black outline + soft shadow; 1 line; last caption clears 0.30–0.45 s before end or holds (house choice). **Verify typography on the rendered 1080p frames** (fill, envelope, centre, colour, outline/shadow, width, phone-width legibility) — do not assume from the spec; ref measurements are 480×854.
5. **Character / variant check:** 24/25 viewed 2026 refs contain human-like characters; no-character technical explainer is an outside-modal minority variant. Record the track: (a) no-character variant with signed waiver, or (b) character/implied-human track with separate look-test evidence. Do not call a no-character film "modal"; do not fail a signed variant solely for lacking characters. Human track: 1–3 stylised characters/setup, broad readable poses, consistent cast/props; reject uncanny default figures.
6. **Sound / loudness check (on decoded final MP4):** integrated **−11 ±1 LUFS** (ref −10.84; p10–p90 −11.62…−9.55), LRA 6–8 LU, **true peak ≤−1 dBTP**; house −14 LUFS only with logged exception. Speech + bed start at **0.00 s** (no intro/logo sting; first 300 ms ~speech level). **Wall-to-wall low/mid bed, never dry:** pause floor ≈**15.8 dB below speech RMS** (median −30.8 dBFS; 78/78 long gaps >−45 dBFS; house target −16 ±3 dB rel speech, hard corridor −13…−22, ≥95% > speech−30 dBFS); bed centroid ≈1.8–3.2 kHz (ref 2.2 vs speech 3.65); optional 40–55 Hz drone at ≤−46 dBFS, not louder. Tail: fade **0.35–0.45 s**, total tail 0.55–0.65 s, last 150 ms **≤−50 dBFS** (ref −58 dBFS; <−45 at 0.325 s); no end sting/CTA. No beat grid; 1 baseline + optional second low-frequency turn accent + optional soft sweep is a **[proposal, not measured]**; 0 confirmed reference pause SFX (upper bound ~1.8/min); no high-frequency whoosh under sibilants. Old "19 LU under voice" is **unverified** — cite the ~16 dB (15.8 dB) delivered-track pause-floor RMS proxy only; it is not LUFS and not a stem ratio. Music identity/key not measured. Mandatory human listen: bed must not mask "$28.92", "$337.83", "$29.4B", "PJM", "13 states".
7. **Ending / brand / credits:** no closing logo/end card/CTA (25/25); end on final image; brand appears as an in-world prop; source credit in description. Check no caption-free 7 s end-title tail.
8. **Render / laptop budget:** confirm the 16 GB laptop Stage 3 benchmark and hardest-stage look test ran (≤1.5 s/frame avg, ≤2.0 s hard, ≤60 min; RAM ≤12 GB, VRAM ≤5.5 GB, disk ≤15 GB) or a fallback/waiver is logged; do not clear a film without it.

### Review protocol (borrowed pattern)
- Findings: **refute-first** — try to disprove each finding before writing it. Report `CONFIRMED` only with evidence (measurement output, contact-sheet/frame ID, file:line); otherwise `UNVERIFIED` plus what could not be checked. Include severity (BLOCKER/HIGH/MEDIUM/LOW), smallest fix, owner, status. Re-check proposed commands/fixes on a scratch copy before declaring a gate passable. Re-read current files for line refs. Do not re-raise unchanged declined findings without new evidence; log waivers/decisions with owner, date, reason, reopen-if. (Borrowed pattern from `serbanghita/plan-critique-skills`, MIT © 2026 Serban Ghita, commit `eabdff5`, reviewed in `research/2026-12-25-tool-review/T8-plan-critique-skills.md`; pattern only — do not install, auto-merge, or copy its 1–10 score rubric.)
- **No clearing from spec checks alone:** measured gates and stills are necessary but not sufficient. The **human watching/listening gate** is mandatory before PASS — a person watches the delivered film at phone width and full screen and listens on phone speaker/earbuds/monitors, confirms story clarity, caption legibility, no masked numbers/terms, accent punctuation and tail. Spec/gate scripts cannot clear a film on their own; house exceptions (no-character variant, house −14 LUFS, last-caption hold/clear, >1 hard cut) must be signed and logged.
