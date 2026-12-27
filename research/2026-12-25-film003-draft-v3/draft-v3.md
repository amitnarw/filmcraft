# Film 003 — Draft v3 (trimmed pace-fit draft for measured 2.7–2.8 wps VoxCPM2 fallback)

*25 Dec 2026. Work dir `research/2026-12-25-film003-draft-v3/`. Does not edit `05-synthesis-film003-rebuild-spec.md`, `docs/17-voice-sound-performance-map.md`, the claim ledger, or any other doc.*

> **STATUS: DRAFT — NOT VOICED — NOT APPROVED.** This is a paper trim only.
> **Gate 1 (claim-owner signature)** is OPEN and now has **additional explicit wording/guard cuts** (listed below) that need claim-owner sign-off, not just the v2 waivers.
> **Gate 5 (5–8-person cold read)** is OPEN.
> **Clean human anchor + human audition** are still missing and blocking. The only anchor used in the pilot was the TTS-derived proxy splice (`anchor_proxy_splice_L2t1_L4t1.wav`), which is **not shippable**.
> This v3 trim is the **fallback if a clean-anchor re-pilot still runs ~2.7–2.8 wps**. It must **not** be used if a clean human anchor reaches the v1 target 3.08–3.10 wps: at 3.09 wps its 120 tokens under-run at **40.24 s** (FAIL low); the 134-token v2 script (44.77 s at 3.09) is the correct script in that case.

## 0. Bottom line (paper arithmetic only)

- **Primary draft v3 = 120 tokens**, 10 sentences, all hard shape/language gates PASS (`scripts/check_v3.py`).
- **Projected total at the retry-substituted measured pace 2.784 wps: 44.50 s → PASS** (44.4–45.0 s).
- **Projected total at the base measured pace 2.735 wps: 45.28 s → FAIL high by 0.28 s** (limit 45.0).
- **No single token count 118–121 passes both measured paces simultaneously** under `N/p + 1.40 s`: to pass at 2.735 needs N ≤ 119.19; to pass at 2.784 needs N ≥ 119.66. The intervals do not overlap. 120 is chosen to PASS at the better (retry-substituted) pace and miss base pace by 0.28 s; 119 would do the reverse (44.91 PASS at 2.735; 44.14 FAIL low at 2.784).
- **Honest limit on the 118–121 goal:** with 05's real tokenizer (below), 118–121 **cannot** be reached while preserving every parenthetical claim guard verbatim and grammatical. The strict guard-preserving floor is **~131–132 tokens**, which projects **48.45–48.81 s at 2.784 wps** and **49.3–49.7 s at 2.735** (both FAIL). The 120-token primary therefore **includes additional claim-owner cuts** (C6 period wording shortened, C8 "dollars" dropped, C4 "across the grid" dropped, etc.); every cut is flagged in §3. If the claim owner refuses any of them, the closest all-guard-preserving fallback is ~131–132 tokens and the pace blocker remains open (needs a clean anchor ≥~3.0 wps or a producer runtime exception).

## 1. Tokenization check — why the earlier suggested trims did not add up

`research/2026-12-24-reference-study/scripts/s5_draft_check.py` uses:

```python
TOKEN = re.compile(r"[A-Za-z0-9']+")
```

so **hyphenated compounds count as TWO tokens**, not one (`twenty-nine` = `twenty`, `nine`; `megawatt-day` = `megawatt`, `day`; `thirty-seven`; `eighty-three`). Its own docstring says so, and the v2 table totals **134 tokens** only under that rule (my reproduction: `[11, 9, 6, 20, 16, 17, 16, 13, 5, 21]`, sum 134; 134 / 48.99 s = 2.735 wps, matching the pilot). Under a hyphen-is-one rule v2 would be only ~127 tokens and the pilot's 134/48.99 wps arithmetic would not hold. `scripts/check_v3.py` copies the same regex; `scripts/s5_draft_check.py` was not modified.

Consequence: suggested "s6 17 → 14–15" was based on counting hyphenated number words as one. Under 05's tokenizer s6 is **17 tokens**, and its guards ("But … latest auction capped at … three hundred thirty-seven dollars, eighty-three cents **a megawatt-day**") leave no cuttable word: s6 stays **verbatim** in v3.

## 2. Final draft v3 — 10 sentences, 120 tokens

