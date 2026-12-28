# Projects

Film project folders live outside this workspace (or are supplied with `--project <dir>`). Old film projects and archive notes have been removed from Filmcraft; this repository keeps only the current studio tooling and standard.

When a new film starts, scaffold it with:

```powershell
python scripts/new_film.py --project <new-project-dir> --film-number <n> --title "<clean title>" --working-title "<working title>"
```

Each project receives:

- `film-brief.json` / `film-brief.md` — draft brief to fill and approve
- `sound-licence-ledger.csv` — final music, ambience and foley rights
- `NEW-FILM-CHECKLIST.md` — the default workflow and gates
- `review/` — scene review log/template, `scene-config.json`, version snapshots and the Review-UI audit log
- `audio/review/` — sound-cue sheet and audio-master/sound-craft reports
- `audio/music-candidates/` — music selection pack with an OPEN owner choice
- `qa/craft-review/` and `qa/ab/` — craft review packets and blind A/B output

See [`../docs/18-new-film-playbook.md`](../docs/18-new-film-playbook.md) and [`../README.md`](../README.md). The Remotion toolchain lives in `projects/remotion/`; see its README for stack notes.
