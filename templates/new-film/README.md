# New-film templates

Templates for every new Contact Sheet short under [`docs/18-new-film-playbook.md`](../../docs/18-new-film-playbook.md).

| File | Use |
|---|---|
| `new-film-checklist.md` | Step-by-step default checklist: scaffold, global kit, music pack, craft modules, scene review, sound craft, audio master, preflight |
| `sound-cues.template.json` | Cue-sheet template for `scripts/sound_craft.py` |
| `brief-template.md` | Human working brief: identity, format, beats, voice, sound, visuals, craft artefacts, metadata, preflight |
| `film-brief.template.json` | Machine-readable brief for `scripts/validate_film.py`; replace all placeholders before preflight |
| `sound-licence-ledger.csv` | Licence ledger: one row per final music/ambience/foley asset |

Scaffold a new film (default entry point):

```powershell
python scripts/new_film.py --project <new-project-dir> --film-number 5 --title "Clean title" --working-title "Working title"
```

Example preflight:

```powershell
# template-only control (will FAIL until placeholders are replaced):
python scripts/validate_film.py --brief templates/new-film/film-brief.template.json --ledger templates/new-film/sound-licence-ledger.csv

# real new film (also validates craft review, audio master, sound craft, music pack, scene log and Review-UI config):
python scripts/validate_film.py --brief <project>/film-brief.json --ledger <project>/sound-licence-ledger.csv --project <project>
```

The template JSON is an example shape, not an approved film. A real project must fill the real narrator consent/licence, real source count, real audition scores, real music choice and real ledger rows. The validator checks artefacts; human watching, listening and claim verification remain mandatory gates.
