---
name: voice-performance
description: Direct VoxCPM2 narration like a voice actor: one persona, per-line delivery notes, controllable style tags, multiple takes for key lines, and take selection by ear and measurement.
---

# Voice performance (VoxCPM2, local)

Use after the script passes `human-dialogue-pass` and before the timeline and shots are locked.

## 1. Pick one persona and one listener

Write it in the brief in one sentence. Default for Contact Sheet explainers:

> The smart friend at the kitchen table, slightly annoyed he has to explain this, still finding it a little funny. Talking to one person, not an audience.

No announcer voice. No TED cadence. No customer-service politeness. No sustained anger.

## 2. Write the feeling into the words first

- **Curious:** a real question to "you", answer in the next line.
- **Wry / funny:** deadpan understatement, one concrete absurd detail, stop before explaining the joke. No exclamation marks.
- **Angry / annoyed:** short clipped sentences, hard nouns, quiet volume, one beat only.
- **Calm explaining:** short sentences, pause after the point, one number at a time.
- **Landing:** slow down, drop pitch slightly, let the last words sit.

If the line is not funny or angry on the page, a voice tag will not fix it.

## 3. Five-part delivery note (keep only what matters)

| Part | Question | Example |
|---|---|---|
| Situation | Who are you talking to, where? | "explaining a bill to a friend at the kitchen table" |
| Intent | What are you trying to do? | "correct a rumour" |
| Emotion + intensity | Which feeling, how strong? | "dry, mildly annoyed, not shouting" |
| Rhythm + emphasis | Pace, pauses, which word lands? | "slow down before the number; land hard on 'still there'" |
| Physical state | What does the body sound like? | "tired but sure" |

Put the short version in `script.json`:

```json
"delivery": {
  "style": "dry, correcting a rumour, slightly amused",
  "emphasis": "huge",
  "pace": "small pause after 'Well, partly'"
}
```

## 4. VoxCPM2 style control

VoxCPM2 controllable cloning keeps the reference timbre and takes a natural-language tag in parentheses at the very start of the text. The tag is not read aloud.

```python
model.generate(
    text="(dry, correcting a rumour, slightly amused) Well, partly. AI runs in data centers.",
    reference_wav_path=ref,
    cfg_value=2.0,
    inference_timesteps=20,
    seed=1001,
)
```

- Caller change needed in `<project>/audio/tts.py`: if `line.get("delivery", {}).get("style")`, pass `text=f"({style}) {line['text']}"`; keep the clean `line["text"]` for captions/SRT/report.
- The repository's Film 001 `tts.py` does not do this yet. Add it per project, do not edit the frozen Film 001 project.
- Tags are hints. Results vary between runs and seeds. Tester reports: happy/excited comes through; sad is subtle. Try 1-3 takes for the hook, the turn and the landing.
- Non-verbal tags (breaths, laughs, hesitation): only as a deliberate test, one line at a time, never default.

## 5. Take selection

For every key line (hook, turn, number, landing):

1. Generate 2-3 takes: same tag, different seed (or a close variant of the tag).
2. Listen to all takes back to back.
3. Measure: words per second (`words / duration`), pause positions and lengths (`audio/analyze_voice.py`), RMS.
4. Reject: clipped start/end, rushed >3.6 words/s, wrong number reading, flat pitch across a question, dead air >0.55 s.
5. Keep the take that sounds like the persona, not the take that is technically cleanest.
6. Record the chosen seed and a one-line reason in `audio/tts-report.json`.

Optional second opinion: `skills/vendor/earshot` (MIT) provides `describe`, `timeline`, `compare`, `ab`, `critique` when the audio env is installed at `projects/remotion/.tts/earshot/.venv`.

## 6. Full take sheet

For every line write a row in the brief: id, spoken text, style tag, emphasis, intended pace, key pause. Then build the timeline from the chosen takes, not from the draft.

### Film 002 working delivery sheet (23 Dec 2026, not yet recorded)

Script (working title "Your power bill is paying for AI."):

1. "Do you know why your electricity bill is going up right now? It's because of AI."
   - Style: `(curious and direct, like you're asking a friend a real question, then flat and certain)`
   - Pause: after "right now?", then land "It's because of AI" with no rush.
2. "Well, partly. AI runs in data centers, and data centers use a huge amount of power."
   - Style: `(dry, correcting a rumour, slightly amused)`
   - Emphasis: "huge"; small pause after "Well, partly."
3. "They pay for the power they use. So why does your bill go up?"
   - Style: `(matter of fact, then a genuine question)`
   - Pause: before "So why".
4. "Because the power company has to be ready for them. All the time."
   - Style: `(patient, explaining, slower on the last three words)`
   - Emphasis: "All the time."
5. "It pays power plants to sit ready. It builds bigger lines to reach them. Then it adds that cost to everyone's bill on the grid. Including yours."
   - Style: `(calm, listing real things, then lower and slower on 'Including yours')`
   - Pause: before "Then" and before "Including yours."
6. "America's biggest grid is called PJM. It covers 13 states and Washington DC."
   - Style: `(neither proud nor smug, just factual)`
   - Numbers as words in TTS: "thirteen".
7. "In 2024, the price of reserving power was twenty-nine dollars a megawatt-day."
   - Style: `(flat, measured, like reading a number from a document)`
   - Pause: tiny after "In 2024,".
8. "The latest auction? Three hundred and thirty-eight."
   - Style: `(dry, a small pause after 'auction', land on the number without excitement)`
   - Pause: 0.3 s before "Three hundred and thirty-eight."
9. "PJM's independent monitor says data centers added about twenty-nine billion dollars to that cost across four auctions."
   - Style: `(careful, emphasising that this is an estimate by someone else)`
   - Emphasis: "independent monitor", "about".
10. "So this month, Congress passed a law to make new data centers pay for their own grid upgrades. The costs already in your bill? Still there."
   - Style: `(matter of fact for the first sentence; then flat, almost amused, slower on 'Still there')`
   - Pause: 0.35 s before "The costs"; 0.25 s after "bill?"; land "Still there."
11. "AI isn't the only reason your bill is rising. But it's part of it now. And you're paying for it every month."
   - Style: `(calm, honest, slower on the last words)`
   - Emphasis: "part of it now"; final words slow and quiet.

All numbers are written out as words for VoxCPM2. Do not add unverified numbers. The claim ledger and counter-case live in the project brief; the last line must stay honest ("part of it now").

## 7. Report

Line id, spoken text, style tag, seed, duration, words/s, pauses, chosen/ rejected takes, one-line reason. Keep it in `audio/tts-report.json` and the brief.
