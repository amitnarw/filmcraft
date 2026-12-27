# Human voice: writing and dialogue style guide

> **Film 004+ override (26 Dec 2026).** For every new Contact Sheet film use a **consistent human narrator** (written consent/licence, same voice across episodes, no TTS placeholder in final). The VoxCPM2-only and Zack-format voice policies below are **historical for Film 001–003/prototypes**. Film 004+ defaults live in [`18-film004-shortform-playbook.md`](18-film004-shortform-playbook.md) §5 and `skills/ordinary-mystery-short/SKILL.md`: warm, curious, clear, lightly amused, conversational, not announcer; 45–55s; one visual wink and a loop. The writing rules below (plain words, linked lines, no slop) still stand unless dated notes conflict.

> **Owner override — 27 Dec 2026 (Film 002).** Film 002 narration is **synthetic-local, not human**: B2 Qwen3-TTS 12Hz 1.7B CustomVoice, built-in US male speaker `Aiden`, emotion-instruction mode, local open-weight generation (Apache-2.0; no paid API/cloud TTS, no cloned human voice; synthetic-voice disclosure required). Human narrator casting/consent is closed/not required for Film 002; see `airplane-window-002/VOICE-SELECTION.md` and `audio/voice/qwen-custom-aiden/`. This is a per-film owner decision: future films stay human-narrator by default unless the owner decides otherwise for that film. The writing/style rules below still apply to the synthetic read.

> **Conversation-first override (25 Dec 2026, owner decision):** when the owner asks for natural human talk, use `skills/natural-talk-pass` first; the "never open with a question", "clause-chained carriers 15-22 words" and measured Zack shape rules below do NOT apply; natural question->answer openings, short turns and callbacks win. The banned-slop list and claim gates still apply.

> **2026-12-25 reference-study update.** For the measured 2026 Zack D. Films format, the Performance layer below is qualified where it conflicts: no per-line style prompts, no per-line `delivery` fields or `delivery.style` in `script.json`, no per-line seeds, no pitch-blind take picker, no sparse narration with long gaps, and do not reuse the `narrator-discovery` anchor. Use one narrator, one clean consented anchor, one style setting, a fixed seed-list candidate pool, tiered gates and mandatory human audition. The banned list, linkage and child-level writing rules still stand. Canonical summary: [`09-zack-format-bible.md`](09-zack-format-bible.md); full spec: [`research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md`](../research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md). Details are appended at the end.

The standard: **a 10-year-old understands every line, and no adult thinks a machine wrote it.**

## The banned list

### Punctuation
- **No em dash (—), no en dash (–), no "--".** Use a comma, a full stop, or parentheses. Research (Five Percent, Sep 2026): only Claude-style models use more em dashes than humans; people now read the dash as a machine fingerprint.
- No exclamation marks. No ellipses for fake drama.
- No ALL-CAPS words except real acronyms (NASA, SpaceX).

### Constructions
- **No "not X but Y" / "not just X" / "it's not about X, it's about Y" / "more than just".**
  Bad: *Not one outpost, a chain of them.*
  Good: *It won't be one building. More like a chain of small outposts.*
- **No rule-of-three lists.** "X, Y and Z" is the default cadence of generated text. Use one strong noun or two items.
- **No inflation.** "first time in history", "never before seen", "unprecedented", "pivotal", "landmark", "groundbreaking", "game-changing", "revolutionary", "iconic", "historic". State the fact; the viewer feels the size themselves.
  Good: *The whole rocket made it home, and nobody has ever done that before.*
- **No stock openers.** "In a world where…", "Imagine…", "Picture this…", "Here's the thing…", "Let's dive in…", "But wait…".
- **No fake suspense questions.** "The result?", "So what does that mean?", "Why does this matter?". Throwaway question marks in narration read as ad copy.
- **No hedging.** "arguably", "it could be said", "some might say", "it is worth noting". Say it or cut it.
- **No recap endings.** "In conclusion", "ultimately", "at the end of the day", "and that's what makes it all worth it".
- **No stock verbs/adjectives.** "serves as", "stands as", "marks a", "showcases", "underscores", "ushers in", "paves the way", "unleash", "harness", "elevate", "delve", "vibrant", "bustling", "meticulous", "seamless", "tapestry", "testament", "journey", "realm".

