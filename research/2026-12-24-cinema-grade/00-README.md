# Cinema-grade research dossier — 24 Dec 2026

> **SUPERSEDED IN PART (25 Dec 2026).** This dossier remains valid for general directing, Three.js, score and sound craft, but for a 35-45 s Short cloning the current 2026 Zack D. Films format its voice, caption, lighting, sound and loudness recommendations are superseded where contradicted by the first-hand reference study in `research/2026-12-24-reference-study/` (`00-README.md`, `05-synthesis-film003-rebuild-spec.md`, `docs/09-zack-format-bible.md`). In particular: no per-line voice style prompts, no multi-voice/sparse narration for that format; captions use white fill plus dark outline; master target is -11 +/-1 LUFS with house -14 LUFS as a labelled exception; wall-to-wall low/mid bed. Old content is kept intact.

**Question:** what would it take for Filmcraft to make films that stand beside, or beat, cinema-grade work using code only (no generated video or image models, no paid APIs)?

**Method.** Five parallel research passes, each checking live sources on 24 Dec 2026 (release notes, leaderboards, model cards, tool docs, licences, craft literature and peer-reviewed studies). Every file carries its own numbered source list; `06-sources.md` indexes the live pages and flags unverified claims. Claims marked **[opinion]** in the source files are judgement, not measurement.

**Files**

| File | Covers |
|---|---|
| [01-threejs-capability.md](01-threejs-capability.md) | What Three.js r188 can and cannot carry; WebGPU/TSL, cinematography features, path tracing, performance on both laptops, 2025-26 showcase evidence |
| [02-voice-local-tts.md](02-voice-local-tts.md) | Local/open-weight TTS landscape as of 24 Dec 2026; leaderboards, VoxCPM2 vs KittenTTS2, ranked recommendations for the RTX 3060 and Iris Xe laptops, what makes a voice sound acted |
| [03-directing-and-film-craft.md](03-directing-and-film-craft.md) | What great directors do (Spielberg, Cameron, Nolan, Hitchcock), what great films have that Filmcraft does not, evidence from audience research, prioritized gap table |
| [04-code-driven-score.md](04-code-driven-score.md) | Film scoring craft, code-driven composition and rendering stack, free sample libraries and licences, local music-generation models, recommended pipeline |
| [05-sound-design-and-mix.md](05-sound-design-and-mix.md) | Cinema sound vs the current cue library, code-based sound-design toolkit, loudness/delivery standards, P0-P2 upgrade priorities |
| [06-sources.md](06-sources.md) | Master index, live pages fetched, unverified flags and caveats |

## Bottom line

| Question | Verdict |
|---|---|
| Can everything except photorealism be done in Three.js? | **Mostly, but not everything.** Three.js can carry the cinematography (camera, focal length, DoF, motion blur, colour, IBL, particles, instancing, modest physics) and stylised procedural worlds. Authored characters, feature-quality simulation and physically exact light need Blender or a path tracer. Path-traced hero stills are practical on the RTX 3060; sequences are not. |
| Best local voice on 24 Dec 2026? | Hosted APIs still lead preference; open weights trail most on emotion/role control. **VoxCPM2 stays the best proven local voice on the RTX 3060.** KittenTTS2 is a draft/fallback engine, not a replacement. On the Iris Xe laptop: record local humans for final dialogue, or render on the 3060 over the LAN. |
| What do great movies have that we do not? | **Direction as interpretation:** scene intention and subtext, POV grammar (height, lens, blocking, motivated movement, light), performance, sound/silence/score as structure, a world with history, editing on emotion, a controlling idea and authored voice, and test screenings. |
| Can code make movie-like music and sound? | **Qualified yes.** Bespoke hybrid/electronic/ambient/tension/minimal-orchestral cues are achievable with `music21` + `sfizz`/Pedalboard + free sample libraries (VSCO 2 CE/VCSL CC0, Spitfire SSO Discover) and human authorship. Full orchestral/choral realism needs live players. Code-only sound design is strong for machines, impacts and textures; add real rooms and self-recorded foley for organic intimacy. The mix needs dialogue-first stems and mastering. |

## Priority order (what to build or research next)

1. Directing craft research and a "director's pass" (scene contract, POV, blocking, lens, light, cut motivation per beat).
2. Animatic / previz stage and test screenings with 5-8 outside viewers.
3. Preflight brief before every film (platform, render vs delivery resolution, fps, voice, music, look, branding, which laptop renders).
4. Voice: wire VoxCPM2 style tags and multi-take into `tts.py`; add Qwen3-TTS 1.7B; audition ZONOS3-Mini; keep KittenTTS2 for drafts; human recording option for hero dialogue.
5. Audio: separate D/M/E stems, dialogue-aware mastering, optional original motif score (code + free samples) or better-tracked licensed cue, real or self-recorded IRs, self-recorded foley pass.
6. Three.js craft upgrades: focal lengths, DoF/focus pulls, motivated key/fill, colour script, procedural wear, detail density. Stay stylised; optional path-traced hero stills on the 3060.
7. Edit on emotion, Kuleshov tests, a 2x cut pass.
8. Blind viewer tests on animatic and final.

## Realistic bar

A 1-3 minute stylised coded film can stand beside high-end short films, title sequences and brand films, with genuine sound and music authorship. Matching a great feature film in all respects is outside the current rules and hardware. The test that matters: a stranger watches it to the end and shows someone else.
