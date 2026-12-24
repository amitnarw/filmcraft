# 04 — Code-driven film music (score)

*Research date: 24 Dec 2026. All URLs accessed that day unless noted.*

## Bottom line

A human-directed, code-executed pipeline can now deliver 60-180 s bespoke cues that sound like professional short-film music in **hybrid, electronic, ambient, tension and minimal-orchestral** lanes. It will not reliably match a top orchestral film score, or a well-edited Scott Buckley track, in full orchestral, choral or exposed lyrical writing. The bottlenecks are **composition taste and performed expression**, not scheduling, synthesis or mixing.

## 1. What "movie-level" scoring means

Film scoring is dramatic engineering:
- **Spotting** decides where cues start and stop, their emotion, intensity and perspective, and where music must be absent. Bertelmann and Zalupe describe cutting music for long stretches to restore tension.
- **Themes develop across the film:** Goransson's *Oppenheimer* theme moves from solo violin to strings, horns and synths; Gregson-Williams builds Lucius's *Gladiator II* theme from the older Maximus motif.
- **Hit points** force tempo and meter to follow picture, not a fixed grid; scores need a build-release arc and a payoff on the final image. "Wallpaper" music flattens a film.
- **Mixers need aligned group stems**, not just stereo, so music can be rebalanced under dialogue. Streaming delivery is dialogue-anchored: Netflix v1.6 targets **-27 LKFS dialogue-gated (+/-2 LU), -2 dBTP, program LRA 4-18 LU, dialogue LRA <=10 LU**; EBU R128 s4 caps Loudness-to-Dialogue ratio at **5 LU**. In the CDXDB23 cinematic dataset, music averaged -33.6 LUFS, about 5 LU below dialogue.
- **Hybrid scoring** blends processed acoustic sound with electronics. Music changes interpretation: dissonance shifted character judgements in a 2024 PNAS study, and acoustic features carry scene-level meaning.

| Craft requirement | What code does well / what stays human |
|---|---|
| Spotting, silence, cue architecture | Scheduling is easy; deciding is human |
| Leitmotifs and transformation | Rule-based variation is strong; memorable ideas are authored |
| Tempo/meter mapped to hit points | Strong: tempo maps, metric accents, pickups |
| Dynamic arc / final-image payoff | Measurable and automatable; shaping is human |
| Hybrid textures and sound design | Strong for synth/FX; samples for acoustic |
| Stems and dialogue-first mix | Strong: deterministic stems, ducking, metering |

## 2. The code-driven stack in Dec 2026

### 2.1 Composition, hosting and rendering

| Tool | Role on Windows | Cost / licence | Caveat |
|---|---|---|---|
| `music21` 10.5.2, `pretty_midi`, `mido` | Themes, harmony, MIDI I/O, time mapping | BSD-3-Clause / MIT; free | No audio rendering; build a cue schema |
| Spotify Pedalboard 0.9.26 | VST3 effect/instrument host, MIDI, `raw_state` | GPLv3; free | Single plugins, not a multi-timbral DAW; test each VST3 |
| REAPER + ReaScript | Host Kontakt/SINE multis; scripted build and stem render | $60 discounted / $225 commercial after eval | Best orchestral host; not zero-cost |
| sfizz + `sfizz_render` | SFZ playback; CLI MIDI→WAV | BSD-2-Clause; free | SFZv1, partial v2; verify each library |
| FluidSynth | SF2/SF3 CLI MIDI→WAV | LGPL-2.1; free | GM soundfonts only; not orchestral realism |
| Plogue sforzando | SFZ 2.0/ARIA player, VST3/CLAP/standalone | Freeware; free | One instrument slot; GUI-oriented |

Pedalboard supports VST3 instruments and MIDI since 0.7.4 and exposes `raw_state`/`preset_data` since 0.9.6, so a one-time GUI setup can be saved and reused. Some plugins need the editor opened before state loads, and multi-timbral Kontakt/SINE libraries are awkward without a host template; test exact versions.

### 2.2 Free sample libraries

