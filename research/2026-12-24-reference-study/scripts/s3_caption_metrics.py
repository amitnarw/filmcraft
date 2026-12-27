#!/usr/bin/env python3
"""S3 audit round-1 (F-B2): measure caption white-fill glyph height and vertical centre
on selected clean contact-sheet tiles (180x320).

Primary measurement is the auditor's independent crop measurement (audit/round1-B.md F-B2):
  - 14 clean 2026 tiles: white-fill glyph height 6-9 px / 320 = 1.9-2.8% of frame height,
    median 2.66%; plus black stroke/antialias ~3.0-3.4%; block centre 77.8% (77.7-78.6);
    caption widths 24-69% of frame width.
  - old Film 003 (film003.jpg 2 s, 40 s, 80 s): caption rows ~4-5 px/320 = 1.3-1.5%, centre ~77%.

This script is an independent, cruder check on the raw 180x320 tiles:
  near-white row extent (min channel > 190, channel spread < 75, >= 5 white px per row,
  longest run allowing 1-row gaps) inside frame rows 232-296.
  It under-reads 1-2 px versus crops because JPEG antialiasing dims edge rows,
  and one tile (GwgYkoaKcGI 14 s) is contaminated by the white jersey in the band.

Writes data/analysis/s3_caption_metrics.json
"""
import json, sys
from pathlib import Path
import numpy as np
import cv2

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
TW, TH = 180, 320

TILES_2026 = [
    ("l6wc3_g3phc", 1), ("l6wc3_g3phc", 13), ("8H_kI3jisUc", 3), ("8H_kI3jisUc", 22),
    ("GwgYkoaKcGI", 14), ("bxVmMexAjII", 3), ("bxVmMexAjII", 5), ("ku7gilLtrM8", 20),
    ("2n5x7gSqNYE", 15), ("mCQOfy300tw", 11), ("N0YLXIQ9wVI", 3), ("aqI-PuWGJi0", 7),
    ("l5sMyR89wBE", 15), ("aMG9oMNiRXg", 9),
]
TILES_OLD = [("film003", 2), ("film003", 40), ("film003", 80)]
CONTAMINATED = {("GwgYkoaKcGI", 14)}


def tile_at(sheet, t):
    h, w = sheet.shape[:2]
    cols = 6 if w == 6 * TW else 8 if w == 8 * TW else max(1, w // TW)
    r, c = divmod(t, cols)
    if r * TH + TH > h or c * TW + TW > w:
        return None
    return sheet[r * TH:(r + 1) * TH, c * TW:(c + 1) * TW]


def measure_caption(tile, mn_thr=190, spread=75, row_min=5, y_lo=232, y_hi=296):
    band = tile[y_lo:y_hi].astype(np.int32)
    b, g, r = band[..., 0], band[..., 1], band[..., 2]
    mn = np.minimum(np.minimum(b, g), r)
    mx = np.maximum(np.maximum(b, g), r)
    white = (mn > mn_thr) & ((mx - mn) < spread)
    cnt = white.sum(axis=1)
    rows = [i + y_lo for i, c in enumerate(cnt) if c >= row_min]
    if not rows:
        return None
    # longest run allowing gaps of up to 1 missing row
    best = (0, 0, 0)
    for a in range(len(rows)):
        j = a
        last = rows[a]
        while j + 1 < len(rows) and rows[j + 1] - last <= 2:
            j += 1
            last = rows[j]
        if last - rows[a] + 1 > best[0]:
            best = (last - rows[a] + 1, rows[a], last)
    hgt, y0, y1 = best
    return {"height_px": int(hgt), "height_pct": round(hgt / TH * 100, 2), "y0": int(y0), "y1": int(y1),
            "centre_pct": round((y0 + y1) / 2.0 / TH * 100, 1)}


def main():
    res = {
        "auditor_crops_2026": {"n_tiles": 14, "white_fill_height_px_range": [6, 9], "white_fill_height_pct_range": [1.9, 2.8],
                               "white_fill_height_pct_median": 2.66, "incl_stroke_pct_range": [3.0, 3.4],
                               "centre_pct_median": 77.8, "centre_pct_range": [77.7, 78.6], "width_pct_range": [24, 69],
                               "source": "audit/round1-B.md F-B2"},
        "auditor_crops_old_film003": {"caption_rows_px_range": [4, 5], "height_pct_range": [1.3, 1.5], "centre_pct": 77,
                                      "source": "audit/round1-B.md F-B2"},
        "tile_check_2026": [], "tile_check_old_film003": [],
    }
    good = []
    for cid, t in TILES_2026:
        sheet = cv2.imread(str(ROOT / "contact" / f"{cid}.jpg"))
        tl = tile_at(sheet, t) if sheet is not None else None
        m = measure_caption(tl) if tl is not None else None
        row = {"id": cid, "t": t, "contaminated": (cid, t) in CONTAMINATED, **(m or {})}
        res["tile_check_2026"].append(row)
        if m and (cid, t) not in CONTAMINATED:
            good.append(row)
        print(f"2026 {cid:14s} t={t:2d} " + (f"h={m['height_px']}px ({m['height_pct']}%) rows {m['y0']}-{m['y1']} centre={m['centre_pct']}%" + (" [contaminated: white jersey]" if (cid, t) in CONTAMINATED else "") if m else "no caption detected"))
    hs = [r["height_px"] for r in good]; cs = [r["centre_pct"] for r in good]
    res["tile_check_2026_summary"] = {"n_clean": len(hs), "height_px_min": min(hs), "height_px_max": max(hs),
                                      "height_pct_min": round(min(hs) / TH * 100, 2), "height_pct_max": round(max(hs) / TH * 100, 2),
                                      "height_pct_median": round(float(np.median(hs)) / TH * 100, 2),
                                      "centre_pct_min": min(cs), "centre_pct_max": max(cs), "centre_pct_median": float(np.median(cs))}
    print("2026 tile-check summary:", res["tile_check_2026_summary"])
    for cid, t in TILES_OLD:
        sheet = cv2.imread(str(ROOT / "contact" / f"{cid}.jpg"))
        tl = tile_at(sheet, t) if sheet is not None else None
        m = measure_caption(tl, mn_thr=160, spread=70, row_min=4) if tl is not None else None
        row = {"id": cid, "t": t, **(m or {})}
        res["tile_check_old_film003"].append(row)
        print(f"old  {cid} t={t} " + (f"h={m['height_px']}px ({m['height_pct']}%) rows {m['y0']}-{m['y1']} centre={m['centre_pct']}%" if m else "no caption detected (t=80 is the large mid-frame end title, not lower-third caption)"))
    (OUT / "s3_caption_metrics.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("wrote", OUT / "s3_caption_metrics.json")


if __name__ == "__main__":
    main()
