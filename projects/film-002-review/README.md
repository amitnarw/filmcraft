# Film 002 — Review Dashboard (Filmcraft)

**One page, soft-gray bento style, for reviewing the Film 002 voice bake-off (Round 2), the selected B2 final narration, Scene 1, and the film preview.**

## Where it lives

- **Dashboard + server:** `C:\Users\Narwal\Desktop\Filmcraft\projects\film-002-review\` (this folder)
- **Film 002 media, raw voice audio and review state:** `C:\Users\Narwal\Desktop\projects\remotion\airplane-window-002\` (server reads it through `FILM002_ROOT`, with a default relative path in `server.cjs`)

Open **http://127.0.0.1:5180/**.

If the server is not running, double-click **`START-REVIEW.cmd`** in this folder, or:

```powershell
cd C:\Users\Narwal\Desktop\Filmcraft\projects\film-002-review
node server.cjs
# optional different port: $env:PORT=5181; node server.cjs
```

Node 18+ only. No build step, no npm install, no external network requests.

## What is on the page (owner-selected B2 final voice + historical rounds)

- **Film 002 narration · B2 selected** (top card) - owner-selected **Qwen3-TTS CustomVoice Aiden + emotion instruction** (local open-weight, Apache-2.0, disclosure recorded); config, 10 final raw line takes with directions and timeline placement, buttons to play **Provisional mix · B2 voice + current Cirrus bed** and **Voice stem solo**. Status is clearly provisional: owner final read listening, music choice, sound audition, scene review and final master remain open. Data: `audio\voice\qwen-custom-aiden\voice-ui.json`.
- **Full film** - now plays the **B2 voice + provisional mix** preview (`out\airplane-window-002-b2-preview-1080x1920.mp4`, 53 s, decoded −14.13 LUFS / −1.06 dBTP), with the old clean voice-less preview preserved as baseline.
- **Summary** - `5/5` voices ready and film-ready; pace bar chart A-E is labelled as an engineering fact, not a quality rating; pill now records `Film 002 pick · B2 Qwen Custom Aiden`. Round 2/3 material below is historical audit data; VoxCPM2, Phonon and Ming models were removed from the laptop on 27 Dec 2026, so their files cannot be replayed or regenerated without re-download.
- **Performance + tiles** — voices ready `5/5`, Scene 1 status, film length `0:53`, music next.
- **Voice library** — five documented Round 2 setups on the same ten script lines:
  - **A — Qwen3-TTS 1.7B Base · Voice Design → Clone** (official anchor + reusable clone prompt; Apache 2.0)
  - **B — Qwen3-TTS 1.7B CustomVoice · Aiden** (native English male speaker, plain; Apache 2.0)
  - **C — VoxCPM2 2B · Ultimate Cloning (20 steps)** (reference + prompt audio + exact transcript, normalize on; Apache 2.0)
  - **D — Phonon 31M · Easton** (catalog voice audition; 12 voices tried; Apache 2.0)
  - **E — Ming-3.0-tts 0.5B · IP UK_George** (built-in premium voice, `raw_text=True`; MIT)
  Each row has licence, use-in-film dot, raw pace (wps), generation time, round play button for the untouched full read, and an expandable panel of short tests + setup notes.
- **Scene 1 review** — portrait clip, `Looks good — lock Scene 1` / `Request changes`; saves to the project review files.
- **Full film** - silent 53 s baseline preview plus the B2 voice provisional full preview, what-is-still-missing checklist, old music collapsed reference-only.
- **Same dialogue, every voice** — 10 lines × 5 voices = 50 raw per-line clips + 5 raw full reads. **No atempo, no loudnorm.** Every clip routes through the shared espresso/orange player bar.
- **Emotion / delivery audition (Round 3)** — 25-year-old US male narrator brief, four models only (Qwen Base, Qwen Custom, Ming, Breeze test-only); VoxCPM2 and Phonon excluded. Seven short lines covering neutral, happy, angry, sad, surprised, worried and deadpan/wry; 8 model/mode columns, 53 raw clips + 7 anchor clips. Qwen Base plain vs emotion-anchor clone; Qwen Custom Aiden plain vs instruction; Ming plain clone vs documented EMOTION task; Breeze int4 test-only baseline vs emotion instruction (2 clips missing from int4 runaway). No automated scores.
- **All Round 2 runs** — 43 extra raw clips in 6 groups:
  - Qwen CustomVoice Ryan/Aiden full reads + line-1 plain/instruct screens + VoiceDesign anchor
  - Ming FREEFORM full read (no reference audio) + US_Emma/UK_George/FREEFORM/clone screens
  - VoxCPM2 mode screen on line 1 (Ultimate 10 vs 20 steps, Controllable clone, Voice Design) and line 6 normalize on/off
  - Phonon 31M — all 12 English male catalog voices (full 10-line reads)
  - Breeze TTS 2 int4 — **TEST ONLY, non-commercial**: Voice Design (no reference, cfg 4) + Voice Direction (ref + transcript, cfg 4) screens and full Voice Direction read
  - Round 1 archive (processed with atempo/loudnorm; superseded)

## Data and persistence

- `server.cjs` — static + Range media + API (`/api/state`, `/api/scene/01/decision`, `/api/music/choice`); injects `voiceBakeoff` from `<project>\audio\tts-bakeoff\ui-summary.json` (Round 2 data built by `round2\build_round2_ui.py`).
- `public/index.html`, `public/styles.css`, `public/app.js` — vanilla JS dashboard with local Inter fonts.
- Review writes stay in the project: `review\owner-decisions.json`, `review\review-log.csv`, `review\scene-01-window-hook\OWNER-DECISION.md`.
- Static files load only from `public\`; nothing is uploaded; no edit controls wired.

## QA (27 Dec 2026, Round 2 + Round 3 emotion)

- **Final B2 voice (27 Dec 2026):** Playwright desktop 1360 px + mobile 390 px → **0 console/page/network errors**, no page overflow; new `#final-voice` card with 10 raw line buttons + provisional mix + voice stem; Full film video src switched to `/media/out/airplane-window-002-b2-preview-1080x1920.mp4`; player tests passed for line 1 (5.3 s raw WAV) and the provisional mix (53 s). Captures: `qa\review-ui\b2-final-voice-desktop.jpg`, `b2-final-voice-playing.jpg`, `b2-final-voice-mobile.jpg`. Audio/preview details: `airplane-window-002\audio\voice\qwen-custom-aiden\README.md`. Remaining gate truth: preflight FAIL 64 PASS / 0 WARN / 10 FAIL (draft status + audition scores/flags only).
- **Round 3 emotion section:** Playwright desktop 1360 px + mobile 390 px → **0 console/page/network errors**, no page overflow; 4 model capability cards, 7 line rows, 8 model/mode columns (A1/A2, B1/B2, C1/C2, D1/D2), **53 playable emotion clips + 7 anchors = 60 audio URLs all exist on disk**; missing cells: 1 Ming label gap + 2 Breeze int4 runaways. Shared player tested with Qwen Custom angry clip and the neutral anchor. Captures: `qa\review-ui\round3-emotion-desktop.jpg`, `round3-emotion-playing.jpg`, `round3-full.jpg`, `round3-emotion-mobile.jpg`. Details: `airplane-window-002\audio\tts-bakeoff\round3-emotion\README.md`. Historical models (VoxCPM2, Phonon, Ming) are removed from disk; their preserved WAVs still play if present.
- **Round 2:** Playwright desktop 1360 px + mobile 390 px: **0 console/page/network errors**, **no horizontal overflow**; 5 voice rows (no pending placeholder rows), 11 comparison rows, 55 comparison play buttons, 6 extras groups, 43 extras buttons.
- All **113 audio URLs** referenced by `ui-summary.json` exist on disk.
- Player tested: Aiden line 1 played through the shared player from the comparison table; extras VoiceDesign anchor played; durations/titles update.
- Scene 1 flow (tested earlier; state restored to clean `IN_REVIEW`): request changes → save → approve → locked; no state altered for Round 2.
- Captures in `qa\review-ui\`: `round2-top.jpg`, `round2-full.jpg`, `round2-compare.jpg`, `round2-extras.jpg`, `round2-mobile-top.jpg`, `round2-mobile-full.jpg`; earlier `bento-*.jpg` are the Round 1 captures.

## Files

- `server.cjs`, `START-REVIEW.cmd`, `film.json`
- `public\index.html`, `styles.css`, `app.js`
- `DESIGN-NOTES.md` — reference study, Round 2 notes
- `qa\review-ui\` — captures
- Earlier `public\research.md` — background research note only.
