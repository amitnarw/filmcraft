#!/usr/bin/env python3
"""S3 contact-sheet composition-change proxy (round-1 audit revision, F-B1).

Uses the saved 1 fps contact sheets (180x320 tiles) to estimate how often the
visible composition changes. 1 fps cannot see sub-second changes and a
histogram distance cannot see same-palette reframings, so these rates are
lower bounds on perceived picture change.

Two statistics are reported for every clip:
  * RAW rate   - number of 1 s tile transitions whose 128-bin HSV histogram
                 jump is >= 0.20, per minute (and as a fraction of transitions).
                 This is the primary "the picture changed this second" rate.
  * LOCAL-PEAK rate - local maxima of the same jump series, per minute.
                 Local-maxima counting is NOT an edit rate: when consecutive
                 seconds all change strongly, neighbouring jumps suppress each
                 other and the peak count saturates near ~19/min regardless of
                 the true change rate or threshold. Report it only alongside raw.
Also computed on the upper 85% of the frame (caption band excluded, rows < 272)
and on the caption band alone (rows >= 272), to show the rate is not caption-driven.

Writes data/analysis/s3_sheet_changes.json (new keys added; old keys kept).
"""
import json, glob, sys
from pathlib import Path
import numpy as np
import cv2

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
OUT.mkdir(parents=True, exist_ok=True)

TW, TH = 180, 320
CAP_ROW = 272  # 85% of 320: everything below is the caption band (caption centre ~77.8%)


