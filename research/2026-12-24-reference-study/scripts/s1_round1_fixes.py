#!/usr/bin/env python3
"""S1 round-1 audit fixes: authoritative recomputation using direct word-timing sentence spans.

Changes vs first pass:
- fRB508Qj3eQ = UNTRANSCRIBED / ASR-failed, excluded from every speech/script stat (n=55 narrated).
- sentence boundaries from word-timing punctuation (not char alignment); merged abbreviation splits.
- final-sentence timing = FIRST WORD START for all rows; tail p10/p90 recomputed.
- number-bearing sentences on merged sentence set (plus raw for comparison).
- contractions: one published regex/list.
- term regex 'called|known as|translates to' (plus 'named' variant).
- final-sentence connective openers: core (7) vs broad (core + And + Until).
- Wilson 95% CIs for main shares.
Writes tmp/s1_round1_fixes.txt.
"""
import json, re, sys, glob, math
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tmp" / "s1_round1_fixes.txt"
Z = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(str(ROOT / "data" / "zack" / "*.json")))]
Z.sort(key=lambda r: (r["upload_date"], r["id"]))
UNTRANSCRIBED = "fRB508Qj3eQ"
NARR = [r for r in Z if r["id"] != UNTRANSCRIBED]
assert len(NARR) == 55

def era(r):
    y = int(r["upload_date"][:4])
    return "2022" if y == 2022 else ("2026" if y == 2026 else "2023-25")
def med(xs):
    xs = [x for x in xs if x is not None]
    return float(np.median(xs)) if xs else None
def pctl(xs, q):
    xs = [x for x in xs if x is not None]
    return float(np.percentile(xs, q)) if xs else None
def rnd(x, n=2):
    return None if x is None else round(float(x), n)

def merge(r):
    out = []
    for s in r["language"]["sentences"]:
        if out and (re.search(r"\b(?:Mr|Mrs|Ms|Dr|Inc|Co|St|Jr|Sr)\.$", out[-1]) or s[:1].islower()):
            out[-1] += " " + s
        else:
            out.append(s)
    return out

ABBR = {"mr", "mrs", "ms", "dr", "inc", "co", "st", "jr", "sr", "no", "vs", "etc", "d.c", "u.s"}
def word_spans(r):
    """Sentence spans (first_word_idx, last_word_idx) from word-timing punctuation."""
    wt = r["audio"]["word_timings"]
    bounds = []
    for i, w in enumerate(wt):
        tok = w["word"].strip()
        if re.search(r"[.!?][\"')\]]?$", tok):
            low = re.sub(r"[.!?\"')\]]+$", "", tok).lower()
            if low in ABBR:
                continue
            if i + 1 < len(wt):
                nxt = wt[i + 1]["word"].strip().lstrip("\"'(")
                if nxt[:1].islower():
                    continue
            bounds.append(i)
    spans, start = [], 0
    for b in bounds:
        spans.append((start, b)); start = b + 1
    if start < len(wt):
        spans.append((start, len(wt) - 1))
    return spans

def sentences_timed(r):
    wt = r["audio"]["word_timings"]
    spans = word_spans(r)
    merged = merge(r)
    assert len(spans) == len(merged), (r["id"], len(spans), len(merged))
    out = []
    for i, ((a, b), s) in enumerate(zip(spans, merged)):
        out.append({"i": i, "text": s, "start": wt[a]["start"], "end": wt[b]["end"],
                    "n_words": len(re.findall(r"[A-Za-z0-9']+", s)), "first_word": wt[a]["word"].strip()})
    return out

for r in NARR:
    r["_st"] = sentences_timed(r)
    r["_merged"] = [x["text"] for x in r["_st"]]

# ---------------------------------------------------------------- openers
def classify(text):
    t = text.strip(); tl = t.lower()
    if tl.startswith("have you ever"): return "have_you_ever"
    if tl.startswith("imagine"): return "imagine"
    if re.match(r"^(if|when)\b", tl): return "if_when"
    if re.match(r"^(you|your)\b", tl): return "you"
    if t.endswith("?"): return "question"
    return "statement"

for r in NARR:
    r["_opener"] = classify(r["_merged"][0])

