# Voice pacing pilot — 05 §4.7 draft on local VoxCPM2 with proxy anchor

*25 Dec 2026. Scope: feasibility pilot only. Tests whether the current 05 §4.7 draft (10 lines, 134 tokens) can be voiced at the required articulation pace (3.08–3.10 wps; projected total 44.4–45.0 s with two 0.4 s pauses + 0.60 s tail) using local VoxCPM2 and the existing s8 proxy anchor splice. Writes only under `research/2026-12-25-voice-pacing-pilot/`; no power-bill files touched. This is **not** a production voice pass and does not replace the mandatory human anchor + audition.*

**Tags:** **[measured]** = computed from the wavs/logs here; **[caveat]** = limitation; **[verdict]** = interpretation.

---

## 0. TL;DR

- **Verdict [verdict]: NOT FEASIBLE at the required articulation pace with this condition (proxy splice anchor + neutral style, seed 1103).** 10 lines measured **sum trimmed speech 48.99 s**, articulation **2.735 wps** (134 words), **projected total 50.39 s** (= 48.99 + 0.8 + 0.6) vs gate 44.4–45.0 s — **+5.4 to +6.0 s over**. Needs 43.23–43.51 s of speech at 3.08–3.10 wps; the model delivered 48.99 s (~12–13% too slow).
- **5 exploratory retries (seed 1203, same params; total calls 15)** did not fix pace: every retry line was 2.15–2.68 wps (none reached 3.0). Substituting all five retries for L2/L4/L5/L7/L9 gives **48.13 s speech / 2.784 wps / 49.53 s projected** — still 4.5–5.1 s over the gate (and this mixed-seed substitution is not protocol-compliant).
- **Other gates fail too**, not only pace: Tier-1 failures on L9 (70.5 Hz, 11.3% voiced) and L7 (1.86 wps, 8.61 s for 16 words); 3/10 lines voiced <30% (L1 24.1%, L4 24.5%, L9 11.3%); film line-median f0 spread **17.99 st** (hard gate ≤5 st; excluding L9 still ~8.4 st); film median range **7.64 st** (gate 10.0–17.0) and std **3.15 st** (gate 3.8–6.3).
- **What does pass:** ASR content is **100% (1.000 number-normalised) on all 10 lines** (raw similarity is depressed only by number/hyphen formatting; no real word errors); film median f0 161.0 Hz (in 125.9–175.4; 90% lines in 121.6–200.2); film median wps 2.806 (in 2.67–3.10, but below the 3.08–3.10 timing budget); dynamics median 14.5 dB (80% in band); pauses clean (0 spurious mid-clause gaps; max ASR word gap 0.38 s; max energy pause 0.21 s; word-gap rate 0.122/s — hard-pass, below soft 0.19–0.31/s).
- **Blockers:** (1) **pace** — VoxCPM2 under this anchor/params speaks the draft ~0.3 wps too slowly; closing the gap at fixed wording needs either a different anchor/params/model or trimming ~15 tokens (to ~118–121 tokens at the measured 2.74–2.78 wps to hit 44.4–45.0 s), which is a major script/claim decision, not a TTS tweak. (2) **prosody instability** — low/out-of-band f0 draws (L9 70.5 Hz / 11.3% voiced; retry L2 85.5 Hz, retry L4 108.1 Hz) and a spread far above the ≤5 st hard gate. (3) **claim gates** — 05 §4.7 remains DRAFT: gate 1 (claim-owner signature on ledger guard deviations/waivers) and gate 5 (cold read) are OPEN; do not voice for production before gate 1 signs.
- **With a clean human anchor, the following must be tested** before any feasibility claim: (a) whether a clean human anchor changes the baseline articulation pace enough (anchor is the largest observed lever in s8, but s8 gives no evidence it pushes wps up by ~0.3); (b) whether low-voiced/out-of-band draws disappear and line-median spread falls under 5 st; (c) the same 10 lines at n≥3 candidate draws per line under the protocol's fixed seed list, with human audition (timbre/identity/naturalness — none done here). A clean human anchor passing the R1 gate is itself still missing.

