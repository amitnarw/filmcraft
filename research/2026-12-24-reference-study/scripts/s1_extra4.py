#!/usr/bin/env python3
import json, re, sys, glob
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
Z = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(str(ROOT / "data" / "zack" / "*.json")))]
UNTRANSCRIBED = "fRB508Qj3eQ"  # ASR failed; NOT silent
NARR = [r for r in Z if r["id"] != UNTRANSCRIBED]
CORE = {"But": r"^but\b", "So": r"^so\b", "Then": r"^then\b", "Now": r"^now\b", "You see": r"^you see\b", "Well": r"^well\b", "Because": r"^because\b"}
def era(r):
    y = int(r["upload_date"][:4]); return "2022" if y == 2022 else ("2026" if y == 2026 else "2023-25")
def merge(r):
    out = []
    for s in r["language"]["sentences"]:
        if out and (re.search(r"\b(?:Mr|Mrs|Ms|Dr|Inc|Co|St|Jr|Sr)\.$", out[-1]) or s[:1].islower()): out[-1] += " " + s
        else: out.append(s)
    return out
print("=== LONGEST RUN OF SENTENCES WITHOUT A SENTENCE-INITIAL CORE TURN (per video) ===")
for label, sel in [("2022", lambda r: era(r) == "2022"), ("2023-25", lambda r: era(r) == "2023-25"), ("2026", lambda r: era(r) == "2026"), ("all55", lambda r: True)]:
    xs = [r for r in NARR if sel(r)]
    gaps = []
    for r in xs:
        ss = merge(r)
        idx = [i for i, s in enumerate(ss) if any(re.match(p, s.strip(), re.I) for p in CORE.values())]
        bounds = [-1] + idx + [len(ss)]
        gaps.append(max(b - a - 1 for a, b in zip(bounds, bounds[1:])))
    print(f"  {label:8s} n={len(xs)} maxgap_sentences med={np.median(gaps):.1f} mean={np.mean(gaps):.2f} max={max(gaps)} p90={np.percentile(gaps,90):.1f}")
# ours: s7..s18 gap = 12
print("  ours: sentences with core-initial:", [i for i, s in enumerate(json.load(open(ROOT/'data'/'ours'/'script_ours.json', encoding='utf-8'))['language']['sentences'], 1) if re.match(r"^(but|so|then|now|you see|well|because)\b", s.strip(), re.I)])

# same but including And
CORE2 = dict(CORE); CORE2["And"] = r"^and\b"
print("\n=== WITH 'And' INCLUDED ===")
for label, sel in [("2026", lambda r: era(r) == "2026"), ("all55", lambda r: True)]:
    xs = [r for r in NARR if sel(r)]
    gaps = []
    for r in xs:
        ss = merge(r)
        idx = [i for i, s in enumerate(ss) if any(re.match(p, s.strip(), re.I) for p in CORE2.values())]
        bounds = [-1] + idx + [len(ss)]
        gaps.append(max(b - a - 1 for a, b in zip(bounds, bounds[1:])))
    print(f"  {label:8s} maxgap med={np.median(gaps):.1f} mean={np.mean(gaps):.2f} max={max(gaps)}")

# share of 2026 sentences starting with core
xs = [r for r in NARR if era(r) == "2026"]
tot = sum(len(merge(r)) for r in xs)
hits = sum(sum(1 for s in merge(r)[1:] if any(re.match(p, s.strip(), re.I) for p in CORE.values())) for r in xs)
print(f"\n2026: {hits} core-initial sentences / {tot} sentences = {100*hits/tot:.1f}%")
# ours
ours = json.load(open(ROOT/'data'/'ours'/'script_ours.json', encoding='utf-8'))['language']['sentences']
print(f"ours: 3 core-initial (+1 And) / 20 sentences = 15% (20% incl And)")
