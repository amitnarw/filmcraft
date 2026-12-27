# Craft bench — control-off

Run: `C:\Users\Narwal\Desktop\projects\remotion\out\craft-bench\p7\control\run` · 30 fps · 805 frames · 26.83 s
Loudness: -14.05 LUFS / -1.5 dBTP

## Hook (320 px)
- lit **true** · moving **false** · readable **false** — luma 0.472, motion 0.0028, flat 5%, colour 32.0
- flag: hook does not move: frame 0 vs 2 differs by 0.0028 < 0.003

## Shots (6, 0 flagged by the code checks)
| beat | subject | t / frame | luma | flat | colour | problems |
|---|---|---|---|---|---|---|
| hook | scene EWS | 2.00s f60 | 0.47 | 5% | 32 | ok |
| b1 | cafe WS | 6.17s f185 | 0.32 | 18% | 28 | ok |
| b2 | hero FS | 10.33s f310 | 0.36 | 13% | 40 | ok |
| b2-2 | hero CU | 14.27s f428 | 0.21 | 17% | 38 | ok |
| b3 | skyline MS | 18.73s f562 | 0.60 | 42% | 54 | ok |
| b4 | hero MS | 24.03s f721 | 0.11 | 36% | 20 | ok |

## Seam, dips, onsets
- seam (first vs last frame, mean |luma|): 0.3885 — gate only for looping films
- brightness dips: 8 flagged of 805 frames — f486 Δ-0.210, f487 Δ0.210, f635 Δ0.135, f636 Δ-0.136, f643 Δ-0.106, f644 Δ0.180, f645 Δ0.462, f647 Δ-0.139
- audio onsets: 0 flagged of 0
- determinism hash (frames 0, 201, 402, 603, 804): `4d16862e081e83e6eea07e0da7a1896c20e7cc82092ec80b4548ac2f2a9c42ea` — compare reruns at 1 and 6 tabs with the same seed

Contact sheet: `contact-sheet.png` · metrics: `metrics.json`
