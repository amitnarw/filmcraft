#!/usr/bin/env python3
"""S2 round-1 fix: calibrate anchor requirements against the 24 narrated 2026 Zack
clips and the current narrator-discovery reference.

2-second phrase definition: non-overlapping fixed 2.0 s windows from clip start
(16 kHz mono wav, no trim needed for windowing; windows with >=15 pyin-voiced
frames at hop 512 = 0.032 s). Phrase medians in Hz -> semitone deviations from
clip median; IQR, full range, max adjacent jump; also dead-gap / low-energy gaps,
unvoiced bursts, voiced coverage, mean vprob. Writes s2_anchor_calibration.json."""
import json, math, sys
from pathlib import Path
import numpy as np
import librosa

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
AUD = OUT / "s2_audio_wav"
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def st(a, b):
    return 12.0 * math.log2(a / b)


def pct(xs, q):
    return float(np.percentile(xs, q)) if xs else None


def analyze(path, label):
    y, sr = librosa.load(str(path), sr=16000, mono=True)
    dur = len(y) / sr
    f0, vflag, vprob = librosa.pyin(y, fmin=65, fmax=350, sr=sr, frame_length=2048, hop_length=512)
    ft = np.arange(len(f0)) * 512.0 / sr
    voiced = ~np.isnan(f0)
    med = float(np.median(f0[voiced])) if voiced.any() else None
    # 2-second phrase medians
    phrase_meds = []
    win = 2.0
    for a in np.arange(0, dur, win):
        m = voiced & (ft >= a) & (ft < a + win)
        if m.sum() >= 15:
            phrase_meds.append(float(np.median(f0[m])))
    stdev = [st(x, med) for x in phrase_meds] if med else []
    iqr = (pct(stdev, 75) - pct(stdev, 25)) if len(stdev) >= 2 else None
    rng = (max(stdev) - min(stdev)) if len(stdev) >= 2 else None
    adj = [abs(b - a) for a, b in zip(stdev, stdev[1:])] if len(stdev) >= 2 else []
    # energy / gaps
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0]
    rdb = 20 * np.log10(np.maximum(rms, 1e-7))
    rt = np.arange(len(rdb)) * 256.0 / sr
    speech_like = rdb > (np.percentile(rdb, 90) - 30)
    med_rms = float(np.median(rdb[speech_like])) if speech_like.any() else -40.0
    quiet = rdb < (med_rms - 25.0)
    active_fraction = float(np.mean(~quiet))
    # longest quiet gap >=0.3 s (including boundaries separately)
    gaps = []
    i = 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            d = (j - i) * 256.0 / sr
            if d >= 0.30:
                gaps.append({"start": round(i * 256.0 / sr, 2), "dur": round(d, 2),
                             "internal": bool(i > 0 and j < len(quiet))})
            i = j
        else:
            i += 1
    internal_gaps = [g for g in gaps if g["internal"]]
    # loud unvoiced runs: rms > med_rms-6 and pyin not voiced for >=0.5 s
    loud_unvoiced = []
    frame_t = np.arange(len(f0)) * 512.0 / sr
    # map rms speech mask to f0 frames
    uv = np.zeros(len(f0), bool)
    for k, t in enumerate(frame_t):
        m = (rt >= t) & (rt < t + 512.0 / sr)
        if m.any():
            uv[k] = (not voiced[k]) and bool(np.mean(rdb[m]) > med_rms - 6)
    i = 0
    while i < len(uv):
        if uv[i]:
            j = i
            while j < len(uv) and uv[j]:
                j += 1
            d = (j - i) * 512.0 / sr
            if d >= 0.40:
                loud_unvoiced.append({"start": round(i * 512.0 / sr, 2), "dur": round(d, 2)})
            i = j
        else:
            i += 1
    # max consecutive low-energy dead gap anywhere (rms < med-35 dB)
    dead = rdb < (med_rms - 35.0)
    dead_max, i = 0.0, 0
    while i < len(dead):
        if dead[i]:
            j = i
            while j < len(dead) and dead[j]:
                j += 1
            dead_max = max(dead_max, (j - i) * 256.0 / sr)
            i = j
        else:
            i += 1
    return {
        "id": label, "dur_s": round(dur, 2), "voiced_pct": round(100 * float(voiced.mean()), 1),
        "mean_vprob": round(float(np.nanmean(vprob)), 3), "f0_median_hz": round(med, 1) if med else None,
        "n_phrase_windows": len(stdev), "phrase_medians_hz": [round(x, 1) for x in phrase_meds],
        "phrase_iqr_st": round(iqr, 2) if iqr is not None else None,
        "phrase_range_st": round(rng, 2) if rng is not None else None,
        "phrase_adj_jump_max_st": round(max(adj), 2) if adj else None,
        "active_fraction_gt_med_minus_25db": round(active_fraction, 4),
        "max_internal_gap_ge_0p3_s": max([g["dur"] for g in internal_gaps], default=0.0),
        "n_internal_gaps_ge_0p3": len(internal_gaps),
        "max_dead_gap_s": round(dead_max, 2),
        "loud_unvoiced_runs_ge_0p4": loud_unvoiced[:4],
        "n_loud_unvoiced_runs": len(loud_unvoiced),
    }


z = json.loads((OUT / "s2_zack_prosody.json").read_text(encoding="utf-8"))
ids26 = [r["id"] for r in z["rows"] if r["era"] == "2026" and not r["special"]]
res26 = [analyze(AUD / f"{v}.wav", v) for v in ids26]
ref = analyze(PB / "public" / "voice" / "references" / "narrator-discovery" / "reference.wav", "narrator-discovery_ref")


def col(key):
    return [r[key] for r in res26 if r.get(key) is not None]


print("=== 2026 narrated clips (n=24) 2-s phrase-median f0 ===")
for k in ["phrase_iqr_st", "phrase_range_st", "phrase_adj_jump_max_st", "voiced_pct", "mean_vprob", "active_fraction_gt_med_minus_25db", "max_internal_gap_ge_0p3_s", "max_dead_gap_s", "n_loud_unvoiced_runs"]:
    xs = col(k)
    print(f" {k:28s} p10 {pct(xs,10):.2f} median {np.median(xs):.2f} p90 {pct(xs,90):.2f} min {min(xs):.2f} max {max(xs):.2f}")
print(" clips with phrase IQR <=2 st:", sum(1 for r in res26 if r["phrase_iqr_st"] is not None and r["phrase_iqr_st"] <= 2.0), "/", len(res26))
print(" clips with phrase range <=10.4 st:", sum(1 for r in res26 if r["phrase_range_st"] is not None and r["phrase_range_st"] <= 10.4), "/", len(res26))
print(" clips with adj jump <=9 st:", sum(1 for r in res26 if r["phrase_adj_jump_max_st"] is not None and r["phrase_adj_jump_max_st"] <= 9.0), "/", len(res26))
print(" clips with voiced >=50%:", sum(1 for r in res26 if r["voiced_pct"] >= 50), " mean_vprob >=0.4:", sum(1 for r in res26 if r["mean_vprob"] >= 0.4), " mean_vprob range:", round(min(col("mean_vprob")),3), round(max(col("mean_vprob")),3))
print(" reference:", json.dumps(ref, indent=1))
out = {"zack_2026": res26, "reference": ref}
(OUT / "s2_anchor_calibration.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
