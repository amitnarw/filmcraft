# Human voice: writing and dialogue style guide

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

The words carry the feeling first. The voice direction is a nudge, not a rescue. Research and sources: `research/x-skills-audit-2026-12-23.md` §4-5.

### Who is talking

Pick one person and one listener before writing. Default for Contact Sheet explainers: **the smart friend at the kitchen table, slightly annoyed he has to explain this, still finding it a little funny.** Not an announcer, not a TED speaker, not a customer-service bot. Never angry on every line; never hyped.

### VoxCPM2 style control (already available, not yet wired into `tts.py`)

VoxCPM2 controllable voice cloning keeps the reference timbre (`reference_wav_path`) and takes a natural-language style tag in parentheses at the very start of the text. The tag is not spoken.

```text
(dry, deadpan, talking quietly to one person) They pay for the power they use.
```

- Official examples: `(slightly faster, cheerful tone)`, `(speaking slowly with a whispering, mysterious tone)`, `(speaking very fast, bright and full)`.
- Results vary between runs: generate 1-3 takes for the hook and landing, pick by ear and by measured words per second / pauses.
- The words and punctuation must carry the emotion; tags can be subtle (testers found happy came through, sad less so).
- Non-verbal tags for breaths, laughter or hesitation: only as an experiment, never as default.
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
