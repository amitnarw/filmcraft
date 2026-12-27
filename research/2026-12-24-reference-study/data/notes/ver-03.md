# ver-03 — extraction notes (Veritasium batch, 10 ids)

Extracted with `scripts/extract.py --platform ver --ids-file data/batches/ver-03.txt --model small.en` (first 150 s of each video). 9/10 succeeded; 1 failed after one retry (see bottom).

## Metrics

| id | title | views | duration_s (clip) | words | words_per_s | f0_median_hz | n_cuts | median_shot_s | motion_mean_px |
|---|---|---|---|---|---|---|---|---|---|
| 8EGXqZRwbzw | Destination: Alaska | 84154 | 150.001 | 563 | 3.81 | 140.1 | 14 | 8.00 | 0.658 |
| og1CzUmnSlE | Transit of Venus! Sydney 2012 Contacts, Contracts and Parallax | 142045 | 150.001 | 396 | 2.67 | 132.3 | 17 | 5.62 | 1.384 |
| YHBvOOX3RJQ | Physics Nobel Prize 2011 - Brian Schmidt | 242283 | 150.001 | 480 | 3.25 | 122.0 | 18 | 6.25 | 0.784 |
| akIBlq5xAec | We Tagged a Great White Shark! | 306628 | 150.001 | 437 | 2.92 | 134.6 | 19 | 5.88 | 3.035 |
| qiiFMRYUEQM | How Can Trees Be Taller Than 10m? | 310000 | 150.001 | 494 | 3.33 | 127.8 | 11 | 7.00 | 1.244 |
| _xU3IRbCbyQ | How a Shark Attack Survivor Invented Cage Diving | — | — | — | — | — | — | — | — |
| 1ZcOusmB4Ls | Sound + Fire = Rubens' Tube | 428198 | 150.001 | 429 | 3.05 | 191.4 | 12 | 6.38 | 0.718 |
| xmYss_hNF4Q | Epic Slow-Mo Drum Implosions! | 434752 | 150.001 | 336 | 2.34 | 193.7 | 17 | 4.75 | 0.907 |
| 6wr_Zw1uGY8 | How To Clean Up Space Junk | 462889 | 150.001 | 391 | 2.66 | 137.7 | 21 | 4.88 | 1.094 |
| knwiWm4DpvQ | What Causes The Northern Lights? | 482114 | 150.001 | 408 | 2.75 | 133.8 | 19 | 2.75 | 0.627 |

## Opening 15 s breakdowns

### 8EGXqZRwbzw — Destination: Alaska
- First sentence (2.0–7.7 s): "I'm just packing my bag for Alaska, and if you want to know why I'm going to Alaska, well, you're not the only one." Then "It seems I've become the why guy on a new morning show on Channel 10 called Breakfast."
- Visuals: 0–1 s black fade-in; 2–9 s one static side-on shot of the presenter in a black tee standing profile in a dim, cluttered room (mirror/coat rack, warm lamp) — he is packing. 10–11 s a hard cut to a whiteboard covered in hand-written "why" notes/arrows (word-cloud graphic). 12–13 s back to the dim room.
- 14–15 s cuts to a warm orange/red-lit sit-down interview framing with a lower-third graphic ("WHY GUY…", small caption bar bottom-left) — the show-interview clip the narration just introduced.
- Hook: mild personal mystery ("why Alaska") + self-deprecating joke ("you're not the only one") over a deliberately dark, static cold-open, then a whiteboard question graphic and interview-name-drop. Low motion (0.66), slow rate (3.81 wps).

### og1CzUmnSlE — Transit of Venus! Sydney 2012
- First sentence (1.2–5.5 s): "Now, there are very few things that will get me out of bed in the morning before 8 o'clock. But the transit of Venus is one of them because this is the last time it's going to happen in my lifetime."
- Visuals: 0–1 s black fade; 2–13 s single handheld wide-angle selfie: presenter in blue shirt, lit by bright ceiling downlights in an office/house hallway; 14–16 s cut to him at a steering wheel in the car; 17–19 s sunlit Sydney street/buildings; 20–31 s low-angle handheld selfie with trees and sandstone buildings, sunglasses on.
- Hook: stakes framing ("last time in my lifetime") with fast handheld first-person "morning of" vlog energy. High-ish motion (1.38) for an on-screen-talking opening; 17 cuts in clip.

