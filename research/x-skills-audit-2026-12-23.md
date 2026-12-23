# X posts, skills and craft audit — 23 Dec 2026

**What this is:** the record of checking two viral X posts about AI video repos, the skills and repos behind them, the local skills already in this repo, VoxCPM2 performance control, and the dialogue / anti-slop research for Film 002.
**How it was checked:** X posts read through the public fxtwitter API (23 Dec 2026); repo stars, licences and last-push dates read from the GitHub API (23 Dec 2026); VoxCPM2 capabilities read from the official README and ReadTheDocs; audience language read from public Reddit threads.
**Nothing here came from paid courses, private forums or purchased tools.**

---

## 1. The two X posts

### 1.1 m4lkxx — "Claude Opus 5.6: How to Build a 3D Motion Studio (Full Setup)"

- Status: `https://x.com/m4lkxx/status/2135324556688511312` — posted 22 Dec 2026 10:40 UTC; 239,113 views, 229 likes, 330 bookmarks at check; verified account; article id `2135302107720826880`.
- Tweet text: "Opus 5.6 is the best model for 3D motion, but 99% of people still prompt it like 5.5 ... Claude 3D Builds, Blender 5.2, Three.js, HyperFrames, Unreal 5.9 ... the 7-level setup + 7 agents".
- The long article claims: 5 engines, 7 agents, one clock. Main argument: "The model is not the problem. The setup is." It reports 100+ logged defects from earlier Opus 5.5 films (monitors facing the wall, a mug inside a character, sad brows reading angry) and says Opus 5.6's jump is spatial sense.
- The "20 repos" list in the pasted version is not in the tweet body; the article and its linked repo list point to the same ecosystem. **The star counts check out**: the 20 repos total about 1.05M stars. "Opus 5.6" and "Claude 3D Builds" are December 2026 products; we are not using either in our pipeline.

### 1.2 Y0urDumble — "How to build a 2.5D motion studio with Opus 5.5 (Full Course)"

- Status: `https://x.com/Y0urDumble/status/2115164938884862375` — posted 27 Oct 2026 19:33 UTC; 2,021,734 views, 1,575 likes, 4,673 bookmarks at check; article id `2115149367057256448`.
- Tweet: "a 65-second cartoon about a bronze jar got 27M views in 8 days. 2D characters. lit 3D sets. one voice. a true story."
- Subject: the channel Ricks Clips and a 65 s short about Zhang Heng's seismoscope (132 AD). The article's own honest note: nobody outside the channel knows its exact pipeline; it is an open-source approximation.
- The format lessons (not the art style): 1080x1920, 30 fps, 55-70 s; 150-170 words for 65 s; one new shot on every new idea, roughly every 2 s; flat 2D characters inside rich, warm, motivated 3D sets; hero prop always a real 3D object; one voice; first line is the hook, last line pays it off; "the viewer gets a fact they can repeat at dinner"; every claim sourced; contact sheets, scoped corrections, never re-render the whole film for one fix.

### 1.3 The "16 free GitHub repos" post

Pasted list without a working status ID in our notes. Its sections: motion, 3D, AI video, render. **The AI VIDEO section (ComfyUI, Wan 2.1, HunyuanVideo, LTX-Video) and MMAudio are excluded**: they generate video / foley, against the house rule (no image or video generation; sound synthesised in numpy/scipy). The rest is a subset of the 20-repo list.

---

## 2. Repo verification (GitHub API, 23 Dec 2026)

