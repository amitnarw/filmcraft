# 12 — Camera-move contract for hand-coded Three.js films

*Created 25 Dec 2026. Sealed vocabulary, pose contract and review gates for camera moves in hand-coded Three.js / Remotion shorts that clone the measured 2026 Zack D. Films picture grammar. Companion to [`09-zack-format-bible.md`](09-zack-format-bible.md) §3 and Film 003 spec [`05`](../research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md) §6.*

**Evidence tags:** `[measured]` from the 12-clip frame-level study (`07`) or Film 003; `[proposal]` house rule for our film, not a property of the references; `[unverified]` not measured at 1080p. Numeric pose values (FOV, height, ratios, thresholds, easing) are **house defaults `[proposal]`** unless tagged `[measured]`. They make moves repeatable and reviewable; they are not claims about the references' unseen Three.js code.

**Sources and attribution.** Camera-vocabulary structure, the sealed six-field move spec, look-alike pairs and failure-checklist format are adapted from `AustinZ21/cinematic-skills` (`skills/shot-director/references/{moves,instructions,foundations,review}.md`), **MIT © 2026 AustinZ21**; its `NOTICE.md` credits the move vocabulary / six-layer structure to Adrian Punk (@AdrianPunk115). Wording, values and gates here are rewritten for hand-coded Three.js; see [`T15-cinematic-skills.md`](../research/2026-12-25-tool-review/T15-cinematic-skills.md) §4. From that repo we adopt only the camera spec, pair method and review discipline — **not** its static-first / "every shot moving is a failure" / even pacing / beat-grid / audio / 4:5 defaults, which conflict with the measured 2026 format.

---

## 1. Measured grammar this contract must reproduce

| Fact | Value | Tag / source |
|---|---|---|
| Composition changes | **31.9/min median** (p10–p90 26.7–35.6, range 26.0–39.5; 238 changes / 457.6 s, n = 12) | `[measured]` 07 §0 #2, §2.3 |
| Change type | **95.8% fast continuous reframes**; 2.5% brightness-extreme / dark-impact transitions; 0.4% dissolve; **1.3% hard cuts** (3/238; only 2/12 clips have any) → 98.7% non-hard | `[measured]` 07 §0 #1, §2.1 |
| Rhythm | pooled inter-change interval median **1.40 s** (p10 0.70, p90 3.70); 25.7% < 1 s; 67.6% < 2 s | `[measured]` 07 §2.2 |
| Old Film 003 (85.6 s) | 4.2 changes/min, 6/6 hard cuts, median interval 8.43 s, 4 ~1 s fade ramps — **the grammar we are replacing** | `[measured]` 07 §0 #4, §2.4, §5 |
| Film 003 rebuild target | **25 changes / 44.9 s = 33.4/min** (17 stage entries + named IR1–IR8); **0–1 hard cut ideal**; ≤5 hard cuts only as documented fallback; 0 dissolves | `[proposal]` 05 §6.1–6.2, §6.5 |
| White flashes | 3/12 clips, one each, +32–43 luma, 1–3 frames | `[measured]` 07 §0 #11, §5 |
| Dark impact frames | 16 in 11/12 clips (0–4/clip, median 1, mean 1.33), 1–5 frames | `[measured]` 07 §0 #11, §5 |
| Fade ramps | 12 in 5/12 clips (0–4/clip, 0.3–1.0 s); old Film 003 has 4 (~1 s) | `[measured]` 07 §5 |
| House exposure target | ≤1 fade ramp (≤0.3 s); optional **one** 1–5 frame dark impact inside a snap reframe; 0–1 white flash total; never a per-cut flash template | `[proposal]` 05 §6.5 |
| Camera motion | raw dense flow 28.3 %H/s median; continuous base move under snap bursts (transition steps are 19.1% of 0.1 s steps and carry 37.6% of flow energy) | `[measured]` 07 §0 #5–6, §3 |

**Consequences:** no static-first rule, no "hold longer than comfortable", no per-cut flash, no dissolve, no fade-ramp transitions. Every stage runs a continuous base move; composition changes are overwhelmingly **snap continuous reframes**; exposure changes come from reframing into differently lit sets, not fades. Lens/post details (bloom, DoF, grain, vignette) are `[unverified]` at 480×854 — 05 §6.3's post values are house starting points only.

---

## 2. The sealed move contract

A move is sealed when these six fields are constants in the stage's camera spec (not tuned per frame):

