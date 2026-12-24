# 05 — Code-driven sound design and the film mix

*Research date: 24 Dec 2026. **[Opinion]** = research agent's judgement; **[Unverified]** = not established by the Filmcraft brief or sources. All tools recommended are local/free or already in use; no paid APIs or generative audio models.*

## Bottom line

Filmcraft's synthetic palette is a strength. The likely ceiling is **dialogue post-production, continuous world/space, organic foley where realism matters, and macro-dynamics**. Fix stems, space and delivery before adding cues.

## Gap table

| Area | Cinema-grade norm | Filmcraft now | Gap / priority |
|---|---|---|---|
| Dialogue/performance | Edited dialogue: room tone, fill, perspective, breaths, performance | VoxCPM2 narration; ducking | No stated dialogue edit, room tone or performance shaping (P1) |
| Foley/hard FX | Performed foley + layered field/hard effects | 38 code cues; 81 micro-bells; servos, steel, plasma | Strong stylized palette; organic detail and performed weight absent (P1) |
| Ambience/space | Continuous beds, room tone, measured early reflections/tails | Wind layers; synthetic convolution | Likely cue-to-cue, one diffuse space (P1) |
| Story/contrast | Motif, POV/off-screen sound, silence, pre-laps, tails | Bells/title ident hint at motif; rest unverified | Make motif and silence deliberate (P1) |
| Dynamics/delivery | 85 dB SPL theatrical reference; per-destination masters | -14 LUFS master, glue compression, tanh | Risk of flattened LRA; one master fits all (P0) |
| Spectrum/bass | 1-3 kHz kept for speech; managed sub/LFE | Ducking | No stated multiband carve, HPF or sub/LFE plan (P0) |
| Format | 5.1/7.1/Atmos theatrical; stereo for web | Stereo | Not a web gap; P3 unless cinema/festival requires it [opinion] |

## 1. What cinema sound has that a cue bed lacks

Cinema sound is a designed world, not music plus hits. Chion calls film vococentric: the voice attracts attention first while music and noise work below awareness. Dialogue is therefore edited as a primary stem (noise and breaths handled, perspective matched, gaps filled with room tone) so cuts disappear. VoxCPM2 gives clean, consistent narration, but not performed breath, hesitation or emotional grain; treating it as dialogue (edit, tune, room) is a real upgrade. For hero films, a human recording session is still the strongest option [opinion].

Foley and ambience supply causality and place. Foley is performed to picture with props and surfaces. *Dune: Part Two*'s team recorded desert wind and sand, performed large sand-foley and layered real material into the worm sounds, alternating calm and blast. A 2026 QMUL study (Garcia & Reiss) found procedural audio held up for lasers, hits, air and rockets but was less convincing for everyday actions; its expert listeners asked for more layering, low end, stronger first impact and reverb. Bells, impacts, servos and plasma suit code; cloth, footfalls and wet/organic close-ups usually do not [opinion from those sources].

Craft is contrast and point of view. Randy Thom argues for hearing through a character's ears, with off-screen sound implying space. Murch calls effects "sound-centaurs" between speech and music, limits simultaneous layers, and treats silence as powerful when handled deliberately. Use calm before impact, tails that outlast the cut, pre-lap J-cuts/L-cuts, POV-driven reverb changes, and layered impacts: transient + low-mid body + sub + tail [craft practice].

Loudness and format are craft too. Cinemas calibrate -20 dBFS to 85 dB SPL per channel (105 dB peak capability; LFE +10 dB). Netflix near-field mixes use 79/82 dB SPL. EBU s4 notes theatrical loudness-to-dialogue ratios can exceed 15 LU; broadcast adaptations should target <=5 LU. Spotify's -14 LUFS / -1 dBTP target (or -2 dBTP if louder) is a delivery level, not permission to flatten dynamics. Stereo is the right online product; 5.1/7.1/Atmos matters when a buyer and calibrated room exist.

## 2. Code-based toolkit (December 2026)

