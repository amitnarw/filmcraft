#!/usr/bin/env python3
"""S2: era/format split, pause structure, sentence-final contours, speech density
and emphasis analysis of the 56 Zack reference records (JSON only)."""
import json, math, re, sys
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
OUT.mkdir(parents=True, exist_ok=True)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

EXCLUDE = {"fRB508Qj3eQ"}          # silent craft short; Whisper hallucination
SPECIAL = {"u0SlTUkF8bs"}          # The Christmas Truce: 126 s long-form special


def st(a, b):
    if not a or not b or a <= 0 or b <= 0:
        return None
    return 12.0 * math.log2(a / b)


def pct(xs, q):
    xs = [x for x in xs if x is not None and not (isinstance(x, float) and math.isnan(x))]
    return float(np.percentile(xs, q)) if xs else None


def summ(xs, nd=2):
    xs = [x for x in xs if x is not None and not (isinstance(x, float) and math.isnan(x))]
    if not xs:
        return None
    return {"n": len(xs), "p10": round(pct(xs, 10), nd), "median": round(float(np.median(xs)), nd),
            "mean": round(float(np.mean(xs)), nd), "p90": round(pct(xs, 90), nd),
            "min": round(float(min(xs)), nd), "max": round(float(max(xs)), nd)}


NUM_WORDS = set("""zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen
fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred
thousand million billion trillion percent dollars dollar cents half twice double dozen pair couple""".split())
NEG = set("""not no never nothing nobody none nowhere cannot can't can’t don't don’t doesn't doesn’t didn't didn’t
won't won’t wouldn't wouldn’t couldn't couldn’t shouldn't shouldn’t isn't isn’t aren't aren’t wasn't wasn’t
weren't weren’t ain't without nor""".split())
YOU = set("""you your you're you’re you'll you’ll you've you’ve you'd you’d yourself yourselves yours""".split())
OTHER_PRON = set("""he she it they them their his her we us our i me my mine him himself herself itself themselves
themselves this that these those""".split())
FUNC = set("""a an the of to in on at for with and or but so if when while as by from than then that this these those
is are was were be been being am do does did have has had will would can could should may might must just very
really about into over up out off there here what which who whom whose how why""".split())
# rough verb/adjective/adverb lists are tiny; nltk POS is used instead when available
try:
    import nltk
    from nltk import pos_tag
    from nltk.corpus import stopwords  # noqa
    pos_tag(["test"])
    HAS_POS = True
except Exception:
    HAS_POS = False


def clean(w):
    return re.sub(r"^[^A-Za-z0-9']+|[^A-Za-z0-9']+$", "", w).lower().replace("’", "'")


def is_number(tok, raw):
    c = clean(tok)
    if re.search(r"\d", raw):
        return True
    if c in NUM_WORDS:
        return True
    return False


def word_class(raw, pos=None):
    c = clean(raw)
    if not c:
        return "other"
    if is_number(c, raw):
        return "number"
    if c in NEG:
        return "negation"
    if c in YOU:
        return "you/your"
    if c in OTHER_PRON:
        return "other_pronoun"
    if c in FUNC:
        return "function"
    if pos:
        if pos.startswith("NN"):
            return "noun"
        if pos.startswith("VB"):
            return "verb"
        if pos.startswith("JJ"):
            return "adjective"
        if pos.startswith("RB"):
            return "adverb"
    return "other_content"


def sentence_end(tok):
    return bool(re.search(r"[.!?][\"')\]]?$", tok))


def split_sentences(wt):
    sents, cur = [], []
    for i, w in enumerate(wt):
        cur.append(i)
        if sentence_end(w["word"]):
            sents.append(cur)
            cur = []
    if cur:
        sents.append(cur)
    return sents


def classify_sentence(text):
    t = text.strip()
    if t.endswith("?"):
        return "question"
    if re.search(r"\d", t) or any(is_number(tok, tok) for tok in t.split()):
        return "number"
    return "statement"


def f0_in(f0s, t0, step, a, b):
    vals = []
    for i, v in enumerate(f0s):
        if v is None:
            continue
        t = t0 + i * step
        if a <= t <= b:
            vals.append(v)
    return vals


recs = []
for p in sorted((ROOT / "data" / "zack").glob("*.json")):
    r = json.loads(p.read_text(encoding="utf-8"))
    r["_id"] = p.stem
    recs.append(r)

