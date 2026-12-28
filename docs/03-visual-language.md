# 03 — Visual language

The picture is hand-coded 3D and motion graphics (Three.js inside Remotion). The goal is a warm, editorial, source-backed Contact Sheet look with clear explanatory images and no default AI-shaped design.

Canonical implementation docs: [`21-craft-rules.md`](21-craft-rules.md); module reference in [`templates/threejs/README.md`](../templates/threejs/README.md).

## Anti-slop banned list

Checked on every still:

- No giant ALL-CAPS headline stacks, gradient words or tracked overline labels.
- No HUD chips, frosted-glass cards, neon bars, odometer counters or fake telemetry panels.
- No generic stock-3D glossy blobs or asset-flip scenes with no explanatory job.
- No default fonts that read as a template; use the locked project type kit.
- No visual element that implies a claim the ledger does not support.

In-world explanatory graphics, labels and the continuous caption track are part of the format. They must feel drawn from the film's world, not pasted from a dashboard.

## Global kit (lock before scenes)

- Palette and grade state(s), tied to meaning rather than decoration.
- Type system for captions, labels and any title/date text.
- Caption position, size presets and safe zone (checked at 360 px width).
- Label/callout grammar: anchor, leader line, offset/side preference, collision limits.
- `cs.` / amber-dot motif usage and one silent visual wink.
- Loop rule: first and last frame share composition, light and motion direction.

## Visual wink and motif

- Exactly one visual wink per film: 0.5–1.5 seconds, silent, deadpan, PG, tied to the mechanism, claim-safe.
- Recurring house motif: the burnt-amber dot from the `cs.` mark behaves like a tiny character and/or is hidden as an Easter egg in the mechanism.
- If the wink competes with a claim, number or safety point, cut it.

## Scene construction

- Build scene blocks of 5–12 seconds and review them one at a time (`docs/19`).
- Every scene needs a new image or a strong internal reframe, not a new card.
- Use deterministic closed-form animation; no TAA, velocity reprojection blur, SSR or SSGI.
- Prefer clean silhouettes, readable depth and physically motivated light. Turn motion blur down or off on text/labels.
- Start from the craft modules in `templates/threejs/` with `frameClock.ts`; record which modules a scene uses and why.

## Captions and labels

- Burn the caption track into the film; keep the text in the project source, not only baked pixels.
- Use 2–4 word caption chunks on stable beats; match caption timing to the approved voice and timeline.
- Keep captions inside the caption safe zone and clear of the Shorts action rail; test at 360 px.
- Labels must have a clear target, readable contrast and no collisions or clipping. Run the label bounds/collision check exposed by the Review-UI/QA.
- A caption or label edit is claim-sensitive: record a warning if it changes a number, name, date or caveat, and update the claim ledger if needed.

## Look and finish

- `presets/look-new-standard.json` is the default finishing preset: halation, glow, diffusion, print curve, three-zone grade, lens character and deterministic grain.
- Finish at the intended delivery size when possible; keep a clean raw render and a graded master.
- Watermark is opt-in in the preset and should follow the channel mark placement when used.
- Compare any look change to an approved scene with a blind matched A/B (`scripts/craft_review.py --ab-old ... --ab-new ...`); do not open `blind/ab-key.json` until the verdict is recorded.

## Review stills

Deliver with every scene: clip, 360 px proof/contact sheet, key stills, `NOTES.md`, and the `craft_review.py` packet (`metrics.json`, `report.md`, `packet.png`). The owner's eye is final.
