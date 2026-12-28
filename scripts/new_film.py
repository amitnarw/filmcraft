#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Create a new-standard Contact Sheet film project skeleton.

Copies the new-film templates into a project folder: brief JSON, sound licence
ledger, scene review pack, music selection pack, sound-cue sheet, Review-UI
scene config, QA folders and the default workflow checklist.

The scaffold only creates files; it does not approve anything. The brief starts
as ``status: draft`` with approval fields reset, the music pack has an OPEN
OWNER-CHOICE, candidate/licence ledgers keep REPLACE placeholder rows, and the
scene review log is header-only until the owner/scene work fills it.

Usage:
    python scripts/new_film.py --project <dir> --film-number 5 --title "Clean title" --working-title "Working title"
    python scripts/new_film.py ... --dry-run

Exit codes: 0 = created (or dry-run printed), 1 = refused/error, 2 = usage error.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"
FILM_T = TEMPLATES / "new-film"
SCENE_T = TEMPLATES / "scene-review"
MUSIC_T = TEMPLATES / "music-review"
REVIEW_T = TEMPLATES / "review-ui"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def build_brief(film_number: int, title: str, working_title: str) -> dict:
    template = json.loads(read_text(FILM_T / "film-brief.template.json"))
    template["project"] = "film-%03d" % film_number
    template["film_number"] = film_number
    template["title"] = title
    template["working_title"] = working_title
    template["status"] = "draft"
    narr = template.setdefault("narrator", {})
    narr["type"] = "human"
    narr["name"] = ""
    narr["approved"] = False
    narr["placeholder"] = True
    narr["licence"] = ""
    sound = template.setdefault("sound", {})
    sound["ai_audio"] = False
    return template


def build_scene_config(film_number: int, title: str) -> str:
    data = json.loads(read_text(REVIEW_T / "scene-config.template.json"))
    data["film_number"] = film_number
    data["title"] = title
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def header_only_csv(path: Path) -> str:
    lines = read_text(path).splitlines()
    return (lines[0] if lines else "") + "\n"


def qa_readme(film_number: int, title: str) -> str:
    return f"""# QA commands ? Film {film_number:03d}: {title}

Run from the Filmcraft repository root (or adjust paths). All thresholds are starting values/advisory until calibrated; the owner's eye and ear are final.

## Per-scene craft review (deliver with every scene)

```powershell
python scripts/craft_review.py --video review/scene-XX-<slug>/scene-XX.mp4 --out review/scene-XX-<slug>/craft-review --brief "<one sentence>" --camera-note "<camera note>" --shots <timeline.json>
```

Deliver `craft-review/metrics.json`, `report.md`, `packet.png` and tiles with the scene clip + stills + `NOTES.md`.

## Blind matched A/B for look/feel changes to an approved scene

```powershell
python scripts/craft_review.py --ab-old <old.mp4> --ab-new <new.mp4> --out qa/ab --ab-samples 4
```

Do not open `qa/ab/blind/ab-key.json` until the A/B verdict is recorded.

## Sound craft

Fill `audio/review/cues.json`, then:

```powershell
python scripts/sound_craft.py --cues audio/review/cues.json --json audio/review/sound_craft.json
```

## Review-UI Phase 1 (structured scene-control panel, local only)

```powershell
node review-ui/server.cjs --project <this project> --port 5180
```

Open `http://127.0.0.1:5180/`. Edit structured scene controls, preview, save a version, render changed scenes/chunks through the cache, refresh QA and revert versions. Every action is written to `review/audit-log.jsonl`; scene config lives in `review/scene-config.json`.

## Final finish (audio-master gate is mandatory for new films)

```powershell
python scripts/finish.py --in out/raw/clean.mp4 --audio public/mix.wav --out out/film.mp4 --report audio/review/finish-report.json
```

The finish always runs `scripts/audio_master.py` when `--audio` is supplied (decoded AAC -14 LUFS +/-1, true peak <= -1 dBTP, bounded retries). Save the master result as `audio/review/audio_master.json` (the `audioMaster` block from the finish report, or run `scripts/audio_master.py --json audio/review/audio_master.json`).

## Full-film craft review

```powershell
python scripts/craft_review.py --video out/film.mp4 --out qa/craft-review --brief "<one sentence>" --camera-note "<camera note>" --shots <timeline.json>
```

Required: `qa/craft-review/metrics.json`, `packet.png`, `report.md`.

## Preflight (after every scene is APPROVED_LOCKED)

```powershell
python scripts/validate_film.py --brief film-brief.json --ledger sound-licence-ledger.csv --project .
```

Also checks: craft-review metrics/packet/report, audio-master gate report, sound-craft report, music pack `OWNER-CHOICE.md` + candidate ledger, all `review/review-log.csv` rows `APPROVED_LOCKED`, and the Review-UI scene config.
"""


