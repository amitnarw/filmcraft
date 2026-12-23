# 05 — Applying the research to Contact Sheet and Film 001

**Current film:** "The Moon Gets a Blueprint" (Film 001), 60.433 s, 1440×2560 vertical Short, 30 fps (rev 3: motion blur, native-2K finish, in-film `cs.` watermark, rev 3 mix, SRT).
**Files audited:** `moon-film/out/channel/channel-kit.md` (upload sheet), `moon-film/out/channel/thumb-001-2160x3840.jpg`, `moon-film/out/publish.md`.
**Verdict in one line:** keep the title for launch; use the refined description (adds "Starship" in the first line, Starship Flight 16, Booster 23, Ship 43, Italian Space Agency (ASI), a question-shaped summary and full source names); launch with the tile-first **B1 "CAUGHT."** thumbnail, keeping the original poster as alternate.

> **Update (23 Dec 2026):** all three actions below are done. Description: the refined copy is now canonical in `channel-kit.md`, `publish.md` and §2 below. Thumbnail: built in code (`moon-film/scripts/build-thumb-candidates.py`) from clean caption-free frames. Candidates: B1 "CAUGHT." (winner, live at `out/channel/thumb-001-2160x3840.jpg` + 1080×1920 fallback), B2 "WHOLE ROCKET." and C "81 LAUNCHES." (alternates in `out/channel/candidates/thumb-001/`). The previous film-poster thumbnail is preserved as `A-blueprint-2160x3840.jpg`. Proof sheet: `qa/thumb-001-variants.jpg`. Title: kept, 68 characters; the "65 characters" note in `channel-kit.md` is corrected.

---

## 1. Title audit

**Current title:**
`SpaceX caught the whole rocket. This is the Moon base it will build.`

- **Actual length: 68 characters** (the earlier "65 characters" note in `channel-kit.md` is corrected).
- **First sentence:** `SpaceX caught the whole rocket.` = **30 characters** — complete, concrete, newsworthy, and visible well inside the ~39–50 character Shorts-feed measurement [IN04][IN05].
- **Characters 1–40:** `SpaceX caught the whole rocket. This is ` — first sentence is complete; "This is" begins the payoff promise before truncation.
- **Searchable terms present:** SpaceX, rocket, Moon base.
- **Searchable terms absent from the title:** Starship, NASA, 81 launches, 2028, Super Heavy. These can live in the description and tags; the title already has a broad hook.
- **Accuracy:** The film is about both the catch (whole rocket recovered) and NASA's Moon base plan — the title promises exactly that. No misleading claim [YT24].

**Verdict: keep for launch.** It is specific, current, honest, and the first 30 characters are a complete hook. The second sentence gives the explanatory payoff. Changing it before launch would be churn; there is no native title A/B for Shorts [YT15].

### Title challengers (for later tests or a long-form cut, not launch)

| Candidate | Chars | First 40 (visible in feed) | When to use |
|---|---:|---|---|
| **Current:** `SpaceX caught the whole rocket. This is the Moon base it will build.` | 68 | `SpaceX caught the whole rocket. This is ` | Primary launch title. |
| `SpaceX caught the whole rocket. NASA's Moon base needs 81 launches.` | 67 | `SpaceX caught the whole rocket. NASA's M` | Adds NASA + number inside first 40; good if search data shows NASA/launch queries. |
| `SpaceX caught the whole rocket. This is the 81-launch Moon base.` | 64 | `SpaceX caught the whole rocket. This is ` | Numbers-help-science/tech hypothesis [IN07][IN37]; risk of sounding like a list. |
| `Starship is home in one piece. This is the Moon base next.` | 58 | `Starship is home in one piece. This is t` | Adds "Starship" for search; "home in one piece" is warm but less concrete than "caught". |
| `NASA's Moon base plan: 81 launches, 30-day stays, a 2028 landing` | 64 | `NASA's Moon base plan: 81 launches, 30-d` | Evergreen/searchable long-form title or description; less news urgency. |
| `Apollo left footprints. This time NASA is building a place to stay.` | 67 | `Apollo left footprints. This time NASA i` | Contrast/curiosity angle; weaker search match, strong human stakes. |

