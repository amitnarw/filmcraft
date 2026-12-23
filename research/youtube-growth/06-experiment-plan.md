# 06 — Experiment plan: how we learn without fooling ourselves

**Purpose:** turn the research into a small number of clean tests that fit a new channel with modest traffic. The first job is not "optimise"; it is to establish a reliable baseline and avoid mistaking noise for a pattern.
**Constraints:** Shorts cannot use YouTube's native A/B testing or Dynamic Thumbnails [YT15][YT16]. Most early films will have too few impressions for statistical confidence. Therefore: test **across films**, one variable at a time, and treat results as directional until the sample is large enough.

---

## 1. Metrics: what to record for every film

Record from YouTube Studio → Content → Shorts → Analytics (export or copy into the log weekly). Use **per-film values**, not channel averages.

| Metric | Why | Where | Notes |
|---|---|---|---|
| **Engaged views** | The meaningful reach metric; what feeds analytics/monetisation [YT17][YT40] | Advanced mode / Content | Do not use raw "views" as the quality signal. |
| **Stayed to watch** | Hook/first-seconds performance [YT07][YT08] | Reach / How viewers engaged | YouTube: percentage of times viewers stayed past initial seconds. No threshold. |
| **Average view duration (AVD)** | How long those who stayed kept watching | Engagement | Compare only similar lengths. |
| **Average percentage viewed** | Completion/rewatch among those who stayed | Engagement | >100 % signals loops/rewatch. |
| **Likes / hearts per 1,000 engaged views** | Positive satisfaction proxy | Engagement | Hearts replaced likes in Shorts in Jun 2026 [YT20]. |
| **Comments per 1,000 engaged views** | Conversation/community | Engagement | A low comment rate is normal; one 16k-Shorts study found a median of 0.518 comments per 1,000 public views (IQR 0.11–1.43; p95 5.32) [IN41]. Use only as rough context, not a target. |
| **Shares per 1,000 engaged views** | Strong satisfaction / external spread | Engagement | Important for "would send to a friend" content. |
| **Subscribers gained per 1,000 engaged views** | Conversion to the series | Audience | More meaningful than raw subs. |
| **Shown in feed / impressions** | Distribution volume | Reach | Do not confuse exposure with quality. |
| **Traffic source mix** | Where views come from: Shorts feed, Search, Channel pages, Browse, External | Reach → How viewers find | Tells us whether title/description/thumbnail surfaces are working. |
| **New viewers % / returning viewers** | Whether the film reaches beyond the core | Audience | Important for topic-neutral expansion. |
| **Title-changed / thumbnail-changed date** | For interpreting shifts | Manual log | Note any change. |

**Do not record as targets:** raw views target, "70 % stayed", "CTR > X %", comment count. Those are either unavailable, length-dependent or folklore. Use **your own last 5–10 films** as the baseline.

**One thing Studio does not show:** per-video post-watch survey results, the exact "not interested" rate, or algorithm weights. We infer from proxies.

---

## 2. Establish the baseline first (Films 001–005)

Do not run "tests" on Films 001–003. Let them be the baseline. For each film record the metrics above and one qualitative note: what was the hook, what was the promise, what did comments say.

After five films, calculate:

- median **stayed to watch**
- median **average % viewed**
- median **engaged views**
- median **likes + comments + shares per 1,000 engaged views**
- median **new viewers %**
- typical **traffic mix**

The medians become the benchmark. A film is "above baseline" or "below baseline", not "good" or "bad" in the abstract.

**If the channel is brand new and gets few hundred views per film:** that is normal; the first batch is mostly test audiences [IN33][IN34][RD02][RD19]. Do not read a 200-view film as a failure of the format. The goal in month one is learning, not a hit.

---

## 3. Test queue (one variable per test; 3–5 films per condition)

### Test 1 — Hook style (highest priority)
**Question:** which opening earns the highest stayed-to-watch for Contact Sheet films?
**Conditions** (rotate in blocks, not randomly within the same week):
- **H1 Cold open on action** — the catch/launch/surface event fills frame 0, no text card, first spoken line names the stake.
- **H2 Cold open on a question/promise** — striking image + on-screen question/claim in the first second, answered by the film.
- **H3 Result first, then flashback** — show the outcome, then "Three days earlier…" explanation.

**Hold constant:** series look, score style, 60 s target length, topic type (science/space news if possible), thumbnail formula.
**Read:** stayed to watch, average % viewed, AVD of comparable lengths.
**Decision rule:** if one style is above the channel median stayed-to-watch on at least 3 of 4 films and the other styles are not, adopt it as the default for that story type. If differences are <5 points, no winner; keep variety.

