---
name: voice-performance
description: "Use when directing narration. Film 004+ default: one consistent human narrator, recorded/approved with written licence, no placeholder; VoxCPM2-only workflows are legacy/consented fallback only (not default)."
---

# Voice performance (Film 004+ human narrator default; VoxCPM2 legacy)

> **Film 004+ override (26 Dec 2026) — this block wins.** For every new film use `docs/18-film004-shortform-playbook.md` and `skills/ordinary-mystery-short/SKILL.md`. **Narrator = one consistent human voice**, recorded/approved with written consent/licence for Contact Sheet's YouTube/social channels; no TTS/proxy in a final Film 004+ film; no placeholder-voice note in final metadata. Tone: warm, curious, clear, lightly amused, conversational; same person across episodes. VoxCPM2 is legacy for Film 001–003/placeholder/prototyping or a later consented synthetic extension only with explicit owner approval. The "VoxCPM2 is the only voice engine" policy below is **historical for Film 001–003** and does not override this block. No celebrity imitation/unlicensed cloning.

**Historical Film 001–003 policy (VoxCPM2 only, local; superseded for Film 004+):** the VoxCPM2 is the only voice engine.** Do not add Qwen3-TTS, IndexTTS, Chatterbox, ZONOS3-Mini, KittenTTS2 or any other TTS fallback. If VoxCPM2 cannot load, fix the environment (free disk/pagefile, close memory) or stop; never silently switch engines. Quality comes from a clean anchor, one consistent setting, candidate draws, dialogue post and human audition, not from another model.

Use after the script passes `human-dialogue-pass` and the script gates in `human-dialogue-pass` / `script-anti-slop`, and before the timeline and shots are locked.

## 1. Pick one persona and one listener

Write it in the brief in one sentence. Default for Contact Sheet explainers:

> The smart friend at the kitchen table, slightly annoyed he has to explain this, still finding it a little funny. Talking to one person, not an audience.

No announcer voice. No TED cadence. No customer-service politeness. No sustained anger. The persona lives in the script and in the choice of anchor; it is **not** a different `(style)` prefix on every line (see §4 and §10).

## 2. Write the feeling into the words first

- **Curious:** a real question to "you", answer in the next line.
- **Wry / funny:** deadpan understatement, one concrete absurd detail, stop before explaining the joke. No exclamation marks.
- **Angry / annoyed:** short clipped sentences, hard nouns, quiet volume, one beat only.
- **Calm explaining:** short sentences, pause after the point, one number at a time.
- **Landing:** slow down, drop pitch slightly, let the last words sit.

If the line is not funny or angry on the page, a voice tag will not fix it.

## 3. Five-part delivery note (keep only what matters)

| Part | Question | Example |
|---|---|---|
| Situation | Who are you talking to, where? | "explaining a bill to a friend at the kitchen table" |
| Intent | What are you trying to do? | "correct a rumour" |
| Emotion + intensity | Which feeling, how strong? | "dry, mildly annoyed, not shouting" |
| Rhythm + emphasis | Pace, pauses, which word lands? | "slow down before the number; land hard on 'still there'" |
| Physical state | What does the body sound like? | "tired but sure" |

This is a **direction brief** for the hot seat and for audition, not a licence to prepend a different style prompt to every TTS call. For Zack-format films the default is one film-wide style setting (§10); put rhythm into sentence punctuation and wording.

```json
"delivery": {
  "style": "dry, correcting a rumour, slightly amused",
  "emphasis": "huge",
  "pace": "small pause after 'Well, partly'"
}
```

## 4. VoxCPM2 style control (revised 25 Dec 2026)

VoxCPM2 controllable cloning keeps the reference timbre and takes natural-language text in parentheses at the start of the text. **The parentheses are ordinary text tokens, not a parser or style channel.** Do not rely on them to control prosody or identity.

