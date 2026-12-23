---
name: music-supervisor
description: Choose, license, edit and credit the score. Scott Buckley CC-BY 4.0 library, energy-arc analysis, beat-aligned edit, 4-5 dB ducking, attribution in publish.md.
---

# Music supervisor

1. **Shortlist 2–4 tracks** by mood + arc, from Scott Buckley's CC-BY 4.0 library (https://www.scottbuckley.com.au/library/). Verify the MP3 URL returns 200 before promising it. Record the listen links for the owner (YouTube / SoundCloud / Spotify).
2. **Download** to `<project>/public/music/` and note the exact title, composer, license, source URL.
3. **Analyse the energy arc**: per-second RMS of the track (numpy) → find quiet intro, builds, peak, resolution. Pick the section whose shape matches the beat sheet:
   - catch: low pulse
   - reveal: space / breath
   - idea + proof: steady build
   - scale: lift
   - payoff: emotional peak
   - landing: resolve and fade
4. **Edit**: assemble the film-length cue from 2–4 sections. Cut at onsets/phrase boundaries; equal-power crossfades 0.6–1.5 s; start the film with the track already playing (no dead air); end with a 2–3 s fade to true silence.
5. **Mix**: music −20 LUFS under voice, rising to about −16 LUFS in no-voice beats and the ending. Duck the voice over the music with `sidechain_duck(depth_db=4.5)`. The swell must land on the payoff line.
6. **Credit**: put the exact attribution string in `publish.md` ("'Title' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au") and also in the file metadata comment.
7. **Audition gate**: export an audition clip (voice + music, 30–45 s around the payoff) for the owner when the track is chosen by ear.

No AI music generation (gateway key is dead: 401). No CC0 placeholder cues in the final cut.
