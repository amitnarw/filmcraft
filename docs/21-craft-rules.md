# 21 - Craft rules and review tools (2026-12-27)

> **Status: default workflow for every new-standard film since 2026-12-27.** This doc indexes the Filmcraft-native implementations of the craft research dossier at [`research/2026-12-27-craft-teardown/README.md`](../research/2026-12-27-craft-teardown/README.md). The rulebook itself is [`03-rulebook.md`](../research/2026-12-27-craft-teardown/03-rulebook.md), and the measured implementation evidence is [`implementation/README.md`](../research/2026-12-27-craft-teardown/implementation/README.md).
>
> New films scaffold with `scripts/new_film.py`, build each scene with `scripts/craft_review.py` review packets, finish through the default audio master gate in `scripts/finish.py`, and pass `scripts/validate_film004.py --project`. Legacy films/archives can still use the older paths (`--no-audio-master` / `--legacy-audio`, `--legacy`, or simply not invoking the craft tools). Visual modules stay opt-in per scene only in the sense that a director chooses which ones the subject needs; `feel.ts` + `motionPost.ts` are the default starting kit and `placeDressing.ts` for any exterior/place build.
>
> All numeric thresholds are **starting values** from the research, not calibrated hard gates. Program checks flag; the owner's eye and ear remain final. No What-If factory code was copied into Filmcraft; these are clean-room Python/TypeScript implementations of the research notes.

## What is implemented (and what is not)

| Area | File | Status |
|---|---|---|
| New-film scaffold (brief, ledger, review/music/QA folders, checklist) | `scripts/new_film.py` | New; dry-run tested; creates a draft brief with music pack OPEN and header-only logs |
| Review metrics, 8-image packet, blind A/B, audio onsets | `scripts/craft_review.py` | Default per-scene and full-film review packet; tested on Film 002 preview (read-only) and synthetic onset/B-A checks |
| Audio master gate (-14 LUFS +/-1, true peak <= -1 dBTP) | `scripts/audio_master.py`; `scripts/finish.py` (default when `--audio`) | **Default finish path for new films**; legacy escape `--no-audio-master` / `--legacy-audio`. Master loop tested end-to-end on Film 002 preview copy; full finish pipe has a pre-existing bundled-ffmpeg failure on a synthetic clip unrelated to this flag |
| Sound-craft cue checks (onset 0..+1 frame late, take rotation, hit 3-6 dB over bed) | `scripts/sound_craft.py` | Default QA report before preflight; onset checked on two explicit Film 002 pairs; rotation and hit-over-bed verified by self-test only (existing Film 002 report lacks take index / per-cue bed RMS) |
| Motion-feel templates | `templates/threejs/feel.ts` | Clean-room module; strict tsc + node self-tests passed; not yet wired into any film project |
| Motion-post templates | `templates/threejs/motionPost.ts` | Same; deterministic, closed-form only (no TAA/reprojection/SSR/SSGI) |
| Weather/atmosphere templates | `templates/threejs/weather.ts` | Same; shared wind, depth rain, fog, reduced-res atmosphere settings |
| Place dressing templates | `templates/threejs/placeDressing.ts` | Same; fidelity ladder, evidence tags, advisory suspects with STALE marker, camera tolerance/LOD/drop accounting |
| Reference integration | `templates/threejs/craft-integration.example.tsx` | Example Remotion scene sampling all four modules per frame plus a place suspects report |
| Preflight project artefacts | `scripts/validate_film004.py --project` | **Default new-film preflight**: craft-review packet, audio-master report, sound-craft report, music pack `OWNER-CHOICE.md` + candidate ledger, all scene rows `APPROVED_LOCKED` |
| Existing `scripts/contact_sheet.py`, `scripts/audio_qa.py` | untouched | Used for Film 002 before/after evidence |