def build_plan(project: Path, film_number: int, title: str, working_title: str) -> dict[Path, str | None]:
    """Map destination path -> exact text to write, or None to copy a template."""
    return {
        project / "film-brief.json": json.dumps(build_brief(film_number, title, working_title), indent=2, ensure_ascii=False) + "\n",
        project / "film-brief.md": None,
        project / "sound-licence-ledger.csv": None,
        project / "NEW-FILM-CHECKLIST.md": read_text(FILM_T / "new-film-checklist.md")
            .replace("{{FILM_NUMBER}}", f"{film_number:03d}")
            .replace("{{TITLE}}", title)
            .replace("{{PROJECT}}", str(project)),
        project / "review" / "README.md": None,
        project / "review" / "scene-review-template.md": None,
        project / "review" / "review-log.csv": header_only_csv(SCENE_T / "scene-review-log.csv"),
        project / "review" / "scene-config.json": build_scene_config(film_number, title),
        project / "review" / "versions" / ".gitkeep": "",
        project / "review" / "status.md": f"# Film {film_number:03d} ? {title}: review status\n\n"
        "**Global kit:** not locked yet\n**Scene blocks:** fill 5?12 s blocks in `review/review-log.csv` after the script/timing lock\n\n"
        "| Scene | Range (s) | Status | Notes |\n|---|---|---|---|\n"
        "| 01 |  | NOT_STARTED |  |\n\n"
        "Only the owner marks a scene `APPROVED_LOCKED`. Build one scene at a time; no whole-film render/finish before every scene is approved (`docs/19-scene-by-scene-review.md`).\n",
        project / "audio" / "review" / "cues.json": None,
        project / "audio" / "review" / "README.md": "Place `audio_master.json`, `sound_craft.json` and `cues.json` here; the preflight validator reads the reports (see `qa/README.md`).\n",
        project / "audio" / "music-candidates" / "music-review-sheet.md": None,
        project / "audio" / "music-candidates" / "music-candidates.csv": None,
        project / "audio" / "music-candidates" / "candidate-licence-ledger.csv": None,
        project / "audio" / "music-candidates" / "OWNER-CHOICE.md": read_text(MUSIC_T / "OWNER-CHOICE.template.md")
            .replace("{{FILM_NUMBER}}", f"{film_number:03d}")
            .replace("{{TITLE}}", title),
        project / "audio" / "music-candidates" / "demos" / ".gitkeep": "",
        project / "audio" / "music-candidates" / "mockups" / ".gitkeep": "",
        project / "qa" / "craft-review" / ".gitkeep": "",
        project / "qa" / "ab" / ".gitkeep": "",
        project / "qa" / "README.md": qa_readme(film_number, title),
    }