| Library | What you get | Licence / commercial terms | Verdict |
|---|---|---|---|
| Spitfire SSO Discover | 5.68 GB; 44 instruments, 74 techniques; up to 4 dynamic layers, 3 legatos, 1 mic; Kontakt Player 7.5.2+ | Free; commercial recordings allowed | Best free orchestral realism; needs Kontakt host |
| Spitfire BBC SO Discover | 0.36 GB; 34 instruments; 1 dynamic layer, no legato; dedicated plugin | Free; commercial allowed | Lightweight sketching; limited expression |
| ProjectSAM The Free Orchestra | 1.8 GB; 16 instruments/10 multis; Kontakt Player 6.6+ | Free; commercial allowed; no redistribution | Strong cinematic colours, choir, hits, risers |
| VSCO 2 CE + VCSL | ~3 GB (3,000+ samples) + ~5 GB (4,000+); SFZ/WAV | CC0 1.0; unrestricted | Most code-friendly palette |
| SSO 4.0 + Virtual Playing Orchestra | 1.39 GB; SFZ; VPO adds performance scripts | CC Sampling Plus 1.0 / mixed; music use unrestricted, redistribution restricted | Legacy fallback; uneven but usable |
| MuseScore General / FluidR3 | 206 MB / 148 MB GM SoundFonts | MIT | Sketch only |
| Salamander Grand Piano V3 | 394 MB-1.18 GB; 16 velocity layers; SFZ | CC BY 3.0; attribution | Strong exposed piano |
| SINEfactory; Pianobook/Decent Sampler | Free SINE instruments; 1,700+ community packs | Free for music, no redistribution; Pianobook uploader copyright not guaranteed | Colours/textures, not core orchestra |

Avoid LABS as a foundation: Spitfire sunsetted it on 31 Oct 2026 and moved packs to Splice INSTRUMENT. "Free" covers music use, never redistribution of raw samples.

### 2.3 Pure synthesis

Pure synthesis is the genuinely code-native part. Additive/subtractive/FM, modal synthesis, Karplus-Strong/waveguide models and granular synthesis are well documented. It excels at **drones, pads, pulses, ostinatos, sub-bass, braams, risers, impacts, percussion, granular beds and hybrid textures**, exactly what hybrid scores layer over orchestra. It is weakest on **realistic bowed strings, brass, choir, piano, expressive legato and section realism**: additive/FM imitation of real instruments is "notoriously difficult"; physical models handle plucked/struck/percussion convincingly but still miss subtle features, and modelled sections lack recorded-room coherence. This ranking is engineering/aesthetic judgement, not a measured law; *Celeste* and *FEZ* show how strong synth-led scores can be.

### 2.4 Local open-weight music generators (out of scope)

| Model | Licence | Hardware reality | Fit |
|---|---|---|---|
| ACE-Step 1.5 | MIT | 2B turbo runs in <=6 GB tier via INT8 + CPU offload, LM disabled; XL needs >=12 GB; a 6 GB RTX 3060 Laptop decode stall was reported | Generative, prompt/BPM control, no spotting; off-stance |
| Stable Audio 3 Small-Music / Medium | Code MIT; weights Stability AI Community License (free commercial <$1M revenue with registration; enterprise above) | Small 433M CPU, 120 s; Medium 1.4B CUDA, 380 s, 6.52 GB peak VRAM | Generative; Small trades quality; Medium exceeds 6 GB peak |
| YuE2 3B | Code Apache 2.0; weights CC BY-NC 4.0 + creator permission; companies need licence | 24 GB NVIDIA BF16, Linux, 24 GB host RAM | Full songs/vocals; unsuitable |
| MusicGen/MAGNeT, TangoFlux, DiffRhythm 2 | CC BY-NC weights (MusicGen/MAGNeT); research-only (TangoFlux); Apache + NC style encoder (DiffRhythm) | Short clips or GPU-heavy; licence tangle | Not commercial; not film scoring |

All are generative AI, conflicting with Filmcraft's code-only/human-made stance. Quality claims are largely vendor claims; none offers beat-accurate spotting, stem control or leitmotif logic. Treat as out of scope.

## 3. Evidence: how close can code get?

