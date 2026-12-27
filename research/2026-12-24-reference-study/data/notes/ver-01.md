# ver-01 extraction notes

Batch: `data/batches/ver-01.txt` (10 Veritasium videos). Extractor: `scripts/extract.py --platform ver --model small.en`, 150 s clip cap, 640 px wide analysis copy, 1 fps contact sheet (first 90 tiles). All 10 ids extracted on retry; 10/10 JSON and contact sheets present.

## Metrics table

| id | title | views | duration_s (clip) | words | words_per_s | f0_median_hz | n_cuts | median_shot_s | motion_mean_px |
|---|---|---|---|---|---|---|---|---|---|
| uxPdPpi5W4o | Why Are 96,000,000 Black Balls on This Reservoir? | 113550948 | 150.0 | 335 | 2.31 | 117.8 | 20 | 6.38 | 2.592 |
| 4Wrc4fHSCpw | These are the asteroids to worry about | 81130527 | 150.0 | 335 | 2.44 | 132.3 | 17 | 4.25 | 0.754 |
| AeJ9q45PfD0 | World's Lightest Solid! | 63711809 | 150.0 | 406 | 2.71 | 140.9 | 23 | 4.25 | 1.727 |
| AF8d72mA41M | Why It Was Almost Impossible to Make the Blue LED | 58076746 | 150.0 | 361 | 2.44 | 118.5 | 20 | 3.00 | 0.861 |
| pir_muTzYM8 | Inside The Navy's Indoor Ocean | 47029267 | 150.0 | 422 | 2.81 | 139.3 | 15 | 6.38 | 1.852 |
| 094y1Z2wpJg | The Simplest Math Problem No One Can Solve - Collatz Conjecture | 46954149 | 150.0 | 379 | 2.54 | 126.3 | 6 | 11.25 | 0.673 |
| IV3dnLzthDA | The Man Who Accidentally Killed The Most People In History | 43712978 | 150.0 | 340 | 2.27 | 132.3 | 24 | 3.50 | 0.913 |
| GcdB5bFwio4 | I Waterproofed Myself With Aerogel! | 40653171 | 150.0 | 445 | 2.97 | 124.8 | 12 | 7.12 | 2.540 |
| 6akmv1bsz1M | White holes and wormholes are probably real. Here's why. | 39054621 | 150.0 | 404 | 2.70 | 127.8 | 15 | 4.00 | 0.615 |
| OxGsU8oIWjY | How An Infinite Hotel Ran Out Of Room | 38665972 | 150.0 | 456 | 3.09 | 136.9 | 18 | 6.75 | 1.985 |

(Clip duration for every file is 150.001 s in the audio record; the JSON also carries `duration_full_s`, upload date, like count.)

## Opening 15 s breakdowns

### uxPdPpi5W4o — Why Are 96,000,000 Black Balls on This Reservoir?
- 0–6 s: no voice, no text; a black dump truck at a concrete reservoir channel disgorges a stream of black plastic balls, natural/ambient sound only; bright overcast daylight, locked wide shot. No detected cut in the first 24 s.
- 4.0 s: "These are shade balls." Then 6.8 s "They're being dumped into this water reservoir in Los Angeles." over a macro close-up of the balls flooding out of a white pipe (approx. 7–20 s).
- 11.1 s: claim-reversal hook — "And contrary to what you may have heard, their main purpose is not to reduce evaporation." 17.7 s: "So what are they really for?"
- Hook = striking physical spectacle first, label second, then an explicit myth correction and open question. No on-screen text in the first 15 s.

### 4Wrc4fHSCpw — These are the asteroids to worry about
- 0–2 s: CG/stock-style view of Earth's limb from orbit with an impact flash on the night side; cut at 2.25 s to telescope/observatory silhouette against blue sky, then a rising smoke column (approx. 4–6 s).
- 6–12 s: warm-lit house doorway at night, then a gift-style parcel on a wooden floor (sponsor vignette); cuts at 5.5, 7.25, 11.25 s. 7.98 s: "This video was sponsored by KiwiCo, more about them at the end of the show."
- 12–15 s: cut (11.25 s) to a blue-hour city street with glowing dashed asteroid trails across the sky; dataset-style burned-in yellow/white frame text in corner. 15.24 s: "On February 15, 2013, over Chelyabinsk, Russia, an asteroid heavier than the Eiffel Tower…"
- Hook = moody cinematic disaster imagery with almost no speech for the first 8 s; sponsor read tucked into a visual gag before the real cold open. Mostly (near-)static locked frames, very low motion (0.754 px mean), letterboxed/cinematic framing, dusk blue vs warm sodium light.

### AeJ9q45PfD0 — World's Lightest Solid!
- 0–5 s: bright macro close-up of hands holding a translucent blue aerogel block against a sunlit window. 0.0 s: "This is aerogel, the world's lightest, that is least dense solid." First cut at 7.75 s.
- 5–8 s: cut to presenter (Derek, blue shirt) at a kitchen/workshop bench, holding the aerogel at eye level, talking to camera mid-shot; 8–10 s insert of an electronic balance/display and the blue block on a white bench; 10–12 s another hand-held macro insert.
- 12.5 s cut: presenter again, 14 s macro of aerogel in fingers. Copy: "This piece has a mass of just 1.22 grams." (6.0 s) "That is only a few times the mass of the same volume of air," (11.5 s).
- 16–19 s: as he says "…it is 99.8% air" bold black display text builds on screen over his face: "9" → "99.8" → "99.8% AIR" (punched-in kinetic caption, roughly 16–19 s).
- Hook = weird material shown immediately in hand, quantified with a counter-intuitive number, then a large kinetic super popping in. Bright, high-key daylight, shallow depth of field, handheld macro intercut with direct-address mid-shot.