### YHBvOOX3RJQ — Physics Nobel Prize 2011 - Brian Schmidt
- First sentence (1.6–6.3 s): "There are few things in the world that seem more constant than the stars in the night sky." Then "If you look up at the Milky Way, you will see the same thing that people have looked at for thousands and thousands of years."
- Visuals: 0–1 s black fade; 2–19 s low-key candle-lit shot of the presenter (white tee) in a pitch-dark room, single warm candle flame bottom-centre, direct to camera. Cutaways: 10–15 s star-field / Milky Way over silhouetted trees; 18–24 s bright daylight window framing a second speaker in a blue shirt.
- Hook: a quiet, cinematic, high-contrast visual (candle vs. cosmos) under a philosophical claim, then a "but" turn at ~13.5 s ("as Professor Schmidt found out, the universe is a much more dynamic place…"). Slow, deliberate, low motion (0.78), low f0 (122 Hz).

### akIBlq5xAec — We Tagged a Great White Shark!
- First sentence (0.0–5.0 s, audio starts immediately, no cold-open title): "This [pinger] we placed right in next to the dorsal fin, that's the pinger." Then "If you put it on that bone behind your ear, you can hear it pinging."
- Visuals: 0–6 s handheld on a boat deck, presenter in grey/blue jacket against bright overexposed sea, a second person crossing frame; 7–10 s close-up hands working over an orange/black case; 11–15 s cut to a woman in a dim wood-panelled cabin holding a white device to her ear and smiling at camera; 16–24 s young bearded man in the cabin pressing something to his ear, grinning; 25–33 s macro shot of a finger pressing a white rectangular device on a table.
- Hook: starts mid-action ("this is the pinger") and immediately promises a sensory demo ("you can hear it pinging"), paid off at 11 s by two different people listening with the device to their ear. Highest motion in batch (3.04) and most frequent cuts (19, median shot 5.9 s) from rapid location/people hopping.

### qiiFMRYUEQM — How Can Trees Be Taller Than 10m?
- First sentence (1.1–10.0 s): "Now, in a previous video, I showed you that you can only suck up a straw that's 10.3 meters long, and that's even if you can create a perfect vacuum inside your mouth." Then "If you haven't seen the original video, check it out. But that raises an interesting question, which is, how can these trees, which are 100 meters…"
- Visuals: 0–1 s black fade; 2–3 s presenter in black tee holding a blue straw, standing in front of a big red/white "TUBE"-style sign; 4–8 s cutaways of a man on rocks by the sea with a long tube, and a rocky canyon landscape; 9–17 s back to presenter gesturing with the straw; 18–20 s towering redwood trunk; 21–29 s an older man in white shirt/tie/braces in a workshop (interview clip); 30+ s glass of red liquid.
- Hook: callback + paradox ("straw max 10.3 m… but trees are 100 m"), delivered as a literal prop (straw) with fast illustrative cutaways before the question lands. 11 cuts total, median shot 7.0 s, motion 1.24.

### 1ZcOusmB4Ls — Sound + Fire = Rubens' Tube
- Audio starts at 6.1 s, first words: "So, Dr. Phil, what's going on here?" followed by "Okay, what we've got here is a metal pipe with a whole lot of holes in it, we're pumping gas through it and we've lit it up, as you can see."
- Visuals: 0–1 s black; 1–3 s a hand ignites a row of gas jets along a metal pipe in a dark room — flames jump up one by one; 4–9 s line of tall flickering flames, hand passing through them; 9–28 s two men in red/plaid shirts seated at a lab bench behind the burning tube, flames rippling across frame with the audio.
- Hook: a pure visual/sound cold open — fire and sound before any explanatory narration; a question-style interview opening ("what's going on here?") then a plain, object-led explanation ("metal pipe with a whole lot of holes… lit it up"). Low motion (0.72); notably high f0 (191 Hz) because the clip is a two-person dialogue with a higher-pitched speaker.

(Also inspected contact sheets for `6wr_Zw1uGY8`, `knwiWm4DpvQ`, `xmYss_hNF4Q`: 6wr opens on a rooftop presenter + contrail/rocket-streak + satellite line-animation over the Sputnik 1957 line; knwi opens on dark presenter, a green Alaska map highlighting Fairbanks, then aurora/moon footage over "Welcome to Alaska. I'm just outside of Fairbanks…"; xmYss opens on a workshop drum apparatus with rapid cuts to spinning/interpolated drum footage labelled "With Optical Flow" over a long "a while back I did an imploding drum experiment…" sentence.)

## Failed ids

- `_xU3IRbCbyQ` (How a Shark Attack Survivor Invented Cage Diving) — failed on initial run and again on one retry:
  `download failed: ... Error opening input files: Server returned 403 Forbidden (access denied) ... ERROR: ffmpeg exited with code 3436169992` (yt-dlp/ffmpeg got a 403 from the YouTube media URL during the segmented download; full trace in `data/errors/ver-_xU3IRbCbyQ.json`).
