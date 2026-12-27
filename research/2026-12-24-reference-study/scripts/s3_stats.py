#!/usr/bin/env python3
"""S3 picture/motion stats for the Zack D. Films reference study.

Reads data/zack/*.json (56 stratified videos), data/ours/film003_video.json and
writes data/analysis/s3_picture_stats.json + prints a readable summary.
All figures in 03-zack-picture-motion.md should come from this script.
"""
import json, glob, sys, math
from pathlib import Path
from datetime import datetime
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
OUT.mkdir(parents=True, exist_ok=True)


def q(xs, p):
    xs = [float(x) for x in xs if x is not None and not (isinstance(x, float) and math.isnan(x))]
    return round(float(np.percentile(xs, p)), 4) if xs else None


def dist(xs):
    return {"n": len(xs), "p10": q(xs, 10), "median": q(xs, 50), "mean": round(float(np.mean(xs)), 4), "p90": q(xs, 90)}


def load_zack():
    recs = []
    for p in sorted(glob.glob(str(ROOT / "data" / "zack" / "*.json"))):
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        d["_file"] = Path(p).stem
        recs.append(d)
    return recs


def year_of(r):
    return int(str(r.get("upload_date"))[:4])


def era_of(r):
    y = year_of(r)
    if y == 2022:
        return "2022"
    if y in (2023, 2024):
        return "2023-24"
    if y == 2025:
        return "2025"
    return "2026"


def soft_change_stats(series, dur, thresholds=(0.12, 0.18, 0.25, 0.30, 0.32)):
    """Count local peaks of hist_diff_series above thresholds -> per-minute rate."""
    arr = np.asarray(series, dtype=float)
    out = {}
    for thr in thresholds:
        c = 0
        for i in range(1, len(arr) - 1):
            if arr[i] >= thr and arr[i] >= arr[i - 1] and arr[i] >= arr[i + 1]:
                c += 1
        out[str(thr)] = {"count": c, "per_min": round(c / max(dur / 60.0, 1e-9), 2)}
    return out


def motion_series_stats(series):
    a = np.asarray(series, dtype=float)
    return {
        "n_samples": int(len(a)),
        "p10": round(float(np.percentile(a, 10)), 3),
        "median": round(float(np.median(a)), 3),
        "p90": round(float(np.percentile(a, 90)), 3),
        "max": round(float(a.max()), 3),
        "frac_lt_0.5": round(float(np.mean(a < 0.5)), 3),
        "frac_lt_1": round(float(np.mean(a < 1.0)), 3),
        "frac_gt_2": round(float(np.mean(a > 2.0)), 3),
        "frac_gt_4": round(float(np.mean(a > 4.0)), 3),
        "frac_gt_6": round(float(np.mean(a > 6.0)), 3),
    }


def robust_motion(series, hist, cuts):
    """Robust / cut-corrected motion (audit round-1 F-B7, F-B9)."""
    a = np.asarray(series, dtype=float)
    n = len(a)
    if n == 0:
        return {}
    p98 = float(np.percentile(a, 98))
    trimmed = a[a <= p98]
    cut_idx = sorted({max(0, min(n - 1, int(round(float(c["t"]) / 0.25)) - 1)) for c in cuts})
    cut_mask = np.zeros(n, dtype=bool)
    for i in cut_idx:
        cut_mask[i] = True
    # +/-1 sample window around each cut
    win = np.zeros(n, dtype=bool)
    for i in cut_idx:
        win[max(0, i - 1):min(n, i + 2)] = True
    tot = float(a.sum())
    return {
        "median": round(float(np.median(a)), 3),
        "p90": round(float(np.percentile(a, 90)), 3),
        "trimmed98_mean": round(float(trimmed.mean()), 3),
        "mean_excl_cut": round(float(a[~cut_mask].mean()), 3),
        "mean_excl_cut_pm1": round(float(a[~win].mean()), 3),
        "cut_share": round(float(a[cut_mask].sum() / tot), 4) if tot else None,
        "cut_pm1_share": round(float(a[win].sum() / tot), 4) if tot else None,
        "n_cut_samples": int(cut_mask.sum()),
    }


