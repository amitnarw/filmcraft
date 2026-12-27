#!/usr/bin/env python3
"""Compare Film 003's script with reference script measures using the same language features."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
import extract

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
script = json.loads((PB / "script.json").read_text(encoding="utf-8"))
text = " ".join(l["text"] for l in script["lines"])
segs = [{"start": 0, "end": 1, "text": l["text"]} for l in script["lines"]]
lf = extract.language_features(segs, [])
lf.pop("full_text", None)
ours = json.loads((ROOT / "data" / "ours" / "voice_ours.json").read_text(encoding="utf-8"))
ch = ours["chosen"]
# segments per line with wps from chosen durations
seg_wps = [(lid, v["words"], v["dur_s"], v["wps"], v["f0_median_hz"], v["f0_range_st"], v["pauses_s"]) for lid, v in ch.items()]
out = {"language": lf, "lines": seg_wps}
(ROOT / "data" / "ours" / "script_ours.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(lf, indent=1, ensure_ascii=False)[:1800])
print("lines (id, words, dur_s, wps, f0, range_st, pauses):")
for x in seg_wps:
    print(" ", x)