- No independent benchmark shows fully automatic, code-only composition matching a top film score. Research film-score generators remain limited: a 2019 ACM study found basic-synth soundtracks synced well but did not improve enjoyment, possibly due to synthesis quality; DeepScore drew feedback of simplicity and low emotionality; EchoScript (2025) improved preference scores by fine-tuning a small MusicGen but still cited mix/master and symbolic-control gaps; a 2025 video-guided survey says film use is limited by dialogue, tone and multiple filmmaking factors. These are research systems, not bespoke hand-authored code, but the pattern is consistent.
- Sample performance is the next bottleneck. Austin Wintory: "a live player is simply always better," and later that sample libraries can put composition "on rails." Orchestrators note mockups need extra MIDI to switch articulations and inject expression and are not idiomatic scores. Composer Noga Kedem says orchestral libraries still have "a long way to go." Free libraries show the gap: BBC SO Discover has one dynamic layer and no legato; SSO Discover has up to four layers and three legatos but one mic.
- Code's real edge is **production discipline**: exact hit sync, fast revision, deterministic stems, dialogue-aware ducking, loudness metering and sample-free sound design. Composers already use code this way (Disasterpeace built *Mini Metro*'s playback/sequencing in code; Kedem wrote custom MIDI/scripting tools for *The Paralytic*; hybrid composers process orchestral recordings as samples). None of that equals autonomous composition.

## 4. Recommended pipeline for Filmcraft

1. **Cue sheet.** Python/JSON from the edit: fps, cue in/out, dialogue spans, hit points, emotional beat, stem plan. Confirm by spotting against picture, not temp music.
2. **Symbolic composer.** Define themes once in `music21`; transform per scene (mode, rhythm, register, orchestration). Solve tempo map/meter so hit points land on beats or downbeats; write MIDI via `pretty_midi`/`mido`. Humanise velocity arcs, CC1/CC11 expression, articulation keyswitches, round-robin cycling, slight timing/overlap; keep parts playable.
3. **Render stems at 48 kHz/24-bit from 00:00.** SFZ/SF2: `sfizz_render` or FluidSynth with VSCO 2 CE/VCSL/SSO/VPO/Salamander. VST3: Pedalboard `load_plugin` + MIDI + saved `raw_state` for single instruments, or a REAPER template for Kontakt/SINE libraries. Synth/FX: numpy/scipy for braams, sub pulses, risers and granular textures; Pedalboard for effects.
4. **Stems:** strings, brass, woodwinds, percussion, piano/keys, synth/bass, hybrid/FX; verify they sum to the score mix.
5. **Dialogue-aware mix.** Derive a dialogue envelope; duck music 3-6 dB under speech and carve 1-4 kHz; preserve the dynamic arc; check on laptop and phone. Target platform specs, e.g. Netflix-style -27 LKFS dialogue-gated, -2 dBTP, LRA 4-18 LU, dialogue LRA <=10 LU; EBU LDR <=5 LU.
6. **QA and rights.** A/B against the temp/licensed track; check the final image and silence; log every library/EULA and attribution; verify loudness with a meter.

**Machine split:** sample playback needs CPU, RAM and SSD, not GPU. Use the RTX 3060 6 GB for optional VST rendering or experiments; the Iris Xe can handle cue logic, numpy synthesis, FluidSynth/sfizz and light BBC SO/VSCO work. Offline 60-180 s renders are realistic; heavy Kontakt templates may not be.

## 5. Approach comparison

| Approach | Sonic polish | Bespoke sync/stems | Cost/time | Best use |
|---|---|---|---|---|
| Edited Scott Buckley CC-BY track | High (pro mix) | Low; beat edits only; credit required | Free + attribution; fastest | Benchmark, temp, main montage when time is short |
| Code synth only | Medium, lane-dependent | High | Free; high craft time | Hybrid/electronic/tension/ambient cues |
| Code + free samples + mix (recommended) | Medium-high | High | Free; medium-high | Bespoke 60-180 s original cues |
| Code + samples + live soloists | High | High | Coordination/cost | Hero theme, exposed solo or climax |

