#!/usr/bin/env python3
"""S2: second/third pitch estimators on all 33 Film 003 VoxCPM2 takes + chosen raw
takes + the narrator-discovery reference. Tests whether high pyin medians
(217 Hz L7_t3, 269 Hz L8_t3, 273 Hz L11_t1) are octave doublings or real."""
import json, math, re, sys, warnings
from pathlib import Path
import numpy as np
import librosa

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
OUT = ROOT / "data" / "analysis"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def fstats(f0, mask=None):
    v = f0 if mask is None else f0[mask]
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    if len(v) == 0:
        return None
    med = float(np.median(v))
    p10, p90 = float(np.percentile(v, 10)), float(np.percentile(v, 90))
    return {"f0_median_hz": round(med, 1), "f0_p10_hz": round(p10, 1), "f0_p90_hz": round(p90, 1),
            "f0_range_st": round(float(12 * math.log2(p90 / p10)), 2),
            "f0_std_st": round(float(np.std(12 * np.log2(v / med))), 2), "n": int(len(v))}


def acf_f0(y, sr, fmin=60, fmax=350, frame=1024, hop=256):
    """Frame-wise normalized autocorrelation pitch + octave check (T vs 2T)."""
    n = 1 + (len(y) - frame) // hop
    if n <= 0:
        return None
    lmin, lmax = int(sr / fmax), int(sr / fmin)
    f0s, ratios = [], []
    for i in range(n):
        x = y[i * hop:i * hop + frame].astype(float)
        if np.sqrt(np.mean(x * x)) < 0.008:
            continue
        x = x - x.mean()
        ac = np.correlate(x, x, mode="full")[frame - 1:]
        if ac[0] <= 0:
            continue
        ac = ac / ac[0]
        seg = ac[lmin:lmax]
        # local maxima
        idx = [j for j in range(1, len(seg) - 1) if seg[j] > seg[j - 1] and seg[j] >= seg[j + 1]]
        if not idx:
            continue
        best = max(idx, key=lambda j: seg[j])
        if seg[best] < 0.35:
            continue
        lag = lmin + best
        f0s.append(sr / lag)
        # octave check: correlation at 2*lag (if inside record)
        if 2 * lag < len(ac):
            ratios.append(float(ac[2 * lag] - ac[lag]))
    if not f0s:
        return None
    f0s = np.array(f0s)
    med = float(np.median(f0s))
    return {"f0_median_hz": round(med, 1), "iQR_hz": [round(float(np.percentile(f0s, 25)), 1), round(float(np.percentile(f0s, 75)), 1)],
            "n": int(len(f0s)), "share_2T_higher_acf": round(float(np.mean(np.array(ratios) > 0.05)), 3) if ratios else None}


def analyze(path):
    y, sr = librosa.load(str(path), sr=16000, mono=True)
    dur = len(y) / sr
    yt, idx = librosa.effects.trim(y, top_db=35)
    out = {"file": path.name, "dur_s": round(dur, 3),
           "file_bytes": path.stat().st_size}
    # method A: original pyin 65-350
    f0a, va, pa = librosa.pyin(yt, fmin=65, fmax=350, sr=sr, frame_length=2048, hop_length=512)
    out["pyin_65_350"] = fstats(f0a)
    voiced = ~np.isnan(f0a)
    # method B: pyin restricted to adult-male band 55-200
    f0b, vb, pb = librosa.pyin(yt, fmin=55, fmax=200, sr=sr, frame_length=2048, hop_length=512)
    out["pyin_55_200"] = fstats(f0b)
    # method C: YIN 65-350 on the same voiced frames as method A
    f0c = librosa.yin(yt, fmin=65, fmax=350, sr=sr, frame_length=2048, hop_length=512)
    m = min(len(voiced), len(f0c))
    out["yin_65_350_voicedmask"] = fstats(f0c[:m], voiced[:m])
    out["yin_65_350_allframes"] = fstats(f0c)
    # method D: YIN restricted 55-200
    f0d = librosa.yin(yt, fmin=55, fmax=200, sr=sr, frame_length=2048, hop_length=512)
    out["yin_55_200"] = fstats(f0d)
    # method E: ACF
    out["acf_60_350"] = acf_f0(yt, sr)
    # frame-level agreement between pyin and yin
    if out["yin_65_350_voicedmask"] and out["pyin_65_350"]:
        ratio = f0c[:m][voiced[:m]] / np.maximum(f0a[voiced[:m]], 1e-6)
        out["yin_over_pyin_median_ratio"] = round(float(np.median(ratio)), 3)
        out["share_yin_half_of_pyin"] = round(float(np.mean(np.abs(ratio - 0.5) < 0.12)), 3)
        out["share_yin_higher_than_pyin_1.5x"] = round(float(np.mean(ratio > 1.5)), 3)
    return out


targets = []
for lid in [f"L{i}" for i in range(1, 12)]:
    targets.append(PB / "public" / "voice" / "raw" / f"{lid}.wav")
targets.append(PB / "public" / "voice" / "references" / "narrator-discovery" / "reference.wav")
for p in sorted((PB / "public" / "voice" / "takes").glob("L*_t*_s*.wav")):
    targets.append(p)

res = []
for p in targets:
    r = analyze(p)
    res.append(r)
    def gm(meth, key="f0_median_hz"):
        return r[meth][key] if r.get(meth) else None
    A, B, C, D, E = gm("pyin_65_350"), gm("pyin_55_200"), gm("yin_65_350_voicedmask"), gm("yin_55_200"), gm("acf_60_350")
    fmt = lambda x: f"{x:6.1f}" if isinstance(x, (int, float)) else "  None"
    print(f"{r['file']:26s} dur {r['dur_s']:5.2f} | pyin350 {fmt(A)} | pyin200 {fmt(B)} | yin350 {fmt(C)} | yin200 {fmt(D)} | acf {fmt(E)} | yin/pyin {r.get('yin_over_pyin_median_ratio')} share_half {r.get('share_yin_half_of_pyin')} acf2T {r['acf_60_350'] and r['acf_60_350']['share_2T_higher_acf']}")

(OUT / "s2_ours_pitch_methods.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
# compact summary
print("\nMethod medians across chosen 11 lines:")
chosen = [r for r in res if r["file"] in {f"L{i}.wav" for i in range(1, 12)}]
for meth in ["pyin_65_350", "pyin_55_200", "yin_65_350_voicedmask", "yin_55_200", "acf_60_350"]:
    meds = [r[meth]["f0_median_hz"] for r in chosen if r.get(meth)]
    print(meth, "spread st:", round(float(12 * math.log2(max(meds) / min(meds))), 2), "values:", meds)
