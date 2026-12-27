# Round-3 final verification — independent verifier R3

*Verification date: 25 Dec 2026. Scope: `audit/round2-A.md`, `round2-B.md`, `round2-C.md`; current docs `01`–`08` (body text + revision logs); `data/aggregate.json`, `data/analysis/s7_summary.json`, `s2_*`, `s6_*`, `s8_*`, `scripts/s5_draft_check.py`. I did not write any study doc, data, script or ledger file. Read-only checks only; scratch scripts lived under `C:\Users\Narwal\AppData\Local\Temp\opencode\`. The only study file written is this audit.*

---

## 1. Overall verdict

**PASS WITH MINOR RESIDUAL FIXES — the research dossier is ready to guide production.**

- **0 High / 0 Medium research defects remain unresolved in the production spec (`05`).** `05` is internally consistent on the draft gates, timing, claim guards, 17-stage + IR1–IR8 = 25-change plan, 0–1 hard-cut plan, caption spec, sound spec and 08-aligned voice protocol. All round-2 High/Medium items — R2-C1 (draft gate status + term gate), R2-A6 (claim guards), R2-A7 (pace gate coupling), R2-B1 (17 stages + 8 IR = 25 changes; 0–1 hard cut), R2-B3 (transition labels), R2-B4 (gate pass counts), R2-B11/06 (sound gates/timings) — are **RESOLVED** in their named documents.
- **Round-2 findings:** 36 of 37 findings RESOLVED; **R2-B2 is PARTIAL** because `03`'s body (including its new top reconciliation note) still carries stale "17 stages + 7–9 counted internal reframes = 24–26 changes = 32–35/min" paragraphs (`03` L6, L32, L363, L366, L415, L438, L642) and one stale caption-size sentence (`03` L371), even though `03` P0.4 and the "Corrected numbers" block are updated and `03`'s revision log claims the §5.2 table is aligned. These contradict `05` (25 changes / 33.4/min). No production number in `05`/`07` is affected.
- **Live stale-string hits:** 10 residual live occurrences (8 in `03`, 1 in `05`, 1 typo in `08`) plus 3 malformed markdown table rows in `05` (unescaped `|`). All are editorial/label fixes; none changes a measured target, gate or the 05 draft counts. Details in §3 and §5.
- **Key-number cross-check:** every headline value required by the round-3 brief agrees across docs and with the underlying JSON, except the `03` stale 24–26 reframe plan and the `05` L613 "≤2" summary slip noted below (§4).
- **`scripts/s5_draft_check.py`** runs cleanly and reproduces exactly the stated 134 tokens / 10 sentences / 4 turns / 1 question / 3 contractions / 44.63–44.91 s figures (§5).

**Required residual fixes before treating `03` or `05` as editorial-final** (none blocks starting production work under the 05 gates):

1. `03` L6, L32, L363, L366, L415, L438, L642 — replace the 7–9-IR / 24–26-change / 32–35/min language with 17 stages + 8 named IRs (IR1–IR8) = 25 changes = 33.4/min; only the 8 named reframes count as composition changes, other stage actions are micro-changes; "At 25 changes…" for the transition arithmetic.
2. `03` L371 — remove/rewrite "Because our captions are ~half the reference glyph size…" (old Film 003's captions were ~half; the 03/05 build target 2.2–2.8% fill ≈ reference 2.22–2.58%).
3. `05` L613 — "hard-cut count ≤2 vs ≤5 deviation" → "hard-cut count 0–1 ideal vs ≤5 fallback deviation".
4. `08` L126 — "short 8–7-word prompts" is a nonsensical range/typo; correct to the actual pilot prompt length description (e.g. "short 7–8-word prompts" / "short 8–17-word prompts" per the two pilot lines).
5. `05` table rows L74, L422, L476 — escape or remove unescaped `|` inside cells (contraction regex; `|switch err|`), which breaks those three rows in GFM table rendering.
6. Optional: `06` revision-log line L335 still says "05 §8 stage 5 still says '≤2 gaps > speech−10 dB'"; `05` L477 has since been updated to the 2–3 planned-swell house target. Historical note only.

---

## 2. Round-2 finding resolution table

Status: **RESOLVED** = fix present in every named document; **PARTIAL** = principal document fixed but named/secondary doc retains a live contradiction.

### Round-2 audit A

| Finding | Sev | Status | Evidence in current files |
|---|---|---|---|
| **R2-A1** fRB described as hands-only / no narration / silent | Minor | **RESOLVED** | `03` L30 "**24 of the 25** … only sheet without one is `68QZgeWnMYo`"; L146 "do not call it 'silent', 'no voice' or hands-only"; L447 presenter at 2 s/9–15 s; L495 row 21 corrected; L548 Appendix. `05` L36 "24/25 … only human-free sheet is 68QZ"; L428 "not hands-only; does not count as no-human". `06` L39 "untranscribed/ASR-failed — a presenter-on-camera clip whose narration is unverified, not proven silent". `07` L3/L47 "untranscribed / ASR-failed outlier … presenter on camera, narration unverified". |
| **R2-A2** location count 12/25 vs 15/25 | Minor | **RESOLVED** | `03` L29 "**15/25** clips visit ≥3 locations"; `05` L348 "15/25 ≥3 locations; only 3 single-location"; `03` L658 revision row. |
| **R2-A3** old Film 003 shots ≥10 s = 4/7 | Minor | **RESOLVED** | `03` L303 "Detected shots ≥ 10 s (share) — **3 of 7 = 43%**". |
| **R2-A4** unreconciled 03/05/07 caption/tempo/sample/14-shots | Minor | **RESOLVED** | `03` top note L5–9 ("30 fps pass (`07`) supersedes … for the build use `05` §6.1/§6.4/§6.5"); P0.4 L386–387 uses 07 values and "≤0.10 s"; "Corrected numbers" L636–647 uses 07/05 values. `05` L44 "p10–p90 **62.2–70.4**", L340 same; `05` L348 "old 14 designed scenes / **7 detected shot segments (6 cuts, 3 huge holds)**"; `07` L47/L309 "**25 2026 uploads** … **24 narrated/eligible**". Residuals are the R2-B2 03-body items, not these. |
| **R2-A5** 01 §7.2 rewrites violate ledger guards | Minor | **RESOLVED** | `01` L561 L7: "**For the year starting June 2024**, that price was twenty-nine dollars a megawatt-day." L563 L9: "**PJM's independent monitor estimates** … **twenty-nine point four billion dollars** … That's across four earlier auctions." L564 L10 uses "a new law **says** new data centers **must pay**" with explicit "Do NOT upgrade … to 'made … pay'"; preamble L557 states C6/C8/C9 guards. |
| **R2-A6** 05 claim-guard omissions | Minor | **RESOLVED** | `05` L184 C4: "**Explicit claim-owner waivers needed:** (a) literal ledger guard … paraphrased …; (c) 'builds bigger lines' is omitted from voice / visual-only"; L188 C8: "**four-auction scope is omitted from voice** … explicit claim-owner sign-off"; L189 C9: "'made … pay' is stronger than ledger 'says … must pay' — claim-owner must approve or restore …; **rulemaking is not finished**"; repeated L193, L234, L238, L515, L601. Gate 1 stays OPEN (L238, L473). |
| **R2-A7** 05 pace gate vs runtime gate conflict | Minor | **RESOLVED** | `05` L134 "Articulation pace … **3.08–3.10 wps** → **3.08–3.10; pilot must project ≥3.08**"; L239 gate 2 "articulation pace **3.08–3.10 wps** (pilot must project ≥3.08)"; L145 coupled rule "total = N/p + 1.40 s; … only **N=133–135** fits (133–134 at 3.08; 134–135 at 3.10)"; L50/L233 aligned. |
| **R2-A8** 06 stale turn times + infeasible accent gate + 11.5% label | Minor | **RESOLVED** | `06` L280 "Use the **current 05 v2** turn map … So **6.9–8.8** … Because **8.8–15.3** … But **20.5–26.1** … Then **31.2–35.5** … landing s10 **37.5–44.3**; last word ≈**44.3 s**; tail to **44.9 s**"; L283/L285 accent decay allowed to ring into "So"/s6 under voice; L302 gate 3 "**House targets (not a reference match)** … 11.5% of 78 long gaps ≈ 9 gaps … 1–2 cap is stricter house policy". `05` L459 same overlap rules + "**not** a share derived from the measured 11.5% ≈ 9/78"; L477 same. |
| **R2-A9** stale 185-word duration gate; 4/11; old L6 2.03 | Minor | **RESOLVED** | `02` L132 "**This is old-script calibration only.** The rebuilt script (`05` v2) is **134 tokens / 10 sentence units**: speech span **44.0–44.3 s**"; L342 T3.3 same; `08` L194 "**old-script/old-take calibration only** … do not apply it to the 134-token rebuild". "or 4/11 if 110–195" gone (`08` L183 "**5/11** … the same 5/11 pass 110–195 Hz — values 159.6, 117.2, 131.9, 143.4, 112.8 Hz"). `08` L184 "old L6 **2.19** (14 words / 6.40 s; 2.03 counts 'D.C.' as one token)"; `05` L289 "old L6 2.19 fails". |
| **R2-A10** "core 7 turn words" mislabel on 63/110 | Minor | **RESOLVED** | `02` L100 "**63/110 (57.3%)** … **seven common turn/boundary tokens** — but (16), so (11), you (9), then (9), and (8), now (6), next (4) … **not** the core-turn set used in 01; label corrected"; L163 "But/So/You/Then/And/Now/Next". `05` L268 "seven common turn/boundary tokens including and (8) and next (4) — not the core-turn definition". JSON verified: `turn_common7_*` keys, counts 16/11/9/9/8/6/4 = 63. |
| **R2-A11** 04 log false open item; 11.65× | Nit | **RESOLVED** | `04` L526 "**Resolved elsewhere since round 1** … both fixed in 05's round-2 rewrite"; L435 B6 "**$337.83 ÷ $28.92 = 11.68×** (≈11.7× … [unverified derived])"; L551 same. |
| **R2-A12** 05 frame arithmetic; placeholder | Nit | **RESOLVED** | `05` L52 "**5,388–8,082** rendered frames" (matches 1,347×4/×6); L506 same. Placeholders gone: L150 "just below the 2026 p10 4.07 s"; L359 "small 3D 'AI' tag on meter label (diegetic); LED"; L416 "longest quiet stretch ≤3 s (22/25 refs pass; 2026 quiet-stretch median 2 s, p90 3.6 s)". Grep of `?` placeholders returns none. |
| **R2-A13** 01 contraction-list wording | Nit | **RESOLVED** | `01` L340 "one published **46-form** contraction list …; a common contraction list, **not exhaustive** … (A broader pattern … gives 82/1.41 …) Round-2 audit R2-A13: list coverage is not 'all standard contractions'." |

### Round-2 audit B

| Finding | Sev | Status | Evidence in current files |
|---|---|---|---|
| **R2-B1** 05 17-stage/7–9-reframe arithmetic; 0–2 hard cuts vs ≥95% | **Medium** | **RESOLVED** (in 05/07; 03 residue under R2-B2) | `05` L40 "**17 build stages + 8 named internal reframes = 25 composition changes over 44.9 s (~33.4/min)**, **0–1 hard cut ideal** … ≤5 only as a documented production fallback"; L95; §6.2 L354 "Composition-change count = **17 stage entries + 8 named internal reframes (IR1–IR8) = 25 changes … 33.4/min**"; L376–387 explicit IR1–IR8 list + "All other listed stage actions … are **micro-changes** … **not** 07 composition changes"; L389 "5 marked as optional hard boundaries … Plan A must convert at least 4 … → 0–1 hard cut"; §6.5 L415/L423 "25 changes / 44.9 s = 33.4/min (17 stages + IR1–IR8); hard cuts **0–1 ideal** … ≤5 fallback … ≥80% continuous". `07` L294 target "~30–35 changes/min" consistent (44.9 s → 25). `03` body residue flagged in §3. |
| **R2-B2** 03 not reconciled with 07 | **Medium** | **PARTIAL** | `03` L7–9 reconciliation-note bullets, L386–387 P0.4, L636–641 "Corrected numbers" bullets, L413–439 table (1 hard cut #8) are updated; "no 30 fps pass yet" removed (grep clean). **But** `03` still says L6 "2 hard cuts at **24–26** changes drops to ~92%"; L32 "(or the 05/07-aligned 17 stages + **7–9 counted reframes**)"; L363 "05's build uses **17 stages + 7–9 counted internal reframes = 24–26 composition changes over 44.9 s = 32–35/min**"; L366 "At **24–26** changes"; L415 "every stage carries **≥1 counted internal reframe** … the 05 build has 17 stages, **24–26 counted changes**"; L438 "≥1 counted internal reframe"; L642 "**0–1 hard cut** keeps ≥95% continuous at **24–26 changes**"; L371 "Because our captions are **~half the reference glyph size**". These contradict 05 (8 named IRs/25/33.4/min; fill 2.2–2.8% ≈ ref). |
| **R2-B3** "6 fades" label; 16 black spikes 12 clips; 98.7% wording | **Medium** | **RESOLVED** | `07` L13 "228 fast continuous reframes (95.8%), **6 brightness-extreme/dark-impact transitions (2.5%; … not fade ramps — all 6 coincide with black/impact spikes)**, 1 gradual dissolve (0.4%), … 3 strict hard cuts (1.3%)"; L23 "16 spikes across **11/12** clips; 68QZ has 0"; L97/L245 separate 12 fade ramps in 5/12. `05` L40/L330 "98.7% multi … 95.8% fast reframes + 2.5% brightness-extreme/dark-impact + 0.4% dissolve"; L347/L423 "black/impact spikes 16 in **11/12** clips". `03` L6/L642 same. |
| **R2-B4** 07-derived gates unvalidated; edge gate contradiction | Low | **RESOLVED** | `05` L410 "[proposal] house targets derived from 07 medians/ranges, not validated by the 25-clip procedure; pass counts shown" (raw 10/12, excl 9/12, trimmed 10/12, residual 12/12, camera 9/12, steps 11/12, energy 11/12; p10–p90 ranges given); L417 repeats; L346/L421 edge: p10–p90 **0.054–0.098**, house aim 0.075–0.090 "explicit art-direction goal (0.075 = raw ref median; bias-corrected ≈0.081; not 'upper half after bias')". `03` L643 also labels them house thresholds with pass counts. |
| **R2-B5** chunks/min p10–p90 mislabel; envelope median 2.95 | Low | **RESOLVED** | `05` L44 "(range 59.1–70.5; p10–p90 **62.2–70.4**)" and L340 "(range 59.1–70.5; p10–p90 62.2–70.4)"; envelope median **2.93%** L44/L341. `07` L20/L21 min–max vs p10–p90, envelope median 2.93%. `03` L8/L640/L642 correct. Grep `2.95%` appears only in revision logs. |
| **R2-B6** 12/25 → 15/25 locations | Low | **RESOLVED** | `03` L29/L642; `05` L348; see R2-A2. |
| **R2-B7** robust-motion 0th vs 1.8th percentile | Low | **RESOLVED** | `03` L31 "median 0.43 px and the raw mean 1.05 sit at the **1.8th percentile** … trimmed-98 mean 0.54 px and mean excluding cut samples 0.63 px sit at the **0th percentile**"; L662; `05` L42 and table L338 "0.43 (1.8th pctile; mean-series) / 0.54 / 0.63 px (0th pctile on trimmed-98 & excl-cut)". |
| **R2-B8** 07 wording/overclaim/traceability items 1–10 | Low | **RESOLVED** | `07`: (1) L19 "all 12 sampled 2026 clips"; (2) L17 "~9.4× the raw motion energy (7.3–11.5× across …)" (L300 "~9×" is rounded 9.4× raw; acceptable); (3) L113 "median **19.5/clip**" + sorted list; (4) L19 8H misread explanation; (5) L20 1267/1267 "near-definitional consistency check … segmentation is evidenced by boundary alignment"; (6) L18 "custom affine-vs-residual magnitude index … not a decomposition of raw flow energy"; (7) L325 force-includes all hard cuts / brightness-extreme points, L345 ltCg 26.57/31.17; (8) L346 docstrings DIS+RANSAC, ±3 px capped envelope; (9) L3/L47 fRB wording; (10) L21 "RGB ≥(255,253,255) … pure white 10/12". |
| **R2-B9** 03 sheet-description slips (28ts/dEk/qKP/Kpxh) | Low | **RESOLVED** | `03` L110 "full-frame host beats include 34 s and 51 s"; L579 dEk "7–8 s and 21–22 s are … split … 18 s and 34 s are full-frame wreck"; L266 "large outline type spanning ≈18–50% H (`qKP5dQVvCfA`; R2-B9)"; L30/L447/L647 Kpxh "no character-led shots … distant live-action pedestrian in road insert 24–27 s". |
| **R2-B10** 05 editorial leftovers / label slips | Low | **RESOLVED** (one residual summary line tracked live) | Placeholders gone (see A12). `05` L350 splits "**0/25 of v1's all-10 look point gates**" (10 metrics listed) and "**0/25 of all 12 point gates** including cuts 3–8 (21/25) and duration 40–45 (1/25)". L347 "16 across **11/12** clips"; L330 "98.7% non-hard"; L42/L338 1.8th/0th. Residual: L613 "hard-cut count ≤2 vs ≤5 deviation" (stale ≤2; see §3). |
| **R2-B11** 06/05 sound gate arithmetic; 06 v1 timings | Low | **RESOLVED** | `06` L302 "at most 1–2 planned accent/swell gaps > speech−10 dB … 11.5% of 78 ≈ 9 gaps … stricter house policy, not 'matching 11.5%'"; L280 timings; L306 "tail may ring into the following word under voice". `05` L477 stage 5 "**house target: at most 2–3 planned turn/landing gap swells > speech−10 dB — not derived from the measured 11.5% ≈ 9/78**"; L459 accents/overlap rules; L48/L504. (06 revlog L335 note now stale; §3.) |

### Round-2 audit C

| Finding | Sev | Status | Evidence in current files |
|---|---|---|---|
| **R2-C1** 05 draft gate overclaim + unmet ≤1 new term/sentence gate | **Medium** | **RESOLVED** | `05` L30 "**passes script gates 2–4** (shape/count/timing/number-count arithmetic) … **gate 1 (claim-owner signature …) and gate 5 (5–8-person cold read) remain OPEN** (R2-C1)"; L219 status "passes script gates 2–4 only … not a fact source and must not be voiced before gate 1 signs"; L236 heading "gate 1 signature + gate 5 cold read are OPEN; gates 2–4 pass in the v2 draft"; L241 gate 4 "**≤1 new core concept/sentence; linked labels may share a sentence only if each is glossed in voice or chip** — explicitly s5 (reserve power + megawatt-day) and s7 (independent monitor + capacity costs)"; L141, L193, L576. |
| **R2-C2** 05 §5.3 "word-gap rate 0.171/s" mislabel | Low | **RESOLVED** | `05` L307 "old chosen **energy** rate 0.171/s (11 pauses/64.48 s) is below the 0.19 target = **FAIL on rate** (word-gap equivalent not re-derived; max 0.608 s passes)"; L310 repeated verbatim; L493/L561. |
| **R2-C3** 05 "deliberately conservative" accent claim | Low | **RESOLVED** | `05` L459 "2 clear low-frequency accents + one optional soft sweep … **a house design above the measured mean candidate rate 1.77/min, justified only by the unconfirmed per-clip p90 candidate rate 3.5/min; 0–1 clear cue/40 s is the evidence-conservative figure; mandatory audition decides.**"; L48 no "deliberately conservative"; `06` L276 "house design, not 'conservative', audition decides". |
| **R2-C4** 06 turn timings vs 05 v2 | Low | **RESOLVED** | `06` L280 full 05 v2 timing map (So 6.9, Because 8.8, But 20.5, Then 31.2, landing 37.5, last word ≈44.3, tail 44.9); L283/L285/L287 updated; §7.1 setup table L275 "Follow 05 v2 §4.3". |
| **R2-C5** 08 "or 4/11 if 110–195" | Low | **RESOLVED** | `08` L183 "Old chosen pass **5/11** (45%; the same 5/11 pass 110–195 Hz — values 159.6, 117.2, 131.9, 143.4, 112.8 Hz)" (L176 "With p5–p95: f0 4/11" is a different, valid estimator). |
| **R2-C6** 02 revision-log pre-pilot rows unannotated | Low | **RESOLVED** | `02` L443 status note "rows **F-C1, F-C2 and F-C3** below … are **SUPERSEDED by the Post-pilot addendum** … historical only; do not implement them"; L447–449 each row prefixed "**[SUPERSEDED 25 Dec by Post-pilot addendum: use …]**". |
| **R2-C7** RTF inverse label | Low | **RESOLVED** | `08` L126 "standard RTF = compute/audio ≈ **4.3–6.8** … throughput ≈ 0.15–0.23 audio-seconds per compute-second"; L289 revlog. `02` L380 "standard **RTF ≈4.3–6.8** compute-seconds per audio-second (throughput ≈0.15–0.25 …)"; `05` L275/L318 "standard RTF ≈4–6 compute-seconds per audio-second, i.e. throughput ≈0.15–0.25 audio-s per compute-s". (08 L126 has a separate typo "8–7-word"; §3.) |
| **R2-C8** 11-line/33-call vs 10-line/30-call | Low | **RESOLVED** | `08` L217 "new 10-line draft, generate **3 takes per line = 30 calls**, ≈7.5–19.5 min (~8–20 min) … (old Film 003 11-line script was 33 calls — historical …)"; `02` L289/L387 "new 10-line script → 30 calls, ~8–20 min … old 11-line script would be 33 calls — old-script example only"; `05` L275 "10 lines → 30 calls". |
| **R2-C9** 05 §1 #3 57.3% sentences; §3.1 slow edge; C5 140 tokens; §5.4 anchor range | Low | **RESOLVED** | `05` L30 "inclusive written-voice **8/20 sentences (40%), 106/185 words (57.3%)**, core **6/20 sentences (30%), 85/185 words (45.9%)**"; L89 "**fast/tight edge**"; L185 "phrase is **5 tokens** (PJM, runs, America's, biggest, grid) → **139 tokens**"; L317 "old-anchor outputs across L1/L7 were **79–109 Hz** overall — L1 79.3/80.5/101.7/106.2, L7 108.7/97.4". |
| **R2-C10** 01 §4.1 "the silent clip" | Low | **RESOLVED** | `01` L322 "differences are from the 6 abbreviation merges and **the excluded untranscribed clip (`fRB508Qj3eQ`)**"; grep confirms no live "the silent clip" (remaining hits are negated "not silent" or revision-log quotes). |
| **R2-C11** 02 dead-gap wording vs 08 detector | Low | **RESOLVED** | `02` L229 "(detector-dependent: max gap 0.63 s under 08's speech-median−25 dB def; the 2.5–3.5/6.5–7.0 s dead gaps appear only under a low absolute-RMS threshold — not a contradiction and not a gate item)"; `08` L86 note "my energy-gap detector does not reproduce the audit's >1 s 'dead gap' on the reference (max 0.63 s …)". |
| **R2-C12** 05 token-band vs runtime coupling | Low | **RESOLVED** | `05` L145 "total = N/p + 1.40 s; for 44.4–45.0 s at p=3.08–3.10 only **N=133–135** fits (133–134 at 3.08; 134–135 at 3.10). If the pilot lands at 3.02 … trim only to the coupled fit (≈130–131 …) or obtain a producer-signed 46 s exception"; L50, L133, L239, L513 aligned ("never blindly trim to 128–130 at 3.08+"). |
| **R2-C13** anchor sparse-block IQR rule | Low | **RESOLVED** | `08` L149 "phrase-median IQR ≤5.0 st over 2 s non-overlapping blocks, computed only over blocks with **≥4 voiced frames**; require **≥3 valid blocks** … final partial <2 s remainder is ignored; if fewer than 3 valid blocks remain, do not pass by default — record longer / re-record"; `02` L261 A3 same; `05` L272 same. |

---

## 3. Automated stale/forbidden-string scan

Method: regex over `01`–`08` for the brief's forbidden/stale strings (`4/11`, `12/25`, `hands-only`, `no narration`, `silent outlier`, `2.95%`, `38–42`, `3–5 hard cuts`, `0–2 hard cuts`, `57.3%`, `3.05–3.10`, `passes the script gates`, `deliberately conservative`, `matching 11.5%`, `But ~23`, `43.4 s`, `14 shots`, `19.5 median`, `all-10`, `24–26`, `7–9 counted`, `32–35/min`, `≤2`, `silent`, `RTF`, `11 lines`, `33 calls`, `2.03`, `3.58`, `11.65`, plus `?` placeholders); every hit was inspected and classified as live-error vs quoted-historical/negated/legitimate.

### 3.1 Live residual occurrences (outside marked-historical/quoted blocks)

| Doc | Line | Text / stale string | Why live / required fix |
|---|---:|---|---|
| `03` | 6 | "Build target: **0–1 hard cut** (≥95% continuous); 2 hard cuts at **24–26** changes drops to ~92%." | Top reconciliation note still uses the old 24–26 base; change to "at 25 changes (17 stages + IR1–IR8)". |
| `03` | 32 | "…budget 14–16 setups for 35–45 s (or the 05/07-aligned **17 stages + 7–9 counted reframes**)…" | Stale R2-B1 plan; change to "17 stages + 8 named internal reframes (IR1–IR8) = 25 changes = 33.4/min". |
| `03` | 363 | "05's build uses **17 stages + 7–9 counted internal reframes = 24–26 composition changes over 44.9 s = 32–35/min** … at minimum every stage carries **one counted reframe**" | Contradicts `05` L354/L376–389/L415. Replace with 17+8=25 / 33.4/min; only the 8 named IRs count; other actions micro-changes. |
| `03` | 366 | "At **24–26** changes, 0 hard cuts = 100% continuous, 1 cut = 96%, 2 cuts = 92%" | Stale base; at 25 changes the 1-cut = 96% / 2-cut = 92% arithmetic holds; change "24–26" → "25". |
| `03` | 371 | "Because **our captions are ~half the reference glyph size** we get less free edge count from text, so aim at the upper half of the band." | Contradicts 03 P0.4/05 (build fill 2.2–2.8% ≈ ref 2.22–2.58%; old Film 003 was ~half). Reword to "old Film 003's captions were ~half…" or delete the sentence. |
| `03` | 415 | "…**every stage carries ≥1 counted internal reframe + 1–2 micro-changes** … the 05 build has **17 stages, 24–26 counted changes**." | Same stale plan; replace with 8 named IRs / 25 changes. |
| `03` | 438 | "Per-stage checklist: … **≥1 counted internal reframe** (for the 07-style change count) + 1–2 micro-changes" | Same; change to "named internal reframe only where listed (05: IR1–IR8); other actions are micro-changes". |
| `03` | 642 | "**0–1 hard cut** keeps ≥95% continuous at **24–26 changes**; 2 cuts = ~92%." | Same stale base in the "Corrected numbers S5 must use" block; change "24–26 changes" → "25 changes (17 stages + IR1–IR8)". |
| `05` | 613 | "…17-stage hand-coded schedule/16 GB laptop benchmark and fallback; **hard-cut count ≤2 vs ≤5 deviation**; …" | Stale "≤2" in the summary list; `05` §6.2/§6.5 and L477 now say **0–1 ideal / ≤5 fallback**. Change to "hard-cut count 0–1 ideal vs ≤5 fallback deviation". |
| `08` | 126 | "produces intelligible 48 kHz speech from short **8–7-word** prompts" | Nonsensical range/typo; correct to the actual pilot prompt-length phrase (e.g. "short 7–8-word prompts" or "short 8–17-word prompts" consistent with L1/L7). Not a measured number. |

Also live (non-forbidden-string, editorial): `05` L74, L422, L476 contain unescaped `|` inside markdown table cells (see §5); `06` L335 revision-log note says 05 §8 stage 5 still says "≤2 gaps" — historical log entry only, now outdated (05 L477 updated).

### 3.2 Verified historical / quoted / negated / legitimate occurrences (not errors)

- `12/25` — only in 03/05 quoted 1-fps historical statements and revision logs: `03` L270/L482/L619/L639 ("12/25 at 0 s" labelled 1-fps/superseded); `05` L44/L72/L121/L339/L548 (quoted old 1-fps observation, explicitly "coarse"/"superseded"); `03` L138 ("12 of 25 2026 first tiles" 1-fps fact, valid tied to 1-fps).
- `12/25` in `05` L585/L658 revlog as old→new (historical). `04` L214 "no (hands only)" is a Veritasium clip description (two hands holding an aerogel block), not the fRB label.
- `hands-only` — `03` L146 ("do not call it … hands-only"), L447 ("not hands-only"), L495/L630 (quoted old label in correction row), L657 (revlog); `05` L428 ("not hands-only"), L584 (revlog); none live as a claim.
- `silent` / `no narration` / `no voice` — live occurrences are negations ("not silent", "never call it silent/no voice"); `02` L16 quotes `"silent/no narration"` as withdrew; `07` L334 revlog quotes old "silent outlier"; `06` L331 revlog quotes old sentence; `01` L688/L700/L716/L720 revlog quotes; `03` L72/L512 negated. `04` L397 "silent or content-free openings" is about Veritasium long-form, a different context.
- `57.3%` — live legitimate word share for written-voice inclusive (106/185) and turn-token share 63/110; both explicitly labelled (`01` L29/L507; `02` L100/L163; `05` L30/L117/L268; `05` L268 says "63/110 (57.3%)" not core-7).
- `3.58` — `04` live corrected explanation (median word gap vs max 40.18), `02` L65 Ver contrast note, `05` L100 pause correction and L503 "3.58 s max pause" in the stop-doing/old-claims table (historical wrong claim listed).
- `38–42` / `36–42` — only quoted as superseded/withdrawn (`03` L640; `05` L44/L121/L556/L502); no live build target.
- `2.95%` — only in revision logs (`05` L592, `07` L337) recording the correction to 2.93%; live text uses 2.93% everywhere (`05` L44/L44/L341; `07` L21/L337; `03` L8/L638/L642).
- `But ~23` / `43.4 s` — only `06` L332 revlog quoting removed strings; live 06 uses 20.5 / 44.3.
- `14 shots` — only `05` L586 revlog "Old '14 shots' → 14 designed scenes / 7 detected shot segments"; live `05` L348/L494 use "14 designed scenes / 7 detected shots".
- `3.05–3.10` — no live occurrence; live pace gate is 3.08–3.10 (`05` L134/L239/L513; `08` L194 timing).
- `passes the script gates` / `passes its own gates` — live text only says "passes script gates 2–4 … gate 1/gate 5 OPEN" (`05` L30/L219/L476); old unqualified phrase gone.
- `deliberately conservative` — only `06` L334 revlog ("removed"); live 06/05 say house design / audition decides.
- `matching 11.5%` — only negated: `06` L302 "not 'matching 11.5%'", L335 revlog; `05` L459/L477 "not a share derived from the measured 11.5% ≈9/78".
- `0–2 hard cuts` — no live occurrence; live `05`/`03` use 0–1 ideal, ≤5 fallback (05 L40/L354/L389/L415/L423). `0–2` remains only as non-hard-cut unrelated ranges (e.g. "0.8" etc.). `05` L613 "≤2" is the residual live slip above.
- `all-10` — live uses are correct: `03` L350/L646 "all-10-band gate passes 5/25"; `05` L350/L410/L419 split "all-10 look point gates" (10 metrics listed) from "all 12". Not the old 12-metric listing error.
- `4/11` — live occurrences are old-chosen wps 4/11 (`02` L195/L332; `05` L302 "old 4/11 in" wps) or p5–p95 old chosen 4/11 (`08` L176); the wrong "4/11 if 110–195" H2 claim is absent from live text (only `08` L288 revlog quote).
- `24–26` / `7–9` / `32–35` — live only in `03` L6/L32/L363/L366/L415/L438/L642 (flagged above); `03` L564 has "24–26 s" for a clip description (`KloG4RLSVkY` cheek close-up), unrelated; `05` L40/L95 etc. use 25/33.4 correctly.
- `11 lines` / `33 calls` / `2.03` — all live occurrences are labelled old-script/historical (`02` L462 "v1, 11 lines", L228 old chosen 11 lines; L289/L387 "old 11-line script would be 33 calls — old-script example only"; `08` L167 heading "P(all 11 lines…) (the 11-line column above is historical)"; L191/L202/L217 old 11-line script historical; `08` L184 "2.03 counts D.C. as one token" explaining the disused number; `02` no live 2.03; `05` no 2.03; `07` L22/L190/L275 "2.03" is a chunk-duration p90 value, unrelated).
- `?` placeholders — scanned `05` (and other docs): the only `?` in 05 L161 is "Listener question (only ?)" meaning the one question mark; no dangling `07 1-s max quiet?` / `inside the 2026 p10 4.07?` / `meter label? keep diegetic` remain. `03` Appendix `?` marks are uncertainty flags in sheet descriptions (defined in Appendix preamble), not unresolved placeholders.
- `silent` in `06` L147 ("near-silent region") and `05` L50 ("do not silently overrun") are ordinary words.

---

## 4. Cross-document key-number check

Values re-read in docs and spot-verified against JSON (`data/aggregate.json`, `s2_zack_prosody.json`, `s6_summary.json`/`s6_loudness.json`, `s7_summary.json`, `s8_anchors.json`/`s8_repeat_check.json`, `scripts/s5_draft_check.py` output).

| Key number | Required value | Docs agreeing (locations) | Result |
|---|---|---|---|
| fRB description | untranscribed/ASR-failed; presenter on camera; narration unverified (not silent/hands-only) | `01` L14/L47/L589; `02` L16; `03` L30/L72/L146/L447/L495/L548; `05` L36/L428; `06` L39; `07` L3/L47/L309 | **AGREE** |
| 2026 human-like sheets | 24/25; only `68QZgeWnMYo` animals human-free; no pure no-human technical clip in 25 | `03` L30/L447/L647; `05` L36/L77/L428/L516 | **AGREE** |
| Locations ≥3 | 15/25 (3 single-location) | `03` L29/L642; `05` L348; JSON `s3_setups.json` (per round-2) | **AGREE** |
| 2026 voice envelope (n=24) | f0 median 154.2 Hz (p10–p90 125.9–175.4); range 15.57 st (15.6); wps 2.84 (2.67–3.10); RMS dyn 14.2 dB; density 0.984 | `02` L44–48/L149; `05` L26/L252–261; `s2_zack_prosody.json` verified (154.2; 13.82/15.57/18.40; 2.67/2.84/3.10; 12.59/14.20/16.47) | **AGREE** |
| Old chosen Film 003 | 3/10 measurable in band (3/11 incl. L4 null); spread 18.91 st; energy pause rate 0.171/s (11/64.48 s); L4 null | `02` L7/L193–194/L236; `05` L28/L300/L307/L310; `08` L192/L235/L241 | **AGREE** |
| 07 frame-level tempo | 31.9 changes/min (p10–p90 26.7–35.6; 26.0–39.5); 238 changes; 228 fast = 95.8%; 6 brightness-extreme = 2.5%; 1 dissolve = 0.4%; 3 hard = 1.3%; 98.7% non-hard; 10 s black spikes 16 in 11/12; fade ramps 12 in 5/12 | `07` L13–23/L97/Rows; `05` L40/L330/L347; `03` L6/L141/L642; `s7_summary.json` verified (238/3/228/6/1/0.987/0.958/9.6/11.0) | **AGREE** |
| 07 captions | first onset median 0.033 s (4×0, 7×0.033, 1×0.100; all ≤0.10); 66.7 chunks/min (p10–p90 62.2–70.4; min–max 59.1–70.5); median 2 words (mean 2.50; 2.504 JSON); 0.867 s; 99.8% direct; fill 2.22–2.58% (median 2.22); envelope 2.93–3.16% (median 2.93; capped ±3 px); centre 77.46–78.40% median 78.40; width 42.5–55.2% | `07` L19–21/L175–198; `05` L44/L340/L404/L422; `03` L8/L638–642; `s7_summary.json` verified (0.033, 66.715, 62.21–70.403, 59.07–70.52, 0.867, 0.022–0.026, 0.029–0.032, 0.775–0.784) | **AGREE** |
| 07 flow | raw 28.3 %H/s median (22.3–29.9); excl-trans 21.7; trimmed 21.1; local residual 8.8 work-px (7.3–9.5); camera index 0.609 excl (0.539–0.655); inliers 0.485; trans steps 19.1% (16.6–28.6%) carrying 37.6% (27.2–56.1%); old Film 003 3.0/2.45/1.83, residual 1.21, index 0.460, inliers 0.846 | `07` L17–18/L237–270; `05` L42/L330–338; `03` L7/L643; `s7_summary.json` verified (28.26, 22.30–29.95, 21.735, 21.13, 8.796, 0.609, 0.485, 0.191, 0.376) | **AGREE** |
| 05 script/timing | 134 tokens; 10 sentences [11,9,6,20,16,17,16,13,5,21]; 3 contractions; 1 question; 4 turns; 25 changes = 17 stages + IR1–IR8; 0–1 hard cut; 44.63–44.91 s; 48–52 chunks; pace gate 3.08–3.10 wps; coupled 133–135 tokens at 3.08–3.10 | `05` L30/L40/L95/L133–145/L219/L234/L239/L354/L376–389/L415/L422–423; `s5_draft_check.py` output; `03` L6/32/363/366/415/438/642 contradicts the 25-change plan (flagged) | **AGREE in 05/07/01/02/04/06/08; MISMATCH in 03 body (24–26 / 7–9)** |
| Sound 2026 | bed floor −30.8 dBFS (−35.5…−27.4), 15.8 dB below speech (13.0–21.7); 78/78 gaps >−45; loudness −10.84 LUFS (−11.62…−9.55); LRA 7.09 (6.42–8.32); tail 0.68 s (0.45–0.98); last 150 ms −58.0 dBFS (target ≤−50); 0 confirmed SFX, 1.77/min candidate; no beat (0.064) | `06` L13–33/L112–181/L265–276; `05` L48/L448–462; `s6_summary.json` verified (−30.8, −10.84, tail 0.678, last150 −58.005; r2026) | **AGREE** |
| Pilot 08 | old anchor 24.6/24.8% voiced (02 pyin 24.6%, 08/05 24.8%); proxy anchor 153.7 Hz; seed corr 0.47–0.85 (0.488 same-process / 0.847 fresh / 0.466 old take); RTF ≈4.3–6.8 (throughput 0.15–0.23/0.25); 10 lines → 30 calls; 5/11 both H2 bands; L6 2.19 | `02` L27/L253/L380–381/L387; `05` L275/L288/L317–318; `08` L76–86/L126/L148/L183–184/L217; `s8_anchors.json`/`s8_repeat_check.json` verified (24.8%, 153.7, corr 0.847/0.488/0.466) | **AGREE** (but `08` L126 typo "8–7-word") |
| 06/05 turn times | So 6.9, Because 8.8, But 20.5, Then 31.2, pause2 37.1–37.5, landing s10 37.5, last word ≈44.3, total 44.9; pauses 6.5–6.9 & 37.1–37.5; tail 0.6 | `05` L34/L156–170/L459; `06` L280; `05` §8 | **AGREE** |
| Film 003 old shots | 6 cuts / 7 detected segments; 3/7 ≥10 s = 43% (76% runtime); 4.2 changes/min; median interval 8.43 s; 4 fade ramps ~1 s | `03` L303/L642; `05` L348/L494; `07` L16/L118/L259–285 | **AGREE** |

**Mismatch summary:**

| # | Mismatch | Location | Required fix |
|---|---|---|---|
| M1 | 03 still states 17 stages + 7–9 counted reframes = 24–26 changes = 32–35/min (and "≥1 counted reframe per stage", "at 24–26 changes"), vs 05 17 + 8 IR = 25 changes = 33.4/min | `03` L6, L32, L363, L366, L415, L438, L642 | Replace with 17 + IR1–IR8 = 25 / 33.4/min; only 8 named IRs count; micro-changes separate; "at 25 changes" |
| M2 | 03 body says "our captions are ~half the reference glyph size" vs 03 P0.4/05 fill 2.2–2.8% ≈ ref 2.22–2.58% | `03` L371 | Attribute "half size" to old Film 003 or delete |
| M3 | 05 summary list says "hard-cut count ≤2 vs ≤5 deviation" vs 05 §6.2/§6.5/§8 0–1 ideal / ≤5 fallback | `05` L613 | Change ≤2 → 0–1 ideal |
| M4 | 08 "short 8–7-word prompts" nonsensical range | `08` L126 | Correct wording (7–8-word or actual range) |
| M5 | 05 table rows broken by unescaped pipe characters in cells | `05` L74, L422, L476 | Escape the pipe characters or use "abs(switch err)" / plain prose |

No measured value differs between docs and JSON (old anchor 24.6% vs 24.8% is the documented pyin-frames vs 08-table/voiced-pct distinction; both are quoted in 02 and allowed by the brief).

---

## 5. `05` structure / draft-check sanity

- **Headings/order intact:** `# 05 …` with §1–§10 (1 Executive summary; 2 old-research critique; 3 reconciliations; 4 script blueprint incl. 4.1–4.8; 5 voice blueprint 5.1–5.4; 6 picture blueprint 6.1–6.7; 7 sound; 8 production order; 9 stop-doing; 10 open questions; revision log; round-2 minor-fix pass; remaining open items/questions). 617 lines; no truncated sections or orphaned headings.
- **Tables:** 18 markdown tables detected; 15 are column-consistent. **3 rows have unescaped `|` inside cells and will render with extra columns in GFM**:
  - L74 (contraction regex `i'm|i've|…` in a 5-column row): 18 pipes vs 6 expected.
  - L422 (`boundary |switch err| ≤0.10 s`): 6 pipes vs 4.
  - L476 (`caption sync |switch err| ≤0.10 s`): 8 pipes vs 6.
  All other docs `01–04, 06–08` have 0 malformed table rows.
