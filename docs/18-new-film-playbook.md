# 18 — New-film playbook (canonical)

**Status:** canonical for every new Contact Sheet film. Where an older skill or note conflicts with this file, this file wins.

**Companion docs:** [`19-scene-by-scene-review.md`](19-scene-by-scene-review.md), [`20-music-selection-and-review.md`](20-music-selection-and-review.md), [`21-craft-rules.md`](21-craft-rules.md), [`22-review-ui-phase1.md`](22-review-ui-phase1.md).

**Research record:** [`research/2026-12-26-shortform-explainer/`](../research/2026-12-26-shortform-explainer/README.md) and [`research/2026-12-27-craft-teardown/`](../research/2026-12-27-craft-teardown/README.md). **Realistic picture (sourced kit + baked light + physical cloth):** start from [`research/2026-12-31-realistic-picture-pipeline-reuse.md`](../research/2026-12-31-realistic-picture-pipeline-reuse.md); findings in [`research/2026-12-30-realistic-picture-assets-bake-cloth/`](../research/2026-12-30-realistic-picture-assets-bake-cloth/README.md) and [`research/2026-12-31-film001-v5-locks-and-fixes/`](../research/2026-12-31-film001-v5-locks-and-fixes/README.md).

---

## 1. The lane

> **An ordinary thing, behaving strangely — and the true reason why.**

- One familiar object or experience the viewer can picture from the title.
- One built-in contradiction or odd detail.
- One physical mechanism, revealed late.
- 45–55 seconds; allow up to 60 only when the story genuinely needs it, never pad.
- Source-backed, warm, editorial, hand-coded. Not a policy or estimate film.

## 2. Strategy and audience

- **Shorts are the reach engine.** Long-form companions and sponsorships are a later layer after the format is proven.
- **English-speaking high-RPM audience:** United States → Australia → United Kingdom → Canada → New Zealand / Ireland. Optional English-proficient/high-CPM markets (Switzerland, Germany, Netherlands, Nordics) may be listed as secondary.
- **Language:** English (US), clean captions, internationally legible; give metric + imperial where helpful.
- **Upload window default:** 7–10 pm ET primary; 2–4 pm ET secondary test. Keep a window fixed for a few uploads, then use the channel's Studio audience data. Upload time is a tie-breaker, not a growth lever.
- **Monetisation reality:** do not promise income. Shorts pay a small share of long-form RPM; reach is the first goal.

## 3. Format spine

| Beat | Time (approx) | Job |
|---|---|---|
| Oddity | 0–3 s | Show the ordinary thing doing the strange thing. Concrete image in the first 1–2 s. No channel intro, title card or "Have you ever wondered…". |
| Wrong assumption | 3–8 s | Voice the viewer's likely guess in one line. Do not answer yet. |
| Mechanism | 8–~40 s | 3–5 visual stages showing the real cause. One step per line; every line changes the picture. |
| Reveal | final 10–15 s | Pay off the true reason. Hold the answer until here; no new sub-topic. |
| Loop / button | last 1–2 s | Return to the opening image; last line reframes the first. No CTA, no lesson, no fade to black. |

- **Questions:** at most 2 in the script.
- **Words:** roughly 150–190 for 45–55 seconds with a human narrator; preflight accepts 130–210 as a guard.
- **Reveal timing:** `runtime_sec - reveal_start_sec` must be 10–15 s (enforced).
- **Stages:** 3–5 visual stages (enforced).

### Loop rules

- Design first and last frames together: same composition, lighting, subject position and motion direction.
- Last line re-contextualises the first line.
- Music, ambience and effects cross the seam; no fade-out or end card.
- Test three back-to-back loops on a phone. If the seam is visible, fix it.

## 4. Visual wink

- Exactly one wink per film: 0.5–1.5 seconds, silent, deadpan, PG, observational.
- Tied to the mechanism: it shows the mechanism or misconception in a way a child can read.
- Recurring motif: the burnt-amber dot from the `cs.` mark behaves like a tiny character and/or is hidden in the mechanism. Keep the use consistent.
- Calm factual narrator + absurd picture is the joke. No loud comedy, memes, gross-out or fake-fact joke.
- Never let the wink confuse a number, name, date, caveat or safety point. If it competes with the claim, cut it.