---

## 1. Condition used [measured]

| Item | Value |
|---|---|
| Model | local `openbmb/VoxCPM2` via installed venv `voxcpm 2.0.3` (torch 2.11.0+cu128, RTX 3060 Laptop 6 GB, CUDA), lean streaming loader `s8_lean_load.py` (577/577 safetensors tensors, 0 unknown / 0 missing non-VAE, 312 VAE keys; load 40.1 s base run / 41.3 s retry run) |
| Anchor | `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-24-reference-study\data\pilot_s8\anchors\anchor_proxy_splice_L2t1_L4t1.wav` (7.38 s **TTS-derived proxy splice**, s8: f0 153.7 Hz, phrase IQR 0.60 st, 68.8% voiced; **not a clean human anchor, not shippable**) |
| Mode | reference-only cloning: `VoxCPM.generate(text=..., reference_wav_path=...)` (same as s8 pilot C/G), wrapper rebuilt cache each call |
| Style | one neutral tag on every line: `(calm, conversational)` — no per-line style tags |
| Parameters | `cfg_value=2.0`, `inference_timesteps=20`, `normalize=True`, `denoise=False`, `retry_badcase=True`, `retry_badcase_max_times=3`, `retry_badcase_ratio_threshold=8.0` |
| Seeds / calls | **10 base calls**, one take per line, seed **1103** for every line (session-1 seed block; fixed `torch.manual_seed` + CUDA seed before each call). **5 exploratory retries**, seed **1203**, targeted at L2/L4/L5/L7/L9 (slowest/failing lines): total **15 calls**, within the ~15-call budget. Retries are mixed-seed per line and therefore **not protocol-compliant** — reported separately as exploratory only. |
| Runtime | base run 380.6 s elapsed (10 gens 16–51 s each); retry run 231.7 s; VRAM peak 6118.7 MB (base) of 6441 MB |
| Text | exact 10 sentences copied from `05-synthesis-film003-rebuild-spec.md` §4.7 table (s1–s10), wording unchanged; numbers are written as words in the draft |

**Claim-owner caveats carried from 05 §4.7 [caveat]:** the draft is explicitly DRAFT and "must not be voiced before gate 1 signs". Open: gate 1 claim-owner signature on ledger guard deviations (C2/C3 compressed "AI data centers"; C4 literal-guard waiver "stays ready"/"spreads costs", "builds bigger lines" omitted from voice; C5 identity visual-only; C7 "capped at" + date/4th cap visual-only; C8 four-auction scope visual-only; C9 "made … pay" stronger than ledger "says … must pay", rulemaking caveat visual-only; C10 "monthly" vs "every month"; s9 declarative paraphrase) and gate 5 (5–8-person cold read). This pilot is feasibility arithmetic only.

---

## 2. Per-line results — session 1, one take per line, seed 1103, proxy anchor + neutral [measured]

`dur` = generated wav length; `trim` = 16 kHz trim top_db=35 length used for wps; **`wps` = tokens / trim** (same as s8; articulation excluding the two film-level 0.4 s pauses and tail); `pauses` = unified energy pauses (speech median −25 dB, ≥0.18 s) and faster-whisper word gaps ≥0.25 s; ASR similarity = raw word ratio / number-&-format-normalised content ratio (see §5).

