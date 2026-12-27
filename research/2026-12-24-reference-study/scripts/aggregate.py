#!/usr/bin/env python3
"""Aggregate extracted reference records into summary statistics and tables."""
import json, sys
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent


def load(platform):
    recs = []
    for p in sorted((ROOT / "data" / platform).glob("*.json")):
        try:
            recs.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception:
            pass
    return recs


def med(xs):
    xs = [x for x in xs if x is not None and not (isinstance(x, float) and np.isnan(x))]
    return float(np.median(xs)) if xs else None


def mean(xs):
    xs = [x for x in xs if x is not None and not (isinstance(x, float) and np.isnan(x))]
    return float(np.mean(xs)) if xs else None


def pct(xs, q):
    xs = [x for x in xs if x is not None and not (isinstance(x, float) and np.isnan(x))]
    return float(np.percentile(xs, q)) if xs else None


def rnd(x, n=2):
    return None if x is None else round(float(x), n)


def classify_opener(text):
    t = text.strip().lower()
    first = t.split()[0] if t.split() else ""
    first_clean = first.strip("\"'“”")
    if t.startswith("have you ever"):
        return "have_you_ever"
    if t.startswith("imagine"):
        return "imagine"
    if t.startswith("if "):
        return "if"
    if t.startswith("when "):
        return "when"
    if t.startswith("you ") or t.startswith("your "):
        return "you"
    if t.startswith("what if"):
        return "what_if"
    if t.startswith(("what", "why", "how", "do ", "does ", "did ", "can ", "could ", "would ", "is ", "are ", "was ", "were ", "has ", "have ")):
        return "question_word"
    return "statement"


def summarise(recs, name):
    if not recs:
        print(f"{name}: no records")
        return {}
    A = lambda k: [r["audio"].get(k) for r in recs]
    V = lambda k: [r["video"].get(k) for r in recs]
    L = lambda k: [r["language"].get(k) for r in recs]
    pause_rate = []
    for r in recs:
        a = r["audio"]
        span = a.get("speech_span_s") or 0
        if span:
            pause_rate.append((a["pauses"]["count_ge_0.25"] + a["pauses"]["count_ge_0.50"]) / span)
    s = {
        "n": len(recs),
        "duration_s": {"median": rnd(med(V("duration_s"))), "p10": rnd(pct(V("duration_s"), 10)), "p90": rnd(pct(V("duration_s"), 90))},
        "words": {"median": rnd(med(L("n_words")), 1), "p10": rnd(pct(L("n_words"), 10), 1), "p90": rnd(pct(L("n_words"), 90), 1)},
        "wps": {"median": rnd(med(A("words_per_s"))), "p10": rnd(pct(A("words_per_s"), 10)), "p90": rnd(pct(A("words_per_s"), 90))},
        "avg_sentence_words": {"median": rnd(med(L("avg_sentence_words")), 1), "p10": rnd(pct(L("avg_sentence_words"), 10), 1), "p90": rnd(pct(L("avg_sentence_words"), 90), 1)},
        "flesch_kincaid_grade": {"median": rnd(med(L("flesch_kincaid_grade")), 1), "p10": rnd(pct(L("flesch_kincaid_grade"), 10), 1), "p90": rnd(pct(L("flesch_kincaid_grade"), 90), 1)},
        "f0_median_hz": {"median": rnd(med(A("f0_median_hz")), 1), "p10": rnd(pct(A("f0_median_hz"), 10), 1), "p90": rnd(pct(A("f0_median_hz"), 90), 1)},
        "f0_range_st": {"median": rnd(med(A("f0_range_p10_p90_st"))), "p10": rnd(pct(A("f0_range_p10_p90_st"), 10)), "p90": rnd(pct(A("f0_range_p10_p90_st"), 90))},
        "f0_std_st": {"median": rnd(med(A("f0_std_st"))), "p10": rnd(pct(A("f0_std_st"), 10)), "p90": rnd(pct(A("f0_std_st"), 90))},
        "rms_dynamic_db": {"median": rnd(med(A("rms_dynamic_db")), 1), "p10": rnd(pct(A("rms_dynamic_db"), 10), 1), "p90": rnd(pct(A("rms_dynamic_db"), 90), 1)},
        "pause_rate_per_s": {"median": rnd(med(pause_rate), 3), "p10": rnd(pct(pause_rate, 10), 3), "p90": rnd(pct(pause_rate, 90), 3)},
        "cuts_per_min": {"median": rnd(med(V("cuts_per_min")), 1), "p10": rnd(pct(V("cuts_per_min"), 10), 1), "p90": rnd(pct(V("cuts_per_min"), 90), 1)},
        "median_shot_s": {"median": rnd(med(V("median_shot_s"))), "p10": rnd(pct(V("median_shot_s"), 10)), "p90": rnd(pct(V("median_shot_s"), 90))},
        "motion_mean_px": {"median": rnd(med(V("motion_mean_px"))), "p10": rnd(pct(V("motion_mean_px"), 10)), "p90": rnd(pct(V("motion_mean_px"), 90))},
        "brightness": {"median": rnd(med(V("brightness_mean")), 1), "p10": rnd(pct(V("brightness_mean"), 10), 1), "p90": rnd(pct(V("brightness_mean"), 90), 1)},
        "contrast": {"median": rnd(med(V("contrast_mean")), 1), "p10": rnd(pct(V("contrast_mean"), 10), 1), "p90": rnd(pct(V("contrast_mean"), 90), 1)},
        "saturation": {"median": rnd(med(V("saturation_mean")), 1), "p10": rnd(pct(V("saturation_mean"), 10), 1), "p90": rnd(pct(V("saturation_mean"), 90), 1)},
        "colorfulness": {"median": rnd(med(V("colorfulness_mean")), 1), "p10": rnd(pct(V("colorfulness_mean"), 10), 1), "p90": rnd(pct(V("colorfulness_mean"), 90), 1)},
        "warmcool": {"median": rnd(med(V("warmcool_mean")), 3), "p10": rnd(pct(V("warmcool_mean"), 10), 3), "p90": rnd(pct(V("warmcool_mean"), 90), 3)},
        "edge_density": {"median": rnd(med(V("edge_density_mean")), 4), "p10": rnd(pct(V("edge_density_mean"), 10), 4), "p90": rnd(pct(V("edge_density_mean"), 90), 4)},
    }
    # opener classes
    classes = {}
    for r in recs:
        c = classify_opener(r["language"].get("first_sentence", ""))
        classes.setdefault(c, []).append(r)
    s["openers"] = {}
    for c, arr in sorted(classes.items(), key=lambda kv: -len(kv[1])):
        s["openers"][c] = {"n": len(arr), "pct": round(100 * len(arr) / len(recs), 1),
                           "median_views": rnd(med([r.get("view_count") for r in arr]), 0)}
    print(f"\n=== {name} (n={len(recs)}) ===")
    for k, v in s.items():
        if k != "openers":
            print(f"{k:24s} {v}")
    print("openers:", s["openers"])
    return s