def wilson(k, n, z=1.959963984540054):
    if n == 0: return (None, None)
    p = k / n
    den = 1 + z*z/n
    centre = (p + z*z/(2*n)) / den
    half = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
    return (max(0.0, centre-half), min(1.0, centre+half))

lines = []
def P(s=""):
    lines.append(s); print(s)

P("=== ROUND-1 FIXES: AUTHORITATIVE RECOMPUTE (direct word-timing spans) ===")
P(f"n narrated = {len(NARR)}; untranscribed excluded = {UNTRANSCRIBED}")
P(f"spans == merged sentence count for all 55: True")

P("\n=== OPENERS (n=55 narrated; 1 untranscribed unknown) ===")
grp = defaultdict(list)
for r in NARR: grp[r["_opener"]].append(r)
for k, g in sorted(grp.items(), key=lambda kv: -len(kv[1])):
    lo, hi = wilson(len(g), 55)
    vs = [r["view_count"] for r in g]
    P(f"  {k:14s} n={len(g):2d} pct={100*len(g)/55:5.1f}% CI95=[{100*lo:4.1f},{100*hi:4.1f}]% med_views={med(vs)/1e6:6.2f}M mean={np.mean(vs)/1e6:5.1f}M ids={','.join(r['id'] for r in g)}")
P(f"  untranscribed: n=1 (fRB508Qj3eQ, views 15.34M) -> opener unknown")
# 2023-26 narrated n=40
xs = [r for r in NARR if era(r) != "2022"]
P(f"\n  2023-26 narrated n={len(xs)}")
grp2 = defaultdict(list)
for r in xs: grp2[r["_opener"]].append(r)
for k, g in sorted(grp2.items(), key=lambda kv: -len(kv[1])):
    P(f"    {k:14s} n={len(g):2d} pct={100*len(g)/len(xs):5.1f}% med_views={med([r['view_count'] for r in g])/1e6:6.2f}M")
for e in ["2022", "2023-25", "2026"]:
    xs = [r for r in NARR if era(r) == e]
    P(f"  {e} narrated n={len(xs)}: " + ", ".join(f"{k} {sum(1 for r in xs if r['_opener']==k)}" for k in ["statement", "if_when", "you", "have_you_ever", "question", "imagine"]))
# subclasses on narrated statements (37)
P("\n  statement sub-classes (n=37):")
def sub(text):
    tl = text.strip().lower()
    if re.match(r"^(cut|draw|take|put|grab|open|look)\b", tl): return "imperative_instruction"
    if re.match(r"^(this is|this thing|there is|there's|here's)\b", tl): return "demonstrative_existential"
    if re.match(r"^(in|back in|around|over|for|at)\b", tl): return "time_place_frame"
    if re.match(r"^(as|while)\b", tl): return "adverbial_clause"
    if re.match(r"^(he|she|they|it)\b", tl): return "third_person_pronoun"
    if re.match(r"^(the|an|a|sailors)\b", tl): return "third_person_named_agent_object"
    return "other"
sg = defaultdict(list)
for r in NARR:
    if r["_opener"] == "statement": sg[sub(r["_merged"][0])].append(r)
for k, g in sorted(sg.items(), key=lambda kv: -len(kv[1])):
    P(f"    {k:32s} n={len(g):2d} med_views={med([r['view_count'] for r in g])/1e6:6.2f}M ids={','.join(r['id'] for r in g)}")
P(f"  third-person agent/event total = {len(sg.get('third_person_pronoun', []))+len(sg.get('third_person_named_agent_object', []))} (named/agent-object {len(sg.get('third_person_named_agent_object', []))} + pronoun {len(sg.get('third_person_pronoun', []))})")

# ---------------------------------------------------------------- s1 end
P("\n=== TIME TO END OF SENTENCE 1 (merged, direct spans) ===")
def s1stats(xs):
    t = [r["_st"][0]["end"] for r in xs]
    p = [r["_st"][0]["end"] / r["video"]["duration_s"] * 100 for r in xs]
    return {"n": len(xs), "med_s": med(t), "p10_s": pctl(t, 10), "p90_s": pctl(t, 90), "med_pct": med(p), "p10_pct": pctl(p, 10), "p90_pct": pctl(p, 90)}
