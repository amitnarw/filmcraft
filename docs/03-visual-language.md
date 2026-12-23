# Visual language: film, not dashboard

The bar: a frame that could be a still from a film. If a UI designer would call it a "card", "chip" or "stat", it is not allowed.

## The anti-slop banned list (checked on every still)

Source: Sitepeel "AI Slop Website Report 2026" (126 pages: one default font 33%, frosted glass cards 22%, tiny label above every heading 18%, gradient headline word 14%, glowing blobs 13%) and the house audit of v1.

| Banned | Why | Use instead |
|---|---|---|
| Giant ALL-CAPS condensed headline (Archivo Black, 180 px) | Shouts; reads as generated ad | One serif title moment, sentence case, 72–110 px, single colour |
| Gradient-filled words | Decoration standing in for an idea | Solid warm white `#EFEAE0`; amber `#E0A15A` for one accent word if earned |
| Tracked ALL-CAPS overlines (`17–21 DEC 2026 · TWO MISSIONS`) | Tracked caps labels appear 25× more in AI content; eyebrows 14× | Nothing. Let the image open the film |
| HUD chips, leader lines, corner brackets, reticles | "Tech dashboard" costume | Real light, shadow, silhouette |
| Frosted glass cards, rounded panels, icon grids | The single biggest AI-UI tell | The 3D scene itself carries the information |
| Neon bars, glowing floors, 3D columns | Data-viz decoration | Real-world metaphor (81 points of light rising in three waves) |
| Odometer counters, rolling digits, count-up numbers | Stock motion-graphics filler | A year or a number set quietly in serif |
| Accent colours everywhere (blue + gold + red) | No focal point | Lunar greys, warm white, one sunlight amber. Colour comes from the image |
| Caption bars / dark plates / outlined 68 px captions | Cheap "Shorts" look | Inter 500 at 42 px, soft shadow only, sitting in the lower band |

**Motion tells banned as well** (measured from 20 reference shorts in `claude-animated-shorts/references/reports/motion.md`):
- 3-frame snaps, quartic ease-out bursts, flash frames, pops, slams, bounces. Reference camera moves: symmetric ease-in-out, ~10 f in / 10 f out, ~23 f total, median peak 14–16 px/f.
- Dead-static holds. Every hold creeps: push-in 0.14 %/f median (0.15–0.35 %/f in a good short).
- Hand-held sine float. None in the reference. Delete it.
- Impact shake: sign flips every frame (15 Hz), ~3 px, gone in 6–8 f; never a slow 6 Hz wobble.
- No visual change for more than a beat. New line, new image.

## Our type system (v2)

| Role | Face | Size | Setting |
|---|---|---|---|
| Title moment | Playfair Display 400–500 | 72–110 px | sentence case, single colour, max 6 words, letter-spacing −0.01em |
| Year / number | Playfair Display 400 | 88–104 px | tabular, quiet, one per shot |
| Caption | Inter 500 | 42 px | line-height 1.28, `0 2px 14px rgba(0,0,0,0.75)` shadow only, no stroke |
| Attribution / credit | Inter 500 | 26–30 px | uppercase only for real acronyms |

Rules: left-aligned or centred where the composition is symmetric; ≤ 8 words on screen at any moment; text sits inside 9:16 safe area (top 150 px, bottom 300 px); text never over a busy area without a soft gradient scrim; fade in 350–500 ms ease-out, out 300 ms ease-in. Playfair italic is allowed for one word, never for a whole title.

## Palette: "lunar ink"

| Token | Hex | Use |
|---|---|---|
| ink | `#08090B` | space, shadow base |
| lunar grey | `#8C8A85` | regolith mid-tones |
| warm white | `#EFEAE0` | titles, captions, Earth clouds, steel highlights |
| sunlight amber | `#E0A15A` | sunrise rim, engine heat, the one accent |
| blueprint blue | `#3E6B8C` | Earth ocean, thin link arcs (used sparingly) |

The 3D shots stay close to photographic: dusk navy-to-amber for the tower scenes, hard black sky and grey regolith for the Moon, thin blue atmosphere for Earth. No neon. No saturated gold gradients.

## Shot grammar

- **Open on the most dramatic image already moving.** The hook is visual + voice + (tiny) text inside the first second. Our cold open: a booster falling out of dusk into steel arms.
- **One thread carries the film.** The booster → "that rocket has a job" → the Moon base it enables → the whole rocket coming home → footprints vs a place to stay.
- **Camera:** long ease-in-out glides (18–40 f), creeps on every hold, slow orbital push-ins instead of cuts. Cuts only when the place or time changes.
- **Scale contrast:** wide establishing → intimate detail → wide. Alternate.
- **Let the end hold.** Final image and title stay 5–6 s, fade to black, music resolves.
- **Depth:** atmospheric falloff, foreground silhouettes, rim light from a single sun. A shallow, dark, quiet frame is more expensive-looking than a bright busy one.

## Review procedure (A6 Art Director)

For every shot still: (1) is there any banned device? (2) would a child understand what is happening without the voice? (3) is there one clear focal point? (4) is text legible at phone size? (5) does it look like film? Any no → fix before render.

---

## Additions from the skills audit (23 Dec 2026)

Sources: `research/x-skills-audit-2026-12-23.md` §6-7; `vendor/world-taste` (MIT); `doorlessai/explainer-video` (MIT, reference only).

### Before building a world: the declare block

Before writing shot code, write down:

- the place and time of day;
- the one hero shot people will remember;
- the art direction (our Film 001 look C / `lunar-ink-v2`; Film 002 decides its own);
- the camera height and lens feel;
- the realism / density / life dials;
- what real reference (if any) each camera is checked against.

`vendor/world-taste` provides 20 numbered art directions with concrete sun angle, sun colour, hemisphere fill, fog, exposure, palette and signature detail. Use it as a reference for browser 3D worlds; do not copy its natural-world recipes into a paper/industrial film. Reference photos are for looking, never for pasting into the film.

### Frame and text checks

- **Frame 0** is lit, moving and readable at 320 px. No black frame, no fade-in title, no empty space.
- **Readable at 320 px** is a separate check from "looks good at full size". Shrink the still to 180x320 and look.
- **Text overlap check** (the `readcheck` idea from `explainer-video`): no piece of text may touch another text block, leave the safe area, or sit on busy detail without a scrim.
- **Fixed camera names** (hero / wide / detail / away / motion) if we adopt a browser preview; take the same screenshots after every change.
- **Reference next to the frame:** lay the camera still beside its reference (photo or film still) on the contact sheet and fix the biggest difference. Never copy the reference's content.

### What to show / not show (short version)

Show the physical referent of the line, the mechanism, one number made visual, real names and real values on real maps. Hero objects are lit 3D, not clip art.

Do not show glowing brains, robots, circuit-board AI spin, binary rain, frosted cards, HUDs, odometers, fake logos, invented documents, stock-photo collages, or any data that is not in the claim ledger.

### Review loop additions

- Fresh reviewer who did not build the shot; corrections in four fields: where / what is wrong / what changes / what stays fixed.
- Blind A/B for look changes; keep the new one only if it wins.
- Contact sheet at every beat, then a motion strip for animation; look at them.
- Optional audio second opinion: `skills/vendor/earshot` (describe / compare / timeline / critique).
- Full scorecard: `docs/08-research-and-visual-anti-slop.md` §5.
