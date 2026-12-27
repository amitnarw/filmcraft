"""Independent recomputation for AUDITOR A (round 1). Own code, no study scripts imported."""
import json, re, glob, os, statistics as st
import math

ROOT = r"C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-24-reference-study"
ZACK = sorted(glob.glob(os.path.join(ROOT, "data", "zack", "*.json")))
VER = sorted(glob.glob(os.path.join(ROOT, "data", "ver", "*.json")))

ABBR = {"mr", "mrs", "ms", "dr", "st", "mt", "jr", "sr", "vs", "etc", "inc", "no", "u.s", "u.s.", "a.m", "p.m", "e.g", "i.e", "ave", "blvd", "approx", "ft", "oz", "lb", "lbs", "kg", "km", "cm", "mm", "gen", "capt", "sgt", "col", "lt", "gov", "sen", "rep", "rev", "prof", "dept", "est", "fig", "vol", "jan", "feb", "mar", "apr", "jun", "jul", "aug", "sep", "sept", "oct", "nov", "dec", "dc", "u.k", "u.k.", "s", "s."}

def pct(xs, q):
    xs = sorted(xs)
    if not xs: return None
    if len(xs) == 1: return xs[0]
    h = (len(xs) - 1) * q
    lo = int(math.floor(h)); hi = int(math.ceil(h))
    return xs[lo] + (xs[hi] - xs[lo]) * (h - lo)

def med(xs): return pct(xs, 0.5)

def wc(s):
    return len(re.findall(r"[A-Za-z0-9']+", s))

def split_words(s):
    return re.findall(r"[A-Za-z0-9']+", s)

def sentences_merged(d):
    sents = list(d["language"]["sentences"])
    raw = list(sents)
    out = []
    for s in sents:
        s = s.strip()
        if not s: continue
        if out:
            prev = out[-1]
            last_tok = re.findall(r"[A-Za-z0-9.'\u2019]+", prev)
            lastword = last_tok[-1].lower().rstrip(".") if last_tok else ""
            next_first = re.match(r"\s*([A-Za-z'])", s)
            nf = next_first.group(1) if next_first else ""
            ends_term = prev.rstrip().endswith((".", "?", "!"))
            prev_last_raw = last_tok[-1].lower() if last_tok else ""
            merge = False
            if not ends_term:
                merge = True
            elif prev_last_raw in ABBR or prev_last_raw.rstrip(".") in ABBR:
                merge = True
            elif nf.islower():
                merge = True
            if merge:
                out[-1] = prev + " " + s
            else:
                out.append(s)
        else:
            out.append(s)
    return out, raw

