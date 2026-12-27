#!/usr/bin/env python3
"""S4 round-2 (audit F-A10): recompute pause metrics with non-speech gaps excluded.

Gaps between consecutive ASR word timings >= 0.12 s are 'word gaps'. Gaps longer than
CAP seconds are treated as non-speech (music / montage / silence between segments), excluded
from pause counts, and subtracted from the speaking-span denominator. Reports all-gap (old)
and capped variants for Ver (30 / modern 20) and Zack (56).
"""
import json, glob, sys
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
S4 = Path(__file__).resolve().parent
ROOT = S4.parent
TOP = set("uxPdPpi5W4o 4Wrc4fHSCpw AeJ9q45PfD0 AF8d72mA41M pir_muTzYM8 094y1Z2wpJg IV3dnLzthDA GcdB5bFwio4 6akmv1bsz1M OxGsU8oIWjY ZMByI4s-D-Y qevIIQHrJZg".split())
NEW = set("JsBZOcqZerk NiCgcUTL9_Q WbM7GP7QoEM A_5xGnBny0k eyZEqSPeMwg uXuQF_PPg5U ONAuUyml0yI KfODG5REyss".split())


def load(p):
    return [json.loads(Path(f).read_text(encoding="utf-8")) for f in sorted(glob.glob(str(ROOT / "data" / p / "*.json")))]


def gaps_of(rec):
    ws = rec["audio"]["word_timings"]
    return [round(b["start"] - a["end"], 3) for a, b in zip(ws, ws[1:]) if (b["start"] - a["end"]) >= 0.12], ws


def clip_metrics(rec, cap):
    g, ws = gaps_of(rec)
    span = rec["audio"]["speech_span_s"] if rec["audio"].get("speech_span_s") else (ws[-1]["end"] - ws[0]["start"] if ws else 0)
    big = [x for x in g if x > cap]
    kept = [x for x in g if x <= cap]
    active = span - sum(big)
    d = {"id": rec["id"], "speech_span_s": span, "active_span_s": round(active, 2), "n_gaps": len(g),
         "n_gt_cap": len(big), "sum_gt_cap_s": round(sum(big), 2), "max_gap_s": round(max(g), 2) if g else 0.0,
         "max_kept_s": round(max(kept), 2) if kept else 0.0,
         "r025": sum(1 for x in kept if x >= 0.25) / active if active > 0 else None,
         "r050": sum(1 for x in kept if x >= 0.50) / active if active > 0 else None,
         "r080": sum(1 for x in kept if x >= 0.80) / active if active > 0 else None,
         "n025": sum(1 for x in kept if x >= 0.25), "n050": sum(1 for x in kept if x >= 0.50), "n080": sum(1 for x in kept if x >= 0.80),
         "big": big}
    return d


def q(a):
    a = [x for x in a if x is not None]
    return [round(float(np.percentile(a, p)), 3) for p in (10, 50, 90)]


out = {"cap_primary": 5.0, "description": "word gaps >=0.12 s; gaps > cap excluded as non-speech and subtracted from the speaking span; rates per active speaking second"}
ver, zack = load("ver"), load("zack")
groups = {
    "zack_all56": zack,
    "ver_all30": ver,
    "ver_top12": [r for r in ver if r["id"] in TOP],
    "ver_new8": [r for r in ver if r["id"] in NEW],
    "ver_modern20": [r for r in ver if r["id"] in TOP or r["id"] in NEW],
    "ver_low10": [r for r in ver if r["id"] not in TOP and r["id"] not in NEW],
}
out["summary"] = {}
for cap in (5.0, 2.0):
    out[f"cap_{cap}"] = {}
    for name, recs in groups.items():
        ms = [clip_metrics(r, cap) for r in recs]
        # old (all-gap) rates for comparison
        old025 = [m["n025"] / m["speech_span_s"] for m in ms]
        old050 = [m["n050"] / m["speech_span_s"] for m in ms]
        old080 = [m["n080"] / m["speech_span_s"] for m in ms]
        s = {
            "n": len(ms),
            "clips_with_gap_gt_cap": sum(1 for m in ms if m["n_gt_cap"] > 0),
            "clips_with_gap_gt_5s": sum(1 for m in ms if m["max_gap_s"] > 5.0),
            "max_gap_all": q([m["max_gap_s"] for m in ms]),
            "max_kept_gap": q([m["max_kept_s"] for m in ms]),
            "pauses_ge_025_per_s_kept": q([m["r025"] for m in ms]),
            "pauses_ge_050_per_s_kept": q([m["r050"] for m in ms]),
            "pauses_ge_080_per_s_kept": q([m["r080"] for m in ms]),
            "pauses_ge_050_per_s_old_allgaps": q(old050),
            "pauses_ge_080_per_s_old_allgaps": q(old080),
            "pauses_ge_050_per_s_old_denom_kept_counts": q([m["n050"] / m["speech_span_s"] for m in ms]),
            "share_clips_with_any_ge_050": round(100 * sum(1 for m in ms if m["n050"] > 0) / len(ms), 1),
            "count_ge_050_total": sum(m["n050"] for m in ms),
        }
        out[f"cap_{cap}"][name] = s

# per-clip detail for ver at cap 5 and cap 2
out["ver_detail_cap5"] = [clip_metrics(r, 5.0) for r in ver]
out["ver_detail_cap5"].sort(key=lambda m: -m["max_gap_s"])
out["zack_max_gaps"] = sorted([clip_metrics(r, 5.0) for r in zack], key=lambda m: -m["max_gap_s"])[:8]

(S4 / "s4_pauses.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

print("== VER clips with any gap > 5 s ==")
for m in out["ver_detail_cap5"]:
    if m["n_gt_cap"]:
        print(f"  {m['id']:12s} max_gap={m['max_gap_s']:6.2f} big={m['big']} sum_big={m['sum_gt_cap_s']:6.2f} span {m['speech_span_s']:.1f} -> active {m['active_span_s']:.1f} | kept max {m['max_kept_s']}")
print("\n== ZACK largest max gaps ==")
for m in out["zack_max_gaps"]:
    print(f"  {m['id']:12s} max_gap={m['max_gap_s']:6.2f} big={m['big']} n_gt_cap={m['n_gt_cap']}")
for cap_key in ("cap_5.0", "cap_2.0"):
    print(f"\n=== {cap_key} ===")
    for name, s in out[cap_key].items():
        print(f"{name:14s} clips>cap {s['clips_with_gap_gt_cap']:2d}/{s['n']:2d} clips>5s {s['clips_with_gap_gt_5s']:2d} | max_all p10/med/p90 {s['max_gap_all']} | max_kept p10/med/p90 {s['max_kept_gap']} | >=.25/s {s['pauses_ge_025_per_s_kept']} | >=.50/s {s['pauses_ge_050_per_s_kept']} | >=.80/s {s['pauses_ge_080_per_s_kept']} | old >=.50/s {s['pauses_ge_050_per_s_old_allgaps']} | old >=.80/s {s['pauses_ge_080_per_s_old_allgaps']} | any>=.5 {s['share_clips_with_any_ge_050']}% total {s['count_ge_050_total']}")