## 5. Voice

- **One consistent human narrator.** Same person, tone and recording chain across films; this is the channel voice.
- Tone: warm, curious, clear, lightly amused, conversational; not announcer, not salesy, not awe-struck.
- Written licence/consent covering Contact Sheet's YouTube/social channels, worldwide, perpetual, and any explicitly agreed derivative use.
- **No synthetic, cloned or placeholder voice in a final new film.** No placeholder-voice note in a final description.
- Read the script aloud; run `scripts/linter.py`; apply `skills/human-dialogue-pass` / `natural-talk-pass` / `script-anti-slop` as needed.
- Re-time the scene plan and captions to the approved human read.

## 6. Sound (blocking human-audition gate)

### Music selection gate

At the global-kit stage, before scenes are built, prepare a Music Selection Pack with **3–5 licensed candidates** (editor's pick + alternatives), exact source sections/timestamps, level-matched 25–35 s demos showing opening + reveal-to-tail, a recommendation note and a candidate licence ledger. The owner listens to all demos and records the choice in `audio/music-candidates/OWNER-CHOICE.md`. Only the chosen track enters the final ledger. Full rule: [`20-music-selection-and-review.md`](20-music-selection-and-review.md).

### Assets

- **Music:** one licensed/recorded cue from a commercial-use-friendly source (CC-BY 4.0, CC0, public domain, commissioned/recorded). Credit CC-BY exactly in the description. Prefer a cue with a clean edit point or stems.
- **Ambience:** real field/room/air/hum recordings from CC0/CC-BY sources or self-recorded. No constant hiss/noise-floor bed.
- **Foley/SFX:** recorded or licensed samples, layered transient + body + tail; no un-auditioned oscillator/noise soundtrack.
- **No AI audio** of any kind in a new film: no synthetic narration, no AI music, ambience or foley.
- **Final licence ledger:** every final asset row needs title/description, source URL, creator, licence, commercial-use allowed, attribution requirement/text, downloaded date and where used. Use `templates/new-film/sound-licence-ledger.csv`.

### Mix and audition

- **Master target:** −14 LUFS integrated ±1 and true peak ≤ −1 dBTP on the decoded delivery.
- Voice clearly on top; music/ambience/effects must not mask key words, names or numbers. Keep continuous beds roughly −16 to −20 dB under speech; reserve accents for real beats.
- Let ambience carry pauses; let music resolve on the last image and tails cross the loop seam.
- **Human audition gate:** listen solo to voice, music, ambience and foley, then full mix, on phone speaker, earbuds and laptop. Score music / ambience / foley / mix / voice 1–10; each ≥ 7/10; owner sign-off recorded in the brief. Do not render final or publish before it passes.
- **Sound craft:** fill `audio/review/cues.json` and run `python scripts/sound_craft.py --cues audio/review/cues.json --json audio/review/sound_craft.json`. Advisory checks cover onsets (0..+1 frame late), take rotation and hit-over-bed (3–6 dB).
- **Audio master gate:** `scripts/finish.py --audio ...` always runs `scripts/audio_master.py` (bounded temp AAC candidates). There is no bypass. Save the passing report at `audio/review/audio_master.json`.

## 7. Visuals and engine

- **Engine:** Three.js / Remotion. No AI images, video, meshes or generated visual assets; unverified assets are rejected.
- **Free assets allowed:** CC0/CC-BY HDRIs, textures and human-made glTF models/props (Poly Haven, Blender Studio open assets, etc.). Check licences and provenance (reject AI-generated or unverified assets), keep an asset ledger and curate one consistent kit restyled to the Contact Sheet palette. Free assets first; paid assets or tools only with explicit owner approval.
- **Runtime assets are not committed:** keep the shared root `public/assets/` out of git (like `node_modules/`). The repo commits one small root `assets-manifest.json` (path, bytes, SHA-256, upstream URL or derived-output rebuild recipe) shared by every film. On any clone or laptop switch run `git pull origin new-film` then `python scripts/fetch_assets.py` **without `--verify-only` first** (idempotent; `--verify-only` only checks and would report legacy files as missing). Restore adopts hash-matching legacy `projects/<film>/public/assets/` copies (including derived outputs) into root and removes the empty legacy folder, downloads the upstream CC0/CC-BY files and reproduces resized textures; derived Blender bake outputs print their repo-relative `bake/` recipe or come from the film transfer kit. Never push staging kits, bake caches, proof scratch or transfer zips.
- **Reuse first:** before creating a custom object, asset, lighting rig, physics solver or post effect, record the reuse check in the film's `research/approach-<topic>.md` (project assets, free CC0/CC-BY candidates, open-source tools, choice, licence, reason).
- **Blender is optional:** headless conversion/cleaning, baking or a hero plate only; not a full pipeline switch. `blender_role` in the brief is `none`, `asset_converter` or `hero_plate`. Path-traced light bakes sampled by Three.js/Remotion are allowed; deterministic offline bakes are not screen-space realtime tricks.
- **Signature look:** warm, lit, tactile, designed; ink / warm paper / amber / blueprint palette; reuse the amber-dot / `cs.` motif. No stock glossy mannequin scenes.
- Prefer 3–5 compositions and 3–5 visual stages; camera or subject life in every shot; no static hold longer than ~1.5 s unless a short deliberate beat needs it.
- **Craft modules:** copy needed modules from `templates/threejs/` with `frameClock.ts`. Default kit: `feel.ts` + `motionPost.ts`; `weather.ts` only for atmosphere; `placeDressing.ts` for place/exterior builds. Record module choices and director intent in the brief/project notes.
- **Determinism:** deterministic closed-form animation only; no TAA, velocity reprojection blur, SSR or SSGI. Check the same frame at 1 and 6 tabs or record a known renderer limitation.

## 8. Metadata and publishing

- **Clean title:** names the ordinary thing + oddity; ≤ 100 characters, ideally 35–60; no hashtags in the title and no placeholder-voice note.
- **Description:** first 1–2 lines answer what the viewer will learn; 2–5 primary/official source links; required music/asset credits; a method note only if true.
- **Hashtags:** 2–3 topical tags in the description only; no `#Shorts`, `#fyp`, `#trending`.
- **Pinned comment:** optional source links/limits; no engagement bait.
- Upload in the chosen window; check Studio at 72 h. Do not delete/re-upload impulsively.

## 9. Required workflow and gates

Scene-by-scene review is mandatory. Do not build/render the whole film and review it at the end. Full rule: [`19-scene-by-scene-review.md`](19-scene-by-scene-review.md).

1. **Scaffold and brief** — `python scripts/new_film.py --project <dir> --film-number <n> --title "<clean title>"`. Fill `film-brief.json` / `film-brief.md`; run `validate_film.py` early on brief + ledger.
2. **Claim ledger** — 2–3 primary/official sources per factual claim; claims checked before script; source index in the description.
3. **Script and timing plan** — one idea; 45–55 s target; reveal in final 10–15 s; first/last lines written together; run linter and read aloud.
4. **Global kit, music pack, scene plan** — lock visual/label/caption kit, audio identity and narrator plan. Prepare the Music Selection Pack and get the owner's choice before locking music into final stems. Copy needed `templates/threejs/` modules. List every 5–12 s review block with exact in/out times in `review/review-log.csv` and `review/status.md`.
5. **Scene-by-scene build and owner gate** — build one scene; run `scripts/craft_review.py` to write `metrics.json`, `report.md`, `packet.png`; deliver the scene clip, 360 px proof, stills, `NOTES.md` and packet. The owner replies `APPROVED_LOCKED` or `CHANGES_REQUESTED`. Revise until approved; only then unlock the next scene. A look/feel change to an approved scene needs a blind matched A/B (`--ab-old` / `--ab-new`); keep `blind/ab-key.json` unopened until the verdict is recorded. A global change reopens affected scenes.
6. **Voice** — record/approve the human narrator; no placeholder. If voice is recorded after picture scenes, conform timings and re-review only materially shifted scenes.
7. **Sound** — fill the final licence ledger, edit and mix, audition on three devices, fill cues and run `sound_craft.py`.
8. **Full-film craft review and preflight** — after every scene is `APPROVED_LOCKED`, run `craft_review.py --out qa/craft-review` on the assembled film. Run `python scripts/validate_film.py --brief <project>/film-brief.json --ledger <project>/sound-licence-ledger.csv --project <project>` and resolve or waive every WARN and FAIL in writing.
9. **Final assembly and QA** — assemble approved scenes, finish with the default audio master gate, run `audio_qa.py`, `flash_check.py`, `transition_qa.py` as relevant; check loop ×3 and captions at 360 px; save `audio/review/audio_master.json`; human final watch/listen sign-off.
10. **Publish** — clean metadata, scheduled window, Studio check at 72 h.
11. **Record learning** — update project notes and append one entry to `docs/07-production-log.md`.

### Preflight validator

`scripts/validate_film.py` checks the brief JSON and sound licence ledger; with `--project <project>` it also checks project artefacts. It enforces:

- **Brief:** title ≤ 100 chars and hashtag-free; film number positive integer; lane; non-draft status; one idea; runtime 45–60 s (WARN > 55); 3–5 visual stages; ≤ 2 questions; reveal leaves 10–15 s; word count 130–210 (WARN outside 150–190); ≥ 2 primary sources; claim ledger; ≤ 1 caveat; no policy/estimate chain or legal caveat.
- **Narrator:** type `human`, name, consistent channel voice, approved, not placeholder, licence recorded.
- **Wink and loop:** wink present, 0.5–1.5 s, PG/deadpan/mechanism-tied/claim-safe, recurring motif named; loop designed, first/last frame match, reframes opening line, no CTA.
- **Sound:** licensed/recorded true, synth-only false, AI audio false; audition scores 7–10 for music, ambience, foley, mix, voice; phone/earbuds/laptop/owner sign-off true; target −14 LUFS range and true peak ≤ −1 dBTP.
- **Visuals:** Three.js (+ Remotion), no AI assets, free licensed assets, asset ledger, valid Blender role.
- **Metadata:** clean title, 2–3 hashtags, no hashtags in title, no description placeholder note, ≥ 2 sources, primary country US, upload window, ≥ 2 audience countries.
- **Ledger:** valid columns, ≥ 3 rows (music, ambience, foley), commercial use true, no non-commercial licence, exact attribution for CC-BY.
- **Project (`--project`):** craft review `metrics.json` + `packet.png` + `report.md` + 1–8 images; `audio/review/audio_master.json` with `applied: true`, LUFS −15..−13, peak ≤ −1, attempts ≥ 1; `audio/review/sound_craft.json` with ≥ 1 cue; music pack `OWNER-CHOICE.md` real choice and 3–5 valid candidate rows; every scene row `APPROVED_LOCKED` with `locked` true; valid Review-UI `review/scene-config.json`.
- Hook/seam/dip/flash and sound-cue flags are advisory WARNs; malformed/missing artefacts FAIL. The validator is a gate, not proof of quality. Human viewing/listening remains final.

## 10. Source triggers

- `docs/19`, `docs/20`, `docs/21`, `docs/22`
- `skills/ordinary-mystery-short`, `skills/research-fact-ledger`, `skills/music-supervisor`, `skills/film-finish`
- `templates/new-film/`, `templates/scene-review/`, `templates/music-review/`, `templates/threejs/`, `templates/review-ui/`
- `scripts/new_film.py`, `scripts/validate_film.py`, `scripts/craft_review.py`, `scripts/sound_craft.py`, `scripts/audio_master.py`, `scripts/finish.py`, `review-ui/server.cjs`