| # | Draft sentence (spoken text) | Tokens | Δ vs v2 | Ledger |
|---:|---|---:|---:|---|
| s1 | Your bill is rising, and AI is part of why. | 10 | −1 (`power` dropped) | C1 |
| s2 | AI data centers use enormous power, paying for it. | 9 | 0 | C2 + C3 |
| s3 | So why is yours up? | 5 | −1 (`does … go` → `is`) | C3→C4 question |
| s4 | Because the grid stays ready, pays plants to sit ready, spreading costs, including your bill. | 15 | −5 (`power`, `across the grid`, `and`→`spreading`) | C4 |
| s5 | PJM's reserve power cost twenty-nine dollars a megawatt-day starting June 2024. | 13 | −3 (`for the year` dropped) | C5 name + C6 |
| s6 | But the latest auction capped at three hundred thirty-seven dollars, eighty-three cents a megawatt-day. | 17 | 0 (kept verbatim) | C7 |
| s7 | PJM's independent monitor estimates data centers added twenty-nine point four billion in capacity costs. | 15 | −1 (`dollars` dropped; `to`→`in`) | C8 + C5 name |
| s8 | Then a law made new data centers pay their own grid upgrades. | 12 | −1 (`for` dropped) | C9 |
| s9 | Existing bill costs stay. | 4 | −1 (`there` dropped) | C9 existing costs |
| s10 | AI isn't the only reason your bill is rising, but it's part of it now, you're paying for it monthly. | 20 | −1 (`and` dropped before `you're`) | C10 |
| | **TOTAL** | **120** | **−14** | C1–C10 all present |

**Voice rendering:** these are the exact TTS strings (numbers already spelled as in 05: twenty-nine, three hundred thirty-seven, eighty-three, twenty-nine point four, June 2024; `PJM's` = P-J-M's). No style/delivery fields in script JSON; one style setting only. The 0.4 s pause before s3 and the 0.4 s pause before s10 are **inserted in the edit**, not written as punctuation; no other storyboarded pauses. Commas are phrasing cues (s4 after "ready" and before "including"; s10 after "rising" and "now"). The voice-performance map `docs/17-voice-sound-performance-map.md` is still keyed to the v2 wording and would need a v3 re-issue if this draft is signed (not edited here).

### 2.1 Timing arithmetic step by step

Total = N / pace + 0.80 s (two 0.4 s pauses) + 0.60 s tail = **N / pace + 1.40 s**.

Primary N = 120:

| Pace profile | N/p speech (s) | +0.4 +0.4 pauses = speech span (s) | +0.6 tail = total (s) | Delivered wps (N/span) | Gate 44.4–45.0 s |
|---|---:|---:|---:|---:|---|
| 2.735 (pilot base, seed 1103) | 43.876 | 44.676 | **45.276** | 2.686 | **FAIL high (+0.276 s)** |
| 2.784 (pilot retry-substituted, exploratory) | 43.103 | 43.903 | **44.503** | 2.733 | **PASS** |
| 3.09 (original v1 target, not a measured pace) | 38.835 | 39.635 | **40.235** | 3.028 | **FAIL low (−4.165 s; under-run)** |

Landing s10 start: 37.363 s at 2.735 (82.5% of 45.276), 36.720 s at 2.784 (82.5% of 44.503), 33.163 s at 3.09 (82.4% of 40.235) — inside house 80–84% in every projection. Per-sentence starts/durations are in `timing.json`.

**Exact-fit sweep (N / p + 1.40 s):**

| N | 2.735 wps | 2.784 wps | 3.09 wps |
|---:|---|---|---|
| 118 | 44.544 PASS | 43.785 FAIL low | 39.588 FAIL low |
| 119 | 44.910 PASS | 44.144 FAIL low | 39.911 FAIL low |
| **120 (v3)** | **45.276 FAIL high** | **44.503 PASS** | **40.235 FAIL low** |
| 121 (Alt-A) | 45.641 FAIL high | 44.863 PASS | 40.559 FAIL low |
| 134 (v2) | 50.395 FAIL high | 49.532 FAIL high | **44.766 PASS** |

Note: 120 at 2.784 has only 0.497 s headroom below the 45.0 ceiling and 119 at 2.735 has 0.090 s headroom; the measured-pace trim is inherently knife-edge. If the clean-anchor pace lands anywhere near 3.0–3.1, this 120-token fallback under-runs; use the 134-token v2.

## 3. What changed vs v2, why, and claim-owner flags

Every v2 waiver in 05 §4.4/§4.7 still needs signature (C2/C3 compressed wording; C4 "stays ready"/"spreads costs" paraphrase; visual-only C5 identity "PJM — America's largest grid operator · 13 states + D.C."; C7 "capped at" + date/4th cap visual-only; C8 four-auction scope visual-only + exact $29.4B chip + "estimate/counterfactual"; C9 "made … pay" stronger than "says … must pay" + rulemaking-not-finished caveat + Dec 3/on-after-scope/retail incremental cost on screen only; C10 "monthly" vs "every month"; s7/s9 paraphrase; optional derived ≈11.7× only if signed). **v3 adds the following NEW cuts/flags, all OPEN until the claim owner signs:**