| Field | Meaning | Rule |
|---|---|---|
| 1. Name | One term from §3 vocabulary | No device names ("drone", "crane") without a route |
| 2. Start frame `F0` | Frame index + pose `(pos, lookAt, v, h, r, focus)` | Absolute frame at 30 fps; pose is a world-space constant |
| 3. End frame `F1` | Frame index + same pose tuple | `D = F1 − F0`; continuous transitions set next `F0` pose = previous `F1` pose |
| 4. Duration + easing | `D` and a named curve from §2.1 | 0.6–3.2 s for named moves; snap reframe 0.6–1.0 s; base creep spans the stage (≤4.8 s) |
| 5. Trigger + landmark | The script beat (word/turn/number) and the world landmark | One hero landmark per beat (§6); trigger is a subject action or VO word time |
| 6. Limits / holds | Channels fixed and outcomes forbidden | Fixed channels listed; roll 0; FOV not changed with push unless declared; no clipping |

```text
u = clamp((frame - F0) / (F1 - F0), 0, 1)      # frame-pure: no clock, no RNG
e = ease(u)
pose(frame) = lerp(pose_start, pose_end, e)     # position, lookAt, fov, height, roll, focus
```

All camera state is a pure function of the integer frame (Remotion frame index). No `Date.now`, `Math.random`, `requestAnimationFrame` or CSS transitions. Seeded noise is allowed only inside the drift limits in §3. A stage has **one main move plus at most one secondary move with an explicit trigger** (e.g. orbit + rack focus at the moment a dial lights); never three simultaneous channels.

### 2.1 Easing curves and duration bands

| Curve | Formula (for `u` in 0–1) | Use |
|---|---|---|
| Linear | `e = u` | steady track / creep |
| Cubic in-out (`inout`) | `u<0.5 ? 4u³ : 1 − (−2u+2)³/2` | default for base creep, orbit, tilt, crane, rack |
| Ease-out cubic (`out`) | `e = 1 − (1−u)³` | snap arrival / settle |
| Ease-out expo (`expo`) | `u≥1 ? 1 : 1 − 2^(−10u)` | hard snap reframe arrival (tail settles 3–5 frames) |
| Ease-in cubic (`in`) | `e = u³` | first 15–20% of an insert whip only |

- **Named move band: 0.6–3.2 s** (18–96 frames at 30 fps). Snap reframe / insert whip: **0.6–1.0 s** (18–30 frames); the 0.6–0.9 s window is the default. Landing settle: 0.5–0.7 s.
- Stage duration ≤4.8 s (05 §6.2). Base creep spans the whole stage; a named move never exceeds 3.2 s; if a reveal needs longer, split into base creep + IR.
- Overshoot is capped at **≤2%** of the moving quantity and must settle within 3–5 frames. One overshoot, never oscillating.

### 2.2 Notation and lens reference (portrait 9:16; Three.js `PerspectiveCamera.fov` is vertical)

`d` = camera-to-lookAt distance; `v` = vertical FOV in degrees; `h` = camera height above stage floor (m); `r` = roll (deg, 0 = level); `θ` = orbit angle about the target; `f` = focus distance; `W`/`H` = frame width/height. Ratios are `end/start`.

| Full-frame look | Vertical FOV `v` (9:16) | Typical use |
|---|---|---|
| 24 mm | ≈53.1° | very wide, not a default |
| 28 mm | ≈46.4° | big map / architecture / crane wide |
| 35 mm | ≈37.8° | standard wide / over-shoulder |
| 50 mm | ≈27.0° | macro / detail / bill, ledger |
| 85 mm | ≈16.1° | compressed detail only |

One lens per stage base; base FOV typically **24–42°** vertical. Snap zooms/whips may change `v` by 20–35% and only inside the snap/insert window.

---

## 3. Move vocabulary and channel contracts

**Shared rules:** `lookAt` is always an explicit world point; the up vector stays `(0,1,0)` and roll is applied separately, so look-At never introduces accidental roll. Keep the hero landmark inside the central **60% W × 28–66% H** (vertically above the caption band, centre 77.5–78.4% H). Roll `r = 0` by default.