COPY_SOURCES: dict[str, Path] = {
    "film-brief.md": FILM_T / "brief-template.md",
    "sound-licence-ledger.csv": FILM_T / "sound-licence-ledger.csv",
    "review/README.md": SCENE_T / "README.md",
    "review/scene-review-template.md": SCENE_T / "scene-review-template.md",
    "audio/review/cues.json": FILM_T / "sound-cues.template.json",
    "audio/music-candidates/music-review-sheet.md": MUSIC_T / "music-review-sheet.md",
    "audio/music-candidates/music-candidates.csv": MUSIC_T / "music-candidates.csv",
    "audio/music-candidates/candidate-licence-ledger.csv": MUSIC_T / "candidate-licence-ledger.csv",
}


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Create a new-standard Contact Sheet film project skeleton.")
    ap.add_argument("--project", required=True, help="target project directory")
    ap.add_argument("--film-number", type=int, required=True, help="positive film number for this film")
    ap.add_argument("--title", required=True, help="final/clean title (no hashtags, <=100 chars)")
    ap.add_argument("--working-title", default="", help="working title (defaults to --title)")
    ap.add_argument("--force", action="store_true", help="allow writing into an existing non-empty project directory (never overwrites existing files)")
    ap.add_argument("--dry-run", action="store_true", help="print the files that would be created; write nothing")
    args = ap.parse_args(argv)

    film_number = args.film_number
    if film_number < 1:
        print("ERROR: --film-number must be a positive integer", file=sys.stderr)
        return 2
    title = args.title.strip()
    working_title = (args.working_title or title).strip()
    if not title or len(title) > 100 or "#" in title:
        print("ERROR: --title must be 1-100 chars and contain no hashtags", file=sys.stderr)
        return 2
    if not working_title or len(working_title) > 100 or "#" in working_title:
        print("ERROR: --working-title must be 1-100 chars and contain no hashtags", file=sys.stderr)
        return 2

    project = Path(args.project).resolve()
    if project.exists() and any(project.iterdir()) and not args.force:
        print(f"ERROR: project directory is not empty: {project} (use --force to add missing files only)", file=sys.stderr)
        return 1

    plan = build_plan(project, film_number, title, working_title)
    for rel, src in COPY_SOURCES.items():
        dest = project / rel
        if dest not in plan:
            plan[dest] = None
            if not src.exists():
                print(f"ERROR: template missing: {src}", file=sys.stderr)
                return 1
    existing = [p for p in plan if p.exists()]
    if existing and not args.force:
        print("ERROR: target files already exist (use --force to keep them and skip existing):", file=sys.stderr)
        for p in existing[:10]:
            print(f"  {p}", file=sys.stderr)
        return 1

    if args.dry_run:
        print(f"[dry-run] would create {len(plan)} files in {project}")
        for p in sorted(plan):
            print(f"  {p.relative_to(project) if p.is_relative_to(project) else p}")
        return 0

    created = 0
    skipped = 0
    project.mkdir(parents=True, exist_ok=True)
    for dest, text in plan.items():
        if dest.exists():
            skipped += 1
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        if text is None:
            # copied template: resolve source by matching relative key
            rel = dest.relative_to(project).as_posix()
            src = COPY_SOURCES.get(rel)
            if src is None:
                # brief/other generated values are never None with unknown key
                print(f"ERROR: no source template for {rel}", file=sys.stderr)
                return 1
            dest.write_bytes(src.read_bytes())
        else:
            dest.write_text(text.replace("\r\n", "\n"), encoding="utf-8", newline="\n")
        created += 1

    print(f"Created film {film_number:03d} scaffold in {project}")
    print(f"  written: {created}, skipped existing: {skipped}")
    print("Next:")
    print("  1. Fill film-brief.json + sound-licence-ledger.csv; lock the script/kit and scene blocks in review/review-log.csv.")
    print("  2. Build the music selection pack and owner choice (audio/music-candidates/OWNER-CHOICE.md).")
    print("  3. Build one scene at a time with templates/threejs modules + craft_review.py packet; wait for owner APPROVED_LOCKED.")
    print("  4. Edit structured scene controls in review/scene-config.json via review-ui/server.cjs; preview, render changed chunks, refresh QA.")
    print("  5. Sound craft report -> audio/review/sound_craft.json; finish with the mandatory audio-master gate -> audio/review/audio_master.json.")
    print("  6. Full preflight: python scripts/validate_film.py --brief film-brief.json --ledger sound-licence-ledger.csv --project .")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
