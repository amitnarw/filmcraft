# 15 — Sound QA (`scripts/audio_qa.py`)

`scripts/audio_qa.py` measures the delivered audio track and can also inspect stems/timings. It is a measurement tool, not a replacement for listening.

## Usage

```powershell
# final MP4 loudness / peak / basic delivery checks
python scripts/audio_qa.py --video out/film.mp4 --json qa/audio_qa.json

# optional word timings or voice stem for gap/bed checks
python scripts/audio_qa.py --video out/film.mp4 --words words.json --voice-stem audio/stems/voice.wav --json qa/audio_qa.json
```

Use `--json` on every film and keep the report with the project QA output.

## What it measures

- Integrated loudness (LUFS), true peak (dBTP), loudness range (LRA), sample rate/channels and basic decode checks.
- Head/tail levels and any gap/bed proxies that can be derived from the supplied inputs.
- Optional band checks (for example high-band noise in foley-free windows) where supported by the script.

## Gates for new films

- Decoded delivery loudness: **−14 LUFS ±1** (the audio-master gate enforces this).
- Decoded true peak: **≤ −1 dBTP**.
- No audible hiss, static or constant noise-floor bed in quiet/foley-free windows.
- Dialogue is clear and consistently above the bed; music/ambience tails cross the loop seam.
- Every stem and the full mix has human audition scores and owner sign-off in the brief.

`scripts/audio_master.py` runs the loudness/true-peak gate automatically from `scripts/finish.py --audio`. `scripts/sound_craft.py` checks cue onset/take/hit timing from `audio/review/cues.json`.

## Limitations

- Loudness/peak measurements do not judge taste, naturalness or noise annoyance.
- Proxy checks depend on the inputs supplied (word timings, stems); a missing input is not a pass.
- Final approval requires listening on phone speaker, earbuds and laptop by the owner.
