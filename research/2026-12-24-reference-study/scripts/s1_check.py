#!/usr/bin/env python3
import json, re, sys, glob
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
Z = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(str(ROOT / "data" / "zack" / "*.json")))]
UNTRANSCRIBED = "fRB508Qj3eQ"  # ASR failed; NOT silent
NARR = [r for r in Z if r["id"] != UNTRANSCRIBED]
def merge(r):
    out = []
    for s in r["language"]["sentences"]:
        if out and (re.search(r"\b(?:Mr|Mrs|Ms|Dr|Inc|Co|St|Jr|Sr)\.$", out[-1]) or s[:1].islower()): out[-1] += " " + s
        else: out.append(s)
    return out
NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?%?|\$[\d,.]+(?:\s?(?:billion|million|thousand))?")
NW = re.compile(r"\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|half|dozen)\b", re.I)
first = last = 0; first_any = last_any = 0; nvid = 0; nvid_any = 0
for r in NARR:
    ss = merge(r)
    has_d = any(NUM_RE.search(s) for s in ss)
    has_any = any(NUM_RE.search(s) or NW.search(s) for s in ss)
    if has_d:
        nvid += 1
        first += bool(NUM_RE.search(ss[0])); last += bool(NUM_RE.search(ss[-1]))
    if has_any:
        nvid_any += 1
        first_any += bool(NUM_RE.search(ss[0]) or NW.search(ss[0])); last_any += bool(NUM_RE.search(ss[-1]) or NW.search(ss[-1]))
print(f"videos with digit number: {nvid}; in sentence 1: {first}; in final sentence: {last}")
print(f"videos with any number expr: {nvid_any}; in sentence 1: {first_any}; in final sentence: {last_any}")
ns = [len(merge(r)) for r in NARR]
print("smart sentences/video: median", np.median(ns), "mean", round(float(np.mean(ns)), 2), "min", min(ns), "max", max(ns))
print("sentence length smart:", sum(ns), "sentences")
# words per sentence stats excl KpB sentence 1 (55-word)
# already fine
# how many 2026 have zero you/your
for e in ["2022", "2023-25", "2026"]:
    xs = [r for r in NARR if (str(int(r["upload_date"][:4]) == 2022) and e == "2022") or (e == "2023-25" and 2023 <= int(r["upload_date"][:4]) <= 2025) or (e == "2026" and int(r["upload_date"][:4]) == 2026)]
    print(e, "n", len(xs), "zero you/your", sum(1 for r in xs if r["language"]["counts"]["you_your"] == 0), "vids with if/when", sum(1 for r in xs if re.search(r"\b(if|when)\b", r["language"]["full_text"], re.I)))
