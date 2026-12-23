---
name: anti-slop-audit
description: Art-director pass over shot stills before render. Checks every frame against the banned-design list, story clarity, focal point, text legibility and film quality.
---

# Anti-slop audit

Run on a contact sheet of every shot (start, middle, key beat, end), then on full-res stills of anything doubtful.

## Banned devices (any hit = fix)
- Giant ALL-CAPS condensed headline; gradient-filled text; tracked ALL-CAPS overlines; eyebrow labels above headings.
- HUD chips, reticles, corner brackets, leader lines, "telemetry" micro-labels.
- Frosted glass cards, rounded panels, icon grids, stat cards, odometer/count-up numbers, neon 3D bars, glowing floors.
- More than one accent colour; accent used on everything; neon cast.
- Outlined/plated captions; captions over busy detail without a scrim; text outside safe area (top 150 px, bottom 300 px at 1080×1920).
- More than 8 words on screen at once (captions count).
- Motion: 3-frame snaps, slams, bounces, flash frames, static holds, hand-held float (check sequence, not one still).

## Five questions per shot
1. Would a child say what is happening here without the voice?
2. Is there one clear focal point, and is it where the line's key word lands?
3. Does the frame look like a film still (light, atmosphere, depth) rather than a slide or UI?
4. Is the type quiet, legible at phone size, and no larger than it needs to be?
5. Is there anything that reads as generic AI output?

## Output
A table: shot · verdict (PASS/FIX) · issues numbered by severity · the exact file and change. Max two fix rounds per shot, then re-audit. Record the final verdicts in `qa/audit.md`.
