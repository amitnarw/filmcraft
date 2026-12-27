#!/usr/bin/env python3
"""S1: build the per-video appendix table (markdown) and lexical contrast counts."""
import json, re, sys, glob
from pathlib import Path
from collections import Counter
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
Z = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(str(ROOT / "data" / "zack" / "*.json")))]
Z.sort(key=lambda r: (r["upload_date"], r["id"]))
UNTRANSCRIBED = "fRB508Qj3eQ"  # ASR failed (5 hallucinated words); NOT silent (presenter on camera). Excluded from every speech/script stat.

def era(r):
    y = int(r["upload_date"][:4])
    return "2022" if y == 2022 else ("2026" if y == 2026 else "2023-25")

def classify_opener(text):
    t = text.strip(); tl = t.lower()
    if tl.startswith("have you ever"): return "have you ever"
    if tl.startswith("imagine"): return "imagine"
    if re.match(r"^(if|when)\b", tl): return "if/when"
    if re.match(r"^(you|your)\b", tl): return "you"
    if t.endswith("?"): return "question"
    return "statement"

def merge_sents(rec):
    sents = rec["language"]["sentences"]
    merged = []
    for s in sents:
        if merged and (re.search(r"\b(?:Mr|Mrs|Ms|Dr|Inc|Co|St|Jr|Sr)\.$", merged[-1]) or s[:1].islower()):
            merged[-1] = merged[-1] + " " + s
        else:
            merged.append(s)
    return merged

def timed(rec):
    words = rec["audio"]["word_timings"]; sents = merge_sents(rec)
    out, cur = [], 0
    for s in sents:
        target = len(s.replace(" ", "")); acc = 0; assigned = []
        while cur < len(words) and acc < target:
            assigned.append(words[cur]); acc += len(words[cur]["word"].strip()); cur += 1
        if not assigned: break
        out.append({"text": s, "start": assigned[0]["start"], "end": assigned[-1]["end"], "n": len(re.findall(r"[A-Za-z0-9']+", s))})
    return out

CORE = {"But": r"^but\b", "So": r"^so\b", "Then": r"^then\b", "Now": r"^now\b", "You see": r"^you see\b", "Well": r"^well\b", "Because": r"^because\b"}
NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?%?|\$[\d,.]+(?:\s?(?:billion|million|thousand))?")

rows = []
for r in Z:
    l = r["language"]; a = r["audio"]; v = r["video"]
    ts = timed(r)
    turns = []
    for i, s in enumerate(ts[1:], 1):
        for name, pat in CORE.items():
            if re.match(pat, s["text"].strip(), re.I):
                turns.append((name, s["start"])); break
    first = turns[0] if turns else None
    ndig = len(NUM_RE.findall(l["full_text"]))
    rows.append({
        "era": era(r), "id": r["id"], "title": (r["title"] or "").replace("|", "/"), "views": r["view_count"], "date": r["upload_date"],
        "dur": v["duration_s"], "words": l["n_words"], "sents": len(ts), "avg": round(float(np.mean([s["n"] for s in ts])), 1) if ts else None,
        "opener": classify_opener(l["first_sentence"]), "t1": round(ts[0]["end"], 2) if ts else None,
        "turns": len(turns), "first": f"{first[0]} {first[1]:.1f}s" if first else "—", "ndig": ndig, "lastw": ts[-1]["n"] if ts else None,
        "untranscribed": r["id"] == UNTRANSCRIBED,
    })

out = ["| Era | ID | Upload | Views (M) | Dur s | Words | Sents | Avg w/s | Opener | S1 ends s | Core turns | First core turn | Digit nums | Last sent w |",
       "|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---:|"]
