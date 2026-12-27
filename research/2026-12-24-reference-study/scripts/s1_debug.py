import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
for vid in ["qKP5dQVvCfA", "t0ezeZ4Iag4", "JEUlSDAXlXU", "MMaQpXnMaDk", "IqXzCiuX2ck", "rQ64SjmogKg"]:
    d = json.load(open(ROOT / "data" / "zack" / f"{vid}.json", encoding="utf-8"))
    print("==", vid)
    for i, s in enumerate(d["language"]["sentences"]):
        print(f"  {i}: {s!r}")
