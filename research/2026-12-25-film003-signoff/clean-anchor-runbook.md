# Film 003 v4 — Clean voice anchor runbook (owner, ~10 min recording)

*25 Dec 2026. Scope: replace the TEST-ONLY proxy splice anchor with a clean consented human anchor for Film 003 v4, then regenerate Blocks 1–3 and audition. Only file written by this runbook task: this document.*

## 1. Why this is required

- Every current v4/v3-proof take is cloned from the Filmcraft reference-study **proxy splice anchor**, `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-24-reference-study\data\pilot_s8\anchors\anchor_proxy_splice_L2t1_L4t1.wav` — a TTS-derived splice marked **TEST-ONLY** (`power-bill-v3-proof\audio\README.md`, `power-bill-v4\audio\README.md`, `out\takes_report.md`). It is **not production voice and not shippable**.
- VoxCPM2 is reference-only cloning (`generate(text=..., reference_wav_path=...)`): the anchor sets the production voice identity, and **all takes in all three blocks are clones of it**. One anchor, one style for the whole film; no per-line prompts, no second voice.
- The pacing pilot (`Filmcraft\research\2026-12-25-voice-pacing-pilot\00-REPORT.md`) failed pace (2.735 wps vs 3.08–3.10 target), f0 spread (17.99 st vs ≤5 st), and drew low-voiced outliers with the proxy anchor; a clean human anchor is untested and must be heard.
- **Audition is mandatory**: metrics only catch gross failures; a human must listen to the anchor and to every take before any final use.

## 2. What to record (do this once, ~10 min)

