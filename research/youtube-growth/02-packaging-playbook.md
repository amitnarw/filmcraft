# 02 — Packaging playbook: titles, descriptions, thumbnails

**Scope:** what the evidence as of December 2026 says about packaging a Short for Contact Sheet. This file is about general rules and testable patterns; the Film 001 audit and exact rewrites are in [05-contact-sheet-actions.md](05-contact-sheet-actions.md).
**Core principle:** packaging has one job — **honestly match the film to the viewer who will stay and be satisfied**. High CTR with low retention or "not interested" is a loss, not a win [YT03][YT15].

---

## 1. Know which surface you are packaging for

The same film is packaged for four different moments:

| Moment | What competes for attention | What does the work | What is almost irrelevant |
|---|---|---|---|
| **Shorts feed swipe** | The previous Short, boredom, habit | First frame, first 1–3 s, motion, on-screen text, audio, story, payoff | Thumbnail (not shown) [YT32][IN11]; description (collapsed) |
| **Home/shelf/channel tile** | Other Shorts/long videos as still images | 9:16 thumbnail at small size, title | First frame; on-screen hook if it is only at 0.5 s |
| **Search** | Text results and Shorts shelf | Query words in title and first description lines, thumbnail, then watch | Hashtags as a ranking lever |
| **Long-form (future)** | Browse/Suggested thumbnails | Thumbnail + title + watch time; native A/B and Dynamic Thumbnails available | Shorts-feed rules do not apply |

**Rule:** never optimise one surface by breaking another. A title that is clear in the feed and searchable; a thumbnail that works as a tile; a description that explains and credits.

---

## 2. Titles

### 2.1 Official rules (grade A)

YouTube's title guidance is short [YT10]:

- **Be accurate.** If the title misrepresents the video, viewers stop watching, which can hurt discoverability.
- **Be succinct.** Viewers may see only part of the title; put the most important words near the beginning; save episode numbers and branding for the end.
- **Limit ALL CAPS and emoji.** Use them deliberately, not as decoration.
- Two useful modes: **searchable** (names the topic) and **intriguing** (sparks curiosity for people not searching for it).
- Max length is **100 characters** for every upload [IN06].

YouTube's own examples and description-tips page also say the description should feature the same 1–2 main terms as the title [YT11].

### 2.2 How much of a Shorts title is actually visible?

YouTube publishes no cutoff. Two independent 2026 layout measurements:

| Surface | Approximate visible title | Source |
|---|---|---|
| Shorts player on a 390 px phone | **39–44 characters**, 2 lines (Retube); 38–50 characters, 1 line (HypeNest, 2025) | [IN04][IN05] |
| Shorts tile in desktop search | 36–50 characters | [IN05] |
| Desktop Shorts player | 53–69 characters | [IN05] |
| Phone search (normal video) | 62–84 characters | [IN04][IN05] |
| Watch-page sidebar | 73–75 characters | [IN04] |

Capsai's 2026 review notes the third-party counts disagree (~40 vs ~50) and advises checking on your own phone [IN06].

**Working rule for Contact Sheet:** make the **first 40 characters** a complete, compelling idea. Anything after that is for search, channel grid and the rare expanded view — not for the feed glance. Do not put the film number or brand there; YouTube says put branding at the end [YT10].

### 2.3 What the data says about title patterns

Title studies are noisy and often confounded by niche, channel size and topic. Read them as weak signals, not rules.

