# Craft rulebook - research synthesis (2026-12-27)

**Status:** candidate rules extracted from `01-teardown.md` §4 for Filmcraft evaluation. This is research synthesis, **not adopted implementation** and not yet a set of hard gates.
**Evidence caveat:** labels are `[V]` verified at source, `[S]` self-reported, `[M]` measured inside the source project, `[H]` heuristic / opinion / small n. All numeric constants are **starting values**. Calibrate on Filmcraft stills and films before treating any threshold as a gate. Where a rule conflicts with house safety, house rules win.

---

## 1. QA and review

| # | Rule | Evidence |
|---|---|---|
| 1 | Program checks decide first; a vision model is only a second opinion. Models over-reject and miss subtle changes. | `[M]` |
| 2 | Contact sheets carry burned frame numbers. Review packets hold **at most 8 images**, with a one-sentence brief and camera note per shot. | `[M/H]` |
| 3 | Blind A/B against the previous version with randomised sides and a fresh reviewer. Keep the new version only if it wins; never grade your own work. | `[H]` |
| 4 | Check loop seam (last frame vs first) inside the normal frame-to-frame range; audio onsets sit **0..+1 frame late** to picture; decoded MP4 length matches audio; master **−14 LUFS ±1**. | `[H]` |
| 5 | Hook/frame-1 check: lit, moving, and readable at phone size (review at 320–360 px, not only full frame). Hero subject should read at roughly ≥25% frame width; faces read at 320 px. | `[H]` |
| 6 | Check at native size and intended viewing size, in motion and paused. Scan the decoded movie for single-frame brightness dips; use contact sheets, not only stills. | `[M/H]` |
| 7 | Declare the stage: what is being judged, what is not, and what is known missing. Verdict is accept / send back / cannot judge. | `[H]` |
| 8 | Stop after three tries that get no closer. Prefer evidence over adjectives; a beautiful still is an inadequate completion test. | `[H]` |
| 9 | Any correction must be a **target measured against a reference**, never "more". Removal is a valid fix. | `[M]` |

---

## 2. Motion and feel

| # | Rule | Evidence |
|---|---|---|
| 10 | Hitstop **0.05–0.14 s** (light .08, heavy .14, parry .12, player .09, kill .12 + .35 s slow-mo at .3–.35x); shake **7–14 px** decaying as `exp(-9*dt)`; flash is a warm two-frame gain (**0.6 then 0.28**), never a white-out; on-screen flash ≤ .05; brightness ceiling ≤ x1.68. | `[H/M source]` |
| 11 | Telegraph before payoff: wind-up .7–1.0 s, brightening cue, glint at 60% of wind-up, tremble in the last 40%. Only one major event competes at a time. | `[H]` |
| 12 | Entrances land on a long tail; exits accelerate and are 40–50% shorter. Word stagger 60–120 ms; overlap the next element when the previous is 30–50% done; landed titles are **dead still**; text holds ≥1 s. | `[H]` |
| 13 | One idea per shot; carry an object from one shot into the next instead of a plain cut. Transitions 6–12 frames at 24 fps (≈8–15 at 30 fps); cut mid-move at peak speed with matching direction; transitions have a cause; ≤1/3 hard cuts. | `[H]` |
| 14 | Real motion library: film a real object and drive type/motion from its tracked height, speed and squash. | `[H]` |
| 15 | Speed effects (blur, chromatic separation, speed lines) follow **velocity** and vanish when settled; lingering fringes on a still are a bug. | `[H/M]` |

---

## 3. Camera and lens

