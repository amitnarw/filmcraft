# Benchmark evidence (2026-12-27)

**Status:** evidence recorded; candidate results are **not signed**. User blind/audio verdict pending; the user is judge #1. No audio was played during measurement; no blind key was read.
**Full source report:** [`data/p7/report.md`](data/p7/report.md). Baseline provenance: [`data/baseline-p0/provenance.md`](data/baseline-p0/provenance.md).

---

## 1. Fixed beat

- Fixture: offline `test-fixtures/pipeline/money-doubles` (recorded writer, revision, director and sound replies; TTS disabled because the local TTS environment was absent).
- Planned at 9:16 draft with a 15 s target; resulting plan was **26.83 s / 805 frames at 30 fps** (the fixed fixture responses plus the 1.15x speed cap could not reach 15 s).
- Content: street-block world, two counter reactions, world lights-out, flash transition, 12 captions, library music and four SFX cues. No narration/dialog voice.
- All three compared runs used the same spec copy and held the baseline render folder unchanged.

---

## 2. Candidate vs baseline vs control

| Metric | baseline-p0 | control-off | candidate-p7 (P4 active) |
|---|---|---|---|
| Loudness LUFS | −14.74 | −14.05 | **−14.16** |
| True peak dBTP | **−0.11 FAIL** | −1.50 | **−2.47 PASS** |
| Loudness gate −14±1 / peak ≤ −1 | pass / **fail** | pass / pass | **pass / pass** |
| Hook lit / moving / readable | true / **false / false** | true / false / false | **true / true / true** |
| Hook luma / motion / flat / colour | 0.4724 / 0.00280 / 0.0502 / 31.97 | same as baseline | **0.4901 / 0.00317 / 0.1227 / 33.24** |
| Shots flagged (of 6) | 0 | 0 | 0 |
| Brightness dips | 8/805 | 8/805 | **7/805** |
| Seam first-vs-last | 0.3885 | 0.3885 | **0.4011** |
| Audio onsets flagged / total | 0/0 vacuous | 0/0 | 0/0 vacuous |
| Determinism sha256 (frames 0, 201, 402, 603, 804) | `8e34b6cf…cad12` | `4d16862e…c42ea` | `179558b4…46f58` |

Per-shot metrics are in `data/p7/report.md` §2 and `data/p7/candidate-p7/metrics.json` / `data/p7/control-off/metrics.json`. Every shot's luma, flat-colour share and colourfulness shifted between baseline and candidate; the two card/caption-heavy late windows carry the unresolved determinism issue described below.

### What the deltas mean

- **P4 visibly changed the picture.** Hook moving/readable flipped false → true; hook motion crossed the 0.003 threshold; all six shots changed luma/flat/colour; seam and dip count changed; output grew 6.5 MB vs 4.9 MB. The change is outside the ±1-level/card-HUD noise seen on off-path repeats.
- **The fixed audio master passed.** Baseline failed true peak at −0.11 dBTP; candidate passed at −2.47 dBTP with −14.16 LUFS. Control-off (P2 off, P4 off, fixed master only? see report) also passed at −1.50 dBTP, confirming the master fix.
- **P4 attribution is not decomposed.** Camera, caption, transition and look craft were active together; the benchmark cannot say which sub-rule produced each delta. CA fringe and pure helper paths were not individually measured.
- **P2 craft effects are not isolated.** The fixture has four SFX, zero beds, zero cuts and a repeated cue; onsets are 0/0 vacuous and take rotation/hit-over-bed cannot be separated from the seed shift. It was measured, not listened to.

---

## 3. Determinism across tabs (1 vs 6) - gate fails

| Run | Tabs | Wall time | Determinism sha256 |
|---|---|---|---|
| det-concurrency1 | 1 | 115.8 s | `e1b79722e878f8f7afe6eb68ba6659ac888ad5ec4bcdd7ce1e9cfc390438d26b` |
| det-concurrency6 | 6 | 78.5 s | `aca84452b3ac7aceb6746c874a3c030add9e3df42d671b39eef733afda3f7fd8` |
| candidate-p7 | auto | 152.4 s | `179558b4fb31bbd56a81df83f40d3f464e2fdbac35f0540e14d546e88f846f58` |

