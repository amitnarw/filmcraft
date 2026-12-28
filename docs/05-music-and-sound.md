# 05 — Music and sound

Sound is a blocking human-audition gate, not a final polish. New films use licensed or recorded music, ambience and foley with a complete licence ledger; no AI audio and no synth-only bed by default.

Canonical workflow docs: [`20-music-selection-and-review.md`](20-music-selection-and-review.md) and [`21-craft-rules.md`](21-craft-rules.md).

## Music selection pack

Before scenes are built, prepare **3–5 licensed candidates** (normally 3: editor's pick + 2 alternatives):

- Candidate tracks must allow commercial use/YouTube monetisation (CC-BY 4.0, CC0, public domain, commissioned/recorded); log every candidate in `audio/music-candidates/candidate-licence-ledger.csv`.
- Give the exact source section for each candidate (start–end seconds, edit/crossfade points, how it maps to the film beats).
- Make one level-matched 25–35 s audition demo per candidate in film order (opening + reveal-to-tail) and optional voice-less mockups.
- Include a short recommendation note and `PLAYLIST.md` with exact timecodes and attribution text.
- The owner listens on laptop, earbuds and phone and records the choice in `audio/music-candidates/OWNER-CHOICE.md`. Only the chosen track moves into the final `sound-licence-ledger.csv` and published credits. Do not lock music into final stems before this choice.

## Ambience and foley

- Use recorded or licensed ambience and foley; avoid hiss, static, rumble and a constant noise-floor bed.
- Every final asset gets a row in `sound-licence-ledger.csv`: source URL, creator, licence, commercial-use flag, attribution text, downloaded date and usage.
- Keep stems separated (dialogue / music / ambience / effects) so the final mix can be rebuilt.
- Use `audio/review/cues.json` for picture-anchored cues. Run `scripts/sound_craft.py --cues audio/review/cues.json --json audio/review/sound_craft.json`.
- Advisory sound-craft checks: cue onsets 0..+1 frame late (never early), repeated cue kinds rotate takes, hits sit 3–6 dB over the bed. Starting values only; the ear decides.

## Mix targets

- Integrated loudness: **−14 LUFS ±1** on the decoded delivery.
- True peak: **≤ −1 dBTP** on the decoded delivery.
- Keep the narration clearly on top; duck only the speech band (roughly 2–4 dB in 1–4 kHz during speech) rather than pumping the whole spectrum.
- Let music tails and ambience cross the loop seam; no abrupt cut or fade-to-black at the end.
- The selected music track should resolve on the last image; loops are designed, not accidental.

## Audio master gate

`scripts/audio_master.py` runs automatically from `scripts/finish.py` whenever `--audio` is supplied:

1. Extract the mix at 48 kHz/24-bit.
2. Two-pass `loudnorm` toward −14 LUFS / working ceiling starting at −1.5 dBTP.
3. Encode one AAC candidate (video copied) and measure the decoded file.
4. Replace the delivery atomically only when `|LUFS + 14| ≤ 1` and true peak ≤ −1 dBTP; otherwise lower the ceiling and retry up to the bounded limit.
5. If no candidate passes, keep the delivery playable with the original audio where possible, report `applied: false`, and exit non-zero.

Save the passing report to `audio/review/audio_master.json` (copy the `audioMaster` block from the finish report or run `audio_master.py --json`). Preflight checks `applied: true`, LUFS −15..−13, true peak ≤ −1.0 and attempts ≥ 1.

## Audition and sign-off

Every stem and the full mix is auditioned by a human on phone speaker, earbuds and laptop. Record scores (1–10, each ≥ 7) and the owner sign-off in the brief. No numeric check replaces listening.
