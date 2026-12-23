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

## Additions from the skills audit (23 Dec 2026)

Expanded checklist and scorecard: `docs/08-research-and-visual-anti-slop.md` §3-5.

### Frame checks
- Frame 0 is lit, moving and readable at 320 px (shrink the still to 180x320 and look).
- Text overlap: no text block touches another, leaves the 9:16 safe area, or sits on busy detail without a scrim.
- Fixed camera names (hero / wide / detail / away / motion) if a browser preview is used; compare the same shots after every change.
- Reference beside the frame: lay the camera still next to a real reference (photo or film still) and fix the biggest difference. Never paste or copy the reference.
- Hero object is lit 3D, not flat clip art. Show the physical referent of the line.

### Content checks
- Every number, name, date and logo on screen is in the claim ledger (`skills/research-fact-ledger`). No invented documents, maps, logos or quotes.
- No glowing brains, robots, circuit-board AI imagery, binary rain, frosted cards, HUDs, odometers, stock-photo collages.
- The visual explains the same thing the line says; a child can say what is happening without the voice.
- The key noun of the line is visible, and the visible change lands on the key word.

### Dialogue, audio and research checks
- Script ran `human-dialogue-pass` + `script-anti-slop` + linter PASS.
- Voice persona consistent; pace and pauses vary; no monotone read; style tags present per line (see `skills/voice-performance`).
- No whoosh on every cut; music resolves on the last image.
- Sync on the encoded MP4: cue onsets within 0 to +1 frame; loudness and true peak measured on the decoded file, not the WAV.
- Counter-case acknowledged in the film, description or pinned comment.
- Fresh reviewer who did not build the shot; corrections in four fields: where / what is wrong / what changes / what stays fixed. Blind A/B for look changes.

### Review order
Facts, story, readability, timing, visual detail. Never detail first. Max two fix rounds per shot, then re-audit.