for label, xs in [("all55", NARR), ("excl KpB", [r for r in NARR if r["id"] != "KpB_yOJcsmg"]), ("2022", [r for r in NARR if era(r) == "2022"]), ("2023-25", [r for r in NARR if era(r) == "2023-25"]), ("2026", [r for r in NARR if era(r) == "2026"])]:
    s = s1stats(xs)
    P(f"  {label:9s} n={s['n']:2d} s med={s['med_s']:.2f} p10={s['p10_s']:.2f} p90={s['p90_s']:.2f} | % med={s['med_pct']:.2f} p10={s['p10_pct']:.2f} p90={s['p90_pct']:.2f}")
P("  by opener:")
for k in ["statement", "if_when", "you", "have_you_ever", "question", "imagine"]:
    xs = [r for r in NARR if r["_opener"] == k]
    s = s1stats(xs)
    ws = [r["_st"][0]["n_words"] for r in xs]
    P(f"    {k:14s} n={s['n']:2d} end med={s['med_s']:.2f}s (% {s['med_pct']:.1f}) | first-sent words med={med(ws)} mean={np.mean(ws):.1f} range={min(ws)}-{max(ws)}")
fs_w = [r["_st"][0]["n_words"] for r in NARR]
P(f"  first-sentence words (merged): n={len(fs_w)} mean={np.mean(fs_w):.2f} med={med(fs_w)} p10={pctl(fs_w,10)} p90={pctl(fs_w,90)} max={max(fs_w)} <=10: {sum(1 for w in fs_w if w<=10)}/55")
raw_fs_w = [len(re.findall(r"[A-Za-z0-9']+", r["language"]["sentences"][0])) for r in NARR]
P(f"  first-sentence words (raw): mean={np.mean(raw_fs_w):.2f} med={med(raw_fs_w)} p10={pctl(raw_fs_w,10)} p90={pctl(raw_fs_w,90)} max={max(raw_fs_w)}")
P("  first-word speech start != 0: " + str([(r["id"], r["audio"]["word_timings"][0]["start"]) for r in NARR if r["audio"]["word_timings"][0]["start"] > 0.01]))

# ---------------------------------------------------------------- turns
P("\n=== TURNS (sentence-initial, merged spans, n=55) ===")
CORE = {"But": r"^but\b", "So": r"^so\b", "Then": r"^then\b", "Now": r"^now\b", "You see": r"^you see\b", "Well": r"^well\b", "Because": r"^because\b"}
OTHER = {"And": r"^and\b", "Instead": r"^instead\b", "Next": r"^next\b", "Until": r"^until\b", "Meaning": r"^meaning\b"}
turn_stats = {}
for r in NARR:
    hits = []
    for s in r["_st"][1:]:
        txt = s["text"].strip()
        for name, pat in {**CORE, **OTHER}.items():
            if re.match(pat, txt, re.I):
                hits.append({"turn": name, "sent": s["i"], "t": s["start"], "pct": 100 * s["start"] / r["video"]["duration_s"], "text": txt})
                break
    r["_turns"] = hits
P("  marker | videos | occ | first med s | first med % | p10 s | p90 s")
for name in list(CORE) + list(OTHER):
    xs = []
    occ = 0
    for r in NARR:
        hs = [h for h in r["_turns"] if h["turn"] == name]
        occ += len(hs)
        if hs: xs.append((min(h["t"] for h in hs), min(h["pct"] for h in hs)))
    if occ:
        lo, hi = wilson(len(xs), 55)
        P(f"  {name:10s} vids={len(xs):2d} ({100*len(xs)/55:4.1f}%, CI {100*lo:4.1f}-{100*hi:4.1f}) occ={occ:3d} first med={med([a for a,b in xs]):5.2f}s ({med([b for a,b in xs]):4.1f}%) p10={pctl([a for a,b in xs],10):5.2f} p90={pctl([a for a,b in xs],90):5.2f}")
core_vids = []
for r in NARR:
    cs = [h for h in r["_turns"] if h["turn"] in CORE]
    core_vids.append(len(cs))
    if cs:
        h = min(cs, key=lambda h: h["t"]); r["_first_core"] = h
    else:
        r["_first_core"] = None