| # | Rule | Evidence |
|---|---|---|
| 16 | Camera easing `1-exp(-5*dt)`, not constant lerp; look-ahead toward travel direction; alert subjects pull framing around 45%; two-sine handheld sway; shake snapped to pixels with vertical .6x. | `[H]` |
| 17 | Gaze leads torso by a few frames; anticipation, follow-through, whole-body action. | `[H]` |
| 18 | One lens model: focal / sensor / f-number. Blur radius ≈ height x .013; signed focus distance (+ behind / − in front); 7-bladed aperture; ~32 samples; composite the sharp layer back over the blur. | `[H]` |
| 19 | Three explicit depth bands (near / mid / far) must parallax at distinct rates; light from one side, with a canopy gap before haze. | `[H]` |
| 20 | Camera appears sparingly: about 3 moves in a 55 s short. | `[H]` |

**Implementation caution:** the prototype did not add depth-of-field/lens passes; where a rule conflicts with Filmcraft's cost or current pipeline, record why rather than forcing it in.

---

## 4. Atmosphere, weather and post

| # | Rule | Evidence |
|---|---|---|
| 21 | Never animate the plate as a whole: anchor each effect to something in the picture, at its own depth and clock; keep a breathing camera drift. | `[H]` |
| 22 | Wind is one shared signal feeding rain slant, sway, cloud speed, pours, mist and reeds. | `[H]` |
| 23 | Two or three incommensurate sines per clock, never one. | `[H]` |
| 24 | Rain in three depths with depth-dependent speed/length; drops land on real catch surfaces; splashes only where sensible (rings on water/puddle, puffs on roofs, beads on dry stone). Pools starting values: 640 drops / 460 beads / 180 rings. | `[H]` |
| 25 | Reflections copy only **lit** things; clouds cross the moon; motes only where light falls. | `[H]` |
| 26 | Ray-marched atmosphere at reduced internal resolution (sky share .3–.75 of screen side). Film tier steps 60/20 → 260/90; temporal history must be **off**; depth-card softness 16 m; one generated 64^3 noise; depth-aware occlusion; history reset on cuts/flashes. | `[M/V]` |
| 27 | Fog ends before the far plane so objects dissolve before culling; billboards for atmospheric/distant effects instead of particle soup; bake what does not change. Cheap consistent look beats expensive unstable look. | `[H]` |
| 28 | Post discipline: aberration only on low-pass + bloom, middle ~30% clean (source measured 199,732 fringed pixels → 1,635). Bloom threshold .88–.93 (or .55 intensity / 1.1 threshold at exposure 1.1); grain .03 (≈ ±1.5%) on 2x2 **before HUD**; vignette .32/.28; grade saturation .08 / contrast .05; selection reads by darkening others, not brightening the winner. | `[H/M]` |
| 29 | Same-clock practicals: one light source per pool driven by the same clock as the exterior. | `[H]` |
| 30 | Determinism hooks: seeded RNG, no randomness in draw, step-and-diff / bypass to prove subtle effects. | `[H]` |

---

## 5. World and places

| # | Rule | Evidence |
|---|---|---|
| 31 | Fidelity ladder per place: massing → dressed → decorated → hero → lived-in streets (trees, lane markings, worn pavement). Cost-tier agents: zero agents for base rules, cheap for ordinary decoration, strong only for heroes and close views. | `[H/M]` |
| 32 | Evidence tags measured / seen / guessed on every place record; keep gaps visible; **fix the rule, not the output**. | `[H]` |
| 33 | Suspects report with thresholds that never fails a build but is always printed and marked STALE when inputs change. | `[M]` |
| 34 | Camera matching: fit one camera per reference (vertical FOV, ~1 degree / ~1 m); only then trust overlays; 8-image packets; blind matched comparisons. | `[M]` |
| 35 | Budgets: shader compile ~80 ms per program cold; LOD distances; test a route across boundaries; no silent drops. | `[M]` |

---

## 6. Sound