- **`scripts/s5_draft_check.py` run (system Python 3.11.9):** output matches `05` §4.7/§4.8 exactly:
  - 10 sentences, 134 tokens, lengths `[11, 9, 6, 20, 16, 17, 16, 13, 5, 21]`, mean 13.4, median 14.5, min/max 5/21.
  - Sentence-initial core turns: 4 (So s3, Because s4, But s6, Then s8; 40.0%); longest turn-free run 2; 1 question mark; 3 contractions (`isn't`, `it's`, `you're`, 2.24/100w); 5 you-tokens; 0 first-person; 0 colon/semicolon/em dash; 3 numeric sentences (s5, s6, s7).
  - Timing: 3.10 wps → 43.23 s + speech span 44.03 → total 44.63 s (delivered 3.04); 3.08 wps → 43.51 + 44.31 → 44.91 s (delivered 3.02); script also prints 3.05 → 45.33 s and 3.00 → 46.07 s, consistent with the coupled warning (not gates).
  - Script output's status line "DRAFT v2 (illustrative only; claim-owner signature required)" and doc L219 status "passes script gates 2–4 only … gate 1 and gate 5 remain OPEN" agree.

---

## 6. Final assessment — ready to guide production?

**Yes, with the minor editorial residuals above.** The production spec (`05`) and its measured sources (`01`–`04`, `06`–`08`) are internally consistent on every number and gate that drives the build: 134-token/10-sentence draft, 3.08–3.10 wps coupled to 44.4–45.0 s / 133–135 tokens, 17 stages + 8 named IRs = 25 changes / 33.4/min, 0–1 hard cut ideal (≤5 documented fallback), 48–52 caption chunks at 2.2–2.8% fill, 08-aligned voice tiers/seeds/anchor gate, 06-aligned sound bed/tail/accents. The residual defects are a handful of stale paragraphs in `03` (a reference study, explicitly superseded by `05`/`07` at the top of the file), one stale "≤2" in a `05` summary line, one typo and three markdown table rows. Fixing them is a 30-minute editorial pass and does not invalidate any target.