| Move | Start → end values | FOV / height / roll / lookAt | Duration + easing | Counts as composition change when |
|---|---|---|---|---|
| **Base creep** (every stage; not a named move) | `d 1.00→1.02–1.12×` OR `θ 0→6–12°` OR `x 0→0.05–0.10 W`; optional seeded drift heading 0.3–0.8° (0.1–0.3 Hz), distance 0.5–1% | `v` constant ±1.0°; `h` ±0.05 m; `r=0`; `lookAt` locked to stage hero | whole stage 1.8–4.8 s; linear or `inout`; zero delta allowed only inside a 0.5–0.7 s landing settle after a move | **Never** (stays below thresholds; micro-changes are not changes) |
| **Push-in** | base `d 1.00→0.86–0.94×` (scale 1.06–1.16×); snap/IR `d 1.00→0.55–0.82×` (scale 1.22–1.82×) | `v` constant (≤±1.5° breathing, **no compensating zoom**); `h` Δ≤0.05 m; `r=0`; `lookAt` locked on hero, hero stays central | 1.2–3.2 s `inout` (base); 0.6–1.0 s `out`/`expo` + ≤2% overshoot, 3–5 f settle (snap) | Origin is a stage entry, or a declared IR with scale ≥1.18× (below that it is creep) |
| **Pull-back** | base `d 1.00→1.06–1.15×`; reveal/IR `d 1.00→1.20–1.60×` (scale ≤0.83×) | `v` constant; `h` constant (reveal may add +0.2–0.4 m); `r=0`; `lookAt` hero, optionally one shift to a scene landmark at `e≥0.65` | 1.5–3.2 s `inout` (base); 0.6–1.2 s `out` (reveal); landing settle 0.5–0.7 s | Stage entry or declared IR with apparent scale ≤0.85×, or a new landmark entering the frame (≥10% W) |
| **Orbit** | `θ 0→8–15°` base (uncounted below 20°); IR `20–90°` (45–90° only after a still review) | `d` ±5%; `h` ±0.1 m; `v` ±2°; `r=0`; `lookAt` fixed at hero centroid; stay on one side of the 180° axis | 1.5–3.2 s `inout` (base); 0.7–1.1 s `out` (snap 45–90°) | Declared IR with `θ≥20°` where background edge content shifts, or any named IR |
| **Track** (truck / follow) | camera and `lookAt` translate together: lateral 0.08–0.12 W base; IR 0.20–0.35 W (≈0.8–2.0 m at set scale); subject drifts ≤10% W in frame, size ±8% | `v` constant; `h` ±0.05 m; `r=0`; `lookAt` = hero + constant lead offset (8–15% W along motion) | 0.8–2.6 s; linear for steady speed or `inout`; no speed pulses | Stage entry, declared IR, or background shifts ≥15% W relative to subject / a new landmark enters |
| **Tilt / pan (in place)** | pitch or yaw rotates 6–25° about the fixed camera position; `d`, `h` fixed | `v` constant; `r=0`; `lookAt` sweeps along an arc landmark A → B, lands by `e=0.85` | 0.8–2.0 s `inout` (a snap tilt uses the snap contract below) | `lookAt` landmark changes A→B, or frame centre shifts ≥25% H / W with declaration; a ≤10° in-place settle keeping the same landmark is uncounted |
| **Snap reframe** (default 2026 IR) | `pose0 → pose1` in 0.6–0.9 s (cap 1.0 s); **one dominant channel**: yaw/pitch 10–35°, or `d→0.55–0.80×` / `1.20–1.60×`, or `v` ×0.72–0.85 / ×1.18–1.35; secondary slide ≤10% W | `v` changes only if FOV is the dominant channel; `h` matched at endpoints within a set (±0.1 m); `r=0` (≤±2° accent returning to 0 by `F1`); `lookAt` lands on the new landmark by `e=0.85` and holds | 0.6–1.0 s total: `out` or `expo` arrival; `in` for first ≤20% only on a whip; motion blur peaks mid-window; ≤2% overshoot; 3–5 f settle | **Always 1** when registered as IR / stage entry. Optional 1–5 frame dark impact inside the window only; no white flash per cut |
| **Rack focus** (secondary) | focus distance `f0→f1`; planes separated ≥0.35 m or ≥2× depth, both with visible contrast/texture | camera pose nearly fixed: `d` drift ≤3%, `v` ±1°, `h` ±0.05 m, `r=0`; `lookAt` stays on the weighted midpoint or lands on the far plane | 0.6–1.4 s `inout` | Only if declared IR; otherwise a focus micro-change, not a composition change. Fails if the pull is invisible in start/end stills |
| **Insert whip** (transition only) | `F0` = outgoing last pose, `F1` = incoming first pose (no teleport); yaw sweep 25–70°, or zoom-through `v` 34°→20°→32° peaking at 45–55%, or lateral wipe 0.8–1.4 W | `v` as above only for zoom-through; `h` matched at endpoints; `r=0 ±3°`; `lookAt` travels A → B | 0.6–0.9 s (cap 1.0 s); `in` for first 15–20%, then `out`/`expo`; blur peak 45–55%; settle 3–5 f | **Always 1** (the transition / named IR) |
| **Crane / rise** | `h 1.2→3.2–4.5 m` along an arc, `d 1.00→1.40–1.90×`, pitch −5°→−25° | `v` ±2°; `r=0`; `lookAt` hero → scene landmark (or held hero for a vertical reveal) | 1.2–3.2 s `inout` (snap version 0.8–1.2 s `out`) | Stage entry or declared IR where apparent scale ≤0.85× and a new landmark/skyline enters. Pure pedestal (`h +0.3–0.8 m`, pitch/`d`/`v` constant) is uncounted unless declared |
| **Over-the-shoulder** (framing + secondary) | camera 0.45–0.75 m behind and 0.25–0.40 m lateral of the foreground shoulder; foreground shoulder/head ≤1/3 W at one edge; hero (partner) 1.2–2.0 m away | `v 32–42°`; `h` = partner eye height ±0.05 m; `r=0`; `lookAt` = partner eye line; **same OTS side for the whole exchange** | hold + creep/push ≤1.06× or 8–12° arc over 0.8–2.4 s `inout` | Only if push reaches ≥1.18×, target changes, or declared IR; the OTS setup at a stage entry counts via the stage entry |

