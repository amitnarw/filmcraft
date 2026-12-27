#!/usr/bin/env python3
"""S4 stats for the Veritasium opening/explanation study. Writes s4/s4_stats.json and prints tables."""
import json, glob, re, sys
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent

TOP = set("uxPdPpi5W4o 4Wrc4fHSCpw AeJ9q45PfD0 AF8d72mA41M pir_muTzYM8 094y1Z2wpJg IV3dnLzthDA GcdB5bFwio4 6akmv1bsz1M OxGsU8oIWjY ZMByI4s-D-Y qevIIQHrJZg".split())
NEW = set("JsBZOcqZerk NiCgcUTL9_Q WbM7GP7QoEM A_5xGnBny0k eyZEqSPeMwg uXuQF_PPg5U ONAuUyml0yI KfODG5REyss".split())

def grp(i):
    return "top" if i in TOP else ("new" if i in NEW else "low")

def load(platform):
    recs = []
    for p in sorted((ROOT / "data" / platform).glob("*.json")):
        try:
            recs.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception as e:
            print("ERR", p, e)
    return recs

def vals(xs):
    return [x for x in xs if x is not None and not (isinstance(x, float) and np.isnan(x))]

def pct(xs, q):
    xs = vals(xs)
    return float(np.percentile(xs, q)) if xs else None

def med(xs):
    xs = vals(xs)
    return float(np.median(xs)) if xs else None

def r(x, n=2):
    return None if x is None else round(float(x), n)

def summ(xs, n=2):
    return {"p10": r(pct(xs, 10), n), "median": r(med(xs), n), "p90": r(pct(xs, 90), n), "n": len(vals(xs))}

ver = load("ver")
zack = load("zack")
agg = json.loads((ROOT / "data" / "aggregate.json").read_text(encoding="utf-8"))

# ---------- A. delivery, pulled from aggregate.json (traceable) + extras computed ----------
def delivery_from_agg(key):
    a = agg[key]
    names = ["wps", "f0_median_hz", "f0_range_st", "f0_std_st", "rms_dynamic_db", "pause_rate_per_s",
             "avg_sentence_words", "flesch_kincaid_grade", "cuts_per_min", "median_shot_s", "motion_mean_px"]
    return {k: a[k] for k in names}

def pause_rate_clean(recs):
    # pauses >=0.25 s per speaking second = count_ge_0.25 / speech_span_s
    return [rec["audio"]["pauses"]["count_ge_0.25"] / rec["audio"]["speech_span_s"] for rec in recs if rec["audio"].get("speech_span_s")]

def sentence_shares(recs):
    short, long_ = [], []
    for rec in recs:
        wc = rec["language"]["sentence_word_counts"]
        if wc:
            short.append(100 * sum(1 for w in wc if w <= 8) / len(wc))
            long_.append(100 * sum(1 for w in wc if w >= 25) / len(wc))
    return short, long_

extras = {}
for name, recs in (("zack", zack), ("ver", ver)):
    short, long_ = sentence_shares(recs)
    extras[name] = {
        "pause_rate_ge025_per_s": summ(pause_rate_clean(recs), 3),
        "pct_sentences_le_8w": summ(short, 1),
        "pct_sentences_ge_25w": summ(long_, 1),
        "motion_frac_strong": summ([rec["video"].get("motion_frac_strong") for rec in recs], 3),
        "speech_span_pct_of_clip": summ([100 * rec["audio"]["speech_span_s"] / rec["audio"]["duration_s"] for rec in recs], 1),
        "max_pause_s": summ([rec["audio"]["pauses"].get("max_s") for rec in recs], 2),
    }

delivery = {"pulled_from_aggregate_json": {k: delivery_from_agg(k) for k in ("zack", "ver")}, "computed_extras": extras}