rows = []
segments_all = []
pauses_all = []
word_rows = []
sentence_rows = []
for r in recs:
    vid = r["_id"]
    if vid in EXCLUDE:
        continue
    a, L, V = r["audio"], r["language"], r["video"]
    ud = r.get("upload_date") or ""
    year = int(ud[:4]) if len(ud) >= 4 else 0
    era = str(year)
    wt = a["word_timings"]
    sents = split_sentences(wt)
    span = a["speech_span_s"] or 0
    dur = V["duration_s"] or a["duration_s"] or 1
    pauses = a["pauses"]
    gaps = pauses.get("top", [])
    long_gaps = pauses.get("longest", [])
    p12 = [g for g in gaps if g["dur"] >= 0.12]
    p25 = [g for g in gaps if g["dur"] >= 0.25]
    p50 = [g for g in gaps if g["dur"] >= 0.50]
    mid12 = [g for g in p12 if g.get("mid_sentence")]
    mid25 = [g for g in p25 if g.get("mid_sentence")]
    bnd12 = [g for g in p12 if not g.get("mid_sentence")]
    bnd25 = [g for g in p25 if not g.get("mid_sentence")]
    all_gap_durs = [g["dur"] for g in p25]
    longest = long_gaps[0] if long_gaps else None
    # boundary pauses (from sentence ends) vs sentence count
    n_sent = len(sents)
    n_boundary_gaps = max(0, n_sent - 1)
    row = {
        "id": vid, "upload_date": ud, "year": year, "era": era,
        "title": r.get("title", ""), "views": r.get("view_count"),
        "duration_s": round(dur, 2), "speech_span_s": span,
        "speech_density": round(span / dur, 3) if dur else None,
        "words": L["n_words"], "wps": a["words_per_s"],
        "avg_sentence_words": L["avg_sentence_words"], "n_sent": n_sent,
        "avg_word_dur_s": round(span / L["n_words"], 3) if L["n_words"] else None,
        "f0_median_hz": a["f0_median_hz"], "f0_p10_hz": a["f0_p10_hz"], "f0_p90_hz": a["f0_p90_hz"],
        "f0_range_st": a["f0_range_p10_p90_st"], "f0_std_st": a["f0_std_st"],
        "rms_dynamic_db": a["rms_dynamic_db"],
        "n_p12": pauses["count_ge_0.12"], "n_p25": pauses["count_ge_0.25"],
        "n_p50": pauses["count_ge_0.50"], "n_p80": pauses["count_ge_0.80"],
        "pause_rate_p25_per_s": round(pauses["count_ge_0.25"] / span, 3) if span else None,
        "pause_rate_p12_per_s": round(pauses["count_ge_0.12"] / span, 3) if span else None,
        "pause_rate_p25_per_min": round(60 * pauses["count_ge_0.25"] / span, 1) if span else None,
        "pause_mean_s": pauses["mean_s"], "pause_max_s": pauses["max_s"],
        "pause_med_p25_s": round(float(np.median(all_gap_durs)), 2) if all_gap_durs else None,
        "mid_p12": len(mid12), "bnd_p12": len(bnd12), "mid_p25": len(mid25), "bnd_p25": len(bnd25),
        "mid_p25_share": round(len(mid25) / len(p25), 2) if p25 else None,
        "mid_rate_p25_per_s": round(len(mid25) / span, 3) if span else None,
        "longest_pause_s": longest["dur"] if longest else None,
        "longest_pause_after": longest["after"] if longest else None,
        "longest_pause_mid": longest.get("mid_sentence") if longest else None,
        "longest_pause_frac": round(longest["after_t"] / span, 2) if (longest and "after_t" in longest and span) else None,
        "special": vid in SPECIAL,
    }
    rows.append(row)
    for g in p12:
        pauses_all.append({"id": vid, "year": year, **g})
    # segments provenance
    for s in a["segments"]:
        segments_all.append({"id": vid, "year": year, "text": s["text"], "n_words": s["n_words"],
                             "wps": s["wps"], "f0_end_delta_st": s["f0_end_delta_st"],
                             "f0_median_hz": s["f0_median_hz"]})
    # sentence contours from word timings + f0 series
    f0s = a.get("f0_series_hz") or []
    t0 = a.get("f0_series_start_s") or 0
    step = a.get("f0_series_step_s") or 0.128
    for si, wi in enumerate(sents):
        words = [wt[i]["word"] for i in wi]
        text = " ".join(words)
        s0, s1 = wt[wi[0]]["start"], wt[wi[-1]]["end"]
        last = wt[wi[-1]]
        prev = wt[wi[-2]] if len(wi) >= 2 else None
        sv = f0_in(f0s, t0, step, s0, s1)
        body = f0_in(f0s, t0, step, s0, max(s0, last["start"] - 0.02))
        lastv = f0_in(f0s, t0, step, last["start"], last["end"])
        prevv = f0_in(f0s, t0, step, prev["start"], prev["end"]) if prev else []
        k = max(1, int(len(sv) * 0.25))
        d25 = st(float(np.median(sv[-k:])), float(np.median(sv[:-k]))) if len(sv) > k else None
        dlw = st(float(np.median(lastv)), float(np.median(body))) if (len(lastv) >= 1 and len(body) >= 2) else None
        dprev = st(float(np.median(lastv)), float(np.median(prevv))) if (len(lastv) >= 1 and len(prevv) >= 1) else None
        dmed = st(float(np.median(lastv)), float(np.median(sv))) if (len(lastv) >= 1 and len(sv) >= 3) else None
        # duration of final word vs mean word dur in sentence
        wdurs = [wt[i]["dur"] for i in wi]
        sent = {
            "id": vid, "year": year, "sent_idx": si, "n_sent": n_sent, "text": text,
            "type": classify_sentence(text), "n_words": len(wi),
            "start": round(s0, 2), "end": round(s1, 2),
            "end_delta_lastword_st": round(dlw, 2) if dlw is not None else None,
            "end_delta_25_st": round(d25, 2) if d25 is not None else None,
            "last_vs_prev_word_st": round(dprev, 2) if dprev is not None else None,
            "last_vs_sentence_med_st": round(dmed, 2) if dmed is not None else None,
            "final_word_dur_s": last["dur"],
            "mean_word_dur_s": round(float(np.mean(wdurs)), 3),
            "final_word_lengthening": round(last["dur"] / float(np.mean(wdurs)), 2) if wdurs else None,
            "gap_after_s": round(wt[wi[-1] + 1]["start"] - wt[wi[-1]]["end"], 3) if wi[-1] + 1 < len(wt) else None,
            "sentence_wps": round(len(wi) / max(s1 - s0, 1e-3), 2),
            "is_last": si == n_sent - 1,
            "f0_med_hz": round(float(np.median(sv)), 1) if len(sv) >= 3 else None,
        }
        sentence_rows.append(sent)
    # word emphasis table with POS
    sent_of = {}
    for si, wi in enumerate(sents):
        for j, i in enumerate(wi):
            sent_of[i] = (si, j, len(wi))
    for i, w in enumerate(wt):
        si, j, nw = sent_of.get(i, (None, None, None))
        word_rows.append({"id": vid, "year": year, "word": w["word"], "clean": clean(w["word"]),
                          "dur": w["dur"], "f0_st_vs_med": w.get("f0_st_vs_med"),
                          "rms_db_vs_med": w.get("rms_db_vs_med"),
                          "emphasis_score": w.get("emphasis_score"), "sent_pos": j, "sent_len": nw,
                          "rel_pos": round(j / max(1, nw - 1), 2) if (j is not None and nw and nw > 1) else None})