### Structure
- **Every line must pick up the line before it.** Write one continuous spoken paragraph first, then split it. A line that starts a brand-new topic is an error.
- **Linkage test (automatic in `linter.py`):** a line is linked if it starts with a refer-back word (that, this, it, they, and, but, so, the, what…) **or** shares a content word **or** shares an anaphoric word (there, it, that, one…) with the previous line.
- **Humans talk less than writers think.** Budget: 100–140 words for a 70–90 s film. Target ~3.2 words per second spoken. If a picture can say it, the narrator does not.
- **One fact per sentence.** Hard limit: 24 words a sentence, two numbers a line.
- **Vary rhythm.** Some sentences are four words. Some run longer. Average 8–14 words, standard deviation above 2.
- **Starting with And, But or So is good.** It is how people talk.
- **Child-level words.** "get it all there", "place to stay", "came home", "caught a falling rocket". No "lunar architecture", "in-space infrastructure", "capability".

## Worked example: v1 script vs v4 script

| v1 (rejected) | v4 (film: The Moon Gets a Blueprint) | Why |
|---|---|---|
| "Meanwhile, NASA's Moon Base plan, released Thursday, is not one outpost. It's a chain of sites across the lunar surface — island chains, the agency calls them." | "They want to build a base on the Moon. It won't be one building. More like a chain of small outposts, spread across the surface. NASA calls them island chains." | em dash gone, "not X" gone, short sentences, "They" links to NASA |
| "Crews are slated to land in twenty twenty-eight. The blueprint is already on paper." | "And astronauts are meant to land in twenty twenty-eight. On Tuesday, the ship came back to the tower too. The whole rocket made it home, and nobody has ever done that before." | "slated" → "meant to", new fact after the catch, "And" links, "it home" echoes the hook |
| "Phase one calls for twenty-five launches, twenty-one landings, and about four thousand kilograms of cargo." | "Getting it all there takes eighty-one launches." | one number a child can hold; "there" links back to the Moon |
| "Apollo left footprints. This time, we're building a place to stay." (alone) | "So Apollo left footprints. This time, we're building a place to stay." | "So" makes the closing turn follow from the rocket coming home |

## Checklist before recording

1. Read it aloud in one breath per sentence. If you stumble, a narrator will too.
2. `python scripts/linter.py script.json` → PASS (zero errors).
3. Check the numbers: at most two per line, each verified with a source in `research/`.
4. Check each line against the picture: **new line, new image.** A line with no visual change is a dead beat.
5. Cut 10 more words. Then record.

---

## Performance layer (added 23 Dec 2026)

The words carry the feeling first. The voice direction is a nudge, not a rescue. Research and sources: `research/x-skills-audit-2026-12-23.md` §4-5 and `research/2026-12-24-cinema-grade/02-voice-local-tts.md`.

**Engine policy (owner decision, 24 Dec 2026): VoxCPM2 only.** No Qwen3-TTS, IndexTTS, Chatterbox, ZONOS3-Mini, KittenTTS2 or other TTS fallback. Quality comes from direction, the clone reference, 3-5 takes on key lines, ultimate cloning when needed and dialogue post.

### Who is talking

Pick one person and one listener before writing. Default for Contact Sheet explainers: **the smart friend at the kitchen table, slightly annoyed he has to explain this, still finding it a little funny.** Not an announcer, not a TED speaker, not a customer-service bot. Never angry on every line; never hyped.

### VoxCPM2 style control (wired per project through `delivery.style`)

VoxCPM2 controllable voice cloning keeps the reference timbre (`reference_wav_path`) and takes a natural-language style tag in parentheses at the very start of the text. The tag is not spoken.

```text
(dry, deadpan, talking quietly to one person) They pay for the power they use.
```

- Official examples: `(slightly faster, cheerful tone)`, `(speaking slowly with a whispering, mysterious tone)`, `(speaking very fast, bright and full)`.
- Caller change in `<project>/audio/tts.py`: when `delivery.style` exists, pass `text=f"({style}) {line['text']}"`; keep the clean text for captions/SRT. Do this per project; Film 001 stays frozen.
- Results vary between runs: generate **3-5 takes** for the hook, the turn, a number line and the landing; change one thing at a time (seed or close tag variant); pick by ear and by measured words per second / pauses.
- The words and punctuation must carry the emotion; tags can be subtle (testers found happy came through, sad less so).
- **Ultimate cloning:** optional, from a directed scratch read as the reference, when style tags are not enough nuance. One reference per film; keep `narrator-discovery` as default.
- Non-verbal tags for breaths, laughter or hesitation: only as an experiment, never as default.
- **Dialogue post:** clean edit, breaths kept where they mean something, one room tone under the film, `voice_chain()`, voice 8-11 dB over the ducked bed, duck the bed only 2-4 dB in 1-4 kHz during speech.
- Full workflow and take selection: `skills/voice-performance/SKILL.md`.

### Five-part direction

Keep only the two or three parts the line needs:

| Part | Question | Example |
|---|---|---|
| Situation | Who are you talking to, where? | "at the kitchen table, explaining a bill to a friend" |
| Intent | What are you trying to do? | "correct a rumour", "let them in on a secret" |
| Emotion + intensity | Which feeling, how strong? | "dry, mildly annoyed, not shouting" |
| Rhythm + emphasis | Pace, pauses, which word lands? | "slow down before the number; land hard on 'still there'" |
| Physical state | What does the body sound like? | "tired but sure", "barely suppressing a laugh" |

### Tone recipes

| Tone | Write it like | Style tag to test |
|---|---|---|
| Curious hook | A real question aimed at "you"; answer next line | `(curious, direct, like you're asking a friend a question)` |
| Wry / funny | Deadpan understatement, one absurd concrete detail, stop before explaining the joke; no exclamation marks | `(flat, deadpan, almost amused, talking to one person)` |
| Angry / annoyed | Short clipped sentences, hard nouns, quiet volume, one beat only | `(clipped, tense, quiet anger, not shouting)` |
| Calm explanatory | Short sentences, pause after the point, one number at a time | `(patient, clear, explaining something simple to a friend)` |
| Landing / payoff | Slow down, drop pitch slightly, let the last phrase sit | `(calm, honest, slower on the last words)` |

### Script fields

Each line in `script.json` can carry a `delivery` object:

```json
{
  "id": "L2",
  "text": "Well, partly. AI runs in data centers, and data centers use a huge amount of power.",
  "delivery": {
    "style": "dry, correcting a rumour, slightly amused",
    "emphasis": "huge",
    "pace": "normal, small pause after 'Well, partly'"
  }
}
```

`tts.py` prepends `({style}) ` to the spoken text when `delivery.style` is present. Keep the text itself clean for the SRT and captions.

### Humanizer patterns added on edit (from blader/humanizer, MIT)

The linter already bans dashes, "not X but Y", "not just", inflation, stock openers, fake suspense questions, recap connectives and hedging. Also cut:

- **One-line dramatic closers / fragments:** "A promise." "That's the real win." "No hacks."
- **Fake-deep sayings:** "At its core", "what really matters", "the currency of".
- **Staged run-up:** "Here's what you need to know", "The part nobody tells you".
- **Forced triads:** three items only when they are three real things.
- **Repeated sentence openings:** three lines starting with "It..." in a row.
- **Inflated significance:** "watershed", "milestone", "a new era".
- **Shallow -ing phrases:** "highlighting", "underscoring" with no real consequence.
- **Borrowed authority:** "Experts say" without a name and what they said.
- **Chatbot residue:** "Great question", "I hope this helps", "Want me to go deeper?" in standalone writing.

See `skills/script-anti-slop/SKILL.md` and `docs/08-research-and-visual-anti-slop.md`.

---

## 2026-12-25 reference-study update: one narrator, measured envelope, tiered gates

Sources: `research/2026-12-24-reference-study/` studies 02, 05, 08 and audit round 3; summary in [`09-zack-format-bible.md`](09-zack-format-bible.md) §2. Tags: `[measured]` from those studies; `[proposal]` house gate; `[unverified]` needs listening.

### What is superseded from the Performance layer

- **Per-line style prompts and `delivery.style` (11 different prompts, 73 unique style words in old Film 003) are out.** In VoxCPM2 `(style)` is ordinary prepended text tokens, not a parser; effects are confounded with nondeterminism (n=1 per condition). Use **one style setting for the whole film**: none or the identical short neutral tag on every line. Put rhythm into punctuation and sentence shaping. Remove `delivery` style/emphasis/pace fields from `script.json`; direction notes stay outside TTS `[measured/inspected/interpretation]`.
- **A fixed seed does not reproduce a voice or a take.** Same text, anchor, style and seed twice gave 4.16 vs 4.00 s, waveform corr 0.488; fresh-process repeats diverged (corr 0.847, range 13.7 vs 4.5 semitone, voiced 36.4% vs 13.1%). Every call is a stochastic draw. Use a **fixed seed list applied in the same order to every line** (3 takes per line; 10 lines = 30 calls, about 8 to 20 min on the RTX 3060 at 15 to 39 s per call) `[measured]`.
- **Old per-line all-band gates are withdrawn.** "Every line inside every p10 to p90 band" passes only about 7% even for reference-distributed lines. Use Tier 1 hard per take, Tier 2 soft diagnostics/ranking, Tier 3 film-level gates below `[measured; 08]`.
- **Old anchor `narrator-discovery/reference.wav` fails:** 9.37 s, 24.6% voiced (08 trim 24.8%), phrase IQR 7.15 semitone, drift 99 to 226 Hz, unrelated moon story, unknown provenance `[measured]`. Do not reuse it.
- **Pitch-blind take picking is out.** Old `tts_pick.py` chose a 0%-voiced take for L4, 269 Hz for L8 and 90 Hz for L10 while in-band takes existed; its "0 to 0.32 s alignment error" was an artefact of `align_pauses` `[measured]`.
- **Sparse narration and the old house timing notes are superseded for this format.** 2026 speech density is 0.984, pace 2.84 words/s (p10 to p90 2.67 to 3.10), longest pause per clip median 0.57 s (only 1/24 clips over 0.8 s). No 1+ s holes, no 7 s tail. Old Film 003: density 0.753, inter-line gaps 1.17 to 1.42 s, lead 1.15 s, tail 7.0 s. The "100 to 140 words for 70 to 90 s" and 40 to 50% voiceless budget remain for longer films, not for the 45 s 2026 clone `[measured]`.
- **One narrator is the target.** The measured 2026 envelope is a distribution across 24 narrated clips; "one narrator" is an interpretation, not an identity measurement, and no speaker embedding is installed. Per-film consistency should be tighter than between-episode spread (clip-median IQR 3.27 semitone) `[measured/interpretation]`.

