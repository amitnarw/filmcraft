"""S7: validation contact sheets for detected change points and caption chunks.

Saves JPEGs to data/raw_s7/sheets/ (raw videos can be deleted afterwards).
Usage: python scripts/s7_validate.py [cuts|captions|all]
"""
import json, os, sys
import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AN = os.path.join(ROOT, "data", "analysis")
RAW = os.path.join(ROOT, "data", "raw_s7")
SHEETS = os.path.join(RAW, "sheets")
FILM003 = r"C:\Users\Narwal\Desktop\projects\remotion\power-bill\out\power-bill-1080.mp4"
os.makedirs(SHEETS, exist_ok=True)


def source(cid):
    return FILM003 if cid == "film003" else os.path.join(RAW, cid + ".mp4")


def change_sheet(cid, cuts, n_list=14, span=0.30, cols=9):
    cps_all = cuts[cid]["change_points"]
    if len(cps_all) > n_list:
        # always retain all hard cuts and brightness-extreme/dark-impact ("fade")
        # change points; fill remaining rows with evenly spaced other changes
        prio = [cp for cp in cps_all if cp["type"] in ("hard_cut", "fade")]
        rest = [cp for cp in cps_all if cp["type"] not in ("hard_cut", "fade")]
        k = max(0, n_list - len(prio))
        chosen = list(prio)
        if k and rest:
            idxs = np.linspace(0, len(rest) - 1, min(k, len(rest))).round().astype(int)
            chosen += [rest[i] for i in idxs]
        cps = sorted({(cp["t"], cp["type"]): cp for cp in chosen}.values(), key=lambda x: x["t"])
    else:
        cps = cps_all
    cap = cv2.VideoCapture(source(cid))
    fps = cap.get(5); n = int(cap.get(7))
    rows = []
    for cp in cps:
        tiles = []
        for q in range(cols):
            t = cp["t"] - span + (2 * span) * q / (cols - 1)
            fi = min(n - 1, max(0, int(round(t * fps))))
            cap.set(cv2.CAP_PROP_POS_FRAMES, fi)
            ok, fr = cap.read()
            tile = cv2.resize(fr, (81, 144))
            col = (0, 0, 255) if cp["type"] == "hard_cut" else (0, 255, 0)
            cv2.putText(tile, f"{t:.2f}", (2, 10), cv2.FONT_HERSHEY_SIMPLEX, 0.3, col, 1)
            if q == 0:
                lab = "dark-ext" if cp["type"] == "fade" else cp["type"][:8]
                cv2.putText(tile, f"{lab} {cp['t']:.2f}", (2, 140),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 255, 255), 1)
            tiles.append(tile)
        rows.append(np.hstack(tiles))
    cap.release()
    out = os.path.join(SHEETS, f"cuts_{cid}.jpg")
    cv2.imwrite(out, np.vstack(rows), [int(cv2.IMWRITE_JPEG_QUALITY), 82])
    return out


def caption_sheet(cid, caps, n_chunks=14):
    cap = cv2.VideoCapture(source(cid))
    fps = cap.get(5); n = int(cap.get(7)); H0 = int(cap.get(4)); W0 = int(cap.get(3))
    chunks = caps[cid]["chunks"][:n_chunks]
    rows = []
    for ch in chunks:
        tiles = []
        times = [ch["start"] + 0.04, (ch["start"] + ch["end"]) / 2.0, ch["end"] - 0.04]
        for t in times:
            fi = min(n - 1, max(0, int(round(t * fps))))
            cap.set(cv2.CAP_PROP_POS_FRAMES, fi)
            ok, fr = cap.read()
            band = fr[int(0.70 * H0):int(0.87 * H0)]
            band = cv2.resize(band, (270, 115))
            cv2.putText(band, f"{t:.2f}", (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 255, 0), 1)
            if t == times[0]:
                cv2.putText(band, f"n={ch.get('n_words')}", (200, 108), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 255, 255), 1)
            tiles.append(band)
        gap = np.zeros((115, 8, 3), dtype=np.uint8)
        row = np.hstack([tiles[0], gap, tiles[1], gap, tiles[2]])
        rows.append(row)
    cap.release()
    out = os.path.join(SHEETS, f"captions_{cid}.jpg")
    cv2.imwrite(out, np.vstack(rows), [int(cv2.IMWRITE_JPEG_QUALITY), 82])
    return out


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    cuts = json.load(open(os.path.join(AN, "s7_cuts.json"), encoding="utf-8"))
    caps = json.load(open(os.path.join(AN, "s7_captions.json"), encoding="utf-8"))
    if what in ("cuts", "all"):
        for cid in ["l6wc3_g3phc", "8H_kI3jisUc", "GwgYkoaKcGI", "ltCg_3LlvkU", "68QZgeWnMYo", "film003"]:
            print(change_sheet(cid, cuts))
    if what in ("captions", "all"):
        for cid in ["l6wc3_g3phc", "8H_kI3jisUc"]:
            print(caption_sheet(cid, caps))


if __name__ == "__main__":
    main()