### AF8d72mA41M — Why It Was Almost Impossible to Make the Blue LED
- 0–2 s: presenter (Derek, dark shirt) seated in a dim room under a warm desk lamp, talking straight to camera. 0.0 s: "LEDs don't get their color from their plastic covers."
- 2.0 s cut: near-black macro shot of fingers holding a red-glowing clear LED. 3.5 s cut back to presenter, 4.25 s cut to dark bench with a clear LED glowing red. 3.54 s: "And you can see that because here is a transparent LED that also glows the same red color."
- 9.2 s: "The color of the light comes from the electronics themselves." over macro shots of clear LEDs (red, then green/red pair) in darkness; 12.5 s cut to presenter: "The casing just helps us tell different LEDs apart." (12.5 s), rapid cuts (five by 15.5 s).
- 15.5 s: cut to archival look — framed portrait of a man with caption "Nick Holonyak Jr. 1962" in a red-lit room; 15.84 s: "In 1962, General Electric Engineer Nick Holonyak created the first visible LED." Later tiles continue with red LED behind the portrait, then a green/red LED pair.
- Hook = low-key, almost black studio with saturated red LED glow; a false-assumption statement immediately disproved on camera in the first 4 s; fast cutting (median shot 3.0 s).

### pir_muTzYM8 — Inside The Navy's Indoor Ocean
- 0–4 s: handheld selfie-style mid-shot of presenter in dark shirt standing beside churning teal water in a huge dark basin, spotlights and railing behind; 0.0 s: "I'm here at the Navy's Indoor Ocean at Carderock."
- 4.4 s: "This is the biggest wave pool in the world," over wide shot of the wave basin with white water (cut 6.5 s). 6.5 s cut to high-angle view of green-lit water; 8.5 s cut back to presenter gesturing; 10.5 s cut to wide of basin with orange free-surface effect and yellow railings; 6.52–14.8 s explains they make different waves to test scale ships.
- 13–16 s: presenter again, close splash insert; 16.1 s: "I came in and I'd seen some pictures, but I just walked in here, and it's just, it's insane." (16.1–21.3 s) over wide bridge/truss view and fisheye basin shots (cuts 20.5, 24.5 s).
- Hook = place-first awe: presenter on location in a cavernous, high-saturation teal/yellow industrial space, handheld movement and real water motion (motion mean 1.85 px), talking fast with genuine surprise; regular cuts every ~2 s in the first 12 s, no on-screen text early.

### OxGsU8oIWjY — How An Infinite Hotel Ran Out Of Room
- 0–1 s: black / fade in; 1–4 s: stylized animated night-time city street with signs and lit windows (neon "HILBERT HOTEL" sign glimpsed). 4–9 s: animated lobby interior, bellhop figure in blue uniform behind a desk, warm lamp light; 8–13 s: exterior roofline of a long terrace with identical numbered doors ("3", "4", "5"…) and bell-shaped lamps receding to the horizon.
- 14 s cut: neon "HILBERT HOTEL — VACANCY" sign; then lobby with reception desk and bellhop; 19–25 s warm-lit infinite corridor of doors with the camera pushing down it, transitioning to black, then a wide symmetrical row of doors with lamps and a small red/coloured figure walking along.
- Narration starts at 2.18 s: "Imagine there's a hotel with infinite rooms." (2.18–5.2 s) "They're numbered 1, 2, 3, 4, and so on forever." (6.48–9.92 s) 11.96 s: "This is the Hilbert Hotel, and you are the manager." 16.12 s: "Now, it might seem like you could accommodate anyone who ever shows up, but there is a limit." Cuts at 5.25, 7.25, 14.0, 19.5 s.
- Hook = no presenter; a fully animated metaphor built in the first seconds with warm amber interiors against blue night, diegetic on-screen text (door numbers, neon sign) carrying the premise; narration begins ~2 s in, after the first establishing image.

## Failures

- First pass (`--ids-file`): 2 ids failed download with a yt-dlp error whose message was a truncated URL/parameter fragment, not a readable reason:
  - `094y1Z2wpJg`: `download failed: 1565116%2C52227522%2C52338435&c=VISIONOS&txp=5537434&sparams=expire%2Cei%2Cip%2Cid%2Citag%2Csource%2Crequiressl%2Cxpc%2Cpcm2%2Cbui%2Cspc%2Cvprv%2Csvpuc%2Cmime%2Crqh%2Cgir%2Cclen%2Cdur`
  - `6akmv1bsz1M`: `download failed: p=51565116%2C52227522&c=VISIONOS&txp=5532234&sparams=expire%2Cei%2Cip%2Cid%2Citag%2Csource%2Crequiressl%2Cxpc%2Cpcm2%2Cbui%2Cspc%2Cvprv%2Csvpuc%2Cmime%2Crqh%2Cgir%2Cclen%2Cdur%2Clmt&s`
- Retry (`--ids 094y1Z2wpJg,6akmv1bsz1M`): both succeeded. Final failed ids: none.
