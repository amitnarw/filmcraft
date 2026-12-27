# 02 - Zack D. Films style breakdown

> **SUPERSEDED IN PART (25 Dec 2026).** This is a third-party teardown checked on 24 Dec 2026; its opener, turn, picture, caption, voice and sound numbers are superseded for the current 2026 format by the first-hand, audited reference study in `research/2026-12-24-reference-study/` (start with `00-README.md`, the rebuild spec `05-synthesis-film003-rebuild-spec.md`, and the operating summary `docs/09-zack-format-bible.md`). Old content is kept for provenance and for Film 002 work; do not apply these numbers to a new 2026-format Short.

*Third-party measurements of public Shorts, checked 24 Dec 2026. Not official channel data; treat numbers as estimates.*

## What the analyses measured

| Element | Finding | Source |
|---|---|---|
| Length | 51 Shorts (Sep 2025 - Dec 2026): 48 non-fiction ran 21-59 s, median 34 s, middle half 31-37 s. 119 Shorts analysis: median 82 words, 31 s. | townrule.com guide (13 Dec 2026); valueanimate.com guide (28 Nov 2026) |
| Word count / pace | Four transcribed Shorts: 66, 94, 94, 100 words. Pace 2.6-3.0 words/s; valueanimate: 2.76 words/s. | townrule.com; valueanimate.com |
| Opening | All four transcribed start mid-action with the premise in one sentence; 82% name the subject in sentence 1; 50% of top 70 open with "If"/"When". Question openers correlate with lower performance (10% of top 70 vs 32% of low performers). | townrule.com; valueanimate.com |
| Structure | Premise -> "But" complication (first lands median 10.3 s) -> 2-3 steps that go further, usually with a number -> final "But" punchline fact. "But" turn in 68% of scripts. | townrule.com; valueanimate.com |
| Voice | Calm, third or second person, no narrator character, 0 of 119 asked to subscribe. | townrule.com; valueanimate.com |
| Picture | Rounded cartoon 3D with miniature-scale mechanisms; close-ups, cross-sections, semi-realistic objects, things falling. Camera travels through one 3D world; new view about every 3 s (median 3.0-3.2 s; ReelPantry: shot every ~2.5-3 s, 18-22 cuts/min). | townrule.com; valueanimate.com; reelpantry.com teardown (Oct-Nov 2026) |
| Cuts | 0-6 hard cuts per minute in most; transitions happen through camera moves, push-ins, cross-sections. | valueanimate.com pacing benchmark |
| Text on screen | About 55 on-screen text changes per minute (ReelPantry); captions match the words spoken; extra noun labels in 0% median across 8 of 10 Shorts. Titles: exactly one emoji in 98.5% of 4,150 videos. | reelpantry.com; valueanimate.com |
| Music | Library tracks matched in 8 of 13; music about 19 LU below the voice. | valueanimate.com music analysis |
| Tools (public info) | Contract 3D artists; one freelancer names Blender + Cascadeur + After Effects + EmberGen, templates and Flamenco render farm. Not AI-generated. | chrisreillyportfolio.com; autoclips.app guide (Nov 2026); townrule.com |

## How Filmcraft adapts it (no Blender, no AI assets)

We keep the format grammar and build the look in hand-coded Three.js (R3F) inside Remotion:

1. **Cold open in world:** toast already slipping at frame 0, no logo, no title card before the story.
2. **Calm "you" narration:** 85 words, 8 linked lines, 2.6-2.8 words/s; recorded later on the RTX 3060 laptop against timing slots.
3. **One world, travelling camera:** 11 shots, 2.2-4.5 s each, matched on motion and colour; warm kitchen palette for the fall, teal micro palette once we dive into the tile.
4. **Cross-section and macro views:** bread-on-tile cross-section with a moisture bridge, bacteria with flagella crossing in under a second, wet vs dry side-by-side, surface row ending on carpet.
5. **Word-synced captions:** Inter 500, 3-4 word chunks in the lower safe band, soft shadow only, no decorative labels or HUD chips. One serif end line in Playfair Display.
6. **Sound carries the pacing:** low pulse/drone score under the narration level, ticking count, thud, dust puff, crunch, squelch bridge, micro swarm shimmer, snapped stop at the final line. No voice in the picture-locked bed; stems and ducking envelope are ready for the voice pass.
7. **1080x1920 finish:** render at 60 fps then average frame pairs to 30 fps for a 180-degree shutter look (cheaper than 6 subframe accumulation on Iris Xe); finish pass at native 1080p with halation, glow, diffusion, grade and grain, no watermark, no 2K upscale.

## Deliberate departures

- No copied characters, logos, footage, or templates from the channel. The rounded 3D look is built from primitives, procedural textures and shaders authored here.
- We do not aim for his scanned-prop realism; we aim for the same structure, pacing, camera movement and sound discipline in a stylised code-native world.
- House writing rules override channel quirks: no clickbait questions, no emoji titles in the film, no subscription ask.
