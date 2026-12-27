import json, re, sys, glob, math
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(r"C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-24-reference-study")
Z = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(str(ROOT / "data" / "zack" / "*.json")))]
S = "fRB508Qj3eQ"
NARR = [r for r in Z if r["id"] != S]

def merge(r):
    out = []
    for s in r["language"]["sentences"]:
        if out and (re.search(r"\b(?:Mr|Mrs|Ms|Dr|Inc|Co|St|Jr|Sr)\.$", out[-1]) or s[:1].islower()):
            out[-1] += " " + s
        else:
            out.append(s)
    return out

# Direct word-timing sentence boundaries: walk words, count word tokens per sentence via merged word counts? Instead use punctuation of each word token.
def sentence_word_spans(r):
    """Return list of (first_word_idx, last_word_idx) for each merged sentence using punctuation on word tokens.
    Word tokens carry trailing punctuation in faster-whisper word output."""
    wt = r["audio"]["word_timings"]
    merged = merge(r)
    # fallback: use sentence count and split word stream at tokens ending . ! ? (skipping abbreviations / decimals), merge to match count
    bounds = []
    for i, w in enumerate(wt):
        tok = w["word"].strip()
        if re.search(r"[.!?][\"')\]]?$", tok):
            low = tok.lower().rstrip("\"'").rstrip(".!?")
            if low in ("mr", "mrs", "ms", "dr", "inc", "co", "st", "jr", "sr", "no", "vs", "etc", "d.c", "u.s"):
                continue
            bounds.append(i)
    # merge if previous sentence ends abbreviation -> handled; if next token lowercase and boundary not sentence? handled by checking next word starts uppercase or quote
    spans = []
    start = 0
    for b in bounds:
        if b + 1 < len(wt):
            nxt = wt[b + 1]["word"].strip().lstrip("\"'(")
            if nxt[:1].islower():
                continue  # likely continuation, not a boundary
        spans.append((start, b))
        start = b + 1
    if start < len(wt):
        spans.append((start, len(wt) - 1))
    return merged, spans

for vid in ["5Ep5tfzJpIg", "2n5x7gSqNYE", "a7_aQ8KqbVQ", "77gFoiRxHto", "tZMSO9Im3f0", "5jx8XwEGAGU"]:
    r = next(x for x in Z if x["id"] == vid)
    wt = r["audio"]["word_timings"]
    print("==", vid, "n_words", len(wt), "raw_sents", r["language"]["n_sentences"], "merged", len(merge(r)))
    print("  first 20 words:", [(w["word"], w["start"], w["end"]) for w in wt[:20]])
    m, sp = sentence_word_spans(r)
    print("  spans:", len(sp), "merged", len(m), "first few:", [(wt[a]["word"], round(wt[a]["start"],2), wt[b]["word"], round(wt[b]["end"],2)) for a,b in sp[:5]])