- All three have the same code metrics, loudness, hook and dip results.
- **c1 vs c6: 224/805 frames differ, maxAbs 76**, ranges 580–635 and 637–804 (late b3/b4 card/caption windows). c1 vs auto: 44/805 differ (maxAbs 45). c6 vs auto: 224/805 differ.
- The differing region overlaps the pre-existing Chrome card-HUD raster-capture nondeterminism: earlier off-path baseline/control comparisons differed on 380/805 frames (maxAbs 81) in the same late window range.
- The concurrency override works and is faster (6 tabs ~1.5x faster than 1 tab), but **byte-identity is not certified on this beat**. Full diff JSON: `data/p7/determinism-tabs-diff.json` and `data/p7/determinism-diff.json`.

---

## 4. Per-rule evidence status

| Rule / phase | Exercised? | Evidence before → after | Status |
|---|---|---|---|
| P1 review tools (rules 1–9) | Instrument only | Craft bench, review-sheet blind/packet, metrics produced | Keep tooling; thresholds need calibration on labelled stills |
| P2 sound craft (rules 36–38) | P2 default on; tiny fixture | Pre-master −25.4 dB (control, P2 off) vs −25.23 dB (candidate, P2 on + seed shift); onsets vacuous | Provisionally keep; **not heard**; needs isolating fixture and user ear |
| P2 fixed audio master | All runs | Baseline −14.74/−0.11 FAIL → candidate −14.16/−2.47 PASS; control −14.05/−1.50 PASS | **Keep as gate fix candidate** (measured) |
| P3 feel (rules 10–12) | No `scene.feel` in fixture | No picture change from P3 (absent) | Not exercised; default-off; needs a feel fixture |
| P4 motion/caption/camera/post (rules 12–20, 26–30) | P4 active after env forwarding | Hook moving/readable false → true; hook luma .472→.490; flat .050→.123; all shots shifted; seam .3885→.4011; dips 8→7; 0 flagged | Visible deltas; **keep/revert pending blind verdict**; attribution incomplete |
| P5 weather/atmosphere (rules 21–30) | No weather in fixture | No change | Not exercised; raymarch dome opt-in and unrendered |
| P6 places (rules 31–35) | Street block only | No change | Not exercised on this beat; needs place beat and stills/blind review |

---

## 5. Cost / time

| Run | Wall time | Chunks | Notes |
|---|---|---|---|
| baseline-p0 | 80.4 s | 36.1 s | bundle 4.6 s |
| control-off | 65.6 s | 37.5 s | master fixed, 2 attempts |
| candidate-p7 P4 active (auto tabs) | 152.4 s | 98.3 s (82.8 + 15.5) | single sample; first cold chunk unusually slow; master 3 attempts |
| det-concurrency1 | 115.8 s | 68.4 s | fresh chunks |
| det-concurrency6 | 78.5 s | 35.8 s | fresh chunks; ~1.5x faster than 1 tab |

No length regression: 805 frames / 26.83 s in every run. The 152.4 s candidate sample is noisy; do not treat it as a clean P4 cost delta. Fixed master adds bounded re-encode retries (up to ~25–65 s including audio track on this fixture).

---

## 6. Artifacts copied into this dossier

- `data/baseline-p0/`: `metrics.json`, `report.md`, `provenance.md`, `contact-sheet.png`, `stills/`, `spec.json`, `run/{spec.json,video.mp4}`.
- `data/p7/`: full P7 artifact tree:
  - `report.md`, candidate/control `metrics.json`, stills and contact sheets
  - `blind/{ab-sheet.png,ab-sheet.html,ab-key.json}` (key copied verbatim, **not opened**)
  - `candidate-packet/packet.png` and tiles/JSON/HTML
  - `candidate-active-run/{video.mp4,spec.json,report.json,props.json}`
  - `control/`, `control-off/`, `det-concurrency1/`, `det-concurrency6/`
  - `determinism-diff.json`, `determinism-tabs-diff.json`, `p4-env-probe/`
- Source `report.md` notes the candidate run folder originally lived at `output/craft-bench-p7-candidate/` and baseline preservation at `out/craft-bench/baseline-p0/run/` in the prototype repo; copies here preserve the data for Filmcraft.
- File manifest hashes: `data/MANIFEST.md`.

---

## 7. Open questions / limits carried forward

- User blind A/B side preference and audio listening verdict are pending.
- P3 feel, P5 weather, P6 places were not exercised on this beat.
- Audio onsets 0/0 vacuous; P2 rotation/hit-over-bed not isolated; nothing listened to.
- Determinism/byte-identity blocked by the card-HUD nondeterminism; test a fixed HUD-capture baseline or fix the capture before certifying.
- P4 CA fringe and pure helpers unmeasured; camera/caption/transition/look attribution not decomposed.
- The benchmark fixture was longer than 15 s (26.83 s); future benchmarks need a fixed beat that matches the intended length and exercises sound/weather/places/feel.
