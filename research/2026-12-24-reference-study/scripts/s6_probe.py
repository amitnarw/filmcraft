#!/usr/bin/env python3
"""S6 probe: per-clip gap floor/peak stats (20 ms frames inside word gaps)."""
import json, sys
from pathlib import Path
sys.path = [p for p in sys.path if Path(p or ".").resolve() != Path(__file__).resolve().parent]
import numpy as np, soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
WAV = ROOT / "data" / "raw_s6" / "wav"
SR = 48000
IDS = ["rQ64SjmogKg", "E3eEJiceNrY", "HPz6XuudIVo", "Wan3zZ2efH0", "aMG9oMNiRXg",
       "f4maj812xzQ", "mCQOfy300tw", "zHEC3ojOCA0", "8H_kI3jisUc", "ku7gilLtrM8",
       "l6wc3_g3phc", "GwgYkoaKcGI", "28tsWUtJP7U", "qKP5dQVvCfA", "77gFoiRxHto", "MMaQpXnMaDk"]


def rms_db(x):
    return 20 * np.log10(max(1e-9, float(np.sqrt(np.mean(np.square(x))))))


def frames_rms(seg, sr, win=0.02, hop=0.005):
    w = int(win * sr); h = int(hop * sr)
    if len(seg) < w:
        return np.array([rms_db(seg)])
    out = []
    for i in range(0, len(seg) - w + 1, h):
        out.append(rms_db(seg[i:i + w]))
    return np.array(out)


for vid in IDS:
    x, sr = sf.read(str(WAV / f"{vid}.wav"), dtype="float32", always_2d=True)
    y = x.mean(axis=1)
    js = json.loads((ROOT / "data" / "zack" / f"{vid}.json").read_text(encoding="utf-8"))
    wt = js["audio"]["word_timings"]
    word_rms = [rms_db(y[int(w["start"] * sr):int(w["end"] * sr)]) for w in wt]
    speech = np.median(word_rms)
    rows = []
    for w1, w2 in zip(wt[:-1], wt[1:]):
        g = w2["start"] - w1["end"]
        if g < 0.12:
            continue
        a = int((w1["end"] + 0.06) * sr); b = int((w2["start"] - 0.06) * sr)
        if b - a < int(0.05 * sr):
            continue
        fr = frames_rms(y[a:b], sr)
        floor = np.percentile(fr, 15); med = np.median(fr); peak = np.percentile(fr, 95)
        rows.append((g, w1["end"], w2["start"], med, floor, peak, w1["word"], w2["word"]))
    arr = np.array([[r[3], r[4], r[5]] for r in rows])
    print("%-12s speech %5.1f | gaps %2d | whole-med %5.1f (below %4.1f) | floor(15%%) med %5.1f (p10 %5.1f, below %4.1f) | peak95 med %5.1f | peak-floor med %4.1f max %4.1f" % (
        vid, speech, len(rows), np.median(arr[:, 0]), speech - np.median(arr[:, 0]),
        np.median(arr[:, 1]), np.percentile(arr[:, 1], 10), speech - np.median(arr[:, 1]),
        np.median(arr[:, 2]), np.median(arr[:, 2] - arr[:, 1]), np.max(arr[:, 2] - arr[:, 1])))
    # list gaps with peak-floor > 8
    ev = sorted(rows, key=lambda r: -(r[5] - r[4]))[:6]
    print("    top transient gaps:", "; ".join("%.2fs p%.0f/f%.0f(Δ%.0f) %s|%s" % (r[0], r[5], r[4], r[5] - r[4], r[6], r[7]) for r in ev))