**How to test a title on Shorts without native A/B:** alternate one title formula across comparable films (e.g. three "event + payoff" films vs three "number-led explainer" films), keep the thumbnail/style constant, compare median stayed-to-watch and search/tile traffic. Do not change the title of Film 001 at 24 h based on a few hundred views.

---

## 2. Description audit

**Current description (from channel-kit):**

> SpaceX caught the whole rocket. Three days earlier, NASA showed what it is for.
>
> On 21 December, the tower at Starbase caught the falling Super Heavy booster. On 22 December it caught the ship too, the first time an orbital rocket came home in one piece. NASA's Moon Base plan is a chain of small outposts the agency calls island chains. Italy is building the first place to live, sized for crews of up to thirty days. The current plan totals 81 launches across three phases, and astronauts are meant to land in 2028.
>
> Music: 'Aphelion' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au
>
> Sources: NASA Moon Base architecture (17 December 2026). ASI habitat agreement (8 December 2026). SpaceX, 21 to 22 December 2026.
>
> Written, animated and scored in code. Every frame is built by hand in 3D. Narrated by a synthetic voice (VoxCPM2). No image or video generation.
>
> #SpaceX #NASA #MoonBase

**What works**

- **First line is excellent.** It works alone under the player and reinforces the title's promise without repeating it verbatim [YT11].
- Unique, factual, with dates, sources, music credit and method/transparency — strong trust and policy hygiene [YT11][YT22].
- **3 hashtags**, all topical and specific (`#SpaceX #NASA #MoonBase`); no #fyp/#shorts folklore [YT12].
- **Tags** are reasonable; tags are minor anyway [YT03][YT13].
- Music credit is exact and includes the Smart Content ID phrase.

**What is missing (search + specificity)**

- The words **Starship**, **Starship Flight 16**, **Booster 23**, and **Ship 43** do not appear anywhere in the title or description. These are the exact entities people will search after the catch. The 42k-video search study found the query in title/description far more important than tags [IN21]; YouTube's own description tips say put the missing query terms in naturally [YT11].
- "Super Heavy booster" is there but not "Booster 23"; "the ship" is there but not "Ship 43".
- Minor: "Super Heavy booster" could say "Starship's Super Heavy booster"; "the ship" → "Ship 43".
- **SEO / AEO / GEO review (23 Dec 2026):** the first revision scored ~8/10 YouTube SEO, ~8/10 AEO, ~6.5/10 GEO. The final copy below makes it GEO-friendlier too: "Starship" in the first visible line, full organisation name "Italian Space Agency (ASI)", a question-shaped summary sentence ("What is NASA's Moon Base plan?") for answer extraction, and specific source names. A YouTube description alone rarely makes a video a cited source; publishing the same facts and direct source URLs on a Contact Sheet page outside YouTube is the remaining GEO step (see [04](04-advantage-playbook.md)).

**Final description (canonical launch copy, applied 23 Dec 2026; same text in `channel-kit.md` and `publish.md`):**

```text
SpaceX caught the whole Starship rocket. Three days earlier, NASA showed what it is for.

On 21 December 2026, the tower at Starbase caught Booster 23, the Super Heavy booster from Starship Flight 16. On 22 December it caught Ship 43 too: the first time an orbital rocket came home in one piece.

What is NASA's Moon Base plan? A chain of small outposts the agency calls "island chains," built in three phases. The Italian Space Agency (ASI) is building the first place to live, sized for crews of up to 30 days. The current plan totals 81 launches, and astronauts are meant to land in 2028.

Music: 'Aphelion' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au

Sources: NASA Moon Base architecture documents (17 December 2026). Italian Space Agency (ASI) lunar habitat agreement (8 December 2026). SpaceX Starship Flight 16 mission updates (21–22 December 2026).

Written, animated and scored in code. Every frame is built by hand in 3D. Narrated by a synthetic voice (VoxCPM2). No image or video generation.

#SpaceX #NASA #MoonBase
```

