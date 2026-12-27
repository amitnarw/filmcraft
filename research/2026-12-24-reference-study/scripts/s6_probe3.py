#!/usr/bin/env python3
"""S6 probe 3: librosa onset rate, tempo, HPSS, centroid on full mix vs masked."""
import json, sys
from pathlib import Path
sys.path = [p for p in sys.path if Path(p or ".").resolve() != Path(__file__).resolve().parent]
import numpy as np, soundfile as sf, librosa
from scipy import signal

ROOT = Path(__file__).resolve().parent.parent
WAV = ROOT / "data" / "raw_s6" / "wav"
IDS = ["rQ64SjmogKg", "E3eEJiceNrY", "HPz6XuudIVo", "Wan3zZ2efH0", "aMG9oMNiRXg",
       "f4maj812xzQ", "mCQOfy300tw", "zHEC3ojOCA0", "8H_kI3jisUc", "ku7gilLtrM8",
       "l6wc3_g3phc", "GwgYkoaKcGI", "28tsWUtJP7U", "qKP5dQVvCfA", "77gFoiRxHto", "MMaQpXnMaDk"]
SR = 22050

for vid in IDS:
    x, sr0 = sf.read(str(WAV / f"{vid}.wav"), dtype="float32", always_2d=True)
    y = librosa.resample(x.mean(axis=1), orig_sr=sr0, target_sr=SR)
    T = len(y) / SR
    js = json.loads((ROOT / "data" / "zack" / f"{vid}.json").read_text(encoding="utf-8"))
    wt = js["audio"]["word_timings"]
    # speech mask (trim 0.08 s each side to be safe)
    speech_mask = np.zeros(len(y), bool)
    for w in wt:
        a = int((w["start"] + 0.04) * SR); b = int((w["end"] - 0.04) * SR)
        if b > a:
            speech_mask[a:b] = True
    # onset strength
    hop = 512
    oenv = librosa.onset.onset_strength(y=y, sr=SR, hop_length=hop, aggregate=np.median)
    times = librosa.times_like(oenv, sr=SR, hop_length=hop)
    # peaks
    peaks = librosa.util.peak_pick(oenv, pre_max=3, post_max=3, pre_avg=10, post_avg=10, delta=0.07, wait=5)
    pt = times[peaks]
    pval = oenv[peaks]
    off = np.array([not speech_mask[min(len(y)-1, int(t*SR))] for t in pt])
    # onset peaks in gaps that are > 0.12 s after word end and > 0.05 before next start
    gap_mask = np.zeros(len(y), bool)
    for w1, w2 in zip(wt[:-1], wt[1:]):
        if w2["start"] - w1["end"] >= 0.20:
            a = int((w1["end"] + 0.12) * SR); b = int((w2["start"] - 0.06) * SR)
            if b > a:
                gap_mask[a:b] = True
    off_gap = np.array([gap_mask[min(len(y)-1, int(t*SR))] for t in pt])
    # tempo full
    tempo, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=SR, hop_length=hop)
    # tempogram autocorr pulse: find peak of normalized autocorr of oenv in 50-200 BPM
    env = oenv - np.mean(oenv); ac = np.correlate(env, env, mode="full")[len(env)-1:]
    ac = ac / (ac[0] + 1e-9)
    lag_lo = int(60 / 200 / (hop / SR)); lag_hi = int(60 / 50 / (hop / SR))
    seg = ac[lag_lo:lag_hi]
    lag = lag_lo + np.argmax(seg)
    bpm_ac = 60 / (lag * hop / SR)
    # HPSS
    yh, yp = librosa.effects.hpss(y)
    h_energy = np.mean(yh ** 2); p_energy = np.mean(yp ** 2)
    # centroid
    cent = librosa.feature.spectral_centroid(y=y, sr=SR, hop_length=hop)[0]
    # off-speech onsets using high threshold? count all peaks
    print("%-12s T=%.1f onset/min total=%.0f off=%.0f gap=%.0f (n=%d, gapn=%d) | tempo=%.0f bpm(Ac %.0f, conf %.2f) | H/P %.1f dB | cent med %.0f" % (
        vid, T, len(pt)/T*60, off.sum()/T*60, off_gap.sum()/T*60, len(pt), off_gap.sum(),
        float(np.asarray(tempo).ravel()[0]), bpm_ac, seg.max(), 10*np.log10(h_energy/p_energy), np.median(cent)))