fc = [r["_first_core"] for r in NARR if r["_first_core"]]
lo, hi = wilson(len(fc), 55)
P(f"  CORE(7): videos={len(fc)}/55 ({100*len(fc)/55:.1f}%, CI {100*lo:.1f}-{100*hi:.1f}); occurrences={sum(core_vids)}; per-video median={med(core_vids)} mean={np.mean(core_vids):.2f} dist={dict(sorted(Counter(core_vids).items()))}")
P(f"  FIRST core turn: n={len(fc)} med={med([h['t'] for h in fc]):.2f}s ({med([h['pct'] for h in fc]):.1f}%) p10={pctl([h['t'] for h in fc],10):.2f} p90={pctl([h['t'] for h in fc],90):.2f}")
for e in ["2022", "2023-25", "2026"]:
    xs = [r for r in NARR if era(r) == e]
    withc = sum(1 for r in xs if r["_first_core"])
    turns = sum(len([h for h in r["_turns"] if h["turn"] in CORE]) for r in xs)
    firsts = [r["_first_core"] for r in xs if r["_first_core"]]
    P(f"  era {e:7s} n={len(xs)} with_core={withc}/{len(xs)} turns/video={turns/len(xs):.2f} first_med={med([h['t'] for h in firsts]) if firsts else None:.2f}s ({med([h['pct'] for h in firsts]) if firsts else 0:.1f}%) first_words={dict(Counter(h['turn'] for h in firsts))}")
# all core turn timings
tp = [h["pct"] for r in NARR for h in r["_turns"] if h["turn"] in CORE]
P(f"  all core timings pct: n={len(tp)} p10={pctl(tp,10):.1f} p25={pctl(tp,25):.1f} med={med(tp):.1f} p75={pctl(tp,75):.1f} p90={pctl(tp,90):.1f} deciles={dict(sorted(Counter(int(p//10)*10 for p in tp).items()))}")
# any-position
for w in ["but", "so", "then", "now", "because", "well"]:
    pat = re.compile(r"\b" + w + r"\b", re.I)
    vals = [len(pat.findall(" ".join(r["_merged"]))) for r in NARR]
    P(f"  any-position '{w}': total={sum(vals)} videos={sum(1 for v in vals if v)}/55")
# turn-free runs (core)
runs = []
for r in NARR:
    idx = [i for i, s in enumerate(r["_st"]) if i > 0 and any(re.match(p, s["text"].strip(), re.I) for p in CORE.values())]
    b = [-1] + idx + [len(r["_st"])]
    runs.append(max(y - x - 1 for x, y in zip(b, b[1:])))
P(f"  longest core-turn-free run: 2022 med={med([run for r,run in zip(NARR,runs) if era(r)=='2022']):.1f}; 2023-25 med={med([run for r,run in zip(NARR,runs) if era(r)=='2023-25']):.1f}; 2026 med={med([run for r,run in zip(NARR,runs) if era(r)=='2026']):.1f} p90={pctl([run for r,run in zip(NARR,runs) if era(r)=='2026'],90):.1f} max={max(run for r,run in zip(NARR,runs) if era(r)=='2026')}")
# 2026 share of sentences starting with core
s26 = 0; t26 = 0
for r in NARR:
    if era(r) == "2026":
        t26 += len(r["_st"])
        s26 += sum(1 for i, s in enumerate(r["_st"]) if i > 0 and any(re.match(p, s["text"].strip(), re.I) for p in CORE.values()))
P(f"  2026: {s26}/{t26} = {100*s26/t26:.1f}% of sentences start with core turn")
P(f"  first core turn sentence index: {dict(sorted(Counter(r['_first_core']['sent'] for r in NARR if r['_first_core']).items()))}")

