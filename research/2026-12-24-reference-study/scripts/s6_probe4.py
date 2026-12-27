#!/usr/bin/env python3
"""S6 probe 4: low-frequency gap events and alignment to sentence boundaries/turn words."""
import json, re, sys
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
TURN = {"but", "so", "then", "now", "because", "well", "and", "next"}


def env(x, hop=480, win=1200):
    # RMS in dB for 25 ms windows, 10 ms hop
    n = 1 + (len(x) - win) // hop
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    fr = np.sqrt(np.mean(np.square(x[idx]), axis=1))
    return 20 * np.log10(np.maximum(fr, 1e-9))


def sent_final(w):
    return bool(re.search(r"[.!?][\"')\]]?$", w.strip()))


for vid in IDS:
    x, sr = sf.read(str(WAV / f"{vid}.wav"), dtype="float32", always_2d=True)
    y = x.mean(axis=1).astype(np.float64)
    js = json.loads((ROOT / "data" / "zack" / f"{vid}.json").read_text(encoding="utf-8"))
    wt = js["audio"]["word_timings"]
    sos_lo = signal.butter(4, [30, 150], btype="bandpass", fs=sr, output="sos")
    ylo = signal.sosfilt(sos_lo, y)
    e_lo = env(ylo); e_full = env(y)
    t_env = np.arange(len(e_lo)) * 480 / sr + 0.0125
    # speech low-band median (word interior frames 10ms hop)
    vals = []
    for w in wt:
        a = int((w["start"] + 0.03) / 0.01); b = int((w["end"] - 0.03) / 0.01)
        if b > a + 2:
            vals.append(e_lo[a:b])
    speech_lo = np.median(np.concatenate(vals)) if vals else np.nan
    rows = []
    for i, (w1, w2) in enumerate(zip(wt[:-1], wt[1:])):
        g = w2["start"] - w1["end"]
        if g < 0.30:
            continue
        pad = min(0.15, 0.35 * g)
        a = int((w1["end"] + pad) / 0.01); b = int((w2["start"] - pad) / 0.01)
        if b - a < 3:
            continue
        seg_env = e_lo[a:b]; seg_full = e_full[a:b]
        floor = np.percentile(seg_env, 20); pk = seg_env.max(); ipk = a + int(np.argmax(seg_env))
        floor_full = np.percentile(seg_full, 20); pk_full = seg_full.max()
        # transient: low band at least 8 dB above gap floor and within 3 dB of speech low-band median
        is_ev = (pk - floor >= 8) and (pk >= speech_lo - 3)
        rows.append((g, pk, floor, pk - speech_lo, is_ev, t_env[ipk], w1["word"], w2["word"], sent_final(w1["word"]), w2["word"].strip(".,!?\"'").lower() in TURN, pk_full, floor_full))
    evs = [r for r in rows if r[4]]
    n_sent = sum(1 for r in rows if r[8]); n_turn = sum(1 for r in rows if r[9])
    ev_sent = sum(1 for r in evs if r[8]); ev_turn = sum(1 for r in evs if r[9]); ev_both = sum(1 for r in evs if r[8] or r[9])
    print("%-12s speech_low150=%5.1f | long gaps>=.3 n=%2d (sent-final %d, turn-next %d) | LF gap events=%2d (sent %.0f%%, turn %.0f%%, sent|turn %.0f%%) | full gap peak p90 med %.1f" % (
        vid, speech_lo, len(rows), n_sent, n_turn, len(evs),
        100 * ev_sent / max(1, len(evs)), 100 * ev_turn / max(1, len(evs)), 100 * ev_both / max(1, len(evs)),
        np.median([r[10] - r[11] for r in rows]) if rows else np.nan))
    if evs:
        print("    events:", "; ".join("%.2fs pk%.0f(f%.0f, relSp%+.0f) %s|%s" % (r[5], r[1], r[2], r[3], r[6], r[7]) for r in evs[:8]))