| # | Rule | Evidence |
|---|---|---|
| 36 | Sound events come from the same clock/events as picture. Hits land **0..+1 frame late**; rotate two or three takes for repeated cues (the same whoosh every cut is the tell); hits sit **3–6 dB over the bed**; voice −16, music −23 (≈15 LU under, ducked), ambience −26, SFX −20, master −14 LUFS / −1 dBTP. | `[H/M]` |
| 37 | Audio is production, not polish: every important action gets an audible reaction; one audio system for all cues; preload; distinguish one-shots and loops. | `[H]` |
| 38 | Synthetic sound is legitimate when designed in layers, but Filmcraft's standing rule is CC0/library or recorded sound plus the user's listening sign-off as the final gate. | `[H]` |

**Audio-master finding from the benchmark:** lossy AAC trimming after mastering moved the measured peak above the gate (baseline −0.11 dBTP). A bounded temporary-candidate encode loop that replaces the final file only when ≤ −1 dBTP and target LUFS ±1 passed (candidate −2.47 dBTP). This is a measured fix candidate for Filmcraft's own audio QA/finish stage.

---

## 7. Process rules from agent-studio playbooks

| # | Rule | Evidence |
|---|---|---|
| 39 | Stills-first gate: one finished frame per shot → review → only then animate. Grey-box → light → materials → detail; show the grey version first; spend half the effort on one hero object; zoom 3 random spots at 200% and redo anything plastic. | `[S]` |
| 40 | Second-agent reference scoring: compare final frames against a reference and score /10, iterate until ≥8; a fresh reviewer that never saw the design reviews the rendered film only. | `[S]` |
| 41 | "Make visuals look better" as an explicit look-pass instruction, only on the look pass. | `[S]` |
| 42 | One clock for picture, UI and sound (`timing.json`); each agent role owns explicit files and "MUST NOT TOUCH" others; postmortem after every film adds ~3 rules and deletes 2. | `[S]` |
| 43 | Night-shift rules: own branch, never kill processes you did not start, never delete files you did not create, stop if the same check fails three times, no spend over a set cap without approval. | `[S]` |
| 44 | Frame-1 rule: lit, moving, reads muted at phone size; the hook is frame 1 or the first moving second. | `[S]` |

---

## 8. The "we do not" list

- No TAA, velocity reprojection motion blur, SSR or SSGI: history-dependent and nondeterministic. Use offline supersampling / motion accumulation instead.
- No "more detail" as a default fix; removal is valid.
- No model-only visual gate; "cannot judge" is a valid answer.
- No white hit flash; warm per-channel two-frame gain only, capped.
- No low-threshold bloom or brighten-the-winner selection; high threshold + emissive layer, darken the rest.
- No horizontal-FOV matching against reference footage or Street View frames.
- No 20-image review dumps; 8 images maximum.
- No lingering aberration or blur on settled frames.
- No "one prompt" claims taken at face value; check work reports, commits and redo counts.
- No code from unlicensed repos (e.g. Sora Drift, Roofline) or non-commercial repos (spiderbench); no AGPL integration (OpenMontage), no GPL integration (blosm); no OSM data for cities (house rule).
- No games, gameplay or physics engines in scope; only the feel/render/QA/process lessons transfer.

---

## 9. Evaluation order suggested by the evidence (not started)

This is a research-derived hypothesis list for the future implementation phase, not a commitment:

1. **Instrument first:** a reusable review/metrics path (8-image packets, blind A/B key separate, hook/seam/dip/loudness checks) so any later change can be judged.
2. **Audio master gate:** the bounded-candidate master loop is a concrete measured fix against the current loudness/true-peak standard.
3. **Sound craft in the current mix pipeline:** onset snap, repeated-cue rotation, hit-over-bed gain, all measured; human listening remains final.
4. **Review current motion/caption/camera/post constants** against rules 10–20 and 26–30, keeping only visible improvements; no history-dependent effects.
5. **Weather/place work only on a suitable current film beat**, with weather/place fixtures and stills/blind review; do not force it into the `money-doubles` fixture.
6. **Calibrate thresholds** on labelled Filmcraft stills/films; until then emit flags/warnings, never hard failures.

Every item must be checked against current Filmcraft deliverables and the house rules before adoption. Nothing in this file is implemented yet.
