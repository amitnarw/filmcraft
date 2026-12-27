# Search, AI answers and discovery - SEO / AEO / GEO update (26 Dec 2026)

**Scope:** what Google, Bing and YouTube officially say about search discovery, AI grounding/citations and video metadata as of 25-26 December 2026, and what that means for Contact Sheet packaging. This is an update to - not a replacement for - the 23 December 2026 [YouTube growth dossier](../youtube-growth/README.md) (134 sources).

**Source register:** [sources.md](sources.md) (SG01-SG21; official policy/guidance marked A, official product material B, third-party observation C). Publisher claims and unverified vendor statistics are not used.

---

## Bottom line

1. **On Google Search, AEO/GEO is still SEO.** Google's own guidance describes AI features as grounded in its core Search ranking/retrieval/quality systems, with retrieval-augmented grounding and query fan-out. It explicitly says there is no need for `llms.txt`, special "chunking" rewrites, inauthentic mentions or AI-specific schema. Unique, first-hand, non-commodity content and accurate, current facts matter most. [SG01](sources.md#sg01) [SG02](sources.md#sg02)
2. **YouTube metadata should be useful to people first, then searchable.** YouTube says the title, thumbnail and description matter more than tags; descriptions should be unique, answer what the video is about in the first lines, and naturally feature the 1-2 main terms also present in the title. [SG13](sources.md#sg13) [SG14](sources.md#sg14) [SG15](sources.md#sg15) [SG16](sources.md#sg16)
3. **GEO beyond YouTube points to an owned page.** A YouTube description alone rarely makes a video a cited source. A Contact Sheet page carrying the same facts, caveats and direct primary-source links would be the place for owned-page structured data (`VideoObject`, `Clip`, `SeekToAction`). Video structured data does not apply to YouTube descriptions. [SG03](sources.md#sg03) [SG05](sources.md#sg05)
4. **FAQ rich results are gone; do not build around them.** Google's FAQ documentation says FAQ rich results no longer appear (change dated 7 May 2026, with related Search Console reporting/API support removed during 2026). Visible Q&A can still help a human reader; it is not a rich-result or citation lever. [SG04](sources.md#sg04)
5. **Official measurement exists, but it is not a ranking guarantee.** Google Search Console platform properties support YouTube channels and report Google Search / generative AI visibility, not YouTube in-app views. Bing Webmaster Tools' AI Performance report shows citations across Copilot, Bing AI summaries and select partner experiences. Both are emerging, filtered or delayed, and neither promises citations, traffic or ranking. [SG05](sources.md#sg05) [SG06](sources.md#sg06) [SG07](sources.md#sg07) [SG09](sources.md#sg09) [SG10](sources.md#sg10)
6. **Microsoft's grounding guidance is still SEO fundamentals.** The current Bing Webmaster Guidelines (rewritten February 2026) cover Bing, Copilot and the grounding API: clear structure, explicit facts/definitions, important information visible, accurate titles and logical headings. Structured data "may support clearer grounding but does not guarantee visibility or grounding traffic." [SG08](sources.md#sg08)
7. **Platform rules for Film 003's upload fields are clear.** Title max 100 characters; description max 5,000 characters; up to 3 description hashtags are shown by the title (all still appear in the description and remain searchable); tags play a minimal role and are mainly useful for common misspellings; custom Shorts thumbnails need a verified account and recommend 2160x3840 (9:16, min height 640 px, JPG/PNG, 50 MB desktop). [SG11](sources.md#sg11) [SG12](sources.md#sg12) [SG15](sources.md#sg15) [SG16](sources.md#sg16) [SG17](sources.md#sg17)
8. **The 2:3 Shorts-tile crop is a measured layout, not an official rule.** The existing dossier's third-party observation that some Shorts tiles crop a 9:16 image to 2:3 (about 7.8% off top and bottom) and overlay the bottom quarter is treated as grade C, device-specific evidence (see [youtube-growth/01](../youtube-growth/01-algorithm-and-distribution.md) and [youtube-growth/sources.md](../youtube-growth/sources.md)). Covers still use a central safe area and a clear bottom quarter.

---

## 1. Google Search: what Google actually says about AEO/GEO

- Google's guidance frames optimization for AI features as part of SEO: the AI features use grounding, retrieval and query fan-out built on core Search ranking and quality systems. [SG01](sources.md#sg01) [SG02](sources.md#sg02)
- What it recommends: helpful, reliable, people-first content; unique experience or first-hand substance rather than commodity summaries; accurate, up-to-date facts; clear sourcing and site/author context; high-quality images and video where relevant; pages that are indexed and eligible to be shown (including generative AI features in Search Console).
- What it explicitly says is unnecessary: `llms.txt`, rewriting content into "AI chunks", inauthentic mentions, or a special AI schema. Structured data remains useful for rich results, not as a GEO switch. [SG01](sources.md#sg01)
- **Do not claim:** that a metadata tweak guarantees AI citations, that there is an AI ranking factor, or that Google publishes citation weights. **Do claim only:** that the official guidance is consistent with clear, sourced, accurate, unique content.

## 2. Video structured data, FAQ rich results and owned pages

- Google's video structured-data documentation covers `VideoObject`, `Clip`, `BroadcastEvent` and `SeekToAction` for watch pages you own. These belong on a Contact Sheet page, not in a YouTube description. Key moments/deep links are an owned-page rich-result feature; they are not a way to mark up YouTube's description. [SG03](sources.md#sg03)
- FAQ rich results no longer appear in Google Search. Google's FAQ documentation gives a 7 May 2026 change date; support in Search Console reporting/Rich Results test/API was removed during 2026. Visible question-and-answer sections can still be good human-readable structure, but FAQ schema should not be added in expectation of a rich result or citation. [SG04](sources.md#sg04)
- **Practical route for Contact Sheet (secondary, optional):** publish an owned page with the same 51.6 s facts, caveats, dates and direct primary-source links; mark up the embedded video with `VideoObject` and describe what is visibly on the page. Do not expect a FAQ rich result, and do not treat the page as a citation guarantee.

## 3. Measurement: Search Console platform properties and Bing AI Performance

- Google Search Console **platform properties** support YouTube channels. They are for tracking Google Search clicks, impressions, queries and generative AI visibility/query groups for that channel - not YouTube in-app views or Shorts-feed analytics. Rollout is gradual and data can take days. Property groups are also rolling out. [SG05](sources.md#sg05) [SG06](sources.md#sg06)
- The Search Console **Generative AI performance report** shows clicks, impressions and CTR for generative AI features. It is a visibility measurement; it does not expose a ranking formula. [SG07](sources.md#sg07)
- Bing Webmaster Tools' **AI Performance** public preview reports how content is cited in Microsoft Copilot, AI-generated summaries in Bing and select partner integrations, including URLs referenced and grounding queries. The docs describe filtered/aggregated data, not individual long-tail queries; later 2026 expansions were not evaluated for this brief. [SG09](sources.md#sg09) [SG10](sources.md#sg10)
- **Interpretation:** record what is visible, label it observational and do not attribute causation to one title, hashtag or thumbnail change. A YouTube video's performance inside YouTube is still primarily visible in YouTube Studio.

## 4. Bing and Copilot grounding guidance

- The current Bing Webmaster Guidelines (rewritten February 2026) say SEO fundamentals still apply to grounding and AI experiences. They ask for clear structure, accurate titles/meta, logical H1-H6, explicit facts and definitions, important information visible on the page, and avoidance of ambiguous references. [SG08](sources.md#sg08)
- Structured data "may support clearer grounding but does not guarantee visibility or grounding traffic", and must match visible content. `nosnippet` / `data-nosnippet` can limit Copilot citation quality. [SG08](sources.md#sg08)
- **Boundary:** this is guidance for web content/owned pages. There is no official basis here for claiming that it directly changes YouTube's recommendations or YouTube Search ranking.

## 5. YouTube official rules checked for this refresh

| Area | Official position (26 Dec 2026 check) | Source |
|---|---|---|
| Upload fields | Title max **100 characters**; description max **5,000 characters** | [SG16](sources.md#sg16) |
| Description | First lines matter; make each description unique; identify 1-2 main terms and feature them in title and description | [SG13](sources.md#sg13) |
| Title | Accurate; succinct; most important words first; save episode numbers/branding for the end; limit ALL CAPS/emoji | [SG14](sources.md#sg14) |
| Hashtags | Up to **3** appear by the title; all remain in the description and searchable; >60 are all ignored; over-tagging can cause removal; unrelated/misleading hashtags are prohibited | [SG12](sources.md#sg12) |
| Tags | Title, thumbnail and description are more important; tags mainly help common misspellings and play a minimal role; excessive description tags violate spam/deceptive policies | [SG15](sources.md#sg15) |
| Shorts upload | Up to **3 minutes**, square or vertical | [SG17](sources.md#sg17) |
| Custom Shorts thumbnails | Verified account required; custom video and Shorts thumbnails; recommend **2160x3840** for Shorts (9:16), minimum height 640 px; JPG/PNG; **50 MB desktop**; Studio -> Content -> Shorts -> edit -> Thumbnail -> Upload file; vertical videos with 16:9 thumbnails are replaced by an auto-generated 4:5 thumbnail on Home/Explore/Subscriptions | [SG11](sources.md#sg11) |
| Translated metadata | Adding translated titles/descriptions may increase reach and discoverability; Studio -> Subtitles -> Add language -> Title and description -> Publish | [SG18](sources.md#sg18) [SG19](sources.md#sg19) |
| Chapters | Owned chapters need at least three ascending timestamps starting at 00:00 and a 10 s minimum; not useful for a 51.6 s Short | [SG20](sources.md#sg20) |
| AI disclosure | Realistic AI-generated/altered content must be disclosed; non-realistic animation and minor production assistance are listed as not requiring disclosure. Transparency about synthetic narration remains in the description while the voice is a placeholder | [SG21](sources.md#sg21) |

**Film 003 caveat:** the video is stylised procedural Three.js/WebGL CG with a Rocketbox character and a synthetic local VoxCPM2 narration; it is not a photorealistic synthetic scene. The disclosure decision still belongs to the uploader at posting, and the placeholder-voice line stays until the final anchor voice is approved.

## 6. What this changes for Film 003

| Field | Decision | Why |
|---|---|---|
| Title | `Why Is Your Power Bill Going Up? AI Is Part of It` (49 chars) | Exact viewer question in the first 31 chars, complete before the 32-char feed mark; puts the "part of" guard in the title; "AI" and "power bill" are the two main terms |
| Description | 3,725 ASCII characters / bytes; direct-answer lead; question-shaped sections; exact entities; primary sources; caveats; method; voice note; 3 hashtags | Under 5,000 on both a character and UTF-8 byte count; front-loaded answer; unique and sourced; no keyword stuffing or claim drift |
| Hashtags | `#PowerBills #DataCenters #PJM` | Three topical hashtags, all shown by the title; no `#AI` (generic), `#Shorts`, `#fyp` or claim-framing tags |
| Tags | 14 exact-entity/question/spelling variants (321 chars) | YouTube says tags are minor; use exact entities and common misspellings, not a keyword dump |
| Pinned comment | 4 direct primary-source links + key limits + optional genuine follow-up question | Source transparency and a readable caveat block near the top; no engagement bait |
| Thumbnail | New 2160x3840 C1 "WHO PAYS?" cover + 1080x1920 fallback; A1 "PART OF IT." alternate | Native Shorts spec; Contact Sheet lockup; claim-safe question; caveat moved into the central 2:3 area and bottom quarter kept clear |
| Research boundary | Do not generalise Film 003's metadata into a guaranteed GEO formula | Official guidance offers eligibility and good-practice principles, not a citation or virality guarantee |

## 7. Rejected or not relied on

- `llms.txt`, "AI chunking", special AI schema, keyword stuffing, excessive hashtags/tags, unrelated hashtags and engagement bait.
- FAQ schema expecting rich results or AI citations.
- Unverified vendor "YouTube is cited in X% of AI answers" or "AI citation share" statistics (for example vendor blogs promoting their own AI-visibility product). They were not used in this brief or in the upload copy.
- Claims that a title, tag, hashtag or description tweak guarantees citations, ranking or virality.
- The old Utility Dive 23 Dec 2026 link in the pre-refresh description returned **404** on 26 Dec 2026 and was removed from the upload copy. The old CRS URL was replaced with a verified direct PDF link. Re-check every link before posting.

## 8. Limits and maintenance

- Official pages checked 25-26 December 2026. Search/AI features change quickly; re-check before any later launch or experiment.
- Google/Bing guidance and Search Console/Bing reporting are general search/grounding policy, not YouTube ranking documentation. Keep official policy (A), official product documentation (B), independent observation (C) and vendor claims (D) separate.
- **No public source knows ranking weights, and nothing here guarantees AI citations, search rankings or virality.**
