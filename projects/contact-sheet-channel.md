# Contact Sheet — general explainer channel (Dec 2026)

The channel that hosts the studio's films. Built for **any topic** (Fern / Vox / Kurzgesagt / Zack D. Films territory), not a space channel. Film 001 is the Moon film.

## Identity

- **Name:** Contact Sheet
- **Handle:** `@contactsheetfilms` (youtube.com/@contactsheetfilms). Claimed by the user on 23 Dec 2026.
- **Tagline:** Short films that explain one thing.
- **Mark:** Masthead "A Refined". Playfair Display Italic 700 `cs` in ink with a drawn burnt-amber dot, on a warm paper tile. Reversed version (ink tile, paper letters, wax dot) on the banner, thumbnail overlay and watermark.
- **Why this name:** a contact sheet is the print of every frame from a roll, the editor's first look at the story. Film-native, topic-neutral, and it gives a ready-made frame-number system for thumbnails. The channel is the studio; the films are frames on the sheet.
- **Runner-ups checked live (23 Dec 2026):** Masthead (@masthead free; heavy brand noise), Paper Edit (@paperedit free), Frame One (@frameone free), Chiaro (@chiaro free). Rejected: Keyframe, Unfold, Nightjar, Yarrow, Filmwright, Narwal, Filmcraft (all crowded or held).

## Handle lesson

`youtube.com/@contactsheet` returned 404 in fetch checks but the Studio Handle field refused it (reserved/held). Public URL 404 is not proof of availability. `@contactsheetfilms` was accepted. Check handles in the Studio Handle box; the name "Contact Sheet" and the handle can differ.

## Logo selection record (23 Dec 2026)

1. **Research:** real contact-sheet practice (wax/chinagraph pencil circles, crosses, ticks, marginal notes), durable film/editorial marks (Janus coin, Criterion C, A24 wordmark), and avatar rules (one idea, heavy strokes, flat colour, silhouette test, designed for 98 px first).
2. **First grid icon rejected** by the user as generic ("looks like anyone made it without thought"). Scrapped, not tweaked.
3. **Five concept marks** built in `moon-film/scripts/build-logo-candidates.py` → `out/channel/candidates/`: 1 Select (wax ring around a paper frame), 2 Strip (three-frame film strip), 3 Masthead (Playfair italic `cs.` on paper), 4 Two-Up (overlapping prints), 5 Crop (amber crop marks). User picked **3 Masthead**.
4. **Five Masthead refinements** built in `moon-film/scripts/build-masthead-variants.py` → `out/channel/candidates/3-masthead/variants/`: A Refined (tight kerning + drawn amber dot, larger), B Caps (`CS.`), C Seal (`cs.` in a ring), D Reverse (ink tile), E Anchor (big amber dot). User picked **A Refined**.
5. A Refined is now the live kit mark (`build-channel-brand.py`). Lockup at 800: 557×305 px, tracking c→s −0.024 em, drawn dot radius 33 px in burnt amber #BA6428, gap 14 px, dot bottom 3 px below baseline; paper tile #EFEAE0 with grain sigma 2.5. Reversed: ink tile, warm paper letters, dot #E7A55E.

## In-film watermark (rev 3, 23 Dec 2026)

YouTube's Branding watermark (`watermark-300.png`) only shows in the long-form player; Shorts, embeds and downloads carry whatever is baked into the picture. So every Contact Sheet film now carries the mark in the film itself:

