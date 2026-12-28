# 21 — Craft rules and review tools

**Status:** default workflow for every new film. This doc indexes the Filmcraft-native implementations of the research in [`research/2026-12-27-craft-teardown/`](../research/2026-12-27-craft-teardown/README.md). The rulebook is [`03-rulebook.md`](../research/2026-12-27-craft-teardown/03-rulebook.md).

All numeric thresholds are **starting values** from research, not calibrated hard gates. Program checks flag; the owner's eye and ear remain final. No external project code was copied; implementations are clean-room Python/TypeScript.

## What is implemented

| Area | File | Use |
|---|---|---|
| New-film scaffold | `scripts/new_film.py` | Creates draft brief, ledgers, review/music/QA folders, Review-UI scene config and checklist |
| Craft review metrics, 8-image packet, blind A/B | `scripts/craft_review.py` | Per-scene and full-film review packets; blind matched A/B for approved-scene look changes |
| Sound-craft cue checks | `scripts/sound_craft.py` | Cue onsets, repeated-take rotation, hit-over-bed |
| Audio master gate | `scripts/audio_master.py`, called by `scripts/finish.py` | Mandatory whenever `--audio` is supplied |
| Preflight | `scripts/validate_film.py --project` | Checks brief, ledger, craft packet, audio master, sound craft, music pack, scene log and Review-UI config |
| Motion-feel template | `templates/threejs/feel.ts` | Hitstop, decaying shake, two-frame gain, telegraph and asymmetric timing |
| Motion-post template | `templates/threejs/motionPost.ts` | Speed-only aberration, bloom pairs, 2×2 grain, vignette/grade/selection; no TAA/reprojection/SSR/SSGI |
| Weather template | `templates/threejs/weather.ts` | Shared wind, depth rain, fog, reduced-res sky setting |
| Place-dressing template | `templates/threejs/placeDressing.ts` | Fidelity ladder, evidence tags, advisory suspects with STALE marker, drop accounting |
| Reference wiring | `templates/threejs/craft-integration.example.tsx` | Example Remotion scene wiring all four modules |
| Local Review-UI Phase 1 | `review-ui/server.cjs`, `templates/review-ui/` | Structured scene config, preview, versioning, chunk cache render, QA refresh, revert, audit log |

## Review tools

### `scripts/craft_review.py`

```powershell
# metrics + up-to-8-image packet with burned frame numbers + report
python scripts/craft_review.py --video out/film.mp4 --out qa/craft-review `
  --shots <timeline.json> --brief "one sentence" --camera-note "camera note"