# Windows-1252 safe fallback irrelevant
def main():
    recs = []
    for p in ZACK:
        d = json.load(open(p, encoding="utf-8"))
        vid = d["id"]
        up = d.get("upload_date", "")
        yr = int(up[:4]) if up else None
        L = d["language"]
        A = d["audio"]
        V = d["video"]
        merged, raw = sentences_merged(d)
        # word timings for sentence ends
        wt = A.get("word_timings", [])
        words_txt = [w["word"] for w in wt]
        # align raw sentence word counts to wt
        counts = L.get("sentence_word_counts", [])
        # merged sentence word counts via own tokenizer
        mcounts = [wc(s) for s in merged]
        # compute end time of merged sentences by accumulating word timings count
        ends = []
        idx = 0
        for c in mcounts:
            # count tokens in wt with regex
            got = 0; last_end = None
            while idx < len(wt) and got < c:
                tok = re.findall(r"[A-Za-z0-9']+", wt[idx]["word"])
                got += max(1, len(tok)) if wt[idx]["word"].strip() else 0
                last_end = wt[idx]["end"]
                idx += 1
            # in case got overshoots (rare), fine
            ends.append(last_end if last_end is not None else (ends[-1] if ends else 0))
        recs.append(dict(id=vid, year=yr, up=up, dur=V["duration_s"], adur=A["duration_s"],
                         span=A["speech_span_s"], nwords=L["n_words"], raw=raw, merged=merged,
                         mcounts=mcounts, ends=ends, words_txt=words_txt, wt=wt, L=L, A=A, V=V,
                         views=d["view_count"]))
    n = len(recs)
    print("n zack", n)
    from collections import Counter
    print("years", sorted(Counter(r["year"] for r in recs).items()))
    print("raw sentence counts sum", sum(len(r["raw"]) for r in recs), "merged sum", sum(len(r["merged"]) for r in recs))
    print("raw sentences narrated(55) sum", sum(len(r["raw"]) for r in recs if r["id"] != "fRB508Qj3eQ"))

    # opener classification own
    def opener(r):
        s = r["raw"][0].strip() if r["raw"] else ""
        # fix known ASR splits only by using merged first sentence
        s = r["merged"][0].strip()
        low = s.lower()
        w1 = split_words(s)[0].lower() if split_words(s) else ""
        if low.startswith("have you ever"): return "have you ever"
        if w1 == "imagine": return "imagine"
        if w1 in ("if", "when"): return "if/when"
        if w1 in ("you", "your", "you're"): return "you"
        if s.endswith("?"): return "question"
        return "statement"
    oc = Counter(opener(r) for r in recs)
    print("openers", dict(oc))
    # era x opener
    for era, ys in [("2022",[2022]),("2023-25",[2023,2024,2025]),("2026",[2026])]:
        sub = [r for r in recs if r["year"] in ys]
        print(" era", era, len(sub), dict(Counter(opener(r) for r in sub)))

    # Narrated = excludes fRB508Qj3eQ
    S = "fRB508Qj3eQ"
    narrated = [r for r in recs if r["id"] != S]
    print("\n-- narrated n", len(narrated))
    # durations, words
    print("dur median/p10/p90", med([r["dur"] for r in recs]), pct([r["dur"] for r in recs], .1), pct([r["dur"] for r in recs], .9))
    print("words median/p10/p90 (all56)", med([r["nwords"] for r in recs]), pct([r["nwords"] for r in recs], .1), pct([r["nwords"] for r in recs], .9))
    print("words median described 55", med([r["nwords"] for r in narrated]))
    wps_all = [r["nwords"]/r["span"] for r in recs]
    print("wps med/p10/p90 all56", med(wps_all), pct(wps_all,.1), pct(wps_all,.9))
    # sentence stats merged 55 narrated
    all_lens = [wc(s) for r in narrated for s in r["merged"]]
    print("\nsentence merged 55: n", len(all_lens), "mean", round(sum(all_lens)/len(all_lens),3), "median", med(all_lens), "sd", round(st.pstdev(all_lens),2), "sd_sample", round(st.stdev(all_lens),2))
    print(" p10", pct(all_lens,.1), "p25", pct(all_lens,.25), "p75", pct(all_lens,.75), "p90", pct(all_lens,.9), "max", max(all_lens))
    print(" <=5", sum(x<=5 for x in all_lens), round(100*sum(x<=5 for x in all_lens)/len(all_lens),1))
    print(" <=10", sum(x<=10 for x in all_lens), round(100*sum(x<=10 for x in all_lens)/len(all_lens),1))
    print(" 11-15", sum(11<=x<=15 for x in all_lens), " 16-20", sum(16<=x<=20 for x in all_lens), " 21-25", sum(21<=x<=25 for x in all_lens), " 26-30", sum(26<=x<=30 for x in all_lens), " 31+", sum(x>=31 for x in all_lens))
    print(" >20", round(100*sum(x>20 for x in all_lens)/len(all_lens),1), " >24", round(100*sum(x>24 for x in all_lens)/len(all_lens),1))
    for label, ys in [("2022",[2022]),("2023-25",[2023,2024,2025]),("2026",[2026])]:
        sub = [r for r in narrated if r["year"] in ys]
        lens = [wc(s) for r in sub for s in r["merged"]]
        print(f" {label} n={len(sub)} sents={len(lens)} mean={sum(lens)/len(lens):.2f} med={med(lens)} sd={st.pstdev(lens):.2f} p10={pct(lens,.1)} p90={pct(lens,.9)} >20={100*sum(x>20 for x in lens)/len(lens):.1f}% <=10={100*sum(x<=10 for x in lens)/len(lens):.1f}% <=5={100*sum(x<=5 for x in lens)/len(lens):.1f}%")
    # raw aggregate sentence counts
    raw_lens = [wc(s) for r in recs for s in r["raw"]]
    print(" raw all56: n", len(raw_lens), "mean", round(sum(raw_lens)/len(raw_lens),2), "median", med(raw_lens))
    # per clip sentence count median
    sc = [len(r["merged"]) for r in narrated]
    print(" per-clip sentences median/mean/range", med(sc), round(sum(sc)/len(sc),2), min(sc), max(sc))

    # First sentence end times and percentages
    def s1end(r):
        # use end of first merged sentence via word timing accumulated
        c = r["mcounts"][0]
        idx=0; got=0; last=None
        while idx < len(r["wt"]) and got < c:
            toks = re.findall(r"[A-Za-z0-9']+", r["wt"][idx]["word"])
            got += max(1,len(toks)) if r["wt"][idx]["word"].strip() else 0
            last = r["wt"][idx]["end"]; idx += 1
        return last
    s1 = [(r, s1end(r)) for r in narrated]
    vals = [v for _,v in s1 if v is not None]
    print("\nS1 end median/p10/p90 (55)", med(vals), pct(vals,.1), pct(vals,.9))
    pcts = [v/r["dur"]*100 for r,v in s1 if v is not None]
    print("S1 end % median/p10/p90", med(pcts), pct(pcts,.1), pct(pcts,.9))
    for label, ys in [("2022",[2022]),("2023-25",[2023,2024,2025]),("2026",[2026])]:
        sub = [(r,v) for r,v in s1 if r["year"] in ys and v is not None]
        print(f" {label} n={len(sub)} s1end med={med([v for _,v in sub]):.2f} p10={pct([v for _,v in sub],.1):.2f} p90={pct([v for _,v in sub],.9):.2f} pct={med([v/r['dur']*100 for r,v in sub]):.1f}")
    # speech start
    starts = [r["A"]["word_timings"][0]["start"] if r["A"].get("word_timings") else None for r in narrated]
    late = [(r["id"], r["A"]["word_timings"][0]["start"]) for r in narrated if r["A"]["word_timings"] and r["A"]["word_timings"][0]["start"] > 0.05]
    print("late speech starts (>0.05s):", late, "count start<=0.05:", sum(1 for r in narrated if r["A"]["word_timings"] and r["A"]["word_timings"][0]["start"]<=0.05))
    # first sentence length
    fl = [r["mcounts"][0] for r in narrated]
    print("first sent words median", med(fl), "mean", round(sum(fl)/len(fl),2), "p10", pct(fl,.1), "p90", pct(fl,.9), "max", max(fl))

    # turns
    CORE = {"but", "so", "then", "now", "well", "because"}
    def sentences_with_words(d_merged):
        return [(s, split_words(s)) for s in d_merged]
    def is_core_start(ws):
        if not ws: return None
        w1 = ws[0].lower()
        if w1 in CORE: return w1
        if len(ws) >= 2 and w1 == "you" and ws[1].lower() == "see": return "you see"
        return None
    core_vids = 0; core_total = 0; first_land = []; first_pct = []
    any_but = 0; init_but = 0; init_but_first=[]; marker_vids=Counter(); marker_occ=Counter()
    per_clip_counts = []
    marker_first = {k:[] for k in ["but","so","then","now","you see","well","because"]}
    all_core_pos = []
    for r in narrated:
        sw = sentences_with_words(r["merged"])
        cnt = 0; first = None
        for i,(s,ws) in enumerate(sw):
            if i == 0: continue
            m = is_core_start(ws)
            if m:
                cnt += 1
                marker_vids[m]+=1; marker_occ[m]+=1
                t = r["ends"][i] if i < len(r["ends"]) else None
                # first landing: start time of sentence = end of previous sentence (approx)
                start = r["ends"][i-1] if i-1 < len(r["ends"]) else 0
                marker_first[m].append((start, start/r["dur"]*100))
                if first is None:
                    first = (m, start, start/r["dur"]*100, i)
                all_core_pos.append(start/r["dur"]*100)
        per_clip_counts.append(cnt)
        if cnt: core_vids += 1
        if first:
            first_land.append(first[1]); first_pct.append(first[2])
        # any but
        toks = [w.lower() for w in r["words_txt"]]
        if "but" in toks: any_but += 1
        if any(is_core_start(ws)=="but" for s,ws in sw[1:]): init_but += 1
    print("\nTURNS: videos with >=1 core", core_vids, "/55", "total core", sum(per_clip_counts))
    print(" per-clip distribution", sorted(Counter(per_clip_counts).items()), "median", med(per_clip_counts))
    print(" first core landing median/p10/p90 s", round(med(first_land),2), round(pct(first_land,.1),2), round(pct(first_land,.9),2), " %:", round(med(first_pct),1), round(pct(first_pct,.1),1), round(pct(first_pct,.9),1))
    print(" marker vids", dict(marker_vids), "occ", dict(marker_occ))
    for k,v in marker_first.items():
        if v:
            print("  ", k, "n", len(v), "first med s", round(med([a for a,b in v]),2), "med%", round(med([b for a,b in v]),1))
    print(" all core turn positions %: p10/med/p90", round(pct(all_core_pos,.1),1), round(med(all_core_pos),1), round(pct(all_core_pos,.9),1))
    print(" any 'but' anywhere videos", any_but, "init But videos", init_but)
    # 2026
    for label, ys in [("2022",[2022]),("2023-25",[2023,2024,2025]),("2026",[2026])]:
        sub = [r for r in narrated if r["year"] in ys]
        cv=0; tot=0; sents_total=0; init_core_sents=0; vids_turn=0; counts=[]
        for r in sub:
            sw = sentences_with_words(r["merged"]); sents_total += len(sw)
            cnt=sum(1 for i,(s,ws) in enumerate(sw) if i>0 and is_core_start(ws))
            init_core_sents += cnt
            counts.append(cnt); tot += cnt; cv += 1 if cnt else 0
        print(f" era {label} n={len(sub)} vids>=1 {cv} total {tot} avg/clip {tot/len(sub):.2f} pct sents starting core {100*init_core_sents/sents_total:.1f} (excluding s1)")

    # digit numbers + number words
    NUMW = {"two","three","four","five","six","seven","eight","nine","ten","eleven","twelve","thirteen","fourteen","fifteen","sixteen","seventeen","eighteen","nineteen","twenty","thirty","forty","fifty","sixty","seventy","eighty","ninety","hundred","thousand","million","billion","trillion","half","dozen","couple"}
    digit_re = re.compile(r"^\$?\d[\d,]*(\.\d+)?%?$")
    vids_digit = 0; digit_tokens_total = 0; vids_anynum=0; numword_total=0
    num_sents = 0; num_sent_exactly1 = 0; num_sent_2 = 0; num_sent_3plus = 0
    final_digit = 0; s1_digit = 0
    digit_half = [0,0]
    for r in narrated:
        # digit tokens in full text
        toks = re.findall(r"\$?\d[\d,]*(?:\.\d+)?%?", r["L"]["full_text"])
        digit_tokens_total += len(toks)
        if toks: vids_digit += 1
        nw = [w.lower() for w in split_words(r["L"]["full_text"]) if w.lower() in NUMW and w.lower() != "one"]
        numword_total += len(nw)
        if toks or nw: vids_anynum += 1
        nw_counts = []
        for i,s in enumerate(r["merged"]):
            dt = re.findall(r"\$?\d[\d,]*(?:\.\d+)?%?", s)
            nw_counts.append(len(dt))
            if dt:
                num_sents += 1
                if i == 0: s1_digit += 1
                if i == len(r["merged"])-1: final_digit += 1
                if len(dt)==1: num_sent_exactly1 += 1
                elif len(dt)==2: num_sent_2 += 1
                else: num_sent_3plus += 1
        # first half vs second half by token
        half = len(toks)//2
    print("\nNUMBERS: digit vids", vids_digit, "tokens", digit_tokens_total, "numword tokens(excl one)", numword_total, "vids any", vids_anynum)
    print(" sentences with digit", num_sents, "exactly1", num_sent_exactly1, "2", num_sent_2, "3+", num_sent_3plus, "s1 digit", s1_digit, "final digit", final_digit)

    # final sentence
    fin_words = []; fin_start=[]; fin_pct=[]; tail=[]; fin_turn=0; fin_content_echo=0; final_q=0
    SW = {"a","an","the","and","or","but","so","if","when","of","to","in","on","for","with","at","by","from","as","that","this","it","its","is","was","were","are","be","been","had","has","have","he","she","they","them","their","his","her","you","your","we","our","i","me","my","not","no","do","did","does","will","would","could","can","up","out","into","about","over","after","before","while","which","who","than","then","there","here","one","just","also","very","more","most","all","some","any","only","when","what","how","why","where"}
    for r in narrated:
        s = r["merged"][-1]
        fw = wc(s); fin_words.append(fw)
        n = len(r["merged"])
        start = r["ends"][n-2] if n>=2 else 0
        fin_start.append(start); fin_pct.append(start/r["dur"]*100)
        lastend = r["ends"][-1] if r["ends"] else r["dur"]
        tail.append(max(0, r["dur"]-lastend))
        ws = split_words(s)
        if is_core_start(ws) or (ws and ws[0].lower()=="and"): fin_turn += 1
        if s.strip().endswith("?"): final_q += 1
        c1 = {w.lower() for w in split_words(r["merged"][0]) if len(w)>3 and w.lower() not in SW}
        cf = {w.lower() for w in ws if len(w)>3 and w.lower() not in SW}
        if c1 & cf: fin_content_echo += 1
    print("\nFINAL SENTENCE: words med", med(fin_words), "mean", round(sum(fin_words)/len(fin_words),2))
    print(" start med s", round(med(fin_start),2), "pct med", round(med(fin_pct),1), "p10", round(pct(fin_pct,.1),1), "p90", round(pct(fin_pct,.9),1))
    print(" tail med", round(med(tail),2), "p10", round(pct(tail,.1),2), "p90", round(pct(tail,.9),2), "max", round(max(tail),2))
    print(" final turn-word (incl And)", fin_turn, "final q", final_q, "content word overlap(simple)", fin_content_echo)

    # contractions
    CONTR = re.compile(r"\b\w+(?:n't|'re|'ve|'ll|'d|'m|'s)\b|\b(?:gonna|wanna|kinda|sorta)\b", re.I)
    # 's is ambiguous possessive; count only common contractions
    CONTR2 = re.compile(r"\b(?:i'm|i've|i'll|i'd|you're|you've|you'll|you'd|he's|she's|it's|that's|there's|what's|who's|where's|here's|let's|we're|we've|we'll|we'd|they're|they've|they'll|they'd|isn't|aren't|wasn't|weren't|don't|doesn't|didn't|won't|wouldn't|can't|couldn't|shouldn't|hasn't|haven't|hadn't|ain't|gonna|wanna|kinda|sorta)\b", re.I)
    ctot=0; cvids=0
    for r in narrated:
        m = CONTR2.findall(r["L"]["full_text"])
        ctot += len(m)
        if m: cvids += 1
    totwords = sum(r["nwords"] for r in narrated)
    print("\nCONTRACTIONS", ctot, "in words", totwords, "per100", round(ctot/totwords*100,2), "vids", cvids)
    # you/your etc
    for name, pat in [("you/your", r"\b(?:you|your|you're|you've|you'll|you'd|yours)\b"), ("they/their/them", r"\b(?:they|their|them|they're|they've|they'll|they'd)\b"), ("I/me/my", r"\b(?:i|me|my|i'm|i've|i'll|i'd|mine)\b"), ("we/our/us", r"\b(?:we|our|us|we're|we've|we'll|we'd)\b")]:
        tot=0; vids=0
        for r in narrated:
            m = re.findall(pat, r["L"]["full_text"], flags=re.I)
            tot += len(m); vids += 1 if m else 0
        print(f" {name}: total {tot} per100w {tot/totwords*100:.2f} vids {vids}")

    # output ver summary too
    vers = []
    for p in VER:
        d = json.load(open(p, encoding="utf-8"))
        vers.append(d)
    print("\nVER n", len(vers))
    print("ver keys", list(vers[0].keys()))
    print("ver audio keys", list(vers[0]["audio"].keys()))

    # compare aggregate.json values vs recomputed quantiles from raw jsons for core numeric fields
    agg = json.load(open(os.path.join(ROOT,"data","aggregate.json"),encoding="utf-8"))
    print("\n--- aggregate check (zack) ---")
    for k,field in [("duration_s", lambda d: d["video"]["duration_s"]), ("words", lambda d: d["language"]["n_words"]), ("wps", lambda d: d["audio"]["words_per_s"]),
                    ("avg_sentence_words", lambda d: d["language"]["avg_sentence_words"]), ("f0_median_hz", lambda d: d["audio"]["f0_median_hz"]),
                    ("f0_range_st", lambda d: d["audio"]["f0_range_p10_p90_st"]), ("f0_std_st", lambda d: d["audio"]["f0_std_st"]),
                    ("rms_dynamic_db", lambda d: d["audio"]["rms_dynamic_db"]), ("pause_rate_per_s", lambda d: (d["audio"]["pauses"]["count_ge_0.25"]+d["audio"]["pauses"]["count_ge_0.50"])/d["audio"]["speech_span_s"]),
                    ("cuts_per_min", lambda d: d["video"]["cuts_per_min"]), ("median_shot_s", lambda d: d["video"]["median_shot_s"]),
                    ("motion_mean_px", lambda d: d["video"]["motion_mean_px"]), ("brightness", lambda d: d["video"]["brightness_mean"]),
                    ("contrast", lambda d: d["video"]["contrast_mean"]), ("saturation", lambda d: d["video"]["saturation_mean"]), ("colorfulness", lambda d: d["video"]["colorfulness_mean"]),
                    ("edge_density", lambda d: d["video"]["edge_density_mean"])]:
        allv = []
        for p in ZACK:
            d = json.load(open(p, encoding="utf-8"))
            try:
                v = field(d)
                if v is not None: allv.append(v)
            except Exception as e:
                pass
        am = agg["zack"].get(k, {})
        print(f" {k}: raw n={len(allv)} med={med(allv):.3f} p10={pct(allv,.1):.3f} p90={pct(allv,.9):.3f} | agg med={am.get('median')} p10={am.get('p10')} p90={am.get('p90')}")

    # Ver aggregate check
    print("\n--- aggregate check (ver) ---")
    for k,field in [("duration_s", lambda d: d["video"]["duration_s"]), ("words", lambda d: d["language"]["n_words"]), ("wps", lambda d: d["audio"]["words_per_s"]),
                    ("f0_median_hz", lambda d: d["audio"]["f0_median_hz"]), ("f0_range_st", lambda d: d["audio"]["f0_range_p10_p90_st"]),
                    ("rms_dynamic_db", lambda d: d["audio"]["rms_dynamic_db"]),
                    ("pause_rate_per_s", lambda d: (d["audio"]["pauses"]["count_ge_0.25"]+d["audio"]["pauses"]["count_ge_0.50"])/d["audio"]["speech_span_s"]),
                    ("cuts_per_min", lambda d: d["video"]["cuts_per_min"]), ("median_shot_s", lambda d: d["video"]["median_shot_s"]),
                    ("motion_mean_px", lambda d: d["video"]["motion_mean_px"])]:
        allv=[]
        for d in vers:
            try:
                v=field(d)
                if v is not None: allv.append(v)
            except Exception: pass
        am = agg["ver"].get(k, {})
        print(f" {k}: raw n={len(allv)} med={med(allv):.3f} p10={pct(allv,.1):.3f} p90={pct(allv,.9):.3f} | agg med={am.get('median')} p10={am.get('p10')} p90={am.get('p90')}")

if __name__ == "__main__":
    main()