- **Default for the whole film: ONE style setting.** Either prepend nothing or the identical short neutral tag on every line (prefer none/neutral). Put rhythm into punctuation and wording.
- **Retracted as default for Zack-format films:** the old recipe of a different `(style)` tag per line, with 3–5 takes per line picked by measurement. In old Film 003 it coincided with chosen-line f0 spread of 18.9 st (3/10 chosen lines inside the pitch band) and 76.7% of the 33 takes outside the target band. Cause is confounded with seed and weak anchor, so do not claim style tags caused it; simply do not use per-line tags as the default.
- **Do not claim** a style prompt controls pitch, dynamics, endings or speaker identity. Same-condition repeats vary as much as conditions.
- **Reference:** do **not** use `public/voice/references/narrator-discovery/reference.wav` as the production anchor. It fails the calibrated gate: only 24.6% voiced, phrase f0 jumps ~99→226 Hz (~7.15 st phrase IQR), low-level dead gaps, unknown provenance. Record/select one clean consented human anchor instead (§10).
- Non-verbal tags (breaths, laughs, hesitation): only as a deliberate test on one line, never default.
- **Prompt cache:** `model.tts_model` exposes `build_prompt_cache()`, `generate_with_prompt_cache()`, `merge_prompt_cache()` and streaming variants. Cached vs wrapper output is equivalent (saves only ~0.3 s/call). Treat cache reuse as optional; treat merge/continuation/combined/one-call modes as **experimental fallback only** until tested with a clean anchor (old-anchor merge chaining produced a 0%-voiced chunk; combined mode n=1 only; one-call untested).

## 5. Ultimate cloning (optional, more nuance)

VoxCPM2 can clone from a directed scratch read as well as from a clean reference. Use only with a clean, consented human recording (your own voice is fine if you consent); it never replaces the gate in §10 and must not be an impersonation of Zack D. Films or any third party.

1. Make a scratch read of the line (or the whole film) with the right intention, pace and pauses.
2. Use that read as `reference_wav_path` for the final take so timbre and performance carry together.
3. Keep one reference per film (or per character), not a different one per line. A mismatch between lines is worse than a plain reference.
4. Log the reference file per line/hash and listen to every line next to its neighbours, not alone.
5. A TTS-derived or spliced anchor is a fallback only, must pass listening, and must never be presented as a human anchor.

## 6. Take selection (revised 25 Dec 2026)

For every film, in this order:

1. **Anchor first.** One clean consented single-speaker anchor passes the calibrated gate in §10 (6–30 s, voiced ≥30%, 2-s phrase-median IQR ≤5.0 st over ≥3 valid blocks, span ≤10 st, no internal gap >0.8 s, ASR transcript ≥95%, consent/rights sidecar, human listen). Freeze it for the film.
2. **Generate candidates from a fixed seed list applied in the same order to every line** (e.g. 3 takes per line). **VoxCPM2 seeds are not reproducible:** no seed lottery, no "same seed reproduces this take" claims, no per-line seed changes. Every call is an independent candidate; log seed, call index, hash and metrics.
3. **Gate then rank.** Discard any take failing Tier 1 hard gates; rank Tier-1-passing takes per line by the declared weighted distance `d` (closeness to matched-sentence medians); report Tier 2 and film-level Tier 3 (§10). Never pick a take by MFCC "anchor similarity".
4. **Reroll rule:** if a line has no Tier-1 pass, run one whole-session reroll (all lines, next seed block), max **2 whole-session rerolls**; after that change only punctuation/text shaping or replace the anchor. Never tweak a per-line style or seed.
5. **Human audition is mandatory.** The agent cannot hear. A human A/Bs every line against the anchor and listens to the full assembled stem. Metrics narrow and reject; they never sign off timbre, naturalness, accent, perceived octave or emotional tone. **Never report a film as "cleared" from measurements alone.**

## 7. Dialogue post

The voice is not finished when the take is chosen.