| Repo | Stars | Licence | What it is | Decision |
|---|---:|---|---|---|
| heygen-com/hyperframes | 112,701 | Apache-2.0 | HTML/CSS/JS to deterministic MP4; 10 agent skills; 450+ blocks; Studio | **Future only.** Not switching renderer. |
| remotion-dev/remotion | 81,117 | Remotion licence (source-available) | React video engine — our current renderer (4.0.536) | Already in use |
| juliangarnier/anime | 76,399 | MIT | Lightweight animation engine | Not needed |
| motiondivision/motion | 37,269 | MIT | React springs / layout animation | Not needed |
| motion-canvas/motion-canvas | 21,574 | MIT | TypeScript motion graphics | Not needed |
| ManimCommunity/manim | 44,772 | MIT | Python math animation | Not needed |
| airbnb/lottie-web | 33,347 | MIT | Vector animation runtime | Not needed |
| darkroomengineering/lenis | 17,987 | MIT | Smooth scroll | Not relevant |
| theatre-js/theatre | 13,402 | Apache-2.0 | Browser keyframe editor; last push Aug 2024 | Skip (stale) |
| dimforge/rapier | 6,453 | Apache-2.0 | Rust/WASM physics engine | Optional later, not installed |
| mrdoob/three.js | 122,224 | MIT | 3D library — our current 3D engine (0.178) | Already in use |
| ahujasid/mcp-for-blender (old blender-mcp) | 40,931 | GPL-3.0 | Blender MCP server; **Blender not installed here** | Skip for now |
| pmndrs/react-three-fiber | 34,606 | MIT | Three.js as React components | Already in repo, optional |
| CadQuery/cadquery | 6,390 | NOASSERTION | Python parametric CAD | Not needed |
| patriciogonzalezvivo/lygia | 3,631 | NOASSERTION | Shader blocks | Optional later |
| anthropics/skills | 211,212 | no licence file | Official Anthropic skills | Not needed |
| microsoft/playwright | 103,255 | Apache-2.0 | Headless browser capture | Optional if we adopt browser checks |
| FFmpeg/FFmpeg | 70,252 | NOASSERTION (LGPL/GPL) | Video encode/mux | Already via bundled Remotion ffmpeg |
| Tonejs/Tone.js | 15,129 | MIT | Web Audio framework | Not needed; our sound is numpy/scipy |
| hkchengrex/MMAudio | 2,455 | MIT | Video-to-audio foley generation | Excluded (generative audio) |
| greensock/GSAP | 32,882 | no SPDX (GSAP standard licence) | Web animation timelines | Not needed inside Remotion |
| BabylonJS/Babylon.js | 26,766 | Apache-2.0 | Full 3D engine | Not needed |
| Comfy-Org/ComfyUI | 152,679 | GPL-3.0 | Diffusion UI | Excluded (image/video generation) |
| Wan-Video/Wan2.1 | 17,786 | Apache-2.0 | Open video model | Excluded (generative video) |
| Tencent-Hunyuan/HunyuanVideo | 12,966 | NOASSERTION | Open video model | Excluded (generative video) |
| Lightricks/LTX-Video | 11,810 | Apache-2.0 | Open video model | Excluded (generative video) |

**Link corrections from the posts:** `juliangarnier/anime.js` is 404; the repo is `juliangarnier/anime`. `ahujasid/blender-mcp` redirects to `ahujasid/mcp-for-blender`. The Remotion AI skills repo linked in the second post is 404; Remotion's real skills repo is `remotion-dev/skills` (10,113 stars, 14 skills).

---

## 3. Production workflow rules worth stealing

From the Opus 5.6 article and the 2.5D course:

