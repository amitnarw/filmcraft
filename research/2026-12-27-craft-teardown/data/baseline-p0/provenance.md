# baseline-p0 provenance (craft bench, P0)

This folder is ignored by git (`out/`). It is the baseline run produced on 2026-12-27.

## Benchmark beat chosen
- Fixture: `test-fixtures/pipeline/money-doubles` (recorded writer, writer-revise, director, sound replies + audio.json)
- Planned at `--format 9:16 --duration 15 --quality draft` (offline via `FACTORY_LLM_FIXTURES`; no network/LLM calls)
- Resulting plan: 26.83 s (805 frames @ 30 fps). The 15 s target is not reachable with the fixed fixture replies + the 1.15× speed cap in the planner (still 26.8 s).
- Exercises: street-block world, counter reactions (`counter-1`, `counter-2`), world event lights-out (`world-lights-out-b4`), flash transition, 12 captions, library music (upbeat) + 4 SFX cues. No narration/dialog voice: KittenTTS venv is not installed, so TTS was disabled in the render copy (otherwise the render's reassemble path fails at voice synthesis).

## Exact commands
1. Plan (writes `output/what-if-money-doubled-every-3-seconds-06eedb`):
   ```
   $env:FACTORY_LLM_FIXTURES="test-fixtures/pipeline/money-doubles"; npx tsx src/generator/generate.ts "What if money doubled every 3 seconds?" --no-render --no-story-gate --no-shop-gate --format 9:16 --duration 15 --quality draft --audio-file test-fixtures/pipeline/money-doubles/audio.json
   ```
2. Prepared render spec: copy of that plan's `spec.json` with `audio.narration.enabled=false`, `audio.dialogs.enabled=false`, `audio.voiceFiles=[]` (saved here as `spec.json`; temp original at `C:\Users\Narwal\AppData\Local\Temp\opencode\craft-bench-p0-money\spec.json`).
3. Render (offline chunked draft → `output/craft-bench-p0-money/video.mp4`; 80.4 s incl. bundle/master):
   ```
   npx tsx src/generator/generate.ts --from-spec "C:\Users\Narwal\AppData\Local\Temp\opencode\craft-bench-p0-money\spec.json" --chunked
   ```
4. Bench:
   ```
   npx tsx scripts/craft-bench.ts "output/craft-bench-p0-money" --label baseline-p0 --out out/craft-bench
   ```

## Artifacts
- Video: `output/craft-bench-p0-money/video.mp4` (sha256 `29161DFF04779CC370DF832EC6015C783BF339C53A41DE09A1708A4525472258`); 540×960 draft (spec 1080×1920, 9:16).
- Plan/report: `output/craft-bench-p0-money/{report.json,props.json}`.
- Bench: `out/craft-bench/baseline-p0/{metrics.json,report.md,contact-sheet.png,stills/}`.

## Bench results (baseline-p0)
- 6 shots, 0 flagged by code checks (hook, b1 cafe, b2 hero FS, b2-2 hero CU, b3 skyline, b4 hero).
- Hook (320 px): lit=true, moving=false, readable=false; luma 0.472, motion 0.0028 (< 0.003), flat 5%, colour 32.0.
- Loudness: −14.74 LUFS / −0.11 dBTP (true peak above the −1 dBTP gate; master.log reported peaks target −2.6 dBTP but final mp4 measures −0.11 dBTP).
- Brightness dips: 8 flagged of 805 frames (f486 −0.210, f487 +0.210, f635 +0.135, f636 −0.136, f643 −0.106, f644 +0.180, f645 +0.462, f647 −0.139).
- Seam first-vs-last: 0.3885 (not a loop gate).
- Audio onsets: 0 flagged of 0 checks — vacuous on this run: spec event SFX cues carry no `at` offset, and there are no audio cut-transitions (`audio.transitions=[]`, single scene, cuts=0).

## Determinism note (repeat draft render, new id `output/craft-bench-p0-money-r2`)
- Same bundle hash `a6e8804df8e48f28`; repeat took 57.2 s.
- Chunk cache keys and ranges were identical, but chunk `.ts` bytes differ; 419/805 decoded frames differ, all tiny pixel noise (mean MAE 0.0014, max MAE 0.0033 on the 0..1 scale, ≤1 8-bit level), ranges 369–486 and 504–804. Not byte-identical run-to-run at draft.
- Audio differs when the run id changes (the seed = run id picks different library entries: pre-master −25.4 vs −21.4 LUFS → master −14.74 vs −13.9 LUFS). Determinism checks should hold the run seed fixed.
- `craft-bench.ts` currently records no deterministic frame-hash field; the repeat check above was done separately.