**Vocabulary boundaries.** "Pan" is tilt's horizontal twin (rotation in place); "truck" is lateral track; "pedestal" is pure vertical translation; "dolly zoom" (push + opposite FOV) is **not** a default tool and only allowed as one declared story beat. Do not use barrel roll, FPV/drone flight or random handheld shake as defaults. Every term in the ledger must be one of the names above or "cut" / "dark-impact".

### 3.1 Sealed-spec example (illustrative numbers, real frame timing)

```text
id: IR4          stage: 8 (PJM map)      beat: s5 "PJM's reserve power" (~17.3 s)
move: snap-zoom   F0: 519   F1: 542 (0.77 s)   ease: expo
start: pos (2.10, 3.40, 1.90)  lookAt (0.00, 0.10, 0.00)  v 34.0  h 3.40  r 0.0  focus 2.90
end:   pos (1.60, 3.00, 1.50)  lookAt (0.34, 0.08,-0.12)  v 25.0  h 3.00  r 0.0  focus 1.70
dominant: FOV (v ×0.735) + pull-in; secondary: lookAt shift to 13-state + DC cluster
trigger: map pins finish staggering; label "PJM — America's largest grid operator · 13 states + Washington, D.C."
limits: roll 0 at F1; overshoot ≤2% (2 f); no zoom beyond v 25; hero label inside 28-66% H; no cut
```

---

## 4. Global FOV, height, roll and lookAt rules

