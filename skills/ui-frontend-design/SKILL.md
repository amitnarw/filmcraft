---
name: ui-frontend-design
description: Anti-default design pass for Filmcraft Studio, custom ui/ pages and HTML publish pages. Use when designing or reviewing web UI so it avoids templated AI looks and matches our anti-slop taste.
---

# UI frontend design

Source: adapted from Anthropic `skills/frontend-design` (2026 rewrite, `anthropics/skills`, commit `719bc4d7`, Apache-2.0, copyright Anthropic, PBC). Condensed for Filmcraft; pairs with `anti-slop-audit` (which governs shot stills) and house rule 6.

## Rule zero

The brief's explicit direction wins. Where the brief is silent, do not spend that freedom on a default. Filmcraft's subject is craft: films, frames, ledgers, sources, renders, scoring. Let the subject's own material (frame strips, timecodes, claim tables, cue sheets, waveforms) drive the visual idea rather than generic dashboard chrome.

## Defaults to reject

These read as generated UI unless the brief asks for them:
- Warm cream + serif display + terracotta/clay accent; or near-black + one acid-green/vermilion accent.
- Broadsheet hairline rules and newspaper columns; the SaaS-card kit (identical rounded cards, one border-radius everywhere, same soft shadow, gradient washes).
- Tracked ALL-CAPS eyebrow labels over headings, numbered 01/02/03 markers when the content is not a true sequence, `A · B · C` meta strings, `→` on every link, gradient-filled or single-word-coloured headlines.
- HTML anti-slop additions: HUD chips, reticles, frosted-glass panels, neon bars, fake stat cards, odometer counters, giant ALL-CAPS banners (house rule 6 applies to our own pages too).

## Checklist

- **Typography:** one family, or two clearly distinct roles. Real type scale with deliberate weights, widths and spacing. Line length under ~80 characters. Labels in sentence case. No decorative type moments beyond one per page.
- **Colour:** 4-6 named hex tokens, one accent family doing real work. Sufficient contrast for text and focus states. No accent on everything; no random gradients as decoration.
- **Layout:** structural devices (borders, numbers, dividers) only when they encode real information. Clear hierarchy and alignment; whitespace is composition, not emptiness. Works at desktop and narrow widths; content does not clip or overflow.
- **Motion:** sparse and purposeful. One orchestrated entrance or reveal, not fade-up on every section. Hover/expand transitions answer user action. Respect `prefers-reduced-motion`. No ambient looping decoration in a work tool.
- **States:** every screen has loading, empty, error and success states. Errors say what happened and how to fix it; empty states invite the next action. Focus-visible keyboard access; disabled states distinct; buttons name the action ("Publish" -> toast "Published").
- **Copy:** plain words, active voice, end-user vocabulary (not internal names), sentence case, no filler or apology. Each label does one job. Numbers and units formatted consistently.

## Two-pass workflow

1. **Plan:** write a compact token block: colour hex list, type roles, layout concept with a quick ASCII wireframe and alignment, 2-3 principles unique to this page. Check it against the reject list above; revise anything that would fit any similar page.
2. **Build and critique:** build to the plan, then take a screenshot (see `studio-ui-qa` for local Chrome checks) or inspect stills. Look for defaults that crept in and remove one accessory. Spend boldness in one place; keep the rest quiet.
3. Report the plan, the changed choice, and the checks run.