**Production gates (open by design — NOT research defects, must stay gated):**
1. **Claim-owner gate 1 (blocking):** line-by-line sign-off of `05` §4.4/§4.7 — visual-only C5 identity, C4 literal ledger guard waiver ("spreads that cost…"/"Including your bill") + "builds bigger lines" omission, C2/C3 compressed wording, C7 "capped at" + date/4th cap visual, C8 four-auction scope omitted from voice, C9 "made … pay" vs "says … must pay" + rulemaking-not-finished caveat, C10 "monthly", s9 paraphrase, optional ≈11.7× derived figure.
2. **Cold-read gate 5 (blocking):** 5–8 naive readers/listeners retell the chain; fix first confusion; record verbatim; plus private phone screening (stage 6).
3. **Clean consented human anchor + human audition:** record 6–30 s neutral anchor with 3 takes, transcript + CONSENT/licence sidecar/SHA-256; calibrate 08 §4.1 on the first clean-human pass; no proxy TTS splice; mandatory line A/B + full-film listen (no listening has been done yet).
4. **Voice pilot pacing feasibility:** 3-line pilot (s1/s6/s10, 3 takes/line, fixed seed list, one style) must project ≥3.08 articulation wps and pass Tier 1; fit N/p + 1.40 ∈ 44.4–45.0 or get signed 46 s exception; untested one-call/combined/merge modes.
5. **Stage 3 hardest-stage look test + 16 GB laptop benchmark:** data hall + map/ledger or auction/cap + night pull-back at 1080×1920 30 fps with final post/captions/sub-frame blur; measure s/frame (≤1.5 avg/≤2.0 hard), RAM ≤12 GB, VRAM ≤5.5 GB, disk ≤15 GB, fallback triggers; decide 17-stage vs 11–12-stage plan; frame-level verification on our render (25 changes, 0–1 hard cut, ≥95% continuous, ≥40 1-s jumps).
6. **Sound audition and mix choices:** bed non-masking of "$28.92", "$337.83", "$29.4B", "PJM", "13 states"; 1 baseline + optional second accent + optional sweep read as punctuation; house −14 LUFS exception vs −11; certified LUFS/TP; under-speech music/SFX/key identity remains [unverified].
7. **1080p caption/post/lens validation:** test fill/envelope/centre, outline/shadow/width at 1080p; post/lens/bloom/DoF/grain/vignette are house starting values only; last-caption hold vs clear; watermark/credit/30 vs 29.97 fps/1080p-native house exceptions.
8. **Opening/density acceptances:** 11-word first sentence resolves ~3.6 s (just below 2026 p10 4.07 s); 10-sentence mean 13.4-word density; no-character outside-modal variant; 44.9 s above-median duration; derived ≈11.7× sign-off.

**Research defects remaining (not production gates):** the eight stale statements in `03` (L6, L32, L363, L366, L371, L415, L438, L642), `05` L613 "≤2", `08` L126 typo, `05` L74/L422/L476 table pipes, and the stale `06` revlog note. None changes a measured target, gate or draft number.

---

*End of Round-3 verification. Read-only verification; only `audit/round3-verification.md` was written. No doc, data, script or ledger file was modified.*
