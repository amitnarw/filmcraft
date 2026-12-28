---
name: voice-performance
description: "Use when directing a human narrator's performance and editing the approved voice track: natural delivery, emphasis by word order and punctuation, takes, breath and pause timing, caption/timeline conformance. Human narrator only; no synthetic voice."
---

# Voice performance

Direct the approved human narrator and edit the recorded voice for the film. For casting, consent and recording setup, see `skills/voice-direction`; style guide in `docs/02-human-voice-style-guide.md`.

## 1. Before the session

- Mark the script for speech: one spoken paragraph, natural pauses, stressed words where a number, name or turn matters.
- The linter and read-aloud should already pass. Cut anything the mouth trips over before the mic goes on.
- Decide the four target beats in writing: opening oddity, wrong-assumption turn, mechanism steps, reveal/loop landing. Keep the persona warm, curious, clear and lightly amused.

## 2. Performance direction

- Speak to one viewer, not an audience. Conversational energy, not announcer or sales pitch.
- Emphasise through word order, sentence length and punctuation. Do not stack per-word delivery tags in the script; direction is a note to the narrator.
- Vary pace and pauses with meaning: slow the reveal slightly, let the loop line land, keep mechanism lines moving.
- Keep the same voice, mic chain and tone across films. If a line sounds like a different person, re-record it.
- At most two questions; avoid repetitive rising-end cadence.

## 3. Taking and choosing

- Record several takes of the hook, the mechanism turn and the final landing line. Choose by ear on all three listening devices, not only waveform metrics.
- Keep raw takes; label selected takes in the project. No placeholder or synthetic voice in a final film.
- Remove clicks, rumble and hiss without flattening the voice; preserve natural breath and dynamics.

## 4. Edit and conform

- Cut only for breath and pacing; keep sentence meaning intact and claim wording unchanged. If a cut changes a claim, update the claim ledger/script or re-record.
- Keep the approved voice stem separate from music/ambience/foley stems.
- After the read is locked, conform caption timing and picture beats to it. Re-review only scenes whose timing changed materially.
- Run `scripts/linter.py` on the final stated script, then use `scripts/sound_craft.py` for cue timing if the voice includes picture-anchored effects.

## 5. Audition gate

- Score voice, music, ambience, foley and full mix 1-10 (each ≥ 7) on phone speaker, earbuds and laptop; record owner sign-off in `film-brief.json`.
- Final mix runs through `scripts/finish.py --audio ...` (default audio master gate: decoded −14 LUFS ±1, TP ≤ −1 dBTP). No bypass.
- If the owner asks for a more conversational read, apply `skills/natural-talk-pass` and `skills/human-dialogue-pass` before recording.