**What raises quality:** human composition/arrangement; better sample articulations (SSO Discover); one or two recorded soloists; good reverb/space; an experienced mixing ear. **Avoid:** push-button generative scoring, generic loops or GM SoundFonts in finals, dense midrange under dialogue, LABS, copyright-uncertain Pianobook packs as core, and assuming a GPU improves sample playback.

**Verdict:** Code-only movie-like music is achievable now as a bespoke hybrid/electronic/minimal-orchestral score with free samples, structured human authorship and a dialogue-aware mix. Full orchestral, choral and lyrical realism still needs better source performances, usually live players. Against licensed tracks, editing Buckley will usually sound more polished per hour; the code pipeline wins only when the film needs original themes, exact sync and stems, and the team invests in craft and A/B testing.

## Sources

1. Post Super, "Spotting Sessions: What Composers, VFX and Sound Look For," 4 Dec 2024. https://post-super.com/blog/spotting-sessions-part-2-what-are-you-looking-for
2. Film Independent, "The Composing Process, How Does It Work?," 22 Aug 2022. https://www.filmindependent.org/blog/how-score-composing-process-work
3. A.frame (Academy), "Ludwig Goransson Dives Deep Into the Making of His 'Oppenheimer' Score," 11 Mar 2024. https://aframe.oscars.org/news/post/ludwig-goransson-oppenheimer-interview
4. PRS for Music, "'Gladiator II' composer Harry Gregson-Williams: 'Film music can often be subversive'," 11 Dec 2024. https://www.prsformusic.com/m-magazine/features/gladiator-ii-composer-harry-gregson-williams-film-music-can-often-be-subversive
5. KVR Audio, "Interview with Sean McMahon Part 2: The Tech Side," 31 May 2024. https://kvraudio.com/teaching-the-tech-side-of-screen-scoring
6. Far Out Magazine, "'Conclave' composer Volker Bertelmann on destroying the picture," 9 Dec 2024. https://faroutmagazine.co.uk/conclave-maestro-volker-bertelmann-interview
7. Mixdown Magazine, "Rihards Zalupe on finding the flow of a score," 4 Mar 2025. https://mixdownmag.com.au/features/rihards-zalupe-on-finding-the-flow-of-a-score
8. CineMontage, "Alan Meyerson on 'The Thin Red Line'," 5 Jul 2018. https://cinemontage.org/alan-meyerson-on-the-thin-red-line
9. Ableton, "Dan Deacon: Scoring Goals," 25 Nov 2026. https://www.ableton.com/en/blog/dan-deacon-scoring-goals/
10. Sound of Life, "Finding Inspiration in Unusual Places With Paul Leonard-Morgan and 'Last Breath'," 18 Mar 2025. https://www.soundoflife.com/blogs/people/paul-leonard-morgan-last-breath
11. PNAS, "Dissonant music engages early visual processing," 15 Jul 2024. https://www.pnas.org/doi/10.1073/pnas.2320378121
12. Scientific Reports, "Acoustic features of instrumental movie soundtracks elicit distinct and mostly non-overlapping extra-musical meanings in the mind of the listener," 17 Jan 2025. https://www.nature.com/articles/s41598-025-86089-6
13. Netflix, "Sound Mix Specifications & Best Practices v1.6," accessed 24 Dec 2026. https://partnerhelp.netflixstudios.com/hc/en-us/articles/360001794307-Netflix-Sound-Mix-Specifications-Best-Practices-v1-6
14. EBU, "R 128 s4: Loudness Normalisation of Cinematic Content," Nov 2023. https://tech.ebu.ch/files/live/sites/tech/files/shared/r/r128s4.pdf
15. TISMIR, "The Sound Demixing Challenge 2023 - Cinematic Demixing Track," 11 Jan 2024. https://transactions.ismir.net/articles/10.5334/tismir.172
16. music21 10.5.2, PyPI, 28 Oct 2026 (BSD-3-Clause); licensing docs. https://pypi.org/project/music21/10.5.2 ; https://music21.org/music21docs/about/about.html
17. pretty_midi, PyPI, 28 Jul 2026 (MIT); mido (MIT). https://pypi.org/project/pretty_midi ; https://github.com/mido/mido
18. Spotify Pedalboard v0.9.26 docs, examples, GitHub license, PyPI 7 Oct 2026. https://spotify.github.io/pedalboard/ ; https://spotify.github.io/pedalboard/examples.html ; https://github.com/spotify/pedalboard ; https://pypi.org/project/pedalboard
19. Cockos, "Purchase a REAPER License"; ReaScript docs/API. https://www.cockos.com/reaper/purchase.php?l=1 ; https://www.reaper.fm/sdk/reascript/reascript.php
20. SFZTools, sfizz (BSD-2-Clause) and `sfizz_render`. https://sfz.tools/sfizz ; https://sfztools.github.io/sfizz/development/build ; https://github.com/sfztools/sfizz
21. FluidSynth (LGPL-2.1) and Licensing FAQ. https://www.fluidsynth.org/ ; https://github.com/FluidSynth/fluidsynth/blob/master/doc/wiki/LicensingFAQ.md
22. Plogue, sforzando (v1.982, 14 Apr 2026). https://plogue.com/products/sforzando.html
23. Versilian Studios, VSCO 2 Community Edition and Versilian Community Sample Library (CC0). https://versilian-studios.com/vsco-community/ ; https://versilian-studios.com/vcsl ; https://github.com/sgossner/VSCO-2-CE ; https://github.com/sgossner/VCSL
24. Sonatina Symphonic Orchestra (CC Sampling Plus 1.0) and Virtual Playing Orchestra. https://github.com/peastman/sso ; https://sfzinstruments.github.io/orchestra/sso ; https://virtualplaying.com/virtual-playing-orchestra
25. MuseScore General license (MIT); FluidR3_GM copyright (MIT). https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/MuseScore_General_License.md ; https://sources.debian.org/data/main/f/fluid-soundfont/3.1-6/debian/copyright
26. Salamander Grand Piano V3 (CC BY 3.0). https://github.com/sfzinstruments/SalamanderGrandPiano
27. Spitfire Audio: royalty-free FAQ, 21 Jul 2025; BBCSO Discover FAQ, 3 Nov 2026; SSO Discover vs BBCSO Discover comparison, 25 Nov 2025; SSO Discover FAQ, 6 Mar 2026. https://support.spitfireaudio.com/en/articles/11815239-are-spitfire-audio-sample-libraries-royalty-free-and-can-i-use-them-on-commercial-recordings ; https://support.spitfireaudio.com/en/articles/11815834-bbc-symphony-orchestra-discover-faq ; https://support.spitfireaudio.com/en/articles/12808999-what-s-the-difference-between-bbc-symphony-orchestra-and-spitfire-symphony-orchestra-discover ; https://support.spitfireaudio.com/en/articles/12808705-spitfire-symphony-orchestra-discover-faq
28. Spitfire Audio Help Centre, "What is happening to LABS?," 3 Nov 2026. https://support.spitfireaudio.com/en/articles/12247087-what-is-splice-instrument-and-what-is-happening-to-labs
29. ProjectSAM, The Free Orchestra EULA and tech specs. https://projectsam.com/end-user-license-agreement-eula-for-the-free-orchestra ; https://projectsam.com/libraries/the-free-orchestra/tech
30. Pianobook FAQ (13 Oct 2021) and EULA (25 Apr 2022); Decent Sampler EULA (29 Sep 2025). https://www.pianobook.co.uk/faq/are-pianobook-sample-packs-royalty-free-or-free-for-commercial-use ; https://www.pianobook.co.uk/terms-conditions/ ; https://www.decentsamples.com/decent-samples-end-user-license-agreement
31. Orchestral Tools, SINEfactory; Terms & Conditions, 8 Dec 2026. https://www.orchestraltools.com/sinefactory ; https://www.orchestraltools.com/legal/terms
32. Julius O. Smith III, *Physical Audio Signal Processing*, CCRMA, rev. 21 Aug 2026. https://ccrma.stanford.edu/~jos/pasp/
33. John M. Chowning, "The Synthesis of Complex Audio Spectra by Means of Frequency Modulation," *JAES* 21(7), Sep 1973. https://ccrma.stanford.edu/papers/synthesis-of-complex-audio-spectra-means-frequency-modulation
34. Curtis Roads, *Microsound*, MIT Press, 2001/2002. https://direct.mit.edu/books/monograph/3787/Microsound
35. CMU 15-322, "12. Physical Modeling"; IEEE, "Multi-Aspect Conditioning for Diffusion-Based Music Synthesis," 28 Nov 2024. https://www.cs.cmu.edu/~15322/book/ch12/index.html ; https://ieeexplore.ieee.org/document/10771710
36. ACE-Step 1.5 GitHub (MIT), GPU compatibility docs, and issue #1235, 4 Jun 2026. https://github.com/ace-step/ACE-Step-1.5 ; https://github.com/ace-step/ACE-Step-1.5/blob/main/docs/en/GPU_COMPATIBILITY.md ; https://github.com/ace-step/ACE-Step-1.5/issues/1235
37. Stability AI, Stable Audio 3 GitHub, launch blog 20 May 2026, model comparison guide 24 Nov 2026, Community License. https://github.com/Stability-AI/stable-audio-3 ; https://stability.ai/news-updates/meet-stable-audio-3-the-model-family-built-for-artistic-experimentation-with-open-weight-models ; https://stability.ai/guides/stable-audio-3-model-comparison-guide ; https://stability.ai/community-license-agreement
38. Other models: YuE2 `MODEL_LICENSE` (updated 16 Sep 2026); AudioCraft MusicGen/MAGNeT licenses; TangoFlux LICENSE; DiffRhythm/MuQ-MuLan license issue. https://github.com/multimodal-art-projection/YuE/blob/main/MODEL_LICENSE ; https://github.com/multimodal-art-projection/YuE ; https://github.com/facebookresearch/audiocraft ; https://github.com/facebookresearch/audiocraft/blob/main/model_cards/MAGNET_MODEL_CARD.md ; https://github.com/declare-lab/TangoFlux/blob/main/LICENSE.md ; https://github.com/ASLP-lab/DiffRhythm/issues/134
39. Sound on Sound, "From DAW To Score," Aug 2019; MusicTech, Austin Wintory interview, 18 Mar 2021; Film Music, "He's One of Us - Interview with Austin Wintory," 23 Nov 2008. https://www.soundonsound.com/techniques/daw-score ; https://musictech.com/features/interviews/austin-wintory-the-pathless-soundtrack ; https://filmmusic.com/content/article?id=257
40. Programming Insider, "Composing Emotion Like Code: Inside the Sonic World of Composer Noga Kedem," 15 Apr 2025; Designingsound, "The Programmed Music of 'Mini Metro' - Interview with Rich Vreeland (Disasterpeace)," 18 Feb 2016; Native Instruments, Lena Raine interview, 20 Nov 2020. https://programminginsider.com/composing-emotion-like-code-inside-the-sonic-world-of-noga-kedem ; http://designingsound.org/2016/02/18/the-programmed-music-of-mini-metro-interview-with-rich-vreeland-disasterpeace ; https://blog.native-instruments.com/lena-raine-interview
41. ACM SIGGRAPH, "Automated Composition of Picture-Synched Music Soundtracks for Movies," 2019; ICCC, "Neo-Riemannian Theory for Generative Film and Videogame Music," Sep 2022; AAAI SS, "EchoScript," 2025; arXiv, "Video-Guided Text-to-Music Generation Using Public Domain Movie Collections," 2025. https://dl.acm.org/doi/fullHtml/10.1145/3359998.3369405 ; https://computationalcreativity.net/iccc22/papers/ICCC-2022_paper_136.pdf ; https://ojs.aaai.org/index.php/AAAI-SS/article/download/36069/38224 ; https://arxiv.org/html/2506.12573
42. Scott Buckley, "Creative Commons Music Library" and "Using This Music" (CC BY 4.0). https://www.scottbuckley.com.au/library ; https://www.scottbuckley.com.au/library/using-this-music

**Flagged as opinion/unverified:** lane-specific quality judgements, "best free orchestral realism," Iris Xe performance, and whether Pedalboard can reliably host specific Kontakt/Spitfire plugins; quality claims for generative models are vendor claims. Licensing summaries are not legal advice.