def era_table(key, nd=2):
    out = {}
    for era in ["2022", "2023", "2024", "2025", "2026"]:
        sub = [r for r in rows if r["era"] == era and not r["special"]]
        out[era] = {"n": len(sub), "median": round(float(np.median([r[key] for r in sub if r[key] is not None])), nd),
                    "p10": round(pct([r[key] for r in sub], 10), nd), "p90": round(pct([r[key] for r in sub], 90), nd)}
    return out


metrics = ["f0_median_hz", "f0_p10_hz", "f0_p90_hz", "f0_range_st", "f0_std_st", "wps",
           "pause_rate_p25_per_s", "pause_rate_p12_per_s", "pause_max_s", "rms_dynamic_db",
           "speech_density", "avg_word_dur_s", "avg_sentence_words", "duration_s"]
era_stats = {m: era_table(m) for m in metrics}

# headline bands: current narrator = 2026 shorts excluding special & silent, plus 2026+late2025 variant
cur = [r for r in rows if r["era"] == "2026" and not r["special"]]
cur_late = [r for r in rows if (r["era"] == "2026" or r["id"] == "u0SlTUkF8bs") and not r["special"]]
all_narr = [r for r in rows if not r["special"]]
bands = {}
for name, group in [("zack_all_narrated", all_narr), ("zack_2026", cur), ("zack_2022", [r for r in rows if r["era"] == "2022"])]:
    bands[name] = {m: summ([r[m] for r in group], 2) for m in metrics}
    bands[name]["ids"] = [r["id"] for r in group]