- **Edit:** cut per line or phrase; keep breaths, small pauses and hesitations where they mean something; remove dead air; no clipped consonants or plosives.
- **Pauses and assembly (measured 2026 target):** use **one definition per comparison**. For comparison to the Zack corpus, measure **word-gap pauses ≥0.25 s** on raw takes (same ASR family); report the energy detector (< speech median −25 dB, ≥0.18 s) only as a secondary raw-take check. Film-level targets: word-gap pause rate **0.19–0.31/s soft** (hard pragmatic 0.10–0.45/s); **max internal gap ≤0.90 s hard** (warn >0.72 s; design ≤0.80 s); **spurious/unpunctuated mid-clause pauses: 0 target, ≤1/film warn, ≥2 fail**; pauses should sit at sentence boundaries, and comma pauses where the wording calls for them. Old chosen Film 003's energy pause rate was **0.171/s**, below the 0.19 target. Assemble with inter-line gaps **≤0.8 s** except 1–2 storyboarded beats; film speech density **≥0.90 target ≥0.95** (reference 0.984; old Film 003 was 0.753 with 1.17–1.42 s gaps — do not carry that spacing forward).
- **Room tone:** one continuous low room tone under the whole film; never let a cut land on digital black.
- **Chain:** `base_audio.voice_chain()`: 85 Hz HP, mud cut, presence, air, 2.6:1 comp, de-ess, -19 dBFS, 7 % room. Apply to the assembled voice stem or per line consistently, not differently per line.
- **Space:** pick one room for the narrator and keep it; do not stack a different reverb on every line.
- **Mix:** voice 8-11 dB over the ducked bed; duck music/FX only 2-4 dB in 1-4 kHz during speech; speech 300 Hz-3.4 kHz stays clear.
- **Measure:** loudness and true peak on the decoded final MP4, not the WAV. Re-measure the post-processed voice stem (EQ/comp can change f0/range/dynamics).

## 8. Full take sheet

Keep a film-level row (`anchor` file + SHA-256, consent sidecar, film style setting = none/identical neutral tag, params, fixed seed list) and one row per line: id, spoken text, delivery brief note (not a style prefix), intended pace, key punctuation pause, take seeds/draws, gate results, chosen draw. Build the timeline from the chosen takes, not from the draft.

```json
{
  "film": {
    "anchor": "audio/anchor/anchor.wav",
    "anchor_sha256": "…",
    "consent": "audio/anchor/CONSENT.md",
    "style": "none",
    "seed_list": [1103, 1203, 1303]
  },
  "lines": [
    {
      "id": "L2",
      "text": "Well, partly. The numbers are real, but the story is simpler than that.",
      "delivery_note": {
        "emphasis": "simpler",
        "pace": "small pause after 'Well, partly'"
      }
    }
  ]
}
```

The Film 001/002 scripts live in their own project folders; do not reuse a superseded draft sheet.

## 9. Report

Line id, spoken text, anchor file/hash, film style setting, seeds tried (with call index/hash), Tier 1/2/3 gate results, chosen draw, duration, words/s, pauses (count, rate, max, boundary/spurious), rejected takes, one-line reason, and the named human audition result (who listened, A/B pass, full-film listen pass). Keep it in `audio/tts-report.json` and the brief. Never write "cleared" from measurements alone; human audition is a separate blocking sign-off.

## 10. 2026-12-25 update from reference study

Source: `research/2026-12-24-reference-study/02-zack-voice-delivery.md`, `05-synthesis-film003-rebuild-spec.md` §5, `08-voxcpm2-capability-and-pilot.md`.

**What failed in old Film 003 (do not repeat):** per-line style prompts, a different seed on every take/line, measurement-only selection with no pitch term, and a weak 9.37 s anchor (24.6% voiced, multi-pitch jumps, dead gaps). Result: chosen-line f0 spread **18.9 st** across 10 measurable lines, only **3/10** in the pitch band; **23/30 measurable takes (76.7%) outside** the target band (3/33 null); selected an unvoiced take; not one consistent voice. Do not attribute the failure to one factor (confounded); do not restore per-line tags or seed picking.

