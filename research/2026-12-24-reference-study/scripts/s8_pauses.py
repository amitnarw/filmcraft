#!/usr/bin/env python3
"""S8: one energy pause detector applied to (a) 24 narrated 2026 Zack re-downloaded
audio, (b) old Film 003 chosen raw takes, (c) pilot outputs. Checks whether a
unified pause definition gives attainable targets (audit F-C4 / F-C12)."""
import json, sys, warnings
from pathlib import Path
sys.path = [p for p in sys.path if not p.replace("\\", "/").rstrip("/").endswith("/scripts")]
import numpy as np
import librosa

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

z = json.loads((OUT / "s2_zack_prosody.json").read_text(encoding="utf-8"))
cur = [r for r in z["rows"] if r["era"] == "2026" and not r["special"]]


def energy_pauses(y, sr=16000, delta_db=25.0, min_dur=0.18, frame=1024, hop=256):
    rms = librosa.feature.rms(y=y, frame_length=frame, hop_length=hop)[0]
    db = 20 * np.log10(np.maximum(rms, 1e-6))
    thr_active = np.percentile(db, 90) - 30
    active_mask = db > thr_active
    if active_mask.sum() < 5:
        return {"pauses": [], "speech_med_db": None, "span_s": 0.0}
    med = float(np.median(db[active_mask]))
    low = db < (med - delta_db)
    idx = np.where(~low)[0]
    a, b = int(idx[0]), int(idx[-1])
    hop_s = hop / sr
    pauses = []
    i = a
    while i <= b:
        if low[i]:
            j = i
            while j <= b and low[j]:
                j += 1
            d = (j - i) * hop_s
            if d >= min_dur:
                pauses.append(round(d, 2))
            i = j
        else:
            i += 1
    span = (b - a + 1) * hop_s
    return {"pauses": pauses, "speech_med_db": round(med, 1), "span_s": round(span, 2)}


def stats(vals):
    vals = [v for v in vals if v is not None]
    if not vals:
        return {}
    return {"n": len(vals), "p10": round(float(np.percentile(vals, 10)), 3), "median": round(float(np.median(vals)), 3),
            "p90": round(float(np.percentile(vals, 90)), 3), "min": round(min(vals), 3), "max": round(max(vals), 3),
            "mean": round(float(np.mean(vals)), 3)}


res = {"detector": "energy: frame RMS 1024/256 @16k; active = dB > p90-30; speech_med = median active dB; pause = below speech_med - delta for >= min_dur, inside first..last non-quiet frame", "zack_2026": {}, "old_chosen": {}, "pilot": {}}

# (a) zack 24 re-downloaded audio
zrates, zmax, zrates_whisper = [], [], []
zrows = []
for r in cur:
    vid = r["id"]
    p = OUT / "s2_audio_wav" / f"{vid}.wav"
    if not p.exists():
        continue
    y, sr = librosa.load(str(p), sr=16000, mono=True)
    d = energy_pauses(y, delta_db=25.0, min_dur=0.18)
    p25 = [x for x in d["pauses"] if x >= 0.25]
    rate = len(p25) / max(d["span_s"], 1e-3) if d["span_s"] else None
    zrates.append(rate)
    zmax.append(max(p25) if p25 else 0.0)
    stored_rate = r.get("pause_rate_p25_per_s")
    zrates_whisper.append(stored_rate)
    zrows.append({"id": vid, "energy_pause_rate_per_s": round(rate, 3) if rate else None,
                  "energy_pause_max_s": max(p25) if p25 else 0.0, "energy_n_ge_025": len(p25),
                  "energy_pauses": d["pauses"], "whisper_wordgap_rate_per_s": stored_rate,
                  "whisper_wordgap_max_s": r.get("pause_max_s")})
res["zack_2026"] = {"n_files": len(zrows), "delta25_rate_p25_per_s": stats(zrates), "delta25_max_pause_s": stats(zmax),
                    "whisper_wordgap_rate_p25_per_s": stats(zrates_whisper),
                    "pass_ge_025_rate_band_0p19_0p31": sum(1 for v in zrates if v is not None and 0.19 <= v <= 0.31),
                    "rows": zrows}

