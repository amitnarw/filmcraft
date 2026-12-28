# Film 004+ templates

Working templates for every new Film 004+ Contact Sheet short under [`docs/18-film004-shortform-playbook.md`](../../docs/18-film004-shortform-playbook.md).

| File | Use |
|---|---|
| `new-film-checklist.md` | Step-by-step default checklist for every new film: scaffold, global kit, music pack, craft modules, scene craft review, sound craft, audio master, full preflight (`scripts/new_film.py` copies and fills it) |
| `sound-cues.template.json` | Cue-sheet template for `scripts/sound_craft.py` (onsets 0..+1 frame, take rotation, hit 3–6 dB over bed) |
| `brief-template.md` | Human working brief: identity, format, beat sheet, voice, sound, visuals, craft/review artefacts, metadata, preflight output |
| `film004-brief.template.json` | Machine-readable brief for `scripts/validate_film004.py`; copy and replace the placeholder values |
| `sound-licence-ledger.csv` | Licence ledger: one row per music/ambience/foley asset; real source URL, creator, licence, commercial-use flag, attribution text, downloaded date, usage |

New film scaffold (default entry point):

```powershell
python scripts/new_film.py --project <new-project-dir> --film-number 005 --title "Clean title" --working-title "Working title"
```

Example preflight:

```powershell
# template-only control (brief + ledger):
python scripts/validate_film004.py --brief templates/film004-shortform/film004-brief.template.json --ledger templates/film004-shortform/sound-licence-ledger.csv

# real new film (also validates craft review, audio master, sound craft, music pack and scene log):
python scripts/validate_film004.py --brief <project>/film004-brief.json --ledger <project>/sound-licence-ledger.csv --project <project>
```

The template JSON is an example shape, not an approved film. A real project must fill real narrator consent/licence, real source count, real audition scores and ledger rows. The validator checks the brief + ledger (+ project artefacts when `--project` is passed); human watching/listening and the claim ledger remain mandatory gates.
