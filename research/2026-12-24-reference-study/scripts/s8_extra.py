#!/usr/bin/env python3
"""S8: small extras: measure fresh-repeat B wavs; compact summary of calibration."""
import json, math, sys, warnings
from pathlib import Path
sys.path = [p for p in sys.path if not p.replace("\\", "/").rstrip("/").endswith("/scripts")]
import numpy as np
import librosa
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
PILOT = ROOT / "data" / "pilot_s8" / "pilot"


def meas(p):
    y, sr = librosa.load(str(p), sr=16000, mono=True)
    yt, _ = librosa.effects.trim(y, top_db=35)
    f0, vf, vp = librosa.pyin(yt, fmin=65, fmax=350, sr=sr, frame_length=2048, hop_length=512)
    v = ~np.isnan(f0)
    vo = f0[v]
    med = float(np.median(vo)) if len(vo) else None
    p10 = float(np.percentile(vo, 10)) if len(vo) else None
    p90 = float(np.percentile(vo, 90)) if len(vo) else None
    return {"dur_s": round(len(y) / sr, 3), "f0_median_hz": round(med, 1) if med else None,
            "f0_range_st": round(float(12 * math.log2(p90 / p10)), 2) if p10 else None,
            "f0_std_st": round(float(np.std(12 * np.log2(vo / med))), 2) if med else None,
            "voiced_pct": round(100 * float(v.mean()), 1)}


rep = {}
for n in ["B_old_neutral_s1103", "B_fresh_run1_s1103", "B_fresh_run2_s1103", "C_clean_neutral_s1103"]:
    p = PILOT / f"{n}.wav"
    if p.exists():
        rep[n] = meas(p)
cal = json.loads((OUT / "s8_calibration.json").read_text(encoding="utf-8"))
out = {"fresh_metrics": rep, "chosen_old_vs_bands": cal.get("chosen_old_vs_bands"),
       "gate_probs": {k: v for k, v in cal.get("all_lines_gate_probability_if_p10_p90", {}).items()
                      if k.startswith("matched")},
       "within_clip": cal.get("within_clip_sentence_median_spread_st")}
(OUT / "s8_extra.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