| # | Draft text (exact 05 §4.7) | Tok | dur s | trim s | wps | f0 med Hz | range st | std st | voiced % | dyn dB | pauses (energy; ASR gaps) | ASR raw / norm |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| L1 | Your power bill is rising, and AI is part of why. | 11 | 4.00 | 3.42 | 3.21 | 122.7 | 6.15 | 3.10 | 24.1 | 18.6 | energy [0.19]; none | 1.000 / 1.000 |
| L2 | AI data centers use enormous power, paying for it. | 9 | 4.00 | 3.42 | 2.63 | 157.3 | 6.66 | 2.67 | 52.8 | 14.3 | none; 0.32 comma ("power,") | 0.824 / 1.000 |
| L3 | So why does yours go up? | 6 | 2.40 | 1.98 | 3.02 | 164.7 | 7.42 | 2.80 | 46.0 | 13.2 | none; none | 1.000 / 1.000 |
| L4 | Because the grid stays ready, pays power plants to sit ready and spreads costs across the grid, including your bill. | 20 | 8.64 | 8.19 | 2.44 | 199.3 | 7.86 | 3.38 | 24.5 | 16.0 | energy [0.21]; 0.28, 0.30, 0.38 comma | 1.000 / 1.000 |
| L5 | PJM's reserve power cost twenty-nine dollars a megawatt-day for the year starting June 2024. | 16 | 6.40 | 5.95 | 2.69 | 145.1 | 8.76 | 3.19 | 73.8 | 9.3 | none; none | 0.867 / 1.000 |
| L6 | But the latest auction capped at three hundred thirty-seven dollars, eighty-three cents a megawatt-day. | 17 | 5.60 | 5.31 | 3.20 | 186.0 | 10.08 | 3.86 | 64.1 | 15.0 | none; none | 0.643 / 1.000 |
| L7 | PJM's independent monitor estimates data centers added twenty-nine point four billion dollars to capacity costs. | 16 | 9.12 | 8.61 | **1.86** | 175.0 | 11.40 | 4.63 | 72.6 | 13.8 | energy [0.19]; none | 0.759 / 1.000 |
| L8 | Then a law made new data centers pay for their own grid upgrades. | 13 | 4.96 | 4.45 | 2.92 | 164.7 | 3.70 | 1.77 | 75.7 | 13.5 | none; none | 1.000 / 1.000 |
| L9 | Existing bill costs stay there. | 5 | 2.24 | 1.95 | 2.56 | **70.5** | 3.36 | 1.53 | **11.3** | 14.7 | none; none | 1.000 / 1.000 |
| L10 | AI isn't the only reason your bill is rising, but it's part of it now, and you're paying for it monthly. | 21 | 6.24 | 5.70 | 3.69 | 133.8 | 13.32 | 4.80 | 69.8 | 15.3 | energy [0.19]; 0.32 ("rising,"), 0.38 ("now,") comma | 1.000 / 1.000 |

**Totals [measured]:** words 134; raw durations 53.60 s; trimmed speech **48.99 s**; **projected articulation 2.735 wps** (134/48.99); projected delivered wps (speech + 0.8 s pauses) 2.691; **projected total 50.39 s** = 48.99 + 0.8 + 0.6. Excluding internal energy pauses from speech durations changes wps only marginally (L4 2.506, L7 1.901, L10 3.814; film ~2.78) — pace is slow even without internal pauses. `out\draft_preview_concat.wav` (trimmed 48 kHz takes + 0.4 s before L3 and L10 + 0.6 s tail) is **49.67 s** (difference from 50.39 s is trim-estimator/round-off at 48 kHz vs 16 kHz; both show ~50 s, ~5 s over gate).

### 2.1 Exploratory retries — seed 1203, same anchor/style/params (5 calls; NOT protocol-compliant, mixed seed) [measured]

| # | Seed | dur s | trim s | wps | f0 med Hz | range st | std st | voiced % | dyn dB | pauses (energy; ASR gaps) | ASR raw / norm |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| L2 | 1203 | 3.84 | 3.36 | 2.68 | **85.5** | 8.75 | 3.11 | 45.3 | 12.8 | none; none | 1.000 / 1.000 |
| L4 | 1203 | 7.84 | 7.46 | 2.68 | **108.1** | 13.55 | 4.80 | 33.3 | 17.2 | energy [0.21]; 0.34, 0.34, 0.30 comma | 1.000 / 1.000 |
| L5 | 1203 | 7.20 | 6.75 | 2.37 | 120.6 | 13.64 | 5.06 | 88.2 | 11.0 | none; none | 0.867 / 1.000 |
| L7 | 1203 | 7.84 | 7.46 | 2.15 | 179.6 | 9.90 | 3.67 | 81.6 | 13.9 | none; none | 0.759 / 1.000 |
| L9 | 1203 | 2.72 | 2.24 | 2.23 | 131.1 | 4.99 | 2.19 | 19.7 | 14.6 | none; none | 1.000 / 1.000 |