**Anchor gate (all required; provisional until first clean human pass):** single consenting adult, not an impersonation; 6–30 s (8–20 s recommended), dry mono, no music/SFX, quiet room, natural steady read of unrelated neutral text (~30–45 words); **voiced ≥30%** of trimmed frames (warn <50%); **2-s non-overlapping phrase-median f0 IQR ≤5.0 st**, blocks with ≥4 voiced frames only, **≥3 valid blocks** required (if fewer, record longer/re-record), phrase-median span ≤10 st; **no internal gap >0.8 s**; ASR transcript ≥95% word match; store `CONSENT.md` / licence + `anchor.wav` SHA-256; human listen mandatory. Reject `narrator-discovery` (24.6% voiced, ~99→226 Hz, phrase IQR 7.15 st, dead gaps). TTS-derived splice is a proxy pass example only, not production.

**Fixed style + seeds:** one style setting for the entire film (tags are plain text, no parser; prefer none/neutral). VoxCPM2 seeds are **not reproducible** (same seed repeats corr 0.47–0.85 or match); use a fixed seed list applied to all lines; every call is a candidate; no fixed-seed reproducibility claim. 10-line script → 3 takes/line = **30 calls ≈ 8–20 min** on the RTX 3060 (15–39 s/call; standard RTF ≈4.3–6.8 compute-s per audio-s). Whole-session reroll cap **2**. Prompt-cache APIs on `model.tts_model` are optional/experimental fallback.

**Tiered gates:**
- **Tier 1 hard per take:** no null f0; voiced ≥15% (warn <30%); f0 median 110–205 Hz; wps 2.4–3.8; max pause ≤0.90 s (warn >0.72 s; no unpunctuated pause >0.40 s); ASR content ≥95% after number-format normalisation (flag proper nouns for human). Dynamics are not gated per line.
- **Tier 2 soft per line (ranking/diagnostics, not rejection):** f0 121.6–200.2 Hz (stronger 125.9–175.4), range 7.83–16.11 st, std 3.80–6.28 st, wps 2.67–3.10, dynamics 12.6–16.5 dB, voiced ≥30%.
- **Tier 3 film-level (2026 reference target):** film median f0 **125.9–175.4 Hz** (reference median 154.2) and ≥70% of lines in 121.6–200.2; line-median f0 **spread ≤5.0 st hard, ≤3.0 st target**; median range ~15.6 st (gate 10.0–17.0 st), std ~5.96 st (gate 3.8–6.3 st); median wps ~2.84 delivered (gate 2.67–3.10; script articulation 3.08–3.10); median RMS dynamics ~14.2 dB (gate 12.6–16.5); speech density ~0.984 (gate ≥0.90, target ≥0.95); endings fall (statements median ≤−2.0 st, ≥55% fall ≥1 st, ≤25% rise; number sentences median ≤−3.0 st, ≥60% fall ≥1 st); if n≥5 number tokens / ≥2 number lines, number emphasis mean f0 ≥+2.0 st, RMS ≥−1.0 dB, duration ≥1.15× line mean (reference numbers +3.28 st, you/your +2.70 st); final-word lengthening ≥1.25× only when n≥6; pause/assembly targets as in §7.

**Human audition is mandatory (blocking):** the agent cannot hear. Human A/B every line against the anchor and listen to the whole dry stem on the animatic; check one person throughout, no whispered/female/child-like/robotic outlier, intelligible numbers/names, calm final landing. Any identity/intelligibility "no" rejects the take/session. Never claim "cleared" from measurements alone. Reference draft: `05` §4.7 is a 10-sentence / **134-token** script at 3.08–3.10 wps ≈ **44.6–44.9 s** (timing is coupled to token count; see `human-dialogue-pass`).

*Source: research/2026-12-24-reference-study (25 Dec 2026, 3 audit rounds pass).*
