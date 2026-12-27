import json, re, glob, sys
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
Z = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(str(ROOT / "data" / "zack" / "*.json")))]
NARR = [r for r in Z if r["id"] != "fRB508Qj3eQ"]
def op(t):
    tl = t.lower()
    if tl.startswith("have you ever"): return "have_you_ever"
    if tl.startswith("imagine"): return "imagine"
    if re.match(r"^(if|when)\b", tl): return "if_when"
    if re.match(r"^(you|your)\b", tl): return "you"
    if t.endswith("?"): return "question"
    return "statement"
for k in ["statement", "if_when", "you", "have_you_ever", "question", "imagine"]:
    xs = [len(re.findall(r"[A-Za-z0-9']+", r["language"]["first_sentence"])) for r in NARR if op(r["language"]["first_sentence"]) == k]
    if xs: print(k, "n", len(xs), "median", np.median(xs), "mean", round(float(np.mean(xs)), 1), "min", min(xs), "max", max(xs))
# first-turn timing by sentence 1 end compare: mean gap
print("word counts all first sentences: median", np.median([len(re.findall(r"[A-Za-z0-9']+", r["language"]["first_sentence"])) for r in NARR]))
