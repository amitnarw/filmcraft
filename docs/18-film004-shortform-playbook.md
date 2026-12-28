# 18 — Film 004+ short-form playbook (canonical for new films)

> **Renumbering note — 27 Dec 2026 (owner decision).** The launch film previously called Film 004 is now **Film 002 — Why Airplane Windows Have a Tiny Hole** (`C:\Users\Narwal\Desktop\projects\remotion\airplane-window-002\`). The old Film 002 *Five-Second Rule* pilot is retired and not for upload. This playbook still governs every new-standard film from the renumbered Film 002 onward (and Film 004+); `scripts/validate_film004.py` accepts `film_number` 2 or ≥ 4. Later "Film 004" wording is kept as the historical record of the 26 Dec 2026 decision.

**Dated:** 26 December 2026  
**Applies to:** every new Contact Sheet film from Film 004 onward, unless the owner explicitly signs a dated waiver.  
**Does not apply to:** Film 001 and Film 003, which are published and archived under their earlier rules; Film 002 remains a pilot and must be upgraded to this playbook before publishing.  
**Research record:** [`research/2026-12-26-film004-shortform/README.md`](../research/2026-12-26-film004-shortform/README.md) + raw data in its `data/` folder.

This playbook is the working source of truth for new Film 004+ films. Where an older skill, doc or README conflicts with this file, **this file wins for Film 004+**.

---

## 1. The lane

> **An ordinary thing, behaving strangely — and the true reason why.**

Working series names: **Hidden in Plain Sight** / **One Thing, Cut Open**.

- One familiar object/experience the viewer can picture from the title.
- One built-in contradiction or odd detail.
- One physical mechanism, revealed late.
- 45–55 seconds. Allow up to 60 only when the story genuinely needs it; never pad.
- Clearly Contact Sheet: source-backed, warm, editorial, hand-coded.

**Do not** make another policy/estimate film by default. Film 003's subject chain (bill → data centres → grid → capacity auction → estimate → law → old costs) is too dense for this lane. Keep policy films for a separate, explicitly chosen long-form lane.

---

## 2. Strategy and audience (owner decisions, 26 Dec 2026)

- **Shorts = reach engine.** Short-form attention is where discovery is. Shorts ad revenue is a small bonus, not the main business model.
- **Long-form companion + sponsorships = later earnings layer.** A 6–12 min 16:9 companion of a proven topic comes after Film 004/005 proves the format; do not lead with long-form.
- **English-speaking high-RPM audience:** United States → Australia → United Kingdom → Canada → New Zealand / Ireland. Optional English-proficient/high-CPM: Switzerland, Germany, Netherlands, Nordics.
- **Language:** English (US), clean English captions, US-first but internationally legible; give metric + imperial where helpful; avoid India-only/US-policy-inside references unless the topic requires them.
- **Monetisation reality:** YPP needs 1,000 subs + 4,000 qualified long-form watch hours (365 days) OR 10M qualified Shorts views (90 days). Shorts creator-pool share is 45%. From 1 Feb 2027, monthly Shorts pool earnings need 10M qualified Shorts views in the prior 90 days. Shorts RPM is typically 3–14% of long-form RPM. Do not promise income.
- **Upload window default:** 7–10pm ET (5:30–8:30am IST in December; 4:30–7:30am IST during US daylight saving); secondary test 2–4pm ET (UK evening / US afternoon). Keep fixed 4–6 weeks; then replace guesswork with Studio → Audience → When your viewers are on YouTube. Upload time is a tie-breaker, not a growth lever. Q4 seasonality matters more than the hour.

---

## 3. Format spine (45–55 seconds)

| Beat | Time (approx) | Job |
|---|---|---|
| 1. Oddity | 0–3s | Show the ordinary thing doing the strange/puzzling thing. Concrete image in the first 1–2s. No channel intro, no title card, no "Have you ever wondered…". |
| 2. Wrong assumption | 3–8s | Voice the viewer's likely guess in one line ("You'd think it's a crack." / "It looks like paint."). Do not answer yet. |
| 3. Mechanism | 8–35s | 3–5 visual stages showing the actual physical cause. One step per line. Every line changes the picture. |
| 4. Reveal | final 10–15s | Pay off the real reason. Hold the answer until here. No new sub-topic. |
| 5. Loop / button | last 1–2s | Return to the opening image; last line re-frames the first line. No "subscribe", no "thanks for watching", no lesson, no fade to black. |

- **Questions:** at most 2 in the whole script. Prefer a statement of the oddity over a question stack.
- **Words:** roughly 150–190 words for 45–55s with a human narrator; let the voice breathe. Do not force 220+ words unless the story earns it.
- **Reveal timing:** `runtime - reveal_start` must be between 10 and 15 seconds (enforced by preflight).
- **No CTA/no CTA-style closing.**

### Loop rules

- Design the first and last frames together: same composition, lighting, subject position and motion direction.
- Last line re-contextualises the first line.
- Music/SFX/ambience cross the seam; no fade-out, no end card.
- Test three back-to-back loops on a phone. If the seam is visible, fix it.
- A loop earns replays, not the initial swipe-stop. The first 2 seconds still have to work alone.

---

## 4. Visual wink (owner-approved signature)

- **Exactly one** visual wink per film, **0.5–1.5 seconds**, silent, deadpan, PG, observational.
- It must be **tied to the explanation**: the gag shows the mechanism or the misconception in a way a child can read.
- **Recurring motif:** the burnt-amber dot from the `cs.` mark behaves like a tiny character, and/or the `cs.` monogram / amber dot is hidden as a recurring Easter egg in the mechanism. Pick a consistent house use; do not invent a new random mascot every film.
- The calm, factual narrator vs the absurd picture is the joke. No loud comedy, no meme edits, no gross-out/body-horror, no fake-fact joke.
- **Never** let the wink confuse a number, name, date, caveat or safety point. If it competes with the claim, cut it.

Examples of the *kind* of beat (not scripts):
- the amber dot gets squashed between two panes and pops through the tiny breather hole like a bead;
- the dot tries to hold a grass blade flat against the roller, then gets flicked upright;
- the dot rides a sagging cable, then slides uphill when the cable cools.

---

## 5. Voice

> **Owner override — 27 Dec 2026 (Film 002).** For **Film 002 only**, the narrator is **synthetic-local, not human**: **B2 = Qwen3-TTS 12Hz 1.7B CustomVoice**, native built-in US male speaker **`Aiden`**, emotion-instruction mode (voice brief + per-line delivery direction), generated locally from the open-weight Apache-2.0 model; no paid API/cloud TTS and no cloned human voice. Synthetic narration disclosure is required. Breeze int4 is test-only/non-commercial and excluded. The owner approved B2 after the Round 3 emotion audition; the final 10-line raw read is generated under `audio/voice/qwen-custom-aiden/`, with owner listening/sign-off still open. **Future films remain human-narrator by default unless the owner records a dated per-film decision**; the bullets below are the default for every other new-standard film.

- **One human narrator** for all Film 004+ films. Same person, same tone, same recording chain from film to film. This is the channel voice/persona; no fictional biography needed.
- Tone: warm, curious, clear, lightly amused, conversational; not announcer, not salesy, not awe-struck.
- Written licence/consent covering Contact Sheet's YouTube/social channels, worldwide, perpetual, and any synthetic voice model if one is ever made from the recordings.
- **No proxy/TTS voice in a final Film 004+ film.** VoxCPM2 is legacy for Film 001–003/placeholder work, or a consented synthetic extension only after explicit owner approval; it is not the default. Never replace the planned human voice with TTS to save time.
- No placeholder-voice note in a final description. Remove it only when the final voice is actually approved.
- One narrator identity is the default. Do not switch voice actor between episodes.

---

## 6. Sound (blocking human-audition gate)

> **Owner override — 27 Dec 2026 (Film 002).** The "no AI audio" rule below applies to music, ambience, foley and visuals (all remain licensed/recorded, non-AI). **Synthetic narration is the dated Film 002 exception:** `film002-brief.json` may set `sound.ai_audio: true` only with `narrator.type: "synthetic_local"` and must record a non-empty `sound.ai_audio_scope` (narration only; no AI music/ambience/foley/images/video/meshes/textures). `sound.synth_only` stays false and `sound.licensed_recorded` stays true. `scripts/validate_film004.py` enforces this; human-narrator films still fail if `ai_audio` is true. The human audition gate (all stems + full mix + voice, ≥7/10 on three devices, owner sign-off) still applies and is currently open.

**Film 003 non-voice sound is rejected at 2/10 by the owner.** The v5 report confirms 98 synthesised cues, no samples/library, levels set numerically and SFX un-auditioned. Numerical loudness checks are necessary but not sufficient. For Film 004+:

### Use licensed/recorded, premium-sounding assets — not homemade synth by default

- **Music:** one licensed/recorded cue (Scott Buckley CC-BY 4.0, YouTube Audio Library, Pixabay Music, Free Music Archive, or a human composer). Prefer a cue with a clean edit point or stems. Credit CC-BY in the description; keep the attribution in `publish.md`. **Music selection gate (27 Dec 2026):** at the start, before scenes are built, give the owner a Music Selection Pack — 3–5 licensed candidates including the editor's selected pick, exact source sections/timestamps for each, level-matched 25–35 s demos showing opening + reveal-to-tail, and a short recommendation note — so the owner can listen and choose the best cue from the start. See [`20-music-selection-and-review.md`](20-music-selection-and-review.md) and `templates/music-review/`; provisional scratch beds are allowed but never treat an unconfirmed cue as final. Only the chosen track goes into the final sound licence ledger.
- **Ambience:** real field/room/air/hum recordings (Freesound CC0/CC-BY, Sonniss GDC bundles, Pixabay, self-recorded).
- **Foley/SFX:** recorded/licensed samples (Freesound, Sonniss, Kenney CC0, Mixkit, self-recorded phone foley). Layer transient + body + tail.
- **No AI audio**; no un-auditioned oscillator/noise soundtrack. (Film 002 owner override, 27 Dec 2026: synthetic-local narration is the only AI-audio exception, scoped in `sound.ai_audio_scope`; music/ambience/foley remain licensed/recorded.) If `film-scoring` synthesis is ever used, it is an explicit exception, must use real samples/recorded sources where possible, and must still pass the audition gate.
- **Licence ledger required:** every asset row needs title/description, source URL, creator, licence, commercial-use allowed, attribution requirement/text, downloaded date and where used. Use `templates/film004-shortform/sound-licence-ledger.csv`.
- Check each licence for commercial use + YouTube monetisation + no "personal/educational only". Keep the downloaded licence text or URL.

### Mix and audition

- Default master target for Film 004+: **≈ −14 LUFS integrated, true peak ≤ −1 dBTP** on the decoded MP4. (The older −11 ±1 LUFS target is Film 003/Zack-clone historical only.)
- Voice clearly on top; music/ambience/effects must not mask key words, names or numbers. Music bed roughly −16 to −20 LU below speech where continuous; SFX peaks −6 to −12 dB below voice unless an intentional accent. Let ambience carry pauses; no forced wall-to-wall synthetic pad.
- Music resolves on the last image; tails may cross the loop seam; never fade to digital black.
- **Human audition gate:** listen solo to voice, music, ambience and foley, then full mix on **phone speaker, earbuds and laptop**. A/B the first 10 seconds against a reference Short. Score music / ambience / foley / mix / voice 1–10; **each must be ≥7/10**, owner sign-off recorded in the brief + audition sheet. Do not render final/publish before it passes.
- **Audio master gate (default since 27 Dec 2026, `docs/21`):** `scripts/finish.py` now runs `scripts/audio_master.py` automatically whenever `--audio` is passed (bounded temp AAC candidates; delivery replaced only when decoded ≈−14 LUFS ±1 and TP ≤−1 dBTP). Save the result to `audio/review/audio_master.json`; legacy archives only may use `--no-audio-master` / `--legacy-audio`. If a candidate cannot pass, keep the delivery playable and fix the mix — do not trim lossy AAC in place.
- **Sound craft (default QA):** keep a cue sheet at `audio/review/cues.json` and run `python scripts/sound_craft.py --cues audio/review/cues.json --json audio/review/sound_craft.json`. It flags cue onsets earlier than the picture frame or more than +1 frame late, repeated takes of one cue kind, and hits outside 3–6 dB over the bed. Flags are advisory starting values; the ear decides.
- Re-run decoded-MP4 loudness/true-peak checks and retain D/M/E stems.

---

## 7. Visuals and engine

- **Engine:** Three.js / Remotion. Hand-coded visuals only. No AI images, video, meshes or generated visual assets.
- **Free assets are allowed and encouraged:** GLB/GLTF/FBX/OBJ glTF-ready props, HDRIs and PBR textures converted/curated locally. Check licences and keep a ledger.
  - Good sources: Poly Haven (CC0 HDRIs, textures, some models), Poly Pizza (low-poly GLBs, mostly CC-BY), Quaternius (CC0), Kenney (CC0), Sketchfab (licence varies), NASA 3D Resources (public domain, avoid logos/insignia), Blender Studio open-movie assets (CC-BY), Rocketbox (MIT, already in project), Mixamo (free account; check terms).
- **Curate one consistent kit** — style, scale, materials. Restyle toward Contact Sheet's ink/warm-paper/amber/blueprint palette; do not dump mismatched generic downloads.
- **Blender is an optional tool, not a pipeline switch:** use headless `blender -b -P` to convert/clean/export GLB, bake AO/lighting, or render one hero plate if a shot truly needs Cycles-level glass/simulation. Do not move the whole render pipeline to Blender before Film 004/005 prove the format. Do not use MCP AI mesh generators. If a real pipeline switch is ever considered, run a 5s hero-shot bake-off first.
- **Signature 3D look:** warm, lit, tactile, designed; reuse the amber dot/`cs.` motif. No stock mannequin-in-realistic-kitchen default. Characters/implied humans are optional; an object-led technical short is allowed if the world still feels authored and alive.
- Prefer 3–5 compositions, 3–5 visual stages, camera/life in every shot; no static hold longer than ~1.5s unless a deliberate beat under 2s.
- **Craft modules (default starting kit since 27 Dec 2026, `docs/21`):** copy the needed clean-room modules from `templates/threejs/` with `frameClock.ts` — `feel.ts` (impact hitstop/shake/warm two-frame gain/telegraph/asymmetric element timing) and `motionPost.ts` (speed-only aberration zero at settle, centre clean, high-threshold bloom, 2×2 deterministic grain before HUD, grade/vignette/selection; no TAA/reprojection/SSR/SSGI) are the default starting kit; `weather.ts` only for atmosphere/weather scenes; `placeDressing.ts` for any place/exterior build. Every constant is a starting value; record director intent and which modules were used in the brief. `templates/threejs/craft-integration.example.tsx` is the reference wiring. Determinism check: same frame at 1 and 6 tabs (or record a known renderer limitation).

---

## 8. Metadata and publishing

- **Clean title only** (no hashtags in the title field; no placeholder voice note in the description). Title should name the ordinary thing + oddity; ≤100 chars, ideally 35–60.
- Description: first 1–2 lines answer what the viewer will learn; 2–5 primary/official source links; licence/credits; method note only if true; no misleading claim.
- **Hashtags:** 2–3 topical hashtags in description, not in title; no #Shorts/#fyp/#trending.
- **Pinned comment:** optional source links/limits; no engagement bait.
- **Do not use placeholder-voice disclosure in a final Film 004+ upload.** The film isn't final until the human voice is in (Film 002 owner override, 27 Dec 2026: final synthetic-local B2 read must be owner-approved and the synthetic-voice disclosure kept in the description; this is not a placeholder-voice note).
- Upload default: 7–10pm ET primary (or next A/B slot), as above; check Studio after 72h. Do not delete/re-upload impulsively.

---

## 9. Required workflow and gates for every new film

> **Owner decision, 27 Dec 2026 — scene-by-scene review gate (supersedes whole-film-first build).** Do not build/render the whole film and only then let the owner review it. First lock the global kit (script, claim ledger, timing targets, visual/label kit, audio identity, narrator spec), then split the film into **5–12 s review blocks**. Build **one scene at a time**, deliver only that scene's review clip + 360 px stills + notes, and wait for the owner's **APPROVED** or specific change notes before unlocking the next scene. Approved scenes are locked; only after every scene is approved do full assembly, final finish and upload QA happen. Canonical workflow and Film 002's 7-block split: [`19-scene-by-scene-review.md`](19-scene-by-scene-review.md); templates: `templates/scene-review/`. Applies to every new film from the renumbered Film 002 onward; independent workstreams (claims, script, audio stems, thumbnail concepts, QA scripts) may still run in parallel, but scene review gates are sequential.

1. **Brief + scaffold** — for a new project run `python scripts/new_film.py --project <dir> --film-number <n> --title "<clean title>"` (copies the brief, ledgers, review/music/QA folders and `NEW-FILM-CHECKLIST.md`). Fill `templates/film004-shortform/brief-template.md` / `film004-brief.json`; the scaffolded brief starts as `draft`. Run `validate_film004.py` early on brief + ledger, and full `--project` preflight before finish.
2. **Claim ledger** — 2–3 primary sources per factual statement; claims checked before script; source index in description.
3. **Script & timing plan** — one idea; 45–55s target; reveal held to final 10–15s; first/last lines written together; run `human-dialogue-pass` / `script-anti-slop` / linter as applicable; read aloud. Write the first/last loop lines together.
4. **Global kit + scene plan** — lock the visual/label/caption kit, audio identity (licensed/recorded music + ambience + foley, clean/noisy-floor checks, licence ledger) and narrator spec; **music selection gate:** prepare a Music Selection Pack (3–5 licensed candidate cues, exact source timestamps, level-matched 25–35 s demos, recommendation note) and get the owner's chosen track in `audio/music-candidates/OWNER-CHOICE.md` (3–5 rows in `candidate-licence-ledger.csv`) before locking the cue into final stems/scenes — see [`20-music-selection-and-review.md`](20-music-selection-and-review.md); copy the needed `templates/threejs/` craft modules (`feel.ts`, `motionPost.ts`, plus `weather.ts`/`placeDressing.ts` if needed) with `frameClock.ts`; list the film's 5–12 s review blocks and exact in/out times in `review/status.md` + `review/review-log.csv`. Pressure-test the kit on one hero frame before Scene 1.
5. **Scene-by-scene build + owner gate** — for each block in order: build only that scene; run `scripts/craft_review.py` on the scene clip to write `craft-review/{metrics.json, report.md, packet.png}` (+ tiles); deliver `review/scene-XX-<slug>/` (clip + phone proof + stills + `NOTES.md` + craft review packet); owner replies **APPROVED_LOCKED** or **CHANGES_REQUESTED**; revise only that scene until approved; only then unlock the next scene. Any look/feel change to an approved scene gets a blind matched A/B (`scripts/craft_review.py --ab-old ... --ab-new ...`; keep `blind/ab-key.json` unopened until the verdict is recorded); any later global change marks affected approved scenes `REOPENED` and they are re-reviewed. No whole-film render/finish before every scene is approved.
6. **Voice** — record/approve the human narrator; no placeholder. If recorded after picture scenes, conform timings to the voice; re-open/re-review only scenes whose captions/labels/timing materially shift.
7. **Sound** — select licensed music/ambience/foley, fill licence ledger, edit, mix, audition ≥7/10 on three devices; record scores; fill `audio/review/cues.json` and run `scripts/sound_craft.py --json audio/review/sound_craft.json`. (Selection and noise-free stems may be prepared in parallel during scene builds; the full vocal mix and audition gate close before upload.)
8. **Full-film craft review + preflight** — after every scene is `APPROVED_LOCKED`, run `scripts/craft_review.py --out qa/craft-review` on the assembled film, then `python scripts/validate_film004.py --brief <project>/film004-brief.json --ledger <project>/sound-licence-ledger.csv --project <project>` must PASS (warnings resolved or waived in writing by owner). The `--project` run checks the brief + ledger plus craft-review metrics/packet/report, `audio/review/audio_master.json`, `audio/review/sound_craft.json`, music pack `OWNER-CHOICE.md` + 3–5 candidate ledger, and that every scene log row is `APPROVED_LOCKED`. Older archives may pass `--legacy` to skip project artefacts.
9. **Final assembly + QA (only after all scenes approved)** — assemble approved scenes, finish with the default audio master gate (`scripts/finish.py --audio ...`; save `audio/review/audio_master.json`; legacy escape `--no-audio-master`), render; decoded MP4 loudness/peak, phone screening, captions legible, loop ×3, no placeholder, clean metadata; `audio_qa.py` + `flash_check.py` + `transition_qa.py` as relevant; human final watch/listen sign-off.
10. **Publish** — clean title/description/hashtags/sources; schedule US-primary slot; check Studio after 72h.
11. **Record learning** — update project note/log; benchmark against channel baseline, not Zack's raw views.

### Preflight validator

`scripts/validate_film004.py` checks a Film 004+ / renumbered Film 002+ brief JSON and sound licence ledger CSV; with `--project <project>` (default for new films, part of the scaffolded checklist) it also checks the project artefacts listed below. It enforces:

- runtime 45–60s (warning >55s), 3–5 visual stages, ≤2 questions, reveal leaves 10–15s;
- **Narrator:** one human narrator by default, or `synthetic_local` under a dated per-film owner override (Film 002, 27 Dec 2026: Qwen3-TTS CustomVoice Aiden, local, Apache-2.0, disclosure true); consistent + approved; no placeholder voice; synthetic_local must record model, speaker, generation_scope (contains "local") and disclosure;
- visual wink present, 0.5–1.5s, PG/deadpan, tied to mechanism, claim-safe; recurring motif named;
- loop designed, first/last frame match, no CTA;
- one idea; no AI-generated assets; Three.js/Blender-asset path; no policy-caveat overload;
- sound audition scores all ≥7 on phone/earbuds/laptop; master target around −14 LUFS and TP ≤−1 dBTP; licensed/recorded sources, no AI audio except the Film 002 synthetic-local narrator override (`ai_audio: true` only when `narrator.type == "synthetic_local"` with `sound.ai_audio_scope`; `synth_only` false); ledger rows valid with commercial-use licence and attribution where needed;
- clean title (no hashtags, ≤100 chars), 2–3 hashtags, ≥2 sources, no placeholder note; primary country US; upload window named;
- with `--project`: `qa/craft-review/{metrics.json,packet.png,report.md}` present with 1–8 packet images; `audio/review/audio_master.json` shows `applied: true`, decoded −14 LUFS ±1 and TP ≤−1 dBTP; `audio/review/sound_craft.json` covers ≥1 cue; `audio/music-candidates/OWNER-CHOICE.md` is a real recorded choice (not OPEN/placeholder) and `candidate-licence-ledger.csv` has 3–5 valid licensed rows; every row of `review/review-log.csv` is `APPROVED_LOCKED` with `locked` true. Hook/seam/dip/flash and sound-cue flags are advisory WARNs (uncalibrated starting thresholds); missing/malformed artefacts FAIL.

The validator is a gate on the **brief + ledger + project artefacts**, not proof of artistic quality. Human viewing/listening still decides.

---

## 10. What this supersedes for Film 004+

- Film 003/Zack-clone sound: 98 synthesised cues, "never dry" wall-to-wall bed, master −11 ±1 LUFS, un-auditioned cues. Historical only.
- VoxCPM2-only final narration. Human narrator is primary; VoxCPM2 legacy/consented fallback.
- Film 003 topic density, four questions, two caveat shots in 45–55s. Not the default lane.
- Placeholder-voice note or trailing hashtags in final published metadata.
- "Move to Blender because assets/tools exist." Three.js + free assets first; Blender optional asset tool.

---

## 11. Source triggers

- Research dossier: `research/2026-12-26-film004-shortform/README.md` (§6 sound, §7 monetisation, §8 upload time, §9 assets/Blender, §5 candidate topics, §11 sources).
- Raw data: `research/2026-12-26-film004-shortform/data/`.
- New skill: `skills/ordinary-mystery-short/SKILL.md` (use for every new Film 004+ film).
- Templates: `templates/film004-shortform/` (including `new-film-checklist.md`), `templates/threejs/` craft modules + `craft-integration.example.tsx`; scene review: `templates/scene-review/` and `docs/19-scene-by-scene-review.md`; music review: `templates/music-review/` (including `OWNER-CHOICE.template.md`) and `docs/20-music-selection-and-review.md`.
- Craft rules/tools: [`21-craft-rules.md`](21-craft-rules.md) — `scripts/craft_review.py`, `scripts/audio_master.py`, `scripts/sound_craft.py`, `scripts/finish.py` (audio master default).
- Scaffold + validator: `scripts/new_film.py`, `scripts/validate_film004.py` (`--project`).
- Dated notes: `docs/05-music-and-sound.md` (26 Dec override), `docs/07-production-log.md` (26 Dec dossier + integration; 27 Dec renumber, scene-by-scene review decision, craft/audio-master/sound-craft integration).