def tiles_of(path):
    img = cv2.imread(str(path))
    if img is None:
        return []
    h, w = img.shape[:2]
    cols = 6 if w == 6 * TW else 8 if w == 8 * TW else max(1, w // TW)
    rows = h // TH
    out = []
    for r in range(rows):
        for c in range(cols):
            t = img[r * TH:(r + 1) * TH, c * TW:(c + 1) * TW]
            if t.shape[0] != TH or t.shape[1] != TW:
                continue
            gray = cv2.cvtColor(t, cv2.COLOR_BGR2GRAY)
            mask = np.ones((TH, TW), dtype=bool)
            mask[:24, :56] = False  # time label
            if float(gray[mask].mean()) < 3.0:
                continue  # blank padding tile
            out.append((t, mask))
    return out


def tile_hist(t, mask):
    hsv = cv2.cvtColor(t, cv2.COLOR_BGR2HSV)
    q = np.stack([
        np.minimum(hsv[..., 0] // 16, 7),
        np.minimum(hsv[..., 1] // 64, 3),
        np.minimum(hsv[..., 2] // 64, 3),
    ], axis=-1)
    idx = q[..., 0] * 16 + q[..., 1] * 4 + q[..., 2]
    h = np.bincount(idx[mask].ravel(), minlength=128).astype(float)
    return h / max(h.sum(), 1.0)


def jump_series(tiles, row0, row1):
    """0.5*L1 HSV-histogram distance between consecutive 1 s tiles, rows [row0, row1)."""
    sub = [(t[row0:row1], m[row0:row1]) for t, m in tiles]
    hists = [tile_hist(t, m) for t, m in sub]
    return np.array([float(0.5 * np.abs(hists[i] - hists[i - 1]).sum()) for i in range(1, len(hists))])


def rate(j, thr=0.20):
    n_sec = len(j) + 1
    raw = int(np.sum(j >= thr))
    peaks = 0
    for i in range(len(j)):
        left = j[i - 1] if i > 0 else 0.0
        right = j[i + 1] if i + 1 < len(j) else 0.0
        if j[i] >= thr and j[i] >= left and j[i] >= right:
            peaks += 1
    return {
        "raw": raw, "raw_per_min": round(raw / (n_sec / 60.0), 2), "frac_transitions": round(raw / max(len(j), 1), 3),
        "peaks": peaks, "peaks_per_min": round(peaks / (n_sec / 60.0), 2),
    }


def summarize(path):
    tiles = tiles_of(path)
    if len(tiles) < 3:
        return None
    jf = jump_series(tiles, 0, TH)
    ju = jump_series(tiles, 0, CAP_ROW)
    jc = jump_series(tiles, CAP_ROW, TH)
    n_sec = len(tiles)
    res = {"tiles": n_sec, "jump_mean": round(float(jf.mean()), 3), "jump_median": round(float(np.median(jf)), 3),
           "jump_p90": round(float(np.percentile(jf, 90)), 3)}
    rf = rate(jf, 0.20)
    res.update({
        "jumps_ge_0.20": rf["raw"], "jumps_ge_0.20_per_min": rf["raw_per_min"],
        "frac_transitions_ge_0.20": rf["frac_transitions"],
        "peaks_ge_0.20": rf["peaks"], "peaks_ge_0.20_per_min": rf["peaks_per_min"],
    })
    for thr in (0.10, 0.15, 0.25, 0.30, 0.40):
        lab = f"{thr:.2f}"
        r = rate(jf, thr)
        res[f"jumps_ge_{lab}"] = r["raw"]
        res[f"jumps_ge_{lab}_per_min"] = r["raw_per_min"]
        res[f"peaks_ge_{lab}"] = r["peaks"]
        res[f"peaks_ge_{lab}_per_min"] = r["peaks_per_min"]
    ru = rate(ju, 0.20)
    rc = rate(jc, 0.20)
    res.update({
        "upper85_jump_mean": round(float(ju.mean()), 3),
        "upper85_jumps_ge_0.20_per_min": ru["raw_per_min"],
        "upper85_frac_transitions_ge_0.20": ru["frac_transitions"],
        "upper85_peaks_ge_0.20_per_min": ru["peaks_per_min"],
        "caption_jump_mean": round(float(jc.mean()), 3),
        "caption_jumps_ge_0.20_per_min": rc["raw_per_min"],
        "caption_peaks_ge_0.20_per_min": rc["peaks_per_min"],
    })
    longest, cur = 0, 0
    for x in jf:
        if x < 0.20:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0
    res["longest_stretch_lt_0.20_s"] = longest
    return res


def dist(xs):
    xs = [x for x in xs if x is not None]
    return {"n": len(xs), "p10": round(float(np.percentile(xs, 10)), 3), "median": round(float(np.median(xs)), 3),
            "mean": round(float(np.mean(xs)), 3), "p90": round(float(np.percentile(xs, 90)), 3)}


KEYS = ["jump_mean", "jumps_ge_0.20_per_min", "frac_transitions_ge_0.20", "peaks_ge_0.20_per_min",
        "upper85_jump_mean", "upper85_jumps_ge_0.20_per_min", "upper85_frac_transitions_ge_0.20", "upper85_peaks_ge_0.20_per_min",
        "caption_jumps_ge_0.20_per_min", "caption_peaks_ge_0.20_per_min",
        "peaks_ge_0.10_per_min", "peaks_ge_0.30_per_min", "longest_stretch_lt_0.20_s"]


def main():
    zack = {}
    for p in sorted(glob.glob(str(ROOT / "data" / "zack" / "*.json"))):
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        cid = d["id"]
        cpath = ROOT / "contact" / f"{cid}.jpg"
        if not cpath.exists():
            cpath = ROOT / "contact" / f"{Path(p).stem}.jpg"
        if not cpath.exists():
            print("missing sheet", cid); continue
        s = summarize(cpath)
        if s is None:
            continue
        s["date"] = str(d.get("upload_date")); s["year"] = int(s["date"][:4])
        s["cuts_per_min"] = d["video"].get("cuts_per_min"); s["median_shot_s"] = d["video"].get("median_shot_s")
        s["motion_mean_px"] = d["video"].get("motion_mean_px"); s["views"] = d.get("view_count")
        zack[cid] = s

    eras = {"2022": [], "2023-24": [], "2025": [], "2026": []}
    for s in zack.values():
        y = s["year"]
        e = "2022" if y == 2022 else "2023-24" if y in (2023, 2024) else "2025" if y == 2025 else "2026"
        eras[e].append(s)

    out = {"method_note": "raw = share/count of 1 s transitions with 128-bin HSV histogram jump >=0.20; peaks = local maxima (saturating statistic, not an edit rate)",
           "zack_all": {k: dist([s[k] for s in zack.values()]) for k in KEYS}, "by_era": {}, "videos": zack}
    for e, arr in eras.items():
        out["by_era"][e] = {"n": len(arr), **{k: dist([s[k] for s in arr]) for k in KEYS}}
    ours_sheet = ROOT / "contact" / "film003.jpg"
    if ours_sheet.exists():
        out["ours"] = summarize(ours_sheet)

    try:
        from scipy.stats import spearmanr
        views = [s["views"] for s in zack.values()]
        for k in ("jumps_ge_0.20_per_min", "peaks_ge_0.20_per_min"):
            rho, p = spearmanr(views, [s[k] for s in zack.values()])
            out.setdefault("corr_views", {})[k] = {"rho": round(float(rho), 3), "p": round(float(p), 4)}
        rho, p = spearmanr([s["motion_mean_px"] for s in zack.values()], [s["jumps_ge_0.20_per_min"] for s in zack.values()])
        out["corr_motion_vs_raw_jumps"] = {"rho": round(float(rho), 3), "p": round(float(p), 4)}
    except Exception as e:
        out["corr_error"] = str(e)

    (OUT / "s3_sheet_changes.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")

    show = ["jump_mean", "jumps_ge_0.20_per_min", "frac_transitions_ge_0.20", "peaks_ge_0.20_per_min",
            "upper85_jump_mean", "upper85_jumps_ge_0.20_per_min", "upper85_peaks_ge_0.20_per_min",
            "caption_jumps_ge_0.20_per_min", "caption_peaks_ge_0.20_per_min", "peaks_ge_0.10_per_min", "peaks_ge_0.30_per_min",
            "longest_stretch_lt_0.20_s"]
    print("ZACK ALL")
    for k in show:
        d = out["zack_all"][k]
        print(f"  {k:34s} p10={d['p10']}  med={d['median']}  p90={d['p90']}")
    for e in ("2022", "2023-24", "2025", "2026"):
        print(f"\nERA {e} (n={out['by_era'][e]['n']})")
        for k in show:
            d = out["by_era"][e][k]
            print(f"  {k:34s} p10={d['p10']}  med={d['median']}  p90={d['p90']}")
    print("\nOURS:", json.dumps({k: out["ours"][k] for k in show + ["jump_mean", "tiles"]}, indent=0) if "ours" in out else None)
    print("corr:", out.get("corr_views"), out.get("corr_motion_vs_raw_jumps"))


if __name__ == "__main__":
    main()
