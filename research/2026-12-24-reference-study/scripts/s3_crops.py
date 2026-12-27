#!/usr/bin/env python3
"""S3 audit round-1: crop specific 1 s tiles from contact sheets for 2-4x verification.

Writes PNG strips to data/analysis/s3_crops/<id>_t<times>.png
Tiles are 180x320; sheets have 6 columns (<=48 tiles) or 8 columns.
"""
import sys, json
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis" / "s3_crops"
OUT.mkdir(parents=True, exist_ok=True)
TW, TH = 180, 320

JOBS = [
    ("l6wc3_g3phc", [13], 4),
    ("bxVmMexAjII", [3, 5], 4),
    ("aqI-PuWGJi0", [15, 16, 17], 4),
    ("8H_kI3jisUc", [0, 1, 2, 8], 3),
    ("ku7gilLtrM8", [0, 1], 4),
    ("f4maj812xzQ", [0, 1, 2], 4),
    ("28tsWUtJP7U", [4, 7, 34, 51], 2),
    ("dEkugqcKW50", [8, 34], 3),
    ("KpB_yOJcsmg", [3], 3),
]


def tile_at(sheet, t):
    h, w = sheet.shape[:2]
    cols = 6 if w == 6 * TW else 8 if w == 8 * TW else max(1, w // TW)
    r, c = divmod(t, cols)
    if r * TH + TH > h or c * TW + TW > w:
        return None
    return sheet[r * TH:(r + 1) * TH, c * TW:(c + 1) * TW]


def main():
    made = []
    for cid, times, scale in JOBS:
        p = ROOT / "contact" / f"{cid}.jpg"
        sheet = cv2.imread(str(p))
        if sheet is None:
            print("missing", cid); continue
        tiles = []
        for t in times:
            tl = tile_at(sheet, t)
            if tl is None:
                continue
            big = cv2.resize(tl, (TW * scale, TH * scale), interpolation=cv2.INTER_CUBIC)
            cv2.putText(big, f"{cid} t={t}s", (8, TH * scale - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4, cv2.LINE_AA)
            cv2.putText(big, f"{cid} t={t}s", (8, TH * scale - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
            tiles.append(big)
        strip = np.concatenate(tiles, axis=1)
        name = f"{cid}_t" + "-".join(str(t) for t in times) + ".png"
        cv2.imwrite(str(OUT / name), strip)
        made.append({"id": cid, "times": times, "scale": scale, "file": f"data/analysis/s3_crops/{name}"})
        print("wrote", name, strip.shape)
    (OUT / "index.json").write_text(json.dumps(made, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
