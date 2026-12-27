# Film 004+ templates

Working templates for every new Film 004+ Contact Sheet short under [`docs/18-film004-shortform-playbook.md`](../../docs/18-film004-shortform-playbook.md).

| File | Use |
|---|---|
| `brief-template.md` | Human working brief: identity, format, beat sheet, voice, sound, visuals, metadata, preflight output |
| `film004-brief.template.json` | Machine-readable brief for `scripts/validate_film004.py`; copy and replace the placeholder values |
| `sound-licence-ledger.csv` | Licence ledger: one row per music/ambience/foley asset; real source URL, creator, licence, commercial-use flag, attribution text, downloaded date, usage |

Example preflight:

```powershell
python scripts/validate_film004.py --brief templates/film004-shortform/film004-brief.template.json --ledger templates/film004-shortform/sound-licence-ledger.csv
```

The template JSON is an example shape, not an approved film. A real project must fill real narrator consent/licence, real source count, real audition scores and ledger rows. The validator checks the brief + ledger; human watching/listening and the claim ledger remain mandatory gates.