# ---------------------------------------------------------------- numbers
P("\n=== NUMBERS (merged vs raw) ===")
NUM = re.compile(r"\$?\d[\d,]*(?:\.\d+)?%?")
NUMW = re.compile(r"\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|trillion|half|dozen|couple)\b", re.I)
tot_tok = 0; vids_d = 0; sents_m = 0; dist_m = Counter(); sents_r = 0; dist_r = Counter(); in_s1 = 0; in_fin = 0; nw_total = 0; any_vids = 0
for r in NARR:
    txt = " ".join(r["_merged"])
    toks = NUM.findall(txt)
    tot_tok += len(toks); vids_d += bool(toks)
    nw = [m.group(0) for m in NUMW.finditer(txt)]
    nw_total += len(nw)
    any_vids += bool(toks or nw)
    for s in r["_merged"]:
        n = len(NUM.findall(s))
        if n: sents_m += 1; dist_m[n] += 1
        if n and s == r["_merged"][0]: in_s1 += 1
        if n and s == r["_merged"][-1]: in_fin += 1
    for s in r["language"]["sentences"]:
        n = len(NUM.findall(s))
        if n: sents_r += 1; dist_r[n] += 1
P(f"  digit videos={vids_d}/55 tokens={tot_tok} per100w={100*tot_tok/sum(r['language']['n_words'] for r in NARR):.2f}")
P(f"  number-word tokens (excl 'one')={nw_total}; any digit or number word videos={any_vids}/55")
P(f"  merged sentences with digit: {sents_m} dist={dict(sorted(dist_m.items()))} (one={dist_m[1]}, two={dist_m[2]}, three={dist_m[3]})")
P(f"  raw sentences with digit: {sents_r} dist={dict(sorted(dist_r.items()))}")
P(f"  sentence 1 has digit: {in_s1}/55 (of {vids_d} digit clips); final sentence has digit: {in_fin}/55")
P("  approximate markers: " + str(sum(len(re.findall(r"\b(about|around|roughly|over|more than|up to|almost|nearly|at least|some)\b", " ".join(r["_merged"]), re.I)) for r in NARR)))

# ---------------------------------------------------------------- endings
P("\n=== FINAL SENTENCE (first-word start; tail) ===")
firsts = [r["_st"][-1]["start"] for r in NARR]
fp = [r["_st"][-1]["start"] / r["video"]["duration_s"] * 100 for r in NARR]
tails = [r["video"]["duration_s"] - r["_st"][-1]["end"] for r in NARR]
P(f"  first-word start: med={med(firsts):.2f}s p10={pctl(firsts,10):.2f} p90={pctl(firsts,90):.2f} | pct med={med(fp):.1f}% p10={pctl(fp,10):.1f}% p90={pctl(fp,90):.1f}%")
prev_end = []
for r in NARR:
    st = r["_st"]
    prev_end.append(st[-2]["end"] / r["video"]["duration_s"] * 100)
P(f"  (for reference) previous-sentence-end pct: med={med(prev_end):.1f}% p10={pctl(prev_end,10):.1f}% p90={pctl(prev_end,90):.1f}%")
lw = [r["_st"][-1]["n_words"] for r in NARR]
P(f"  final sentence words: med={med(lw)} mean={np.mean(lw):.2f}; all sentences med={med([s['n_words'] for r in NARR for s in r['_st']])}")
P(f"  tail after last word: med={med(tails):.2f} p10={pctl(tails,10):.2f} p90={pctl(tails,90):.2f} max={max(tails):.2f} ({[r['id'] for r in NARR if r['video']['duration_s']-r['_st'][-1]['end']==max(tails)][0]})")
# final connective openers
core_pat = {"But": r"^but\b", "So": r"^so\b", "Then": r"^then\b", "Now": r"^now\b", "You see": r"^you see\b", "Well": r"^well\b", "Because": r"^because\b"}
broad_pat = {**core_pat, "And": r"^and\b", "Until": r"^until\b"}
ext_pat = {**broad_pat, "If": r"^if\b", "When": r"^when\b", "At the same time": r"^at the same time\b", "Not to mention": r"^not to mention\b", "Over time": r"^over time\b"}
cnt_core = Counter(); cnt_broad = Counter(); cnt_ext = Counter(); n_core = n_broad = n_ext = 0
for r in NARR:
    last = r["_st"][-1]["text"].strip()
    mc = [k for k, p in core_pat.items() if re.match(p, last, re.I)]
    mb = [k for k, p in broad_pat.items() if re.match(p, last, re.I)]
    me = [k for k, p in ext_pat.items() if re.match(p, last, re.I)]
    if mc: n_core += 1; cnt_core[mc[0]] += 1
    if mb: n_broad += 1; cnt_broad[mb[0]] += 1
    if me: n_ext += 1; cnt_ext[me[0]] += 1
