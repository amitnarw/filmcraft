#!/usr/bin/env python3
"""S1 extra: quantitative vs date/label numbers, number words, era splits, views."""
import json, re, sys, glob
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
Z = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(str(ROOT / "data" / "zack" / "*.json")))]
Z.sort(key=lambda r: r["upload_date"])
UNTRANSCRIBED = "fRB508Qj3eQ"  # ASR failed; NOT silent
NARR = [r for r in Z if r["id"] != UNTRANSCRIBED]

def era(r):
    y = int(r["upload_date"][:4])
    return "2022" if y == 2022 else ("2026" if y == 2026 else "2023-25")
def med(xs):
    xs = list(xs)
    return float(np.median(xs)) if xs else None

NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?%?|\$[\d,.]+(?:\s?(?:billion|million|thousand))?")
YEARLIKE = re.compile(r"^(?:19|20)\d\d[,.]?$|^\d0s[,.]?$|^3$|^24[,]?$|^7[,]?$|^1$|^10[,]?$")
NUMWORD = re.compile(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|half|dozen)\b", re.I)

q_rows = []
word_num_ex = []
for r in NARR:
    l = r["language"]
    sents = l["sentences"]
    text = l["full_text"]
    toks = NUM_RE.findall(text)
    years = [t for t in toks if YEARLIKE.match(t)]
    qty = [t for t in toks if not YEARLIKE.match(t)]
    nw = [m.group(0) for m in NUMWORD.finditer(text)]
    # sentences with a numeric expression in words or digits
    s_num = 0
    for s in sents:
        if NUM_RE.search(s) or re.search(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|hundred|thousand|million|billion|half)\b", s, re.I):
            s_num += 1
    q_rows.append({"id": r["id"], "era": era(r), "tok": len(toks), "qty": len(qty), "years": len(years), "words": len(nw), "s_num": s_num,
                   "qty_tokens": qty, "nw": nw})

print("=== DIGIT-QUANTITY vs DATE/LABEL TOKENS ===")
print("narrated:", len(q_rows))
print("videos with >=1 digit-quantity:", sum(1 for x in q_rows if x["qty"] > 0))
print("videos with digit-qty only in sentence(s) ... total digit-quantity tokens:", sum(x["qty"] for x in q_rows), " year/label tokens:", sum(x["years"] for x in q_rows))
for e in ["2022", "2023-25", "2026"]:
    xs = [x for x in q_rows if x["era"] == e]
    print(f"  {e:8s} n={len(xs)} vids_with_qty={sum(1 for x in xs if x['qty'])} qty_tokens={sum(x['qty'] for x in xs)} med_qty={med([x['qty'] for x in xs])} vids_with_numword={sum(1 for x in xs if x['words'])}")
print("videos with >=1 number word (any):", sum(1 for x in q_rows if x["words"] > 0))
print("videos with number word OR digit quantity:", sum(1 for x in q_rows if x["words"] > 0 or x["qty"] > 0), "/", len(q_rows))
print("videos with no digit quantity and no number word:", [x["id"] for x in q_rows if x["words"] == 0 and x["qty"] == 0])
print("\nper-video quantity detail (digit-qty count, number-word list):")
for x in q_rows:
    if x["qty"] or x["words"]:
        print(f"  {x['id']:13s} {x['era']:7s} qty={x['qty']} {x['qty_tokens']} | nwords={x['nw']}")

# per-sentence number use: count sentences with numeric expression (digit or number word >= two)
print("\n=== NUMBER PER SENTENCE (digit only) ===")
mult = []
for r in NARR:
    for s in r["language"]["sentences"]:
        n = len(NUM_RE.findall(s))
        if n >= 1:
            mult.append(n)
print("sentences with >=1 digit number:", len(mult), "dist of tokens/sentence:", dict(sorted(Counter(mult).items())))

NUMWORD2 = re.compile(r"\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|half|dozen)\b", re.I)
n2 = [(r["id"], len(NUM_RE.findall(r["language"]["full_text"])), len(NUMWORD2.findall(r["language"]["full_text"]))) for r in NARR]
both = [i for i, d, w in n2 if d or w]
onlyw = [i for i, d, w in n2 if not d and w]
print("\n=== NUMBER EXPRESSION COVERAGE (digit token OR number word excluding 'one') ===")
print("videos with any:", len(both), "/", len(n2), "of which number-word-only:", onlyw)
print("total digit tokens:", sum(d for _, d, _ in n2), "total number words excl one:", sum(w for _, _, w in n2))
print("videos with NEITHER:", [i for i in [r["id"] for r in NARR] if i not in both])

print("\n=== VIEWS ===")
allv = sorted(r["view_count"] for r in NARR)
print("median", med(allv), "p10", np.percentile(allv, 10), "p90", np.percentile(allv, 90), "min", min(allv), "max", max(allv))
for e in ["2022", "2023-25", "2026"]:
    vs = [r["view_count"] for r in NARR if era(r) == e]
    print(f"  {e:8s} n={len(vs)} med={med(vs)/1e6:.2f}M p10={np.percentile(vs,10)/1e6:.2f}M p90={np.percentile(vs,90)/1e6:.2f}M")

# speech start offsets
print("\n=== SPEECH START (first word start, s) ===")
st = [(r["id"], r["audio"]["word_timings"][0]["start"]) for r in NARR]
print("nonzero start:", [(i, s) for i, s in st if s > 0.01])

# tail after last word
print("\n=== TAIL AFTER LAST WORD (s), top 8 ===")
tl = sorted([(round(r["video"]["duration_s"] - r["audio"]["word_timings"][-1]["end"], 2), r["id"]) for r in NARR], reverse=True)
print(tl[:8])

# duration by era
print("\n=== DURATION & WORDS by era ===")
for e in ["2022", "2023-25", "2026"]:
    xs = [r for r in NARR if era(r) == e]
    print(f"  {e:8s} n={len(xs)} dur med={med([r['video']['duration_s'] for r in xs]):.1f} words med={med([r['language']['n_words'] for r in xs]):.0f} wps med={med([r['audio']['words_per_s'] for r in xs]):.2f}")

# sentence-1 word counts
s1w = [len(re.findall(r"[A-Za-z0-9']+", r["language"]["first_sentence"])) for r in NARR]
print("\n=== FIRST SENTENCE WORDS ===")
print("median", med(s1w), "mean", round(float(np.mean(s1w)), 1), "p10", np.percentile(s1w, 10), "p90", np.percentile(s1w, 90), "max", max(s1w))
print("first sentence <=10 words:", sum(1 for w in s1w if w <= 10), "/", len(s1w))

# per-era first-turn word frequency
print("\n=== ERA NUMBERS/QUANT ===")
print(Counter(era(r) for r in NARR))