bands["zack_2026"]["all_rows"] = cur

# sentence contour stats
def contour_stats(sents, by="end_delta_lastword_st"):
    vals = [s[by] for s in sents if s[by] is not None]
    if not vals:
        return None
    return {"n": len(vals), "p10": round(pct(vals, 10), 2), "median": round(float(np.median(vals)), 2),
            "mean": round(float(np.mean(vals)), 2), "p90": round(pct(vals, 90), 2),
            "fall_ge_1st_pct": round(100 * sum(v <= -1 for v in vals) / len(vals), 1),
            "rise_ge_1st_pct": round(100 * sum(v >= 1 for v in vals) / len(vals), 1),
            "flat_pct": round(100 * sum(abs(v) < 1 for v in vals) / len(vals), 1),
            "fall_any_pct": round(100 * sum(v < 0 for v in vals) / len(vals), 1)}


cur_ids = {r["id"] for r in cur}
all_ids = {r["id"] for r in all_narr}
contours = {"all": {}, "2026": {}}
for label, sents in [("all", [s for s in sentence_rows if s["id"] in all_ids]),
                     ("2026", [s for s in sentence_rows if s["id"] in cur_ids])]:
    for metric in ["end_delta_lastword_st", "end_delta_25_st", "last_vs_prev_word_st", "last_vs_sentence_med_st"]:
        contours[label][metric] = {"all": contour_stats(sents, metric)}
        for t in ["statement", "question", "number"]:
            contours[label][metric][t] = contour_stats([s for s in sents if s["type"] == t], metric)
# whisper-segment contours as a cross-check
segc = {}
for label, ids in [("all", all_ids), ("2026", cur_ids)]:
    sv = [s for s in segments_all if s["id"] in ids and s["f0_end_delta_st"] is not None]
    segc[label] = {"all": contour_stats([{"x": s["f0_end_delta_st"]} for s in sv], "x"),
                   "by_type": {}}
    for t in ["statement", "question", "number"]:
        ss = [s for s in sv if classify_sentence(s["text"]) == t]
        segc[label]["by_type"][t] = contour_stats([{"x": s["f0_end_delta_st"]} for s in ss], "x")

# pause pooled
pool = [p for p in pauses_all if p["id"] in all_ids]
pool_cur = [p for p in pauses_all if p["id"] in cur_ids]
def pool_stats(ps):
    durs = [p["dur"] for p in ps]
    mid = [p for p in ps if p.get("mid_sentence")]
    bnd = [p for p in ps if not p.get("mid_sentence")]
    d25 = [p["dur"] for p in ps if p["dur"] >= 0.25]
    return {
        "n_ge_012": len(ps), "n_ge_025": len(d25),
        "share_mid_ge_012_pct": round(100 * len(mid) / len(ps), 1) if ps else None,
        "share_mid_ge_025_pct": round(100 * sum(1 for p in mid if p["dur"] >= 0.25) / len(d25), 1) if d25 else None,
        "dur_ge_012": summ(durs), "dur_mid_ge_012": summ([p["dur"] for p in mid]),
        "dur_bnd_ge_012": summ([p["dur"] for p in bnd]), "dur_ge_025": summ(d25),
        "dur_ge_050": summ([p["dur"] for p in ps if p["dur"] >= 0.5]),
        "top_mid": sorted([p for p in mid if p["dur"] >= 0.25], key=lambda x: -x["dur"])[:15],
        "top_bnd": sorted([p for p in bnd if p["dur"] >= 0.25], key=lambda x: -x["dur"])[:15],
        "after_top": Counter(p["after"].lower().strip(",.") for p in ps).most_common(20),
        "before_top": Counter(p["before"].lower().strip(",.") for p in ps).most_common(20),
    }
pause_stats = {"all": pool_stats(pool), "2026": pool_stats(pool_cur)}