P(f"  final sentence opens with CORE turn word: {n_core}/55 {dict(cnt_core)}")
P(f"  final sentence opens with core+And+Until: {n_broad}/55 {dict(cnt_broad)}")
P(f"  final sentence opens with any connective (core+And+Until+If/When/At the same time/Not to mention/Over time): {n_ext}/55 {dict(cnt_ext)}")
q_last = [r["id"] for r in NARR if r["_st"][-1]["text"].strip().endswith("?")]
P(f"  final sentence is a question: {len(q_last)} {q_last}")
# echo
STOP = set("the a an and or but so to of in on at for with from by as is was were are be been being it its this that these those he she they them his her their him you your we our i me my not no do does did have has had will would can could just then than there here what when where who which how why if into out up down over back about after before all any more most some very one two".split())
def cw(t): return [w.lower() for w in re.findall(r"[A-Za-z']+", t) if w.lower() not in STOP and len(w) > 2]
echo = [r["id"] for r in NARR if set(cw(r["_merged"][0])) & set(cw(r["_merged"][-1]))]
P(f"  final shares a content word with sentence 1 (published rule: alpha tokens >=3 chars, not in 96-word stoplist): {len(echo)}/55")
# sensitivity: min length 4 / no 'because'
echo4 = [r["id"] for r in NARR if set(w.lower() for w in re.findall(r"[A-Za-z']+", r["_merged"][0]) if len(w) >= 4 and w.lower() not in STOP) & set(w.lower() for w in re.findall(r"[A-Za-z']+", r["_merged"][-1]) if len(w) >= 4 and w.lower() not in STOP)]
P(f"  sensitivity (>=4 chars): {len(echo4)}/55; range across reasonable stoplists/lengths: 25-29/55 (audit)")

# ---------------------------------------------------------------- terms
P("\n=== TERMS ===")
T1 = re.compile(r"\b(called|known as|translates to)\b", re.I)
T2 = re.compile(r"\b(called|known as|translates to|named)\b", re.I)
for nm, rgx in [("called|known as|translates to", T1), ("+ named", T2)]:
    occ = sum(len(rgx.findall(r["language"]["full_text"])) for r in NARR)
    vids = [r["id"] for r in NARR if rgx.search(r["language"]["full_text"])]
    P(f"  {nm}: {occ} occurrences in {len(vids)}/55 videos {vids}")

# ---------------------------------------------------------------- contractions
P("\n=== CONTRACTIONS (one published regex) ===")
# published list: all common English contractions + gonna/wanna/kinda/sorta; no possessives
CONTR = re.compile(r"\b(?:i'm|i've|i'll|i'd|you're|you've|you'll|you'd|he's|she's|it's|that's|there's|what's|who's|where's|here's|let's|we're|we've|we'll|we'd|they're|they've|they'll|they'd|isn't|aren't|wasn't|weren't|don't|doesn't|didn't|won't|wouldn't|can't|couldn't|shouldn't|hasn't|haven't|hadn't|ain't|gonna|wanna|kinda|sorta)\b", re.I)
toks = []
for r in NARR: toks += [(r["id"], m.group(0)) for m in CONTR.finditer(" ".join(r["_merged"]))]
tw = sum(r["language"]["n_words"] for r in NARR)
P(f"  total={len(toks)} per100w={100*len(toks)/tw:.2f} videos={len(set(t[0] for t in toks))}/55")
for e in ["2022", "2023-25", "2026"]:
    xs = [r for r in NARR if era(r) == e]
    c = sum(len(CONTR.findall(" ".join(r["_merged"]))) for r in xs)
    w = sum(r["language"]["n_words"] for r in xs)
    P(f"    {e}: {c}/{w} = {100*c/w:.2f}/100w")
P(f"  distinct forms: {dict(Counter(t[1].lower() for t in toks))}")
# old broad regex to explain 82 vs 79
OLD = re.compile(r"\b\w+(?:n't|'re|'ll|'ve|'d|'m)\b|\b(?:it|that|there|he|she|what|who|where|here)'s\b|\bgonna\b|\bwanna\b|\bkinda\b|\bsorta\b", re.I)
old_toks = []
for r in NARR: old_toks += [(r["id"], m.group(0)) for m in OLD.finditer(" ".join(r["_merged"]))]
extra = Counter(t[1].lower() for t in old_toks) - Counter(t[1].lower() for t in toks)
P(f"  old broad regex total={len(old_toks)}; forms counted by old regex but not published list: {dict(extra)}")
P(f"  old regex forms in published list? tokens in published list: {len(toks)}; old={len(old_toks)}")