1. **One clock.** A single timing file/source drives picture, sound and any UI; every event is a frame number. We already have `src/timeline.ts`; the cue map in `audio/build-mix.py` should be read from the same data, not a second hand-typed table.
2. **Lean rules.** Long CLAUDE/AGENTS files make agents audit forever. Keep the film brief short; put only non-negotiables in it.
3. **Fresh reviewer, blind A/B.** The person/agent who built the shot does not grade it. Show old and new frames blind and keep the new one only if it wins.
4. **Automated checks before eyeballing.** Colour probe against the brand hex; text bounds/overlap; seam between frames; audio onset within 0 to +1 frame of `timing.json`; decoded loudness; decoded duration equals audio length.
5. **"Make visuals look better" only on the look pass**, never on timing drafts.
6. **Frame 1 is lit, moving and reads muted at 320 px.**
7. **Block, light, dress.** Grey shapes and camera first; one motivated key light and warm practicals; materials and wear last. No 3-point studio default.
8. **Facts live in `ref/`** and the model may only read them. If a fact, logo or handle is missing, stop and list it; never draw a stand-in. (The article's first film failed because it invented facts and drew a fake logo as an asterisk.)
9. **Corrections have four fields:** where, what is wrong, what changes, what must stay fixed.
10. **Fix in order:** wrong/missing facts first, then readability, then timing, then visual detail.
11. **Night-shift rules:** branch only; don't kill processes you didn't start; stop after the same check fails 3 times and log what was tried; no paid calls without approval.
12. **After every film:** add 3 lines to the rules, delete 2.

**From the 2.5D course:** 150-170 words for about 65 s; one shot per idea; hero object built in 3D; true story with a source for every factual claim; the last line pays off the first; "a fact a viewer can repeat at dinner"; contact-sheet review with a scoped correction list.

**What we do not copy:** the styles themselves (2.5D cartoon, Vox collage, Fern rooms). They are references for shot grammar and pacing, not templates.

---

## 4. VoxCPM2 can already do emotion and pacing — we were not using it

Our `moon-film/audio/tts.py` calls:

```python
model.generate(text=line["text"], reference_wav_path=ref, cfg_value=2.0, inference_timesteps=20, ...)
```

It never passes a style instruction. VoxCPM2 supports **Controllable Voice Cloning**: the reference audio sets *who* speaks (timbre), and a natural-language instruction in parentheses at the start of the text sets *how* (emotion, pace, expression). It is not read aloud.

```python
wav = model.generate(
    text="(dry, deadpan, talking quietly to one person) They pay for the power they use.",
    reference_wav_path="reference.wav",
    cfg_value=2.0,
    inference_timesteps=20,
    seed=42,
)
```

Sources: VoxCPM README ("Controllable Voice Cloning"), Usage Guide, VoxCPM2 model page (`readthedocs.io/en/latest/models/voxcpm2.html`), Cookbook. Examples from the docs: `(slightly faster, cheerful tone)`, `(speaking slowly with a whispering, mysterious tone)`, `(speaking very fast, bright and full)`.

Caveats from the docs and testers:
- Controllable generation varies between runs; generate 1-3 takes and pick by ear.
- A third-party test (Terry L, 2 Dec 2026) found happy/excited came through, sad was not obvious. So **the words and punctuation must carry the emotion**; the tag is a nudge.
- The cookbook says use non-verbal tags sparingly for breaths, laughter or hesitation. Treat any such tag as an experiment, never as a default.
- The parenthesized text must be at the very start of `text`. `trim_silence` and the rest of our pipeline can stay unchanged.
- Ultimate cloning accepts `prompt_wav_path` + `prompt_text` + `reference_wav_path`; we do not need it for narrator-discovery yet, but it is available if we need more nuance.

### 4.1 Direction prompt: five parts

From Breezeblue's voice-direction guide (Sep 2026), reduced to what fits a parenthetical tag:

| Part | Question | Example |
|---|---|---|
| Situation | Who are you talking to, where? | "explaining a bill to a friend at the kitchen table" |
| Intent | What are you trying to do? | "correct a rumour", "let them in on a secret" |
| Emotion + intensity | Which feeling, how strong? | "dry, mildly annoyed, not shouting" |
| Rhythm + emphasis | Pace, pauses, which word lands? | "slow down before the number; land hard on 'still there'" |
| Physical state | What does the body sound like? | "tired but sure", "barely suppressing a laugh" |

Keep only the two or three that matter for the line. Two or three short, concrete words beat a paragraph.

### 4.2 Vendor guides that say the same thing in other syntax

- **ElevenLabs v4:** audio tags in square brackets before the words they colour (`[furious]`, `[sarcastic]`, `[whispers]`); context, punctuation and emphasis matter most; tags are hints, not guarantees.
- **Google Gemini TTS:** turn-level style in a `style` field ("angry tone", "speaking rapidly", "sarcastic"); point-in-time events inline. Keep persona stable and use style only for turn-level tweaks.
- **Inworld / Seed / Soniox:** instruction tags like `[say excitedly]`, `[deadpan]`, `[annoyed]`; emotions colour what follows until the next tag.
- **Translation for us:** VoxCPM2 takes one parenthetical instruction per generated line. If a line changes emotion mid-way, split it into two generations/lines and cut on the change.

### 4.3 Tone recipes (for Film 002)

The persona is **the smart friend at the kitchen table, slightly annoyed he has to explain this, still finding it a little funny.** Not an announcer, not a TED speaker, never shouting.

| Tone | Writing moves | VoxCPM2 style tag (test variants) |
|---|---|---|
| Curious hook | Real question aimed at "you"; answer in the very next line | `(curious, direct, like you're asking a friend a question)` |
| Wry / funny | Deadpan understatement, one concrete absurd detail, stop before explaining the joke; no exclamation marks | `(flat, deadpan, almost amused, talking to one person)` |
| Angry / annoyed | Short clipped sentences, hard concrete nouns, quiet volume, one beat only; never a full rant | `(clipped, tense, quiet anger, not shouting)` |
| Calm explanatory | Short sentences, pause after the point, one number at a time | `(patient, clear, explaining something simple to a friend)` |
| Landing / payoff | Slow down, drop pitch slightly, let the last phrase sit | `(calm, honest, slower on the last words)` |

Funny and angry are written first, performed second. If the line is not funny on the page, a voice tag will not fix it. If every line is angry, nothing is angry.

---

## 5. Anti-slop writing: humanizer

**blader/humanizer** — 83,830 stars, MIT, v5.0.2, last push 19 Dec 2026. An agent skill that rewrites AI-sounding prose without changing facts. It names 26 patterns. The ones our linter did not cover, or that bit us:

- **#2 One-line closers and dramatic fragments.** "That is the real win." "No hacks. No workarounds." My Film 002 draft "A promise." is exactly this pattern. Cut it; state the thing.
- **#3 Sayings that sound deep.** "At its core", "what really matters", "the currency of". Say what happened.
- **#4 Staged run-up before the point.** "Here's what you need to know", "The part nobody tells you". Name the thing.
- **#6 Forced triads.** Keep three items only when they are three real, distinct things.
- **#7 Repeated sentence openings.** Three sentences starting "It..." in a row. Combine or start with the action.
- **#12 Overused AI words.** additionally, crucial, delve, enduring, intricate, landscape, meaningful, pivotal, quietly, robust, showcase, tapestry, testament, underscore.
- **#13 Inflated significance.** Don't call an ordinary change a milestone or a "watershed".
- **#15 Shallow -ing phrases.** "highlighting", "underscoring", "reflecting" when no real consequence follows.
- **#17 Borrowed authority.** "Experts say" without a name and what they said.
- **#22 Chatbot residue.** Greetings, "Great question", "I hope this helps", "Want me to go deeper?" in standalone writing.
- **#25 Writing about the document instead of its subject.** "The table below compares..." in narration.

The skill's own sources: Wikipedia's "Signs of AI writing", El Attar et al. (arXiv:2606.04177), Rallapalli et al. (ACL Findings 2026). Our existing linter in `scripts/linter.py` already bans dashes, not-X-but-Y / not-just, a list of stock adjectives and verbs, inflation, stock openers, fake suspense questions, recap connectives, hedging. Missing: one-line dramatic fragments, fake-deep sayings, forced triads (only detectable with a rule), repeated openings, borrowed authority, inflated significance. Add them as warnings first, then errors after a test run.

**Rule:** humanizer is an editing pass. Do not use it to invent "human" quirks; use it to cut the patterns.

---

## 6. Skills and repos for productivity and craft

### 6.1 Installed / vendored on 23 Dec 2026

| Skill | Source | Stars | Licence | What we installed | Why |
|---|---|---:|---|---|---|
| Remotion official skills (14) | remotion-dev/skills | 10,113 | Remotion licence | `projects/remotion/.agents/skills/` via `npx remotion skills add` | Best-practice references for Remotion, captions, markup, render, maps, Studio, etc. |
| humanizer | blader/humanizer | 83,830 | MIT | `Filmcraft/skills/vendor/humanizer/` | Pattern source for anti-slop script edits. |
| world-taste | StarKnightt/world-taste | 460 | MIT | `Filmcraft/skills/vendor/world-taste/` | Reference for 3D world art direction, declare block, browser camera checks. |
| screenwriting-skills (selected) | jtydhr88/screenwriting-skills | 2,409 | MIT | `vendor/screenwriting-skills/` sparse: `sw-dialogue`, `sw-sitcom-comedy` (bodies in Chinese; output in any language) | Dialogue as action / said-unsaid; comedy mechanics, punch word last. Reference only. |
| earshot | Leonxlnx/earshot | 7,716 | MIT | `vendor/earshot/`; Python env at `projects/remotion/.tts/earshot/.venv` (base + listen + measure + images extras) | Audio listening/QA tools: describe, compare, ab, timeline, critique, measure; also code synthesis of SFX. Optional for Film 002, useful for sound review. |
| doorlessai/explainer-video | doorlessai/explainer-video | 5,722 | MIT | **Not cloned** (repo is ~292 MB). Reference URL only. | 132 code-made styles and `readcheck` idea; no engine switch. |

`Filmcraft/skills/` own skills after this pass: `voice-direction`, `voice-performance` (new), `human-dialogue-pass`, `script-anti-slop` (new), `research-fact-ledger` (new), `story-beat-sheet`, `anti-slop-audit`, `film-finish`, `music-supervisor`.

### 6.2 Evaluated, not installed

| Repo | Stars | Why not now |
|---|---:|---|
| heygen-com/hyperframes | 112,701 | Different renderer; our Remotion + Three.js + finish pipeline is working. Revisit for a motion-graphics-led film. |
| ahujasid/mcp-for-blender | 40,931 | Blender not installed; GPL; adds a second render stage. Revisit if a shot needs photographic GI/hero prop work. |
| Vincentwei1021/anything2explainer | 4,247 | Topic-to-video templates; overlaps our pipeline. |
| bangtutorial/bang-motion | 3,918 | Browser motion skill; overlaps. |
| nateherkai/herk-edit-kit | 3,758 | Transcript-driven cuts + HyperFrames cards; HyperFrames not installed. |
| iart-ai/motion-skills | 3,586 | 56 motion skills; overlaps. |
| Alisa0808/vox-director | 3,722 | Vox-style paper-collage end-to-end, leans on cloud; style copy risk. |
| JohnHeibel/ClaudeAnimationBase | 3,780 | 31 acted emotions for 2D characters; future story films only. |
| haidrrrry/claude-remotion-skill | 1,956 | One more Remotion skill; official Remotion skills installed. |
| charlie947/motion-graphics-skills | 1,108 | 13 motion skills; overlaps. |
| CK42BB/vox-explainer-skill | 505 | Vox-style end-to-end; cloud; skip. |
| zhuyansen/awesome-claude-video-skills | 4,189 | 737-repo directory, security-graded. Useful scout list, not a skill. |
| ComfyUI, Wan, Hunyuan, LTX, MMAudio | — | Generative video/audio; excluded by house rules. |

**Reality check from the awesome-claude-video-skills test (16 skills, 11 Oct 2026):** all 16 and Claude Code with no skill produced a playable film that passed the four basic checks. No-skill took 4.4 minutes; HyperFrames took 23.5. Six of the 16 looked close to the no-skill default. Skills earn their place only when they bring a look, a workflow or footage to edit. Do not hoard them.

---

## 7. world-taste (StarKnightt) — what it is and whether we need it

- Repo: `StarKnightt/world-taste`; 460★, MIT, created 17 Nov 2026, last push 22 Dec 2026; author prasenx (`https://x.com/prasenx`). Install: `npx skills add StarKnightt/world-taste`.
- Purpose: 3D browser worlds in Three.js, R3F or WebGPU that read as a real place at a real time of day, not a tech demo. 20+ shipped browser worlds behind it.
- Process: (0) declare the world, time of day, the one hero shot, art direction and realism/density/life dials; (1) 20 numbered art directions with concrete sun elevation, sun colour, hemisphere fill, fog, exposure, palette, signature detail and reference search phrases; (2) a reference script fetches free Wikimedia Commons photos with credits (CC0/CC BY/CC BY-SA/PD, MIME-checked) per camera; (3) system-by-system recipes (terrain, sky and light, water, grass, trees, props, characters, motion, audio); (4) a Playwright check screenshots fixed cameras, measures FPS, builds a contact sheet beside references and flags blank frames or cameras under terrain; (5) ship checks: `?hud=0`, `?cam=<name>`, a hero spawn.
- Good for us: the declare block, fixed camera names, screenshot next to real reference, must-fix flags, hero-shot discipline. That fits our 3D shots.
- Not for us: it targets walkable natural worlds (terrain, water, grass); Film 002 is a paper/industrial diorama. Its reference fetch is Wikimedia only; reference photos may inform a shot but never enter a film. Its WebGPU modules are irrelevant to our Three.js 0.178 in Remotion. Requires Playwright/Chrome if we run its browser check.
- Verdict: **optional reference skill**, cloned to `vendor/world-taste/`; adopt the declare block and browser-check discipline, do not follow its recipes blindly.

---

## 8. Audience language: Reddit threads on AI and electricity bills

These are audience research (how people phrase the confusion), not factual sources. Facts still come from PJM, Monitoring Analytics, EIA, LBNL, IEA, Congress.gov.

| Thread (2025-2026) | What people say / believe |
|---|---|
| r/energy "electric bills went up 20%+ at 24 utilities in one year" (Nov 2026) | Some blame data centres; others blame equipment costs and grid interconnection limits. "It's not that we are paying for their power, rather our prices have increased since we have to compete with the datacenters for the limited supply of power equipment." |
| r/EnergyAndPower "Data centers are quietly driving up everyone's electric bill" (Sep 2026) | PJM's market monitors confirm wholesale prices jumped 76% in Q1, driven mostly by data centre demand; users argue about whether it is the only cause. |
| r/explainlikeimfive "How does a data center make electricity bills go up" (Sep 2025) | "Xcel builds a new power plant ... rate rises for EVERYONE ... in addition to collecting from their new customer, the data center." |
| r/NoStupidQuestions "Why are household consumers paying more for energy because of data centers?" (Sep 2026) | "Fixed T&D expenses are spread across all the consumers ... the increase in peak demand requires T&D upgrades"; others: "AI data centers only explain about 20% of the price increase." |
| r/antiai (Jul 2026) | "$23 billion in customer price increases" claim; capacity costs allocated by peak usage; data centres can duck the peak; residential customers have little voice in rate decisions. |
| r/Economics "Have Data Centers Raised Your Electric Bill? Causal Evidence" (Aug 2026) | Skeptical view: utilities often charge big loads for infrastructure up front; data centres may cross-subsidise. |
| r/pepco / r/washingtondc (2025) | "Is your Pepco bill paying for AI data center sprawl?" Pepco itself cites "increasing demand for electricity by new, high-usage regional data centers" in a 17.7% increase. |

What this means for the film: the hook the owner gave is the exact question people ask. The film must answer the immediate follow-up: **"They pay for the power they use. So why does my bill go up?"** The answer is the shared cost of being ready. And it must admit AI is not the only reason.

---

## 9. Demand signals for the style (observed Dec 2026, vidiq / Trari / tube stats)

| Channel | Video | Views at check | Takeaway |
|---|---|---:|---|
| Zack D. Films | How A Man In The Middle Attack Works | 13.24M | Personal-tech threat angles travel |
| Zack D. Films | How The Krukenberg Hand Surgery Works | 4.9M | How-it-works close-ups |
| Zack D. Films | What Too Much Tuna Does To Your Body | 4.1M | Daily consumption + body consequence |
| Zack D. Films | The Dog That Learned To Walk Upright | 15.1M | True, emotional story |
| Fern | The iPhone Battery Conspiracy | 4.8M | Everyday object + conspiracy/explainer |
| Fern | The Worst Website on the Dark Web | 6.7M | Hidden internet, danger |
| Fern | The Craziest Scandal in Math Right Now | 4.4M | A true story told like a thriller |
| Vox | Why we're so nostalgic for vintage Christmas lights | 311K (3.4x breakout) | Feel-good seasonal explainer |
| Vox | Vancouverism, explained | 754K (8.2x breakout) | Place/urban explainer |
| Vox | Why the US military tracks Santa | 226K | Seasonal news explainer |

Pattern: personal stake or a hidden system behind daily life, told plainly, with a real number or a real surprise. Not textbook "why is the sky blue" trivia.

---

## 10. Tool decisions: HyperFrames and Blender

### HyperFrames (heygen-com/hyperframes, 112,701★, Apache-2.0)
- It is a real, active, permissively licensed HTML-to-MP4 engine for agents, with 10 skills, 450+ blocks, a catalog and a Studio. `https://hyperframes.heygen.com`.
- It is not a drop-in upgrade for us. We already have Remotion + Three.js + our `finish.py` grade/watermark pipeline, native 2K ProRes master and delivery encode working. HyperFrames would mean a new renderer, new skill set, new timing conventions; its own test in the 16-skill run took 23.5 minutes on a 15 s brief.
- **Decision:** keep as the first option for a future motion-graphics/kinetic-type film where HTML beats React. Not for Film 002. Its `style-sampling` and `vox-explainer` ideas are noted.

### Blender 5.2 + MCP (ahujasid/mcp-for-blender, 40,931★, GPL-3.0)
- Blender is not installed here. The MCP server gives an agent Blender Python plus viewport screenshots (`look`), search_assets, and a self-check loop.
- Why it could help: photoreal materials, global illumination, depth of field, complex hero props and characters that Three.js would struggle to sell.
- Why not now: new heavy install; Cycles CPU/6 GB GPU renders take minutes per frame at 2K; it becomes a second render stage (Blender frames -> our `finish.py`); the time spent learning would come out of story and finish time. Our current look already lands.
- **Decision:** not for Film 002. Revisit only when a film needs a photographic hero prop or a shot Three.js cannot make look real. If so, use Blender for that shot only and feed the render into our existing finish pipeline.

---

## 11. Sources

- X post 1: https://x.com/m4lkxx/status/2135324556688511312 (article 2135302107720826880)
- X post 2: https://x.com/Y0urDumble/status/2115164938884862375 (article 2115149367057256448)
- HyperFrames: https://github.com/heygen-com/hyperframes ; https://hyperframes.heygen.com
- Remotion skills: https://github.com/remotion-dev/skills ; `npx remotion skills add`
- Humanizer: https://github.com/blader/humanizer
- world-taste: https://github.com/StarKnightt/world-taste ; https://www.skills.sh/starknightt/world-taste/world-taste
- Earshot: https://github.com/Leonxlnx/earshot ; https://leonxlnx.github.io/earshot-site/
- Screenwriting skills: https://github.com/jtydhr88/screenwriting-skills
- Explainer Video: https://github.com/doorlessai/explainer-video
- Awesome Claude video skills: https://github.com/zhuyansen/awesome-claude-video-skills
- VoxCPM2: https://github.com/OpenBMB/VoxCPM ; https://voxcpm.readthedocs.io/en/latest/usage_guide.html ; https://voxcpm.readthedocs.io/en/latest/models/voxcpm2.html ; https://voxcpm.readthedocs.io/en/latest/cookbook.html
- VoxCPM2 third-party test: https://terryl.in/en/blog/voxcpm2-voice-cloning ; https://betterstack.com/community/guides/ai/voxcpm2-local-tts
- Voice direction: https://breezeblue.ai/blog/how-to-write-voice-direction-prompts ; https://elevenlabs.io/blog/emotional-text-to-speech-with-eleven-v4 ; https://docs.cloud.google.com/gemini/platform/models/text-to-speech/prompting-guide ; https://docs.inworld.ai/tts/best-practices/prompting-for-tts-2
- Reddit:
  - https://www.reddit.com/r/energy/comments/1xo6u0h/
  - https://www.reddit.com/r/EnergyAndPower/comments/1w4jb1c/
  - https://www.reddit.com/r/explainlikeimfive/comments/1nr06k1/
  - https://www.reddit.com/r/NoStupidQuestions/comments/1wbs68k/
  - https://www.reddit.com/r/antiai/comments/1uwzjcy/
  - https://www.reddit.com/r/Economics/comments/1vttqpa/
  - https://www.reddit.com/r/washingtondc/comments/1klnd1n/
  - https://www.reddit.com/r/energy/comments/1y859ih/
- Demand signals: vidiq.com/youtube-stats/channel/@zackdfilms, @fern-tv, @vox ; trari.com chart pages ; tubegrade.com/@vox
- Project data centre / bill sources in `research/youtube-growth/05-contact-sheet-actions.md` and the Film 002 fact sheet when written.
