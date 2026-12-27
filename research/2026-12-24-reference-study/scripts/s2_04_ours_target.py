#!/usr/bin/env python3
"""S2: Film 003 chosen takes and all 33 takes vs the measured 2026 Zack target bands.
Also line-length-matched Zack sentence f0-range comparison (our lines 3.7-8.3 s vs
Zack sentences 3-9 s) so range/std are compared like-for-like."""
import json, math, re, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ours = json.loads((ROOT / "data" / "ours" / "voice_ours.json").read_text(encoding="utf-8"))
script = json.loads((ROOT / "data" / "ours" / "script_ours.json").read_text(encoding="utf-8"))
report = json.loads((PB / "audio" / "tts-report.json").read_text(encoding="utf-8"))
z = json.loads((OUT / "s2_zack_prosody.json").read_text(encoding="utf-8"))
zp_path = OUT / "s2_zack_pitch_verify.json"
zp = json.loads(zp_path.read_text(encoding="utf-8")) if zp_path.exists() else []
ours_pitch = json.loads((OUT / "s2_ours_pitch_methods.json").read_text(encoding="utf-8"))


def st(a, b):
    if not a or not b or a <= 0 or b <= 0:
        return None
    return 12.0 * math.log2(a / b)


def pct(xs, q):
    xs = [x for x in xs if x is not None]
    return float(np.percentile(xs, q)) if xs else None


def band(rows, key):
    xs = [r[key] for r in rows if r.get(key) is not None]
    return {"p10": round(pct(xs, 10), 3), "median": round(float(np.median(xs)), 3), "p90": round(pct(xs, 90), 3), "n": len(xs)}


# ---------- target bands ----------
cur = [r for r in z["rows"] if r["era"] == "2026" and not r["special"]]
target = {k: band(cur, k) for k in ["f0_median_hz", "f0_range_st", "f0_std_st", "wps", "rms_dynamic_db",
                                    "pause_rate_p25_per_s", "pause_max_s", "speech_density",
                                    "avg_word_dur_s", "avg_sentence_words"]}
target_ids = [r["id"] for r in cur]

# line-length-matched Zack sentence f0 range/std from stored f0 series (2026)
matched = []
for p in sorted((ROOT / "data" / "zack").glob("*.json")):
    vid = p.stem
    if vid not in target_ids:
        continue
    a = json.loads(p.read_text(encoding="utf-8"))["audio"]
    f0s = a.get("f0_series_hz") or []
    t0 = a.get("f0_series_start_s") or 0
    step = a.get("f0_series_step_s") or 0.128
    for s in z["sentence_rows"]:
        if s["id"] != vid:
            continue
        dur = s["end"] - s["start"]
        if dur < 3.5 or s["n_words"] < 8:
            continue
        vals = [v for i, v in enumerate(f0s) if v is not None and s["start"] <= t0 + i * step <= s["end"]]
        if len(vals) < 10:
            continue
        med = float(np.median(vals))
        p10, p90 = float(np.percentile(vals, 10)), float(np.percentile(vals, 90))
        matched.append({"id": vid, "sent_idx": s["sent_idx"], "dur_s": round(dur, 2), "n_words": s["n_words"],
                        "f0_median_hz": round(med, 1), "f0_range_st": round(st(p90, p10), 2),
                        "f0_std_st": round(float(np.std(12 * np.log2(np.array(vals) / med))), 2)})


def matched_band(key):
    xs = [m[key] for m in matched]
    return {"n": len(xs), "p10": round(pct(xs, 10), 2), "median": round(float(np.median(xs)), 2), "p90": round(pct(xs, 90), 2)}


matched_bands = {k: matched_band(k) for k in ["f0_range_st", "f0_std_st", "f0_median_hz", "dur_s"]}

# ---------- chosen take table ----------
lines = []
for lid in [f"L{i}" for i in range(1, 12)]:
    c = ours["chosen"][lid]
    r = report["lines"][lid]
    wps = c["wps"]
    f0 = c["f0_median_hz"]
    in_band = None if f0 is None else (target["f0_median_hz"]["p10"] <= f0 <= target["f0_median_hz"]["p90"])
    rng_in = None if c["f0_range_st"] is None else (target["f0_range_st"]["p10"] <= c["f0_range_st"] <= target["f0_range_st"]["p90"])
    std_in = None if c["f0_std_st"] is None else (target["f0_std_st"]["p10"] <= c["f0_std_st"] <= target["f0_std_st"]["p90"])
    wps_in = target["wps"]["p10"] <= wps <= target["wps"]["p90"]
    dyn_in = target["rms_dynamic_db"]["p10"] <= c["rms_dynamic_db"] <= target["rms_dynamic_db"]["p90"]
    lines.append({"id": lid, "text": c["text"], "style": r["style"], "take": r["chosenTake"], "seed": r["seed"],
                  "dur_s": c["dur_s"], "words": c["words"], "wps": wps, "wps_in": wps_in,
                  "f0_median_hz": f0, "f0_in": in_band, "f0_dev_st": round(st(f0, target["f0_median_hz"]["median"]), 1) if f0 else None,
                  "f0_range_st": c["f0_range_st"], "f0_range_in": rng_in,
                  "f0_std_st": c["f0_std_st"], "f0_std_in": std_in,
                  "rms_dynamic_db": c["rms_dynamic_db"], "rms_dyn_in": dyn_in,
                  "pauses_s": c["pauses_s"], "pause_count": len(c["pauses_s"]),
                  "tts_aligned_pauses": r["alignedPauses"], "tts_detected_pauses": r["detectedPauses"],
                  "tts_pause_align_err": r["pauseAlignError"], "tts_reason": r["reason"],
                  "pyin_null": f0 is None})