### Measured 2026 envelope (n=24)

| Feature | p10 | Median | p90 |
|---|---:|---:|---:|
| f0 median (Hz) | 125.9 | 154.2 | 175.4 |
| f0 range, clip (semitone) | 13.82 | 15.57 | 18.40 |
| f0 std, clip (semitone) | 5.40 | 5.96 | 6.98 |
| f0 range, matched sentence | 7.83 | 12.62 | 16.11 |
| f0 std, matched sentence | 3.80 | 5.19 | 6.28 |
| Pace (words/s) | 2.67 | 2.84 | 3.10 |
| RMS dynamics (dB) | 12.59 | 14.20 | 16.47 |
| Pauses 0.25 s or more per s | 0.188 | 0.261 | 0.311 |
| Longest pause per clip (s) | 0.44 | 0.57 | 0.72 |
| Speech density | 0.977 | 0.984 | 0.988 |

Also `[measured]`: statements fall -2.20 semitone at the last word (61.9% fall at least 1 semitone); number sentences fall -4.82 (83.3%); numbers lift +3.28 semitone and run 0.427 s; "you/your" lifts +2.70 semitone; final word lengthens 1.40x; function words stay short (0.238 s). Negation is not punched (rare, mild). Pauses sit at commas (median 0.36 s) and sentence ends (0.40 s), with the longest pauses at turns. Target read: mid-pitch, forward-driving, about 12.6 semitone movement inside a 6 s sentence, about 14 dB dynamics, wall-to-wall. "Calm, dry, measured" and "flat like reading a document" push away from the measured target `[interpretation]`.

### Old Film 003 failure evidence (cautionary)

- Only **3/10** measurable chosen lines inside the f0 band (5 below, 2 above); L4 has 0% voiced f0. Chosen medians span **18.91 semitone** (90.3 to 269.2 Hz); 0/10 reach the whole-clip p10 for range or std; median range 8.28 vs 12.62, std 3.17 vs 5.19 `[measured]`.
- All 33 takes: 7/30 measurable in band; **76.7% outliers (23/30)**; 3 null/0% voiced; within-line seed spread median 5.9 semitone, max 19.46 `[measured]`.
- Numbers were not lifted (+0.50 semitone, -2.55 dB); endings weak (-0.85 semitone median, 37.5% fall); L6 pace 2.19; film density 0.753; old energy pause rate 0.171/s below target `[measured]`.

### Anchor and protocol

