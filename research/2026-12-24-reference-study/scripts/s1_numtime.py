#!/usr/bin/env python3
import json, re, sys, glob
from pathlib import Path
from collections import Counter
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
Z = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(str(ROOT / "data" / "zack" / "*.json")))]
NARR = [r for r in Z if r["id"] != "fRB508Qj3eQ"]
NUM = re.compile(r"\d")
ts = []
firsts = []; lasts = []
for r in NARR:
    dur = r["video"]["duration_s"]
    words = r["audio"]["word_timings"]
    hits = []
    for w in words:
        if NUM.search(w["word"]):
            mid = 0.5 * (w["start"] + w["end"])
            ts.append(100 * mid / dur); hits.append(mid)
    if hits:
        firsts.append(100 * hits[0] / dur); lasts.append(100 * hits[-1] / dur)
print("n digit-bearing word tokens:", len(ts))
print(f"token %dur: p10 {np.percentile(ts,10):.1f} p25 {np.percentile(ts,25):.1f} med {np.median(ts):.1f} p75 {np.percentile(ts,75):.1f} p90 {np.percentile(ts,90):.1f}")
print("decile bins:", dict(sorted(Counter(int(p // 10) * 10 for p in ts).items())))
print(f"first digit token median at {np.median(firsts):.1f}% dur; last digit token median at {np.median(lasts):.1f}% dur (n={len(firsts)} videos)")