This keeps the hook, the story, the exact Scott Buckley credit and the method note; adds "Starship" plus Starship Flight 16, Booster 23 and Ship 43 once each naturally; spells out ASI; adds one question-shaped summary; and names the sources more precisely. It stays far under the 5,000-character limit and does not stuff keywords or add misleading hashtags. Direct source URLs belong in the pinned sources comment, not the description.

**Pinned comment:** the existing sources/numbers comment is strong. A genuine optional addition at the end: *"Which part of the Moon base plan should Film 002 explain first: the 30-day habitat, the 81 launches, or the landing in 2028?"* — that is audience research, not engagement bait [BH17][IN40]. Do not offer rewards or use "comment YES if…".

---

## 3. Thumbnail audit

**State (23 Dec 2026):** **B1 "CAUGHT." is live** at `moon-film/out/channel/thumb-001-2160x3840.jpg` (2160×3840, 1.17 MB) with 1080×1920 fallback (244 KB). The original 2.26 MB film-poster thumbnail that was audited here is preserved as `moon-film/out/channel/candidates/thumb-001/A-blueprint-2160x3840.jpg`. Proof sheet: `moon-film/qa/thumb-001-variants.jpg`. Built in code by `moon-film/scripts/build-thumb-candidates.py` from clean, caption-free rev 3 frames (rendered with `moon-film/scripts/still.mts --no-captions`, 2× frames f0084 and f1320); no image generation.

**What the original poster (A — "Blueprint") did well**

- Correct 9:16 spec for Shorts [YT14]; file size under 50 MB.
- Beautiful, brand-consistent: warm paper/ink palette, `cs.` mark and `No. 001`, title in Playfair, lunar base with Earth and sun, footprints leading the eye.
- The title is readable at large size; the scene is distinctive and not AI-slop.
- Works as a film poster / channel-grid cover, and still reinforces the series identity as alternate/banner art.

**Why it was not kept as the launch tile**

1. **The hook is a film title, not the news hook.** On a channel Shorts tab or search tile, a viewer who does not know Contact Sheet sees "The Moon Gets a Blueprint" — elegant, but it does not communicate "SpaceX caught the whole rocket" or "the Moon base plan". The first 40 characters of the title carry the news; the poster did not.
2. **The focal subject is small.** The lunar base occupied a small fraction of the frame behind a large title and sky. At ~120–160 px wide in a grid the base could read as a speck; the sun, Earth and big words carried the tile. Thumbnail evidence favours one large subject and 2–4 big words [IN14][IN15][IN16][IN13][RD08].
3. **Safe-area risk on 2:3 crops.** One third-party measurement found Shorts tiles render 2:3, trimming ~7.8 % off top and bottom of a 9:16 image [IN11]. The poster's `cs.` + `No. 001` lockup sat ~112 px from the top of a 3840 px image (≈2.9 %), so it could be partially or fully clipped in a 2:3 tile on some surfaces. B1 moves the lockup down to y≈340, inside the central safe area.
4. **No native A/B for Shorts.** We cannot run Test & Compare on this file [YT15]. The thumbnail is not shown in the swipe feed [YT32][IN11], so its measurable impact is limited to channel Shorts tab, search tiles, Home shelves and watch history.

**Candidates built and compared** (`out/channel/candidates/thumb-001/`, all 2160×3840 + 1080×1920 fallback)