for l in lines:
    rng, sd = l["f0_range_st"], l["f0_std_st"]
    l["f0_range_matched_in"] = None if rng is None else (matched_bands["f0_range_st"]["p10"] <= rng <= matched_bands["f0_range_st"]["p90"])
    l["f0_std_matched_in"] = None if sd is None else (matched_bands["f0_std_st"]["p10"] <= sd <= matched_bands["f0_std_st"]["p90"])

chosen_f0 = [l["f0_median_hz"] for l in lines if l["f0_median_hz"]]
chosen_summary = {
    "n_lines": 11, "n_measurable_f0": len(chosen_f0), "n_pyin_null": sum(1 for l in lines if l["f0_median_hz"] is None),
    "f0_min": min(chosen_f0), "f0_max": max(chosen_f0),
    "f0_spread_st": round(st(max(chosen_f0), min(chosen_f0)), 2),
    "f0_within_band": sum(1 for l in lines if l["f0_in"]),
    "f0_below_band": sum(1 for l in lines if l["f0_median_hz"] is not None and l["f0_median_hz"] < target["f0_median_hz"]["p10"]),
    "f0_above_band": sum(1 for l in lines if l["f0_median_hz"] is not None and l["f0_median_hz"] > target["f0_median_hz"]["p90"]),
    "f0_spread_st_excl_top2": round(st(sorted(chosen_f0)[-3], min(chosen_f0)), 2),
    "wps_in": sum(1 for l in lines if l["wps_in"]), "range_in": sum(1 for l in lines if l["f0_range_in"]),
    "std_in": sum(1 for l in lines if l["f0_std_in"]), "rms_dyn_in": sum(1 for l in lines if l["rms_dyn_in"]),
    "range_matched_in": sum(1 for l in lines if l["f0_range_matched_in"]), "std_matched_in": sum(1 for l in lines if l["f0_std_matched_in"]),
    "range_median_st": round(float(np.median([l["f0_range_st"] for l in lines if l["f0_range_st"] is not None])), 2),
    "std_median_st": round(float(np.median([l["f0_std_st"] for l in lines if l["f0_std_st"] is not None])), 2),
    "wps_median": round(float(np.median([l["wps"] for l in lines])), 2),
    "total_dur_s": round(sum(l["dur_s"] for l in lines), 2),
    "total_words": sum(l["words"] for l in lines),
    "total_pauses": sum(l["pause_count"] for l in lines),
    "pause_rate_per_s": round(sum(l["pause_count"] for l in lines) / sum(l["dur_s"] for l in lines), 3),
    "max_pause_s": max([max(l["pauses_s"]) if l["pauses_s"] else 0 for l in lines]),
}

# ---------- all 33 takes ----------
takes = []
for lid, arr in ours["takes"].items():
    for t in arr:
        f0 = t["f0_median_hz"]
        takes.append({"line": lid, **t, "f0_in": None if f0 is None else (target["f0_median_hz"]["p10"] <= f0 <= target["f0_median_hz"]["p90"]),
                      "f0_below": None if f0 is None else f0 < target["f0_median_hz"]["p10"],
                      "f0_above": None if f0 is None else f0 > target["f0_median_hz"]["p90"]})
meas = [t for t in takes if t["f0_median_hz"] is not None]
take_summary = {
    "n_takes": len(takes), "n_f0_null": sum(1 for t in takes if t["f0_median_hz"] is None),
    "n_in": sum(1 for t in meas if t["f0_in"]), "n_below": sum(1 for t in meas if t["f0_below"]),
    "n_above": sum(1 for t in meas if t["f0_above"]),
    "pct_in_of_all": round(100 * sum(1 for t in meas if t["f0_in"]) / len(takes), 1),
    "pct_in_of_measurable": round(100 * sum(1 for t in meas if t["f0_in"]) / len(meas), 1),
    "pct_outliers_of_measurable": round(100 * (len(meas) - sum(1 for t in meas if t["f0_in"])) / len(meas), 1),
    "f0_min": min(t["f0_median_hz"] for t in meas), "f0_max": max(t["f0_median_hz"] for t in meas),
    "f0_spread_st": round(st(max(t["f0_median_hz"] for t in meas), min(t["f0_median_hz"] for t in meas)), 2),
}

