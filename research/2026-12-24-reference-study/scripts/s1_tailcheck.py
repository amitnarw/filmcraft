import json, re, glob, sys, math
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

print("=== TAIL = video.duration_s - word_timings[-1].end (raw, unambiguous) ===")
tails = [r["video"]["duration_s"] - r["audio"]["word_timings"][-1]["end"] for r in NARR]
print(f"n={len(tails)} med={med(tails):.3f} p10={pctl(tails,10):.3f} p90={pctl(tails,90):.3f} max={max(tails):.3f}")
print("sorted tails:", [round(x, 2) for x in sorted(tails)][-12:])
# auditor-style aligned last end: assign counts to raw sentences, leftover tokens ignored
def aligned_last_end(r):
    wt = r["audio"]["word_timings"]; L = r["language"]; counts = L.get("sentence_word_counts") or [wc(s) for s in L["sentences"]]
    idx = 0; end = None
    for c in counts:
        got = 0
        while idx < len(wt) and got < c:
            t = re.findall(r"[A-Za-z0-9']+", wt[idx]["word"])
            if wt[idx]["word"].strip(): got += max(1, len(t))
            end = wt[idx]["end"]; idx += 1
    return end
tails_b = [r["video"]["duration_s"] - aligned_last_end(r) for r in NARR]
print(f"auditor-style aligned tail: med={med(tails_b):.3f} p10={pctl(tails_b,10):.3f} p90={pctl(tails_b,90):.3f} max={max(tails_b):.3f}")
print("clips where aligned_last_end != last word end:")
for r in NARR:
    a = r["audio"]["word_timings"][-1]["end"]; b = aligned_last_end(r)
    if abs(a - b) > 0.01:
        print(f"  {r['id']:13s} last_word_end={a:.2f} aligned_end={b:.2f} diff={a-b:.2f} sum_counts={sum(r['language']['sentence_word_counts'])} n_word_timings={len(r['audio']['word_timings'])} n_words_field={r['language']['n_words']}")

print("\n=== sum(sentence_word_counts) vs len(word_timings) mismatches ===")
for r in NARR:
    s = sum(r["language"]["sentence_word_counts"]); n = len(r["audio"]["word_timings"])
    if s != n:
        print(f"  {r['id']:13s} sum_counts={s} word_timings={n} n_words={r['language']['n_words']}")

print("\n=== FINAL SENTENCE FIRST-WORD START: compare direct punctuation spans vs word-count alignment ===")
def word_spans(r):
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
    spans, start = [], 0
    for b in bounds:
        spans.append((start, b)); start = b + 1
    if start < len(wt): spans.append((start, len(wt) - 1))
    return spans
def aligned_spans(r):
    wt = r["audio"]["word_timings"]; L = r["language"]; counts = L.get("sentence_word_counts") or [wc(s) for s in L["sentences"]]
    idx = 0; out = []
    for c in counts:
        got = 0; st = idx; first = None
        while idx < len(wt) and got < c:
            t = re.findall(r"[A-Za-z0-9']+", wt[idx]["word"])
            if wt[idx]["word"].strip(): got += max(1, len(t))
            if first is None: first = wt[idx]["start"]
            idx += 1
        out.append((st, idx - 1, first))
    return out
diff = 0
starts_direct = []; starts_align = []
for r in NARR:
    wt = r["audio"]["word_timings"]; m = merge(r); sp = word_spans(r)
    if len(sp) != len(m):
        print("span mismatch", r["id"], len(sp), len(m)); continue
    a, b = sp[-1]
    direct = wt[a]["start"]
    al = aligned_spans(r)
    align_start = al[-2][1] + 1 if len(al) >= 2 else 0
    align_start = min(align_start, len(wt) - 1)
    ast = wt[align_start]["start"]
    starts_direct.append(direct); starts_align.append(ast)
    if abs(direct - ast) > 0.05:
        diff += 1
        print(f"  {r['id']:13s} direct_final_start={direct:.2f} aligned_final_start={ast:.2f} diff={ast-direct:+.2f} | final='{m[-1][:60]}'")
print(f"clips differing >0.05s: {diff}")
for name, xs in [("direct", starts_direct), ("aligned", starts_align)]:
    p = [x / r["video"]["duration_s"] * 100 for x, r in zip(xs, NARR)]
    print(f"  {name:8s}: med={med(xs):.2f}s p10={pctl(xs,10):.2f} p90={pctl(xs,90):.2f} | pct med={med(p):.1f}% p10={pctl(p,10):.1f}% p90={pctl(p,90):.1f}%")
