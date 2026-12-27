#!/usr/bin/env python3
import json, re, sys, glob
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
Z = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(str(ROOT / "data" / "zack" / "*.json")))]
NARR = [r for r in Z if r["id"] != "fRB508Qj3eQ"]
def merge(r):
    out = []
    for s in r["language"]["sentences"]:
        if out and (re.search(r"\b(?:Mr|Mrs|Ms|Dr|Inc|Co|St|Jr|Sr)\.$", out[-1]) or s[:1].islower()): out[-1] += " " + s
        else: out.append(s)
    return out
print("=== 'You see' sentence-initial occurrences ===")
for r in NARR:
    for i, s in enumerate(merge(r)):
        if re.match(r"^you see\b", s.strip(), re.I):
            print(" ", r["id"], r["upload_date"], "s", i, "|", s[:70])
print("\n=== final sentences starting with a connective (round-1 definitions; merged sentences) ===")
CORE = {"But": r"^but\b", "So": r"^so\b", "Then": r"^then\b", "Now": r"^now\b", "You see": r"^you see\b", "Well": r"^well\b", "Because": r"^because\b"}
BROAD = {**CORE, "And": r"^and\b", "Until": r"^until\b"}
EXT = {**BROAD, "If": r"^if\b", "When": r"^when\b", "At the same time": r"^at the same time\b", "Not to mention": r"^not to mention\b", "Over time": r"^over time\b"}
from collections import Counter
c = Counter(); b = Counter(); e = Counter()
for r in NARR:
    s = merge(r)[-1].strip()
    for name, pat in CORE.items():
        if re.match(pat, s, re.I): c[name] += 1
    for name, pat in BROAD.items():
        if re.match(pat, s, re.I): b[name] += 1
    for name, pat in EXT.items():
        if re.match(pat, s, re.I): e[name] += 1
print("  core turn word:", sum(c.values()), "/55", dict(c))
print("  core + And + Until:", sum(b.values()), "/55", dict(b))
print("  any connective (adds If/When/At the same time/Not to mention/Over time):", sum(e.values()), "/55", dict(e))
print("  NOTE: superseded by s1_round1_fixes.py, which uses direct word-timing spans; counts agree.")
