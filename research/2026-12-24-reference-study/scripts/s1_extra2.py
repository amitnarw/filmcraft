#!/usr/bin/env python3
"""S1 extra 2: callbacks (opening->closing echo), comma/clause texture, per-era sentence counts."""
import json, re, sys, glob
from pathlib import Path
from collections import Counter
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
Z = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(str(ROOT / "data" / "zack" / "*.json")))]
Z.sort(key=lambda r: r["upload_date"])
UNTRANSCRIBED = "fRB508Qj3eQ"  # ASR failed; NOT silent
NARR = [r for r in Z if r["id"] != UNTRANSCRIBED]
OURS = json.load(open(ROOT / "data" / "ours" / "script_ours.json", encoding="utf-8"))
PB = json.load(open(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill\script.json", encoding="utf-8"))

def era(r):
    y = int(r["upload_date"][:4])
    return "2022" if y == 2022 else ("2026" if y == 2026 else "2023-25")
def med(xs):
    xs = list(xs); return float(np.median(xs)) if xs else None

STOP = set("the a an and or but so to of in on at for with from by as is was were are be been being it its this that these those he she they them his her their him you your we our i me my not no do does did have has had will would can could just then than there here what when where who which how why if into out up down over back about after before all any more most some very one two".split())
def cw(t):
    return [w.lower() for w in re.findall(r"[A-Za-z']+", t) if w.lower() not in STOP and len(w) > 2]

echo = []
for r in NARR:
    s = r["language"]["sentences"]
    a, b = set(cw(s[0])), set(cw(s[-1]))
    if a & b:
        echo.append((r["id"], sorted(a & b)))
print("videos where final sentence shares a content word with sentence 1:", len(echo), "/", len(NARR))
for e in echo:
    print("  ", e)

# exact repeated 3-gram across sentences
rep = []
for r in NARR:
    s = r["language"]["sentences"]
    grams = {}
    for i, x in enumerate(s):
        toks = re.findall(r"[a-z']+", x.lower())
        for j in range(len(toks) - 2):
            g = " ".join(toks[j:j + 3])
            grams.setdefault(g, set()).add(i)
    hits = {g: v for g, v in grams.items() if len(v) > 1}
    if hits:
        rep.append((r["id"], {g: sorted(v) for g, v in list(hits.items())[:4]}))
print("\nvideos with an exact 3-gram repeated across sentences:", len(rep))
for x in rep[:25]:
    print("  ", x)

# commas / conjunctions per sentence
def texture(sents, label):
    commas = [s.count(",") for s in sents]
    semis = sum(s.count(";") + s.count(":") for s in sents)
    words = [len(re.findall(r"[A-Za-z0-9']+", s)) for s in sents]
    clausal = [len(re.findall(r"\b(and|but|so|because|which|that|while|when|until|if|then|meaning)\b", s, re.I)) for s in sents]
    print(f"  {label:10s} n={len(sents)} commas/sent med={med(commas)} mean={np.mean(commas):.2f} 0-comma share={100*np.mean([c==0 for c in commas]):.0f}% >=2 commas={sum(1 for c in commas if c>=2)} | semicolons+colons={semis} | clauses/sent(connectives) med={med(clausal)} mean={np.mean(clausal):.2f} | words med={med(words)}")
    return {"comma_med": med(commas), "comma_mean": round(float(np.mean(commas)), 2), "zero_comma_pct": round(100 * float(np.mean([c == 0 for c in commas])), 1), "semi_colon": int(semis), "conn_med": med(clausal), "conn_mean": round(float(np.mean(clausal)), 2)}

zs = [s for r in NARR for s in r["language"]["sentences"]]
print("\n=== TEXTURE (punctuation is ASR-generated; indicative only) ===")
texture(zs, "zack 55")
texture(OURS["language"]["sentences"], "ours")
for e in ["2022", "2023-25", "2026"]:
    texture([s for r in NARR if era(r) == e for s in r["language"]["sentences"]], "zack " + e)

# words per line ours vs zack sentence
print("\n=== OURS LINES ===")
for l in PB["lines"]:
    nw = len(re.findall(r"[A-Za-z0-9']+", l["text"]))
    ns = len(re.split(r"(?<=[.!?])\s+", l["text"].strip()))
    print(f"  {l['id']}: {nw:2d}w {ns} sent | {l['text']}")

# 'now' in ours
t = " ".join(l["text"] for l in PB["lines"])
print("\n'now' matches in ours:", [t[max(0, m.start() - 25):m.end() + 25] for m in re.finditer(r"\bnow\b", t, re.I)])
print("'time' matches in ours:", [t[max(0, m.start() - 25):m.end() + 25] for m in re.finditer(r"\btime\b", t, re.I)])

# sentences per video distribution
ns = [len(r["language"]["sentences"]) for r in NARR]
print("\nsentences per video raw ASR: median", med(ns), "mean", round(float(np.mean(ns)), 2), "dist", dict(sorted(Counter(ns).items())))