| # | Sentence | v3 wording change | Why (token cost) | New claim-owner flag / risk |
|---:|---|---|---|---|
| 1 | s1 | "Your **power** bill" → "Your bill" | −1 | Mild: loses explicit "power" in hook; title/later "your bill"/s4/s10 keep context. Claim C1 "part of why" intact. |
| 2 | s3 | "So why does yours go up?" → "So why is yours up?" | −1 | Style/wording only; "yours" ties to your bill; one question and So turn intact. Voice-map cadence target must be updated. |
| 3 | s4 | "pays **power** plants" → "pays plants"; drops "**across the grid**"; "**and** spreads" → "**, spreading**" | −5 total | **NEW C4 waiver:** "across the grid" scope phrase is omitted from voice (bill inclusion kept: "including your bill"). "plants" omits "power"; "spreading" is a non-finite paraphrase of "and spreads". Must approve or restore any of these (+1/+3 tokens). |
| 4 | s5 | "for the year starting June 2024" → "**starting June 2024**" | −3 | **NEW C6 cut:** exact period phrase shortened; start date June 2024 retained; duration "for the year" only on the on-screen chip ("2024/25 delivery year · starts June 2024"). Claim owner explicitly required this phrase in v2 — must approve or restore +3 (would make 123 tokens, FAIL at 2.784). |
| 5 | s7 | "**twenty-nine point four billion** dollars" → "**twenty-nine point four billion in** capacity costs" | −1 | **NEW C8 currency word dropped:** figure remains exact and unrounded ("twenty-nine point four billion", not 29 or 29.4B rounded); `$`/dollars only on chip; "to capacity costs" → "in capacity costs". "estimates", "PJM's independent monitor", "capacity costs" all intact. |
| 6 | s8 | "pay **for** their own grid upgrades" → "pay their own grid upgrades" | −1 | Grammar/wording; "made … pay", "new data centers", "own grid upgrades" all intact; existing "made … pay" caveat unchanged. |
| 7 | s9 | "Existing bill costs stay **there**." → "Existing bill costs stay." | −1 | Wording; existing bill costs remain (declarative); "bill costs" retained. |
| 8 | s10 | drops "**and**" before "you're paying for it monthly" (comma splice) | −1 | Style/grammar only. C10 guards intact: "isn't the only reason", "your bill is rising", "part of it now", "you're paying for it monthly". Existing "monthly" vs "every month" flag remains. |
| 9 | s6 | unchanged (17) | 0 | All C7 guards preserved verbatim (including "a megawatt-day", "capped at", exact cents). |

**Not cut (deliberately):** every number/unit/date precision in s5/s6/s7 (twenty-nine, 2024, three hundred thirty-seven, eighty-three cents, a megawatt-day, twenty-nine point four billion); "estimates"; "PJM's independent monitor"; "capacity costs"; "made … pay"; "own grid upgrades"; "part of it now"; "your bill is rising"; "paying for it monthly"; "part of why"; the one question; all 3 contractions; all 4 turns.

### 3.1 Strict guard-preserving alternative (does NOT fit measured pace)

If the claim owner rejects the §3 flags, the tightest grammatical draft that keeps every parenthetical hard guard verbatim is **~131–132 tokens** (e.g. s1 11; s2 9; s3 6; s4 18–19 keeping "across the grid", e.g. "…pays plants to sit ready, spreading costs across the grid, including your bill."; s5 16 keeping "for the year starting June 2024"; s6 17; s7 16 keeping "dollars"; s8 13 keeping "for"; s9 5 keeping "there"; s10 21 keeping "and"). At 2.784 wps: 131/2.784+1.40 = **48.45 s** (132 → 48.81 s) → **FAIL** by ~3.5–3.8 s; at 2.735: 49.3–49.7 s → FAIL. So with all guards intact, no trim can reach the 44.4–45.0 s gate at 2.7–2.8 wps; the only options are (a) sign the v3 guard cuts (preferred paper path), (b) prove ≥~3.0 wps with a clean anchor / other local model (then v2-like 134 tokens fits), or (c) producer-signed runtime exception (~48.5–50 s). This is the exact trade-off; counts are not fudged.

## 4. Full verification (reproducible: `python scripts/check_v3.py`)