# per-group delivery for ver (top/new/low)
groups = {"top": [r_ for r_ in ver if grp(r_["id"]) == "top"], "new": [r_ for r_ in ver if grp(r_["id"]) == "new"], "low": [r_ for r_ in ver if grp(r_["id"]) == "low"]}
bygroup = {}
for g, recs in groups.items():
    bygroup[g] = {
        "n": len(recs),
        "views_median": med([rec.get("view_count") for rec in recs]),
        "wps": summ([rec["audio"]["words_per_s"] for rec in recs]),
        "f0_median_hz": summ([rec["audio"]["f0_median_hz"] for rec in recs], 1),
        "f0_range_st": summ([rec["audio"]["f0_range_p10_p90_st"] for rec in recs]),
        "rms_dynamic_db": summ([rec["audio"]["rms_dynamic_db"] for rec in recs], 1),
        "pause_rate_per_s": summ([rec["audio"]["pauses"]["count_ge_0.25"] / rec["audio"]["speech_span_s"] for rec in recs], 3),
        "avg_sentence_words": summ([rec["language"]["avg_sentence_words"] for rec in recs], 1),
        "fk_grade": summ([rec["language"]["flesch_kincaid_grade"] for rec in recs], 1),
        "cuts_per_min": summ([rec["video"]["cuts_per_min"] for rec in recs], 1),
        "motion_mean_px": summ([rec["video"]["motion_mean_px"] for rec in recs]),
        "full_duration_s": summ([rec.get("duration_full_s") for rec in recs], 0),
        "upload_years": sorted(set(str(rec.get("upload_date"))[:4] for rec in recs)),
    }

# ---------- B. opening timing / form ----------
def first_time_matching(words, pat):
    for w in words:
        if re.search(pat, w["word"]):
            return w["start"], w["word"]
    return None, None

opening = []
for rec in ver:
    L, A, V = rec["language"], rec["audio"], rec["video"]
    words = A["word_timings"]
    first_start = words[0]["start"] if words else None
    # end of first sentence: first word ending with . ? !
    fs_end, fs_last = None, None
    for w in words:
        if re.search(r"[.!?][\"'\u201d)]*$", w["word"]):
            fs_end, fs_last = w["end"], w["word"]
            break
    # question marks in first 15 s / 30 s (word-level, punctuation attached)
    q15 = [w["word"] for w in words if "?" in w["word"] and w["start"] < 15]
    q30 = [w["word"] for w in words if "?" in w["word"] and w["start"] < 30]
    qall = [w["word"] for w in words if "?" in w["word"]]
    # first '?' time
    first_q = next((w["start"] for w in words if "?" in w["word"]), None)
    # digits spoken as numeral in word timings (rough)
    opening.append({
        "id": rec["id"], "group": grp(rec["id"]), "views": rec.get("view_count"), "upload": rec.get("upload_date"),
        "full_duration_s": rec.get("duration_full_s"),
        "first_word_start": first_start, "first_sentence_end": fs_end,
        "first_sentence": L["first_sentence"], "first_sentence_n_words": L["sentence_word_counts"][0] if L["sentence_word_counts"] else None,
        "first_sentence_has_qmark": "?" in L["first_sentence"],
        "q_marks_first15s": q15, "q_marks_first30s": q30, "n_qmarks_first15s": len(q15), "first_q_time": first_q,
        "speech_span_s": A["speech_span_s"],
        "counts": L["counts"],
        "n_words": L["n_words"],
    })
opening.sort(key=lambda x: (["top", "new", "low"].index(x["group"]), -(x["views"] or 0)))
onset = [o["first_word_start"] for o in opening if o["first_word_start"] is not None]
opening_summary = {
    "speech_onset_s": summ(onset, 2),
    "n_onset_ge_2s": sum(1 for x in onset if x >= 2.0),
    "n_onset_ge_3s": sum(1 for x in onset if x >= 3.0),
    "n_onset_ge_4s": sum(1 for x in onset if x >= 4.0),
    "n_onset_le_0_5s": sum(1 for x in onset if x <= 0.5),
    "n_first_sentence_qmark": sum(1 for o in opening if o["first_sentence_has_qmark"]),
    "n_any_qmark_first15s": sum(1 for o in opening if o["n_qmarks_first15s"] > 0),
    "n_any_qmark_first30s": sum(1 for o in opening if len(o["q_marks_first30s"]) > 0),
    "total_qmarks_150s": sum(o["counts"]["question_marks"] for o in opening),
    "first_sentence_first_words": [(o["id"], o["first_sentence"].split()[0] if o["first_sentence"] else None) for o in opening],
}
first_words = {}
for o in opening:
    fw = (o["first_sentence"].split()[0] if o["first_sentence"] else "").strip("\"'").lower()
    first_words[fw] = first_words.get(fw, 0) + 1
