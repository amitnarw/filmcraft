# Craft bench — P7 candidate (2026-12-27, P4-active re-run)

**Status: candidate recorded; blind A/B judge pending — the user is judge #1.**
No sign-off implied. Code measurements only; nothing was played (sound is measured, not listened to) and the blind key mapping is NOT in this file.

## 0. Supersedes the first P7 attempt

The first candidate render asked for `FACTORY_CRAFT_P4=on` in the shell, but the chunked renderer did not forward env to the browser bundle, so P4 was effectively off (probe stills: `out/craft-bench/p7/p4-env-probe/`). Commit `bb7fcab` added `src/generator/render/env.ts` (allow-listed `FACTORY_CRAFT_P4`, `FACTORY_WEATHER_FILM`, `FACTORY_WEATHER_RAYMARCH` forwarded as Remotion `envVariables`, env in chunk-plan salt) and `FACTORY_RENDER_CONCURRENCY=1|6` (also in the key). The candidate below is the **P4-active** re-render.

## 1. Runs and exact commands

### Candidate (`candidate-p7`, P4 active, P2 sound craft default on, fixed audio-master)
- Temp spec copy: `C:\Users\Narwal\AppData\Local\Temp\opencode\craft-bench-p7-candidate\spec.json` (copy of `out/craft-bench/baseline-p0/run/spec.json`).
- Command (old `output/craft-bench-p7-candidate` removed first; chunks rendered fresh 2/2, reused 0):
  ```
  $env:FACTORY_CRAFT_P4="on"; $env:FACTORY_LLM_FIXTURES="test-fixtures/pipeline/money-doubles"
  npx tsx src/generator/generate.ts --from-spec "C:\Users\Narwal\AppData\Local\Temp\opencode\craft-bench-p7-candidate\spec.json" --chunked
  ```
- Run: `output/craft-bench-p7-candidate/` (`spec.json` copied in afterwards); backup copy of the active run in `out/craft-bench/p7/candidate-active-run/`.
- **Wall time 152.4 s** (generate log 144.7 s; bundle built 5.2 s hash `2010d451c2`; chunks 82.8 s + 15.5 s = 98.3 s, both rendered fresh; audio track 3.6 s; encode/mux +121.7 s; master 3 AAC attempts; final −14.16 LUFS / −2.47 dBTP; output 6.5 MB vs baseline 4.9 MB). Chunk 1's 82.8 s is much slower than the earlier P4-off render (24.9 s) and c1/c6 below (41.0/21.6 s), so some of that sample is machine variance, but P4 clearly adds work (grain/look/camera); single-sample timing, not a clean cost number.
- Bench:
  ```
  npx tsx scripts/craft-bench.ts "output/craft-bench-p7-candidate" --label candidate-p7 --out out/craft-bench/p7
  ```

### Off-control (`control-off`, same run id / audio seed as baseline, P4 off + P2 off)
- Earlier control render (pre-env commit, flags off, same picture path), artifacts `out/craft-bench/p7/control/`, metrics `out/craft-bench/p7/control-off/`.
- Command:
  ```
  $env:FACTORY_CRAFT_P4="off"; $env:FACTORY_SOUND_CRAFT="off"; $env:FACTORY_LLM_FIXTURES="test-fixtures/pipeline/money-doubles"
  npx tsx src/generator/generate.ts --from-spec "C:\Users\Narwal\AppData\Local\Temp\opencode\craft-bench-p0-money\spec.json" --chunked
  ```
- **Wall 65.6 s** (log 62.8 s; chunks 37.5 s; pre-master −25.4 LUFS matches baseline −25.38; final −14.05 LUFS / −1.50 dBTP). Baseline output folder restored unchanged (sha256 matches preserved `out/craft-bench/baseline-p0/run/video.mp4`: `29161DFF…472258`).

