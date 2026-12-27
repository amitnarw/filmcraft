#!/usr/bin/env python3
"""S6 probe 2: speech vs gap-floor band balance, tails, sub-bass activity."""
import json, sys
from pathlib import Path
sys.path = [p for p in sys.path if Path(p or ".").resolve() != Path(__file__).resolve().parent]
import numpy as np, soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parent.parent
WAV = ROOT / "data" / "raw_s6" / "wav"
SR = 48000
IDS = ["rQ64SjmogKg", "E3eEJiceNrY", "HPz6XuudIVo", "Wan3zZ2efH0", "aMG9oMNiRXg",
       "f4maj812xzQ", "mCQOfy300tw", "zHEC3ojOCA0", "8H_kI3jisUc", "ku7gilLtrM8",
       "l6wc3_g3phc", "GwgYkoaKcGI", "28tsWUtJP7U", "qKP5dQVvCfA", "77gFoiRxHto", "MMaQpXnMaDk"]
BANDS = {"sub": (25, 90), "bass": (90, 250), "mid": (250, 2000), "hi": (2000, 8000), "air": (8000, 16000)}


def db(x):
    return 20 * np.log10(np.maximum(1e-9, np.sqrt(np.mean(np.square(x)))))


for vid in IDS:
    x, sr = sf.read(str(WAV / f"{vid}.wav"), dtype="float32", always_2d=True)
    y = x.mean(axis=1).astype(np.float64)
    js = json.loads((ROOT / "data" / "zack" / f"{vid}.json").read_text(encoding="utf-8"))
    wt = js["audio"]["word_timings"]
    filt = {}
    for k, (lo, hi) in BANDS.items():
        sos = signal.butter(4, [lo, hi], btype="bandpass", fs=sr, output="sos")
        filt[k] = signal.sosfilt(sos, y)
    # speech stats: trim 20 ms from word ends to avoid boundary bleed
    sp = {k: [] for k in BANDS}
    sp_tot = []
    for w in wt:
        a = int((w["start"] + 0.015) * sr); b = int((w["end"] - 0.015) * sr)
        if b - a < int(0.04 * sr):
            continue
        sp_tot.append(db(y[a:b]))
        for k in BANDS:
            sp[k].append(db(filt[k][a:b]))
    speech = float(np.median(sp_tot))
    spb = {k: float(np.median(v)) for k, v in sp.items()}
    # gaps: collect floor frames (trim 0.08 each side, then lowest 25% frames)
    gaps = []
    floor_tot = []; floor_band = {k: [] for k in BANDS}
    gap_floor_db = []; gap_whole_db = []
    for w1, w2 in zip(wt[:-1], wt[1:]):
        g = w2["start"] - w1["end"]
        if g < 0.12:
            continue
        pad = min(0.09, 0.3 * g)
        a = int((w1["end"] + pad) * sr); b = int((w2["start"] - pad) * sr)
        if b - a < int(0.04 * sr):
            continue
        seg_rms = db(y[a:b])
        # frame rms 20 ms hop 5ms
        fl = int(0.02 * sr); hop = int(0.005 * sr)
        fr = np.array([db(y[i:i + fl]) for i in range(a, b - fl + 1, hop)])
        if len(fr) == 0:
            continue
        q25 = np.percentile(fr, 25)
        gap_floor_db.append(float(q25)); gap_whole_db.append(float(seg_rms))
        # choose frames <= q25 + 0.5
        for i in range(a, b - fl + 1, hop):
            if db(y[i:i + fl]) <= q25 + 0.5:
                floor_tot.append(db(y[i:i + fl]))
                for k in BANDS:
                    floor_band[k].append(db(filt[k][i:i + fl]))
    floor_med = float(np.median(floor_tot))
    flb = {k: float(np.median(v)) for k, v in floor_band.items()}
    # tails
    T = len(y) / sr
    e = int(wt[-1]["end"] * sr)
    tail = y[e:]
    def tdb(a, b):
        seg = tail[int(a * sr):min(len(tail), int(b * sr))]
        return db(seg) if len(seg) else np.nan
    print("=" * 100)
    print("%s  T=%.1f speech=%.1f LUFS=%.1f  gaps=%d" % (vid, T, speech, 0, len(gap_floor_db)))
    print("  speech bands: " + " ".join(f"{k}={spb[k]:.1f}" for k in BANDS))
    print("  floor  bands: " + " ".join(f"{k}={flb[k]:.1f}" for k in BANDS) + f"  floor={floor_med:.1f}  BELOW SPEECH={speech-floor_med:.1f} dB")
    print("  floor gap med %.1f p10 %.1f p90 %.1f | whole gap med %.1f | floor below speech per band: %s" % (
        np.median(gap_floor_db), np.percentile(gap_floor_db, 10), np.percentile(gap_floor_db, 90),
        np.median(gap_whole_db), " ".join(f"{k}={spb[k]-flb[k]:.1f}" for k in BANDS)))
    print("  tail dur %.2f | tail 0-.1 %.1f, .1-.3 %.1f, .3-.6 %.1f, last .15 %.1f | tail centroid?" % (
        len(tail) / sr, tdb(0, .1), tdb(.1, .3), tdb(.3, .6), tdb(max(0, len(tail) / sr - .15), len(tail) / sr)))
    # sub-bass frames over whole clip: fraction > speech-20 and median; also 100-250 in gaps
    sub_env = np.array([db(filt["sub"][i:i + fl]) for i in range(0, len(y) - fl, int(0.02 * sr))])
    print("  sub(25-90) whole: med %.1f p95 %.1f ; frac>-35 %.3f ; speech sub %.1f" % (
        np.median(sub_env), np.percentile(sub_env, 95), np.mean(sub_env > -35), spb["sub"]))