opening_summary["first_word_histogram"] = dict(sorted(first_words.items(), key=lambda kv: -kv[1]))
opening_summary["n_first_this_is_or_these_are"] = sum(1 for o in opening if re.match(r"^(this is|these are)\b", o["first_sentence"].lower()))

# ---------- C. discourse counts (measured from JSON counts + regex over transcripts) ----------
disc = {}
for name, recs in (("zack", zack), ("ver", ver)):
    keys = ["you_your", "i_me_my", "we_our", "they_their", "but", "so", "then", "now", "if", "when",
            "question_marks", "numbers_digits", "here_is", "imagine", "negation"]
    tot_words = sum(rec["language"]["n_words"] for rec in recs)
    tot = {k: sum(rec["language"]["counts"].get(k, 0) for rec in recs) for k in keys}
    per1000 = {k: round(1000 * tot[k] / tot_words, 1) for k in keys}
    pervid = {}
    for k in keys:
        rates = [1000 * rec["language"]["counts"].get(k, 0) / rec["language"]["n_words"] for rec in recs if rec["language"]["n_words"]]
        pervid[k] = summ(rates, 1)
    disc[name] = {"tot_words": tot_words, "totals": tot, "per_1000_words": per1000, "per_video_per_1000w": pervid}

phrases = {
    "you might think / you may think": r"\byou (?:might|may) think\b",
    "you may have heard / contrary to": r"\b(?:you may have heard|contrary to what)\b",
    "here's how / here's why / here's the thing": r"\bhere(?:'s| is) (?:how|why|the thing|what)\b",
    "turns out / it turns out": r"\b(?:turns out|it turns out)\b",
    "the truth is": r"\bthe truth is\b",
    "actually": r"\bactually\b",
    "in fact": r"\bin fact\b",
    "so what / what if / what about": r"\b(?:so what|what if|what about)\b",
    "imagine": r"\bimagine\b",
    "but": r"\bbut\b",
    "except": r"\bexcept\b",
    "like a / kind of like / sort of like": r"\b(?:like a|kind of like|sort of like)\b",
    "as tall as / the size of / about the same": r"\b(?:as tall as|the size of|about the same|same (?:impact|amount) as)\b",
    "just / simply / basically": r"\b(?:just|simply|basically)\b",
    "okay / well / so (sentence-initial fillers)": r"(?:^|[.!?]\s+)(?:okay|well|so)\b",
    "not just / not only": r"\bnot (?:just|only)\b",
    "probably / maybe / might": r"\b(?:probably|maybe|might)\b",
    "let's / we're going to": r"\b(?:let's|we're going to|we are going to|i'm going to)\b",
}
phr = {}
for name, recs in (("ver", ver), ("zack", zack)):
    all_text = " ".join(rec["language"]["full_text"] for rec in recs).lower()
    tot_words = sum(rec["language"]["n_words"] for rec in recs)
    out = {}
    for label, pat in phrases.items():
        n = len(re.findall(pat, all_text))
        nvid = sum(1 for rec in recs if re.search(pat, rec["language"]["full_text"].lower()))
        out[label] = {"count": n, "videos_with_ge1": nvid, "per_1000_words": round(1000 * n / tot_words, 2)}
    phr[name] = out

# per-video raw counts table for ver
pervid_counts = []
for rec in ver:
    L = rec["language"]; c = L["counts"]
    pervid_counts.append({"id": rec["id"], "group": grp(rec["id"]), "n_words": L["n_words"], "you_your": c["you_your"],
                          "you_per1000w": round(1000 * c["you_your"] / L["n_words"], 1),
                          "i_me_my": c["i_me_my"], "we_our": c["we_our"], "they_their": c["they_their"],
                          "but": c["but"], "so": c["so"], "now": c["now"], "if": c["if"], "qmarks": c["question_marks"],
                          "digits": c["numbers_digits"], "here_is": c["here_is"], "imagine": c["imagine"], "negation": c["negation"]})