| Candidate | Composition | Text | Size | Outcome |
|---|---|---|---|---|
| **B1 "CAUGHT."** (`B1-caught-*`) | Hero booster-catch frame, warm bloom, `cs.` + `No. 001` at y≈340 inside the central 2:3 safe area | overline `STARSHIP FLIGHT 16`; oversized Inter 800 `CAUGHT` + amber dot | 1,193 KB / 244 KB | **Winner — live.** 1 word matches the title's first sentence; action readable at tiny size; keeps the Contact Sheet paper/ink frame |
| **B2 "WHOLE ROCKET."** (`B2-whole-rocket-*`) | Diptych of booster catch (f0084) and ship catch (f1320) with ink divider | overline + `WHOLE ROCKET` | 1,341 KB / 303 KB | Alternate. Tells the full-recovery story but is busier at tiny size |
| **C "81 LAUNCHES."** (`C-81-launches-*`) | Lunar-base surface frame (s7 f1082), huge numeral | overline `NASA'S MOON BASE PLAN`; `81 LAUNCHES` + amber dot | 1,827 KB / 452 KB | Alternate. Explainer payoff/number hook; less immediate than the catch |
| **A "The Moon Gets a Blueprint"** (`A-blueprint-*`) | Original poster: lunar base, footprints, Playfair title lockup | title + brand | 2,264 KB / 609 KB | Alternate / banner art. Previous live thumbnail; kept as film poster |