1. **Anchor first: clean, consented human recording.** 6 to 30 s (8 to 20 s recommended), one speaker, no music/SFX/other voices, quiet treated room, mic 15 to 20 cm, 48 kHz mono WAV, natural steady voice, unrelated neutral text (2 to 4 declaratives, about 30 to 45 words, not the script), peak about -3 dBFS, keep raw master, store transcript + `CONSENT.md` + SHA-256. No impersonation of Zack D. Films or any real person `[proposal]`.
2. **Anchor gate (all):** A1 duration 6 to 30 s, single speaker, human listen, consent; A2 no null f0 and voiced 30% or more (warn/listen below 50%); A3 2 s non-overlapping phrase-median f0 IQR 5.0 semitone or less over at least 3 valid 2 s blocks (at least 4 voiced frames per block; if fewer than 3 blocks, record longer) and phrase-median span 10 semitone or less; A4 no internal gap over 0.8 s (speech median -25 dB, 0.18 s or more); A5 ASR transcript 95% or better; A6 consent/rights sidecar; A7 human listen mandatory. **Mean voicing probability is diagnostic only; do not gate it** (the only proxy anchor that produced in-band output had 0.027). Thresholds are provisional until the first clean human anchor is measured; the TTS-derived proxy splice is a pass example only, not shippable `[proposal]`.
3. **Fixed factors:** frozen anchor, one style, `cfg_value=2.0`, `inference_timesteps=20`, `normalize=True`, `denoise=False`, `retry_badcase=True` (max 3, ratio 8.0). Never change per line.
4. **Gate then rank:** discard Tier 1 failures. Among Tier 1 passes, rank by the declared weighted prosody distance from 08 §4.3 (f0 median vs 149.3 Hz, range vs 12.62, std vs 5.19, wps vs 2.84, dynamics vs 14.2; log components). Tie-break lower f0 deviation, lower wps deviation, fixed seed order. Do not rank by MFCC "anchor similarity" (not a speaker ID).
5. **Rerolls:** if a line has no Tier 1 pass, one whole-session reroll with the next seed block; **maximum 2 whole-session rerolls**; then only punctuation/text shaping or replacing/re-recording the anchor. Never tweak per-line style or anchor; escalate to human decision.
6. **Cache and long form:** prompt cache exists on `model.tts_model` and reuse is equivalent (corr 0.9999997) but saves about 0.3 s/call; merge chaining failed on the old anchor; combined reference + continuation + transcript worked once on the proxy anchor (3.66 words/s, too fast); one-call full script untested. Adopt any alternative only if gates stay identical and a 5-line test passes `[measured/unverified]`.
7. **Stop only when:** every line has a Tier 1 pass; Tier 3 film gates pass or deviations are documented and accepted; mandatory human A/B against the anchor and full-film listen pass. Re-measure the dry voice stem after post.

### Tiered gates

**Tier 1, hard per take** `[proposal; 08 §4.2]`: no null f0 and voiced 15% or more (warn below 30%); f0 median 110 to 205 Hz; wps 2.4 to 3.8; max internal pause 0.90 s or less (warn over 0.72 s) and 0 unpunctuated mid-clause pauses over 0.40 s; ASR content 95% or better after number-format normalisation (flag PJM/proper nouns); dynamics not gated per line (report, flag over 22 or under 8 dB).

**Tier 2, soft per line** (ranked, not rejection): f0 median 121.6 to 200.2 Hz (stronger target 125.9 to 175.4); range 7.83 to 16.11 semitone; std 3.80 to 6.28; wps 2.67 to 3.10; dynamics 12.6 to 16.5 dB; voiced 30% or more.

**Tier 3, film level** `[proposal; 08 §4.2]`: film median f0 125.9 to 175.4 Hz and at least 70% of lines inside 121.6 to 200.2; film median range 10.0 to 17.0 and std 3.8 to 6.3, at least 60% of lines inside matched bands; film median wps 2.67 to 3.10; film median dynamics 12.6 to 16.5 dB, at least 60% in band; chosen-line f0 median spread 5.0 semitone or less hard (3.0 target); word-gap pause rate 0.19 to 0.31/s soft (hard 0.10 to 0.45), max 0.90 s hard, spurious pauses 0 target (1 warn, 2 fail); assembly gaps 0.8 s or less except 1 to 2 storyboarded beats, density 0.90 or more (target 0.95); statement endings median -2.0 or lower, fall at least 1 semitone in 55% or more, rise in 25% or less (n of 5 or more statements); number endings median -3.0 or lower, fall at least 1 semitone in 60% or more (n of 3 or more number sentences); number emphasis mean f0 +2.0 or more, RMS -1.0 dB or more, duration 1.15x line mean (5 or more number tokens, 2 or more number lines); final-word lengthening median 1.25x or more (n of 6 or more sentences). Pause metrics: use ASR word gaps for corpus comparison; energy detector (speech median -25 dB, 0.18 s or more) is a secondary raw-take check only.

### Mandatory human audition

No metric signs off a narrator. A human must A/B each line against the anchor and hear the whole film: same person, naturalness, artefacts, breathiness, accent, perceived pitch of high-f0 takes, number and name pronunciation ("$28.92", "$337.83", "$29.4B", "PJM"). Record the sign-off. The old Film 003 is the warning: metrics-only selection shipped a 0%-voiced line and 18.9 semitone spread. Full protocol and Film 003 timing: [`09-zack-format-bible.md`](09-zack-format-bible.md) §2 and [`05-synthesis-film003-rebuild-spec.md`](../research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md) §5.
