#!/usr/bin/env python3
"""transition_qa.py - frame-sampled composition-change / transition QA for a rendered MP4.

Clean-room implementation.  Method ideas are borrowed from two tool reviews:
  * T12 (research/2026-12-25-tool-review/T12-rea-video.md): rea-video's
    offline shot-boundary / transition-QA concept (hist + thumbnail change,
    hard-cut vs. gradual transition spans) used only as an independent
    cross-check on our own film.  No rea-video code is copied.
  * T7 (research/2026-12-25-tool-review/T7-openmontage.md): the "structured
    QA gate with explicit PASS/FAIL rows" idea.  OpenMontage is AGPL-3.0 and
    no code or schema from it is copied.
The detector itself is adapted from our own reference-study s7_cuts.py logic
(mean-thumbnail edge novelty at sampled frames, endpoint distance gate,
isolated single-step hard-cut test, brightness-extreme fade test), resampled
here to ~10 fps instead of 30 fps native so it runs quickly on 1080p renders.

Measured Film 003 target grammar (07-frame-level-motion-captions.md TL;DR):
  - ~31.9 composition changes/min                 -> gate 26-36 /min
  - >=95% continuous reframes (fast/slow reframe) -> gate >=95%
  - 0-1 hard cuts for a ~45 s film                -> gate <= 1 per 45 s
  - rhythm ~1.4 s, no dead stretch                -> gate max gap <= 3.5 s
  - no accidental fade/dissolve                   -> gate 0 (warn at 1)

Usage:
  python transition_qa.py VIDEO.mp4
  python transition_qa.py VIDEO.mp4 --json
  python transition_qa.py VIDEO.mp4 --out out/transition_qa.json
  python transition_qa.py VIDEO.mp4 --fps 10 --target-changes-min 26 36 \
         --max-hard 1 --min-continuous 0.95 --max-quiet 3.5

Exit code is 1 if any gate row is FAIL, else 0 (use --no-fail-exit to always
exit 0).  --out writes the full JSON (including "change_points", which
beat_visual_check.py can consume via --changes).
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import cv2
import numpy as np

WORK_H = 480                 # work frame height (width follows aspect ratio)
THUMB_W, THUMB_H = 24, 12    # thumbnail size used for distance / change points
D_MIN = 0.075                # minimum endpoint thumbnail distance for a change
UP_FRAC = 0.64               # ignore lower caption band for change detection
MIN_SPACING_S = 0.45         # merge edge-novelty peaks closer than this
HARD_NEIGHBOR_MAX = 0.045    # thumbnail delta allowed next to an isolated cut


def thumb_dist(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.mean(np.abs(a - b)) / 255.0)


def _thumb_med(thumb: np.ndarray, s: int, e: int) -> np.ndarray:
    n = len(thumb)
    s = max(0, min(n - 1, s))
    e = max(s + 1, min(n, e))
    return np.median(thumb[s:e], axis=0)


def _percentile(a: np.ndarray, q: float):
    if a is None or len(a) == 0:
        return None
    return round(float(np.percentile(a, q)), 4)


def analyze_video(path: str, target_fps: float = 10.0, debug: bool = False) -> dict:
    """Analyse VIDEO at ~target_fps and return measured change points + summary."""
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise RuntimeError("OpenCV could not open video: %s" % path)
    fps0 = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
    w0 = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h0 = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if fps0 <= 0 or w0 <= 0 or h0 <= 0:
        cap.release()
        raise RuntimeError("Invalid video metadata: fps=%r size=%rx%r" % (fps0, w0, h0))
    step = max(1, int(round(fps0 / max(target_fps, 0.1))))
    fps = fps0 / step
    work_h = WORK_H
    work_w = max(16, int(round(w0 * work_h / float(h0))))
    up_h = max(4, int(UP_FRAC * work_h))

    thumbs = []
    mads = []
    chgs = []
    hists = []
    bright = []
    prev_gray = None
    prev_hsv = None
    fi = 0
    while True:
        if not cap.grab():
            break
        if fi % step != 0:
            fi += 1
            continue
        ok, frame = cap.retrieve()
        if not ok:
            break
        im = cv2.resize(frame, (work_w, work_h), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
        th = cv2.resize(im, (THUMB_W, THUMB_H), interpolation=cv2.INTER_AREA).astype(np.float32)
        thumbs.append(th)
        bright.append(float(gray.mean()))
        if prev_gray is None:
            mads.append(0.0)
            chgs.append(0.0)
            hists.append(0.0)
        else:
            d = np.abs(gray.astype(np.int16) - prev_gray.astype(np.int16))
            mads.append(float(d[:up_h].mean() / 255.0))
            chgs.append(float((d[:up_h] > 25).mean()))
            h_cur = cv2.calcHist([hsv[:up_h]], [0, 1, 2], None, [8, 8, 8],
                                 [0, 180, 0, 256, 0, 256]).flatten()
            h_prev = cv2.calcHist([prev_hsv[:up_h]], [0, 1, 2], None, [8, 8, 8],
                                  [0, 180, 0, 256, 0, 256]).flatten()
            h_cur /= max(h_cur.sum(), 1.0)
            h_prev /= max(h_prev.sum(), 1.0)
            hists.append(float(0.5 * np.abs(h_cur - h_prev).sum()))
        prev_gray = gray
        prev_hsv = hsv
        fi += 1
    cap.release()

    n = len(thumbs)
    if n < 3:
        raise RuntimeError("Video too short / no frames decoded: %s" % path)
    thumb = np.array(thumbs, dtype=np.float32)
    mad_u = np.array(mads, dtype=np.float32)
    chg_u = np.array(chgs, dtype=np.float32)
    hist_u = np.array(hists, dtype=np.float32)
    bright_a = np.array(bright, dtype=np.float32)
    dur = n / fps
    td = np.zeros(n, dtype=np.float32)
    for k in range(1, n):
        td[k] = thumb_dist(thumb[k - 1], thumb[k])

    md = float(np.median(mad_u[1:]))
    cd = float(np.median(chg_u[1:]))

    # ---- edge novelty of mean thumbnails: mean thumb [t-0.3, t) vs [t, t+0.3) ----
    cs = np.concatenate([np.zeros((1, THUMB_H, THUMB_W, 3), dtype=np.float64),
                         np.cumsum(thumb.astype(np.float64), axis=0)])
    w = max(2, int(round(0.30 * fps)))
    grid_fi = np.arange(w, max(w + 1, n - w))
    ed = np.zeros(len(grid_fi), dtype=np.float64)
    for q, gf in enumerate(grid_fi):
        mb = (cs[gf] - cs[gf - w]) / float(w)
        ma = (cs[gf + w] - cs[gf]) / float(w)
        ed[q] = thumb_dist(mb, ma)
    ed_med = float(np.median(ed)) if len(ed) else 0.0
    ed_thr = max(0.09, 1.5 * ed_med)

    raw_peaks = []
    q = 0
    m_ed = len(ed)
    while q < m_ed:
        if ed[q] >= ed_thr:
            q2 = q
            while q2 < m_ed and ed[q2] >= ed_thr:
                q2 += 1
            kb = q + int(np.argmax(ed[q:q2]))
            raw_peaks.append((float(grid_fi[kb] / fps), float(ed[kb]), int(grid_fi[kb])))
            q = q2
        else:
            q += 1
    raw_peaks.sort(key=lambda x: x[0])
    peaks = []
    for pk in raw_peaks:
        if peaks and pk[0] - peaks[-1][0] < MIN_SPACING_S:
            if pk[1] > peaks[-1][1]:
                peaks[-1] = pk
        else:
            peaks.append(pk)

    k_med = max(1, int(round(0.17 * fps)))

    def classify(tpk: float, gf: int) -> dict:
        lo = max(1, gf - int(round(0.55 * fps)))
        hi = min(n, gf + int(round(0.55 * fps)) + 1)
        loc_m = float(np.median(mad_u[lo:hi])) if hi > lo else md
        loc_c = float(np.median(chg_u[lo:hi])) if hi > lo else cd
        am = max(0.035, 1.6 * loc_m)
        ac = max(0.08, 1.6 * loc_c)
        s0 = max(1, gf - int(round(0.45 * fps)))
        s1 = min(n, gf + int(round(0.45 * fps)) + 1)

        # Isolated one-sample jump with quiet neighbours => hard cut.
        hard_f = None
        f_lo = max(2, gf - int(round(0.35 * fps)))
        f_hi = min(n - 2, gf + int(round(0.35 * fps)) + 1)
        for f in range(f_lo, f_hi):
            mf = float(mad_u[f])
            cf = float(chg_u[f])
            if (mf >= max(0.10, 4.0 * loc_m) and cf >= 0.32 and
                    float(td[f]) >= max(0.08, 2.2 * max(float(td[f - 1]), float(td[f + 1]))) and
                    float(td[f - 1]) <= HARD_NEIGHBOR_MAX and
                    float(td[f + 1]) <= HARD_NEIGHBOR_MAX and
                    float(td[f]) >= 0.10 and
                    float(mad_u[f - 1]) <= 0.55 * mf and float(mad_u[f + 1]) <= 0.55 * mf):
                hard_f = f
                break

        if hard_f is not None:
            ra = rb = hard_f
            length = 1
        else:
            act = (mad_u[s0:s1] >= am) | (chg_u[s0:s1] >= ac)
            runs = []
            j = 0
            while j < len(act):
                if act[j]:
                    end = j
                    jj = j + 1
                    gap = 0
                    while jj < len(act):
                        if act[jj]:
                            end = jj
                            gap = 0
                        else:
                            gap += 1
                            if gap > 2:
                                break
                        jj += 1
                    runs.append((s0 + j, s0 + end))
                    j = end + 1
                else:
                    j += 1
            if runs:
                ra, rb = min(runs, key=lambda r: abs((r[0] + r[1]) / 2.0 - gf))
                length = rb - ra + 1
            else:
                ra = rb = gf
                length = 1
        dur_ep = length / fps
        pm = float(np.max(mad_u[ra:rb + 1]))
        pc = float(np.max(chg_u[ra:rb + 1]))
        b_before = float(np.median(bright_a[max(0, ra - 4):ra])) if ra > 0 else float(bright_a[0])
        b_after = float(np.median(bright_a[rb:min(n, rb + 4)]))
        b_min = float(np.min(bright_a[max(0, ra - 2):min(n, rb + 3)]))
        b_max = float(np.max(bright_a[max(0, ra - 2):min(n, rb + 3)]))
        pre = _thumb_med(thumb, ra - k_med, ra)
        post = _thumb_med(thumb, rb, rb + k_med)
        edist = thumb_dist(pre, post)
        extreme = ((b_min < 24 and min(b_before, b_after) - b_min > 25) or
                   (b_max > 235 and b_max - max(b_before, b_after) > 25))
        if hard_f is not None:
            typ = "hard_cut"
        elif extreme:
            typ = "fade"
        elif dur_ep <= 0.50:
            typ = "fast_reframe"
        elif pm <= 2.0 * loc_m + 0.005:
            typ = "dissolve_or_gradual"
        else:
            typ = "long_reframe"
        t = round(float(ra / fps) if hard_f is not None else tpk, 3)
        return {
            "t": t, "f": int(ra), "f_end": int(rb),
            "dur_frames": int(length), "dur_s": round(float(dur_ep), 3),
            "type": typ, "endpoint_dist": round(edist, 4),
            "peak_mad": round(pm, 4), "peak_chg": round(pc, 3),
            "local_median_mad": round(loc_m, 4),
            "bri_before": round(b_before, 1), "bri_after": round(b_after, 1),
            "bri_min": round(b_min, 1), "bri_max": round(b_max, 1),
        }

    change_points = []
    for (tpk, edv, gf) in peaks:
        cp = classify(tpk, gf)
        cp["edge_novelty"] = round(edv, 4)
        change_points.append(cp)
    change_points.sort(key=lambda c: c["t"])
    kept = []
    for cp in change_points:
        if cp["endpoint_dist"] < D_MIN:
            continue
        if kept and cp["t"] - kept[-1]["t"] < 0.35:
            continue
        kept.append(cp)
    change_points = kept

    counts = {"hard_cut": 0, "fast_reframe": 0, "long_reframe": 0,
              "dissolve_or_gradual": 0, "fade": 0}
    for cp in change_points:
        counts[cp["type"]] = counts.get(cp["type"], 0) + 1
    n_changes = len(change_points)
    cont = counts["fast_reframe"] + counts["long_reframe"] + counts["dissolve_or_gradual"]
    times = [c["t"] for c in change_points]
    bounds = [0.0] + times + [round(dur, 3)]
    intervals = [round(b - a, 3) for a, b in zip(bounds, bounds[1:])]
    longest = max(intervals) if intervals else dur
    longest_at = 0.0
    if intervals:
        k = int(np.argmax(intervals))
        longest_at = bounds[k]

    md_safe = max(md, 1e-9)
    cd_safe = max(cd, 1e-9)
    step_active = (mad_u[1:] >= max(0.03, 2.5 * md_safe)) | (chg_u[1:] >= max(0.06, 2.5 * cd_safe))
    move_peak = float(np.percentile(mad_u[1:], 95))
    motion = {
        "step_mad_mean": round(float(np.mean(mad_u[1:])), 4),
        "step_mad_median": round(float(np.median(mad_u[1:])), 4),
        "step_mad_p95": round(move_peak, 4),
        "step_mad_max": round(float(np.max(mad_u[1:])), 4),
        "step_changed_frac_mean": round(float(np.mean(chg_u[1:])), 4),
        "step_changed_frac_median": round(float(np.median(chg_u[1:])), 4),
        "step_changed_frac_p95": round(float(np.percentile(chg_u[1:], 95)), 4),
        "step_hist_l1_mean": round(float(np.mean(hist_u[1:])), 4),
        "active_step_fraction": round(float(np.mean(step_active)), 3),
        "brightness_mean": round(float(np.mean(bright_a)), 1),
        "brightness_min": round(float(np.min(bright_a)), 1),
        "brightness_max": round(float(np.max(bright_a)), 1),
    }

    per_min = 60.0 / dur if dur > 0 else 0.0
    return {
        "file": os.path.abspath(path),
        "width": w0, "height": h0, "source_fps": round(fps0, 3),
        "sample_step": step, "analysis_fps": round(fps, 3),
        "duration_s": round(dur, 3), "n_samples": n,
        "thresholds": {
            "edge_novelty_threshold": round(ed_thr, 4),
            "edge_novelty_median": round(ed_med, 4),
            "endpoint_min_dist": D_MIN, "min_spacing_s": MIN_SPACING_S,
            "median_step_mad": round(md, 4), "median_step_chg": round(cd, 4),
        },
        "change_points": change_points,
        "n_changes": n_changes,
        "changes_per_min": round(n_changes * per_min, 2),
        "counts": counts,
        "hard_cut_count": counts["hard_cut"],
        "hard_cut_share": round(counts["hard_cut"] / n_changes, 4) if n_changes else 0.0,
        "continuous_count": cont,
        "continuous_share": round(cont / n_changes, 4) if n_changes else 0.0,
        "fade_dissolve_count": counts["dissolve_or_gradual"] + counts["fade"],
        "change_times_s": times,
        "inter_change_intervals_s": intervals,
        "longest_static_stretch_s": round(float(longest), 3),
        "longest_static_stretch_starts_at_s": round(float(longest_at), 3),
        "motion_summary": motion,
    }


def evaluate_gates(res: dict, target_changes_min=(26.0, 36.0), max_hard=None,
                   min_continuous=0.95, max_quiet=3.5, max_fade_dissolve=0) -> dict:
    dur = res["duration_s"]
    if max_hard is None:
        max_hard = max(1, int(round(dur / 45.0)))
    warn_hard = max(max_hard + 1, 2 * max_hard)
    lo, hi = target_changes_min
    rows = []

    def add(name: str, value, target: str, status: str, detail: str = ""):
        rows.append({"check": name, "value": value, "target": target,
                     "status": status, "detail": detail})

    rate = res["changes_per_min"]
    if lo <= rate <= hi:
        st = "PASS"
    elif lo * 0.80 <= rate <= hi * 1.15:
        st = "WARN"
    else:
        st = "FAIL"
    add("changes_per_min", rate, "%.1f-%.1f" % (lo, hi), st,
        "%d composition changes in %.1f s" % (res["n_changes"], dur))

    hc = res["hard_cut_count"]
    if hc <= max_hard:
        st = "PASS"
    elif hc <= warn_hard:
        st = "WARN"
    else:
        st = "FAIL"
    add("hard_cuts", hc, "<= %d (<=1 per ~45 s)" % max_hard, st,
        "share=%.1f%%" % (100.0 * res["hard_cut_share"]))

    cs = res["continuous_share"]
    if cs >= min_continuous:
        st = "PASS"
    elif cs >= min_continuous - 0.10:
        st = "WARN"
    else:
        st = "FAIL"
    add("continuous_reframe_share", cs, ">= %.2f" % min_continuous, st,
        "%d/%d changes are fast/long reframes or dissolves" %
        (res["continuous_count"], res["n_changes"]))

    stretch = res["longest_static_stretch_s"]
    if stretch <= max_quiet:
        st = "PASS"
    elif stretch <= max_quiet + 1.5:
        st = "WARN"
    else:
        st = "FAIL"
    add("longest_static_stretch_s", stretch, "<= %.2f s" % max_quiet, st,
        "starts at %.2f s" % res["longest_static_stretch_starts_at_s"])

    fd = res["fade_dissolve_count"]
    if fd <= max_fade_dissolve:
        st = "PASS"
    elif fd <= max_fade_dissolve + 1:
        st = "WARN"
    else:
        st = "FAIL"
    add("fade_dissolve_transitions", fd, "<= %d" % max_fade_dissolve, st,
        "fade=%d dissolve/gradual=%d" %
        (res["counts"]["fade"], res["counts"]["dissolve_or_gradual"]))

    worst = "PASS"
    for r in rows:
        if r["status"] == "FAIL":
            worst = "FAIL"
            break
        if r["status"] == "WARN":
            worst = "WARN"
    return {
        "overall": worst,
        "targets": {
            "changes_per_min": [lo, hi], "max_hard_cuts": max_hard,
            "min_continuous_share": min_continuous, "max_quiet_s": max_quiet,
            "max_fade_dissolve": max_fade_dissolve,
        },
        "rows": rows,
    }


def print_report(res: dict, gates: dict) -> None:
    print("=" * 78)
    print("TRANSITION QA  %s" % res["file"])
    print("  %dx%d  %.2f fps source  sampled at %.2f fps (step %d)  dur %.2f s" % (
        res["width"], res["height"], res["source_fps"], res["analysis_fps"],
        res["sample_step"], res["duration_s"]))
    c = res["counts"]
    print("  %d changes (%.2f/min): hard_cut=%d fast_reframe=%d long_reframe=%d "
          "dissolve/gradual=%d fade=%d" % (
              res["n_changes"], res["changes_per_min"], c["hard_cut"],
              c["fast_reframe"], c["long_reframe"], c["dissolve_or_gradual"], c["fade"]))
    print("  continuous share %.1f%% | hard-cut share %.1f%% | longest stretch %.2f s at %.2f s" % (
        100.0 * res["continuous_share"], 100.0 * res["hard_cut_share"],
        res["longest_static_stretch_s"], res["longest_static_stretch_starts_at_s"]))
    m = res["motion_summary"]
    print("  motion/sample: MAD mean %.4f median %.4f p95 %.4f max %.4f | "
          "changed-frac mean %.3f | active-step frac %.1f%% | luma %.1f (%.1f-%.1f)" % (
              m["step_mad_mean"], m["step_mad_median"], m["step_mad_p95"], m["step_mad_max"],
              m["step_changed_frac_mean"], 100.0 * m["active_step_fraction"],
              m["brightness_mean"], m["brightness_min"], m["brightness_max"]))
    if res["change_points"]:
        print("  change points:")
        for cp in res["change_points"][:60]:
            print("    t=%6.2f  %-16s dur=%.2fs  endpoint_dist=%.3f  peak_mad=%.3f  luma %.0f->%.0f" % (
                cp["t"], cp["type"], cp["dur_s"], cp["endpoint_dist"], cp["peak_mad"],
                cp["bri_before"], cp["bri_after"]))
        if len(res["change_points"]) > 60:
            print("    ... (%d more; use --json or --out for all)" % (len(res["change_points"]) - 60))
    print("-" * 78)
    print("GATES (target: 2026 Zack grammar adapted to Film 003)")
    wchk = max(len("check"), max(len(r["check"]) for r in gates["rows"]))
    wval = max(len("value"), max(len(str(r["value"])) for r in gates["rows"]))
    wtgt = max(len("target"), max(len(r["target"]) for r in gates["rows"]))
    print("  %-*s  %-*s  %-*s  %-6s  %s" % (wchk, "check", wval, "value", wtgt, "target",
                                            "status", "detail"))
    for r in gates["rows"]:
        print("  %-*s  %-*s  %-*s  %-6s  %s" % (wchk, r["check"], wval, str(r["value"]),
                                                wtgt, r["target"], r["status"], r["detail"]))
    print("-" * 78)
    print("OVERALL: %s" % gates["overall"])
    print("=" * 78)


def _parse_args(argv=None):
    p = argparse.ArgumentParser(description="Composition-change / transition QA for an MP4")
    p.add_argument("video", help="path to rendered MP4")
    p.add_argument("--fps", type=float, default=10.0, help="analysis sample rate (default 10)")
    p.add_argument("--json", action="store_true", help="print JSON (analysis + gates) only")
    p.add_argument("--out", default=None, help="write full JSON result to this path")
    p.add_argument("--target-changes-min", nargs=2, type=float, default=[26.0, 36.0],
                   metavar=("LO", "HI"), help="changes/min target band (default 26 36)")
    p.add_argument("--max-hard", type=int, default=None,
                   help="max hard cuts allowed (default: round(duration/45), min 1)")
    p.add_argument("--min-continuous", type=float, default=0.95,
                   help="minimum continuous reframe share (default 0.95)")
    p.add_argument("--max-quiet", type=float, default=3.5,
                   help="max seconds between composition changes (default 3.5)")
    p.add_argument("--max-fade-dissolve", type=int, default=0,
                   help="max fade + dissolve transitions allowed (default 0)")
    p.add_argument("--no-fail-exit", action="store_true",
                   help="exit 0 even when a gate row FAILs")
    return p.parse_args(argv)


def main(argv=None) -> int:
    args = _parse_args(argv)
    try:
        res = analyze_video(args.video, target_fps=args.fps)
    except Exception as e:  # noqa: BLE001
        print("ERROR: %s" % e, file=sys.stderr)
        return 2
    gates = evaluate_gates(
        res, target_changes_min=tuple(args.target_changes_min), max_hard=args.max_hard,
        min_continuous=args.min_continuous, max_quiet=args.max_quiet,
        max_fade_dissolve=args.max_fade_dissolve)
    out = dict(res)
    out["gates"] = gates
    out["overall"] = gates["overall"]
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print_report(res, gates)
    if gates["overall"] == "FAIL" and not args.no_fail_exit:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
