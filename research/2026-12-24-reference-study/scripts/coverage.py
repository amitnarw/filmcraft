#!/usr/bin/env python3
"""Data-quality / coverage report for the reference study."""
import json, sys, re
from pathlib import Path
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
out = {}
for platform in ("zack", "ver"):
    recs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "data" / platform).glob("*.json"))]
    issues = []
    years = Counter()
    durations = []
    for r in recs:
        a, v, l = r["audio"], r["video"], r["language"]
        rid = r["id"]
        if not r.get("view_count"):
            issues.append((rid, "missing view_count"))
        if not r.get("title"):
            issues.append((rid, "missing title"))
        if not a.get("f0_median_hz"):
            issues.append((rid, "missing/None f0_median (possible no speech or very short)"))
        if (a.get("f0_median_hz") or 0) < 75:
            issues.append((rid, f"suspicious f0 {a.get('f0_median_hz')} Hz (possible non-speech)"))
        if (l.get("n_words") or 0) < 20:
            issues.append((rid, f"very few words ({l.get('n_words')})"))
        if r.get("upload_date"):
            years[str(r["upload_date"])[:4]] += 1
        durations.append(v.get("duration_s"))
    # batch coverage
    missing = []
    for bf in sorted((ROOT / "data" / "batches").glob(f"{platform}-*.txt")):
        for line in bf.read_text(encoding="utf-8").splitlines():
            if line.strip():
                vid = line.split("\t")[0].strip()
                if not (ROOT / "data" / platform / f"{vid}.json").exists():
                    missing.append((bf.name, vid))
    out[platform] = {"n": len(recs), "years": dict(sorted(years.items())), "missing": missing,
                     "issues": issues, "contact_sheets": len(list((ROOT / "contact").glob("*.jpg")))}
    print(f"== {platform}: n={len(recs)} | years={dict(sorted(years.items()))} | missing={missing}")
    for i in issues:
        print("  issue:", i)
print("contact sheets total:", len(list((ROOT / "contact").glob("*.jpg"))))
# notes
notes = sorted(p.name for p in (ROOT / "data" / "notes").glob("*.md"))
print("notes:", notes)
out["notes"] = notes
(ROOT / "data" / "coverage.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