# longest pause position in clip (fraction of speech span)
lpos = []
for r in rows:
    if not r["special"]:
        lp = None
        # recompute from pauses top sorted by dur
    pass

# emphasis
wr_all = [w for w in word_rows if w["id"] in all_ids and w["emphasis_score"] is not None]
wr_cur = [w for w in word_rows if w["id"] in cur_ids and w["emphasis_score"] is not None]
if HAS_POS:
    # tag each clip's word sequence in context so POS is contextual, not isolated
    for group in (wr_all, wr_cur):
        by_clip = defaultdict(list)
        for w in group:
            by_clip[w["id"]].append(w)
        for cid, ws in by_clip.items():
            tags = pos_tag([w["clean"] if w["clean"] else "x" for w in ws])
            for w, (_, t) in zip(ws, tags):
                w["class"] = word_class(w["word"], t)
                w["pos"] = t
else:
    for group in (wr_all, wr_cur):
        for w in group:
            w["class"] = word_class(w["word"])
            w["pos"] = None


def emph_stats(wr):
    base = {}
    for w in wr:
        base.setdefault(w["class"], {"n": 0, "scores": [], "f0": [], "rms": [], "dur": []})
        b = base[w["class"]]
        b["n"] += 1
        b["scores"].append(w["emphasis_score"])
        if w["f0_st_vs_med"] is not None:
            b["f0"].append(w["f0_st_vs_med"])
        if w["rms_db_vs_med"] is not None:
            b["rms"].append(w["rms_db_vs_med"])
        b["dur"].append(w["dur"])
    tot = len(wr)
    out = {}
    for c, b in sorted(base.items(), key=lambda kv: -len(kv[1]["scores"])):
        out[c] = {"n": b["n"], "share_pct": round(100 * b["n"] / tot, 1),
                  "mean_score": round(float(np.mean(b["scores"])), 2),
                  "p90_score": round(pct(b["scores"], 90), 2),
                  "mean_f0_st": round(float(np.mean(b["f0"])), 2) if b["f0"] else None,
                  "mean_rms_db": round(float(np.mean(b["rms"])), 2) if b["rms"] else None,
                  "mean_dur_s": round(float(np.mean(b["dur"])), 3)}
    # top-1 / top-3 per clip class shares
    by_clip = defaultdict(list)
    for w in wr:
        by_clip[w["id"]].append(w)
    top1, top3, top12 = Counter(), Counter(), Counter()
    for cid, ws in by_clip.items():
        ws_sorted = sorted(ws, key=lambda x: -x["emphasis_score"])
        top1[ws_sorted[0]["class"]] += 1
        for w in ws_sorted[:3]:
            top3[w["class"]] += 1
        for w in ws_sorted[:12]:
            top12[w["class"]] += 1
    nclips = len(by_clip)
    # token frequency table
    vocab = defaultdict(list)
    for w in wr:
        if w["clean"]:
            vocab[w["clean"]].append(w["emphasis_score"])
    common = [(k, len(v), round(float(np.mean(v)), 2)) for k, v in vocab.items() if len(v) >= 8]
    common.sort(key=lambda x: -x[2])
    return {"by_class": out, "top1_per_clip_pct": {k: round(100 * v / nclips, 1) for k, v in top1.most_common()},
            "top3_per_clip_pct": {k: round(100 * v / (3 * nclips), 1) for k, v in top3.most_common()},
            "top12_per_clip_pct": {k: round(100 * v / (12 * nclips), 1) for k, v in top12.most_common()},
            "top_common_emphatic": common[:30],
            "bottom_common_emphatic": sorted(common, key=lambda x: x[2])[:20],
            "n_words": tot, "n_clips": nclips}


emph = {"all": emph_stats(wr_all), "2026": emph_stats(wr_cur)}

# sentence-position emphasis: rel_pos bins
pos_bins = {}
for label, wr in [("all", wr_all), ("2026", wr_cur)]:
    bins = {"0.0-0.2": [], "0.2-0.4": [], "0.4-0.6": [], "0.6-0.8": [], "0.8-1.0": []}
    for w in wr:
        rp = w["rel_pos"]
        if rp is None:
            continue
        key = "0.0-0.2" if rp <= 0.2 else "0.2-0.4" if rp <= 0.4 else "0.4-0.6" if rp <= 0.6 else "0.6-0.8" if rp <= 0.8 else "0.8-1.0"
        bins[key].append(w["emphasis_score"])
    pos_bins[label] = {k: {"n": len(v), "mean": round(float(np.mean(v)), 2)} for k, v in bins.items()}

