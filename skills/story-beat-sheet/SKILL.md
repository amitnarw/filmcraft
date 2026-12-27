---
name: story-beat-sheet
description: "Turn verified facts into a short film's beat sheet: two-sentence story, hook, turn, idea, proof, scale, payoff, landing, with a picture and a sound cue for every line."
---

# Story beat sheet

> **Film 004+ override (26 Dec 2026) — this block wins.** For every new film use `docs/18-film004-shortform-playbook.md`, `skills/ordinary-mystery-short/SKILL.md` and `templates/film004-shortform/brief-template.md`. New default: **“an ordinary thing, behaving strangely — and the true reason why,” 45–55s, one idea, ≤2 questions, reveal held to final 10–15s, first/last lines written together, one designed loop, one visual wink, human narrator, licensed/recorded sound, clean metadata.** The 2026 Zack-format / Film 003 dense multi-concept structure and its measured −11 LUFS/sound details below are historical for Film 003 and older work; do not default to them for Film 004+. Run `scripts/validate_film004.py` on the brief + sound ledger before production.

Use before writing any shot code.

1. **Say the film in two sentences**: "X happens, so Y happens." If you cannot, the film is not ready.
2. **List only verified facts** (claim, source URL, date, confidence) at the top of `script.json` or the project `BRIEF.md`.
3. **Pick one thread** that carries every beat (an object, a person, a place). For Moon v2: the booster → its job → the Moon base → the whole rocket coming home.
4. **Fill the beat table.** No beat without all columns:

| # | Time | Line (spoken) | Picture (what the camera sees) | POV / lens (whose scene; wide / POV / detail) | What turns (value before → after) | Change on the key word | Sound cue |
|---|---|---|---|---|---|---|---|

For a drafted beat, "What turns" names the value change in the scene (safe → exposed, doubt → trust). "POV / lens" carries camera height and focal length; see `skills/director-pass/SKILL.md`.

5. **Rules**
   - Open on the most dramatic true image, already in-world and moving at frame 0.
   - New line → new image. Every line needs a visible change on its key word.
   - 1 idea, at most 2 numbers per line, 1 number per shot that matters.
   - Scale beats use a physical metaphor (81 points of light, not a bar chart).
   - The last beat reframes the first (booster caught → whole rocket came home → footprints vs a place to stay).
   - Hold the last image 0.55–0.65 s; for 2026 Zack-format films no end title/card: last caption clears 0.30–0.45 s before end or holds (see 25 Dec update).
6. **Doubt check** (`make-the-film` step 2): name the one shot you are least sure reads clearly. Build a still of that first.
7. Output the beat table into the project's `BRIEF.md` and keep times in `timeline.ts` (generated, never hand-edited).

## Hook and dialogue additions (23 Dec 2026)

- **Hook:** a real question about the viewer's own life, answered in the next line, or a hard fact; never a fake suspense question. First line makes a promise; last line pays it off.
- **Confusion first:** write the viewer's wrong belief in one sentence in the brief; the film answers it.
- **Dinner fact:** one sentence a viewer can repeat at dinner. Put it at the top of the brief.
- **Hero object in 3D:** the thing the film is about (bill, paper, meter, power plant) is a lit 3D object, not flat clip art.
- **Density:** one idea per shot; new image or clear change on every line, ~1.4 s per composition change for 2026 Zack format (see 25 Dec update). No dead-static holds.
- **Word budget:** 45-55 s = 100-130 words for slower house films; for 2026 Zack format at 3.08–3.10 wps, 44.9 s holds 134 tokens + two 0.4 s pauses + 0.6 s tail (133–135 tokens; N/p + 1.40 s ∈ 44.4–45.0). Count tokens and write the coupled timing arithmetic.
- **What travels (observed Dec 2026):** personal stake or a hidden system behind daily life, told plainly with a real number or surprise. Not textbook trivia.
- **Beliefs to cut:** one-line dramatic closers ("A promise."), fake-deep sayings, staged run-ups, forced triads, inflated significance. See `skills/script-anti-slop/SKILL.md`.
- **Facts first:** every claim in the claim ledger (`skills/research-fact-ledger/SKILL.md`); write the counter-case before the script.
- **Direct it before building:** run `skills/director-pass/SKILL.md` on the beat table: controlling idea, scene contract, POV/lens, colour script, artifact pass.

