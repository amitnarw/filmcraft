# zack-05 extraction notes

Batch: `data/batches/zack-05.txt` (11 ids). Extracted with `scripts/extract.py --platform zack --model small.en`.
All 11/11 succeeded on the first pass; 11 JSONs (`data/zack/<id>.json`) and 11 contact sheets (`contact/<id>.jpg`) exist and are non-empty.

## Table

| id | title | views | duration_s | words | words_per_s | f0_median_hz | n_cuts | median_shot_s | motion_mean_px |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| KpB_yOJcsmg | Disney World Has A Secret 😨 | 41,466,137 | 54.52 | 155 | 2.88 | 122.7 | 11 | 4.0 | 2.15 |
| MMaQpXnMaDk | The horrifying case of Mr. Blobby 😱 | 39,750,634 | 36.60 | 109 | 3.05 | 108.1 | 6 | 4.25 | 3.91 |
| JEUlSDAXlXU | Raising the Titanic 😦 | 13,456,826 | 32.57 | 115 | 3.55 | 110.6 | 6 | 3.75 | 1.143 |
| jTbeIL5W-1M | The Untold Turth of the OTHER What-A-Burger... | 5,951,213 | 33.87 | 107 | 3.17 | 118.5 | 6 | 3.25 | 1.491 |
| t0ezeZ4Iag4 | Creepy Abandoned Theme Park 😱 #shorts | 14,504,438 | 55.52 | 147 | 2.82 | 106.2 | 9 | 5.0 | 3.658 |
| dEkugqcKW50 | This is why the Titanic is Disappearing😔 | 51,805,303 | 35.84 | 111 | 3.11 | 103.8 | 6 | 4.0 | 1.69 |
| 7vwjyVLcAU8 | Buc-ee’s vs Denton | 15,092,228 | 49.58 | 173 | 3.49 | 99.7 | 10 | 3.0 | 1.735 |
| 1t4493BFQNs | 🚽 The Famous Buc-ee's Bathrooms | 6,263,716 | 34.63 | 107 | 3.11 | 99.1 | 5 | 5.0 | 1.537 |
| IrmAqCMEPbA | Buc-ee’s vs Alabama 🦫😬 | 12,686,176 | 49.55 | 181 | 3.66 | 97.4 | 9 | 3.25 | 1.761 |
| 28tsWUtJP7U | The BIGGEST Gas Station in the WORLD 😮 | 12,137,081 | 52.45 | 184 | 3.52 | 102.0 | 10 | 4.75 | 1.502 |
| qKP5dQVvCfA | Jeff Bezos' Net Worth VS. Yours #Shorts | 22,175,315 | 28.13 | 64 | 2.30 | 100.8 | 0 | 28.13 | 0.962 |

All clips are vertical Shorts (144x256 or 202x360, 29.97 fps), uploaded 2022-02-10 to 2022-03-06, 5.95M–51.8M views.

## Observations from contact sheets (viewed 9 of 11: all except 7vwjyVLcAU8 and 1t4493BFQNs)