- **Modal synthesis:** parallel damped resonators excited by noise/impulses; best for steel, bells, glass and membranes. Use inharmonic modes, mode-dependent decay, contact-noise attack and velocity-dependent brightness.
- **Waveguides/FDN:** delay-line loops for pipes, strings and late tails; hybrid waveguide/modal models for servos and whines. Offline rendering avoids real-time CPU limits.
- **Granular/spectral:** STFT blur/freeze, phase randomization and grain clouds for plasma, wind, whooshes and evolving tails; granularise recordings only if the ethos permits.
- **Convolution:** measured IRs with pre-delay and separate early/late fields, varied by POV; `pyroomacoustics` (MIT) simulates RIRs if pure-code.
- **Procedural foley:** good for machinery, robots, UI and vehicles; soft human/object actions still need performed or recorded sources.

Toolchain: NumPy/SciPy + SoundFile; librosa 1.1.0; pyloudnorm 0.2.0 (MIT) for BS.1770/LRA; pedalboard 0.9.26 (GPL-3.0) for offline VST3 hosting, convolution, filters, compression and limiting; Dragonfly Reverb (GPL-3.0); Faust 2.95.5 `physmodels.lib`; pyo (LGPL-3.0); sfizz 1.2.3 (BSD-2, `sfizz_render`) for SFZ instruments. Check plugin licences before bundling.

## 3. Sources, licences and the code-only ethos

- **Scott Buckley:** CC BY 4.0; free with credit, licence link and indication of changes; no-credit use needs a paid licence.
- **OpenAIR:** measured stereo/B-format/5.1 IRs for commercial games/audio; licences are per item (most are CC; some may reserve rights; many are CC BY 4.0). Check each space.
- **Freesound:** per sound CC0, CC BY 4.0 or CC BY-NC 4.0; BY needs attribution, NC is non-commercial. API key required; API is free only non-commercially, commercial API use needs a UPF agreement. Manual CC0/BY downloads are separate from API terms.
- **BBC Sound Effects:** RemArc permits personal/education/research use only; commercial use needs paid permission.
- **Wikimedia Commons:** free licences, verified per file; commercial use generally allowed, but CC BY-SA imposes share-alike and other rights may apply.
- **Internet Archive:** mixed rights; verify item level.
- **User-recorded foley/IRs:** owned outright (get performer releases); best licence position. Breaks strict "all sound generated by code", but Filmcraft already uses external CC BY music; code-first hybrid is the honest description [opinion].

## 4. Priorities, realistic ceiling and QA

1. **P0 - stems/delivery.** Mix D/M/E stems with fader rides; keep master processing minimal; move tanh/compression to individual buses or a parallel blend. Render a dynamic master, then normalise per destination: online -14 LUFS integrated, <=-1 dBTP; Netflix -27 LKFS dialogue-gated +/-2 LU, <=-2 dBTP, best-practice LRA 4-18 LU and dialogue LRA <=10 LU; EBU broadcast -23 LUFS, -1 dBTP, LDR <=5 LU.
2. **P0 - speech/bass.** HPF dialogue ~80-100 Hz; keep speech's 300 Hz-3.4 kHz band clear (1-3 kHz intelligibility, 3-6 kHz presence). Duck music/FX only 2-4 dB in 1-4 kHz during speech, with 300-600 ms release, plus a gentle 2-4 dB music dip near 2-4 kHz. Mono-sum bass below ~100-120 Hz, keep sub out of dialogue, reserve deep sub for a few moments, test on small speakers [specific values: opinion/practice].
3. **P1 - space/world.** Add 2-3 signature rooms (OpenAIR or self-recorded IRs), separate early/late reverb, and ambience/room tone under every scene. A short foley pass for hero props buys more than another synth preset.
4. **P1 - dramaturgy.** Build a motif bible for bells/steel/plasma/servo and vary it by scene/POV; favour noise/inharmonic textures over extra tonal risers; leave one quiet or silent passage per film; plan pre-laps, post-hit tails and off-screen cues; cap simultaneous layers.
5. **P2/P3 - surround.** Add 5.1 only on demand; follow BS.775 LFE conventions (+10 dB playback, 20-120 Hz); mute LFE in Lo/Ro and check fold-down. Atmos needs a calibrated 7.1.4 room and a buyer; otherwise skip.