1. **FOV.** One base `v` per stage from the lens table; write it in the ledger. Change `v` only as the dominant channel of a snap/insert whip (20–35%) — never combine a push with a same-direction FOV change unless declaring a dolly zoom. Base FOV breathing ≤±1.0° (push), ±2° (orbit/crane).
2. **Height.** Macro table 0.15–0.45 m; desk/ledger 0.9–1.3 m; standard eye-level 1.5–1.7 m; crane top 3.2–4.5 m. Hold `h` within ±0.05 m on push/track and ±0.1 m on orbit/snap in the same set. Match heights at continuous transition endpoints so no jump-cut step appears. Keep lookAt elevations consistent with lens height (no hidden horizon kick).
3. **Roll.** `r = 0` at rest and at every stage start/end. Only a snap/whip may carry a ±2–3° accent, returning to 0 by `F1`. Never accumulate roll; no barrel roll. If a story beat truly needs a Dutch angle, declare it as a held constant and reset it before the stage ends (house default: don't).
4. **lookAt.** Explicit world position on the hero landmark or eye line. When the subject moves, damp only the target (no lag on camera position). Land on the target by `e = 0.85` and hold. Keep the hero inside central 60% W × 28–66% H; captions occupy centre 77.5–78.4% H. Do not pass the camera through geometry (near plane 0.05–0.1 m; check the full path, not just endpoints).
5. **Determinism.** Every channel is a pure function of integer frame. All random drift is seeded per stage; no wall clock, no per-frame texture regeneration, no CSS transitions. This is also what makes the stills tests below reproducible.

---

## 5. Composition-change definition and ledger

A **composition change** is one counted event when any of these happens and is recorded in the camera ledger:

- **A — stage entry:** the first frame of a new stage (even when the transition is a continuous whip/match).
- **B — named internal reframe (IR):** a snap reframe completes per §3 (0.6–1.0 s, new framing) inside a stage; IR1–IR8 are named in 05 §6.2.
- **C — landmark change:** `lookAt` switches from hero landmark A to a sustained new hero landmark B (not a passing occluder or a micro pop).
- **D — framing-scale / centre change:** apparent hero scale changes **≥18%** (`d` or `v` ratio ≤0.85 or ≥1.18) or frame centre shifts **≥25% W/H**, and the change is declared.
- **E — new view by travel:** background layer shifts **≥15% W** relative to the subject (track) or orbit **≥20°**, so the frame reads as a new view.

**Not a composition change:** base creep below the thresholds; micro-changes (red line draw-on, LED flicker, pin pop, count-up, needle tick, steam, paper lift, stamp, seal, glow pulse — 2–4 running per stage); caption chunk swaps; focus-only racks not declared as IR; lighting flickers; the 1–3 frame transient inside a transition (the arrival counts once). Never inflate the count with micro-changes or fake cuts, and never leave a threshold-crossing move uncounted.

**Ledger fields (one row per declared change):** `id (S01–S17, IR1–IR8) | F0 | F1 | move name | start pose | end pose | v, h, r | hero landmark | beat id + VO time | transition in (match/whip/dark-impact/declared cut) | counted (yes/no)`. Budget: **25 changes / 44.9 s = 33.4/min**; **0–1 hard cut ideal** (≤5 documented fallback, continuous share ≥80%); no dissolves; every stage ≤4.8 s; quiet stretch ≤3 s; 1-s tile jumps ≥40/min (05 §6.5). Cross-check that 17 stage entries + 8 IRs = 25 rows are all realised.

---

## 6. Mapping beats to visual landmarks

**Rule: one primary landmark per sentence; one hero readout per turn or number.** The camera's job is to arrive at that landmark when its beat is spoken; everything else in frame is context.

1. **One sentence → one hero landmark.** The landmark is a physical object in the set (bill line, meter disc, rack LED wall, transformer, map cluster, gauge needle, ledger stack, signature, window) — not a HUD card and not the caption. Two competing hero readouts in one frame is a fail.
2. **One turn → an arrival.** When a sentence turns (`But`, `So`, `Then`, `Now`, `Because`, `You see`, `Until`), the turn word is carried by the stage entry or a named IR arriving at that landmark, timed so the landmark is framed by the turn word. A turn does **not** add a second landmark.
3. **One number → one anchored in-world readout.** Each numeric/date/scope beat gets exactly one hero chip anchored to the landmark, using claim-guard text from 05 §4.4, held **≥1.5 s** and legible in silhouette at 144×256. If a sentence carries two facts, group them on the same landmark (e.g. "$28.92/MW-day · 2024/25") or split the sentence — never two focal landmarks.
4. **Timing.** Build the VO word times first (forced alignment against the final voice), then set camera windows: the landmark must be on screen at the beat's first word; a snap arrival starts so `lookAt` lands on the new landmark at the beat word (or ≤0.15 s before). Chip on/off is driven by the same beat table. Every row in 05 §6.2's beat column "script beat" maps to one stage or IR row.
5. **Composition.** Put the landmark in the hero zone (central 60% W × 28–66% H), clear of the caption band; attach graphics to the object (decal, glow, needle, seal, paper) so a still reads as a film frame, not a dashboard.
6. **Verify.** Each beat gets one start / arrival / hold still. Check at 144×256: landmark readable without the caption; number/date readable; no competing focal point; turn word lands on the arrival. This is the manual form of the beat-to-visual assertion in 05 Addendum A4: every beat/turn/number maps to a stage/IR/chip within tolerance, all 25 changes realised, guard chips ≥1.5 s.

### Worked mapping — Film 003 rebuild (timings from 05 §6.2; claims from §4.4)

| Beat | Stage / IR window | Hero landmark (one per beat) | Camera event | Anchored readout / note |
|---|---|---|---|---|
| s1 hook | S1 0.0–2.2 s | Hero bill + rising red line (macro) | Macro push 1.05→1.18× + drift; line draws 0.3–2.0 s | In-world bill header "FILMCRAFT"; frame 0 = bill/world; caption ≤0.10 s |
| s1→s2 | S2 2.2–4.2 s | Analog meter disc / dial; bill stays foreground context | 20° orbit + rack focus glass → dial (trigger: disc spin) | Diegetic "AI" tag on meter label; small LED |
| s2 (C2/C3) | S3 4.2–6.5 s + **IR1 ~5.1 s** | Data-hall rack / LED wall | Dolly through aisle + rise; IR1 snap push to rack/LED wall | "AI data centers" label, LEDs; end whip to substation |
| pause 0.4 → s3 question; s4 ("Because… / pays… / spreads…") | S4 6.5–8.9 → S5 8.9–11.4 (**IR2 ~10.2**) → S6 11.4–13.6 → S7 13.6–16.0 (**IR3 ~14.8**) | Substation transformer → transformer cutaway interior → idling plant → home meter / bill-line inset | Crane up past roofline + tilt down (S4); push-through casing (IR2); low glide + slight crane (S6); lateral wire glide + tilt-down reframe (IR3) | "READY" tag, "ON CALL" label, steam, flow ribbons; new lines visible; every clause keeps one hero |
| s5 (PJM) + numeric #1 | S8 16.0–18.5 (IR4 ~17.3) → S9 18.5–20.8 | PJM 3D relief map cluster → reserve-price gauge / ledger | Pull-back/whip from paper → map, top-down push + drift, IR4 snap zoom to 13-state + DC cluster; S9 low orbit + push-in, rack focus | "PJM — America's largest grid operator · 13 states + Washington, D.C." then "$28.92/MW-day · 2024/25 delivery year · starts June 2024 · reserve power" (≥1.5 s) |
| s6 "But…" + numeric #2 | S10 20.8–25.6 s + **IR5 ~23.2 s** | Auction board → cap gauge needle | Whip along gauge needle into board, top-down 15° arc, bars rise; IR5 snap reframe to needle slam + overshoot | "Dec 22, 2026 · 2029/30 BRA · $337.83/MW-day at cap · 4th cap in a row"; optional derived ≈11.7× only if signed off |
| s7 (monitor → estimate) + numeric #3 | S11 25.6–28.4 (IR6 ~27.0) → S12 28.4–31.2 | Monitor "ESTIMATE" panel → 3D ledger stack | Push/zoom into UI panel + rack to ledger card; slow orbit 20° around growing stack | "Monitoring Analytics — PJM's independent monitor"; "$29.4B ($29,368,774,465) · to capacity costs · four earlier auctions · excludes Dec 2026 · cost of keeping enough power on call" |
| s8 "Then…" | S13 31.2–33.4 (IR7 ~32.5) → S14 33.4–35.5 | Signed document / date → new interconnection site | Overhead arc + push-in to signature/date (IR7); lateral dolly + 15° orbit revealing dedicated line | "Signed Dec. 3, 2026 · H.R. 2347 / P.L. 119-155"; then glow line to own meter, "new = own" |
| s9 (return) | S15 35.5–38.8 s + **IR8 ~36.8 s** | Hero bill circled existing line (same fold/line/lamp) | Whip/zoom along new cable → bill macro; slow push to line; IR8 snap/push macro reframe to circled line | "STILL THERE"/unchanged stamp; no new counter; hold 0.4 s after s9 |
| s10 landing | S16 38.8–41.8 → S17 41.8–44.9 | Bill + mug → lit kitchen window in dark house | Continuous pull-back 1.1→1.0× + slight tilt; then pull-back 1.2→1.0× + crane up 10°, settle 0.5–0.7 s | No new graphic; final caption hold to end or clear 0.30–0.45 s before end; no end card/CTA |

---

## 7. Look-alike pairs for stills review

**The method.** Most camera bugs are a wrong physical channel, not a bad value: the label says "zoom" while the code pushes, or "tilt" while the code changes height. Before a stage is accepted:

1. Render **two matched stills** — start pose and end pose (or 20% / 80% of the move) — from the same build, same frame-pure state, same captions/grade; lay them side by side at 270×480 (and 144×256 silhouette). Add a third mid-whip frame for transitions.
2. Ask **"which physical quantity changed?"** and point to the evidence in the two stills. Match the answer to the code channel (position, rotation, FOV, focus, height). If you cannot name the difference from the stills, the move is too weak, or it is mistimed/mislabelled.
3. For texture/time pairs (handheld vs gimbal, long take vs slow motion, hold vs dead frame) stills are necessary but not sufficient: also inspect a 0.5 s clip or a frame-difference strip.
4. Fix the channel or the label, re-render the same stills, and repeat **≥3 rounds** before the motion preview. Keep the stills in one folder per film and compare against the 2026 contact tiles at phone scale. This is the target-frame / test-still loop adapted from T15 (P2).

| Pair | A: channel signature | B: channel signature | Two-still test | In this contract |
|---|---|---|---|---|
| **Pan vs truck** | yaw rotation about fixed position | camera + lookAt translate sideways | A: scene sweeps, no parallax; B: near layers slide past, far layers lag | Pan = tilt family (≤10° in-place settle) or whip; travel = track |
| **Tilt vs pedestal** | pitch about fixed position | height translates, pitch fixed | A: verticals converge / horizon pivots; B: level stays, layers shift vertically | Tilt for reveals; pedestal only with a trigger; crane if both change |
| **Zoom vs push/pull** | FOV changes at fixed position | position moves along lookAt | A: uniform scale, zero parallax; B: foreground grows faster than background | Push/pull is the default; FOV changes only as snap/whip zoom |
| **Crane vs pedestal** | height + distance + pitch along an arc | height only, lens level | A: scale and angle change together; B: pure vertical translation | Crane for scale reveals; pedestal for clearing an obstacle |
| **Orbit vs pan** | camera travels around fixed target | camera rotates in place | A: subject centred, background slides opposite; B: background turns with no parallax | Orbit base 8–15° / IR 20–90°; pan as in-place tilt family |
| **Rack focus vs push/zoom** | focus distance only | geometry scales | A: object sizes/positions identical, edge acutance swaps; B: sizes change | Rack is secondary; needs two readable planes |
| **Handheld vs gimbal** (drift vs clean glide) | seeded zero-mean drift: 0.3–0.8° heading, 0.1–0.3 Hz, 0.5–1% distance | smooth eased path, no jitter | One frame can't tell; use overlay / 0.5 s strip: drift zero-mean vs monotonic | Only seeded drift in the stated limits; no sine float or random shake |
| **Barrel roll vs Dutch angle** | continuous rotation about the lens axis | one fixed tilt held | Horizon angle changes through the pair vs stays constant | No barrel roll; Dutch avoided, declared and reset if used |
| **Dolly zoom vs zoom/push** | push + opposite FOV change holding subject scale | one channel only | Subject size held while background scale changes vs both change | Not a default; at most one declared story beat |
| **Long take vs slow motion** | duration/continuity, real-time path | time remap / frame-rate change | Stills identical; use clip timing and stage clock | Stages 1.8–4.8 s, continuous reframes; no slow motion |
| **Creep / hold vs dead frame** | base creep + seeded drift + micro-motion | all channels zero | Start/end stills differ in pixel diff / luma; B is identical | Every stage gets A; B fails (§8) |
| **Insert whip vs hard cut** | continuous blurred sweep, matched endpoint poses | single-frame jump with quiet neighbours | Mid-whip frame (45–55%) is a smear connecting both views; cut has no connecting frame | Whip/match preferred; hard cuts 0–1 ideal |

---

## 8. Failure checklist (camera QA gate)

Check every stage ledger row, two-up stills, 0.5 s clip, and the final `flash_check.py` table before calling picture done.

| Failure | Looks like (code / still / clip) | Gate / fix |
|---|---|---|
| **Dead frame** | Base creep missing (`F0==F1` or zero delta); start/end stills identical over ≥0.25 s with no micro-motion, light or caption change; a stage sits static "to let it land" | Every stage carries base creep + 2–4 micro-changes; zero camera delta allowed only in a 0.5–0.7 s landing settle; quiet stretch ≤3 s and 1-s tile jumps ≥40/min (05 §6.5). Per-frame pose delta ≠ 0 outside settles |
| **Unmotivated drift** | Heading/distance wanders with no landmark or beat trigger; constant offset bias; camera floats while the subject action is elsewhere; "moves to look expensive" | Drift only as zero-mean seeded noise inside §3 limits; every substantive move names a trigger + landmark. Ask: why does the camera move, and what does it reveal? |
| **Motion sickness** | Orbit + roll + FOV pump + push stacked; orbit >90°; two snaps <0.6 s apart; FOV pumping; unseeded shake; whip without blur/settle | One dominant channel; angular/speed limits in §3; roll returns to 0; max one snap per 0.6 s; watch the phone-width clip 3× in a row; cut the secondary move |
| **180° / eyeline break** | Screen direction flips across a transition (object exits right, enters left); OTS switches side or crosses the axis without a neutral; lookAt misses the partner's eye line; orbit crosses the line | Top-down stage map with travel arrow + axis line; fixed OTS side; neutral insert before any crossing; match eyeline height ±0.05–0.1 m; compare consecutive start/end stills for screen-direction continuity |
| **Jump-cut frame** | One-frame teleport inside a "continuous" move (off-by-one `F1`/`F0`, wrap, wrong scene offset); an undeclared hard cut hidden in a whip; endpoint poses not matched | Continuous transitions: next `F0` pose = previous `F1` pose in pos/lookAt/v/h/r (±small tolerance). Strict single-frame diff at every declared change; all cuts in ledger; **0–1 hard cut ideal**, ≤5 fallback documented; no dissolves |
| **Flash / fade misuse** | White flash >0–1 total or a flash on every cut; fade ramps >1 or >0.3 s; fade used as a transition; hard cut on every stage boundary; dark dip outside a snap window | Run `python scripts/flash_check.py FINAL.mp4 --json qa/flash.json` (default gate: >1 white, >4 dark impacts, >1 fade ramp fails; use `--max-dark 1` for the 05 §6.5 house target and read every row — any fade >0.3 s, dark impact outside a snap, or second white flash is a review fail). Reframe into a differently lit set instead of fading |
| **Static-first / anti-motion rule** | "Hold longer than comfortable", "try a static version first", or treating motion on every shot as a failure (T15 repo defaults) | Reject for this format: reference is 95.8% continuous reframes; every stage moves; motion carries attention between beats |
| **Subject–camera fight** | Subject advances while camera pushes with no distance budget; subject fills/crops; subject slides to frame edge | Lock subject size ±8% and a minimum subject distance; decide whether the camera meets, waits or backs away; set hero zone explicitly |
| **Move + zoom stacked** | Push plus same-direction FOV change read as accidental dolly zoom; background perspective warps | Hold `v` constant during push/pull unless FOV is the single dominant snap channel (or a declared dolly zoom) |
| **Device name with no route** | "Crane", "drone", "orbit" in the ledger without start/end pose or path | Six fields mandatory; a term with no `F0/F1/pose` fails schema check |
| **Too many moves** | Three+ simultaneous channels, or a second move with no trigger | Main + one triggered secondary max; split the stage or drop the secondary |
| **Random shake / sine float** | Per-frame random jitter, non-seeded noise, non-zero-mean wobble | Seed everything; drift only in §3 limits; no slow wobble as faux handheld |
| **Count / label drift** | Micro-change counted as a composition change, or a real threshold-crossing IR missing; hard cut count ≠ ledger; IR not named | Ledger reconciles to 25 rows (17 + IR1–IR8); thresholds in §5; audit 1-s tile-jump and quiet-stretch proxies; waivers logged as deviations, not silently ignored |
| **Caption / hero collision** | Hero landmark or chip sits in the caption band (77.5–78.4% H), or camera drags focus off the number while it is spoken | Hero zone 28–66% H; chips attached to objects; verify at 144×256 and 270×480 stills |
| **Geometry clipping** | Camera or near plane passes through foreground geometry mid-path | Check the full path, not just endpoints; raise near plane to 0.05–0.1 m; widen clearance or shorten the move |
| **Hidden dissolve / slow drift instead of reframe** | Gentle cross-dissolve or long slow push used where a snap reframe should land the beat | Use a 0.6–1.0 s snap reframe (or whip/match) for changes; dissolve share in references is 0.4% |

---

## 9. Sources and links

- Measured pacing, motion, captions, exposure: [`07-frame-level-motion-captions.md`](../research/2026-12-24-reference-study/07-frame-level-motion-captions.md) §0 #1–#11, §2, §5, §7 (n = 12 2026 refs, 457.6 s, 480×854 ~30 fps; old Film 003 1080×1920 30 fps).
- Film 003 rebuild stages, IR1–IR8, lighting/post/caption targets and gates: [`05-synthesis-film003-rebuild-spec.md`](../research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md) §6.1–6.7 (plus Addendum A2/A4 for character beats and clean-room QA patterns).
- Operating summary: [`09-zack-format-bible.md`](09-zack-format-bible.md).
- Camera vocabulary structure, sealed spec, pair method, failure-list form and flash-check idea: `AustinZ21/cinematic-skills` (MIT © 2026 AustinZ21), reviewed in [`T15-cinematic-skills.md`](../research/2026-12-25-tool-review/T15-cinematic-skills.md); repo `NOTICE.md` credits Adrian Punk (@AdrianPunk115) for the move vocabulary / six-layer structure. Nothing from its AI prompt templates, `still-to-film` pipeline or pacing/audio defaults is adopted.
- Exposure QA CLI: [`scripts/flash_check.py`](../scripts/flash_check.py) — Windows-friendly standalone (`cv2` + `numpy`), native-fps luma scan, prints a compact table, `--json out.json`, `--csv luma.csv`, non-zero exit above budgets. Defaults match 07's definitions (rolling median 11 f at 30 fps, ±25 luma spikes, fade window 0.2–1.0 s, Δ≥45, reaches <22 or >235); `--fade-active 0.5` rejects long flat-hold + step windows if you want gradual-only ramps.