# sentence wps by sentence word count / type (pacing of sentences)
sent_pace = {}
for label, sents in [("all", [s for s in sentence_rows if s["id"] in all_ids]),
                     ("2026", [s for s in sentence_rows if s["id"] in cur_ids])]:
    sent_pace[label] = {
        "wps": summ([s["sentence_wps"] for s in sents]),
        "by_type_wps": {t: summ([s["sentence_wps"] for s in sents if s["type"] == t]) for t in ["statement", "question", "number"]},
        "final_word_lengthening": summ([s["final_word_lengthening"] for s in sents]),
        "final_word_lengthening_by_type": {t: summ([s["final_word_lengthening"] for s in sents if s["type"] == t]) for t in ["statement", "question", "number"]},
        "final_word_dur_s": summ([s["final_word_dur_s"] for s in sents]),
    }

out = {"rows": rows, "era_stats": era_stats, "bands": bands, "contours_wordtimings": contours,
       "contours_segments": segc, "pause_stats": pause_stats, "emphasis": emph,
       "emphasis_by_position": pos_bins, "sentence_pacing": sent_pace,
       "sentence_rows": sentence_rows, "has_pos": HAS_POS}
(OUT / "s2_zack_prosody.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

print("HAS_POS", HAS_POS)
print("\n=== ERA STATS (median / p10 / p90) ===")
for m in ["f0_median_hz", "f0_range_st", "f0_std_st", "wps", "pause_rate_p25_per_s", "pause_max_s", "rms_dynamic_db", "speech_density", "avg_sentence_words"]:
    print("--", m)
    for era, v in era_stats[m].items():
        print(f"  {era} n={v['n']:2d}: med {v['median']}  p10 {v['p10']}  p90 {v['p90']}")
print("\n=== 2026 bands (main + long-form) ===")
for k in ["zack_2026", "zack_all_narrated", "zack_2022"]:
    b = bands[k]
    print(k, {m: (b[m]["median"], b[m]["p10"], b[m]["p90"]) for m in ["f0_median_hz", "f0_range_st", "f0_std_st", "wps", "pause_rate_p25_per_s", "pause_max_s", "rms_dynamic_db", "speech_density", "avg_word_dur_s"]})
print("\n=== CONTOURS (word-timing based) 2026 ===")
for metric in ["end_delta_lastword_st", "end_delta_25_st", "last_vs_prev_word_st"]:
    print("--", metric)
    for t, v in contours["2026"][metric].items():
        print(" ", t, v)
print("\n=== CONTOURS segments 2026 ===")
print(segc["2026"]["all"])
for t, v in segc["2026"]["by_type"].items():
    print(" ", t, v)
print("\n=== PAUSES 2026 ===")
p = pause_stats["2026"]
for k in ["n_ge_012", "n_ge_025", "share_mid_ge_012_pct", "share_mid_ge_025_pct", "dur_ge_012", "dur_mid_ge_012", "dur_bnd_ge_012", "dur_ge_050"]:
    print(k, p[k])
print("top mid", [(x["id"], x["after"], x["before"], x["dur"]) for x in p["top_mid"][:10]])
print("top bnd", [(x["id"], x["after"], x["before"], x["dur"]) for x in p["top_bnd"][:10]])
print("\n=== EMPHASIS 2026 ===")
print(emph["2026"]["by_class"])
print("top1", emph["2026"]["top1_per_clip_pct"])
print("top3", emph["2026"]["top3_per_clip_pct"])
print("top common", emph["2026"]["top_common_emphatic"][:20])
print("bottom common", emph["2026"]["bottom_common_emphatic"])
print("\n=== ALL EMPHASIS ===")
print(emph["all"]["by_class"])
print("top1", emph["all"]["top1_per_clip_pct"])
print("top3", emph["all"]["top3_per_clip_pct"])
print("top common", emph["all"]["top_common_emphatic"][:25])
print("bottom common", emph["all"]["bottom_common_emphatic"])
print("\n=== POSITION ===", pos_bins)
print("\n=== SENTENCE PACING 2026 ===", json.dumps(sent_pace["2026"], indent=1))
