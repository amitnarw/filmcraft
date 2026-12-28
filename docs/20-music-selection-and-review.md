# 20 — Music selection pack and owner listening gate

**Status:** mandatory for every new Contact Sheet film.
**Applies:** at the global-kit stage, before scenes are built.

## 1. Why this rule exists

Choosing one track silently and locking it into the mix means the owner first hears (or dislikes) the music after the film is built. The owner chooses the music from the start, after hearing the selected pick and alternatives.

## 2. Rule

Before scene builds begin, prepare a **Music Selection Pack** in `audio/music-candidates/`:

1. **3–5 candidate tracks** (normally 3: editor's pick + 2 alternatives), all:
   - licensed or recorded, commercial use and YouTube monetisation allowed (CC-BY 4.0, CC0, public domain, commissioned/recorded);
   - no AI music, no paid APIs, no unlicensed previews;
   - logged in `candidate-licence-ledger.csv` with title, creator, source URL, licence, exact attribution text and download date. Keep candidate-only rows in the candidate ledger.
2. **Exact source sections** for every candidate:
   - source file and selected source start–end seconds;
   - edit points/crossfades and how the cue maps to the film beats (oddity, mechanism stages, reveal, loop tail);
   - where a lift or calm tail comes from in the track, or the planned ride.
3. **One audition demo per candidate**, 25–35 seconds, showing the opening section + reveal-to-tail section in film order with a short crossfade and tiny fade edges where needed:
   - level-match all demos to the same target (for example −20 to −22 LUFS);
   - name files by label/name, e.g. `demos/A-<slug>-30s-demo.m4a`;
   - add `PLAYLIST.md` with exact source timecodes and attribution;
   - optional voice-less full-length mockups for shortlisted cues.
4. **Short recommendation note** (`README.md`): selected candidate and concrete reasons, tradeoffs for alternatives, and exact attribution for each candidate.
5. **Owner listening gate:** the owner listens to every demo on laptop, earbuds and phone and records a choice (or rejects all) in `OWNER-CHOICE.md` with date and notes. **Do not lock music into final stems or scene builds before this choice.** A provisional scratch bed is allowed in early tests only if clearly marked provisional.
6. **Ledger split:** only the chosen track moves into the film's final `sound-licence-ledger.csv` and published credits. Candidate-only rows stay in `candidate-licence-ledger.csv`.
7. **After the choice:** edit the cue to the approved section, fill `audio/review/cues.json`, run `scripts/sound_craft.py --json audio/review/sound_craft.json`, and let `scripts/finish.py --audio ...` run the default audio master gate (`audio/review/audio_master.json`).
8. If the owner changes the music after scenes exist, only the audio bed and any music-synced rides change; scenes whose picture/timing depends on music are re-checked/reopened per `docs/19`.

## 3. Candidate demo format

| Field | Value |
|---|---|
| Candidate | A / B / C / D |
| Track | title, creator, source URL |
| Licence | CC-BY 4.0 / CC0 / public domain + exact attribution |
| Source section | e.g. source `1.5–15.5 s` (opening) + `39.4–54.5 s` (reveal/tail) |
| Edit | 0.8–1.5 s equal-power crossfade; short tail fade; level-matched |
| Demo file | `demos/<slug>-30s-demo.m4a` |
| Full mockup (optional) | `mockups/<slug>-<runtime>s-bed.wav` (voice-less) |
| Owner decision | `OWNER-CHOICE.md` — chosen/rejected + notes |

The arrangement is editorial: the owner must hear the part that will actually be used, not a random 30 s of the track.

## 4. Templates and scaffolding

`scripts/new_film.py` creates `audio/music-candidates/` with:

- `OWNER-CHOICE.md` (from `OWNER-CHOICE.template.md`, starting OPEN)
- `candidate-licence-ledger.csv` (placeholder rows to replace)
- `music-candidates.csv`
- `music-review-sheet.md`
- `demos/` and `mockups/`

Preflight (`scripts/validate_film.py --project`) requires a recorded non-placeholder `OWNER-CHOICE.md` and 3–5 valid rows in `candidate-licence-ledger.csv`.

## 5. Source triggers

- `templates/music-review/`
- `skills/music-supervisor`
- `docs/18-new-film-playbook.md` §6, `docs/21-craft-rules.md`
- `scripts/sound_craft.py`, `scripts/audio_master.py`, `scripts/finish.py`, `scripts/validate_film.py`