def main():
    recs = load_zack()
    our = json.loads((ROOT / "data" / "ours" / "film003_video.json").read_text(encoding="utf-8"))["video"]

    report = {"n_zack": len(recs)}

    # ---- sample description
    years = [year_of(r) for r in recs]
    report["years"] = {str(y): years.count(y) for y in sorted(set(years))}
    eras = [era_of(r) for r in recs]
    report["eras"] = {e: eras.count(e) for e in sorted(set(eras))}
    report["upload_date_min"] = min(str(r["upload_date"]) for r in recs)
    report["upload_date_max"] = max(str(r["upload_date"]) for r in recs)
    report["fps_values"] = sorted({r["video"].get("fps") for r in recs})
    report["res_values"] = sorted({f'{r["video"].get("width")}x{r["video"].get("height")}' for r in recs})

    # ---- core metrics
    def V(r, k):
        return r["video"].get(k)

    core = {
        "duration_s": lambda r: V(r, "duration_s"),
        "n_cuts": lambda r: V(r, "n_cuts"),
        "cuts_per_min": lambda r: V(r, "cuts_per_min"),
        "median_shot_s": lambda r: V(r, "median_shot_s"),
        "motion_mean_px": lambda r: V(r, "motion_mean_px"),
        "motion_p90_px": lambda r: V(r, "motion_p90_px"),
        "motion_frac_strong": lambda r: V(r, "motion_frac_strong"),
        "brightness_mean": lambda r: V(r, "brightness_mean"),
        "contrast_mean": lambda r: V(r, "contrast_mean"),
        "saturation_mean": lambda r: V(r, "saturation_mean"),
        "colorfulness_mean": lambda r: V(r, "colorfulness_mean"),
        "warmcool_mean": lambda r: V(r, "warmcool_mean"),
        "edge_density_mean": lambda r: V(r, "edge_density_mean"),
    }
    report["overall"] = {k: dist([f(r) for r in recs]) for k, f in core.items()}

    # ---- by era
    report["by_era"] = {}
    for e in ["2022", "2023-24", "2025", "2026"]:
        sub = [r for r in recs if era_of(r) == e]
        report["by_era"][e] = {"n": len(sub), **{k: dist([f(r) for r in sub]) for k, f in core.items()}}

    # ---- shot pool
    all_shots = [s for r in recs for s in r["video"].get("shot_lengths_s", [])]
    report["shot_pool"] = dist(all_shots)
    report["shot_pool_extra"] = {
        "n_shots": len(all_shots),
        "frac_le_1s": round(float(np.mean(np.array(all_shots) <= 1.0)), 3),
        "frac_le_2s": round(float(np.mean(np.array(all_shots) <= 2.0)), 3),
        "frac_le_3_5s": round(float(np.mean(np.array(all_shots) <= 3.5)), 3),
        "frac_ge_10s": round(float(np.mean(np.array(all_shots) >= 10.0)), 3),
        "frac_ge_15s": round(float(np.mean(np.array(all_shots) >= 15.0)), 3),
    }
    # per-video share of detected shots <= 3.5 s and >= 10 s
    report["shot_share_per_video"] = {
        "frac_le_3_5s": dist([float(np.mean(np.array(r["video"]["shot_lengths_s"]) <= 3.5)) for r in recs]),
        "frac_ge_10s": dist([float(np.mean(np.array(r["video"]["shot_lengths_s"]) >= 10.0)) for r in recs]),
    }
    # first and last shot lengths (detected)
    firsts = [r["video"]["shot_lengths_s"][0] for r in recs if r["video"]["shot_lengths_s"]]
    lasts = [r["video"]["shot_lengths_s"][-1] for r in recs if r["video"]["shot_lengths_s"]]
    report["first_shot_s"] = dist(firsts)
    report["last_shot_s"] = dist(lasts)

    # ---- soft visual change (histogram-peak proxy) 
    for thr in (0.12, 0.18, 0.25, 0.30, 0.32):
        vals = []
        for r in recs:
            v = r["video"]
            s = soft_change_stats(v["hist_diff_series"], v["duration_s"], (thr,))[str(thr)]
            vals.append(s["per_min"])
        report.setdefault("soft_change_per_min", {})[str(thr)] = dist(vals)
    # pooled count of histogram steps above thresholds (fraction of 0.25 s intervals)
    for thr in (0.12, 0.18, 0.25):
        fr = []
        for r in recs:
            a = np.asarray(r["video"]["hist_diff_series"], dtype=float)
            fr.append(float(np.mean(a >= thr)))
        report.setdefault("soft_change_frac_steps", {})[str(thr)] = dist(fr)

    # ---- motion series stats pooled across videos
    ms_all = []
    for r in recs:
        ms_all.extend(r["video"]["motion_series"])
    report["motion_series_pooled"] = dist(ms_all)
    report["motion_series_pooled_extra"] = {
        "frac_lt_0.5": round(float(np.mean(np.array(ms_all) < 0.5)), 3),
        "frac_lt_1": round(float(np.mean(np.array(ms_all) < 1.0)), 3),
        "frac_gt_2": round(float(np.mean(np.array(ms_all) > 2.0)), 3),
        "frac_gt_4": round(float(np.mean(np.array(ms_all) > 4.0)), 3),
        "frac_gt_6": round(float(np.mean(np.array(ms_all) > 6.0)), 3),
    }
    report["motion_series_per_video"] = dist([motion_series_stats(r["video"]["motion_series"])["median"] for r in recs])
    report["motion_p10_per_video"] = dist([motion_series_stats(r["video"]["motion_series"])["p10"] for r in recs])
    report["motion_p90s_per_video"] = dist([motion_series_stats(r["video"]["motion_series"])["p90"] for r in recs])
    report["motion_max_per_video"] = dist([motion_series_stats(r["video"]["motion_series"])["max"] for r in recs])

    # ---- era trends (Spearman rho of metric vs upload date ordinal)
    dates = np.array([datetime.strptime(str(r["upload_date"]), "%Y%m%d").toordinal() for r in recs], dtype=float)
    try:
        from scipy.stats import spearmanr
        report["trend_vs_date"] = {}
        for k, f in core.items():
            xs = [f(r) for r in recs]
            rho, p = spearmanr(dates, xs)
            report["trend_vs_date"][k] = {"rho": round(float(rho), 3), "p": round(float(p), 5)}
        # correlations with views (exploratory)
        views = [float(r.get("view_count") or 0) for r in recs]
        report["corr_views"] = {}
        extra = {
            "saturation_mean": lambda r: V(r, "saturation_mean"),
            "edge_density_mean": lambda r: V(r, "edge_density_mean"),
            "warmcool_mean": lambda r: V(r, "warmcool_mean"),
            "median_shot_s": lambda r: V(r, "median_shot_s"),
            "motion_mean_px": lambda r: V(r, "motion_mean_px"),
            "cuts_per_min": lambda r: V(r, "cuts_per_min"),
            "contrast_mean": lambda r: V(r, "contrast_mean"),
            "brightness_mean": lambda r: V(r, "brightness_mean"),
            "duration_s": lambda r: V(r, "duration_s"),
        }
        for k, f in extra.items():
            xs = [f(r) for r in recs]
            rho, p = spearmanr(views, xs)
            report["corr_views"][k] = {"rho": round(float(rho), 3), "p": round(float(p), 4)}
        # 2026-only (n=37)
        sub = [r for r in recs if era_of(r) == "2026"]
        report["corr_views_2026"] = {}
        for k, f in extra.items():
            xs = [f(r) for r in sub]
            rho, p = spearmanr([float(r.get("view_count") or 0) for r in sub], xs)
            report["corr_views_2026"][k] = {"rho": round(float(rho), 3), "p": round(float(p), 4)}
    except Exception as e:  # pragma: no cover
        report["trend_error"] = str(e)

    # ---- brightest / darkest / most / least saturated examples
    top = lambda key, n=5, rev=True: [
        {"id": r["id"], "date": str(r["upload_date"]), "value": V(r, key), "title": r["title"]}
        for r in sorted(recs, key=lambda r: V(r, key), reverse=rev)[:n]
    ]
    report["extremes"] = {
        "brightest": top("brightness_mean"),
        "darkest": top("brightness_mean", rev=False),
        "most_saturated": top("saturation_mean"),
        "least_saturated": top("saturation_mean", rev=False),
        "warmest": top("warmcool_mean"),
        "coolest": top("warmcool_mean", rev=False),
        "densest_edges": top("edge_density_mean"),
        "sparsest_edges": top("edge_density_mean", rev=False),
        "most_motion": top("motion_mean_px"),
        "least_motion": top("motion_mean_px", rev=False),
        "most_cuts_per_min": top("cuts_per_min"),
        "fewest_cuts_per_min": top("cuts_per_min", rev=False),
    }

    # ---- per-era extras: soft change, motion series pooled, shot pool
    report["era_extras"] = {}
    for e in ("2022", "2023-24", "2025", "2026"):
        sub = [r for r in recs if era_of(r) == e]
        ms = [x for r in sub for x in r["video"]["motion_series"]]
        shots = [s for r in sub for s in r["video"]["shot_lengths_s"]]
        ex = {
            "n": len(sub),
            "motion_series_pooled": dist(ms),
            "motion_frac_lt_1": round(float(np.mean(np.array(ms) < 1.0)), 3),
            "motion_frac_gt_4": round(float(np.mean(np.array(ms) > 4.0)), 3),
            "shots_pooled": dist(shots),
            "shots_frac_le_3_5s": round(float(np.mean(np.array(shots) <= 3.5)), 3),
            "shots_frac_ge_10s": round(float(np.mean(np.array(shots) >= 10.0)), 3),
            "hist_peaks_per_min": {},
            "hist_frac_steps": {},
        }
        for thr in (0.12, 0.18, 0.25):
            vals = []
            fr = []
            for r in sub:
                v = r["video"]
                vals.append(soft_change_stats(v["hist_diff_series"], v["duration_s"], (thr,))[str(thr)]["per_min"])
                a = np.asarray(v["hist_diff_series"], dtype=float)
                fr.append(float(np.mean(a >= thr)))
            ex["hist_peaks_per_min"][str(thr)] = dist(vals)
            ex["hist_frac_steps"][str(thr)] = dist(fr)
        report["era_extras"][e] = ex

    report["fps_30_ids"] = [r["id"] for r in recs if r["video"].get("fps") == 30.0]
    # effective sampling interval of optical-flow step_m = max(1, round(fps*0.25))
    report["sampling_interval_s"] = {}
    for fps in sorted({r["video"].get("fps") for r in recs} | {30.0}):
        step = max(1, int(round(fps * 0.25)))
        report["sampling_interval_s"][str(fps)] = round(step / fps, 4)
    report["ours_sampling_interval_s"] = round(max(1, int(round(30.0 * 0.25))) / 30.0, 4)

    # ---- ours vs zack
    metrics = {
        "motion_mean_px": "motion_mean_px",
        "motion_p90_px": "motion_p90_px",
        "motion_frac_strong": "motion_frac_strong",
        "cuts_per_min": "cuts_per_min",
        "median_shot_s": "median_shot_s",
        "brightness_mean": "brightness_mean",
        "contrast_mean": "contrast_mean",
        "saturation_mean": "saturation_mean",
        "colorfulness_mean": "colorfulness_mean",
        "warmcool_mean": "warmcool_mean",
        "edge_density_mean": "edge_density_mean",
    }
    comp = {}
    for label, k in metrics.items():
        ref = [float(V(r, k)) for r in recs]
        ov = float(our[k])
        comp[label] = {
            "ours": round(ov, 4),
            "zack_p10": round(float(np.percentile(ref, 10)), 4),
            "zack_median": round(float(np.median(ref)), 4),
            "zack_p90": round(float(np.percentile(ref, 90)), 4),
            "zack_min": round(float(np.min(ref)), 4),
            "zack_max": round(float(np.max(ref)), 4),
            "ratio_to_median": round(ov / float(np.median(ref)), 3),
            "percentile_in_zack": round(float(np.mean(np.array(ref) <= ov) * 100), 1),
            "zack_below_ours_count": int(np.sum(np.array(ref) < ov)),
        }
    report["ours_vs_zack"] = comp
    report["ours_shot_lengths"] = our["shot_lengths_s"]
    report["ours_brightness_p10_p90"] = our["brightness_p10_p90"]
    # brightness dynamic range (p90-p10) distribution for zack
    spans = [r["video"]["brightness_p10_p90"][1] - r["video"]["brightness_p10_p90"][0] for r in recs]
    report["brightness_span_p10_p90_within_video"] = dist(spans)
    report["ours_brightness_span_within_video"] = round(our["brightness_p10_p90"][1] - our["brightness_p10_p90"][0], 2)
    # ours soft-change and motion series
    report["ours_soft_change_per_min"] = soft_change_stats(our["hist_diff_series"], our["duration_s"])
    report["ours_soft_change_frac_steps"] = {
        str(t): round(float(np.mean(np.asarray(our["hist_diff_series"]) >= t)), 3) for t in (0.12, 0.18, 0.25)
    }
    report["ours_motion_series"] = motion_series_stats(our["motion_series"])
    report["ours_motion_series_pooled"] = {
        "p10": report["ours_motion_series"]["p10"],
        "median": report["ours_motion_series"]["median"],
        "p90": report["ours_motion_series"]["p90"],
        "max": report["ours_motion_series"]["max"],
    }
    # same soft-change rate for zack expressed as full-video count per video
    report["soft_change_count_per_video"] = {}
    for thr in (0.12, 0.18, 0.25):
        cs = []
        for r in recs:
            a = np.asarray(r["video"]["hist_diff_series"], dtype=float)
            c = sum(1 for i in range(1, len(a) - 1) if a[i] >= thr and a[i] >= a[i - 1] and a[i] >= a[i + 1])
            cs.append(c)
        report["soft_change_count_per_video"][str(thr)] = dist(cs)

    # ---- robust / cut-corrected motion (audit round-1 F-B7, F-B9)
    rm = {r["id"]: robust_motion(r["video"]["motion_series"], r["video"]["hist_diff_series"], r["video"].get("cuts", [])) for r in recs}
    report["robust_motion"] = {
        "per_clip": rm,
        "trimmed98_mean": dist([v["trimmed98_mean"] for v in rm.values()]),
        "median_of_series": dist([v["median"] for v in rm.values()]),
        "cut_share": dist([v["cut_share"] for v in rm.values()]),
        "cut_pm1_share": dist([v["cut_pm1_share"] for v in rm.values()]),
        "mean_excl_cut": dist([v["mean_excl_cut"] for v in rm.values()]),
    }
    report["robust_motion_by_era"] = {}
    for e in ("2022", "2023-24", "2025", "2026"):
        sub = [r for r in recs if era_of(r) == e]
        report["robust_motion_by_era"][e] = {
            "cut_share": dist([rm[r["id"]]["cut_share"] for r in sub]),
            "trimmed98_mean": dist([rm[r["id"]]["trimmed98_mean"] for r in sub]),
            "median_of_series": dist([rm[r["id"]]["median"] for r in sub]),
        }
    our_rm = robust_motion(our["motion_series"], our["hist_diff_series"], our["cuts"])
    report["ours_robust_motion"] = our_rm
    for key, out_key, arr in (("trimmed98_mean", "trimmed98_mean", [v["trimmed98_mean"] for v in rm.values()]),
                              ("median", "median_of_series", [v["median"] for v in rm.values()]),
                              ("mean_excl_cut", "mean_excl_cut", [v["mean_excl_cut"] for v in rm.values()])):
        ov = our_rm[key]
        our_rm[out_key + "_pctile"] = round(float(np.mean(np.array(arr) <= ov) * 100), 1)
        our_rm[out_key + "_zack_p10"] = round(float(np.percentile(arr, 10)), 3)
        our_rm[out_key + "_zack_min"] = round(float(np.min(arr)), 3)

    # ---- 2026 quantiles and pass rates for gate boxes (audit round-1 F-B1, F-B4, F-B15)
    r26 = [r for r in recs if era_of(r) == "2026"]

    def q26(key, q):
        return round(float(np.percentile([V(r, key) for r in r26], q)), 4)

    span26 = [float(V(r, "brightness_p10_p90")[1]) - float(V(r, "brightness_p10_p90")[0]) for r in r26]
    peaks_path = OUT / "s3_sheet_changes.json"
    peaks = {}
    if peaks_path.exists():
        sc = json.loads(peaks_path.read_text(encoding="utf-8"))
        peaks = {k: v for k, v in sc.get("videos", {}).items()}
    report["q2026"] = {k: {"p10": q26(k, 10), "p25": q26(k, 25), "p50": q26(k, 50), "p75": q26(k, 75), "p90": q26(k, 90)}
                       for k in ("duration_s", "motion_mean_px", "motion_p90_px", "motion_frac_strong", "cuts_per_min",
                                 "median_shot_s", "brightness_mean", "contrast_mean", "saturation_mean",
                                 "colorfulness_mean", "warmcool_mean", "edge_density_mean")}
    report["q2026"]["brightness_span"] = {"p10": round(float(np.percentile(span26, 10)), 2),
                                           "p25": round(float(np.percentile(span26, 25)), 2),
                                           "p50": round(float(np.median(span26)), 2),
                                           "p75": round(float(np.percentile(span26, 75)), 2),
                                           "p90": round(float(np.percentile(span26, 90)), 2)}
    if peaks:
        report["q2026"]["sheet_raw_jumps_per_min"] = {
            k: round(float(np.percentile([peaks[r["id"]]["jumps_ge_0.20_per_min"] for r in r26 if r["id"] in peaks], q)), 2)
            for k, q in (("p10", 10), ("p50", 50), ("p90", 90))}
        report["q2026"]["sheet_peaks_per_min"] = {
            k: round(float(np.percentile([peaks[r["id"]]["peaks_ge_0.20_per_min"] for r in r26 if r["id"] in peaks], q)), 2)
            for k, q in (("p10", 10), ("p50", 50), ("p90", 90))}

    # 05-style point gates evaluated on the 25 2026 reference clips
    def span_of(r):
        return float(V(r, "brightness_p10_p90")[1]) - float(V(r, "brightness_p10_p90")[0])

    point_gates = {
        "duration_s": (40, 45), "motion_mean_px": (4.0, 5.2), "motion_p90_px": (7, 1e9), "motion_frac_strong": (0.30, 1),
        "cuts_per_min": (3, 8), "brightness_mean": (95, 115), "contrast_mean": (42, 54),
        "saturation_mean": (90, 115), "colorfulness_mean": (48, 70), "warmcool_mean": (-0.10, 0.10),
        "edge_density_mean": (0.070, 0.090), "brightness_span": (55, 90),
    }
    look_keys = ["motion_mean_px", "motion_p90_px", "motion_frac_strong", "brightness_mean", "contrast_mean",
                 "saturation_mean", "colorfulness_mean", "warmcool_mean", "edge_density_mean", "brightness_span"]

    def val26(r, k):
        return span_of(r) if k == "brightness_span" else float(V(r, k))

    def pass_count(fn):
        return int(sum(1 for r in r26 if fn(r)))

    res = {"n": len(r26)}
    per = {}
    for k, (lo, hi) in point_gates.items():
        per[k] = pass_count(lambda r, k=k, lo=lo, hi=hi: lo <= val26(r, k) <= hi)
    res["point_gate_pass_of_25"] = per
    res["point_all_look_10_pass"] = pass_count(lambda r: all(point_gates[k][0] <= val26(r, k) <= point_gates[k][1] for k in look_keys))
    res["point_all_12_pass"] = pass_count(lambda r: all(point_gates[k][0] <= val26(r, k) <= point_gates[k][1] for k in point_gates))
    if peaks:
        res["point_peaks_18_22_pass"] = pass_count(lambda r: r["id"] in peaks and 18 <= peaks[r["id"]]["peaks_ge_0.20_per_min"] <= 22)
        res["point_quiet_le3_pass"] = pass_count(lambda r: r["id"] in peaks and peaks[r["id"]]["longest_stretch_lt_0.20_s"] <= 3)
    # population-consistent bands: 2026 p10-p90 of the 25 clips themselves
    bands = {}
    for k in list(point_gates.keys()) + ["brightness_span"]:
        xs = [val26(r, k) for r in r26 if not (k == "brightness_span")]
        if k == "brightness_span":
            xs = span26
        bands[k] = (float(np.percentile(xs, 10)), float(np.percentile(xs, 90)))
    res["p10_p90_bands_2026"] = {k: [round(a, 4), round(b, 4)] for k, (a, b) in bands.items()}
    res["p10_p90_band_pass_of_25"] = {k: pass_count(lambda r, k=k, a=a, b=b: a <= val26(r, k) <= b) for k, (a, b) in bands.items()}
    res["p10_p90_all_look_10_pass"] = pass_count(lambda r: all(bands[k][0] <= val26(r, k) <= bands[k][1] for k in look_keys))
    res["p10_p90_all_bands_pass"] = pass_count(lambda r: all(bands[k][0] <= val26(r, k) <= bands[k][1] for k in bands))
    report["gate_pass_2026"] = res

    (OUT / "s3_picture_stats.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")

    # ---------------- readable print
    def show(title, d):
        print(f"\n== {title}")
        for k, v in d.items():
            if isinstance(v, dict) and "median" in v:
                print(f"  {k:28s} p10={v['p10']}  med={v['median']}  p90={v['p90']}  mean={v['mean']}")
            else:
                print(f"  {k}: {v}")

    print("years", report["years"], "eras", report["eras"], "fps", report["fps_values"], "res", report["res_values"])
    show("overall (n=56)", report["overall"])
    for e in ("2022", "2023-24", "2025", "2026"):
        show(f"era {e} (n={report['by_era'][e]['n']})", report["by_era"][e])
    print("\nshot pool:", report["shot_pool"], report["shot_pool_extra"])
    print("first shot:", report["first_shot_s"])
    print("last shot:", report["last_shot_s"])
    print("shot share per video:", report["shot_share_per_video"])
    print("\nsoft change per min:", json.dumps(report["soft_change_per_min"]))
    print("soft change frac steps:", json.dumps(report["soft_change_frac_steps"]))
    print("soft change count per video:", json.dumps(report["soft_change_count_per_video"]))
    print("\nmotion series pooled:", report["motion_series_pooled"], report["motion_series_pooled_extra"])
    print("motion per-video median of series medians:", report["motion_series_per_video"])
    print("motion per-video p10:", report["motion_p10_per_video"])
    print("motion per-video p90:", report["motion_p90s_per_video"])
    print("motion per-video max:", report["motion_max_per_video"])
    print("\ntrend vs date (Spearman):", json.dumps(report.get("trend_vs_date", {}), indent=0))
    print("\ncorr views:", json.dumps(report.get("corr_views", {}), indent=0))
    print("\ncorr views 2026:", json.dumps(report.get("corr_views_2026", {}), indent=0))
    print("\nextremes:")
    for k, v in report["extremes"].items():
        print(" ", k, [(x["id"], x["date"], x["value"]) for x in v])
    print("\nBRIGHTNESS SPAN within video:", report["brightness_span_p10_p90_within_video"], "ours:", report["ours_brightness_span_within_video"])
    print("\nOURS vs ZACK:")
    for k, v in comp.items():
        print(f"  {k:22s} ours={v['ours']}  z p10={v['zack_p10']} med={v['zack_median']} p90={v['zack_p90']}  ratio={v['ratio_to_median']}  pctile={v['percentile_in_zack']}")
    print("\nours shots:", report["ours_shot_lengths"])
    print("ours soft change:", json.dumps(report["ours_soft_change_per_min"]), report["ours_soft_change_frac_steps"])
    print("ours motion series:", report["ours_motion_series"])
    print("\nper-era extras:")
    for e in ("2022", "2023-24", "2025", "2026"):
        ex = report["era_extras"][e]
        print(f"  [{e}] motion pooled p10/med/p90 = {ex['motion_series_pooled']['p10']}/{ex['motion_series_pooled']['median']}/{ex['motion_series_pooled']['p90']}  <1px={ex['motion_frac_lt_1']} >4px={ex['motion_frac_gt_4']}")
        print(f"        shots pooled med={ex['shots_pooled']['median']} p90={ex['shots_pooled']['p90']} n={ex['shots_pooled']['n']} <=3.5s={ex['shots_frac_le_3_5s']} >=10s={ex['shots_frac_ge_10s']}")
        print(f"        hist peaks/min med @0.12={ex['hist_peaks_per_min']['0.12']['median']} @0.18={ex['hist_peaks_per_min']['0.18']['median']} @0.25={ex['hist_peaks_per_min']['0.25']['median']} ; frac steps med @0.12={ex['hist_frac_steps']['0.12']['median']}")
    print("fps 30 ids:", report["fps_30_ids"])
    print("sampling intervals:", report["sampling_interval_s"], "ours:", report["ours_sampling_interval_s"])
    print("\nROBUST MOTION: trimmed98_mean p10/med/p90 =", [report["robust_motion"]["trimmed98_mean"][k] for k in ("p10", "median", "p90")],
          "| median_of_series p10/med/p90 =", [report["robust_motion"]["median_of_series"][k] for k in ("p10", "median", "p90")],
          "| cut_share p10/med/p90 =", [report["robust_motion"]["cut_share"][k] for k in ("p10", "median", "p90")])
    for e in ("2022", "2023-24", "2025", "2026"):
        print("  cut_share", e, report["robust_motion_by_era"][e]["cut_share"], "trimmed98 med", report["robust_motion_by_era"][e]["trimmed98_mean"]["median"])
    print("OURS robust:", json.dumps(report["ours_robust_motion"]))
    print("\nQ2026:", json.dumps(report["q2026"]))
    if "gate_pass_2026" in report:
        g = report["gate_pass_2026"]
        print("\nGATE PASS (2026 n=25):")
        print("  point gates:", g["point_gate_pass_of_25"])
        print("  all 10 look (point):", g["point_all_look_10_pass"], "all 12 (point):", g["point_all_12_pass"],
              "| peaks 18-22:", g.get("point_peaks_18_22_pass"), "quiet<=3:", g.get("point_quiet_le3_pass"))
        print("  p10-p90 bands:", g["p10_p90_bands_2026"])
        print("  p10-p90 band pass:", g["p10_p90_band_pass_of_25"], "all look 10:", g["p10_p90_all_look_10_pass"], "all bands:", g["p10_p90_all_bands_pass"])


if __name__ == "__main__":
    main()
