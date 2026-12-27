#!/usr/bin/env python3
"""S2: summarise re-downloaded-audio pitch verification + verified sentence contours
(2026, all narrated, 2022) and write s2_verify_summary.json."""
import json, numpy as np, math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
z = json.loads((OUT / "s2_zack_prosody.json").read_text(encoding="utf-8"))
rows = {r["id"]: r for r in z["rows"]}
vp = json.loads((OUT / "s2_zack_pitch_verify.json").read_text(encoding="utf-8"))


def st(a, b):
    return 12 * math.log2(a / b)


def cs(sents, key):
    v = [s[key] for s in sents if s.get(key) is not None]
    if not v:
        return {"n": 0}
    return {"n": len(v), "p10": round(float(np.percentile(v, 10)), 2), "median": round(float(np.median(v)), 2),
            "mean": round(float(np.mean(v)), 2), "p90": round(float(np.percentile(v, 90)), 2),
            "fall_ge1_pct": round(100 * float(np.mean([x <= -1 for x in v])), 1),
            "rise_ge1_pct": round(100 * float(np.mean([x >= 1 for x in v])), 1),
            "fall_any_pct": round(100 * float(np.mean([x < 0 for x in v])), 1)}


diffs, ydiffs, unamb = [], [], []
for r in vp:
    vid = r["id"]
    stored = rows.get(vid, {}).get("f0_median_hz")
    A = (r.get("pyin_65_350") or {}).get("f0_median_hz")
    C = (r.get("yin_65_350_voicedmask") or {}).get("f0_median_hz")
    if A and stored:
        diffs.append(abs(st(A, stored)))
    if A and C:
        ydiffs.append(abs(st(C, A)))
cur = {r["id"] for r in z["rows"] if r["era"] == "2026" and not r["special"]}
sents26 = [s for r in vp if r["id"] in cur for s in r.get("sentences", [])]
f26 = [(r.get("pyin_65_350") or {}).get("f0_median_hz") for r in vp if r["id"] in cur]
f26 = [x for x in f26 if x]
fl = [s["final_word_lengthening"] for s in sents26 if s.get("final_word_lengthening") is not None]
sw = [s["sentence_wps"] for s in sents26 if s.get("sentence_wps")]
# by era contours (verified) for context
by_era = {}
for era in ["2022", "2023", "2024", "2025", "2026"]:
    ids = {r["id"] for r in z["rows"] if r["era"] == era and not r["special"]}
    ss = [s for r in vp if r["id"] in ids for s in r.get("sentences", [])]
    by_era[era] = {"lastword": cs(ss, "end_delta_lastword_st"), "d25": cs(ss, "end_delta_25_st")}

# octave check from s2_zack_octave_check.json if present
octp = OUT / "s2_zack_octave_check.json"
octv = json.loads(octp.read_text(encoding="utf-8")) if octp.exists() else {}

out = {
    "n_verified_clips": len(vp),
    "stored_vs_repyin_abs_st": {"median": float(np.median(diffs)), "p90": float(np.percentile(diffs, 90)), "max": float(max(diffs)), "n": len(diffs)},
    "pyin350_vs_yin350_abs_st": {"median": float(np.median(ydiffs)), "p90": float(np.percentile(ydiffs, 90)), "max": float(max(ydiffs)), "n": len(ydiffs)},
    "verified_f0_2026": {"p10": float(np.percentile(f26, 10)), "median": float(np.median(f26)), "p90": float(np.percentile(f26, 90)), "n": len(f26)},
    "verified_2026": {
        "lastword": cs(sents26, "end_delta_lastword_st"),
        "d25": cs(sents26, "end_delta_25_st"),
        "by_type_lastword": {t: cs([s for s in sents26 if s["type"] == t], "end_delta_lastword_st") for t in ["statement", "number", "question"]},
        "by_type_d25": {t: cs([s for s in sents26 if s["type"] == t], "end_delta_25_st") for t in ["statement", "number", "question"]},
        "final_word_lengthening": {"n": len(fl), "p10": round(float(np.percentile(fl, 10)), 2), "median": round(float(np.median(fl)), 2), "p90": round(float(np.percentile(fl, 90)), 2)},
        "sentence_wps": {"n": len(sw), "p10": round(float(np.percentile(sw, 10)), 2), "median": round(float(np.median(sw)), 2), "p90": round(float(np.percentile(sw, 90)), 2)},
        "type_counts": dict(Counter(s["type"] for s in sents26)),
    },
    "by_era_verified": by_era,
    "acf_octave_check": octv,
}
(OUT / "s2_verify_summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: out[k] for k in ["n_verified_clips", "stored_vs_repyin_abs_st", "pyin350_vs_yin350_abs_st", "verified_f0_2026", "verified_2026"]}, indent=1, ensure_ascii=False))
print("\nby era verified:")
for era, v in by_era.items():
    print(era, "lastword med", v["lastword"].get("median"), "fall>=1", v["lastword"].get("fall_ge1_pct"), "rise>=1", v["lastword"].get("rise_ge1_pct"), "d25 med", v["d25"].get("median"), "fall>=1", v["d25"].get("fall_ge1_pct"), "n", v["lastword"].get("n"))
