# Design notes — Film 002 Review Dashboard

**Owner brief (27 Dec 2026):** make the UI look like the supplied reference screenshot — a modern soft-gray bento dashboard with white rounded cards, an orange accent, a dark espresso feature card, bar/sparkline charts, metric tiles and a clean data table.

## Reference breakdown (Image 1)
- **Canvas:** neutral soft gray `#ECECEB`; generous outer spacing; no hard borders.
- **Cards:** large rounded corners (24–28 px); white main cards + light-gray soft cards; very light shadows.
- **Colour system:** dark navy/black text; muted gray captions; one strong orange `#E8562B` accent; peach `#F4B49D` secondary tint; deep espresso `#2D211B` feature card with orange sparkline. Status dots only green / red / orange.
- **Type:** compact geometric Inter-like sans; small muted captions (10–12 px), heavy dark values (24–28 px) with tight tracking, section titles 23–25 px.
- **Components:** Summary card with 2 big metrics split by a hairline + rounded bar chart; “Performance” heading with circular icon buttons and three metric cards (two white, one dark with sparkline); 2×2 soft stat tiles with icon circles, orange delta text and big values; white table card with uppercase column headers, coloured status dots and row hairlines.

## Research used
- **Kids / low-friction UX:** NN/g — [Design for Kids Based on Their Stage of Physical Development](https://www.nngroup.com/articles/children-ux-physical-development), [Children’s UX: Usability Issues](https://www.nngroup.com/articles/childrens-websites-usability-issues); Smashing Magazine — [A Practical Guide To Designing For Children](https://www.smashingmagazine.com/2024/02/practical-guide-design-children) (18–19 px text, ≥75×75 px tap targets, feedback on every action, don’t patronise); Google — [Designing engaging apps — Building for kids](https://developers.google.com/building-for-kids/designing-engaging-apps); UK DfE — [Designing for young people](https://design-histories.education.gov.uk/find-a/designing-for-young-people) (minimal words per screen, scannable).
- **Approval flows:** Approval Studio — [Client Approval Done Right](https://approval.studio/blog/client-approval-done-right) (Simple Mode: approve + request changes only); Ajju Iglesias — [Client Portal Permissions & Approvals](https://www.ajjuiglesias.com/blog/client-portal-permissions-approvals) (one decision per item; feedback separate from approval; say what approval means); Assembly — [Content approval workflow](https://assembly.com/docs/apps/content-approval-workflow) (clear states, comment required for changes).
- **Audio player patterns:** visually reviewed reference screens Luminary (list with circular play buttons) and IDAGIO (dominant play/pause, simple progress bar, elapsed/total time) from UI Discovery; [MGD — Music player UI examples](https://madegooddesigns.com/inspiration/ui/music-player-ui); [Sonaar — Responsive Audio Player Design](https://sonaar.com/blog/responsive-audio-player-design-best-practices); [mobileappdesign.io — Audio player UI](https://www.mobileappdesign.io/blog/audio-player-ui) (persistent mini-player, plain progress bar over fake waveform).

## How the reference maps to Film 002
| Reference element | Film 002 dashboard |
|---|---|
| Summary card + bar chart | Voices ready 5/5, film-ready 4/5; bars A–E = each voice's reading pace in words/sec; orange = allowed in film, peach = test only |
| Performance 3 cards | Voices ready 5/5, Scene 1 clip 0:11 with live status, dark espresso “Next step · Pick a voice” card linking to the voice table |
| 2×2 soft tiles | Scene 1 clip, Film length 0:53, Film-ready voices 4/5, Music next |
| Top keywords table | **Voice library** table: voice, use-in-film dot, pace, made-in seconds, round play + expandable short tests/notes |
| — (added for the owner) | **Same dialogue, every voice** comparison table: lines 1–10 × 5 voices = 50 play cells + 5 full-read cells; Breeze column marked red Test only |
| — (day-to-day review) | Scene 1 review card (portrait video + orange approve + request-changes note box) and Full film card (preview + checklist + collapsed old music) |
| Bottom-right visual language | Shared espresso/orange player bar with title, pause, seek, elapsed/total time; same on all clips |

## Behaviour
- One shared `<audio>` element; play buttons across the table, matrix, chips and old songs all route through the espresso player bar. Clicking the same clip toggles pause; clicking another switches; active row/bar/letter highlights in orange.
- Row chevron opens short line tests (lines 1, 6, 9), raw full read, licence + timing notes; stays in place without page reload.
- Scene 1 decision copy explains the consequence (“locks Scene 1 and unlocks Scene 2”); Request changes simply reveals the note box. Saves go to the existing local API/files.
- Responsive: ≤900 px stacks the two bento columns; ≤660 px condensed bars, 1-column performance cards, flex reflow voice rows, horizontal-scroll wrapper for the 5-column comparison matrix (no page overflow).

## Evidence
- `qa/review-ui/bento-top.jpg` — 1360 px top of dashboard (Summary, Performance, tiles, Voice library).
- `qa/review-ui/bento-full.jpg` — full desktop page incl. Scene 1, Full film, line comparison table.
- `qa/review-ui/bento-compare.jpg`, `bento-compare-playing.jpg` — line-by-line comparison and shared player in action.
- `qa/review-ui/bento-mobile-top.jpg`, `bento-mobile-full.jpg` — 390 px mobile checks.
- Playwright: 0 page/console errors, no horizontal overflow, 5 rows, 11 comparison rows, 55 comparison play buttons; player tested (full read, line clip, short-test chips), Scene 1 changes/approve save + clean-state restore tested.

## Round 2 update (27 Dec 2026)
- Dashboard moved under Filmcraft: `Filmcraft\projects\film-002-review\`; server reads media from `projects\remotion\airplane-window-002\`.
- Round 2 replaces the old five columns with the documented setups (Qwen Base clone, Qwen CustomVoice Aiden, VoxCPM2 Ultimate, Phonon Easton, Ming IP UK_George). All primary clips are raw (no atempo, no loudnorm). The pace chart is explicitly labelled "engineering fact, not a quality rating".
- New `All Round 2 runs` card below the comparison matrix lists the remaining 43 raw clips in six groups (Qwen variants, Ming FREEFORM/screens, VoxCPM2 screen, 12 Phonon catalog voices, Breeze test-only, Round 1 archive).
- Owner listening order recorded: Qwen > VoxCPM2 > Phonon > Breeze > Ming. No invented numeric score fields exist in the data or UI.

## Round 3 update (27 Dec 2026)
- Added `Emotion / delivery audition` card between the line-by-line compare table and `All Round 2 runs`. Four models only (Qwen Base, Qwen Custom Aiden, Ming, Breeze int4 test-only); VoxCPM2 and Phonon excluded by owner.
- One 25yo US male voice brief, shared Qwen VoiceDesign neutral anchor for Qwen Base / Ming / Breeze Voice Direction, emotion-directed anchors for Qwen Base's second route. 7 emotion lines, 8 model/mode columns, 53 playable raw clips + 7 anchors; no dummy score fields.
- Breeze stays red/test-only/non-commercial; its community int4 build has periodic runaway generation; runaway seeds discarded and retried, with two clips missing, shown as explicit missing cells instead of fake audio.
- Captures: `round3-emotion-desktop.jpg`, `round3-emotion-playing.jpg`, `round3-full.jpg`, `round3-emotion-mobile.jpg`.

## Final B2 narrator update (27 Dec 2026)
- Added top `Film 002 narration · B2 selected` card (`#final-voice`): config + disclosure, 10 raw final line takes with per-line direction/timeline placement, primary button for the 53 s provisional mix (B2 voice + current Cirrus bed), secondary voice-stem solo button. Shared player handles it unchanged.
- `Full film` now plays the provisional B2 preview (`out/airplane-window-002-b2-preview-1080x1920.mp4`) and says clearly it is not final; old clean voice-less preview remains the baseline artifact.
- Data comes from `audio/voice/qwen-custom-aiden/voice-ui.json`, loaded by `server.cjs` as `finalVoice`; no edits to historical Round 2/3 shares.
- Test-only/non-commercial Breeze excluded; VoxCPM2/Phonon/Ming removed from the laptop; raw previews remain audit history.
- Captures: `b2-final-voice-desktop.jpg`, `b2-final-voice-playing.jpg`, `b2-final-voice-mobile.jpg`.
