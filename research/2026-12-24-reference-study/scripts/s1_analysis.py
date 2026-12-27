#!/usr/bin/env python3
"""S1: Zack D. Films script/language analysis for the Filmcraft reference study.

Reads data/zack/*.json + data/aggregate.json + data/ours/*.json, writes tmp/s1_results.json
and prints tables used in 01-zack-script-language.md. Does not modify data files.
"""
import json, re, sys, glob, math
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
from scipy.stats import spearmanr, mannwhitneyu

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tmp" / "s1_results.json"

def load(platform):
    return [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(str(ROOT / "data" / platform / "*.json")))]

Z = load("zack")
Z.sort(key=lambda r: r["upload_date"])
OURS_SCRIPT = json.load(open(ROOT / "data" / "ours" / "script_ours.json", encoding="utf-8"))
OURS_VOICE = json.load(open(ROOT / "data" / "ours" / "voice_ours.json", encoding="utf-8"))
PB_SCRIPT = json.load(open(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill\script.json", encoding="utf-8"))
AGG = json.load(open(ROOT / "data" / "aggregate.json", encoding="utf-8"))

def med(xs):
    xs = [x for x in xs if x is not None]
    return float(np.median(xs)) if xs else None
def pct(xs, q):
    xs = [x for x in xs if x is not None]
    return float(np.percentile(xs, q)) if xs else None
def r(x, n=2):
    return None if x is None else round(float(x), n)

def era(r):
    y = int(r["upload_date"][:4])
    if y == 2022:
        return "2022"
    if y == 2026:
        return "2026"
    return "2023-25"

UNTRANSCRIBED = "fRB508Qj3eQ"  # ASR failed (5 hallucinated words); NOT silent (presenter on camera). Excluded from every speech/script stat; opener unknown.
LOWVIEW_ASR_ODD = "rQ64SjmogKg"  # low views, keep

# ------------------------------------------------------------------ sentence timing
ABBR = {"mr.", "mrs.", "ms.", "dr.", "st.", "inc.", "co.", "vs.", "u.s.", "d.c.", "jr.", "sr.", "no.", "approx.", "etc."}

def split_sentences_timed(rec):
    """Align language.sentences with word_timings; return list of dicts {i,text,start,end,n_words}.
    Merges ASR sentence splits caused by abbreviations (e.g. 'This is Mr.' + 'Blobby...', 'RMS Inc.' + 'raised...').
    """
    words = rec["audio"]["word_timings"]
    sents = rec["language"]["sentences"]
    if not words or not sents:
        return []
    # merge abbreviation-induced splits
    merged = []
    for s in sents:
        if merged and (re.search(r"\b(?:Mr|Mrs|Ms|Dr|Inc|Co|St|Jr|Sr)\.$", merged[-1]) or s[:1].islower()):
            merged[-1] = merged[-1] + " " + s
        else:
            merged.append(s)
    sents = merged
    # cumulative char stream over words
    out, cursor = [], 0
    for i, s in enumerate(sents):
        target = len(s.replace(" ", ""))
        acc = 0
        assigned = []
        while cursor < len(words) and acc < target:
            assigned.append(words[cursor])
            acc += len(words[cursor]["word"].strip())
            cursor += 1
        # guard: if acc overshoots a lot or last word lacks punctuation, try snapping back/forward
        if not assigned:
            break
        out.append({
            "i": i, "text": s,
            "start": round(assigned[0]["start"], 3),
            "end": round(assigned[-1]["end"], 3),
            "n_words": len(re.findall(r"[A-Za-z0-9']+", s)),
            "n_asr_words": len(assigned),
        })
    return out

# ------------------------------------------------------------------ openers
def classify_opener(text):
    t = text.strip()
    tl = t.lower()
    if tl.startswith("have you ever"):
        return "have_you_ever"
    if tl.startswith("imagine"):
        return "imagine"
    if re.match(r"^(if|when)\b", tl):
        return "if_when"
    if re.match(r"^(you|your)\b", tl):
        return "you"
    if t.endswith("?"):
        return "question"
    return "statement"

def opener_sub(text):
    tl = text.strip().lower()
    if re.match(r"^(cut|draw|take|put|grab|open|look)\b", tl):
        return "imperative instruction"
    if re.match(r"^(this is|this thing|there is|there's|here's)\b", tl):
        return "demonstrative/existential (This is / There is)"
    if re.match(r"^(in|back in|around|over|for|at)\b", tl):
        return "time/place frame (In 1950 / In the UK)"
    if re.match(r"^(the|an|a|sailors)\b", tl):
        return "third-person agent/object event"
    if re.match(r"^(he|she|they|it)\b", tl):
        return "third-person pronoun event"
    if re.match(r"^(as|while)\b", tl):
        return "adverbial clause (As/While)"
    return "other statement/claim"

# ------------------------------------------------------------------ discourse turns
TURN_PATTERNS = [
    ("But", r"^but\b"), ("So", r"^so\b"), ("Then", r"^then\b"), ("Now", r"^now\b"),
    ("You see", r"^you see\b"), ("Well", r"^well\b"), ("Because", r"^because\b"),
    ("And", r"^and\b"), ("Instead", r"^instead\b"), ("Next", r"^next\b"),
    ("Eventually", r"^eventually\b"), ("Until", r"^until\b"), ("Today", r"^today\b"),
    ("Meaning", r"^meaning\b"), ("Which", r"^(which|which means)\b"), ("Over time", r"^over time\b"),
    ("Still", r"^still\b"), ("Though", r"^though\b"), ("At the same time", r"^at the same time\b"),
    ("Fast forward", r"^fast forward\b"), ("Here", r"^here\b"), ("Wait", r"^wait\b"),
    ("Slowly", r"^slowly\b"), ("By the time", r"^by the time\b"), ("Now", r"^now\b"),
]
CORE_TURNS = ["But", "So", "Then", "Now", "You see", "Well", "Because"]

NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?%?|\$[\d,.]+(?:\s?(?:billion|million|thousand))?")
APPROX = re.compile(r"\b(about|around|roughly|over|more than|up to|almost|nearly|at least|some)\b", re.I)
DEF_RE = re.compile(r"\b(called|known as|is called|are called|named|which translates to)\b", re.I)
CONTRACT = re.compile(r"\b\w+(?:n't|'re|'ll|'ve|'d|'m)\b|\b(?:it|that|there|he|she|what|who|where|here)'s\b|\bgonna\b|\bwanna\b|\bkinda\b|\bsorta\b", re.I)
QUANT = re.compile(r"\b(thousands|hundreds|millions|billions|tons|hundred|thousand|million|billion)\b", re.I)

res = {"n": len(Z), "eras": dict(Counter(era(r) for r in Z))}

# per-video records
rows = []
for rec in Z:
    l, a, v = rec["language"], rec["audio"], rec["video"]
    ts = split_sentences_timed(rec)
    text = l["full_text"]
    row = {
        "id": rec["id"], "title": rec["title"], "upload": rec["upload_date"], "era": era(rec),
        "views": rec["view_count"], "dur": v["duration_s"], "words": l["n_words"], "n_sent": l["n_sentences"],
        "grade": l["flesch_kincaid_grade"], "ease": l["flesch_reading_ease"], "avg_sent": l["avg_sentence_words"],
        "max_sent": l["max_sentence_words"], "wps": a["words_per_s"], "f0": a["f0_median_hz"],
        "first_sentence": l["first_sentence"],
        "opener": "untranscribed" if rec["id"] == UNTRANSCRIBED else classify_opener(l["first_sentence"]),
        "opener_sub": None, "t_end1": None, "t_start1": None, "sent_timed": ts,
        "sentence_word_counts": l["sentence_word_counts"], "counts": l["counts"],
        "ttr": l["lexical_diversity_ttr"],
    }
    row["n_sent_smart"] = len(ts)
    if row["opener"] == "statement":
        row["opener_sub"] = opener_sub(l["first_sentence"])
    if ts:
        row["t_start1"] = ts[0]["start"]
        row["t_end1"] = ts[0]["end"]
    # check alignment (after abbreviation merge)
    row["align_ok"] = (len(ts) == l["n_sentences"])
    row["align_smart_ok"] = (len(ts) >= l["n_sentences"] - 2)
    rows.append(row)

print("=== ALIGNMENT CHECK ===")
bad = [(x["id"], x["n_sent"], len(x["sent_timed"]), x["first_sentence"][:80]) for x in rows if len(x["sent_timed"]) != x["n_sent"]]
print("sentence count changed by abbreviation merge / mismatch:", bad)

NARR = [x for x in rows if x["id"] != UNTRANSCRIBED]
print("\n=== ERA SUMMARY ===")
for e in ["2022", "2023-25", "2026", "all"]:
    xs = (NARR if e == "all" else [x for x in NARR if x["era"] == e])
    print(f"{e:8s} n={len(xs):2d} med_dur={med([x['dur'] for x in xs]):.1f} med_words={med([x['words'] for x in xs]):.0f} "
          f"med_wps={med([x['wps'] for x in xs]):.2f} med_sent_len={med([x['avg_sent'] for x in xs]):.1f} "
          f"med_grade={med([x['grade'] for x in xs]):.1f} med_views={med([x['views'] for x in xs])/1e6:.1f}M")
print("  (narrated 55 only; fRB508Qj3eQ untranscribed/ASR-failed, excluded; +1 unknown)")

# ------------------------------------------------------------------ openers
print("\n=== OPENERS (n=55 narrated; 1 untranscribed/unknown) ===")
def opener_table(xs, label):
    groups = defaultdict(list)
    for x in xs:
        groups[x["opener"]].append(x)
    print(label, "n=", len(xs))
    for k, g in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        v = [x["views"] for x in g]
        print(f"  {k:14s} n={len(g):2d} ({100*len(g)/len(xs):4.1f}%) med_views={med(v)/1e6:6.2f}M mean={np.mean(v)/1e6:6.1f}M  ids={','.join(x['id'] for x in g)}")
    return {k: {"n": len(g), "pct": round(100*len(g)/len(xs), 1), "median_views": med([x["views"] for x in g]),
                "mean_views": round(float(np.mean([x["views"] for x in g])), 1), "ids": [x["id"] for x in g]}
            for k, g in groups.items()}
res["openers_all"] = opener_table(NARR, "narrated 55 (+1 untranscribed, opener unknown)")
res["openers_2026"] = opener_table([x for x in NARR if x["era"] == "2026"], "2026 narrated only")
res["openers_2022"] = opener_table([x for x in NARR if x["era"] == "2022"], "2022 narrated only")
# statement sub-classes
print("\n=== statement/action sub-classes (narrated 55) ===")
groups = defaultdict(list)
for x in rows:
    if x["opener"] == "statement":
        groups[x["opener_sub"]].append(x)
for k, g in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    print(f"  {k:42s} n={len(g):2d} med_views={med([x['views'] for x in g])/1e6:6.2f}M ids={','.join(x['id'] for x in g)}")
res["opener_sub"] = {k: {"n": len(g), "median_views": med([x["views"] for x in g]), "ids": [x["id"] for x in g]} for k, g in groups.items()}

# views by class, excluding 2022 (era confound)
print("\n=== opener class vs views, 2023-2026 narrated only (n=40) ===")
xs = [x for x in NARR if x["era"] != "2022"]
opener_table(xs, "2023-26 narrated")
# spearman you-your count vs views, and sentence-in-1 time vs views
for key, fn in [("t_end1", lambda x: x["t_end1"]), ("avg_sent", lambda x: x["avg_sent"]), ("grade", lambda x: x["grade"]),
                ("t_end1_pct", lambda x: (x["t_end1"] / x["dur"] * 100) if x["t_end1"] else None)]:
    pairs = [(x["views"], fn(x)) for x in rows if fn(x) is not None]
    rho, p = spearmanr([a for a, b in pairs], [b for a, b in pairs])
    print(f"  spearman views vs {key}: rho={rho:+.3f} p={p:.3f} n={len(pairs)}")

# ------------------------------------------------------------------ time to end of sentence 1
print("\n=== TIME TO END OF SENTENCE 1 (narrated, n=55) ===")
for label, xs in [("all", NARR), ("2022", [x for x in NARR if x["era"] == "2022"]), ("2023-25", [x for x in NARR if x["era"] == "2023-25"]), ("2026", [x for x in NARR if x["era"] == "2026"])]:
    t = [x["t_end1"] for x in xs if x["t_end1"]]
    p = [x["t_end1"] / x["dur"] * 100 for x in xs if x["t_end1"]]
    s = [x["t_start1"] for x in xs if x["t_start1"] is not None]
    print(f"  {label:8s} n={len(t):2d} end_s1 med={med(t):.2f} p10={pct(t,10):.2f} p90={pct(t,90):.2f} | %dur med={med(p):.1f} p10={pct(p,10):.1f} p90={pct(p,90):.1f} | speech start med={med(s):.2f} max={max(s):.2f}")
res["t_end1"] = {}
for label, xs in [("all", NARR), ("2022", [x for x in NARR if x["era"] == "2022"]), ("2023-25", [x for x in NARR if x["era"] == "2023-25"]), ("2026", [x for x in NARR if x["era"] == "2026"])]:
    t = [x["t_end1"] for x in xs if x["t_end1"]]
    p = [x["t_end1"] / x["dur"] * 100 for x in xs if x["t_end1"]]
    res["t_end1"][label] = {"n": len(t), "med_s": r(med(t)), "p10_s": r(pct(t,10)), "p90_s": r(pct(t,90)), "med_pct": r(med(p), 1), "p10_pct": r(pct(p,10), 1), "p90_pct": r(pct(p,90), 1)}
print("\n  by opener class:")
for k in ["statement", "if_when", "you", "have_you_ever", "when", "question", "imagine"]:
    xs = [x for x in NARR if x["opener"] == k and x["t_end1"]]
    if xs:
        print(f"    {k:14s} n={len(xs):2d} med={med([x['t_end1'] for x in xs]):.2f}s ({med([x['t_end1']/x['dur']*100 for x in xs]):.1f}% dur)")

print("\n  per-video t_end1 (sorted):")
for x in sorted(NARR, key=lambda x: x["t_end1"] or 0):
    print(f"    {x['id']:13s} {x['era']:7s} {x['opener']:13s} s1_end={x['t_end1']:5.2f}s ({x['t_end1']/x['dur']*100:4.1f}%) n1w={x['sent_timed'][0]['n_words']:2d} '{x['first_sentence'][:60]}'")

# ------------------------------------------------------------------ turns
print("\n=== DISCOURSE TURNS (sentence-initial, n=55 narrated) ===")
turn_stats = []
for x in NARR:
    ts = x["sent_timed"]
    d = x["dur"]
    hits = []
    for s in ts[1:]:
        for name, pat in TURN_PATTERNS:
            if re.match(pat, s["text"].strip(), re.I):
                hits.append({"turn": name, "sent": s["i"], "t": s["start"], "pct": round(100 * s["start"] / d, 1), "text": s["text"][:70]})
                break
    x["turns"] = hits
    core = [h for h in hits if h["turn"] in CORE_TURNS]
    x["core_turns"] = core
    turn_stats.append(x)

for name, pat in TURN_PATTERNS:
    xs = [x for x in NARR if any(h["turn"] == name and h["sent"] > 0 for h in x["turns"])]
    # count occurrences excluding sentence 0
    cnt = sum(sum(1 for h in x["turns"] if h["turn"] == name) for x in NARR)
    firsts = [min(h["t"] for h in x["turns"] if h["turn"] == name) for x in xs]
    firstpct = [min(h["pct"] for h in x["turns"] if h["turn"] == name) for x in xs]
    if cnt:
        print(f"  {name:14s} videos={len(xs):2d}/55 ({100*len(xs)/55:4.1f}%) occurrences={cnt:3d} first_t med={med(firsts) if firsts else 0:5.2f}s ({med(firstpct) if firstpct else 0:4.1f}% dur) p10={pct(firsts,10) if firsts else 0:4.2f} p90={pct(firsts,90) if firsts else 0:5.2f}")
    res.setdefault("turns", {})[name] = {"videos": len(xs), "pct_videos": round(100 * len(xs) / 55, 1), "occurrences": cnt,
                                          "first_t_med_s": r(med(firsts)) if firsts else None, "first_t_med_pct": r(med(firstpct), 1) if firstpct else None,
                                          "first_t_p10_s": r(pct(firsts, 10)) if firsts else None, "first_t_p90_s": r(pct(firsts, 90)) if firsts else None,
                                          "ids": [x["id"] for x in xs]}

# core turns pooled
all_core = []
first_core = []
n_core_videos = []
for x in NARR:
    ct = [h for h in x["turns"] if h["turn"] in CORE_TURNS]
    all_core += [(h["t"], h["pct"], h["turn"], x["id"]) for h in ct]
    n_core_videos.append(len(ct))
    if ct:
        first_core.append((min(h["t"] for h in ct), min(h["pct"] for h in ct), x["id"]))
print(f"\n  CORE turn words ({'/'.join(CORE_TURNS)}): occurrences={len(all_core)} across {len([n for n in n_core_videos if n])}/55 videos")
print(f"  per-video core-turn count: median={med(n_core_videos)} mean={np.mean(n_core_videos):.2f} dist={dict(sorted(Counter(n_core_videos).items()))}")
print(f"  FIRST core turn: n={len(first_core)} med={med([a for a,b,i in first_core]):.2f}s ({med([b for a,b,i in first_core]):.1f}% dur) p10={pct([a for a,b,i in first_core],10):.2f}s p90={pct([a for a,b,i in first_core],90):.2f}s")
# all core turn timing distribution
tps = sorted(h[1] for h in all_core)
print(f"  ALL core turn timings as %dur: n={len(tps)} p10={np.percentile(tps,10):.1f} p25={np.percentile(tps,25):.1f} med={np.median(tps):.1f} p75={np.percentile(tps,75):.1f} p90={np.percentile(tps,90):.1f}")
print("  core turn %dur by 10%-bin:", dict(Counter(int(p // 10) * 10 for p in tps)))
res["core_turns"] = {
    "occurrences": len(all_core), "videos_with_any": int(sum(1 for n in n_core_videos if n)),
    "per_video_median": med(n_core_videos), "per_video_mean": round(float(np.mean(n_core_videos)), 2),
    "count_dist": dict(sorted(Counter(n_core_videos).items())),
    "first_med_s": r(med([a for a, b, i in first_core])), "first_med_pct": r(med([b for a, b, i in first_core]), 1),
    "first_p10_s": r(pct([a for a, b, i in first_core], 10)), "first_p90_s": r(pct([a for a, b, i in first_core], 90)),
    "all_pct_p10": r(pct(tps, 10), 1), "all_pct_p25": r(pct(tps, 25), 1), "all_pct_med": r(med(tps), 1), "all_pct_p75": r(pct(tps, 75), 1), "all_pct_p90": r(pct(tps, 90), 1),
    "pct_bins": dict(Counter(int(p // 10) * 10 for p in tps)),
}
print("\n  sentences after the first core turn (n of remaining sentences):")
rest = []
for x in NARR:
    ct = [h for h in x["turns"] if h["turn"] in CORE_TURNS]
    if ct:
        rest.append(x["n_sent"] - 1 - min(h["sent"] for h in ct))
print("   median remaining sentences after first core turn:", med(rest), "mean", round(float(np.mean(rest)), 2), "dist", dict(sorted(Counter(rest).items())))
res["after_first_turn_sents"] = {"median": med(rest), "mean": round(float(np.mean(rest)), 2), "dist": dict(sorted(Counter(rest).items()))}
print("\n  first core turn per video:")
for x in NARR:
    ct = [h for h in x["turns"] if h["turn"] in CORE_TURNS]
    if ct:
        h = min(ct, key=lambda h: h["t"])
        print(f"    {x['id']:13s} {x['era']:7s} {h['turn']:8s} {h['t']:5.2f}s ({h['pct']:4.1f}%) s{h['sent']}/{x['n_sent']-1} | {h['text'][:60]}")
    else:
        print(f"    {x['id']:13s} {x['era']:7s} (none)")

# ------------------------------------------------------------------ numbers
print("\n=== NUMBERS (n=55 narrated) ===")
num_rows = []
for x in NARR:
    ts = x["sent_timed"]
    full = " ".join(s["text"] for s in ts)
    toks = NUM_RE.findall(full)
    # per sentence
    s_hits = [(s["i"], len(NUM_RE.findall(s["text"])), s["start"], s["end"]) for s in ts if NUM_RE.findall(s["text"])]
    total = sum(n for _, n, _, _ in s_hits)
    last_i = s_hits[-1][0] if s_hits else None
    first_i = s_hits[0][0] if s_hits else None
    x["num_hits"] = s_hits
    x["n_num"] = total
    x["num_tokens"] = toks
    if total:
        ft = s_hits[0][2]; lt = s_hits[-1][3]
        num_rows.append({"id": x["id"], "era": x["era"], "n_num": total, "n_sent_with_num": len(s_hits),
                         "first_i": first_i, "first_t": ft, "first_pct": 100 * ft / x["dur"],
                         "last_i": last_i, "last_pct": 100 * lt / x["dur"], "in_final_sent": last_i == x["n_sent"] - 1,
                         "in_first_sent": first_i == 0, "times": [h[2] for h in s_hits]})
print(f"  videos with >=1 digit-number token: {len(num_rows)}/55 ({100*len(num_rows)/55:.1f}%)")
print(f"  tokens per video: median={med([x['n_num'] for x in NARR])} mean={np.mean([x['n_num'] for x in NARR]):.2f} max={max(x['n_num'] for x in NARR)}")
print(f"  total numeric tokens={sum(x['n_num'] for x in NARR)}; per 100 words={100*sum(x['n_num'] for x in NARR)/sum(x['words'] for x in NARR):.2f}")
print(f"  videos with number in sentence 1: {sum(1 for x in num_rows if x['in_first_sent'])}/{len(num_rows)}")
print(f"  videos with number in final sentence: {sum(1 for x in num_rows if x['in_final_sent'])}/{len(num_rows)}")
print(f"  first number timing: med={med([x['first_pct'] for x in num_rows]):.1f}% dur; first_t med={med([x['first_t'] for x in num_rows]):.2f}s")
tps = [t for x in num_rows for t in x["times"]]
ts_pct = []
for x in num_rows:
    for t in x["times"]:
        ts_pct.append(100 * t / [y for y in NARR if y["id"] == x["id"]][0]["dur"])
print(f"  all number timings as %dur: p10={np.percentile(ts_pct,10):.1f} p25={np.percentile(ts_pct,25):.1f} med={np.median(ts_pct):.1f} p75={np.percentile(ts_pct,75):.1f} p90={np.percentile(ts_pct,90):.1f}; by decile={dict(Counter(int(p//10)*10 for p in ts_pct))}")
# number density in second half vs first half
half = [0, 0]
for x in NARR:
    for i, n, st, en in x["num_hits"]:
        if (st + en) / 2 < x["dur"] / 2: half[0] += n
        else: half[1] += n
print("  numeric tokens first half vs second half:", half)
# sentence index of numbers
sidx = Counter()
for x in NARR:
    for i, n, st, en in x["num_hits"]:
        sidx[i] += n
print("  numeric tokens by sentence index (top):", dict(sorted(sidx.items())))
res["numbers"] = {
    "videos_with_num": len(num_rows), "tokens_total": int(sum(x["n_num"] for x in NARR)),
    "per_video_median": med([x["n_num"] for x in NARR]), "per100w": round(100 * sum(x["n_num"] for x in NARR) / sum(x["words"] for x in NARR), 2),
    "in_first_sentence": int(sum(1 for x in num_rows if x["in_first_sent"])), "in_final_sentence": int(sum(1 for x in num_rows if x["in_final_sent"])),
    "first_pct_med": r(med([x["first_pct"] for x in num_rows]), 1), "first_t_med": r(med([x["first_t"] for x in num_rows])),
    "all_pct": {"p10": r(pct(ts_pct, 10), 1), "p25": r(pct(ts_pct, 25), 1), "med": r(med(ts_pct), 1), "p75": r(pct(ts_pct, 75), 1), "p90": r(pct(ts_pct, 90), 1)},
    "deciles": dict(Counter(int(p // 10) * 10 for p in ts_pct)), "first_half": half[0], "second_half": half[1],
}
# quantifier / approx / comparison markers
alltext = " ".join(" ".join(s["text"] for s in x["sent_timed"]) for x in NARR)
print("  approx words total:", len(APPROX.findall(alltext)), "videos with >=1:", sum(1 for x in NARR if APPROX.search(" ".join(s["text"] for s in x["sent_timed"]))))
print("  scale words (thousand/million/billion/hundred...):", len(QUANT.findall(alltext)))
print("  'enough to' count:", len(re.findall(r"\benough to\b", alltext, re.I)), "videos:", sum(1 for x in NARR if re.search(r"\benough to\b", " ".join(s["text"] for s in x["sent_timed"]), re.I)))

# ------------------------------------------------------------------ ending analysis
print("\n=== ENDINGS (n=55) ===")
endrows = []
for x in NARR:
    ts = x["sent_timed"]
    last = ts[-1]
    first = ts[0]
    last_words = last["n_words"]
    tail = x["dur"] - last["end"]
    q = last["text"].strip().endswith("?")
    # does final sentence contain a turn word / number / but/so/until/meaning?
    ft = bool(re.match(r"^(but|so|until|meaning|which|and|then|now|yet|still)\b", last["text"].strip(), re.I))
    endrows.append({"id": x["id"], "era": x["era"], "last_start": last["start"], "last_start_pct": 100 * last["start"] / x["dur"],
                    "last_words": last_words, "tail": tail, "q": q, "turn_initial": ft, "num": bool(NUM_RE.search(last["text"])),
                    "text": last["text"]})
print(f"  final sentence starts: med={med([e['last_start'] for e in endrows]):.2f}s ({med([e['last_start_pct'] for e in endrows]):.1f}% dur) p10={pct([e['last_start_pct'] for e in endrows],10):.1f}% p90={pct([e['last_start_pct'] for e in endrows],90):.1f}%")
print(f"  final sentence words: med={med([e['last_words'] for e in endrows])} mean={np.mean([e['last_words'] for e in endrows]):.1f}")
print(f"  tail after last word: med={med([e['tail'] for e in endrows]):.2f}s p10={pct([e['tail'] for e in endrows],10):.2f} p90={pct([e['tail'] for e in endrows],90):.2f} max={max(e['tail'] for e in endrows):.2f}")
print(f"  final sentence question: {sum(1 for e in endrows if e['q'])}; starts with turn word: {sum(1 for e in endrows if e['turn_initial'])}; has number: {sum(1 for e in endrows if e['num'])}")
print(f"  last sentence vs preceding: words med={med([e['last_words'] for e in endrows])} vs all-sentence med={med([w for x in NARR for w in x['sent_timed'] and [s['n_words'] for s in x['sent_timed']]])}")
print("  final sentences (all):")
for e in endrows:
    print(f"    {e['id']:13s} {e['era']:7s} start={e['last_start']:5.2f}s ({e['last_start_pct']:4.1f}%) w={e['last_words']:2d} q={int(e['q'])} | {e['text']}")
res["endings"] = {"last_start_med_s": r(med([e["last_start"] for e in endrows])), "last_start_med_pct": r(med([e["last_start_pct"] for e in endrows]), 1),
                  "last_start_p10_pct": r(pct([e["last_start_pct"] for e in endrows], 10), 1), "last_start_p90_pct": r(pct([e["last_start_pct"] for e in endrows], 90), 1),
                  "last_words_med": med([e["last_words"] for e in endrows]), "tail_med": r(med([e["tail"] for e in endrows])), "tail_p10": r(pct([e["tail"] for e in endrows], 10)), "tail_p90": r(pct([e["tail"] for e in endrows], 90)),
                  "n_q": int(sum(1 for e in endrows if e["q"])), "n_turn_initial": int(sum(1 for e in endrows if e["turn_initial"])), "n_num": int(sum(1 for e in endrows if e["num"]))}

# CTA / subscribe / self-promo / engagement asks
print("\n=== CTA / engagement search (n=55) ===")
pat = re.compile(r"\b(subscribe|subscribing|like and|comment|follow|share|bell|notification|channel|link in|link below|let me know|what do you think|see you next)\b", re.I)
hits = [(x["id"], m.group(0), " ".join(s["text"] for s in x["sent_timed"])[max(0, m.start() - 50): m.end() + 40]) for x in NARR for m in pat.finditer(" ".join(s["text"] for s in x["sent_timed"]))]
for h in hits:
    print("  ", h)
print("  total hits:", len(hits), "videos:", len(set(h[0] for h in hits)))

# ------------------------------------------------------------------ syntax
print("\n=== SENTENCE LENGTHS ===")
all_lens = [s["n_words"] for x in NARR for s in x["sent_timed"]]
raw_lens = [n for x in rows for n in x["sentence_word_counts"]]
ours_lens = OURS_SCRIPT["language"]["sentence_word_counts"]
def dist(lens, label):
    a = np.array(lens)
    bins = {"<=5": int((a <= 5).sum()), "6-10": int(((a >= 6) & (a <= 10)).sum()), "11-15": int(((a >= 11) & (a <= 15)).sum()),
            "16-20": int(((a >= 16) & (a <= 20)).sum()), "21-25": int(((a >= 21) & (a <= 25)).sum()), "26-30": int(((a >= 26) & (a <= 30)).sum()), "31+": int((a >= 31).sum())}
    out = {"n": int(len(a)), "mean": round(float(a.mean()), 2), "sd": round(float(a.std()), 2), "median": float(np.median(a)),
           "p10": float(np.percentile(a, 10)), "p25": float(np.percentile(a, 25)), "p75": float(np.percentile(a, 75)), "p90": float(np.percentile(a, 90)), "max": int(a.max()),
           "bins": bins, "pct_le10": round(100 * float((a <= 10).mean()), 1), "pct_le15": round(100 * float((a <= 15).mean()), 1), "pct_gt20": round(100 * float((a > 20).mean()), 1), "pct_gt24": round(100 * float((a > 24).mean()), 1)}
    print(f"  {label:10s} n={out['n']:3d} mean={out['mean']:5.2f} sd={out['sd']:5.2f} med={out['median']:4.1f} p10={out['p10']:4.1f} p25={out['p25']:4.1f} p75={out['p75']:4.1f} p90={out['p90']:4.1f} max={out['max']:2d} <=10w={out['pct_le10']}% >20w={out['pct_gt20']}% >24w={out['pct_gt24']}% bins={bins}")
    return out
res["sent_len_zack_raw_asr"] = dist(raw_lens, "zack raw")
res["sent_len_zack"] = dist(all_lens, "zack 55")
res["sent_len_2022"] = dist([s["n_words"] for x in NARR if x["era"] == "2022" for s in x["sent_timed"]], "zack 2022")
res["sent_len_2026"] = dist([s["n_words"] for x in NARR if x["era"] == "2026" for s in x["sent_timed"]], "zack 2026")
res["sent_len_ours"] = dist(ours_lens, "ours")
# per-video smart avg & sd
for x in NARR:
    ls = [s["n_words"] for s in x["sent_timed"]]
    x["avg_sent_smart"] = round(float(np.mean(ls)), 1)
    x["sd_sent_smart"] = round(float(np.std(ls)), 1)
print(f"  per-video mean sentence length (smart): zack med={med([x['avg_sent_smart'] for x in NARR]):.1f} (p10 {pct([x['avg_sent_smart'] for x in NARR],10):.1f} p90 {pct([x['avg_sent_smart'] for x in NARR],90):.1f}); per-video sd med={med([x['sd_sent_smart'] for x in NARR]):.1f}; ours mean={OURS_SCRIPT['language']['avg_sentence_words']} sd={round(float(np.std(ours_lens)),1)}")
# does zack have tiny sentences? list <=5 words
short = [(x["id"], s["n_words"], s["text"]) for x in NARR for s in x["sent_timed"] if s["n_words"] <= 5]
print(f"  zack sentences <=5 words: {len(short)}/{len(all_lens)} ({100*len(short)/len(all_lens):.1f}%)")
for s in short:
    print("   ", s[0], s[1], "|", s[2])

# contractions etc.
print("\n=== CONTRACTIONS / PERSON / QUESTION / DEF / CALLBACK ===")
con_all = []
def stats_text(x):
    t = " ".join(s["text"] for s in x["sent_timed"])
    con = len(CONTRACT.findall(t))
    q = t.count("?")
    q_body = sum(1 for s in x["sent_timed"][1:] if s["text"].strip().endswith("?"))
    q_first = 1 if x["sent_timed"][0]["text"].strip().endswith("?") else 0
    defs = len(DEF_RE.findall(t))
    return con, q, q_body, q_first, defs
for x in NARR:
    con, q, qb, qf, dfn = stats_text(x)
    x["con"] = con; x["q"] = q; x["q_body"] = qb; x["q_first"] = qf; x["defs"] = dfn
    con_all.append(con)
    x["you_your"] = x["counts"]["you_your"]
tot_words = sum(x["words"] for x in NARR)
tot_con = sum(con_all)
print(f"  contractions: total={tot_con} per100w={100*tot_con/tot_words:.2f}; videos with >=1: {sum(1 for c in con_all if c)}/55; per-video median={med(con_all)}")
print(f"  videos with 0 contractions: {[x['id'] for x in NARR if x['con']==0]}")
for era_ in ["2022", "2023-25", "2026"]:
    xs = [x for x in NARR if x["era"] == era_]
    tw = sum(x["words"] for x in xs)
    print(f"    {era_:8s} contractions/100w={100*sum(x['con'] for x in xs)/tw:.2f}")
print(f"  question marks: total={sum(x['q'] for x in NARR)} videos_with_any={sum(1 for x in NARR if x['q'])}/55; first-sentence questions={sum(x['q_first'] for x in NARR)}; body questions (sent>=2) videos={sum(1 for x in NARR if x['q_body'])} total={sum(x['q_body'] for x in NARR)}")
print("  body question sentences:")
for x in NARR:
    for s in x["sent_timed"][1:]:
        if s["text"].strip().endswith("?"):
            print(f"    {x['id']} s{s['i']}: {s['text']}")
print(f"  definition markers ('called/known as'): videos={sum(1 for x in NARR if x['defs'])}/55 total={sum(x['defs'] for x in NARR)}")
print("  'is/are called' sentences:")
for x in NARR:
    for s in x["sent_timed"]:
        if re.search(r"\bcalled\b|\bknown as\b", s["text"], re.I):
            print(f"    {x['id']}: {s['text']}")
# person counts
for k in ["you_your", "i_me_my", "we_our", "they_their", "but", "so", "then", "now", "if", "when", "question_marks", "numbers_digits", "percent", "here_is", "imagine", "negation"]:
    vals = [x["counts"][k] for x in NARR]
    print(f"  count[{k:13s}] total={sum(vals):4d} per100w={100*sum(vals)/tot_words:5.2f} videos_with_any={sum(1 for v in vals if v):2d}/55 med_pervideo={med(vals)}")
res["counts_55"] = {k: {"total": int(sum(x["counts"][k] for x in NARR)), "per100w": round(100 * sum(x["counts"][k] for x in NARR) / tot_words, 2),
                        "videos_with_any": int(sum(1 for x in NARR if x["counts"][k])), "med": med([x["counts"][k] for x in NARR])}
                    for k in ["you_your", "i_me_my", "we_our", "they_their", "but", "so", "then", "now", "if", "when", "question_marks", "numbers_digits", "percent", "here_is", "imagine", "negation"]}
print(f"  you/your: videos with zero = {[x['id'] for x in NARR if x['you_your']==0]} (n={sum(1 for x in NARR if x['you_your']==0)})")
print(f"  videos with i_me_my: {sum(1 for x in NARR if x['counts']['i_me_my']>0)}/55; total={sum(x['counts']['i_me_my'] for x in NARR)}")
print(f"  first-person sentences:")
for x in NARR:
    for s in x["sent_timed"]:
        if re.search(r"\b(I|I'm|I've|I'll|my|me|my)\b", s["text"]):
            print(f"    {x['id']}: {s['text'][:120]}")

# text statistics zack vs ours
print("\n=== LANGUAGE SUMMARY zack(55) vs ours ===")
z_w = sum(x["words"] for x in NARR)
z_s = sum(x["n_sent"] for x in NARR)
ours_lang = OURS_SCRIPT["language"]
ours_txt = " ".join(ours_lang["sentences"])
print(f"  zack: words={z_w} sents={z_s} words/sent={z_w/z_s:.2f} duration_med={med([x['dur'] for x in NARR]):.1f}s")
print(f"  ours: words={ours_lang['n_words']} sents={ours_lang['n_sentences']} words/sent={ours_lang['avg_sentence_words']} grade={ours_lang['flesch_kincaid_grade']} ease={ours_lang['flesch_reading_ease']} ttr={ours_lang['lexical_diversity_ttr']}")
print(f"  zack grade med={med([x['grade'] for x in NARR]):.1f} (p10 {pct([x['grade'] for x in NARR],10):.1f} p90 {pct([x['grade'] for x in NARR],90):.1f}); ease med={med([x['ease'] for x in NARR]):.1f} (p10 {pct([x['ease'] for x in NARR],10):.1f} p90 {pct([x['ease'] for x in NARR],90):.1f})")
print(f"  zack ttr med={med([x['ttr'] for x in NARR]):.3f} (p10 {pct([x['ttr'] for x in NARR],10):.3f} p90 {pct([x['ttr'] for x in NARR],90):.3f})")
# ours counts
oc = ours_lang["counts"]
print("  ours counts:", oc)
oc_con = len(CONTRACT.findall(ours_txt))
print(f"  ours contractions={oc_con} ({100*oc_con/ours_lang['n_words']:.2f}/100w): {CONTRACT.findall(ours_txt)}")
# ours display text (numbers words etc.)
ours_display = " ".join(l["text"] for l in PB_SCRIPT["lines"])
n_ours_words = len(re.findall(r"[A-Za-z0-9']+", ours_display))
print("  ours script.json words (regex [A-Za-z0-9']+):", n_ours_words)
print(f"  ours numeric-digit tokens: {len(NUM_RE.findall(ours_txt))}; number-word tokens:")
NUMWORD_RE = re.compile(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|half|dozen)\b", re.I)
print("   ", NUMWORD_RE.findall(ours_txt))
# questions ours
for i, s in enumerate(ours_lang["sentences"]):
    if s.endswith("?"):
        print(f"  ours question s{i+1}: {s}")

# ------------------------------------------------------------------ our lines: sentence timing estimate
print("\n=== OURS: per-line facts ===")
lines = {l["id"]: l["text"] for l in PB_SCRIPT["lines"]}
for lid, v in OURS_VOICE["chosen"].items():
    t = lines[lid]
    nw = len(re.findall(r"[A-Za-z0-9']+", t))
    ns = len(re.split(r"(?<=[.!?])\s+", t))
    print(f"  {lid}: words={nw:2d} sents={ns} dur={v['dur_s']:.2f}s wps={v['wps']:.2f} pauses={v['pauses_s']} text={t}")
print("  total chosen dur s:", round(sum(v["dur_s"] for v in OURS_VOICE["chosen"].values()), 2))
# ours sentence word counts from script_ours
for i, (s, n) in enumerate(zip(ours_lang["sentences"], ours_lang["sentence_word_counts"])):
    print(f"    s{i+1:2d} ({n:2d}w): {s}")

# ------------------------------------------------------------------ callbacks / repeated ngrams within video
print("\n=== REPEATED 2-3 GRAMS WITHIN VIDEO (content-word callbacks) ===")
STOP = set("the a an and or but so to of in on at for with from by as is was were are be been being it its this that these those he she they them his her their him you your we our i me my not no do does did have has had will would can could just then than there here what when where who which how why if into out up down over back about after before all any more most some one two very".split())
def content_words(t):
    return [w.lower() for w in re.findall(r"[A-Za-z']+", t) if w.lower() not in STOP and len(w) > 2]
cb = []
for x in NARR:
    sents = x["sent_timed"]
    for i in range(len(sents)):
        for j in range(i + 1, len(sents)):
            a, b = set(content_words(sents[i]["text"])), set(content_words(sents[j]["text"]))
            common = a & b
            if len(common) >= 2:
                cb.append((x["id"], i, j, sorted(common)))
                break
print(f"  videos with >=2 shared content words between two sentences: {len(set(c[0] for c in cb))}/55")
for c in cb[:40]:
    print("   ", c)

# era tables for sentence length etc
print("\n=== ERA-SPLIT KEY METRICS ===")
for e in ["2022", "2023-25", "2026"]:
    xs = [x for x in NARR if x["era"] == e]
    t = [x["t_end1"] for x in xs if x["t_end1"]]
    ct = [h for x in xs for h in x["turns"] if h["turn"] in CORE_TURNS]
    first = []
    for x in xs:
        c = [h["t"] for h in x["turns"] if h["turn"] in CORE_TURNS]
        if c: first.append(min(c))
    vids_but = sum(1 for x in xs if any(h["turn"] == "But" for h in x["turns"]))
    print(f"  {e:8s} n={len(xs)} s1_end med={med(t):.2f}s ({med([x['t_end1']/x['dur']*100 for x in xs if x['t_end1']]):.1f}%) core turns/video={len(ct)/len(xs):.2f} first turn med={med(first) if first else 'na'} But-videos={vids_but}/{len(xs)} avg_sent={med([x['avg_sent'] for x in xs]):.1f}")

# ------------------------------------------------------------------ supplementary checks
print("\n=== SUPPLEMENTARY ===")
t_no_kpb = [x["t_end1"] for x in NARR if x["t_end1"] and x["id"] != "KpB_yOJcsmg"]
print(f"  t_end1 excl KpB (ASR punctuation failure): n={len(t_no_kpb)} med={med(t_no_kpb):.2f}s p10={pct(t_no_kpb,10):.2f} p90={pct(t_no_kpb,90):.2f}")
p_no_kpb = [x["t_end1"] / x["dur"] * 100 for x in NARR if x["t_end1"] and x["id"] != "KpB_yOJcsmg"]
print(f"  t_end1 %dur excl KpB: med={med(p_no_kpb):.1f} p10={pct(p_no_kpb,10):.1f} p90={pct(p_no_kpb,90):.1f}")
res["t_end1_excl_kpb"] = {"n": len(t_no_kpb), "med_s": r(med(t_no_kpb)), "p10_s": r(pct(t_no_kpb, 10)), "p90_s": r(pct(t_no_kpb, 90)), "med_pct": r(med(p_no_kpb), 1)}

print("  any-occurrence word counts in full text (55 narrated):")
for w in ["but", "so", "then", "now", "because", "you see", "well", "just", "actually", "really"]:
    if w in ("you see",):
        pat2 = re.compile(r"\byou see\b", re.I)
    else:
        pat2 = re.compile(r"\b" + w + r"\b", re.I)
    vals = [len(pat2.findall(" ".join(s["text"] for s in x["sent_timed"]))) for x in NARR]
    print(f"    {w:8s} videos_with_any={sum(1 for v in vals if v):2d}/55 total={sum(vals):3d} per100w={100*sum(vals)/tot_words:.2f} med={med(vals)}")
    res.setdefault("any_word", {})[w] = {"videos": int(sum(1 for v in vals if v)), "total": int(sum(vals)), "per100w": round(100 * sum(vals) / tot_words, 2)}

print("  number tokens per video (videos with >=1):")
for x in sorted([x for x in NARR if x["n_num"]], key=lambda x: -x["n_num"]):
    print(f"    {x['id']:13s} {x['era']:7s} n={x['n_num']:2d} | {x['num_tokens']}")

print("  first core turn sentence index:")
sidx_turn = []
for x in NARR:
    ct = [h for h in x["turns"] if h["turn"] in CORE_TURNS]
    if ct:
        sidx_turn.append(min(h["sent"] for h in ct))
print("    ", dict(sorted(Counter(sidx_turn).items())), "median", med(sidx_turn))

print("  sentence-1 end vs first core turn (videos with first turn after sentence 0):")
gaps = []
for x in NARR:
    ct = [h for h in x["turns"] if h["turn"] in CORE_TURNS]
    if ct:
        h = min(ct, key=lambda h: h["t"])
        if x["t_end1"]:
            gaps.append((x["id"], round(h["t"] - x["t_end1"], 2), h["sent"], h["turn"]))
print("    gap (turn_start - sentence1_end) med:", med([g[1] for g in gaps]), "dist first turn sent idx:", dict(sorted(Counter(g[2] for g in gaps).items())))
for g in gaps:
    if g[2] == 0:
        print("    turn in sentence 0?!", g)

# save selected raw rows
OUT.write_text(json.dumps({"rows": [{k: v for k, v in x.items() if k not in ("sent_timed", "turns")} for x in rows]}, indent=1, default=str), encoding="utf-8")
print("\nwrote", OUT)
