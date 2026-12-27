# Craft bench — det-concurrency6

Run: `C:\Users\Narwal\Desktop\projects\remotion\out\craft-bench\p7\det-concurrency6\run` · 30 fps · 805 frames · 26.83 s
Loudness: -14.16 LUFS / -2.47 dBTP

## Hook (320 px)
- lit **true** · moving **true** · readable **true** — luma 0.490, motion 0.0032, flat 12%, colour 33.2
- no flags

## Shots (6, 0 flagged by the code checks)
| beat | subject | t / frame | luma | flat | colour | problems |
|---|---|---|---|---|---|---|
| hook | scene EWS | 2.00s f60 | 0.49 | 12% | 33 | ok |
| b1 | cafe WS | 6.17s f185 | 0.33 | 17% | 28 | ok |
| b2 | hero FS | 10.33s f310 | 0.37 | 15% | 41 | ok |
| b2-2 | hero CU | 14.27s f428 | 0.22 | 19% | 39 | ok |
| b3 | skyline MS | 18.73s f562 | 0.62 | 46% | 55 | ok |
| b4 | hero MS | 24.03s f721 | 0.11 | 32% | 20 | ok |

## Seam, dips, onsets
- seam (first vs last frame, mean |luma|): 0.4011 — gate only for looping films
- brightness dips: 7 flagged of 805 frames — f486 Δ-0.216, f487 Δ0.215, f635 Δ0.138, f636 Δ-0.139, f644 Δ0.197, f645 Δ0.232, f647 Δ-0.130
- audio onsets: 0 flagged of 0
- determinism hash (frames 0, 201, 402, 603, 804): `aca84452b3ac7aceb6746c874a3c030add9e3df42d671b39eef733afda3f7fd8` — compare reruns at 1 and 6 tabs with the same seed

Contact sheet: `contact-sheet.png` · metrics: `metrics.json`