| Pattern | Evidence | Confidence | What it means for us |
|---|---|---|---|
| **Clarity beats vague curiosity** | OverseerOS 3,106-video panel: curiosity-signalling titles median **0.92×** baseline, but 2× outliers 27.6 % vs 24.7 %; vague "this/these" 0.78×, revelation words 1.12× [IN08]. Reddit creator added genre words to a vague title: ~400 → ~600 views and longer stays (single case) [RD01]. | C (observational + anecdote) | A concrete promise ("SpaceX caught the whole rocket") is safer than "You won't believe what happened". Curiosity should come from a real gap, not withheld information. |
| **Shorter titles may help on Shorts; effect is modest** | OverseerOS 18,436 Shorts: 21–40 chars pooled median 53k views vs 81–100 chars 11k, but within-channel comparison only 1.04× and 60 vs 57 channels favoured shorter — channel mix explains most of the gap [IN35]. Trendo 27k: up to 55 chars flat, >55 slips (0.94× 56–70, 0.84× 71+); title pattern effects on Shorts mostly ±5–8 % [IN09]. | C | Aim for **≤55–60 characters when it does not cost clarity**; never cut the subject to hit a number. Film 001's 68 chars work because its first 30 characters are a complete sentence. |
| **Numbers / specificity help some niches** | OverseerOS 32k Shorts: number-led titles 1.19× matched-channel views (n=818); ranking 1.16×; "Why" 1.08×; question 0.96× [IN07]. Thumbsignal 17k paired headlines: a digit helped in 55.8 % of all pairs and 60.9 % of clear pairs [IN36]. AIR Media-Tech: numbers help in science/tech, hurt or neutral in entertainment [IN37]. | C, niche-dependent | For science/tech explainers, a **specific number** (81 launches, 30 days, 2028, 3 days) can add credibility and search value. Do not force a number that isn't the point. |
| **Question marks are not a lever** | Trendo: Shorts question mark 1.05× vs 0.99× (near noise) [IN09]. Thumbsignal paired headlines: "?" won only 42.3 % of pairs [IN36]. OverseerOS: "Why" 1.08×, "How to" 1.00×, yes/no 0.96× [IN07]. | C | A question is useful only if the answer is genuinely unknown/interesting. Do not add "?" as a habit. |
| **ALL CAPS / emoji are not a shortcut** | YouTube says limit both [YT10]. Trendo finds CAPS negative and emoji ~0.96× in Shorts [IN09]. Popular Shorts use emoji heavily, but that is descriptive and entertainment-heavy [IN10]. | B/C | Avoid emoji and ALL CAPS as a default; our brand is literary/editorial, not shouty. |
| **The feed title is far less important than the first frame** | Creators on Reddit: hook > title; tags won't rescue a weak Short [RD20][RD19]. YouTube's Shorts deep dive prioritises the hook and calls thumbnails secondary for initial discovery [YT32]. | C + A | Do not spend hours on title variants while ignoring the first 2 seconds. |

**Verdict:** write for **clarity first, specific curiosity second, search keywords third**. A title should be understandable with the first 40 characters, accurate to the film, and free of hype that the film does not deliver.

### 2.4 A title formula for Contact Sheet Shorts

> **[Fresh, concrete event/object/person in the first 40 characters]. [The explanatory payoff or stakes — what this film explains].**

Three valid variants:

| Type | Job | Example shape |
|---|---|---|
| **News peg + explainer** (primary) | Hook people who saw the news; promise the "so what" | `SpaceX caught the whole rocket. This is the Moon base it will build.` |
| **Searchable explainer** | Rank for queries; evergreen | `NASA's Moon base plan: 81 launches, 30-day stays, a 2028 landing` |
| **Contrast / curiosity with specific anchor** | Reach people not searching; must still deliver | `Apollo left footprints. This time NASA is building a place to stay.` |

**Avoid:** "You won't believe…", "The truth about…", "This changes everything", generic "AI", "Shorts", episode numbers first, month/year before the idea, vague "this" without a concrete noun.

**Rule for Film 002+:** title and film must share the same promise. If the title says "81 launches", the film must show and source 81 launches. Do not use a newsworthy event in the title unless the film actually explains it [YT24].

---

## 3. Descriptions

### 3.1 Official rules (grade A)

From YouTube's description tips [YT11]:

- The description has two parts: what viewers see before "more" (first few lines) and what they see after. Use the **first few lines to describe the video**.
- **Unique description per video** — helps search and differentiates from similar videos.
- Identify **1–2 main terms** and feature them in both title and description.
- Search terms match the text in the description; check the "How viewers find your video" report and put missing query words in naturally.
- Maximum **5,000 characters**.
- Hashtags: up to **3** are shown by the title; more than 60 means YouTube ignores all of them; over-tagging can cause removal; hashtags must be directly related [YT12].
- Tags (Studio's hidden tag field) are mainly for common misspellings and play a minimal role [YT03][YT13].

### 3.2 What the evidence says (grade B/C)

- **Tags and hashtags do not lift views reliably.** 5,099-video within-channel pairs: tags 55.9 % (confidence interval includes 50 %), hashtags 47.7 % — no reliable winner [IN20]. 42,775-video search study: tags secondary, hashtags weak/not proven, query in title/description matters more [IN21]. Creators agree: 4–5 hashtags max "hardly matter" [RD19], tags won't rescue a weak Short [RD19][RD21], BHW replies say descriptions help context, hashtags optional, real growth is thumbnail/title/watch time [BH23].
- **Descriptions help search and classification, not the feed swipe.** They are collapsed under the Short; the first frame does the feed work. But description text is searchable and helps YouTube understand the topic [YT11][YT21].
- **Keyword stuffing is a liability.** No evidence that repeating terms helps; it looks spammy, can violate misleading-metadata rules if irrelevant [YT12][YT24].
- **The description carries obligations no algorithm can replace:** music attribution (Scott Buckley CC-BY), sources, method/transparency, and a clear promise reinforcement.

### 3.3 A description template for Contact Sheet

```
[Line 1: reinforce the title's promise in one plain sentence — the second hook, also the search sentence.]
[Paragraph 2: what the film actually explains, with the 2–4 exact entities a searcher would type (Starship Flight 16, Booster 23, Ship 43, NASA Moon Base, etc.). Facts + dates. No hype.]

Music: 'Track' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au

Sources: [short list with dates].

Written, animated and scored in code. [one-line method/transparency if useful].

#Topic1 #Topic2 #Topic3
```

**Rules of thumb**

1. **First line stands alone.** It may be the only text a viewer sees under the player. It should make sense without the title, but repeat the same promise.
2. **Put the exact search entities in the first paragraph** — not only in tags. If the title says "the Moon base" and the event is "Starship Flight 16", the body should say "Starship Flight 16", "Booster 23", "Ship 43" once each, naturally.
3. **3 hashtags, topical and specific.** `#SpaceX #NASA #MoonBase` is right. Do not use `#fyp #viral #trending #shorts` — unsupported folklore [BH22] that adds noise and can be seen as misleading tagging.
4. **Keep the credit line and sources exact.** They are trust and legal hygiene, and the credit line is how Scott Buckley's Smart Content ID recognises licensed use.
5. **Do not dump links or keywords.** Shorts descriptions are not a place for link farms; comment spam and misleading links are policy issues [YT24].
6. **No AI-slop boilerplate.** Avoid repeating identical "In this video…" paragraphs across every film; YouTube's inauthentic-content review looks at titles, thumbnails and descriptions across the channel [YT22].

---

## 4. Thumbnails

### 4.1 The rules in December 2026

- **Shorts feed never shows a thumbnail** in the swipe view [YT32][IN11]. The first frame is the thumbnail there.
- **Custom Shorts thumbnails are now supported:** Studio desktop → Content → Shorts → edit → Thumbnail → Upload file; 9:16, recommended **2160×3840**, min height 640; verified account; 50 MB desktop limit [YT14]. The rollout began in July 2026 for YPP and broadened through the year; the Help page no longer limits it to YPP, only to verified accounts.
- **Where Shorts thumbnails appear:** channel Shorts tab, Home/Explore/Subscriptions shelves, search results, watch history/TV; not the swipe feed [IN11][IN12].
- **Phone tile crop:** a third-party measurement found every Shorts tile rendered **2:3**, trimming ~150 px off the top and bottom of a 1080×1920 image; the title/view count overlays the bottom quarter on Home/search [IN11]. Treat as a measured layout, not a guaranteed universal crop; verify on a real phone.
- **16:9 on a vertical video is replaced** by an auto-generated 4:5 thumbnail on Home/Explore/Subs [YT14]. Always upload 9:16.
- **A/B testing (Test & Compare) is not available for Shorts** [YT15]. **Dynamic Thumbnails are long-form/past-live only** [YT16]. There is no native A/B for Film 001 as a Short.

### 4.2 What the evidence says about thumbnail design

The data is more contradictory than thumbnail gurus admit. Almost all studies are observational and confounded by niche.

| Claim | Evidence | Confidence | Our reading |
|---|---|---|---|
| **Faces help** | vidIQ 500 breakouts: 69 % face (80 % of top 50) [IN16]; TrendReport 275k thumbs: 62 % of top videos have a face, two faces +9 %, no face −11 % [IN14]; CollabPals creator votes: big face beats no big face 63/100 [IN13]. | C, confounded | Faces correlate with entertainment/vlog/news niches. |
| **Faces may not help once channel/niche is controlled** | HitfactorApp within-channel study: face associated with **−6.4 %** views (95 % CI −9.3 to −3.3), below pre-set practical threshold [IN17]. ThumbnailBench: faces 72 % of top vs 70 % of rest [IN18]. Eden: 84.2 % of breakouts vs 82.2 % of underperformers [IN15]. | B/C | "You must show a face" is not a law. For code-drawn explainers, a strong object/scene can work. |
| **Few words, large and readable** | TrendReport: 1–3 words +11 %, 7+ words −6 % [IN14]; Eden: 4–6 words largest positive gap [IN15]; vidIQ median 5 words among text-bearing breakouts [IN16]; CollabPals: big words beat no words 66/100 [IN13]; Reddit designer: 2–4 word hooks beat long PPT text [RD08]; academic study: text density negatively associated with early views-per-sub [IN19]; YouTube: simple, readable font, not too complex [YT10]. | C/B | **2–4 big words + one strong subject** is the safest zone for Contact Sheet. Do not repeat the whole title. |
| **Contrast and colour matter; brightness alone doesn't** | CollabPals: more colourful 60/100, brightness little effect [IN13]; academic: contrast and saturation positively associated [IN19]; vidIQ: high contrast 56 % of breakouts but stable across tiers (baseline expectation) [IN16]; YouTube says dynamic colour/composition but not complex [YT10]. | B/C | High contrast between subject, text and background so it survives the shrink to ~120–160 px. Test in both light and dark UI. |
| **Text repeating the title is wasteful** | ThumbnailBench: title-repeating text on 33 % of top vs 35 % of rest — no edge [IN18]; common advice: thumbnail text should add a hook, not repeat the title [IN13][RD08]. | C | Use the thumbnail to show the *image* or add a short punch ("CAUGHT", "81 LAUNCHES") that complements the title. |
| **Long text hurts** | Reddit case: adding sizable text to hand-drawn thumbs coincided with CTR 6.6 → 3.3 % at flat retention [RD09]; designer's 346 thumbnails [RD08]; academic text-density finding [IN19]. | C | Keep text short and let artwork breathe. |
| **No-face illustration can work** | YTDiscovery's breakout sample includes 23 no-face thumbnails; example: a highway image with one plain caption, 152,659 views on a 63-sub channel [IN38]. Mark Studios: 12 % of big-channel thumbnails show a cartoon/3D/drawn character, 9 % no face [IN39]. | C | Our all-illustrated, no-face style is not disqualifying. It means the **object/scene and short text** must carry everything. |

**Design rules for Contact Sheet thumbnails**

1. **One subject, large.** A tower catching the booster, the lunar base with the sun behind it, an Earthrise over a habitat — one focal object that fills at least a third of the frame.
2. **2–4 words max**, big, high-contrast, readable at thumbnail size. They may name the subject or add the stake; they must not repeat the full title.
3. **Keep the `cs.` mark and film number, but inside the safe area.** The brand lockup is part of the system, not the hook. Do not let it crowd the hook or sit at the extreme top edge where a 2:3 tile crop may clip it [IN11].
4. **Keep the bottom quarter clear of critical content** on Shorts tiles where title/view overlays appear [IN11].
5. **Check at three sizes:** full 2160×3840, a 2:3 crop, and ~160 px wide next to real YouTube Shorts tiles. If the subject and words are not clear in two seconds at 160 px, simplify.
6. **No AI-generated faces, no fake celebrities, no shocking imagery, no fake UI** — policy and brand [YT26].
7. **Consistency vs variety:** the `cs.` system and warm paper/ink palette stay; the hero image and 2–3 word hook change per film. A grid of 10 distinctive film posters is a stronger channel page than 10 identical templates.

### 4.3 Testing thumbnails for Contact Sheet

- **For Shorts:** no native A/B. A before/after thumbnail change is confounded by time, traffic source and seasonality. Only test when tile impressions are large enough to see a difference (channel Shorts tab/search traffic), and change one thing at a time. Most Shorts get most views from the feed, where thumbnails are invisible — so do not expect a thumbnail change to rescue a feed flop [YT32][IN11].
- **For a long-form cut (future):** use native A/B (up to 3 titles/thumbnails/pairs, watch-time-share winner, up to 2 weeks) [YT15]; titles can be tested separately or paired with thumbnails, and the feature was expanded to multiple titles in Dec 2025 [IN30]. Then Dynamic Thumbnails once eligible (up to 3 thumbs + paired titles, continuous, Home/Watch Next) [YT16]. A 16:9 extended cut of Film 001 is the cleanest way to test packaging scientifically.
- **Practical scoring before upload (no audience needed):** 160 px legibility, 2:3 crop check, grayscale contrast, "what is this about in 2 seconds?" test with 3 people, title/thumbnail coherence.

---

## 5. Pre-upload packaging checklist

- [ ] **Promise:** title, thumbnail and first 3 seconds promise the same thing the film delivers.
- [ ] **Title first 40:** a complete idea before character ~40; no branding/episode number at the start; ≤~60 characters unless clarity needs more.
- [ ] **Search terms:** 1–2 main terms appear naturally in title and first description lines; exact entities (Starship Flight 16, Booster 23, Ship 43…) are in the body if relevant.
- [ ] **Description first line** works alone under the player and repeats the promise.
- [ ] **Sources and music credit** present and exact; method/transparency line brief.
- [ ] **Hashtags:** 3 relevant, no #fyp/#trending/#viral; no misleading tags.
- [ ] **Thumbnail:** 9:16 2160×3840; one subject; 2–4 words; `cs.` + number inside safe area; bottom quarter clear; readable at 160 px and in 2:3 crop; not misleading.
- [ ] **First frame:** strong even with sound off; on-screen text readable above UI; no logo/black fade intro.
- [ ] **Compliance:** not made for kids; AI/alt disclosure correct (stylised 3D is not photorealistic AI); no misleading metadata; no purchased engagement.
- [ ] **One variable at a time:** do not change title, thumbnail and hook style all at once and then guess which worked.