Substituting all five retries for L2/L4/L5/L7/L9 (exploratory, all 5 substituted — not cherry-picked): speech **48.13 s**, **2.784 wps**, projected **49.53 s**; median f0 132.4 Hz; spread **13.46 st**; median range 9.32 st; median std 3.39 st; median wps 2.803; median dyn 14.2 dB; 0 lines voiced <15%, 2 lines <30% (L1 24.1, L9 19.7); f0 out of Tier-1 band on L2 (85.5) and L4 (108.1); wps <2.4 on L5 (2.37), L7 (2.15), L9 (2.23); ASR min normalised 1.000. **Still fails pace, total, spread, range, std and per-line Tier 1; the retries did not rescue the session.** Notable: seed 1203 on L2/L4 dropped f0 from 157→85.5 Hz and 199→108 Hz while L9 rose 70.5→131 Hz, illustrating draw-to-draw f0 instability.

---

## 3. Gate table

| Gate (05 §4.1/§5.3; 08 §4.2) | Result (session 1) | Status | Detail |
|---|---|---|---|
| Articulation pace 3.08–3.10 wps (134 tokens / speech; pilot must project ≥3.08) | 2.735 wps | **FAIL** | needs 43.23–43.51 s speech for 134 words; measured 48.99 s (+5.5–5.8 s). Even exploratory substituted 2.784 wps FAIL |
| Projected film total 44.4–45.0 s (sum speech + 0.8 pauses + 0.60 tail) | 50.39 s | **FAIL** | +5.4 to +6.0 s over; preview concat 49.67 s |
| Film line-median f0 spread ≤5.0 st hard / ≤3.0 st target | 17.99 st | **FAIL (hard)** | min L9 70.5 Hz – max L4 199.3 Hz; excluding L9 still 8.40 st >5 |
| Tier 1: no null f0; voiced ≥15% every line (warn <30%) | L9 11.3% | **FAIL** | 1 line <15% (L9), 3/10 <30% warn (L1 24.1, L4 24.5, L9 11.3); no null |
| Tier 1: per-line f0 median 110–205 Hz | L9 70.5 Hz | **FAIL** | 9/10 in band; L4 199.3 and L6 186.0 near top |
| Tier 1: per-line pace 2.4–3.8 wps | L7 1.86 | **FAIL** | L7 1.86; L4 2.44 and L9 2.56 near floor; 6/10 lines <3.0 wps |
| Tier 1: max internal pause ≤0.90 s (warn >0.72); no unpunctuated mid-clause >0.40 s | max energy 0.21 s; max ASR gap 0.38 s; 0 spurious | **PASS** | all ASR word gaps at comma boundaries; energy pauses ≤0.21 s |
| Tier 1: ASR content ≥95% (number-normalised) | 1.000 all lines | **PASS** | every line exact after normalisation; raw similarity artifacts only (§5) |
| Film median f0 125.9–175.4 Hz; ≥70% lines in 121.6–200.2 | 161.0 Hz; 90% | **PASS** | 9/10 lines in matched band |
| Film median range 10.0–17.0 st; ≥60% lines in 7.83–16.11 | 7.64 st; 50% | **FAIL** | 5/10 lines in band |
| Film median std 3.8–6.3 st; ≥60% lines in 3.80–6.28 | 3.15 st; 30% | **FAIL** | 3/10 lines in band |
| Film median wps 2.67–3.10 (raw line median 3.08–3.10 for timing budget) | 2.806 wps | **PASS (target only)** | in broad target band, below the 3.08–3.10 timing budget |
| Film median RMS dynamics 12.6–16.5 dB; ≥60% lines in band | 14.5 dB; 80% | **PASS** | 8/10 in band; L5 9.3 dB low |
| Pause rate (ASR word-gap ≥0.25 s) 0.19–0.31/s soft; hard 0.10–0.45 | 0.122/s | **PASS hard only / AT RISK soft** | 6 gaps / 48.99 s, below soft p10; max 0.38 s |
| Tier 2 soft diagnostics (per line) | mixed | **AT RISK** | range band 5/10, std band 3/10, voiced ≥30% 7/10, wps 2.67–3.10 6/10 |
| Claim gates 1 (signature) & 5 (cold read) from 05 §4.7 | OPEN | **OUT OF SCOPE / BLOCKING for production** | draft is not approved for production voicing |
| Clean human anchor + human audition | not done | **OPEN / BLOCKING** | proxy TTS-splice anchor only; nobody has heard these outputs |

