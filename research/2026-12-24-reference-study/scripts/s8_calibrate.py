#!/usr/bin/env python3
"""S8: calibrate anchor/per-line gate thresholds from stored 2026 Zack JSON only.

Outputs data/analysis/s8_calibration.json. No audio, no project files modified.
"""
import json, math, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def pct(xs, q):
    xs = [x for x in xs if x is not None and not (isinstance(x, float) and math.isnan(x))]
    return float(np.percentile(xs, q)) if xs else None


def summ(xs, nd=2):
    xs = [x for x in xs if x is not None and not (isinstance(x, float) and math.isnan(x))]
    if not xs:
        return {"n": 0}
    r = lambda v: round(float(v), nd)
    return {"n": len(xs), "min": r(min(xs)), "p10": r(pct(xs, 10)), "p25": r(pct(xs, 25)),
            "median": r(np.median(xs)), "p75": r(pct(xs, 75)), "p90": r(pct(xs, 90)),
            "max": r(max(xs)), "mean": r(np.mean(xs))}


z = json.loads((OUT / "s2_zack_prosody.json").read_text(encoding="utf-8"))
cur = [r for r in z["rows"] if r["era"] == "2026" and not r["special"]]
ids = [r["id"] for r in cur]
raw = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "data" / "zack").glob("*.json"))}


def phrase_iqr(vals_t, win=2.0, hop=None, min_n=4):
    if not vals_t:
        return None, 0
    t_end = vals_t[-1][0]
    step = win if hop is None else hop
    meds = []
    t = 0.0
    while t + win <= t_end + 1e-9:
        vs = [f for (tt, f) in vals_t if t <= tt < t + win]
        if len(vs) >= min_n:
            meds.append(float(np.median(vs)))
        t += step
    if len(meds) < 3:
        return None, len(meds)
    lmed = np.log2(meds)
    return float((np.percentile(lmed, 75) - np.percentile(lmed, 25)) * 12.0), len(meds)


iqr_nonoverlap, iqr_slide, nwin, rows = [], [], [], []
for vid in ids:
    a = raw[vid]["audio"]
    f0s = a.get("f0_series_hz") or []
    step = a.get("f0_series_step_s") or 0.128
    t0 = a.get("f0_series_start_s") or 0.0
    vals_t = [(t0 + i * step, v) for i, v in enumerate(f0s) if v is not None]
    v, n = phrase_iqr(vals_t)
    if v is not None:
        iqr_nonoverlap.append(v)
        nwin.append(n)
        rows.append({"id": vid, "iqr_st": round(v, 2), "n_phrases": n})
    v2, _ = phrase_iqr(vals_t, hop=0.5)
    if v2 is not None:
        iqr_slide.append(v2)


def pass_counts(xs, cuts):
    return {f"le_{c}st": sum(1 for v in xs if v <= c) for c in cuts}


anchor = {
    "phrase_iqr_2s_nonoverlap_st": {**summ(iqr_nonoverlap), **pass_counts(iqr_nonoverlap, [2.0, 4.0, 5.0]),
                                   "by_clip": rows},
    "phrase_iqr_2s_slide05_st": {**summ(iqr_slide), **pass_counts(iqr_slide, [2.0, 4.0, 5.0])},
    "voiced_frames_pct_delivered": {**summ([raw[i]["audio"].get("voiced_frames_pct") for i in ids]),
                                    "pass_ge_50": sum(1 for i in ids if (raw[i]["audio"].get("voiced_frames_pct") or 0) >= 50),
                                    "pass_ge_30": sum(1 for i in ids if (raw[i]["audio"].get("voiced_frames_pct") or 0) >= 30),
                                    "pass_ge_15": sum(1 for i in ids if (raw[i]["audio"].get("voiced_frames_pct") or 0) >= 15)},
    "clip_f0_median_hz": summ([raw[i]["audio"]["f0_median_hz"] for i in ids]),
    "clip_f0_range_st": summ([raw[i]["audio"]["f0_range_p10_p90_st"] for i in ids]),
    "clip_f0_std_st": summ([raw[i]["audio"]["f0_std_st"] for i in ids]),
    "pause_max_s": summ([raw[i]["audio"]["pauses"]["max_s"] for i in ids]),
    "pause_rate_p25_per_s": summ([raw[i]["audio"]["pauses"]["count_ge_0.25"] / raw[i]["audio"]["speech_span_s"] for i in ids]),
    "speech_density": summ([raw[i]["audio"]["speech_span_s"] / raw[i]["audio"]["duration_s"] for i in ids]),
}

wcp = json.loads((OUT / "s2_within_clip_pitch.json").read_text(encoding="utf-8"))
within = wcp["within_clip_sentence_median_spread_st"]

