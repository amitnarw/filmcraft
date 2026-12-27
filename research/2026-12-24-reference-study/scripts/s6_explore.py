#!/usr/bin/env python3
"""S6 exploratory: print gap/word RMS and spectral stats for a few clips."""
import json, sys
from pathlib import Path
# avoid local scripts/coverage.py shadowing the coverage package numba needs
sys.path = [p for p in sys.path if Path(p or ".").resolve() != Path(__file__).resolve().parent]
import numpy as np, soundfile as sf, librosa

ROOT = Path(__file__).resolve().parent.parent
WAV = ROOT / "data" / "raw_s6" / "wav"
SR = 48000


def rms_db(x):
    return 20 * np.log10(max(1e-9, float(np.sqrt(np.mean(np.square(x))))))


def main(ids):
    for vid in ids:
        x, sr = sf.read(str(WAV / f"{vid}.wav"), dtype="float32", always_2d=True)
        y = x.mean(axis=1)
        js = json.loads((ROOT / "data" / "zack" / f"{vid}.json").read_text(encoding="utf-8"))
        wt = js["audio"]["word_timings"]
        n = len(y)
        word_rms = []
        for w in wt:
            a, b = int(w["start"] * sr), int(min(len(y), w["end"] * sr))
            if b > a:
                word_rms.append(rms_db(y[a:b]))
        gaps = []
        for w1, w2 in zip(wt[:-1], wt[1:]):
            g = w2["start"] - w["end"] if False else w2["start"] - w1["end"]
            if g >= 0.12:
                a = int((w1["end"] + 0.04) * sr)
                b = int((w2["start"] - 0.04) * sr)
                if b - a < 480:
                    continue
                seg = y[a:b]
                gaps.append((w1["end"], w2["start"], g, rms_db(seg),
                             librosa.feature.spectral_centroid(y=seg, sr=sr).mean() if len(seg) > 2048 else np.nan))
        all_rms = rms_db(y)
        wr = np.array(word_rms)
        print("=" * 80)
        print(vid, js["title"], "dur", len(y) / sr, "words", len(wt), "allRMS", round(all_rms, 1))
        print("word RMS p10/med/p90", np.round(np.percentile(wr, [10, 50, 90]), 1))
        print("first start", wt[0]["start"], "last end", wt[-1]["end"], "tail", round(len(y) / sr - wt[-1]["end"], 2))
        if gaps:
            gr = np.array([g[3] for g in gaps])
            print("gaps>=.12:", len(gaps), "gap RMS p10/med/p90", np.round(np.percentile(gr, [10, 50, 90]), 1),
                  "max gap", round(max(g[2] for g in gaps), 2))
            print("gap-speech med", round(np.median(wr) - np.median(gr), 1))
            print("largest gaps:")
            for g in sorted(gaps, key=lambda z: -z[2])[:6]:
                print("   gap %.2f  [%.2f-%.2f] rms %.1f  below speech %.1f  cent %.0f" %
                      (g[2], g[0], g[1], g[3], np.median(wr) - g[3], g[4]))
            print("highest-RMS gaps:")
            for g in sorted(gaps, key=lambda z: -z[3])[:5]:
                print("   gap %.2f  [%.2f-%.2f] rms %.1f  below speech %.1f  cent %.0f" %
                      (g[2], g[0], g[1], g[3], np.median(wr) - g[3], g[4]))
        # intro/outro
        a0 = int(wt[0]["start"] * sr)
        print("intro 0..firstword:", round(a0, 3), "rms", round(rms_db(y[:max(1, a0)]), 1) if a0 > 0 else None)
        e = int(wt[-1]["end"] * sr)
        tail = y[e:]
        if len(tail):
            print("tail rms %.1f  first 0.1s %.1f  last 0.2s %.1f" % (rms_db(tail), rms_db(tail[:int(.1 * sr)]), rms_db(tail[-int(.2 * sr):])))
        # full vs gaps centroid
        print("centroid full %.0f" % librosa.feature.spectral_centroid(y=y, sr=sr).mean())


if __name__ == "__main__":
    main(sys.argv[1:] or ["f4maj812xzQ", "Wan3zZ2efH0", "28tsWUtJP7U", "l6wc3_g3phc"])
