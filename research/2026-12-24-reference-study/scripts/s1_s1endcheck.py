import json, re, glob, sys
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(r"C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-24-reference-study")
Z = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(str(ROOT / "data" / "zack" / "*.json")))]
NARR = [r for r in Z if r["id"] != "fRB508Qj3eQ"]
def pctl(xs, q): return float(np.percentile(sorted(xs), q))
def med(xs): return float(np.median(xs))
def merge(r):
    out = []
    for s in r["language"]["sentences"]:
        if out and (re.search(r"\b(?:Mr|Mrs|Ms|Dr|Inc|Co|St|Jr|Sr)\.$", out[-1]) or s[:1].islower()): out[-1] += " " + s
        else: out.append(s)
    return out
def wc(s): return len(re.findall(r"[A-Za-z0-9']+", s))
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
def spans_align(r):
    wt = r["audio"]["word_timings"]; L = r["language"]; counts = L["sentence_word_counts"]
    # merge counts for merged sentences: sum counts of originals
    mc = []; cur = []; origin = []
    for s, c in zip(L["sentences"], counts):
        if cur and (re.search(r"\b(?:Mr|Mrs|Ms|Dr|Inc|Co|St|Jr|Sr)\.$", cur[-1]) or s[:1].islower()):
            cur.append(s); mc[-1] += c
        else:
            cur = [s]; mc.append(c)
    idx = 0; out = []
    for c in mc:
        got = 0; st = idx; first = None; end = None
        while idx < len(wt) and got < c:
            t = re.findall(r"[A-Za-z0-9']+", wt[idx]["word"])
            if wt[idx]["word"].strip(): got += max(1, len(t))
            if first is None: first = wt[idx]["start"]
            end = wt[idx]["end"]; idx += 1
        out.append((st, idx - 1, first, end))
    return out

diffs = []
for r in NARR:
    wt = r["audio"]["word_timings"]; sp = spans_punct(r); al = spans_align(r); m = merge(r)
    if len(sp) != len(m):
        print("punct mismatch", r["id"], len(sp), len(m)); continue
    d_end = wt[sp[0][1]]["end"]; a_end = al[0][3]
    if abs(d_end - a_end) > 0.02:
        diffs.append((r["id"], round(d_end, 2), round(a_end, 2), round(d_end / r["video"]["duration_s"] * 100, 2), round(a_end / r["video"]["duration_s"] * 100, 2), r["language"]["sentence_word_counts"][0], sum(1 for w in wt if w["start"] <= d_end)))
print("clips where first-sentence end differs (direct vs word-count align):")
for d in diffs: print("  ", d)
direct_end = [r["audio"]["word_timings"][spans_punct(r)[0][1]]["end"] for r in NARR]
direct_pct = [e / r["video"]["duration_s"] * 100 for e, r in zip(direct_end, NARR)]
align_end = [spans_align(r)[0][3] for r in NARR]
align_pct = [e / r["video"]["duration_s"] * 100 for e, r in zip(align_end, NARR)]
for nm, e, p in [("direct", direct_end, direct_pct), ("aligned", align_end, align_pct)]:
    print(f"{nm}: s med={med(e):.2f} p10={pctl(e,10):.2f} p90={pctl(e,90):.2f} | pct med={med(p):.2f} p10={pctl(p,10):.2f} p90={pctl(p,90):.2f}")
sp = sorted(zip(direct_pct, [r["id"] for r in NARR]))
print("direct sorted pct around median (index 22..33):", [(round(a, 2), b) for a, b in sp[22:33]])
sp2 = sorted(zip(align_pct, [r["id"] for r in NARR]))
print("aligned sorted pct around median (index 22..33):", [(round(a, 2), b) for a, b in sp2[22:33]])