## 2026-12-25 update from reference study — HISTORICAL for Film 003/Zack-format archives; Film 004+ uses the 26 Dec override above and docs/18

Source: research/2026-12-24-reference-study (25 Dec 2026, 3 audit rounds pass). Build against `docs/09-zack-format-bible.md` and `research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md` (05 §6–§7); measured detail in `03-zack-picture-motion.md` and `07-frame-level-motion-captions.md`.

### Beat-table fields for 2026 Zack-format films
Add a row per stage/reframe (not only per sentence) with:
- Stage id · time range · spoken beat (sentence + key word) · **picture landmark** (in-world 3D-anchored object/graphic that carries the line; no generic HUD)
- Composition change / transition type (continuous reframe, match cut, whip, zoom-through; 0–1 hard cut total) · camera move + micro-change (never static)
- POV / lens · lighting exposure target (mean gray) · edge/detail target · caption chunk (2–3 words; direct swap) · sound bed / optional accent marker

### Measured rules that supersede earlier lines
- **Cold open in-world at frame 0**, already moving: bill/red line/meter/scene; speech + audio at 0.00 s; first caption by ≤0.10 s (target frame 0); no logo, title, host or pre-roll.
- **Tempo:** ~31.9 composition changes/min (one every ~1.4 s; p10–p90 26.7–35.6); 95.8% fast continuous reframes, 98.7% non-hard, 1.3% hard cuts. Plan **17 stages + 8 named internal reframes = 25 changes over ~44.9 s (33.4/min)**, 0–1 hard cut ideal (≥95% continuous), no dissolves, plus 1–2 micro-changes per stage. Replace "roughly every 2–3 s".
- **Multi-set:** 8–20 setups per clip (median 13; p10–p90 10–16), 1–12 locations/time-worlds (median 4; 15/25 ≥3). A single-world / 11–12-stage film is a logged slower variant.
- **People:** 24/25 viewed 2026 refs have human-like characters; no-character technical explainer is an outside-modal minority variant. Choose no-character (signed waiver) or a character/implied-human track with a separate character look test.
- **Ending:** no closing logo/end card (25/25); end on final illustration; last caption clears 0.30–0.45 s before end or holds (house choice); audio fade 0.35–0.45 s, tail 0.55–0.65 s, last 150 ms ≤−50 dBFS; no CTA. Retire "hold the last image and title 5–6 s" for this format.
- **Lighting / colour / detail:** clip-level 2026 p10–p90 bands: brightness 78.6–142.3, contrast 40.9–54.2, span 42.6–91.5, saturation 61.2–129.7, colourfulness 29.3–82.5, warm/cool −0.277…+0.219, edge density 0.054–0.098 (macro 0.10–0.12). Grade per metric, not all-pass; never below p10 on motion, edge, brightness, raw 1-s tile change.
- **16 GB budget:** benchmark the hardest 2–3 stages at 1080×1920: ≤1.5 s/frame average / ≤2.0 s hard, ≤60 min final, RAM ≤12 GB, VRAM ≤5.5 GB, disk ≤15 GB; fallback logged.
- **Capability ceiling:** no 65–75% guarantee — that figure is an untested forecast and is withdrawn; no-character technical explainer is outside-modal; judge on the Stage 3 look test and measured gates.
- **Sound:** continuous low/mid bed from 0.00 s, never dry; pause floor ~16 dB below speech RMS (ref 15.8 dB); master −11±1 LUFS (ref −10.84; house −14 is a logged exception); 1–2 low-frequency accents optional [proposal, not measured]; no intro/logo sting; short tail; no beat-grid claim; music identity/key not measured.
- **Sentence/word targets:** at 3.08–3.10 wps, 44.9 s holds 134 tokens; do not default to 100–130 words for a 45 s Zack-format film. Count tokens and time pauses (two 0.4 s) + tail (0.6 s) in the brief.