Not yet done: applying the visual template modules inside the current Film 002 Remotion project (that project is another session's WIP and was not edited), rendering a visual A/B of the new modules, calibrating thresholds on labelled Filmcraft stills, P7 sign-off, and the Phase 1 review-UI edit controls (separate proposal). The P7 blind/audio verdict from the earlier prototype remains pending; its key is still unopened.

## Review tools

### `scripts/craft_review.py`

```powershell
# metrics + 8-image packet with burned frame numbers + report
python scripts/craft_review.py --video out/film.mp4 --out qa/review `
  --shots projects/.../timeline.json --brief "one sentence" --camera-note "camera note"

# blind matched A/B (side order shuffled from a recorded seed; key in blind/ab-key.json)
python scripts/craft_review.py --ab-old old.mp4 --ab-new new.mp4 --out qa/ab --ab-samples 4
```

- Decodes the film once at phone-review width (default 320 px) and writes `metrics.json`, `series.json`, `report.md`, `packet.png` (at most 8 tiles, burned `fNNNNN + time`) and `tiles/*.jpg`.
- Hook check: frame 0 vs frame 2 - lit, moving, readable at phone width. Starting thresholds: luma >= 0.06, flat-colour share <= 0.55, motion >= 0.003, colourfulness >= 6.
- Loop seam: first vs last frame mean luma diff compared with the film's own frame-to-frame motion range.
- Brightness outliers: local-median window 2, threshold 0.08; dips (negative) and flashes (positive) listed separately.
- Per-shot metrics with `--shots` (accepts a list, or Filmcraft timeline JSON with `stages`, or `{"shots":[...]}`).
- Optional `--audio` + `--picture-cues`: detects energy onsets (6 dB rise over the previous 40 ms, window end as onset estimate) and matches them to picture cues; classifies 0..+1 frame late as OK. Advisory only - lead-in whooshes designed before a cut will read early.
- Blind A/B: 2 sides per row, at most 4 rows (8 images); mapping is written only to `blind/ab-key.json` and is never printed. Do not open the key until the A/B verdict is recorded. `blind/ab-metrics.json` holds side-labelled sample metrics only.
- `scripts/contact_sheet.py` is untouched; keep using it for plain sheets.

### `scripts/sound_craft.py`

```powershell
python scripts/sound_craft.py --cues cues.json --json review.json `
  [--apply-snap] [--rotate-takes] [--seed 0] [--strict]
```

Cue-sheet JSON: `{"fps": 30, "cues": [{"name", "kind", "picture_s", "audio_s", "takes", "take_index", "bed_rms_db", "hit_rms_db"}]}`.

- Onset classification: picture frame = nearest frame; 0..+1 frame late = OK, earlier = early, later = late; `snap_onset` frame-snaps into the allowed window.
- Take rotation: deterministic per-kind take index (default 3 takes); repeated consecutive take of one kind flagged.
- Hit over bed: 3-6 dB over the bed = OK; suggestion moves an out-of-band hit into the band (target 4.5 dB) and leaves in-band hits untouched.
- Starting values only; flags are advisory; no audio is decoded or played by this script.

## Audio master gate

`scripts/audio_master.py` implements a bounded temp-candidate loop:

1. Extract the mix as 48 kHz 24-bit WAV.
2. Two-pass `loudnorm` to -14 LUFS / working ceiling starting at -1.5 dBTP, repeated (max 6 rounds per attempt) until settled.
3. Encode one AAC candidate (video stream copied, never re-encoded) to a temp file and measure the encoded AAC with `scripts/audio_qa.py`'s loudness measurement.
4. Replace the delivery atomically only if the encoded file passes `|LUFS + 14| <= 1` and `true peak <= -1 dBTP`; otherwise discard, lower the WAV ceiling by at least 0.5 dB (covers measured overshoot + 0.4 dB margin), retry up to 8 encodes (hard cap 12). Never trim lossy AAC in place.
5. If no candidate passes, keep the delivery playable with its original audio (when a separate mix was supplied) and exit 1 / report `applied: false`.

```powershell
# standalone on an existing delivery copy
python scripts/audio_master.py --video out/film.mp4 --out out/film-mastered.mp4 --json qa/master.json
# with a separate mix
python scripts/audio_master.py --video out/film.mp4 --audio audio/mix.wav --out out/film-2k.mp4
```

Default finish integration (new-standard films; the gate runs automatically whenever `--audio` is passed):

```powershell
python scripts/finish.py --in raw/film.mp4 --audio mix.wav --out out/film.mp4 [--audio-master-attempts 8] [--report audio/review/finish-report.json]
# legacy/archive escape only:
python scripts/finish.py --in raw/film.mp4 --audio mix.wav --out out/film.mp4 --no-audio-master
```

Save the master result to `audio/review/audio_master.json` (copy the `audioMaster` block from the finish report, or run `scripts/audio_master.py --video out/film.mp4 --json audio/review/audio_master.json`); preflight validates it.

The master gate covers loudness and true peak only; `audio_qa.py`'s head/tail/bed/LRA checks are content/mix gates and are not changed by mastering. Audio is measured only, never played.

## Three.js/Remotion craft templates

New modules live beside the existing kit under `templates/threejs/` and are documented in [`templates/threejs/README.md`](../templates/threejs/README.md) → **Craft modules**; `templates/threejs/craft-integration.example.tsx` shows one-frame wiring into a Remotion scene. Copy only the modules a subject needs together with `frameClock.ts`, and record director intent in the brief:

- `feel.ts` - hitstop/preset table, local rate-slowmo, decaying seeded shake (`exp(-9 dt)`, vertical 0.6x, whole-pixel snap), warm two-frame gain (0.6 then 0.28, luminance capped <= 1.68, screen flash <= 0.05), telegraph wind-up (glint at 60%, tremble last 40%), asymmetric entrance/exit/hold timeline (exits 40-50% of entrance, text holds >= 1 s, landed = dead still), word stagger 60-120 ms, overlap start.
- `motionPost.ts` - speed-driven aberration offset (0 at/below settle epsilon) and centre-clean mask (central 30% untouched), bloom exposure pairs, deterministic 2x2 grain before HUD, vignette 0.32/0.28, grade saturation +0.08 / contrast +0.05, selection multiplies others down (never brightens the winner).
- `weather.ts` - one shared wind sample (three incommensurate sine frequencies) feeding rain slant, sway, cloud speed, mist, wetness and pour rate; three rain depth layers; deterministic wrapped drops; surface-appropriate splash kinds and starting budgets (640 drops / 460 beads / 180 rings); reflection/mote/moon helpers; fog end before far plane; reduced-res sky size (share clamped 0.3-0.75), history off, 16 m depth-card softness, 64^3 noise.
- `placeDressing.ts` - five-rung fidelity ladder, measured/seen/guessed evidence tags and gaps, camera FOV/position tolerances (1 deg / 1 m), 8-image blind cap, advisory suspects report (`failsBuild: false`, deterministic hash, `staleMarker: STALE` on changed inputs), shader compile budget (80 ms/program cold), LOD level, explicit drop report and route boundary helper.

All four modules are pure functions with seeded hashes, no React/three imports required, no external packages installed. Existing project code remains untouched; wiring them into a live film project is a project-side change. `feel.ts` + `motionPost.ts` are the default starting kit for new films; `weather.ts` only where the scene needs atmosphere; `placeDressing.ts` for any place/exterior build. The brief JSON template carries a `craft` block (`modules`, `director_intent_recorded`, `scene_craft_review`, `full_craft_review_packet`, `blind_ab_for_look_changes`, `sound_craft_report`, `audio_master_gate`).

## New-film workflow integration

1. `python scripts/new_film.py --project <dir> --film-number <n> --title "<clean title>"` creates the draft brief, ledgers, `review/`, `audio/review/`, `audio/music-candidates/` (with `OWNER-CHOICE.md` OPEN), `qa/craft-review/`, `qa/ab/` and `NEW-FILM-CHECKLIST.md`.
2. Copy the needed `templates/threejs/` modules and `frameClock.ts`; record intent.
3. Per scene, run `scripts/craft_review.py` and deliver `metrics.json`, `report.md`, `packet.png` + tiles with the scene review package. Look/feel changes to an approved scene use blind matched A/B (`--ab-old ... --ab-new ...`); do not open `blind/ab-key.json` until the verdict is recorded.
4. Fill `audio/review/cues.json` and run `scripts/sound_craft.py --json audio/review/sound_craft.json`; finish with the default audio master gate and save `audio/review/audio_master.json`.
5. After every scene is `APPROVED_LOCKED`, run full-film `craft_review.py --out qa/craft-review` and preflight `validate_film004.py --brief ... --ledger ... --project <project>`.
6. Templates and checklist: `templates/film004-shortform/new-film-checklist.md`, `templates/scene-review/`, `templates/music-review/`.

## Film 002 evidence (read-only; not a sign-off)

- Craft review of `airplane-window-002-preview-1080x1920.mp4`: hook lit/moving/readable true/true/true (luma 0.431, flat 0.054, colour 72.8, motion 0.0084), 0/1590 dips, 3 flashes (10.87 s, 51.93 s, 51.97 s), seam 0.00699 within p95 motion 0.02944, five shots with no advisory flags; 8-image packet + report + metrics saved.
- Audio master on a temp copy: before -21.94 LUFS / -7.57 dBTP -> after -14.05 LUFS / -1.48 dBTP PASS on attempt 1 (peak ceiling -1.5 dBTP). `audio_qa --house-14` still reports LRA 3.90 FAIL (previous LRA 5.70 WARN), head/bed/tail content failures on the voice-less preview; those are mix gates, not master-gate defects. The audio was not listened to.
- Sound craft: two explicit timeline/audio pairs from Film 002 report (outer-fail release +1.00 frame, backup-takeover thump +0.20 frame) both in the 0..+1 window; take rotation and hit-over-bed not measurable from the existing audio report fields.
- Template self-tests: strict TypeScript `tsc --noEmit` exit 0; node assertion suite covering all four modules passed (determinism, thresholds, exact-zero settle paths, STALE marker, drop accounting).
- Blind A/B tool smoke test on a matched preview copy (audio-only change): 2 rows / 4 images, key separate, side order shuffled and not printed. This is tool verification, not a visual verdict.

## House rules unchanged

- No AI image/video generation, no paid APIs, no stock footage; code is hand-coded Three.js/Remotion.
- No TAA, velocity reprojection blur, SSR or SSGI; deterministic closed-form craft only.
- Permissive sources only; clean-room code; no OSM city data.
- Audio is measured in QA; the owner listens. Program PASS never replaces human eye/ear verdict.
- Craft review packets, sound-craft reports and the audio master gate are the **default new-film path**; legacy behaviour remains reachable with explicit flags (`--no-audio-master` / `--legacy-audio`, `--legacy`, or not invoking the craft tools) for archives. Numeric findings stay advisory until calibrated.