vp = json.loads((OUT / "s2_zack_pitch_verify.json").read_text(encoding="utf-8"))
sent26 = [s for r in vp if r["id"] in ids for s in r.get("sentences", [])]
ovt = json.loads((OUT / "s2_ours_vs_target.json").read_text(encoding="utf-8"))
matched_sent = ovt.get("matched_sentences", [])
chosen = ovt.get("chosen_lines", [])
takes = ovt.get("all_takes", [])

per_sentence = {}
for name, rows_, keys in [
    ("matched_sentence_n%d" % len(matched_sent), matched_sent, ["f0_median_hz", "f0_range_st", "f0_std_st", "dur_s"]),
    ("all_2026_sentence_n%d" % len([s for s in sent26 if s.get("f0_med_hz") is not None]), sent26,
     ["f0_med_hz", "sentence_wps", "end_delta_lastword_st", "end_delta_25_st", "final_word_lengthening"]),
]:
    for k in keys:
        xs = [r.get(k) for r in rows_ if r.get(k) is not None]
        if not xs:
            continue
        lo, hi = pct(xs, 10), pct(xs, 90)
        lo5, hi95 = pct(xs, 5), pct(xs, 95)
        per_sentence[f"{name}.{k}"] = {
            **summ(xs), "n": len(xs),
            "pair_p10_p90": [round(lo, 2), round(hi, 2)],
            "share_in_p10_p90": round(sum(1 for x in xs if lo <= x <= hi) / len(xs), 3),
            "pair_p5_p95": [round(lo5, 2), round(hi95, 2)],
            "share_in_p5_p95": round(sum(1 for x in xs if lo5 <= x <= hi95) / len(xs), 3),
        }

p_fail_note = {}
for key, ps in per_sentence.items():
    p = ps["share_in_p10_p90"]
    p5 = ps["share_in_p5_p95"]
    p_fail_note[key] = {
        "p_single_line_p10_p90": p,
        "p_all_11_lines_p10_p90": round(p ** 11, 5),
        "p_all_4_pilot_lines_p10_p90": round(p ** 4, 4),
        "p_single_line_p5_p95": p5,
        "p_all_11_lines_p5_p95": round(p5 ** 11, 5),
    }

band_options = {}
for k in ["f0_median_hz", "f0_range_st", "f0_std_st"]:
    xs = [m.get(k) for m in matched_sent if m.get(k) is not None]
    opts = {}
    for name, lo, hi in [("p10_p90", pct(xs, 10), pct(xs, 90)), ("p5_p95", pct(xs, 5), pct(xs, 95)),
                         ("min_max", min(xs), max(xs)), ("broad_110_195", 110.0, 195.0)]:
        if name.startswith("broad") and k != "f0_median_hz":
            continue
        vals = [c.get(k) for c in chosen]
        ok = [v is not None and lo <= v <= hi for v in vals]
        tvals = [t.get(k) for t in takes]
        tok = [v is not None and lo <= v <= hi for v in tvals]
        opts[name] = {"lo": round(lo, 2), "hi": round(hi, 2),
                      "chosen_pass": sum(ok), "chosen_n": len(vals),
                      "chosen_pass_rate": round(sum(ok) / len(vals), 3),
                      "takes_pass": sum(tok), "takes_n": len(tvals),
                      "takes_pass_rate": round(sum(tok) / len(tvals), 3),
                      "zack_sentence_share": round(sum(1 for x in xs if lo <= x <= hi) / len(xs), 3)}
    band_options[k] = opts

# six-gate joint pass on 33 old takes using calibrated bands vs old bands
gates_old = {"f0": (125.91, 175.35), "range": (7.83, 16.11), "std": (3.80, 6.28),
             "wps": (2.67, 3.10), "rms": (12.59, 16.47), "voiced": (15.0, 999)}

out = {
    "n_2026_narrated": len(ids),
    "anchor_analogues": anchor,
    "within_clip_sentence_median_spread_st": within,
    "per_sentence_2026": per_sentence,
    "all_lines_gate_probability_if_p10_p90": p_fail_note,
    "chosen_old_vs_bands": band_options,
    "matched_sentence_rows_n": len(matched_sent),
    "matched_sentence_summ": {k: summ([m.get(k) for m in matched_sent]) for k in ["f0_range_st", "f0_std_st", "f0_median_hz", "dur_s"]},
    "old_gate_bands_used_for_reference": {
        "f0": [125.9, 175.4], "range": [7.8, 16.1], "std": [3.8, 6.3], "wps": [2.67, 3.10],
        "rms": [12.6, 16.5], "voiced_min": 15.0},
}
(OUT / "s8_calibration.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: out[k] for k in ["per_sentence_2026", "all_lines_gate_probability_if_p10_p90", "chosen_old_vs_bands"]}, ensure_ascii=False, indent=1))