# ---------- D. amplitudes / emphasis facts ----------
emph = []
for rec in ver:
    e = rec["audio"].get("emphasized_words") or []
    emph.append({"id": rec["id"], "n_emph": len(e), "top": [(w["word"], round(w["f0_st_vs_med"], 1) if w.get("f0_st_vs_med") is not None else None) for w in e[:4]]})

# modern Veritasium subset (top-12 + newest-8 = single-host, scripted, 2013-2026)
modern = [rec for rec in ver if grp(rec["id"]) in ("top", "new")]
modern_wc = [w for rec in modern for w in rec["language"]["sentence_word_counts"]]
bygroup["modern_top_plus_new"] = {
    "n": len(modern),
    "wps": summ([rec["audio"]["words_per_s"] for rec in modern]),
    "f0_median_hz": summ([rec["audio"]["f0_median_hz"] for rec in modern], 1),
    "f0_range_st": summ([rec["audio"]["f0_range_p10_p90_st"] for rec in modern]),
    "f0_std_st": summ([rec["audio"]["f0_std_st"] for rec in modern]),
    "rms_dynamic_db": summ([rec["audio"]["rms_dynamic_db"] for rec in modern], 1),
    "pause_rate_per_s_aggdef": summ([(rec["audio"]["pauses"]["count_ge_0.25"] + rec["audio"]["pauses"]["count_ge_0.50"]) / rec["audio"]["speech_span_s"] for rec in modern], 3),
    "pause_rate_ge025_per_s": summ([rec["audio"]["pauses"]["count_ge_0.25"] / rec["audio"]["speech_span_s"] for rec in modern], 3),
    "pause_rate_ge050_per_s": summ([rec["audio"]["pauses"]["count_ge_0.50"] / rec["audio"]["speech_span_s"] for rec in modern], 3),
    "avg_sentence_words": summ([rec["language"]["avg_sentence_words"] for rec in modern], 1),
    "fk_grade": summ([rec["language"]["flesch_kincaid_grade"] for rec in modern], 1),
    "cuts_per_min": summ([rec["video"]["cuts_per_min"] for rec in modern]),
    "median_shot_s": summ([rec["video"]["median_shot_s"] for rec in modern]),
    "motion_mean_px": summ([rec["video"]["motion_mean_px"] for rec in modern]),
    "motion_frac_strong": summ([rec["video"]["motion_frac_strong"] for rec in modern], 3),
    "pooled_sentence_words_percentiles": {str(p): round(float(np.percentile(modern_wc, p)), 1) for p in (10, 25, 50, 75, 90, 99)},
    "pooled_sentence_words_mean": round(float(np.mean(modern_wc)), 2),
    "pooled_sentence_count": len(modern_wc),
    "pct_sentences_le_8w": summ([100 * sum(1 for w in rec["language"]["sentence_word_counts"] if w <= 8) / len(rec["language"]["sentence_word_counts"]) for rec in modern], 1),
    "pct_sentences_ge_25w": summ([100 * sum(1 for w in rec["language"]["sentence_word_counts"] if w >= 25) / len(rec["language"]["sentence_word_counts"]) for rec in modern], 1),
}
zack_wc = [w for rec in zack for w in rec["language"]["sentence_word_counts"]]
ver_wc = [w for rec in ver for w in rec["language"]["sentence_word_counts"]]
low_wc = [w for rec in ver if grp(rec["id"]) == "low" for w in rec["language"]["sentence_word_counts"]]
bygroup["zack_pooled_sentence_words_percentiles"] = {str(p): round(float(np.percentile(zack_wc, p)), 1) for p in (10, 25, 50, 75, 90, 99)}
bygroup["zack_pooled_sentence_count"] = len(zack_wc)
bygroup["zack_pooled_sentence_words_mean"] = round(float(np.mean(zack_wc)), 2)
bygroup["ver_all_pooled_sentence_words_mean"] = round(float(np.mean(ver_wc)), 2)
bygroup["ver_all_pooled_sentence_count"] = len(ver_wc)
bygroup["ver_low_pooled_sentence_words_mean"] = round(float(np.mean(low_wc)), 2)
bygroup["ver_low_pooled_sentence_count"] = len(low_wc)
all_ver_pause050 = summ([rec["audio"]["pauses"]["count_ge_0.50"] / rec["audio"]["speech_span_s"] for rec in ver], 3)
all_ver_pause080 = summ([rec["audio"]["pauses"]["count_ge_0.80"] / rec["audio"]["speech_span_s"] for rec in ver], 3)
zack_pause050 = summ([rec["audio"]["pauses"]["count_ge_0.50"] / rec["audio"]["speech_span_s"] for rec in zack], 3)
zack_pause080 = summ([rec["audio"]["pauses"]["count_ge_0.80"] / rec["audio"]["speech_span_s"] for rec in zack], 3)
modern_you_rate = summ([1000 * rec["language"]["counts"]["you_your"] / rec["language"]["n_words"] for rec in modern], 1)

