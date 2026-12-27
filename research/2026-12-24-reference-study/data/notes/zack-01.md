# zack-01 extraction notes

Extractor: `scripts/extract.py --platform zack --ids-file data\batches\zack-01.txt --model small.en`
Run finished in one pass: 10 newly extracted + 1 skipped as already present (`rQ64SjmogKg`). All 11 have both `data\zack\<id>.json` and `contact\<id>.jpg`.

| id | title | views | duration_s | words | words_per_s | f0_median_hz | n_cuts | median_shot_s | motion_mean_px |
|---|---|---|---|---|---|---|---|---|---|
| rQ64SjmogKg | The Gamer Who Logged Out Forever 😢 | 189132 | 40.797 | 110 | 2.75 | 128.5 | 2 | 6.5 | 6.626 |
| 2n5x7gSqNYE | Why People Agree To Small Favors 🤔 | 821493 | 33.669 | 95 | 2.89 | 167.1 | 2 | 13.0 | 6.033 |
| l6wc3_g3phc | Why Airplane Bathrooms Have Ashtrays 🤔 | 9796208 | 30.256 | 87 | 2.95 | 171.5 | 2 | 9.0 | 4.105 |
| bxVmMexAjII | He Accidentally Got Into His Dad’s Taxi 😥 | 4026829 | 52.802 | 136 | 2.61 | 149.3 | 6 | 6.0 | 5.21 |
| E3eEJiceNrY | How The Luck Dragon Came To Life 😮 | 1243826 | 37.338 | 104 | 2.83 | 175.0 | 3 | 7.13 | 4.729 |
| 8H_kI3jisUc | The Student With The Answers 😌 (fable) | 8102631 | 50.852 | 134 | 2.68 | 170.5 | 5 | 6.62 | 5.796 |
| f4maj812xzQ | How The Fake Bounce Trick Works 😏 | 5855848 | 25.983 | 86 | 3.34 | 118.5 | 3 | 5.5 | 4.847 |
| HPz6XuudIVo | Scientists Rebuilt A Mummy’s Vocal Tract 😨 | 1195707 | 26.842 | 73 | 2.86 | 124.8 | 2 | 6.25 | 5.634 |
| 5hmhXdPHfW8 | This Christmas Prediction Came True 😮 | 2081018 | 36.757 | 108 | 3.02 | 143.4 | 4 | 5.25 | 5.115 |
| IqXzCiuX2ck | Cop Moves Into A Dead Man’s Home 🤨 | 1385917 | 32.392 | 99 | 3.12 | 158.2 | 3 | 8.66 | 5.974 |
| zHEC3ojOCA0 | How FNAF Was Invented 🤔 | 7328007 | 35.805 | 96 | 2.73 | 176.6 | 3 | 8.12 | 4.976 |

## Observations (from contact sheets of all 10 freshly extracted videos)

- **Overall look:** every video is clearly AI-generated (likely Veo-class) 9:16 vertical, ~26–53 s. Stylized "3D cartoon-realistic" people with waxy skin, soft painterly surfaces, slightly plastic hair and eyes. Backgrounds are clean and storybook-simple, with real-world text garbled (shirt logos reading "ZACK ON FILMS"/"ZACK ON FILM", "BagsHAW" taxi plate, "ESPDM DERBY" phone listing, "Take Home Test"/"Answer Shet" papers) — a running in-scene brand watermark.
- **Lighting:** high-key, soft, even studio-style lighting for daytime scenes (l6wc3 bright=143, f4maj bright=162, 8H_kI3 bright=140), while "night/dark" stories go warm-dark (bxVmMexAjII bright=74.8, IqXzCiuX2ck 87, zHEC3ojOCA0 85.7). Color is strongly art-directed per episode: saturated cobalt/teal rooms in 2n5x7 and 8H_kI3, warm sunset orange/purple in 5hmhXdPHfW8, bright flat sky-blue in f4maj812xzQ, desaturated clinical grey in the airplane lavatory (l6wc3 sat=44.8). Saturation and colorfulness track scene mood much more than realism.
- **Camera / framing:** mostly medium and close shots at eye level, shallow depth of field (blurred backgrounds), mild handheld drift and slow push-ins. Frequent over-the-shoulder and reaction close-ups (shocked faces, hands on head), plus quick object inserts (coins on palm, handwritten note, permit, test sheet, horse-race board, phone screen). In zHEC3ojOCA0 a CRT monitor/Windows desktop shot and a keyboard typing shot appear as literal props.
- **Motion-graphics overlays baked into shots:** glowing explanatory graphics appear in-world: a warm glowing food-bowl/meal icon and checklist/percentage icons in 2n5x7gSqNYE, red warning triangle and cloud insert in 8H_kI3jisUc, white wave/vibration rings on the 3D-printed vocal tract in HPz6XuudIVo, yellow arrows + ghosted double-exposure board flips in f4maj812xzQ, red/green map pins and route arrows in the final map shot of bxVmMexAjII.
- **Captions:** burned-in white sans-serif, centered in the lower third with subtle black shadow/outline; short 2–5 word chunks timed tightly to speech, lowercase/mixed case, no highlight color. They often sit exactly over a character's chest, which is why the burnt-in text is visible in almost every contact-sheet tile.
- **Shot rhythm and a surprising JSON discrepancy:** the cut detector reports very few hard cuts (n_cuts 2–6, median shot 5.25–13.0 s), but the contact sheets show visual setups/characters changing every ~2–3 s. Most transitions appear to be AI-style morphs/matched cuts (same room or subject re-generated) that barely move the luminance histogram, so `n_cuts` / `median_shot_s` likely undercounts the perceived edit pace for this channel. Worth keeping in mind before treating those fields as real editing tempo.
- **Story structure visible in sheets:** cold-open hook (often an object/insert or aerial establishing shot), a "How/Why" question, a turn, then rapid escalation and a final payoff shot (e.g., the "F F F" report cards in 8H_kI3, "He could have been a hero" extra in bxVmMexAjII, the police arriving at the house in IqXzCiuX2ck).
- **Audio/prosody numbers:** speech is fast and continuous — 2.61–3.34 words/s (median ~2.85), short pauses (max pause 0.44–0.78 s), RMS dynamic range 12.8–16.5 dB. Median f0 splits into two clusters: ~118–128 Hz (f4maj812xzQ, HPz6XuudIVo, rQ64SjmogKg) and ~143–177 Hz (others), consistent with two different narrator voices or pitch styles across the batch. Reading grade is low (Flesch-Kincaid 5.0–8.1); "you/your" appears 0 times in 6 of 10 (third-person story narration) and 3–6 times in the two explainer-style videos (2n5x7gSqNYE, f4maj812xzQ).
- **Views are extremely top-heavy:** l6wc3_g3phc (ashtrays) 9.8M and 8H_kI3jisUc (fable test) 8.1M vs rQ64SjmogKg 189k; nothing in the visual metrics cleanly separates them.
- **Technical note:** downloaded source is 144x256 (low-bitrate vertical), so all video metrics (edge density, motion, colorfulness) are measured on very small frames; motion_mean_px clusters tightly at 4.1–6.6 px.

## Failed ids

None. All 11 ids in `data\batches\zack-01.txt` have `data\zack\<id>.json` and `contact\<id>.jpg`.
