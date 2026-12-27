#!/usr/bin/env python3
"""S2 post-pilot follow-up: evaluate the 08-aligned Tier 1/Tier 2/Tier 3 gates on
the old 33 VoxCPM2 takes and the old chosen 11-line set (using s2_11/s2_12/s2_13
measurements; no new audio analysis). Writes s2_postpilot_gates.json."""
import json, math, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
g = json.loads((OUT / "s2_gate_redesign.json").read_text(encoding="utf-8"))
takes = g["takes"]
old_film = g["film_old_chosen"]

for t in takes:
    t["H1_08"] = t["f0_median_hz"] is not None and t["voiced_pct_trimmed"] >= 15.0
    t["H2_08"] = t["f0_median_hz"] is not None and 110.0 <= t["f0_median_hz"] <= 205.0
    t["H3_08"] = 2.4 <= t["wps"] <= 3.8
    t["H4_08"] = t["pause_max_s"] <= 0.90 and t["n_unp_ge_040"] == 0
    t["H5_08"] = t["asr_nonnum_sim"] >= 0.95  # proxy for ASR content >=95% after number normalisation
    t["H_all_08"] = all(t[k] for k in ["H1_08", "H2_08", "H3_08", "H4_08", "H5_08"])
    # Tier 2 target bands (matched sentence / clip)
    t["T2_f0"] = t["f0_median_hz"] is not None and 121.58 <= t["f0_median_hz"] <= 200.16
    t["T2_range"] = t["f0_range_st"] is not None and 7.83 <= t["f0_range_st"] <= 16.11
    t["T2_std"] = t["f0_std_st"] is not None and 3.80 <= t["f0_std_st"] <= 6.28
    t["T2_wps"] = 2.67 <= t["wps"] <= 3.10
    t["T2_dyn"] = 12.59 <= t["rms_dynamic_db"] <= 16.47
    t["T2_voiced30"] = t["voiced_pct_trimmed"] >= 30.0

chosen = [t for t in takes if t["chosen"]]
n = len(takes)
counts = {k: sum(1 for t in takes if t[k]) for k in ["H1_08", "H2_08", "H3_08", "H4_08", "H5_08", "H_all_08"]}
chosen_counts = {k: sum(1 for t in chosen if t[k]) for k in ["H1_08", "H2_08", "H3_08", "H4_08", "H5_08", "H_all_08"]}
chosen_t2 = {k: sum(1 for t in chosen if t[k]) for k in ["T2_f0", "T2_range", "T2_std", "T2_wps", "T2_dyn", "T2_voiced30"]}
f0s = [t["f0_median_hz"] for t in chosen if t["f0_median_hz"] is not None]
ranges = [t["f0_range_st"] for t in chosen if t["f0_range_st"] is not None]
stds = [t["f0_std_st"] for t in chosen if t["f0_std_st"] is not None]
wps = [t["wps"] for t in chosen]
dyns = [t["rms_dynamic_db"] for t in chosen]
# film gates under 08 Tier 3
film = {
    "median_f0": round(float(np.median(f0s)), 2), "f0_median_in_band": 125.91 <= float(np.median(f0s)) <= 175.35,
    "pct_lines_in_121_6_200_2": round(100 * sum(1 for t in chosen if t["T2_f0"]) / len(chosen), 1),
    "median_range": round(float(np.median(ranges)), 2), "median_std": round(float(np.median(stds)), 2),
    "pct_lines_range_in": round(100 * sum(1 for t in chosen if t["T2_range"]) / len(chosen), 1),
    "pct_lines_std_in": round(100 * sum(1 for t in chosen if t["T2_std"]) / len(chosen), 1),
    "median_wps": round(float(np.median(wps)), 2), "total_dur_s": old_film["total_dur_s"],
    "median_dyn": round(float(np.median(dyns)), 2),
    "pct_lines_dyn_in": round(100 * sum(1 for t in chosen if t["T2_dyn"]) / len(chosen), 1),
    "f0_spread_st": old_film["f0_spread_st"],
    "pause_rate_energy_025": old_film["pause_rate_pooled_per_s"], "pause_max_s": old_film["pause_max_s"],
    "spurious_ge_025": old_film["unpunctuated_pauses_ge_025"],
    "density": old_film["density"], "max_interline_gap_s": old_film["interline_gap_max_s"],
}
checks = {
    "T3_identity": film["f0_median_in_band"] and film["pct_lines_in_121_6_200_2"] >= 70,
    "T3_range_std": (10.0 <= film["median_range"] <= 17.0) and (3.8 <= film["median_std"] <= 6.3)
                    and film["pct_lines_range_in"] >= 60 and film["pct_lines_std_in"] >= 60,
    "T3_wps": (2.67 <= film["median_wps"] <= 3.10) and (59.7 <= film["total_dur_s"] <= 69.3),
    "T3_dyn": (12.59 <= film["median_dyn"] <= 16.47) and film["pct_lines_dyn_in"] >= 60,
    "T3_spread_le_5_hard": film["f0_spread_st"] <= 5.0,
    "T3_spread_le_3_target": film["f0_spread_st"] <= 3.0,
    "T3_pause_rate_energy_target": 0.19 <= film["pause_rate_energy_025"] <= 0.31,
    "T3_pause_max": film["pause_max_s"] <= 0.90,
    "T3_spurious": film["spurious_ge_025"] <= 1,
    "T3_assembly": film["max_interline_gap_s"] <= 0.80 and film["density"] >= 0.90,
}
print("Tier 1 (08-aligned) counts over 33:", counts)
print("Tier 1 chosen:", chosen_counts)
print("passing all 08 hard:", [(t["file"], t["f0_median_hz"], t["wps"], t["asr_nonnum_sim"]) for t in takes if t["H_all_08"]])
print("chosen H_all_08 pass:", [t["file"] for t in chosen if t["H_all_08"]])
print("Tier 2 chosen in-band counts:", chosen_t2, "of", len(chosen))
print("film:", film)
print("checks:", checks)
print("failed H5 (<.95 nonnum):", [(t["file"], t["asr_nonnum_sim"]) for t in takes if not t["H5_08"]])
out = {"counts": counts, "chosen_counts": chosen_counts, "chosen_tier2_counts": chosen_t2, "film": film, "checks": checks,
       "takes": [{k: t[k] for k in ["file", "line", "take", "chosen", "f0_median_hz", "f0_range_st", "f0_std_st", "rms_dynamic_db", "wps", "voiced_pct_trimmed", "asr_nonnum_sim", "pause_max_s", "n_unp_ge_040", "H1_08", "H2_08", "H3_08", "H4_08", "H5_08", "H_all_08", "T2_f0", "T2_range", "T2_std", "T2_wps", "T2_dyn", "T2_voiced30"]} for t in takes]}
(OUT / "s2_postpilot_gates.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
