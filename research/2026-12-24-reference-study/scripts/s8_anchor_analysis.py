#!/usr/bin/env python3
"""S8: measure old reference.wav, candidate anchor trims/splices, and write anchor files.

Writes data/analysis/s8_anchors.json and data/pilot_s8/anchors/*.wav.
Reads power-bill audio read-only; writes only under reference-study.
"""
import json, math, sys, warnings
from pathlib import Path
# avoid scripts/coverage.py shadowing the coverage package numba imports
sys.path = [p for p in sys.path if not p.replace("\\", "/").rstrip("/").endswith("/scripts")]
import numpy as np
import librosa
import soundfile as sf

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
PILOT = ROOT / "data" / "pilot_s8"
ADIR = PILOT / "anchors"
ADIR.mkdir(parents=True, exist_ok=True)
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
REF = PB / "public" / "voice" / "references" / "narrator-discovery" / "reference.wav"
TAKES = PB / "public" / "voice" / "takes"
RAW = PB / "public" / "voice" / "raw"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def analyze(y, sr=16000):
    y = np.asarray(y, dtype=np.float32)
    dur = len(y) / sr
    if len(y) < sr // 10 or np.max(np.abs(y)) <= 0:
        return {"dur_s": round(dur, 3), "voiced_pct": 0.0, "mean_vprob": 0.0, "f0_median_hz": None}
    yt, idx = librosa.effects.trim(y, top_db=35)
    f0, vflag, vprob = librosa.pyin(yt, fmin=65, fmax=350, sr=sr, frame_length=2048, hop_length=512)
    v = ~np.isnan(f0)
    voiced_pct = 100.0 * float(v.mean()) if len(v) else 0.0
    mean_vp = float(np.nanmean(vprob)) if vprob is not None and len(vprob) else 0.0
    if v.any():
        med = float(np.median(f0[v]))
        p10, p90 = float(np.percentile(f0[v], 10)), float(np.percentile(f0[v], 90))
        rng = 12 * math.log2(p90 / p10) if p10 > 0 else None
        std = float(np.std(12 * np.log2(f0[v] / med)))
    else:
        med = p10 = p90 = rng = std = None
    # 2-s phrase median IQR (non-overlap blocks on pyin frames)
    hop_s = 512 / sr
    times = np.arange(len(f0)) * hop_s
    meds = []
    t = 0.0
    while t + 2.0 <= dur + 1e-6:
        m = (times >= t) & (times < t + 2.0) & v
        if m.sum() >= 4:
            meds.append(float(np.median(f0[m])))
        t += 2.0
    if len(meds) >= 3:
        lm = np.log2(meds)
        piqr = float((np.percentile(lm, 75) - np.percentile(lm, 25)) * 12)
    else:
        piqr = None
    # internal gaps: energy below (rms speech median - 25 dB) for >=0.22 s
    hop = 160
    rms = librosa.feature.rms(y=y, frame_length=640, hop_length=hop)[0]
    rdb = 20 * np.log10(np.maximum(rms, 1e-9))
    thr = float(np.median(rdb[rdb > np.percentile(rdb, 60)]) - 25) if len(rdb) else -50
    low = rdb < thr
    gaps, i = [], 0
    while i < len(low):
        if low[i]:
            j = i
            while j < len(low) and low[j]:
                j += 1
            d = (j - i) * hop / sr
            if d >= 0.22 and i > 1 and j < len(low) - 1:
                gaps.append(round(d, 2))
            i = j
        else:
            i += 1
    rms_dbfs = float(20 * np.log10(max(np.sqrt(np.mean(y * y)), 1e-9)))
    return {"dur_s": round(dur, 3), "voiced_pct": round(voiced_pct, 1), "mean_vprob": round(mean_vp, 3),
            "f0_median_hz": round(med, 1) if med else None, "f0_p10_hz": round(p10, 1) if p10 else None,
            "f0_p90_hz": round(p90, 1) if p90 else None, "f0_range_st": round(rng, 2) if rng else None,
            "f0_std_st": round(std, 2) if std else None,
            "phrase_iqr_2s_st": round(piqr, 2) if piqr is not None else None,
            "n_2s_phrases": len(meds), "gaps_ge_022s": gaps, "max_gap_s": max(gaps) if gaps else 0.0,
            "rms_dbfs": round(rms_dbfs, 1), "peak": round(float(np.max(np.abs(y))), 3)}


def load16(path, mono=True):
    y, sr = librosa.load(str(path), sr=16000, mono=mono)
    return y, sr


ref_y, sr = load16(REF)
res = {"old_reference": analyze(ref_y)}

# 1) reference phrase trims (existing voice, no new voice invented)
trims = {"ref_0_2p5": (0.0, 2.50), "ref_3p2_4p85": (3.20, 4.85), "ref_5p2_6p5": (5.20, 6.50), "ref_6p9_9p37": (6.90, len(ref_y) / sr)}
res["ref_trims"] = {}
for name, (a, b) in trims.items():
    seg = ref_y[int(a * sr):int(b * sr)]
    res["ref_trims"][name] = {**analyze(seg), "range_s": [a, b]}
    sf.write(ADIR / f"{name}.wav", seg, sr)

# 2) existing raw/take candidates (old TTS of same anchor voice)
cands = {
    "take_L2_t1": TAKES / "L2_t1_s1201.wav",
    "take_L4_t1": TAKES / "L4_t1_s1401.wav",
    "take_L9_t3": TAKES / "L9_t3_s1903.wav",
    "take_L5_t2": TAKES / "L5_t2_s1502.wav",
    "take_L11_t3": TAKES / "L11_t3_s2103.wav",
}
res["take_candidates"] = {}
ys = {}
for name, p in cands.items():
    y, _ = load16(p)
    ys[name] = y
    res["take_candidates"][name] = analyze(y)

# 3) splice of the two cleanest in-band old takes: L2_t1 + 0.18 s silence + L4_t1
splice = np.concatenate([ys["take_L2_t1"], np.zeros(int(0.18 * sr), dtype=np.float32), ys["take_L4_t1"]])
res["splice_L2t1_L4t1"] = analyze(splice)
sf.write(ADIR / "anchor_proxy_splice_L2t1_L4t1.wav", splice, sr)

# 4) single cleanest take L4_t1 (also write as proxy alternative)
sf.write(ADIR / "anchor_proxy_L4t1.wav", ys["take_L4_t1"], sr)
# also trimmed reference opening saved above
(OUT / "s8_anchors.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res, indent=1)[:5000])