**Ceiling.** Code-only stereo can reach polished sci-fi/motion-graphics/explainer sound, distinctive, clean and loudness-correct, but stays thin in organic intimacy and environmental specificity. Self-recorded foley + real rooms + the P0 fixes can reach a credible indie-festival short. Tentpole cinema realism needs location teams, foley stages, dub stages and surround deliverables [opinion].

**QA.** Decode the final MP4 to 48 kHz float; measure integrated LUFS, LRA, maximum momentary/short-term and true peak with ffmpeg `ebur128=peak=true` or a BS.1770 meter; repeat after AAC/Opus transcode. Check dialogue-gated loudness from the dialogue stem. Test mono fold-down, phone/laptop/headphones, low volume and a screen-off story-comprehension pass; run a small blind A/B or MUSHRA panel on changed cues. Keep a licence ledger and verify mono sub-bass and untruncated tails.

## Sources

1. Netflix, *Sound Mix Specifications & Best Practices v1.6* (OC-1-6, 29 Oct 2024; checked 24 Dec 2026). https://partnerhelp.netflixstudios.com/hc/en-us/articles/360001794307-Netflix-Sound-Mix-Specifications-Best-Practices-v1-6
2. SMPTE, *RP 200:2026, Relative and Absolute Sound Pressure Levels for Motion-Picture Multichannel Sound Systems* (published 25 Nov 2026). https://smpte.io/doc/rp200/20261125-pub/
3. Dolby Laboratories, *Dolby Atmos Specifications*, Issue 4 (Apr 2024). https://professional.dolby.com/siteassets/cinema-products---documents/dolby-atmos-specifications-2024.pdf
4. ITU, *Recommendation ITU-R BS.775-3* (Aug 2012). https://www.itu.int/dms_pubrec/itu-r/rec/bs/R-REC-BS.775-3-201208-S!!PDF-E.pdf
5. EBU, *R 128 s4: Loudness Normalisation of Cinematic Content* (Nov 2023). https://tech.ebu.ch/docs/r/r128s4.pdf
6. Spotify, *Loudness normalization on Spotify* (2026; checked 24 Dec 2026). https://support.spotify.com/us/artists/article/loudness-normalization/
7. AES, *TD1009.0.0.1: Improving Dialogue Intelligibility in Media* (25 Nov 2025). https://aes.org/wp-content/uploads/2025/12/5297fea6-25ba-4865-92f6-dc1d0ba52ce4.pdf
8. Blackmagic Design, *The Fairlight Audio Guide to DaVinci Resolve 20* (10 Sep 2025). https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Fairlight-Audio-Post.pdf
9. Randy Thom, *Designing a Movie for Sound* (1999). http://www.filmsound.org/articles/designing_for_sound.htm
10. Walter Murch, *Dense Clarity - Clear Density* (Transom, 1 Apr 2005). https://transom.org/2005/walter-murch/
11. Michel Chion, *Audio-Vision: Sound on Screen*, 2nd ed. (Columbia University Press, 2 Apr 2019). https://cup.columbia.edu/book/audio-vision-sound-on-screen/9780231185882/
12. Korey Pereira, *Dialogue Editing for Motion Pictures and Television: A Guide to the Invisible Art*, 3rd ed. (Routledge, 18 Jun 2026). https://www.routledge.com/Dialogue-Editing-for-Motion-Pictures-and-Television-A-Guide-to-the-Invisible-Art/Pereira/p/book/9781032963365
13. Vanessa Theme Ament, *The Foley Grail: The Art of Performing Sound for Film, Games, and Animation*, 3rd ed. (Routledge, 26 Nov 2021). https://www.routledge.com/The-Foley-Grail-The-Art-of-Performing-Sound-for-Film-Games-and-Animation/ThemeAment/p/book/9780367442248
14. Beatrice Verhoeven, "How the 'Dune: Part Two' Sound Team Created the Sonics of Sand Worms...," *The Hollywood Reporter* (11 Feb 2025). https://www.hollywoodreporter.com/movies/movie-features/dune-2-sound-team-sand-worms-1236133046/
15. Nelly Garcia and Joshua Reiss, "Sound effects in media: A comparative analysis of recorded and synthetic samples in live-action and animation," arXiv:2605.31082 (29 May 2026). https://arxiv.org/html/2605.31082
16. Julius O. Smith III, *Physical Audio Signal Processing* (CCRMA; online edition, copyright 2026). https://ccrma.stanford.edu/~jos/pasp/
17. Curtis Roads, *The Computer Music Tutorial*, 2nd ed. (MIT Press, 6 Jun 2023). https://mitpress.mit.edu/9780262044912/the-computer-music-tutorial
18. OpenAIR, University of York project page (checked 24 Dec 2026). https://www.york.ac.uk/physics-engineering-technology/research/communication-technologies/projects/open-acoustic-impulse-response-library/ ; OpenAIR "About" via Wayback Machine (snapshot 2 Jul 2018) http://web.archive.org/web/20180702051500/http://www.openairlib.net/about
19. Freesound, *Frequently Asked Questions* (2026; checked 24 Dec 2026). https://freesound.org/help/faq/
20. Freesound, *Terms of Use - API* (checked 24 Dec 2026). https://freesound.org/docs/api/terms_of_use.html
21. BBC, *RemArc Content Licence Terms of Use* (27 Sep 2016) https://raw.githubusercontent.com/bbcarchdev/Remarc/master/doc/2016.09.27_RemArc_Content%20licence_Terms%20of%20Use_final.pdf ; BBC Sound Effects (checked 24 Dec 2026) https://sound-effects.bbcrewind.co.uk/
22. Wikimedia Commons, *Commons:Reusing content outside Wikimedia* (last edited 2 Nov 2026). https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia
23. Internet Archive, *Rights* (checked 24 Dec 2026). https://help.archive.org/help/rights/
24. Scott Buckley, *Licensing* (checked 24 Dec 2026). https://www.scottbuckley.com.au/library/licensing/
25. Tool releases (checked 24 Dec 2026): pedalboard 0.9.26, 7 Oct 2026 https://pypi.org/project/pedalboard/ ; pyloudnorm 0.2.0, 4 Jan 2026 https://pypi.org/project/pyloudnorm/ ; librosa 1.1.0, 14 Dec 2026 https://github.com/librosa/librosa/releases/tag/1.1.0 ; Faust 2.95.5, 28 Nov 2026 https://github.com/grame-cncm/faust/releases/tag/2.95.5 and https://faustlibraries.grame.fr/libs/physmodels ; sfizz 1.2.3, 14 Jan 2024 https://github.com/sfztools/sfizz/releases/tag/1.2.3 ; Dragonfly Reverb 3.2.10, 23 Apr 2023 https://github.com/michaelwillis/dragonfly-reverb/releases/tag/3.2.10 ; pyo (LGPL-3.0) https://github.com/belangeo/pyo ; pyroomacoustics (MIT) https://github.com/LCAV/pyroomacoustics
26. StudioBinder, *What Is a Sound Bridge in Film* (6 Aug 2023) https://www.studiobinder.com/blog/what-is-a-sound-bridge-definition/ ; *What Is Pre-Lap in a Screenplay* (5 May 2025) https://www.studiobinder.com/blog/what-is-pre-lap-in-screenplay/
27. FFmpeg, *ebur128 filter documentation* (checked 24 Dec 2026). https://ffmpeg.org/ffmpeg-filters.html#ebur128