out = {"delivery": delivery, "ver_by_group": bygroup, "opening": opening, "opening_summary": opening_summary,
       "discourse": disc, "phrases": phr, "per_video_counts": pervid_counts, "emphasis": emph,
       "pause_extra": {"ver_all_ge050": all_ver_pause050, "ver_all_ge080": all_ver_pause080, "zack_ge050": zack_pause050, "zack_ge080": zack_pause080},
       "modern_you_per1000w": modern_you_rate}
(OUT / "s4_stats.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")

# ---------- print ----------
print("== DELIVERY (from aggregate.json) ==")
for k in ("wps", "f0_median_hz", "f0_range_st", "f0_std_st", "rms_dynamic_db", "pause_rate_per_s", "avg_sentence_words", "flesch_kincaid_grade", "cuts_per_min", "median_shot_s", "motion_mean_px"):
    z = delivery["pulled_from_aggregate_json"]["zack"][k]; v = delivery["pulled_from_aggregate_json"]["ver"][k]
    print(f"{k:22s} ZACK p10 {z['p10']:>7} med {z['median']:>7} p90 {z['p90']:>7} | VER p10 {v['p10']:>7} med {v['median']:>7} p90 {v['p90']:>7}")
print("\n== EXTRAS ==")
for k in extras["zack"]:
    print(k, "ZACK", extras["zack"][k], "| VER", extras["ver"][k])
print("\n== VER BY GROUP ==")
for g, d in bygroup.items():
    if not isinstance(d, dict) or "views_median" not in d:
        continue
    print(g, {k: d[k] for k in ("n", "views_median", "wps", "f0_range_st", "rms_dynamic_db", "avg_sentence_words", "cuts_per_min", "full_duration_s", "upload_years")})
print("\n== OPENING TIMING ==")
for o in opening:
    print(f"{o['group']:3s} {o['id']:12s} v={str(o['views']):>9s} onset={o['first_word_start']:>5} fs_end={o['first_sentence_end']:>5} q15={o['n_qmarks_first15s']} firstq={o['first_q_time']} | {o['first_sentence'][:95]}")
print("\nSUMMARY", json.dumps(opening_summary, indent=1, ensure_ascii=False))
print("\n== DISCOURSE per 1000 words (pooled) ==")
for k in disc["ver"]["per_1000_words"]:
    print(f"{k:15s} VER total {disc['ver']['totals'][k]:>5} /1k {disc['ver']['per_1000_words'][k]:>6} | ZACK /1k {disc['zack']['per_1000_words'][k]:>6}")
print("\n== PHRASES ==")
for label in phrases:
    v = phr["ver"][label]; z = phr["zack"][label]
    print(f"{label:45s} VER {v['count']:>4} ({v['videos_with_ge1']:>2} vids, {v['per_1000_words']:>5}/1k) | ZACK {z['count']:>4} ({z['videos_with_ge1']:>2} vids, {z['per_1000_words']:>5}/1k)")