**Counts:** 120 tokens; **10** sentence units; lengths `[10, 9, 5, 15, 13, 17, 15, 12, 4, 20]`; mean **12.0**; median 12.5; min 4; max 20; final **20 unique longest** (next s6 17); **4 carriers ≥15** (s4 15, s6 17, s7 15, s10 20); **2 short ≤8** (s3 5, s9 4).

**Shape / language gates (all PASS):**

| Gate | Value | Status |
|---|---|---|
| 10–12 sentences | 10 | PASS |
| Mean 10–14 | 12.0 | PASS |
| ≥3 carriers ≥15 | 4 | PASS |
| ≥2 short ≤8 | 2 | PASS |
| Final 16–22 and unique longest | 20, >17 | PASS |
| Max sentence ≤22 | 20 | PASS |
| Core turns So/Because/But/Then | s3/s4/s6/s8 = 4/10 = 40% | PASS |
| Longest turn-free run ≤3 | 2 (s1–s2; s9–s10) | PASS |
| First turn ≤8 s | s3 at 7.2 s @2.784 (16.2% runtime) / 6.9 s @3.09 | PASS |
| Last turn ≥65% runtime | s8 at 68.7% @2.784; s10 start 82.5% | PASS |
| Exactly 1 question, not opening | s3 only; s1 declarative | PASS |
| Contractions (01 list, possessives excluded) | 3: isn't, it's, you're (2.50/100w) | PASS |
| First-person | 0 | PASS |
| you/your/yours/you're | 5 (your s1/s4/s10, yours s3, you're s10) | PASS |
| Colon / semicolon / em dash | 0 / 0 / 0 | PASS |
| Formal connectives | 0 | PASS |
| News timestamps ("this week/today/…") | 0 | PASS |
| CTA / subscribe / end card | 0 | PASS |
| Numeric sentences ≤4 | 3 (s5, s6, s7), one numeric idea each | PASS |
| Two pauses 0.4 s + tail 0.6 s | before s3, before s10; tail 0.60 | PASS |
| Density (speech+pauses / total) | 0.968 @2.784; 0.986 @2.735 | PASS (≥0.90) |
| Runtime 44.4–45.0 | 44.50 @2.784 PASS; 45.28 @2.735 FAIL high; 40.24 @3.09 FAIL low | **SPLIT** |

**Claim gate 1 (OPEN):** 05 §4.4/§4.7 waivers + §3 new v3 cuts above. **Gate 5 cold read (OPEN):** 5–8 naive readers/listeners retell chain C1→C10. **Voice gates (not tested):** clean human anchor R1 + Tier 1–3 + human audition all outstanding; proxy anchor results (2.735 / 2.784 wps; 17.99 st f0 spread; range 7.64 st; std 3.15 st; L9 70.5 Hz/11.3% voiced; L7 1.86 wps) are **FAIL** and not resolved by this trim.

## 5. Alternative variant (trivial, included but not chosen): Alt-A = 121 tokens, restore "every month"

- s10: "AI isn't the only reason your bill is rising, but it's part of it now, you're paying for it **every month**." (21 tokens; draft total **121**; final 21 still unique longest; all shape gates PASS).
- Projected: 2.784 wps → **44.86 s PASS**; 2.735 wps → **45.64 s FAIL high (+0.64 s)**; 3.09 → 40.56 s FAIL low.
- Why not chosen: it stays inside 118–121 and keeps 2.784 PASS, but adds 1 token and doubles the base-pace overrun (45.28 → 45.64 s). "Monthly" is already the 05 wording and means every month; Alt-A is available only if the claim owner prefers "every month" and accepts the worse 2.735 projection. No other alternative is offered; restoring C6 "for the year" (+3) or C4 "across the grid" (+3) pushes N to 123+ and FAILS at both measured paces.

## 6. Status / next gate actions

1. **DRAFT, not voiced.** Do not generate production takes until gate 1 signs the v3 cuts (or rejects them and chooses the guard-preserving ~131-token path) and gate 5 cold-read runs.
2. **Pilot condition:** the 2.735 wps base and 2.784 wps retry-substituted numbers come from local VoxCPM2 + the **proxy TTS-splice anchor** + one neutral style, exploratory mixed-seed retries — **not protocol-compliant, not shippable**. A **clean human anchor** passing R1 (6–30 s, single speaker, voiced ≥30%, phrase IQR ≤5 st, no gap >0.8 s, ASR ≥95%, consent, human listen) must still be recorded and tested on the exact 10 lines; if it reaches 3.08–3.10 wps, use the 134-token v2 script, not this fallback.
3. **Files in this dir:** `draft-v3.md` (this), `timing.json`, `caption-schedule.json` (50 chunks, coverage verified), `claim-map.md`, `scripts/check_v3.py`.