### Test 2 — Length band
**Question:** does 45–55 s, 55–70 s or 70–90 s retain better for the same kind of story?
**Conditions:** L1 45–55 s, L2 55–70 s, L3 70–90 s.
**Hold constant:** hook style, topic type. **Read:** average % viewed and AVD (not raw AVD across lengths), engaged views, stayed to watch.
**Watch out:** length is confounded with story complexity. A longer film that needs the time is not "too long"; a short film that rushes the payoff is not "efficient". Use editorial judgment with the numbers.
**Decision rule:** prefer the band with the best average % viewed and no drop in engaged views; do not chase completion by cutting substance.

### Test 3 — Title formula (across films)
**Question:** does a news-peg + explainer title or a number-led explainer title produce more search/channel-page views and better retention?
**Conditions:**
- T1 News peg + payoff: `SpaceX caught the whole rocket. This is the Moon base it will build.`
- T2 News peg + number: `SpaceX caught the whole rocket. NASA's Moon base needs 81 launches.`
- T3 Searchable/number-led: `NASA's Moon base plan: 81 launches, 30-day stays, a 2028 landing`

**Hold constant:** thumbnail, hook style, length, topic type.
**Read:** search + channel-page engaged views (not feed, where the title is mostly overlaid), plus stayed-to-watch to ensure the title still matches the hook. Search traffic is low for Shorts, so this test may take many films; treat as secondary.
**Native option:** run a proper **Title-only A/B** on a 16:9 long-form version, where YouTube splits traffic and picks by watch-time share, not CTR [YT15]. Needs advanced features and thousands of impressions per arm; many tests end "Performed same" or "Inconclusive" [RD11][RD13].

### Test 4 — Thumbnail concept (tiles only; long-form preferred)
**Question:** does a tile-first thumbnail (catch action + 2–3 words) beat the film-poster thumbnail ("The Moon Gets a Blueprint") on tiles/search/channel page?
**Conditions:** A poster, B "CAUGHT", C "81 LAUNCHES".
**Problem:** no native A/B for Shorts [YT15]; tile impressions may be small, and feed views never see the thumbnail [YT32][IN11]. For Shorts, this is at best a **sequential** test with a confound; do not overinterpret.
**Better path:** put the same packaging question into a 16:9 long-form version and use native **A/B** (thumbnail-only or title+thumbnail) and later **Dynamic Thumbnails** [YT15][YT16]. For the Short, choose the thumbnail from design principles + a small blind test with 3–5 people before launch.

### Test 5 — Series / packaging system
**Question:** does enrolling films in a Shorts series / consistent "No. NNN" system increase returning viewers, session depth, or subscribers per 1,000 engaged views?
**Method:** compare the first 5 films before series enrolment with the next 5 after (if enrolment becomes available). **Read:** returning viewers %, subscribers per 1,000, traffic from channel pages/Shorts tab.
**Confound:** time, topic, audience growth. Treat as directional; do not attribute all change to the series.

### Test 6 — Release speed on news
**Question:** for a news peg, does publishing within ~24 h of the event beat publishing 3–7 days later (when competition has more clips but less freshness)?
**Method:** log "hours from event to publish" for each news film and compare engaged views in the first 48 h and 7 days. **Confound:** topic size and event importance. Only compare films of similar topic scale.
**What not to test:** hour of day. YouTube says publish time has no known long-term effect [YT42]; studies disagree and show tiny differences [IN22][IN23][IN24]. For news, freshness matters more than the clock [IN33].

### Test 7 — Description search entities
**Question:** does adding the exact event entities (Starship Flight 16, Booster 23, Ship 43) to the first paragraph increase search traffic?
**Method:** Film 001 revised description vs later films following the same template; or a long-form cut with a title/description change. **Read:** search views and search terms in "How viewers find your video". Search is a small share for Shorts, so only a large difference is meaningful.

---

## 4. How to avoid fooling yourself

1. **One variable at a time.** If you change hook, length and topic together, you learn nothing about which caused the result.
2. **Use medians and at least 3–5 films per condition.** One hit or flop is not a pattern.
3. **Do not call a winner on tiny gaps.** 1.1 % vs 1.6 % CTR at 1.2k/1.4k impressions [RD10] or 1.2k vs 1.4k views is noise. Reddit A/B users with 95k–107k subscribers often see 49.5/50.5 results; even 16k-sub channels only get a clear winner ~1 in 5 tests [RD13][RD11].
4. **Native A/B requires volume.** A small channel's launch tests often end inconclusive or with too few impressions [IN26]; one 1:12 video on a small animation channel did get a 69.3/30.7 result after ~21k impressions [RD12]. Do not expect that every time.
5. **Read the right metric for the question.** Title/thumbnail tests are about getting the right viewer to click and stay; the native tool uses watch-time share, not CTR [YT15]. For hook tests, stayed-to-watch; for mid-film, average % viewed; for satisfaction, hearts/comments/shares/subs.
6. **Beware seasonal and platform-wide swings.** Topic interest, competition and seasonality are official external factors [YT04]; simultaneous drops across many creators are reported [RD17][RD18]. Compare films published close together when possible.
7. **Write down the hypothesis before publishing.** The log template below makes hindsight bias harder.
8. **Do not change a running Short's title/thumbnail during a test window.** Native A/B stops if metadata changes [YT15]; sequential tests become unreadable.