- **The mark**: the same Masthead `cs.`, drawn by `build-channel-brand.py` as two 4x tight alpha layers in `out/channel/`: `film-watermark-paper.png` (warm paper letters + wax dot, for dark areas) and `film-watermark-ink.png` (ink letters + burnt dot, for bright areas). Opacity, fade and state are applied per frame by `Filmcraft/scripts/finish.py`.
- **Placement (film 001)**: 108 px wide on the 1440x2560 2K frame (7.5 % of width), top-left at (96, 200) — on the film's Shorts safe corner (`SAFE` = 72/150 at 1080), clear of the title card (top-centre), captions (y ≈ 77 %), the Shorts right action rail and the bottom title/description UI. It matches the thumbnail overlay (mark + `No. NNN` top-left), so the channel frame system is the same everywhere.
- **Treatment**: 68 % opacity, 0.5 s fade-in from frame 0, held to the last frame, composited **after grade and lens, before film grain** so grain passes over it (it sits in the print). `adaptive`: mean luma under the mark (+18 px pad) selects paper/wax below 0.40 and ink/burnt above 0.62, cosine smoothstep, one-pole smoothed at 0.22/frame to avoid flicker; `force: auto|paper|ink` for proofs. Film 001's top-left corner never exceeds mean luma 0.03, so every frame uses the paper state; the ink state is proved on a bright forced tile in `qa/watermark-film-proof.jpg`.
- **Preset**: `Filmcraft/presets/look-lunar-ink.json` → `watermark` block (enabled, width 108, x 96, y 200, opacity 0.68, adaptive, lumaLow 0.40, lumaHigh 0.62, samplePadding 18, fadeInSec 0.5, smooth 0.22, force auto). Paths are `projects/remotion/moon-film/out/channel/film-watermark-{paper,ink}.png` relative to the Desktop.
- **Proof**: `moon-film/qa/watermark-film-proof.jpg` — six 100 % crops from the film (catch, moon, habitat, 81 launches, re-entry, title) with the paper mark, plus the same bright sunrise ground with the mark forced paper (low contrast) vs ink (chosen when the corner is bright).
- **Future films**: same mark, size and corner on 9:16; for 16:9 place it top-left at 4.5 % of width, 4 % from the edges, same 68 % / 0.5 s fade / adaptive rule. The 300x300 `watermark-300.png` stays as the YouTube Branding watermark.

## Files

- `projects/remotion/moon-film/out/channel/` — upload-ready kit: `avatar-800.png` (A Refined), `avatar-reversed-800.png`, `banner-2560x1440.jpg`, `watermark-300.png` + `watermark-ink-300.png`, `film-watermark-paper.png` + `film-watermark-ink.png` (4x layers for finish.py), `thumb-001-2160x3840.jpg` + `thumb-001-1080x1920.jpg`, proofs `avatar-proof.png`, `banner-proof-safearea.jpg`, and `channel-kit.md`.
- `moon-film/out/channel/candidates/` — all concept marks and Masthead refinements with `overview.png` sheets and per-variant proofs (kept for the record).
- `moon-film/out/channel/channel-kit.md` — copy-paste kit: description, keywords, film 001 upload sheet (title, description with Scott Buckley credit, tags, pinned comment, checks), frame numbering for later films, design system, cross-platform and policy notes.
- `moon-film/scripts/build-channel-brand.py` — live kit generator (monogram lockup, avatar, banner, watermark, numbered thumbnails). `--thumb-only --thumb-src <frame> --number NNN` builds the next film's thumbnail.
- `moon-film/scripts/build-logo-candidates.py`, `build-masthead-variants.py` — the selection rounds.
- `moon-film/public/fonts/PlayfairDisplay-Variable.ttf`, `PlayfairDisplay-Italic-Variable.ttf`, `Inter-Variable.ttf` — TTFs fetched from the Google Fonts GitHub repo for Pillow (`set_variation_by_axes`).

## Brand system

- Palette (same as the films, `moon-film/src/theme.ts`): ink #08090B, warm paper #EFEAE0, amber #E0A15A / wax #E7A55E, burnt amber #BA6428, blueprint blue #3E6B8C, lunar grey #8C8A85.
- Type: Playfair Display roman (wordmark, titles) + Playfair Display Italic 700 (the mark) + Inter (tagline, numbers, captions).
- Banner: 2560×1440, ink, strip of four caption-free film frames at 31% opacity with warm bloom, scrim and grain; reversed `cs.` mark 154 px + wordmark 152 px + tagline 40 px + handle in the 1546×423 safe area (x 507–2053, y 508–931).
- Watermark: 300×300 transparent PNG, `cs.` 212 px wide at 70% opacity; paper version for dark footage, ink version for bright footage.
- Thumbnail system: clean 9:16 frame + reversed `cs.` mark 160 px top-left, `No. NNN` Inter 600 84 px beside it, handle underneath. 2160×3840 (Shorts recommended) + 1080×1920 fallback.
- Online editors were avoided; everything is drawn in Pillow at 4× and downsampled. RGBA resizing through premultiplied `RGBa` keeps the monogram edges clean.

