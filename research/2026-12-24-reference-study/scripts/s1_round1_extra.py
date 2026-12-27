#!/usr/bin/env python3
"""Round-1 extra: means, echo sensitivity, bootstrap CIs for key medians."""
import json, re, glob, sys
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(r"C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-24-reference-study")
Z = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(str(ROOT / "data" / "zack" / "*.json")))]
NARR = [r for r in Z if r["id"] != "fRB508Qj3eQ"]
def era(r):
    y = int(r["upload_date"][:4]); return "2022" if y == 2022 else ("2026" if y == 2026 else "2023-25")
def op(t):
    tl = t.lower()
    if tl.startswith("have you ever"): return "have_you_ever"
    if tl.startswith("imagine"): return "imagine"
    if re.match(r"^(if|when)\b", tl): return "if_when"
    if re.match(r"^(you|your)\b", tl): return "you"
    if t.endswith("?"): return "question"
    return "statement"
def merge(r):
    out = []
    for s in r["language"]["sentences"]:
        if out and (re.search(r"\b(?:Mr|Mrs|Ms|Dr|Inc|Co|St|Jr|Sr)\.$", out[-1]) or s[:1].islower()): out[-1] += " " + s
        else: out.append(s)
    return out
def spans_punct(r):
    wt = r["audio"]["word_timings"]; bounds = []
    ABBR = {"mr","mrs","ms","dr","inc","co","st","jr","sr","no","vs","etc","d.c","u.s"}
    for i, w in enumerate(wt):
        tok = w["word"].strip()
        if re.search(r"[.!?][\"')\]]?$", tok):
            low = re.sub(r"[.!?\"')\]]+$", "", tok).lower()
            if low in ABBR: continue
            if i + 1 < len(wt):
                nxt = wt[i + 1]["word"].strip().lstrip("\"'(")
                if nxt[:1].islower(): continue
            bounds.append(i)
    sp, start = [], 0
    for b in bounds: sp.append((start, b)); start = b + 1
    if start < len(wt): sp.append((start, len(wt) - 1))
    return sp
for r in NARR:
    r["_merged"] = merge(r); r["_op"] = op(r["_merged"][0]); r["_sp"] = spans_punct(r)

print("=== opener class views (narrated 55) ===")
for k in ["statement", "if_when", "you", "have_you_ever", "question", "imagine"]:
    xs = [r for r in NARR if r["_op"] == k]
    vs = [r["view_count"] for r in xs]
    print(f"  {k:14s} n={len(xs):2d} mean={np.mean(vs)/1e6:5.2f}M med={np.median(vs)/1e6:5.2f}M")
xs = [r for r in NARR if era(r) != "2022"]
print("  2023-26 narrated n=", len(xs))
for k in ["statement", "if_when", "you", "have_you_ever", "question", "imagine"]:
    g = [r for r in xs if r["_op"] == k]
    if g: print(f"    {k:14s} n={len(g):2d} pct={100*len(g)/len(xs):4.1f}% med={np.median([r['view_count'] for r in g])/1e6:5.2f}M")

print("\n=== echo sensitivity (add because to stoplist) ===")
STOP = set("the a an and or but so to of in on at for with from by as is was were are be been being it its this that these those he she they them his her their him you your we our i me my not no do does did have has had would can could just then than there here what when where who which how why if into out up down over back about after before all any more most some very one two".split())
def cw(t, stop=STOP): return [w.lower() for w in re.findall(r"[A-Za-z']+", t) if w.lower() not in stop and len(w) > 2]
e1 = [r["id"] for r in NARR if set(cw(r["_merged"][0])) & set(cw(r["_merged"][-1]))]
STOP2 = STOP | {"because", "while", "though", "although", "whether", "unless", "until"}
e2 = [r["id"] for r in NARR if set(cw(r["_merged"][0], STOP2)) & set(cw(r["_merged"][-1], STOP2))]
print("  published rule: ", len(e1), "/55; with because/while/etc excluded:", len(e2), "/55; difference:", set(e1) - set(e2))

print("\n=== bootstrap 95% CIs (10k resamples, percentile) for key medians ===")
rng = np.random.default_rng(20261224)
def boot(xs, fn=np.median, B=10000):
    xs = np.array(xs, float); n = len(xs)
    vals = [fn(rng.choice(xs, n, replace=True)) for _ in range(B)]
    return np.percentile(vals, 2.5), np.percentile(vals, 97.5)
s1s = [r["_sp"][0][1] and r["audio"]["word_timings"][r["_sp"][0][1]]["end"] for r in NARR]
s1p = [e / r["video"]["duration_s"] * 100 for e, r in zip(s1s, NARR)]
print(f"  s1 end s: median {np.median(s1s):.2f} bootstrap CI [{boot(s1s)[0]:.2f}, {boot(s1s)[1]:.2f}]")
print(f"  s1 end %: median {np.median(s1p):.2f} bootstrap CI [{boot(s1p)[0]:.1f}, {boot(s1p)[1]:.1f}]")
CORE = [r"^but\b", r"^so\b", r"^then\b", r"^now\b", r"^you see\b", r"^well\b", r"^because\b"]
firsts = []; firstp = []
for r in NARR:
    for i, s in enumerate(r["_merged"]):
        if i == 0: continue
        if any(re.match(p, s.strip(), re.I) for p in CORE):
            wt = r["audio"]["word_timings"]; a = r["_sp"][i][0]; st = wt[a]["start"]
            firsts.append(st); firstp.append(100 * st / r["video"]["duration_s"]); break
print(f"  first core turn s (n={len(firsts)}): median {np.median(firsts):.2f} CI [{boot(firsts)[0]:.2f}, {boot(firsts)[1]:.2f}]")
print(f"  first core turn %: median {np.median(firstp):.1f} CI [{boot(firstp)[0]:.1f}, {boot(firstp)[1]:.1f}]")
fin = []; finp = []; tails = []; sentlen = []
for r in NARR:
    wt = r["audio"]["word_timings"]; a, b = r["_sp"][-1]
    fin.append(wt[a]["start"]); finp.append(100 * wt[a]["start"] / r["video"]["duration_s"])
    tails.append(r["video"]["duration_s"] - wt[-1]["end"])
    sentlen += [len(re.findall(r"[A-Za-z0-9']+", r["_merged"][i])) for i in range(len(r["_merged"]))]
print(f"  final-sentence first-word start %: median {np.median(finp):.1f} CI [{boot(finp)[0]:.1f}, {boot(finp)[1]:.1f}]")
print(f"  tail s: median {np.median(tails):.2f} CI [{boot(tails)[0]:.2f}, {boot(tails)[1]:.2f}]")
print(f"  sentence words (n={len(sentlen)}): median {np.median(sentlen):.1f} CI [{boot(sentlen)[0]:.1f}, {boot(sentlen)[1]:.1f}] mean {np.mean(sentlen):.2f}")
w26 = [len(re.findall(r"[A-Za-z0-9']+", s)) for r in NARR if era(r) == "2026" for s in r["_merged"]]
print(f"  2026 sentence words (n={len(w26)}): median {np.median(w26):.1f} mean {np.mean(w26):.2f}")
# how many 2026 clips from 20-24 Dec
d26 = [r for r in Z if r["upload_date"].startswith("2026")]
from collections import Counter
print("\n2026 upload dates:", dict(sorted(Counter(r["upload_date"] for r in d26).items())))
print("2026 Dec 20-24:", sum(1 for r in d26 if "2026-12-20" <= r["upload_date"] <= "2026-12-24"), "of", len(d26))
# final sentence words for ours? not needed