---

## 5. Eight-week starter plan

| Week | Publish | Research action | Log |
|---|---|---|---|
| 1 | Film 001 (launch) | Launch checklist; pin sources; reply to comments. No experiments. | Baseline record; note traffic mix and any comment themes. |
| 2 | Film 002 | Keep H1 cold-open style; choose topic via Studio Trends / news. | Baseline record; compare stayed-to-watch with Film 001. |
| 3 | Film 003 | Start deliberately alternating hook styles: H2 for Film 003. | Record metrics; do not change thumbnails after 48 h. |
| 4 | Film 004 | H3 result-first if story fits. | First informal comparison of H1 vs H2/H3 across films. |
| 5 | Film 005 | H1 again (control). | Calculate 5-film medians; write a one-page baseline summary. |
| 6 | Film 006 | First length test: L2 55–70 s (if Films 001–005 were ~60 s, keep 60 s as control and make 006/007 deliberately 45–55 s or 70–85 s). | Compare average % viewed, not raw views. |
| 7 | Film 007 | Same length condition as Film 006; hold hook/style. | Second data point. |
| 8 | Film 008 | Review; choose the best-supported hook + length combination for month 3. | Write "what we believe now / what we will test next". |

**Throughput:** one film per week is enough for learning if each film is treated as a deliberate data point. Two per week is fine if quality holds; do not increase volume at the cost of distinct stories (inauthentic-content risk [YT22]).

---

## 6. Experiment log template

Copy this into a table (or a spreadsheet) in this folder when experiments start.

| Field | Example |
|---|---|
| Film No. / title | `No. 003 — Starship is home…` |
| Publish date/time (local + UTC) | `2027-01-05 09:00 UTC` |
| Event date (if news) | `2027-01-04` |
| Hours from event to publish | `~20 h` |
| Topic / category | Space / NASA / Starship |
| Length (s) | `58.4` |
| Hook condition (H1/H2/H3) | `H2` |
| Title formula (T1/T2/T3) | `T2` |
| Thumbnail concept (A/B/C) | `B` |
| Description template | `v1 + exact entities` |
| Hypothesis | `H2 will raise stayed-to-watch by ≥5 pts vs H1 baseline` |
| Engaged views (7 d) | `…` |
| Stayed to watch % | `…` |
| AVD / avg % viewed | `…` |
| Likes+comments+shares per 1k engaged | `…` |
| Subs per 1k engaged | `…` |
| Traffic mix | `Shorts feed 82 %, search 8 %, channel 5 %, external 5 %` |
| New viewers % | `…` |
| What we changed vs last film | `Hook style only` |
| Decision / next test | `Keep H2 for explainer stories; repeat 2×` |
| Notes | `Comments asked about habitat; consider Film 004` |

---

## 7. Decision rules (write these on the wall)

- **Hook problem:** stayed to watch is more than ~10 points below our median on 2+ films with the same hook style → change the opening approach for the next films. (The 10-point figure is an internal heuristic, not a YouTube threshold.)
- **Middle problem:** stayed to watch is at/above median, but average % viewed is below median → shorten setup, move payoff earlier, cut tangents. Do not change the hook.
- **Satisfaction problem:** retention is fine, but hearts/comments/shares/subs per 1k are below median → sharpen the payoff, ask a genuine question, strengthen the series promise. Check whether the topic promised a different audience than it delivered.
- **Packaging problem:** feed retention is fine, but search/channel-page traffic is very low → improve title/description/thumbnail (or test them on a long-form cut). Do not expect a Shorts thumbnail to fix feed distribution.
- **No problem, just small numbers:** fewer than ~1,000 engaged views per film and no consistent pattern → keep executing the checklist; do not overhaul on noise.
- **Never:** change the video file after publishing; re-upload; buy views; alter multiple variables at once; declare a winner from one film.

---

## 8. What success looks like (without fantasy numbers)

- **Month 1:** five films shipped, baseline medians recorded, no policy/credit issues, first qualitative feedback from comments.
- **Month 2:** at least one hook style shows a consistent stayed-to-watch advantage over 3+ films; episodes are faster to produce and package.
- **Month 3:** median stayed-to-watch and average % viewed are trending up against our own baseline; search/channel-page traffic is non-zero; subscribers per 1,000 engaged views are rising.
- **Longer term:** a recognisable series where a meaningful share of viewers watch more than one film; optionally a long-form cut giving us native A/B data and watch hours for 2027.

A breakout is partly luck; a rising baseline is not.
