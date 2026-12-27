#!/usr/bin/env python3
"""S6: inspect audio in a time window: 50 ms RMS in bands + spectral flatness/centroid."""
import sys
from pathlib import Path
sys.path = [p for p in sys.path if Path(p or ".").resolve() != Path(__file__).resolve().parent]
import numpy as np, soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parent.parent
WAV = ROOT / "data" / "raw_s6" / "wav"
SR = 48000


def db(x):
    return 20 * np.log10(max(1e-9, float(np.sqrt(np.mean(np.square(x))))))


def analyze(vid, t0, t1, win=0.08, hop=0.04):
    x, sr = sf.read(str(WAV / f"{vid}.wav"), dtype="float32", always_2d=True)
    y = x.mean(axis=1)
    print(f"=== {vid} {t0}-{t1}")
    sos = {
        "low(40-250)": signal.butter(4, [40, 250], btype="bandpass", fs=sr, output="sos"),
        "mid(250-2k)": signal.butter(4, [250, 2000], btype="bandpass", fs=sr, output="sos"),
        "hi(2k-8k)": signal.butter(4, [2000, 8000], btype="bandpass", fs=sr, output="sos"),
        "air(8k-16k)": signal.butter(4, [8000, 16000], btype="bandpass", fs=sr, output="sos"),
    }
    a, b = int(t0 * sr), int(t1 * sr)
    seg = y[a:b]
    for name, sos1 in sos.items():
        filt = signal.sosfilt(sos1, y)
        print(f"  {name:12s}: total {db(filt[a:b]):6.1f} dB")
    # STFT metrics
    f, tt, S = signal.spectrogram(seg, fs=sr, nperseg=2048, noverlap=1536, scaling="spectrum")
    P = np.abs(S) ** 2 + 1e-18
    cent = (f[:, None] * P).sum(0) / P.sum(0)
    flat = np.exp(np.mean(np.log(P[1:]), axis=0)) / np.mean(P[1:], axis=0)
    print("  centroid med %.0f Hz, flatness med %.4f" % (np.median(cent), np.median(flat)))
    # print 100ms windows
    w = int(win * sr)
    for s in range(0, len(seg) - w // 2, w):
        chunk = seg[s:s + w]
        f1, t1_, S1 = signal.spectrogram(chunk, fs=sr, nperseg=min(2048, len(chunk)), noverlap=min(1536, len(chunk) // 2))
        P1 = np.abs(S1) ** 2 + 1e-18
        c = (f1[:, None] * P1).sum() / P1.sum()
        print("   t=%.2f  rms=%6.1f  cent=%5.0f" % (t0 + s / sr, db(chunk), c))


if __name__ == "__main__":
    vid = sys.argv[1]
    t0, t1 = float(sys.argv[2]), float(sys.argv[3])
    analyze(vid, t0, t1)
