# 00 — Principles

Short, firm rules. Everything else in this folder exists to enforce them.

## What we are making
A short film a stranger watches to the end and then shows someone else. Not a "content piece", not a deck, not a dashboard. The test for every frame, every line and every sound: *would this survive in a cinema?*

## The ten rules

1. **The wheel exists. Find it before you build a wheel.**
   Before designing a workflow, survey what shipped on X and GitHub in 2026. Adopt the best skill or repo, put it in `skills/vendor/`, credit it, and build only the missing driver. Current list: `docs/06-tools-landscape-2026.md`.

2. **No generated pixels, ever.**
   No AI image or video tools. All picture is hand-coded 3D and type (Three.js in Remotion). This is a craft constraint, not a limitation: it is the only way we get deterministic, art-directed frames.

3. **No caps.**
   No fixed shot count, no word cap, no duration cap, no agent cap, no iteration cap, no resolution ceiling. The story decides. Add a shot if the film needs one. Hold the last frame if it breathes. Only platform limits (9:16, ≤ 3 min for Shorts) are real.

4. **Sparse narration, child-level words.**
   Viewers watch, they don't read. 100–140 words per 70–90 s film. One idea, one thread. If a picture can carry it, the voice stays quiet.

5. **Every line is a reply to the line before it.**
   Write one paragraph, split into lines. No line starts a new topic. Freeze it with `linter.py`.

6. **Pictures, not graphics.**
   If it looks like a dashboard (chips, cards, bars, counters, gradient words), it is wrong. A light on the Moon's surface beats a bar chart.

7. **Restraint is the luxury signal.**
   One type moment per beat. One accent colour. Slow camera glides with long ease-in-out. Quiet frames. The research stats behind this are in `docs/03-visual-language.md`.

8. **Finish every frame like film.**
   Halation, soft glow, print curve, three-zone grade, lens character, animated grain. The clean render is the negative; `scripts/finish.py` is the print.

9. **Sound is half the film.**
   Licensed orchestral score (Scott Buckley, CC-BY 4.0), edited to the beats. Custom-designed sub booms, risers and room tone, not game-pack SFX. Dialogue chain, 4–5 dB ducking, master to −14 LUFS / −1.2 dBTP.

10. **Look, name, change, verify.**
    Test the riskiest shot first. Make a workprint early. Inspect the first and last frame, every join, fast motion, small text. Check the delivered file by measurement and by eye.

## How the agents work (adopted from `make-the-film`)
- Write the whole film as **two sentences**: this happens, so that happens (what is different at the end).
- **Test the biggest doubt first** (for us: the booster catch and the ship catch reads, the 81 points of light read as 81 launches).
- Build a **workprint**: all shots, all sound, one clock, rough quality.
- Then **look, name what a viewer would miss or misread, change the cause, look again**.
- Finish with **measurement** (duration, loudness, peak, frame checks) and **by eye** (contact sheets from the delivered file).

## Directory contract for every project
```
<project>/
  script.json            locked script (linted)
  public/voice/raw/      VoxCPM2 takes + summary.json + pauses.json
  public/music/          licensed score
  public/mix.wav         final audio master
  src/timeline.ts        generated: shots + line timings from measured voice
  src/shots/             one file per shot
  audio/build-mix.py     music edit + cues + voice chain + duck + master
  out/raw/               clean render (1080x1920) and finished 2K + ProRes master
  out/thumb.jpg  out/publish.md  out/report.json
```