---

## 4. Verdict and what must be tested next [verdict]

**Not feasible with the proxy anchor in this condition.** The current draft cannot be voiced at 3.08–3.10 articulation wps by local VoxCPM2 with the proxy splice anchor + neutral style: measured 2.735 wps / 50.39 s projected vs 44.4–45.0 s gate, and the 5-call exploratory retry set reproduced slow pacing (2.15–2.68 wps on retried lines). Failing other gates (L9 pitch/voicing, film spread 17.99 st, range 7.64 st, std 3.15 st) means this is not only a pace problem.

What the numbers imply:
- At fixed 134 tokens, the film would need 43.2–43.5 s of speech; measured 48.99 s. To fit 44.4–45.0 s at the measured pace (2.74–2.78 wps) would require **≈118–121 tokens** (cutting ~13–16 tokens of claim-bearing text) — far beyond the coupled 133–135 token rule in 05 §4.1 and a claim-owner/script decision.
- Alternatively accept a ~50 s runtime (producer exception; fails the 44.4–45.0 hard gate and 05's 45 s ceiling) or find a synthesis/pace lever that genuinely reaches ≥3.08 wps without breaking gate integrity.

**Must be tested with a clean human anchor (and before any production claim):**
1. **Clean human anchor recording** satisfying R1 (6–30 s, dry, voiced ≥30%, phrase IQR ≤5 st, no gap >0.8 s, ASR ≥95%, consent/licence, human listen) — no clean-human pass example exists yet; anchor thresholds are provisional.
2. **Baseline pace with the clean human anchor** on this exact 10-line draft, protocol-compliant session (one fixed seed block, n=1 per line first; then the fixed 3-seed candidate pool if needed): does a human-anchor clone move wps enough to hit ≥3.08? If not, test only permitted levers (punctuation/text shaping R4; or a producer-signed runtime/token decision) rather than burning seeds.
3. **Stability of f0/voicing** with the human anchor: do low-voiced/out-of-band draws (L9 70.5 Hz/11.3%; retries 85.5/108.1 Hz) and spread >5 st persist? Check film line-median spread ≤5 st hard / ≤3 st target, range/std medians.
4. **Human audition** (mandatory, blocking): anchor vs each line and full assembled dry stem over animatic — identity/timbre consistency, naturalness, numbers/"PJM"/"megawatt-day"/"capacity costs" intelligibility, landing. No listening was done here.
5. If clean anchor still cannot reach 3.08–3.10 wps, 05 §5.2 escalation applies: better local open TTS / small local adapter / recorded human narrator under the same gates (no paid voices), or a documented producer-signed runtime exception.

---

## 5. ASR / method notes [measured + caveat]

- ASR: faster-whisper `small.en`, CPU int8, beam 5, word timestamps, `vad_filter=False` (same as s8_analyze). Estimator identical to s8_analyze: 16 kHz mono, trim top_db=35, pyin 65–350 Hz, frame 2048, hop 512, voiced%/range/std from pyin, RMS dyn frame 1024 hop 256; ASR word-gap pauses ≥0.25 s classified by preceding punctuation; unified energy pauses (< speech median −25 dB, ≥0.18 s inside active span) as secondary.
- **Numbers written as words** (draft) vs ASR digits: raw word similarity is misleading (L2 0.824 "datacenters" vs "data centers"; L5 0.867 and L6 0.643 due "$29"/"$337.83"; L7 0.759 due "$29.4 billion" and "29.4 billion"). A normaliser converting number words and `$`/cents/digit forms to a canonical token sequence plus `datacenters→data centers` gives **1.000 content similarity on all 10 base and all 5 retry lines**. No real content error (e.g., no PJM misrecognition) was observed. Punctuation/formatting is ASR-generated.
- wps here = tokens/trimmed-line speech duration (same as s8 `trimmed_s`), i.e. excluding the two film-level 0.4 s storyboarded pauses and the 0.60 s tail; the script's "articulation pace" arithmetic (`N/p + 1.40 s`) matches this definition. Internal energy pauses are small (≤0.21 s) and excluding them would raise pace only to ~2.78 wps, not to 3.08.
- Per-line ending-contour diagnostics (last-word Δ, ASR-aligned) were computed where voiced frames allowed (L3 −3.55 st, L4 +1.30, L5 +3.80; retry L5 +2.65, L7 −7.75); not gated at n=1 / diagnostic only.

---

## 6. Caveats

- **Proxy anchor, not human:** `anchor_proxy_splice_L2t1_L4t1.wav` is a splice of two old TTS takes (TTS-derived, seam unverified by ear, not shippable). Results may not transfer to a clean human anchor; s8 found the anchor is the largest observed lever, but n is tiny and draws are nondeterministic.
- **n = 1 per line** for the compliant session; the 5 retries are a budget-limited, non-protocol-compliant mixed-seed exploration (seed 1203 applied only to 5 lines), not a valid candidate-pool session. Same seed is not reproducible in VoxCPM2 (s8 §2), so no replay claim is made.
- **No listening** by any human; timbre, identity, naturalness, accent, perceived pitch of the 199 Hz L4 / 186 Hz L6 lines, and the 70.5 Hz L9 artefact are [unverified] by ear. Metrics/ASR only.
- **ASR** is `small.en` int8; number/format normalisation is custom and documented in `scripts/analyze_pacing.py`; proper-noun/punctuation tolerance is limited. Raw similarity numbers in the table should not be read as word-error rates.
- **Draft claim gates OPEN:** 05 §4.7 is an illustrative draft pending claim-owner signature on ledger-guard deviations/waivers and the 5–8-person cold read. Nothing here constitutes approval to voice or publish; pilot only.
- **Environment:** lean loader used due to the known Windows commit-limit issue with `from_pretrained`; loaded cleanly (41 s, VRAM peak 6118.7 MB); no heavy concurrent processes were run. Total calls = 15 (budget respected).

---

## 7. Files produced

**Wavs (session 1, seed 1103, proxy anchor + neutral):**
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\L1.wav`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\L2.wav`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\L3.wav`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\L4.wav`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\L5.wav`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\L6.wav`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\L7.wav`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\L8.wav`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\L9.wav`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\L10.wav`

**Exploratory retries (seed 1203; NOT protocol-compliant session):**
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\retry\L2_s1203.wav`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\retry\L4_s1203.wav`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\retry\L5_s1203.wav`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\retry\L7_s1203.wav`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\retry\L9_s1203.wav`

**Preview concat (session 1, trimmed takes + 0.4 s before L3 and L10 + 0.6 s tail; 49.67 s):**
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\draft_preview_concat.wav`

**Metadata / scripts / logs / report:**
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\00-REPORT.md` (this file)
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\metrics.json` (all per-line metrics, gate list, retry rows, substituted-film summary)
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\gen_log.json` (+ `gen.log`, `gen.err.log`)
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\retry\gen_retry_log.json` (+ `out\retry_gen.log`, `out\retry_gen.err.log`)
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\analysis.log`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\scripts\gen_pacing.py`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\scripts\gen_retry.py`
- `C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\scripts\analyze_pacing.py`