## Content rules

- Rev 3 film standard (film 001 and on): 180-degree shutter motion blur at render (`Canvas3D`), native-2K finish with Pro-Mist diffusion + halation + grain, in-film `cs.` watermark, full synthesised sound-design layer with the **title stamp sonic ident**, score ducked so every line keeps >= 9 dB voice over music, uploaded English `.srt`, Scott Buckley credit in the description. Film 001 is the template: `projects/moon-film.md` rev 3, `docs/04-post-production.md`.
- One idea per film; same visual/audio skin every time, new subject each time. That is what the inauthentic-content policy allows and what makes a feed recognise the channel.
- Vertical Shorts for reach; films over 3 minutes become regular videos (better RPM) when the story needs it.
- Music: Scott Buckley CC-BY credit must sit in the video description (Smart Content ID scans descriptions). Over-one-minute Shorts with an active claim are blocked until cleared; release form: claims-form.glide.page/dl/scottbuckley.
- AI toggle: No for stylized 3D animation (non-realistic, exempt); keep the "synthetic voice, no image or video generation" line in the description.
- Cross-platform handles to claim: @contactsheetfilms on X, Instagram, TikTok, Bluesky. Domains `contactsheet.studio` / `contactsheet.film` were unregistered on 23 Dec 2026.

## YouTube growth research (23 Dec 2026)

- Full dossier: `C:\Users\Narwal\Desktop\Filmcraft\research\youtube-growth\` (README index + 6 files + `sources.md`, 134 sources). All findings dated 23 Dec 2026; every claim carries an evidence grade or policy status.
- **Core model:** distribution is pulled per viewer and per surface; no channelwide score. Signals: appeal (choose to view/stay), engagement (AVD, average % viewed), satisfaction (hearts, surveys, "not interested"). External: topic interest, competition, seasonality.
- **Shorts facts:** views count from first frame (Aug 2026); engaged views exclude loops and anchor analytics/monetisation. Feed has no thumbnail; first frame + first 3 s are the hook. Feed title shows only ~40–50 chars (third-party measurement). Custom 9:16 Shorts thumbnails exist (tiles/search/channel tab), but native A/B and Dynamic Thumbnails are long-form only. Heart replaced like; dislike retired Jun 2026. Original content prioritised Oct 2026; Shorts series launched Sep 2026. Trending page removed 2025.
- **Forum audit:** 70 % stayed-to-watch thresholds, magic posting hours, #fyp/hashtag recipes, daily-volume thresholds, delete-and-reupload and shadowban theories are folklore or contradicted. Panels/bots/phone farms are reported failing even on BHW and violate fake-engagement/invalid-traffic policy. Real levers: timely topic, cold-open hook, complete story, honest packaging, series, speed on news, pinned sources, real distribution.
- **Film 001 actions:** title kept `SpaceX caught the whole rocket. This is the Moon base it will build.` (68 chars — channel-kit note corrected). Canonical description applied to `channel-kit.md`, `publish.md` and `05-contact-sheet-actions.md`: adds Starship in the first line, Starship Flight 16, Booster 23, Ship 43, Italian Space Agency (ASI), a question-shaped summary and full source names; keeps the 3 hashtags, Scott Buckley credit and method note. Thumbnail done: B1 "CAUGHT." built from clean caption-free frames (`still.mts --no-captions`, `scripts/build-thumb-candidates.py`) and set live (`thumb-001-2160x3840.jpg` + 1080 fallback); B2 "WHOLE ROCKET.", C "81 LAUNCHES." and old poster A kept in `channel/candidates/thumb-001/`; proof `qa/thumb-001-variants.jpg`. No title/thumbnail churn in first 48 h; no re-upload; no bought engagement.
- **Next:** run the 8-week baseline/hook/length plan in `06-experiment-plan.md`; use a 16:9 long-form companion when feasible to unlock native A/B/Dynamic Thumbnails and build watch hours for the Feb 2027 YPP rules.