# blind matched A/B (side order shuffled from a recorded seed; key in blind/ab-key.json)
python scripts/craft_review.py --ab-old old.mp4 --ab-new new.mp4 --out qa/ab --ab-samples 4
```

- Decodes at phone-review width (default 320 px) and writes `metrics.json`, `series.json`, `report.md`, `packet.png` (≤ 8 tiles, burned frame/time) and `tiles/*.jpg`.
- Hook check: frame 0 vs frame 2 — lit, moving, readable. Starting thresholds: luma ≥ 0.06, flat-colour share ≤ 0.55, motion ≥ 0.003, colourfulness ≥ 6.
- Loop seam: first vs last frame mean luma diff compared with the film's own frame-to-frame motion range.
- Brightness outliers: local-median window 2, threshold 0.08; dips and flashes listed separately.
- Per-shot metrics with `--shots` (list, timeline JSON with `stages`, or `{"shots":[...]}`).
- Blind A/B writes only side-labelled metrics plus a separate `blind/ab-key.json`. Do not open the key until the verdict is recorded.

### `scripts/sound_craft.py`

```powershell
python scripts/sound_craft.py --cues cues.json --json audio/review/sound_craft.json [--strict]
```

Cue sheet shape: `{"fps": 30, "cues": [{"name", "kind", "picture_s", "audio_s", "takes", "take_index", "bed_rms_db", "hit_rms_db"}]}`.

- Onset classification: nearest picture frame; 0..+1 frame late is OK, earlier is early, later is late.
- Take rotation: repeated consecutive takes of one cue kind are flagged.
- Hit over bed: 3–6 dB over the bed is OK (advisory).
- No audio is decoded or played; the ear decides.

## Audio master gate

`scripts/audio_master.py` runs this bounded loop:

1. Extract the mix as 48 kHz 24-bit WAV.
2. Two-pass `loudnorm` toward −14 LUFS / working ceiling starting at −1.5 dBTP; repeat to settle.
3. Encode one AAC candidate (video stream copied, never re-encoded) and measure the decoded AAC.
4. Replace the delivery atomically only if `|LUFS + 14| ≤ 1` and true peak ≤ −1 dBTP; otherwise lower the WAV ceiling by at least 0.5 dB and retry up to the bounded limit (default 8, hard cap 12).
5. If no candidate passes, keep the delivery playable with original audio where possible, report `applied: false` and exit 1. Never trim lossy AAC in place.

```powershell
# standalone
python scripts/audio_master.py --video out/film.mp4 --out out/film-mastered.mp4 --json audio/review/audio_master.json
# with a separate mix
python scripts/audio_master.py --video out/film.mp4 --audio audio/mix.wav --out out/film-2k.mp4
```

Default finish integration (new films):

```powershell
python scripts/finish.py --in raw/film.mp4 --audio mix.wav --out out/film.mp4 `
  --preset presets/look-new-standard.json --report audio/review/finish-report.json
```

There is no bypass. Save the master result at `audio/review/audio_master.json` (copy the `audioMaster` block from the finish report, or run `audio_master.py --json`). Preflight validates `applied: true`, LUFS −15..−13, true peak ≤ −1.0 and attempts ≥ 1.

## Three.js/Remotion craft templates

Modules live in `templates/threejs/` and are documented in [`templates/threejs/README.md`](../templates/threejs/README.md) and `README-craft-modules.md`. Copy only what a subject needs together with `frameClock.ts`, and record director intent in the brief.

- `feel.ts` — hitstop/preset table, local rate-slowmo, decaying seeded shake, warm two-frame gain (luminance capped ≤ 1.68, screen flash ≤ 0.05), telegraph wind-up, asymmetric entrance/exit/hold timing, word stagger, overlap start.
- `motionPost.ts` — speed-driven aberration offset (zero at settle) and centre-clean mask, bloom exposure pairs, deterministic 2×2 grain before HUD, vignette, grade and selection (never brightens the winner).
- `weather.ts` — one shared wind sample driving rain slant, sway, cloud speed, mist, wetness and pour rate; three rain depth layers; deterministic wrapped drops; surface-matched splashes; fog before far plane; reduced-res sky history off.
- `placeDressing.ts` — five-rung fidelity ladder, measured/seen/guessed evidence tags, camera tolerances, 8-image blind cap, advisory suspects report (`failsBuild: false`, deterministic hash, STALE marker on changed inputs), compile budget, LOD, drop report.

All four are pure functions with seeded hashes, no React/three imports required and no external packages. `feel.ts` + `motionPost.ts` are the default starting kit; `weather.ts` only for atmosphere; `placeDressing.ts` for place/exterior builds.

## New-film workflow integration

1. `python scripts/new_film.py --project <dir> --film-number <n> --title "<clean title>"`
2. Copy needed `templates/threejs/` modules and `frameClock.ts`; record intent.
3. Per scene, run `craft_review.py` and deliver `metrics.json`, `report.md`, `packet.png` + tiles with the scene package. Use blind A/B for look changes.
4. Fill `audio/review/cues.json`; run `sound_craft.py`; finish through the audio master gate; save `audio/review/audio_master.json`.
5. After every scene is `APPROVED_LOCKED`, run full-film `craft_review.py --out qa/craft-review` and preflight `validate_film.py --project`.
6. Use the local Review-UI for structured edits, versioning and changed-chunk renders (`docs/22-review-ui-phase1.md`).

## House rules unchanged

- No AI image/video generation, no AI audio for new films, no paid APIs or stock footage.
- No TAA, velocity reprojection blur, SSR or SSGI; deterministic closed-form craft only.
- Permissive sources only; clean-room code.
- Audio is measured in QA; the owner listens. Program PASS never replaces the human eye/ear verdict.
- Craft packets, sound-craft reports and the audio master gate are mandatory for new films; numeric findings remain advisory until calibrated.