# ---------------------------------------------------------------- ours script
P("\n=== OURS SCRIPT (script.json v1) ===")
PB = json.load(open(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill\script.json", encoding="utf-8"))
osents = []
for l in PB["lines"]:
    for s in re.split(r"(?<=[.!?])\s+", l["text"].strip()):
        osents.append((l["id"], s))
allt = " ".join(l["text"] for l in PB["lines"])
oc = CONTR.findall(allt)
n_ow = len(re.findall(r"[A-Za-z0-9']+", allt))
P(f"  words={n_ow} sentences={len(osents)} contractions={len(oc)} {oc} ({100*len(oc)/n_ow:.2f}/100w)")
def widx(pred):
    return [i+1 for i, (lid, s) in enumerate(osents) if pred(lid, s)]
core_wv = widx(lambda lid, s: (lid == "L6") or (lid == "L7") or (lid == "L8") or (lid == "L9") or (lid == "L10" and s.startswith("This month")))
incl_wv = widx(lambda lid, s: (lid == "L2") or (lid == "L5" and s.startswith("It spreads")) or (lid in ("L6", "L7", "L8", "L9")) or (lid == "L10" and s.startswith("This month")))
def wsum(idxs): return sum(len(re.findall(r"[A-Za-z0-9']+", osents[i-1][1])) for i in idxs)
P(f"  CORE written-voice: sentences {core_wv} n={len(core_wv)}/20 words={wsum(core_wv)}/185 = {100*wsum(core_wv)/185:.1f}%")
P(f"  INCLUSIVE (+s3 L2, s8 L5): sentences {incl_wv} n={len(incl_wv)}/20 words={wsum(incl_wv)}/185 = {100*wsum(incl_wv)/185:.1f}%")
P(f"  turn-free run s7-s18: 12 sentences, words={wsum(list(range(7,19)))}/185 = {100*wsum(list(range(7,19)))/185:.1f}%")
CORE_OS = re.compile(r"^(but|so|then|now|you see|well|because)\b", re.I)
P(f"  sentences with core turn initial: {widx(lambda lid, s: bool(CORE_OS.match(s.strip())))}")
P(f"  L5 first-sentence? L5 middle sentence 'It spreads...' sentence index s8 = confirmed; L2 s3")

# ---------------------------------------------------------------- Wilson CIs for main shares
P("\n=== WILSON 95% CIs FOR MAIN SHARES (n=55 narrated; 1 untranscribed/unknown in denominator note) ===")
shares = {
    "statement/action opener": 37, "If/When opener": 9, "You/Your opener": 4, "Have you ever opener": 3, "question opener": 1, "Imagine opener": 1,
    "any core turn": 41, "sentence-initial But": 26, "sentence-initial So": 17, "sentence-initial Then": 12, "sentence-initial Now": 8, "sentence-initial You see": 8, "sentence-initial Well": 5, "sentence-initial Because": 2,
    "any 'but' anywhere": 38, "any you/your": 29, "zero you/your": 26, "any digit number": 31, "any digit or number word": 38,
    "final sentence core-turn opener": n_core, "final sentence connective opener (core+And+Until)": n_broad, "final sentence any connective": n_ext,
    "contractions present": len(set(t[0] for t in toks)), "called/known as/translates to": 9, "any 3-gram repeat": 20,
}
for k, kk in shares.items():
    lo, hi = wilson(kk, 55)
    P(f"  {k:46s} {kk:2d}/55 = {100*kk/55:5.1f}%  CI95 [{100*lo:4.1f}, {100*hi:4.1f}]%")
P("\nnote: with the 1 untranscribed clip counted as unknown, shares over 56 would be k/56 with k plus an unknown cell (do not merge).")

OUT.write_text("\n".join(lines), encoding="utf-8")
print("\nwrote", OUT)