# sensitivity for delta: 22, 25, 30 / min_dur 0.25
sens = {}
for delta in [20.0, 22.0, 25.0, 30.0]:
    rs, mx = [], []
    for r in cur:
        p = OUT / "s2_audio_wav" / f"{r['id']}.wav"
        if not p.exists():
            continue
        y, sr = librosa.load(str(p), sr=16000, mono=True)
        d = energy_pauses(y, delta_db=delta, min_dur=0.25)
        rate = len(d["pauses"]) / max(d["span_s"], 1e-3) if d["span_s"] else 0.0
        rs.append(rate); mx.append(max(d["pauses"]) if d["pauses"] else 0.0)
    sens[f"delta_{delta:g}_min_0p25"] = {"rate": stats(rs), "max_s": stats(mx)}
res["zack_2026"]["sensitivity"] = sens

# (b) old chosen takes
orows = []
for i in range(1, 12):
    p = PB / "public" / "voice" / "raw" / f"L{i}.wav"
    if not p.exists():
        continue
    y, sr = librosa.load(str(p), sr=16000, mono=True)
    d = energy_pauses(y, delta_db=25.0, min_dur=0.18)
    dur = len(y) / sr
    p25 = [x for x in d["pauses"] if x >= 0.25]
    orows.append({"line": f"L{i}", "dur_s": round(dur, 2), "pauses_ge_018": d["pauses"],
                  "pauses_ge_025": p25, "rate_ge_025_per_s": round(len(p25) / dur, 3),
                  "rate_ge_025_per_speech_s": round(len(p25) / max(d["span_s"], 1e-3), 3),
                  "max_pause_s": max(d["pauses"]) if d["pauses"] else 0.0})
res["old_chosen"] = {"rows": orows,
                     "total_rate_ge_025_per_s": round(sum(len(o["pauses_ge_025"]) for o in orows) / max(sum(o["dur_s"] for o in orows), 1e-3), 3),
                     "total_pauses_ge_025": sum(len(o["pauses_ge_025"]) for o in orows),
                     "total_s": round(sum(o["dur_s"] for o in orows), 2),
                     "total_pauses_ge_018": sum(len(o["pauses_ge_018"]) for o in orows)}

# (c) pilot outputs
prows = []
for p in sorted((ROOT / "data" / "pilot_s8" / "pilot").glob("*.wav")):
    y, sr = librosa.load(str(p), sr=16000, mono=True)
    d = energy_pauses(y, delta_db=25.0, min_dur=0.18)
    p25 = [x for x in d["pauses"] if x >= 0.25]
    dur = len(y) / sr
    prows.append({"name": p.stem, "dur_s": round(dur, 2), "pauses_ge_018": d["pauses"],
                  "rate_ge_025_per_s": round(len(p25) / dur, 3), "max_pause_s": max(d["pauses"]) if d["pauses"] else 0.0})
res["pilot"] = {"rows": prows}

(OUT / "s8_pauses.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({"zack": {k: res["zack_2026"][k] for k in ["n_files", "delta25_rate_p25_per_s", "delta25_max_pause_s", "pass_ge_025_rate_band_0p19_0p31", "whisper_wordgap_rate_p25_per_s"]},
                  "old_chosen": {k: res["old_chosen"][k] for k in ["total_rate_ge_025_per_s", "total_pauses_ge_025", "total_s", "total_pauses_ge_018"]}}, indent=1))
print("old chosen rows:")
for o in orows:
    print(" ", o)
print("zack rows (energy vs whisper):")
for r in zrows:
    print(f"  {r['id']} energy {r['energy_pause_rate_per_s']} max {r['energy_pause_max_s']} pauses {r['energy_pauses']} | whisper {r['whisper_wordgap_rate_per_s']} max {r['whisper_wordgap_max_s']}")
print("sensitivity:", json.dumps(sens, indent=1))