- **Uniform Shorts grammar, three visual "modes".** Every clip is a rapid alternation of (a) the host talking to camera (headphones, desk mic, grey/olive tee, warm room), (b) full-frame archive/stock photos, news screenshots, satellite maps with red pin markers, and (c) bold centered keyword cards. The contact sheets read almost like slide decks with a face cut in every few seconds.
- **Captions are burned-in, bottom-center, word-by-word**, white sans-serif with black outline/stroke, often 1–3 words per frame advancing in sync with narration (e.g. KpB: "There's no description" → "of what it is"; JEUl: "raised a 20 ton section"). The Jeff Bezos Short is the exception: larger floating mid-frame captions in a rounded outline font ("Thousand", "Equals", "Net Worth", "186B", "(you)") and no host at all.
- **Big typographic emphasis cards punctuate the timeline**: single huge centered titles on a flat/solid background — "Company" / "RMS Inc" on black (JEUlSDAXlXU), "2003" in red-orange bubble type (28tsWUtJP7U), "Is Disappearing" / "an" / "Rate" (dEkugqcKW50), blurry transition slams ("arrive at the island", "park.", "complete") used as whip/zoom wipes between sections. The Whataburger clip opens on a giant "Whataburger" title lockup over a red background and uses a flat orange panel with the W logo as a recurring card.
- **Lighting splits sharply by topic.** Host/road-trip clips (Buc-ee's, Whataburger) are bright and warm: brightness 116–143, warm/cool +0.24 to +0.43, saturation 64–91. Titanic clips are dark, cold, cyan underwater footage / black title cards: brightness 58–61, warm/cool −0.62 and −0.86, saturation 103–140 (the highest saturation in the batch comes from the blue water, not from a grade). The Mr. Blobby clip is pink/magenta (sat 88) against pale white sets; the theme-park clip is dark forest green/black (brightness 79). The Jeff Bezos clip is a flat high-key white cyclorama, brightness 186 (the brightest in the batch, sat only 33).
- **Camera and motion are very restrained.** Mean optical flow is 0.96–3.9 px/frame everywhere; the "motion" that exists is animated map zoom/pan and added red location pins (Buc-ee's clips repeatedly push in on a satellite map of Texas/Florida/Alabama, pin flags popping in one after another), Ken Burns-style pushes on stills (the Whataburger shot holds a static sign then cuts), and small caption/asset motion. No handheld shake, no handheld vlog energy — the host is locked-off on a tripod.
- **Shot rhythm: 3–5 s median, but bimodal.** Typical pattern is several 1.5–4 s flips (still → host → card) interrupted by one long anchor hold: 13.5 s in jTbeIL5W-1M, 12.25 s in 7vwjyVLcAU8, 11 s in t0ezeZ4Iag4, 9.75 s in 28tsWUtJP7U, 15.75 s first shot in MMaQpXnMaDk. So cuts-per-minute is ~9–15 even though the "feel" is fast, because the long holds carry the narrative. Shortest shots are 0.5–0.75 s "blink" inserts at section boundaries (e.g. KpB shots of 0.75 s and 0.77 s at the end).
- **Distinct sub-styles inside the batch.** (1) The "mystery/creepy" clips (MMaQpXnMaDk, t0ezeZ4Iag4, JEUlSDAXlXU) show a PIP/webcam-style host box inside archive imagery (e.g. host inset over the old park photo, animated yellow blur wipes, a "haunted" red-tinted frame, nighttime desaturated park shots) and horizontal-letterboxed 202x360 frames. (2) The "Buc-ee's / Whataburger" business-explainer clips are a cleaner, brighter template: host + full-bleed photo + map + text card, with a consistently warm orange/red accent palette (Whataburger red-orange panels, Buc-ee's yellow-red beaver logo). (3) qKP5dQVvCfA is a different format entirely: 28 s single locked-off top-down tabletop shot on white, hands stacking/moving bundles of cash while celebrity cut-out heads (Bezos, Oprah, etc.) float in, captions in the middle of frame.
- **Surprising numbers.** qKP5dQVvCfA has `n_cuts = 0` and `median_shot_s = 28.13` — the histogram cut detector sees the continuous hands-and-cash motion as one shot (motion_mean_px 0.962, the lowest in the batch); it is also the slowest (2.30 wps, 64 words) and shortest (28 s). JEUlSDAXlXU has the lowest motion (1.14 px) despite 6 cuts — long holds on slowly drifting underwater stills. MMaQpXnMaDk has the highest motion (3.91 px) thanks to the busy pink-costume footage and host PIP moves. Speech rate cluster is tight (2.8–3.7 wps) and f0 cluster is 97–123 Hz, with the Titanic and Disney clips highest (122.7 for KpB). Pause counts ≥0.25 s range 3–14 (t0ezeZ4Iag4 has 14, dEkugqcKW50 only 3).
- **Text on screen isn't only captions**: map labels ("Houston", "San Antonio", "Titanic", "2003", "Discovery Island"), phone screenshot of a news article (IrmAqCMEPbA at ~6–19 s, with yellow highlight), a "DID YOU KNOW" style date card ("1995", "2002", "2005", "2006" on KpB), and a real news-broadcast clip with its own lower-third ("ALABAMA LOCATION SUSPENDED..." at ~10–13 s in IrmAqCMEPbA) — i.e. third-party footage is layered under the creator's own caption track.
- **Data hygiene note**: titles in the batch file are mojibake for the curly apostrophe in two ids ("Buc-eeA+s vs ..." in the TSV; the JSON has the correct "Buc-ee’s vs ..."), and one title has the creator's typo "Untold Turth". Ignore the TSV titles and read `title` from the JSON.

## Failed ids

None. All 11 extracted successfully on the first run (no errors in `data/errors/` for this batch; no retries needed).