for x in rows:
    if x["id"] == UNTRANSCRIBED:
        out.append(f"| {x['era']} | {x['id']} | {x['date'][:4]}-{x['date'][4:6]}-{x['date'][6:]} | {x['views']/1e6:.2f} | {x['dur']:.1f} | n/a | n/a | n/a | n/a — untranscribed (ASR failed) | n/a | n/a | n/a | n/a | n/a |")
    else:
        out.append(f"| {x['era']} | {x['id']} | {x['date'][:4]}-{x['date'][4:6]}-{x['date'][6:]} | {x['views']/1e6:.2f} | {x['dur']:.1f} | {x['words']} | {x['sents']} | {x['avg']} | {x['opener']} | {x['t1']} | {x['turns']} | {x['first']} | {x['ndig']} | {x['lastw']} |")
(ROOT / "tmp" / "s1_appendix_table.md").write_text("\n".join(out), encoding="utf-8")
print("wrote appendix table rows:", len(rows))

# lexical contrasts (round-1: published contraction regex; called|known as|translates to 12x/9 clips; +named 15x/11)
NARR = [r for r in Z if r["id"] != UNTRANSCRIBED]
PB = json.load(open(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill\script.json", encoding="utf-8"))
ours = " ".join(l["text"] for l in PB["lines"])
zack = " ".join(r["language"]["full_text"] for r in NARR)
zw = len(re.findall(r"[A-Za-z0-9']+", zack)); ow = len(re.findall(r"[A-Za-z0-9']+", ours))
groups = {
    "formal connectives (however/therefore/moreover/furthermore/additionally/consequently/nevertheless/thus/hence)": r"\b(however|therefore|moreover|furthermore|additionally|consequently|nevertheless|thus|hence)\b",
    "hedges (estimates?|approximately|roughly|reportedly|arguably|likely|probably|may|might)": r"\b(estimates?|approximately|roughly|reportedly|arguably|likely|probably|may|might)\b",
    "attribution (according to|experts|scientists|insiders|monitor|official)": r"\b(according to|experts?|scientists?|insiders?|monitor|officials?)\b",
    "called/known as/translates to": r"\b(called|known as|translates to)\b",
    "named (proper-name variant)": r"\bnamed\b",
    "if/when": r"\b(if|when)\b",
    "semicolons+colons": r"[;:]",
    "dollar/percent": r"[$%]",
    "gonna/kinda/sorta/wanna": r"\b(gonna|kinda|sorta|wanna)\b",
    "contractions (published regex, 79/1.36)": r"\b(?:i'm|i've|i'll|i'd|you're|you've|you'll|you'd|he's|she's|it's|that's|there's|what's|who's|where's|here's|let's|we're|we've|we'll|we'd|they're|they've|they'll|they'd|isn't|aren't|wasn't|weren't|don't|doesn't|didn't|won't|wouldn't|can't|couldn't|shouldn't|hasn't|haven't|hadn't|ain't|gonna|wanna|kinda|sorta)\b",
}
print("\n=== LEXICAL CONTRASTS (55 narrated Zack vs ours) ===")
print(f"words: zack={zw} ours={ow}")
for name, pat in groups.items():
    zc = len(re.findall(pat, zack, re.I)); oc = len(re.findall(pat, ours, re.I))
    zv = sum(1 for r in NARR if re.search(pat, r["language"]["full_text"], re.I))
    print(f"  {name}: zack {zc} ({100*zc/zw:.2f}/100w, {zv}/55 vids) | ours {oc} ({100*oc/ow:.2f}/100w)")

# ours per-line metrics table
print("\n=== OURS PER-LINE (for audit table) ===")
lens = {}
for i, l in enumerate(PB["lines"], 1):
    t = l["text"]; nw = len(re.findall(r"[A-Za-z0-9']+", t)); ns = len(re.split(r"(?<=[.!?])\s+", t.strip()))
    you = len(re.findall(r"\byou(?:r)?\b", t, re.I)); nums = len(re.findall(r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion)\b", t, re.I))
    print(f"  {l['id']}: {nw}w {ns}s you={you} numwords={nums} | {t}")

# title emoji rate check (title ends with emoji?) not needed