def correlations(recs):
    if len(recs) < 8:
        return {}
    try:
        from scipy.stats import spearmanr
    except Exception:
        return {}
    views = [r.get("view_count") or 0 for r in recs]
    cols = {
        "duration_s": [r["video"].get("duration_s") for r in recs],
        "words": [r["language"].get("n_words") for r in recs],
        "wps": [r["audio"].get("words_per_s") for r in recs],
        "f0_median_hz": [r["audio"].get("f0_median_hz") for r in recs],
        "f0_range_st": [r["audio"].get("f0_range_p10_p90_st") for r in recs],
        "avg_sentence_words": [r["language"].get("avg_sentence_words") for r in recs],
        "cuts_per_min": [r["video"].get("cuts_per_min") for r in recs],
        "motion_mean_px": [r["video"].get("motion_mean_px") for r in recs],
        "brightness": [r["video"].get("brightness_mean") for r in recs],
        "contrast": [r["video"].get("contrast_mean") for r in recs],
        "colorfulness": [r["video"].get("colorfulness_mean") for r in recs],
    }
    out = {}
    for k, xs in cols.items():
        pairs = [(v, x) for v, x in zip(views, xs) if x is not None]
        if len(pairs) >= 8:
            rho, p = spearmanr([p[0] for p in pairs], [p[1] for p in pairs])
            out[k] = {"rho": round(float(rho), 3), "p": round(float(p), 4), "n": len(pairs)}
    out = dict(sorted(out.items(), key=lambda kv: -abs(kv[1]["rho"])))
    print("\nSpearman correlations with view_count (exploratory, not causal):")
    for k, v in out.items():
        print(f"  {k:22s} rho={v['rho']:+.3f} p={v['p']:.4f} n={v['n']}")
    return out


def main():
    agg = {}
    for platform, name in (("zack", "Zack D. Films Shorts"), ("ver", "Veritasium openings")):
        recs = load(platform)
        s = summarise(recs, name)
        s["correlations_with_views"] = correlations(recs) if platform == "zack" else {}
        agg[platform] = s
    (ROOT / "data" / "aggregate.json").write_text(json.dumps(agg, indent=1), encoding="utf-8")
    print("\nwrote data/aggregate.json")


if __name__ == "__main__":
    main()
