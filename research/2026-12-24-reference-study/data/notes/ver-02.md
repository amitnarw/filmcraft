# ver-02 extraction notes

Extractor: `scripts/extract.py --platform ver --ids-file data\batches\ver-02.txt --model small.en` (first 150 s of each long video; 640x360 landscape downloads, 23.98–29.97 fps).
All 10 ids in `data\batches\ver-02.txt` now have both `data\ver\<id>.json` and `contact\<id>.jpg`. Several passes were needed: `qevIIQHrJZg` first failed with a yt-dlp/ffmpeg HTTP 403 download error and succeeded on retry; `KfODG5REyss` failed once in the automatic retry pass and succeeded when rerun directly. The direct rerun of `KfODG5REyss` lost its `.info.json` metadata, so `title`/`channel`/`views` are null in its JSON (title below taken from the batch file).

| id | title | views | duration_s (clip) | words | words_per_s | f0_median_hz | n_cuts | median_shot_s | motion_mean_px |
|---|---|---|---|---|---|---|---|---|---|
| ZMByI4s-D-Y | World's Roundest Object! | 38510453 | 150.001 | 362 | 2.44 | 165.7 | 16 | 4.75 | 1.377 |
| qevIIQHrJZg | This Unstoppable Robot Could Save Your Life | 35874144 | 150.001 | 430 | 2.87 | 139.3 | 28 | 4.0 | 2.447 |
| A_5xGnBny0k | Stealth is so much weirder than I thought... | 10585700 | 150.001 | 410 | 2.73 | 124.1 | 27 | 2.75 | 1.491 |
| WbM7GP7QoEM | Are Rogue Waves Real? | 16030037 | 150.001 | 419 | 2.8 | 154.6 | 21 | 5.5 | 1.263 |
| uXuQF_PPg5U | Randomness is a lie. Let me explain | 6394783 | 150.001 | 397 | 2.65 | 133.0 | 21 | 3.0 | 1.209 |
| KfODG5REyss | I finally saw quantum physics with my own eyes... (It's spookier than I expected) | n/a | 150.001 | 331 | 2.24 | 126.3 | 23 | 2.75 | 1.123 |
| eyZEqSPeMwg | Relativity is so much weirder than we thought... | 9046245 | 150.001 | 446 | 2.97 | 94.6 | 24 | 4.25 | 1.287 |
| NiCgcUTL9_Q | Fiber Optics are so much cooler than I thought | 18265892 | 150.001 | 383 | 2.57 | 147.6 | 25 | 2.88 | 1.829 |
| ONAuUyml0yI | We're trying something new... | 1504046 | 150.001 | 366 | 2.5 | 141.8 | 15 | 5.88 | 1.714 |
| JsBZOcqZerk | The Insane Real Engineering of the Nazi Enigma Machine | 23090799 | 150.001 | 400 | 2.83 | 125.6 | 28 | 2.75 | 1.792 |

## Opening 15 s breakdowns (from contact sheets + transcripts)

**ZMByI4s-D-Y — World's Roundest Object!** (old Veritasium upload, clip 0–150 s of 703 s)
- 0–2 s: black title card with small white credit text, then cut at 1.75 s to a cluttered metrology lab.
- First sentence: "Can I hold it?" / "And you can promise to be really, really careful." — an on-camera scientist in a white coat (older, glasses) and a younger man in a blue lab coat, medium two-shot.
- At 2–59 s there is no hard cut: one long handheld two-shot in a green-grey lab with equipment, the older man holding a shiny silicon sphere on a pedestal in the foreground; small white lower-third credit ("...March 2012" / "Additional filming by...") appears around 4 s.
- Hook is human drama around a precious object — negotiation ("I promise, I will be so incredibly careful"), then at ~13–15 s "So, it's slippery? Be careful" as a gloved hand reaches for the sphere.
- Lighting is flat warm fluorescent lab light; no burned-in captions, just broadcast-style lower-third credits.

**qevIIQHrJZg — This Unstoppable Robot Could Save Your Life**
- 0–2 s: black, then close-up of a yellow/black ribbed robot "vine" in a wooden box; 2 s cut to red machine parts / a mechanism in a lab, 4–5 s a white flat ribbon-like robot extending, 5–8 s an extreme close-up of a yellow robotic tendril next to a grub/insect.
- First sentence: "This is a robot that can grow to hundreds of times its size, and it can't be stopped by adhesives or spikes."
- 8–10 s: a black bristled track / blue conveyor; 10–16 s: outdoor shots of a black ribbed vine climbing a tree trunk and a wooden ramp, intercut with a lab shot of a white/grey robot arm; 16–18 s: a man in a blue shirt in an orange-lit workshop.
- On-screen demonstration: from 20 s the video cuts to a "Morning Brew" sponsor bumper ("MORNING BREW" logo, yellow/black studio set, 20–23 s) — a hard mid-intro ad read.
- Hook: big claim + rapid montage of physical demos (climbing, growing, resisting spikes) in the first 8 s, then the "save your life" promise, with fast cutting (cuts at 2.0, 4.25, 5.5, 7.5, 9.5 s).

**A_5xGnBny0k — Stealth is so much weirder than I thought...**
- 0–1 s: flat bright cartoon/illustrated frames (blue sky, red/orange desert, green field) as an animated cold open; 1–5 s: dark navy/orange stylised illustration of an airfield with jets and a figure; 5–8 s: a stylised purple figure pressing a green radar cursor and holding a phone.
- First sentence (whisper, run-on): "Surface-to-air missiles pointed at the mountain a group of us Marines sat inside a windowless van staring at an empty radar screen..."
- 8–10 s: fast stock-style montage — aerial view of a warehouse/office full of people, then two fighter jets in blue sky; 11–12 s: a blue "LOCKHEED" sign with a cartoon skunk logo; 12–15 s: back to the stylised purple figure with radar-screen overlay.
- Hook is a narrative re-enactment ("Marines... empty radar screen") built from a low-poly painterly animation style mixed with real footage; no captions visible in tiles. Dark, teal/orange grade (brightness 84.7, saturation 108.2, warmcool -0.375).

**uXuQF_PPg5U — Randomness is a lie. Let me explain**
- 0–1 s: a man in a dark suit behind a green-top table asks a question directly to camera in a red-curtain room (classic stage-magician framing).
- First sentence: "At the Lumiere Place Casino in St. Louis, a man holds his phone up to a slot machine and he records the spins on the screen."
- 2–5 s: cut to a row of glowing slot machines in a dark, golden casino; 5–7 s: close-up of a phone screen recording the slot reels (blurred on-screen UI, timecode-like overlay); 8–11 s: a warm orange-lit player looking at the machine; 11–15 s: a man in a puffer jacket at the slot machine, bright yellow/red screen filling the frame.
- No hard cuts until 46.75 s (one long casino sequence), camera drifts/zooms around the machines.
- Hook: cold open question from the presenter, then an ambiguous "casino win" story told in voice-over over dark, saturated golden/red imagery; burned-in captions not obvious, but small white subtitle-like text appears at ~4 s in some frames.

**NiCgcUTL9_Q — Fiber Optics are so much cooler than I thought**
- 0–2 s: warm, dark, cinematic period room — an old window with yellow panes, a silhouette, then a close-up of hands pulling a bowstring/crossbow mechanism.
- First sentence: "In 1887, a young physics teacher attached a thin glass rod to the end of an era and loaded it into his homemade crossbow." (transcription: "arrow")
- 6–12 s: a red-hot glowing glass rod/arrow fired across a dark workshop, trailing a bright orange streak; 12–18 s: a smith/teacher in a blue apron working at a bench, then a modern lab/warehouse exterior with string lights at 40–43 s.
- No burned-in captions; on-screen text only in later archival stills and a lightbulb-idea graphic at 66 s.
- Hook: historical re-enactment in amber low-key lighting (brightness 68.9), a single elegant stunt (glowing glass rod shot from a crossbow) with almost no dialogue interruption — 2.25 s first cut, next cut at 18 s.

**JsBZOcqZerk — The Insane Real Engineering of the Nazi Enigma Machine**
- 0–2 s: shallow-focus close-up of hands on a typewriter-like Enigma keyboard ("ENIGMA" engraved on keys), 2–4 s: black-and-white archival footage of men carrying a machine, 4–7 s: sepia close-up of a wooden machine box.
- First sentence: "This is the Enigma, the encryption machine used by the Nazis in World War II."
- 7–11 s: colour re-enactment in a bright workshop — two men in 1940s coats (one in a white lab coat and hat, one younger with suspenders) standing by the machine, with small white lower-third name captions ("Franz...", "Rudi...") and machine close-ups at 14–17 s.
- 19–23 s: the presenter in a white hat/coat holds a sheet of paper beside the Enigma; on-screen white burning-paper text "WHO..." / "WAS..." at 21 s and a typed message "ATTACK AT DAWN" appears on paper from ~44 s.
- Hook: a physical prop ("This is the Enigma") + archival B&W + a re-enactment dialogue about whether Hitler used it; muted desaturated brown/green palette (saturation 50.3, brightness 82.7), documentary-style handheld framing.

## Failed ids

None remaining. Transient failures during the first passes (all later resolved on retry):
- `qevIIQHrJZg`: `download failed: ... Error opening input files: Server returned 403 Forbidden (access denied) ... ERROR: ffmpeg exited with code 3436169992` (record remains in `data\errors\ver-qevIIQHrJZg.json`, but JSON + contact now exist).
- `KfODG5REyss`: failed once in the automatic retry pass (`download failed: ... ref P L0 ... [libx264] ...`, existing error record in `data\errors\ver-KfODG5REyss.json`); direct rerun succeeded, with metadata `.info.json` unavailable.
