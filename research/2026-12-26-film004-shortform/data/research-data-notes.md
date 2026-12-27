# Data notes — Film 004 short-form research

All files in this folder are snapshots taken for the 26 Dec 2026 dossier. They are not live feeds and should be re-pulled before quoting in a future document.

## Primary YouTube samples

- **Method:** public YouTube uploads/shorts pages via `yt-dlp` on 26 Dec 2026. View counts are public views/lifetime totals at pull time (not engaged views, not watch-through). Subscribers/views are rounded differently by YouTube and third-party trackers.
- **`zack-latest-400.csv`** — latest 400 uploads from Zack D. Films' uploads playlist `UUvz84_Q0BbvZThy75mbd-Dg`, pulled 2026-12-26T17:06:24 UTC. Columns: position in latest-first playlist, video ID, title, duration (s), views, pull timestamp.
- **`zack-top30.csv`** — top 30 of that same 400 by views (rounded-to-millions in the README table; exact values here).
- **`zack-summary.json`** — generated from `zack-latest-400.csv`: median/mean/deciles, duration bins, opening-title groups and approximate keyword topic tags. Category tags are overlapping regex matches, not mutually exclusive human codes; treat as directional.
- **`ricks-3d-sample-24.csv`** — 24 Ricks Clips Shorts in the 3D story cluster, 11 Oct–26 Dec 2026, individually looked up via public Shorts pages. Views/likes at pull time (26 Dec 2026).
- **`ricks-20-script-study.csv`** — secondary dataset transcribed from YTPuller's 20-Short transcript study (published 13 Dec 2026; captions pulled 3 Dec 2026; uploads 21 Oct–22 Nov 2026). Views are those reported by YTPuller on 3 Dec 2026, not a direct pull. Source: https://ytpuller.com/blog/ricks-clips-script-structure
- **`johnny-harris-shorts-sample.csv`** — 16 top/tracked Johnny Harris Shorts; public metadata via yt-dlp on 26 Dec 2026. Dates in UTC. The set is a non-random selection of high-view Shorts from 2023–2026 used to compare topic/era patterns, not a complete Shorts catalogue.

## Third-party benchmark tables

- **`shorts-rpm-by-country.csv`** — AIR Media-Tech / MilX 2026 dataset across 274 channels that mix in Shorts, 12-month medians; per 1,000 engaged views, after YouTube's share. Directional network sample, not official YouTube rates. US ~41× India claim belongs to these figures. Source: https://air.io/en/air-data-findings/what-is-youtube-shorts-rpm-in-your-niche-in-2026 and https://air.io/en/monetization/what-rpm-can-you-expect-from-shorts-in-2025
- **`longform-rpm-by-niche.csv`** — AIR Media-Tech 274/300-channel Studio dataset, median long-form RPM with P25–P75. Third-party, network sample; not official. Source: https://air.io/en/air-data-findings/which-youtube-niche-makes-the-most-money-in-2026-ranked-by-real-rpm-and-cpm
- **`sponsorship-cpm-by-niche.csv`** — ThoughtLeaders 2026 sponsorship CPM by niche (median deal CPM, not AdSense RPM). Third-party. Source: https://www.thoughtleaders.io/research/stats/youtube-sponsorship-cpm-by-niche
- **`sponsorship-fees-by-subscriber-tier.csv`** — Kolect 2026 agreed-fee benchmark (median one-video fee, middle half). Third-party and based on Kolect client programs; not a guarantee. Source: https://www.kolect.ai/guides/youtube-sponsorship-cost
- **`publishing-time-studies.csv`** — compilation of 2026 upload-time studies; sample sizes and metrics differ; the studies conflict on direction and effects are small. Use only as context, not a rule. Sources are linked in README §8 and §11.

## Official sources vs third-party

- Official YouTube rules/facts (YPP thresholds, 45% Shorts share, Feb 2027 10M qualified Shorts view requirement, publish-time guidance) are cited in README §7–§8 and §11. Those are policy/guidance, not earnings promises.
- All view/RPM/CPM numbers from creators or trackers are observational snapshots and may reflect audience, niche, season or sample bias. No guarantee of views, ranking, sponsorship or income is made or implied.
- Sound findings for Film 003 are from the local v5 audio report and the owner's listening verdict (2/10). `AUDIO-REPORT-V5.md` records 98 synthesised cues, no samples, no music library, levels set numerically and "SFX remain un-auditioned."