# per-line take spread
by_line = {}
for lid in [f"L{i}" for i in range(1, 12)]:
    arr = [t for t in takes if t["line"] == lid]
    f0s = [t["f0_median_hz"] for t in arr if t["f0_median_hz"] is not None]
    ch = ours["chosen"][lid]
    by_line[lid] = {
        "style": report["lines"][lid]["style"],
        "takes": [{"file": t["file"], "seed": [a["seed"] for a in report["lines"][lid]["allTakes"] if a["take"] == int(re.search(r"_t(\d+)_", t["file"]).group(1))][0] if re.search(r"_t(\d+)_", t["file"]) else None,
                   "f0_median_hz": t["f0_median_hz"], "f0_range_st": t["f0_range_st"], "f0_std_st": t["f0_std_st"],
                   "wps": round(int(round(0)), 2) if False else None, "dur_s": t["dur_s"],
                   "rms_dynamic_db": t["rms_dynamic_db"], "in_band": t["f0_in"],
                   "chosen": abs(t["dur_s"] - ch["dur_s"]) < 1e-6 and t["f0_median_hz"] == ch["f0_median_hz"]} for t in arr],
        "f0_min": min(f0s) if f0s else None, "f0_max": max(f0s) if f0s else None,
        "f0_spread_st": round(st(max(f0s), min(f0s)), 2) if f0s else None,
        "n_null": sum(1 for t in arr if t["f0_median_hz"] is None),
        "n_meas": len(f0s), "chosen_f0": ch["f0_median_hz"],
        "chosen_is_max": (ch["f0_median_hz"] is not None and f0s and ch["f0_median_hz"] == max(f0s)),
        "chosen_is_min": (ch["f0_median_hz"] is not None and f0s and ch["f0_median_hz"] == min(f0s)),
    }

# style prompt -> no. of words in style, line style diversity; sentence-level stats of script
style_word_counts = {lid: len(report["lines"][lid]["style"].split()) for lid in report["lines"]}
unique_style_words = len({w.lower().strip(",") for e in report["lines"].values() for w in e["style"].split()})

# script sentence length vs Zack target (already in script_ours.json)
script_s = script["language"]
out = {"target_bands_2026": target, "matched_sentence_bands_2026": matched_bands, "matched_sentences": matched,
       "chosen_lines": lines, "chosen_summary": chosen_summary, "take_summary": take_summary,
       "takes_by_line": by_line, "all_takes": takes,
       "style_prompt_word_counts": style_word_counts, "unique_style_words": unique_style_words,
       "script": {"n_words": script_s["n_words"], "n_sentences": script_s["n_sentences"],
                  "avg_sentence_words": script_s["avg_sentence_words"], "max_sentence_words": script_s["max_sentence_words"],
                  "sentence_word_counts": script_s["sentence_word_counts"]}}
(OUT / "s2_ours_vs_target.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

print("TARGET 2026 bands:", {k: (v["p10"], v["median"], v["p90"]) for k, v in target.items()})
print("\nMATCHED sentence bands (2026, sentences >=3.5s, >=8 words, n=%d):" % len(matched), matched_bands)
print("\nCHOSEN summary:", chosen_summary)
print("\nCHOSEN lines:")
for l in lines:
    print(f" {l['id']:3s} t{l['take']} s{l['seed']} dur {l['dur_s']:.2f} wps {l['wps']:.2f}{'*' if l['wps_in'] else ' '} f0 {str(l['f0_median_hz']):>6s}{'*' if l['f0_in'] else ' '} dev {str(l['f0_dev_st']):>5s}st range {str(l['f0_range_st']):>5s}{'*' if l['f0_range_in'] else ' '} std {str(l['f0_std_st']):>4s}{'*' if l['f0_std_in'] else ' '} dyn {l['rms_dynamic_db']:.1f}{'*' if l['rms_dyn_in'] else ' '} pauses {l['pauses_s']} | style: {l['style'][:48]}")
print("\nTAKES summary:", take_summary)
print("\nTAKES by line:")
for lid, b in by_line.items():
    print(f" {lid:3s} n={len(b['takes'])} meas={b['n_meas']} f0 [{b['f0_min']}, {b['f0_max']}] spread {b['f0_spread_st']} st null={b['n_null']} | chosen {b['chosen_f0']} max={b['chosen_is_max']} min={b['chosen_is_min']} | takes {[t['f0_median_hz'] for t in b['takes']]}")
print("\nSTYLE words:", style_word_counts, "unique style words:", unique_style_words)
print("SCRIPT sentences avg/max:", script_s["avg_sentence_words"], script_s["max_sentence_words"], "counts", script_s["sentence_word_counts"])
