# 01 — Story and direction

Use this for the story and directorial pass before shot code. The format spine is in [`18-new-film-playbook.md`](18-new-film-playbook.md); the scene gate is in [`19-scene-by-scene-review.md`](19-scene-by-scene-review.md); the short-form skill is `skills/ordinary-mystery-short/SKILL.md`.

## The one idea

Write the whole film first as **two sentences**:

1. The ordinary thing and the strange behaviour the viewer sees first.
2. The true mechanism that explains it and what changes in the viewer's understanding.

If those two sentences do not carry a surprise, fix the idea before writing lines.

## Lane

> **An ordinary thing, behaving strangely — and the true reason why.**

- A familiar object or experience the viewer can picture from the title.
- A built-in contradiction or odd detail.
- One physical mechanism, revealed late.
- Source-backed, warm, editorial, hand-coded. Not a policy or estimate chain; those belong to a separate format.

## Format spine (45–55 seconds)

| Beat | Time (approx) | Job |
|---|---|---|
| Oddity | 0–3 s | Show the ordinary thing doing the strange thing. Concrete image in the first 1–2 s. No channel intro, no title card. |
| Wrong assumption | 3–8 s | Voice the viewer's likely guess. Do not answer yet. |
| Mechanism | 8–~40 s | 3–5 visual stages showing the real cause. One step per line; every line changes the picture. |
| Reveal | final 10–15 s | Pay off the true reason. No new sub-topic. |
| Loop/button | last 1–2 s | Return to the opening image and reframe the first line. No CTA, no fade to black. |

- At most 2 questions in the script.
- Roughly 150–190 spoken words for 45–55 seconds with a human narrator.
- `runtime_sec - reveal_start_sec` must be between 10 and 15 seconds; preflight enforces this.
- No policy/estimate chain and no legal caveat in this lane.

## Director's pass

Before shot code for each scene, write a short scene contract in `review/scene-XX-<slug>/NOTES.md` or the project timeline:

- **Controlling idea:** what this scene makes the viewer understand or feel.
- **POV and lens:** whose view, what focal length and height, why.
- **Blocking:** where the subject is, where the motion goes, what the camera reveals.
- **Three frames:** first frame, hardest middle frame, last frame (composition and legibility).
- **Key / fill / colour script:** where the light comes from and whether the colour state shifts meaning.
- **Sound:** what the scene adds to the music bed, ambience and picture-anchored cues.
- **Transition:** what the previous scene hands off and what the next scene expects.
- **Claim guard:** which ledger claim is on screen, and what must not be implied.

Keep the director's intent in the brief or project notes. Craft modules are chosen by subject and need: `feel.ts` + `motionPost.ts` are the default kit; `weather.ts` only when atmosphere matters; `placeDressing.ts` for place builds. See `docs/21-craft-rules.md`.

## Story anti-slop checks

- Cold-open on the oddity, not on a question stack or a channel promise.
- Each line should add a new fact, image or turn. Cut lines that only restate the title.
- Prefer concrete nouns and active verbs; cut inflation phrases and stock transitions.
- No rule-of-three padding, no "not X but Y" constructions, no em/en dash punctuation, no recap endings.
- Run `scripts/linter.py` on the finished script and read it aloud before recording.
- Use `skills/human-dialogue-pass` and `skills/natural-talk-pass` when the owner asks for a more conversational read.

## Where to go next

- Script structure and captions: `docs/03-visual-language.md`
- Voice and recording: `docs/02-human-voice-style-guide.md`, `skills/voice-direction`
- Scene review: `docs/19-scene-by-scene-review.md`
