#!/usr/bin/env python3
"""Measure Film 003's chosen voice takes and all 33 VoxCPM2 takes with the same
prosody measures used on the reference videos, to quantify voice drift."""
import json, math, re, sys
from pathlib import Path
import numpy as np
import librosa

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
OUT = Path(__file__).resolve().parent.parent / "data" / "ours"
OUT.mkdir(parents=True, exist_ok=True)


def measure(wav):
    y, sr = librosa.load(str(wav), sr=16000, mono=True)
    dur = len(y) / sr
    yt, idx = librosa.effects.trim(y, top_db=35)
    t0 = idx[0] / sr
    f0, vflag, vprob = librosa.pyin(yt, fmin=65, fmax=350, sr=sr, frame_length=2048, hop_length=512)
    voiced = f0[~np.isnan(f0)]
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0]
    rms_db = 20 * np.log10(np.maximum(rms, 1e-6))
    speech = rms_db[rms_db > (np.percentile(rms_db, 90) - 30)]
    # energy-based pauses: below speech_med - 22 dB for >= 0.15 s inside speech region
    thr = np.median(speech) - 22 if len(speech) else -40
    quiet = rms_db < thr
    pauses = []
    run_start = None
    for i, q in enumerate(quiet):
        if q and run_start is None:
            run_start = i
        if (not q or i == len(quiet) - 1) and run_start is not None:
            d = (i - run_start) * 256.0 / sr
            if d >= 0.15:
                pauses.append(round(d, 2))
            run_start = None
    # trim start/end pauses
    if pauses:
        pauses = pauses[1:-1] if len(pauses) > 2 else []
    med = float(np.median(voiced)) if len(voiced) else None
    return {
        "dur_s": round(dur, 2),
        "f0_median_hz": round(med, 1) if med else None,
        "f0_p10_hz": round(float(np.percentile(voiced, 10)), 1) if len(voiced) else None,
        "f0_p90_hz": round(float(np.percentile(voiced, 90)), 1) if len(voiced) else None,
        "f0_range_st": round(float(12 * np.log2(np.percentile(voiced, 90) / np.percentile(voiced, 10))), 2) if len(voiced) else None,
        "f0_std_st": round(float(np.std(12 * np.log2(voiced / med))), 2) if len(voiced) and med else None,
        "rms_dynamic_db": round(float(np.percentile(speech, 90) - np.percentile(speech, 10)), 1) if len(speech) else None,
        "pauses_s": pauses,
        "pause_max_s": max(pauses) if pauses else 0.0,
    }


script = json.loads((PB / "script.json").read_text(encoding="utf-8"))
lines = {l["id"]: l["text"] for l in script["lines"]}
res = {"chosen": {}, "takes": {}}
for lid, text in lines.items():
    wav = PB / "public" / "voice" / "raw" / f"{lid}.wav"
    m = measure(wav)
    nw = len(re.findall(r"[A-Za-z0-9']+", text))
    m["words"] = nw
    m["wps"] = round(nw / max(m["dur_s"], 1e-3), 2)
    m["text"] = text
    res["chosen"][lid] = m
    print(lid, m["dur_s"], "s", m["wps"], "wps", m["f0_median_hz"], "Hz", "range", m["f0_range_st"], "st", "pauses", m["pauses_s"])

# all takes
by_line = {}
for p in sorted((PB / "public" / "voice" / "takes").glob("*.wav")):
    mm = re.match(r"(L\d+)", p.stem)
    if not mm:
        continue
    lid = mm.group(1)
    try:
        m = measure(p)
    except Exception as e:
        continue
    by_line.setdefault(lid, []).append({"file": p.name, **m})
res["takes"] = by_line
print("\nAll takes f0 median by line:")
all_med = []
for lid, arr in by_line.items():
    vals = [a["f0_median_hz"] for a in arr if a["f0_median_hz"]]
    all_med += vals
    print(lid, len(arr), "takes | f0 medians:", vals, "| min-max spread st:", round(12 * math.log2(max(vals) / min(vals)), 2) if vals else None)
print("overall take f0 min/median/max:", min(all_med), float(np.median(all_med)), max(all_med), "spread st:", round(12 * math.log2(max(all_med) / min(all_med)), 2))
chosen_med = [v["f0_median_hz"] for v in res["chosen"].values() if v["f0_median_hz"]]
print("chosen lines f0 spread st:", round(12 * math.log2(max(chosen_med) / min(chosen_med)), 2), chosen_med)
(OUT / "voice_ours.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