**Decision:** launch with **B1 "CAUGHT."**; keep **A** as alternate/banner/channel art and B2/C as challengers for a later controlled test (e.g. compare tile/search traffic across comparable films, or use them in a long-form companion's native A/B test). Do not churn the thumbnail during launch week; do not expect it to affect the Shorts feed swipe. If a different candidate is chosen, run `& ".tts\voxcpm2\.venv\Scripts\python.exe" "moon-film\scripts\build-thumb-candidates.py" --apply B1|B2|C|A` (the script never overwrites the A backup with the live file).

**Safe-area rule for all new thumbnails:** keep `cs.`, `No. NNN` and any text inside the central **2:3** area (i.e. at least ~300 px from top and bottom of a 2160×3840 canvas), and keep the bottom quarter free of critical text. This protects against the measured 2:3 tile crop [IN11] while remaining compliant with YouTube's 9:16 recommendation [YT14].

---

## 4. Tags and hashtags audit

| Item | Current | Verdict |
|---|---|---|
| **Hashtags** | `#SpaceX #NASA #MoonBase` | **Keep.** Three, relevant, specific. Do not add #fyp/#shorts/#viral [YT12][IN33]. |
| **Tags** | `SpaceX Starship Flight 16, Booster 23 catch, Ship 43 catch, NASA Moon Base, Moon Base architecture, Artemis, island chains, ASI lunar habitat, lunar south pole, space news, space news short film` | **Keep.** Good coverage of exact entities + misspellings; duplicate `Starship Flight 16` entry removed 23 Dec 2026. Low impact but harmless; no need to expand [YT03][YT13][IN20][IN21]. |
| **Category** | Science & Technology | Keep. |
| **Language** | English | Keep. |
| **Comments** | On | Keep. |
| **Made for kids** | No | Keep. |
| **AI/altered toggle** | No (stylised 3D, not photorealistic AI; synthetic voice disclosed) | Keep; YouTube says labels don't change recommendation anyway [YT43]. |

---

## 5. Film 001 launch checklist (delta from the channel kit)

Use the existing `moon-film/out/channel/channel-kit.md` upload sheet, with these research-driven adjustments:

- [x] **Title:** keep `SpaceX caught the whole rocket. This is the Moon base it will build.` (68 chars; "65 characters" note fixed in `channel-kit.md`).
- [x] **Description:** final refined copy applied to `channel-kit.md`, `publish.md` and §2 above (Starship in first line, Starship Flight 16, Booster 23, Ship 43, Italian Space Agency (ASI), question-shaped summary, full source names).
- [x] **Thumbnail:** B1 "CAUGHT." built from the clean rev 3 catch frame with `cs.` and No. 001 inside the central 2:3 safe area and bottom quarter clean; applied live as `out/channel/thumb-001-2160x3840.jpg` (+ 1080×1920 fallback). A/B2/C kept as alternates.
- [ ] **Video file:** `moon-film/out/moon-film-2k.mp4` (155.4 MB, QA 7/7, −14.05 LUFS, −1.39 dBTP).
- [ ] **SRT:** `moon-film/out/moon-film-en.srt` under Subtitles → English.
- [ ] **Playlist:** "Start here"; add the film.
- [ ] **Shorts series:** check Studio → Create → New show / Content → Playlists → Add show features. If available, create a Shorts-only series (portrait, ≤180 s, Season 1, **serial or non-serial?** Use **non-serial** for a topic-neutral film series; each film is self-contained. If a future season is a true multi-part story, use serial).
- [ ] **Pinned comment:** post the sources comment; optionally add the genuine Film 002 question.
- [ ] **No paid promotion / no bought engagement.**
- [ ] **Publish when the story is fresh** (Film 001 is tied to 21–22 Dec 2026 events; the sooner the better). Do not wait for a "perfect hour".
- [ ] **First 48 h:** reply to comments, heart good ones, do not rename/re-thumbnail/delete.

---

## 6. Film 002+ packaging formula

### Title formula

> **[Concrete fresh event/object in the first 40 characters]. [The one thing it explains / why it matters].**

- ≤~60 characters when possible; 100 hard max.
- Put the searchable noun first; brand/episode number at the end or omitted.
- Use a number only when the number is the story (81 launches, 30 days, 2028).
- No "You won't believe", no ALL CAPS, no emoji as default, no question mark unless the question is genuinely the hook.
- Check that the first 30–40 characters make sense without the rest.

### Description formula

1. First line: reinforce the promise; works alone.
2. One paragraph: the facts, exact names/numbers/dates, and the "so what"; include exact entities people will search.
3. Music credit (if Scott Buckley or other CC-BY) + sources + method/transparency line.
4. 3 topical hashtags.

### Thumbnail formula

- 9:16 2160×3840; one hero subject filling ≥1/3–1/2 frame; high contrast; `cs.` + `No. NNN` inside central 2:3 safe area; 2–4 big words adding to the title, not repeating it; bottom quarter clear; readable at 160 px.
- Workflow used for Film 001: render a clean frame with `npx tsx moon-film/scripts/still.mts --frames <n> --scale 2 --name <name> --out qa/stills/thumb --no-captions`, then compose in code with `moon-film/scripts/build-thumb-candidates.py` (same brand palette/fonts, proof sheet at `qa/thumb-001-variants.jpg` incl. 2:3 crop and 160 px tile). For Film 002+, add a candidate builder per film or reuse the `build-channel-brand.py --thumb-only` poster path.
- Use the **same** palette/typography system so the Shorts tab looks like a curated film shelf, but **change** the hero image and 2–3 word hook per film.
- For the first 3 films, default to no-face illustrated/3D scenes with one clear subject and a short text hook; that is our brand and the evidence does not require a human face [IN17][IN18][IN38][IN39].

### Topic screen (greenlight only if 4 of 5 are yes)

1. Is there a real audience for this topic now (search/Studio Trends/news volume)? [YT04][YT30]
2. Is there a fresh event or a timeless question with a clear "one thing" to explain?
3. Can we show it with one strong, legible hero image/action?
4. Do we have primary sources and a fact-check path?
5. Is the current supply weak (few good explainers, lots of clips/AI summaries)?

### What to stop doing / not start

- Stop worrying about achieving "Trending"; target the Shorts feed and search [YT29].
- Do not add a numeric "retention target" to the dashboard; use our own median and trend.
- Do not create a second channel per topic; YouTube says off-topic videos can still find their audience if the film itself matches one [YT05][IN28].
- Do not buy promotions to "seed" the algorithm; real distribution only.
- Do not re-upload a film to "reset" it [IN33][YT21].
- Do not chase resolution or effects at the cost of the first 3 seconds, topic choice, or story clarity.

---

## 7. Optional next step: a long-form companion

A 16:9, 3–5 minute "director's cut / explained" version of Film 001 (new visuals + deeper explanation, not a re-upload) would:

- unlock native **A/B testing** for titles/thumbnails and later **Dynamic Thumbnails** [YT15][YT16][YT37];
- build **long-form watch hours**, which matter more under the Feb 2027 YPP entry rules [YT38][YT39];
- let us test packaging scientifically on a surface where title and thumbnail actually appear in browse/suggested.

It must add genuine explanation/story value; a plain stretched re-upload would risk being treated as reused/inauthentic content [YT21][YT22].