### Candidate concurrency repeats (same candidate spec, run id `craft-bench-p7-candidate`, P4 on)
- Same command as candidate with `$env:FACTORY_RENDER_CONCURRENCY="1"` then `"6"` (fresh output folder/chunks each time; chunks rendered fresh 2/2 each; plan global keys differ: `0b2433f31a` for 1 tab, `29a4e24508` for 6 tabs, so no cross-concurrency cache reuse).
- `det-concurrency1`: **wall 115.8 s** (log 111.8 s; chunks 41.0 + 27.4 = 68.4 s; audio 5.5 s; encode +79.6 s; master 3 attempts; 6.5 MB).
- `det-concurrency6`: **wall 78.5 s** (log 74.9 s; chunks 21.6 + 14.2 = 35.8 s; encode +44.9 s; master 3 attempts; 6.5 MB).
- Artifacts: `out/craft-bench/p7/det-concurrency{1,6}/run/{spec.json,video.mp4}`, `report.json`; bench `--no-sheet` outputs `out/craft-bench/p7/det-concurrency{1,6}/{metrics.json,report.md}`.
- Main candidate output folder restored from backup after the repeats.

### Blind A/B and packet (overwritten with P4-active candidate)
```
npx tsx scripts/review-sheet.ts blind "out/craft-bench/baseline-p0/run" "output/craft-bench-p7-candidate" --out out/craft-bench/p7/blind
npx tsx scripts/review-sheet.ts packet "output/craft-bench-p7-candidate" --out out/craft-bench/p7/candidate-packet
```
- Blind sheet: `out/craft-bench/p7/blind/ab-sheet.png` (6 paired rows), HTML `ab-sheet.html`.
- Reveal key: `out/craft-bench/p7/blind/ab-key.json` (**not read/interpreted; judge pending — user is judge #1**).
- Candidate packet: `out/craft-bench/p7/candidate-packet/packet.png` (+ `packet.json`).

## 2. Code metrics: baseline vs control-off vs P4-active candidate

All: 805 frames · 30 fps · 26.83 s draft 9:16. Same spec copy, TTS disabled, offline fixture replies.

| Metric | baseline-p0 | control-off | candidate-p7 (P4 active) |
|---|---|---|---|
| Loudness LUFS | −14.74 | −14.05 | **−14.16** |
| True peak dBTP | **−0.11 FAIL** | −1.50 | **−2.47 PASS** |
| Loudness gate −14±1 / peak ≤−1 | pass / **fail** | pass / pass | **pass / pass** |
| Hook lit / moving / readable | true / **false / false** | true / false / false | **true / true / true** |
| Hook luma / motion / flat / colour | 0.4724 / 0.00280 / 0.0502 / 31.97 | identical | **0.4901 / 0.00317 / 0.1227 / 33.24** |
| Shots flagged (of 6) | 0 | 0 | 0 |
| Brightness dips | 8/805 | 8/805 | **7/805** |
| Seam first-vs-last | 0.3885 | 0.3885 | **0.4011** |
| Audio onsets flagged/total | 0/0 vacuous | 0/0 | 0/0 vacuous |
| Determinism sha256 | `8e34b6cf…cad12` | `4d16862e…c42ea` | `179558b4…46f58` |

Candidate dips: f486 −0.216, f487 +0.215, f635 +0.138, f636 −0.139, f644 +0.197, f645 +0.232, f647 −0.130 (baseline's f643 −0.106 no longer flagged; f645 delta 0.462→0.232).

### Per-shot code metrics

| beat | subject size | luma base → cand | crushed base → cand | clipped base/cand | flat base → cand | colour base → cand | problems |
|---|---|---|---|---|---|---|---|
| hook | scene EWS | 0.4719 → 0.4892 | 0.0101 → 0.0101 | 0.0052 / 0.0050 | 0.0500 → 0.1204 | 32.27 → 33.44 | none |
| b1 | cafe WS | 0.3159 → 0.3301 | 0.0328 → 0.0306 | 0.0012 / 0.0013 | 0.1763 → 0.1676 | 27.74 → 28.36 | none |
| b2 | hero FS | 0.3582 → 0.3737 | 0.0498 → 0.0468 | 0.0014 / 0.0014 | 0.1320 → 0.1506 | 39.57 → 40.74 | none |
| b2-2 | hero CU | 0.2063 → 0.2158 | 0.1020 → 0.0910 | 0.0016 / 0.0016 | 0.1686 → 0.1900 | 38.09 → 38.81 | none |
| b3 | skyline MS | 0.6033 → 0.6220 | 0.0075 → 0.0027 | 0.0017 / 0.0017 | 0.4172 → 0.4644 | 53.68 → 54.61 | none |
| b4 | hero MS | 0.1073 → 0.1127 | 0.3562 → 0.3037 | 0.0019 / 0.0019 | 0.3589 → 0.3234 | 19.91 → 20.36 | none |

**P4-active evidence:** hook moving/readable flipped from false to true (motion crosses 0.003 threshold with P4 camera arrival/caption timing), every shot's luma/flat/colour changed materially, seam changed, dip count 8→7, output 6.5 MB vs 4.9 MB. These deltas are well outside the earlier ±1-level/card-HUD nondeterminism seen on off-path runs. Control-off matches baseline picture metrics (within noise); candidate does not.

## 3. Determinism across tabs (1 vs 6) — fails byte-identity

| run | tabs | wall | determinism sha256 |
|---|---|---|---|
| det-concurrency1 | 1 | 115.8 s | `e1b79722e878f8f7afe6eb68ba6659ac888ad5ec4bcdd7ce1e9cfc390438d26b` |
| det-concurrency6 | 6 | 78.5 s | `aca84452b3ac7aceb6746c874a3c030add9e3df42d671b39eef733afda3f7fd8` |
| candidate-p7 | auto | 152.4 s | `179558b4fb31bbd56a81df83f40d3f464e2fdbac35f0540e14d546e88f846f58` |

All three have identical code metrics/loudness/hook/dips. Full-frame decoded diff (`out/craft-bench/p7/determinism-tabs-diff.json`):
- **c1 vs c6: 224/805 frames differ, maxAbs 76**, ranges **580–635, 637–804** (b3/b4 late film; sample f603 160,494 px max 28 mean 0.414; f804 124,205 px max 50 mean 0.374).
- c1 vs auto: 44/805 differ, maxAbs 45, range 592–635 (sample f603 38,866 px max 24 mean 0.090; f0/f201/f402/f804 identical).
- c6 vs auto: 224/805 differ, maxAbs 76, ranges 580–635, 637–804 (same stats at f804 as c1 vs c6).

So 1-tab and 6-tab renders are **not byte-identical** on this beat; the differing range extends across b3/b4 card/stat/caption windows. That region overlaps the known Chrome card-HUD raster-capture nondeterminism (also seen in the earlier off-path baseline/control/candidate diffs, `determinism-diff.json`: 278–380/805 frames, ranges including 560–804). We cannot separate all of the 6-tab delta from that pre-existing nondeterminism without a fixed HUD-capture baseline, but the gate is clearly **not yet passing**: hash differs and 224/805 frames differ. `FACTORY_RENDER_CONCURRENCY` itself works (different plan keys, fresh chunks, 6 tabs is ~1.5× faster: 78.5 s vs 115.8 s). Off-path byte-identity also remains uncertified (380/805 frames differed baseline vs control at maxAbs 81) for the same card-HUD reason.

## 4. Per-rule keep/revert evidence

| Rule / phase | What was exercised | Evidence before → after | Status |
|---|---|---|---|
| P1 review tools (rules 1–9) | craft-bench + review-sheet blind/packet | instrument only; sheets/metrics produced | keep tooling; threshold calibration pending labelled stills |
| P2 sound craft (rules 36–38) | P2 default on; fixture 4 SFX, 0 beds, 0 cuts, repeated `pop_light` | pre-master −25.4 (control, P2 off) vs −25.23 (candidate, different seed + P2 on); onsets 0/0 vacuous; rotation/hit-over-bed not isolatable from seed shift | keep provisionally; **not heard — user ear pending** |
| P2 fixed audio-master | all runs | baseline −14.74 / −0.11 dBTP FAIL → candidate −14.16 / −2.47 PASS, control −14.05 / −1.50 PASS | **keep — gate fixed** |
| P3 feel (rules 10–12) | fixture has no `scene.feel` | no picture change from P3 (absent) | not exercised; keep default-off; needs feel fixture |
| P4 motion/caption/camera/post (rules 12–20, 26–30) | P4 active now (env forwarded) | hook moving/readable false→true; hook luma 0.472→0.490; flat 0.050→0.123; all 6 shots luma/flat/colour shift; seam 0.3885→0.4011; dips 8→7; 6.5 MB vs 4.9 MB | **visible deltas, keep/revert pending blind verdict**; code checks still 0 flagged; CA fringe and pure helper paths still unmeasured |
| P5 weather film tier | no weather in fixture | no change | not exercised; keep pending weather fixture |
| P6 places | street-block only | no change | not exercised on this beat; needs place beat |

*Unknown to my ear/eye:* P2 sound picks/rotation/hit-over-bed and master by listening; user's blind preference on `ab-sheet.png`; whether P4 look/caption/camera craft reads as better; P3/P5/P6 on their proper fixtures.

## 5. Cost / time

| run | wall | chunks | notes |
|---|---|---|---|
| baseline-p0 (provenance) | 80.4 s | 36.1 s | bundle 4.6 s |
| control-off | 65.6 s | 37.5 s | master fixed 2 attempts |
| candidate-p7 P4 active (auto tabs) | 152.4 s | 98.3 s (82.8+15.5) | bundle 5.2 s; single sample, first cold chunk unusually slow; master 3 attempts |
| det-concurrency1 | 115.8 s | 68.4 s | fresh chunks |
| det-concurrency6 | 78.5 s | 35.8 s | fresh chunks; ~1.5× faster than 1 tab |

No length regression (805 frames / 26.83 s everywhere). Fixed master adds bounded re-encode retries (here 3 attempts for candidate, ~25–65 s including audio track). P4 adds some per-frame cost, but the 3 timings are single samples with machine variance; treat 152.4 s as an upper sample, not a clean P4/P4-off delta.

## 6. Remaining gaps (honest)

- **P3 feel** absent from fixture (`scene.feel` absent).
- **P5 weather/atmosphere** absent from fixture.
- **P6 places** not in fixture (street-block only).
- **Audio onsets vacuous** (0 checks; single scene, no `at` offsets/cut whooshes); P2 rotation/hit-over-bed not isolated.
- **UI/HUD nondeterminism / byte-identity:** off-path baseline vs control still differs 380/805 frames (maxAbs 81) and 1-vs-6 tabs differ 224/805 (maxAbs 76), concentrated in late card/stat/caption windows; determinism gate fails until card-HUD capture is fixed. 1-vs-6 tab run is now possible via `FACTORY_RENDER_CONCURRENCY`.
- **P4 CA fringe and pure look helpers** not individually measured; P4 deltas are visible in code metrics but rule-by-rule attribution among camera/caption/transition/look/presets is not decomposed on this beat.
- **No listening / no visual verdict:** nothing played; blind judge pending (user is judge #1).

## 7. Artifacts (gitignored under out/)
- `out/craft-bench/p7/report.md` (this file)
- `out/craft-bench/p7/candidate-p7/{metrics.json,report.md,contact-sheet.png,stills/}`
- `out/craft-bench/p7/candidate-active-run/{spec.json,video.mp4,report.json,props.json}` (backup of active candidate)
- `out/craft-bench/p7/control-off/…`, `out/craft-bench/p7/control/…`
- `out/craft-bench/p7/blind/{ab-sheet.png,ab-sheet.html,ab-key.json}` (key NOT interpreted)
- `out/craft-bench/p7/candidate-packet/{packet.png,packet.json,packet/}`
- `out/craft-bench/p7/det-concurrency1/…`, `det-concurrency6/…`, `determinism-tabs-diff.json`, `determinism-diff.json`, `p4-env-probe/`
- Candidate run: `output/craft-bench-p7-candidate/video.mp4`; baseline preserved at `out/craft-bench/baseline-p0/run/` untouched.