| Item | Guidance |
|---|---|
| Length | **6–30 s** of continuous voiced speech; aim for **~20–25 s** (so one take is comfortably usable) |
| Style | Same **neutral, calm, conversational** read the film wants. Talk to one person across the table — not an announcer, not a whisper |
| Language | English |
| Pace | Natural, **~2.8–3.3 words/s** (about 56–80 words in 20–25 s). Do not rush or artificially slow |
| Content | Anything comfortable and unrelated is fine: 2–3 sentences from `Filmcraft\research\2026-12-25-film003-conversation-first\script.md`, or simply **talk about your day** for ~20 s |
| Clean | **Dry only** — no music, no bed, no SFX, no noise, no long pauses, no laughter/um/restarts inside the take |
| Format | **Mono**, WAV/FLAC preferred, **48 kHz preferred (44.1 or 48 kHz accepted)**, PCM16/24. Good phone `m4a` is acceptable if converted to mono 48 kHz WAV (don't over-process) |
| Takes | **3 takes** (`take1`–`take3`); keep all, don't delete the "bad" ones |
| Processing | **None** — no EQ, denoise, compression, normalisation, reverb or "enhance". Only trim silence later; peak ≤ −3 dBFS (leave headroom, don't hit 0) |

### Mic / room (phone or earbud mic is fine)

- Quiet room; close windows/doors, turn off fans/AC/TV; **airplane mode** on the phone; soft furnishings (bed/sofa/curtains/wardrobe) help absorb echo.
- Hold the mic/phone **15–20 cm** from your mouth, **slightly off-axis** (not straight into the breath stream) to avoid plosives and wind blasts. Keep the distance steady across all 3 takes.
- Do a 5 s test, listen back on headphones for hiss, hum, room echo, keyboard/chair noise; fix the room, not the file.

### Consent (mandatory, keep with the file)

Only record and clone a voice **you own or have explicit permission to clone** (yours, or a consented adult's). Keep a short written sidecar signed/dabbed by the speaker:

> I, [name], recorded these anchor takes on [date] for Film 003 v4. I consent to my voice being used as the reference anchor to clone/synthesise narration for this film and its distribution. I confirm this is my own voice and I have not copied or impersonated anyone else. Signed: [name], [date].

## 3. File naming and where to put it

Put the three takes in a **new** folder (create it):

```
C:\Users\Narwal\Desktop\projects\remotion\power-bill-v4\audio\anchors\
    clean-anchor-take1.wav
    clean-anchor-take2.wav
    clean-anchor-take3.wav
    clean-anchor-consent.md      (the signed line above, speaker, date)
    clean-anchor-transcript.txt  (exact words spoken per take, if you know them)
```

- **Do not overwrite or modify** the proxy anchor (`...\reference-study\data\pilot_s8\anchors\anchor_proxy_splice_L2t1_L4t1.wav`) or the existing v4 proxy takes in `power-bill-v4\audio\out\`. They stay for comparison only.
- Record the file hash with the consent sidecar: `Get-FileHash -Algorithm SHA256 <file>` (PowerShell).

## 4. Pre-flight checks the agent runs on receipt

Run before any generation; reject/re-record if any hard gate fails (`s8`/`05` anchor gate + owner checks):

| Check | Gate |
|---|---|
| Duration / voiced | 6–30 s total; **>6 s voiced**; voiced frames ≥30% of trimmed frames (warn <50%) |
| Clipping | **No clipping; trimmed peak ≤ −3 dBFS** (raw peak below 0 dBFS; don't "fix" with gain) |
| Noise floor | **≤ −45 dBFS** (20 ms RMS frames in leading/trailing silence / quietest frames) |
| Format | **48 kHz mono PCM16 WAV** (44.1 kHz or m4a accepted and converted to 48 kHz mono PCM16) |
| ASR sanity | faster-whisper `small.en` (CPU int8, beam 5) transcript matches the intended words ≥95% after number/punctuation normalisation and is English speech, not noise |
| f0 / pace | `librosa.pyin` (65–350 Hz, frame 2048, hop 512): f0 median 110–205 Hz; 2 s phrase-median IQR ≤5.0 st over ≥3 valid blocks; phrase span ≤10 st; no internal gap >0.8 s; pace **~2.8–3.3 wps** (report median + per-take wps) |
| Human listen | Owner hears each take: clean, natural, timbre is "the voice", no clicks/hum/echo → pick the anchor take (usually `take1` if clean, else next) |

## 5. Production regeneration plan (proxy anchor → clean anchor)

**Inputs/constants (unchanged recipe):** VoxCPM2 `openbmb/VoxCPM2`, lean loader `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-24-reference-study\scripts\s8_lean_load.py` (bf16, CUDA, RTX 3060 Laptop 6 GB, **peak VRAM ~6.2 GB**, offline HF cache); generation python `C:\Users\Narwal\Desktop\projects\remotion\.tts\voxcpm2\.venv\Scripts\python.exe`; analysis python = system Python with `librosa`/`soundfile`; ASR `faster-whisper small.en` (system Python). Params: `cfg_value=2.0`, `inference_timesteps=20`, `normalize=True`, `denoise=False`, `retry_badcase=True` (max 3, ratio 8.0).

**Script edits needed (agent, ~15 min):** copy `power-bill-v4\audio\scripts\gen_block.py` to a clean run (or add `--anchor`), point `ANCHOR` at `audio\anchors\clean-anchor-take1.wav` (chosen take), set `OUT = audio\out-clean\` so proxy takes in `out\` are never overwritten; add Block 1 (`block1.txt` copied from `power-bill-v3-proof\audio\block1.txt`, `DEFAULT_SEEDS["b1"] = [1103, 2103, 3103]`). `trim_measure.py` and `asr_worker.py` currently accept only `b2|b3` — add `b1` (same functions; mirror `power-bill-v3-proof\audio\scripts\trim_measure.py`). `assemble_report.py` `BLOCK_META` needs a `b1` entry. Re-check `block1/2/3.txt` are verbatim from `script.md` (B1 62, B2 33, B3 43 whitespace words = **138 words**); claim sign-off is still open, so if wording changes, update the `.txt` files and recount first.

**Generation — 3 takes per block, one `generate()` call per whole block per take, same `(calm, conversational) ` style prefix prepended once, no per-line prompts:**

```powershell
# from C:\Users\Narwal\Desktop\projects\remotion\power-bill-v4\audio
# generation venv:
& "C:\Users\Narwal\Desktop\projects\remotion\.tts\voxcpm2\.venv\Scripts\python.exe" scripts\gen_block.py b1
& "C:\Users\Narwal\Desktop\projects\remotion\.tts\voxcpm2\.venv\Scripts\python.exe" scripts\gen_block.py b2
& "C:\Users\Narwal\Desktop\projects\remotion\.tts\voxcpm2\.venv\Scripts\python.exe" scripts\gen_block.py b3
```

- Seeds convention: **B1 1103 / 2103 / 3103**, **B2 1203 / 2203 / 3203**, **B3 1304 / 2304 / 3304**. If a take fails Tier 1 / ASR (see below), **max one extra take per block** with next seed via existing flag: `scripts\gen_block.py b1 --extra 4103` (B2 `4203`, B3 `4304`).
- **Timing:** each take is one draw (~11–19 s audio); measured ~60–135 s per take + ~55 s model load → about 7 min per 3-take block measured on the RTX 3060 Laptop; budget **~3–4 min/take and ~15–25 min GPU per block set** including load/one extra. VRAM ~6.2 GB. Do not run heavy jobs concurrently.

**Trim / measure / ASR (system Python, per block):**

```powershell
python power-bill-v4\audio\scripts\trim_measure.py b1   # (after b1 support added)
python power-bill-v4\audio\scripts\trim_measure.py b2
python power-bill-v4\audio\scripts\trim_measure.py b3
python power-bill-v4\audio\scripts\asr_worker.py b1
python power-bill-v4\audio\scripts\asr_worker.py b2
python power-bill-v4\audio\scripts\asr_worker.py b3
python power-bill-v4\audio\scripts\assemble_report.py b1 b2 b3
```

- Tier 1 hard gates (same as `trim_measure.py` / `assemble_report.py`): voiced ≥15% · f0 median 110–205 Hz · wps 2.4–3.8 (soft preferred 2.6–3.1) · max energy pause ≤0.90 s · ASR content ≥95% (number-normalised). Trim: `librosa.effects.trim(top_db=35, frame 1024, hop 256)` + 20 ms pre / 40 ms post, 10 ms raised-cosine fades, no gain change.
- Report outputs land in `out-clean\<block>_takes_metrics.json` + `takes_report.md`; take peaks are not gain-matched — set gain in the mix.

**Human audition (mandatory, all takes per block, owner/ear):** listen to every take of every block; fill the sheet below. Include one **B1 → B2 → B3 back-to-back** pass (chosen or recommended takes) for identity/pitch continuity, and a pass of all takes per block. Decide `keep/reject` on naturalness, timbre/identity, emphasis and landing — not metrics alone.

| File | Block | Duration s | wps | f0 median Hz | ASR norm | Keep / Reject | Notes (naturalness, timbre, pauses, emphasis) |
|---|---|---:|---:|---:|---:|---|---|
| `out-clean\b1-take1-trim.wav` | B1 | | | | | | |
| `out-clean\b1-take2-trim.wav` | B1 | | | | | | |
| `out-clean\b1-take3-trim.wav` | B1 | | | | | | |
| `out-clean\b2-take1-trim.wav` | B2 | | | | | | |
| `out-clean\b2-take2-trim.wav` | B2 | | | | | | |
| `out-clean\b2-take3-trim.wav` | B2 | | | | | | |
| `out-clean\b3-take1-trim.wav` | B3 | | | | | | |
| `out-clean\b3-take2-trim.wav` | B3 | | | | | | |
| `out-clean\b3-take3-trim.wav` | B3 | | | | | | |
| *B1→B2→B3 back-to-back* | all | total: | | | | | continuity / one-voice check |

**Re-conform (only if durations change):** assembly is **voice-locked** (`power-bill-v4\EDIT-PLAN.md` — shots conform to voice block durations: mix bed/SFX, forced-alignment captions via faster-whisper, burn captions/caveats, master, QA). If the clean-anchor takes change block durations, re-run the mix/caption/render/QA pipeline on the new takes (v3-proof reference commands: `power-bill-v3-proof\scripts\build_mix.py`, `build_captions.py`, `render_proof.py`; QA `Filmcraft\scripts\audio_qa.py` and `flash_check.py`); if durations match, audio swap + QA and re-render only what changed. Full film mix targets: **−11 ±1 LUFS integrated, TP ≤ −1 dBTP, LRA 6–8**, bed floor −16 ±3 dB rel speech, tail 0.55–0.65 s, last 150 ms ≤ −50 dBFS.

## 6. Pitch / continuity note

- Existing proxy-anchor takes: **B1 take2 f0 median 158 Hz** (`power-bill-v3-proof\audio\out\take2-trim.wav`), **B2 153 Hz** (`b2-take2-trim.wav`; range of B2 takes 152.8–218.6 Hz), **B3 122–130 Hz** (`b3-take1/2/3-trim.wav` at 121.6 / 130.0 / 127.8 Hz). B3 sits ~30 Hz (~4 st) below B1/B2 — a pitch/identity step between blocks that the proxy-anchor test set carries.
- The **clean anchor** (single reference for all blocks) plus the **B3 extra takes** (agent running now in `power-bill-v4\audio\`) should remove that block-to-block drift; verify on the back-to-back audition row (target: keyed/continuous timbre and similar f0 medians across B1–B3; Tier 1 band 110–205 Hz, pilot target band ~126–175 Hz).

## 7. Gate checklist (all before final voice ships)

- [ ] **Consent sidecar** signed (own voice / permission to clone) stored with the anchor files; SHA-256 recorded.
- [ ] **Clean anchor passes pre-flight**: 6–30 s, >6 s voiced, peak ≤ −3 dBFS / no clipping, noise floor ≤ −45 dBFS, 48 kHz mono PCM16, ASR sanity ≥95%, f0/pace report + owner listen. Proxy anchor untouched; new anchor in `power-bill-v4\audio\anchors\`.
- [ ] **Claim-owner sign-off (Gate 1) and Gate 5 cold read DONE BEFORE final voice** — `script.md` is still DRAFT with all 10 flags open; wording may change slightly. Re-verify `block{1,2,3}.txt` verbatim against the signed `script.md` (62 + 33 + 43 = 138 words).
- [ ] **3 takes per block** from the clean anchor (one call per block per take, same neutral style, no per-line prompts, seeds as above; max one extra take per block only on Tier 1/ASR failure).
- [ ] **Human audition completed** on all takes per block + B1–B3 back-to-back; audition sheet filled; one chosen take per block.
- [ ] **Mix/QA targets met**: −11 ±1 LUFS integrated, TP ≤ −1 dBTP, LRA 6–8 (full film), bed floor −16 ±3 dB rel speech, 0 dry gaps, tail 0.55–0.65 s, last 150 ms ≤ −50 dBFS.
- [ ] **Final re-render + QA**: `audio_qa.py`, `flash_check.py`, caption/word coverage (all 138 words, first caption frame 0, clears ≥0.35 s before end), owner screening + **cold read** on the final candidate; no proxy-anchor take in any final asset.

**Key reference paths:** `power-bill-v4\SPEC.md` · `power-bill-v4\EDIT-PLAN.md` · `power-bill-v4\audio\README.md`, `BLOCK2-3-REPORT.md`, `out\takes_report.md`, `scripts\*.py` · `power-bill-v3-proof\audio\README.md`, `scripts\gen_block1.py`, `out\PROOF-REPORT.md` · `Filmcraft\research\2026-12-25-voice-pacing-pilot\00-REPORT.md` · `Filmcraft\research\2026-12-25-film003-conversation-first\script.md` · `Filmcraft\research\2026-12-25-film003-signoff\claim-owner-signoff-sheet.md`.

## 8. v5 pause / caption policy (added 25 Dec 2026 — future clean-anchor takes and conform)

The v5 final master (`power-bill-v4\out\film003-v5-screening-1080x1920.mp4`, 1548 f = 51.6 s, sha256 `2670347c…`) sets the dialogue pacing that any clean-anchor regeneration/re-conform must follow, or the pipeline must pad/trim to:

- **Timing policy (`power-bill-v4\v5-timing-plan.json`):** **0.30 s head** before S1 · **0.55 s inner-sentence gap** between sentences in the same block/scene · **0.75 s scene-change gap** after scene-boundary sentences (after S1–S6, S9, S10, S12, S13, S14, S16) · **0.80 s tail** after S19 → 51.6 s @ 30 fps (1548 f). Gaps are true silence in the voice stem; keep the continuous bed/SFX alive (v5 bed floor −14.6 dB rel speech; opening +16 dB bed swell 0–0.30 s ramps out by 0.90 s by gate design). Cuts land inside pauses: gauge cut f716 = S11−0.553 s, cost cut f851 = S13−0.613 s; other 10 cuts lead their sentence by 0.033–0.062 s (median 0.0509); shot 14 ends the film.
- **Caption behaviour:** 54 chunks / 138 words / 19 sentences; contiguous inside a sentence; **blank at every sentence boundary** — inner gaps 12 f = 0.400 s, scene gaps 18 f = 0.600 s (min 12 f); first caption at f0 over the 0.30 s head lead; caption lead 0.05 s before first word, hold 0.10 s after last word; last caption ends f1526 (50.8667 s; 0.7333 s clear); **no caption spans a shot cut**, outgoing frame (cut−1) blank at every internal cut; new sentence's first chunk may sit on the cut frame at sentence-aligned cuts (by plan); gauge/cost cuts are fully blank across the cut. 1238 captioned / 310 blank frames. **QA WARN (plan-defined):** the contiguous chunk tiling with +0.10 s hold makes 35/54 internal chunk switches start median **+0.100 s** (+0.083…+0.117 s) after their first spoken word (sentence-first chunks still lead −0.050 s / clear +0.100 s; v4 per-chunk median was 0.000 s). If a future clean-anchor plan wants word-synced internal boundaries, adjust the caption plan/hold rule as an owner decision and re-run `build_captions.py`/QA; otherwise keep v5 numbers as baseline.
- **Conform notes:** v5 reuses the same v4 proxy-anchor voice takes sliced at sentence bounds with 8 ms edge fades (no new TTS/pitch/stretch; 137 ASR-anchored words + 1 interpolated "dollars"; ~6.5 % out-of-span v4 active frames trimmed at ASR bounds). With a clean anchor, generate each block in one call per take as in §5; measure sentence/word timings, then conform the film to the policy above (either by keeping the binding 0.30/0.55/0.75/0.80 s plan if clean-take sentence durations match, or by re-running the timing plan/mix/captions/conform/QA with the new durations). Validate: 54 chunks/138 words/19 sentences (or new counts if wording changes), 0 overlaps, blank at every sentence boundary, 0 captions spanning cuts, outgoing cut−1 blank, first caption f0, last clears ≥0.35 s before end; audio `audio_qa --vo` target remains 0 FAIL (tail WARN 0.78–0.79 s is structural to the 0.80 s policy vs legacy 0.55–0.65 s window; use v5 `audio_qa` numbers as the baseline). See `power-bill-v4\audio\AUDIO-REPORT-V5.md`, `qa\QA-FINAL-V5.md`, `EDIT-PLAN.md` as-built v5.
