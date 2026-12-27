#!/usr/bin/env python3
"""S2 round-1 fix: tiered gate redesign, evaluated on the 33 old VoxCPM2 takes and
the old chosen 11-line set. Writes s2_gate_redesign.json.

Tier 1  HARD per-take screens (any failure rejects the take / whole session):
  H1 measurable/voiced: f0 median defined and voiced fraction (pyin, trimmed) >= 15%
  H2 broad pitch envelope: 118 <= f0 median <= 194 Hz (full min-max of the 24 target 2026 clips)
  H3 intelligibility: ASR non-numeric word similarity >= 0.80 (numbers stripped both sides)
  H4 pauses: unified detector max internal pause <= 0.80 s, and no unpunctuated pause >= 0.40 s
            , and at most one unpunctuated pause >= 0.25 s
Tier 2  FILM-LEVEL gates on the session's chosen lines (not every line):
  F1 identity centre: film median line f0 in 126-175 Hz; >=80% of lines inside 126-175 Hz
  F2 speaker consistency: chosen-line f0 median spread <= 4.0 st (hard; target <= 3.0 st)
  F3 expressiveness: film median line range >= 10.5 st and median std >= 4.2 st; >=70% of
     lines inside the line-matched bands (range 7.8-16.1 st, std 3.8-6.3 st)
  F4 pace: film median wps 2.70-3.05; >=70% lines in 2.67-3.10; total duration 59.7-69.3 s for 185 words
  F5 dynamics: film median RMS dynamic 13.0-16.0 dB; >=70% lines in 12.6-16.5 dB
  F6 pauses: pooled unified internal pause rate >=0.25s in 0.19-0.31/s; max pause <=0.80 s
  F7 assembly: inter-line gaps <=0.8 s except explicitly storyboarded beats; density >=0.90
Tier 3  TARGET / SMALL-N (soft; gate only when n meets minimum; otherwise human-only):
  N1 ending contour: n>=6 measurable sentences; target last-word median <= -2.0 st, fall>=1st >=55%, rise>=1st <=25%
  N2 number emphasis: n>=5 ASR number tokens; target mean f0 >= +2.0 st, mean RMS >= -1.0 dB, dur >=1.15x
  N3 final-word lengthening: n>=6; target median >=1.25x
"""
import json, math, re, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ours = json.loads((ROOT / "data" / "ours" / "voice_ours.json").read_text(encoding="utf-8"))
script = json.loads((PB / "script.json").read_text(encoding="utf-8"))
texts = {l["id"]: l["text"] for l in script["lines"]}
words_per_line = {lid: len(re.findall(r"[A-Za-z0-9']+", t)) for lid, t in texts.items()}
up = json.loads((OUT / "s2_unified_pauses.json").read_text(encoding="utf-8"))
takes_up = {t["file"]: t for t in up["takes"]}
sp = json.loads((OUT / "s2_script_pauses.json").read_text(encoding="utf-8"))
script_cls = {x["file"]: x for x in sp}
voiced = json.loads((OUT / "s2_takes_voiced.json").read_text(encoding="utf-8"))
report = json.loads((PB / "audio" / "tts-report.json").read_text(encoding="utf-8"))

# Build per-take table from voice_ours.json (all 33) + unified pause/ASR + voiced
takes = []
for lid, arr in ours["takes"].items():
    for t in arr:
        f = t["file"]
        u = takes_up[f]
        v = voiced[f]
        dur = t["dur_s"]
        wps = round(words_per_line[lid] / dur, 2)
        pauses25 = u["pauses_ge_025"]
        sc = script_cls[f]
        unp25 = [p for p in sc["pauses"] if p["class_script"] == "unpunctuated"]
        unp40 = [p for p in unp25 if p["dur"] >= 0.40]
        row = {"file": f, "line": lid, "take": u["take"], "seed": u["seed"], "chosen": u["chosen"],
               "dur_s": dur, "words": words_per_line[lid], "wps": wps,
               "f0_median_hz": t["f0_median_hz"], "f0_range_st": t["f0_range_st"], "f0_std_st": t["f0_std_st"],
               "rms_dynamic_db": t["rms_dynamic_db"], "voiced_pct_trimmed": v["voiced_pct_trimmed"],
               "asr_raw_sim": u["asr_raw_sim"], "asr_nonnum_sim": u["asr_nonnum_sim"],
               "n_pauses_ge_025": u["n_ge_025"], "pause_rate_025_per_s": round(u["n_ge_025"] / dur, 3),
               "pause_max_s": u["pause_max_s"], "n_unp_ge_025": len(unp25), "n_unp_ge_040": len(unp40),
               "pauses_ge_025": [(p["start"], p["dur"], p["class_script"], p["script_word"]) for p in sc["pauses"]],
               "script_sentence_pauses": sc["n_sentence"], "script_comma_pauses": sc["n_comma"],
               "script_punct_sites": sc["script_punct_sites"],
               "asr": u["asr"]}
        h1 = row["f0_median_hz"] is not None and row["voiced_pct_trimmed"] >= 15.0
        h2 = row["f0_median_hz"] is not None and 118.0 <= row["f0_median_hz"] <= 194.0
        h3 = row["asr_nonnum_sim"] >= 0.80
        h4 = row["pause_max_s"] <= 0.80 and row["n_unp_ge_040"] == 0 and row["n_unp_ge_025"] <= 1
        row.update({"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H_all": h1 and h2 and h3 and h4})
        takes.append(row)

n = len(takes)
print("=== Tier 1 hard-screen pass counts over 33 old takes ===")
for h in ["H1", "H2", "H3", "H4", "H_all"]:
    print(f" {h}: {sum(1 for t in takes if t[h])}/{n}")
print(" passing all four:", [(t["file"], t["f0_median_hz"]) for t in takes if t["H_all"]])
print(" failing reasons per take:")
for t in sorted(takes, key=lambda x: (x["line"], x["take"])):
    fails = [h for h in ["H1", "H2", "H3", "H4"] if not t[h]]
    print(f"  {t['file']:22s} {'CHOSEN' if t['chosen'] else '      '} f0 {str(t['f0_median_hz']):>6s} rng {str(t['f0_range_st']):>5s} std {str(t['f0_std_st']):>4s} wps {t['wps']:.2f} dyn {t['rms_dynamic_db']:.1f} voiced {t['voiced_pct_trimmed']:.1f}% asrN {t['asr_nonnum_sim']:.3f} pauses>={t['n_pauses_ge_025']} max {t['pause_max_s']:.2f} unp {t['n_unp_ge_025']} | fail {fails}")

# old chosen film-level metrics
chosen = [t for t in takes if t["chosen"]]
byline = {t["line"]: t for t in chosen}
script_sent_realized = sum(t["script_sentence_pauses"] for t in chosen)
script_comma_realized = sum(t["script_comma_pauses"] for t in chosen)
script_sites_total = sum(t["script_punct_sites"] for t in chosen)
# sentence boundaries vs comma/colon sites (derive from per-line script punctuation)
def punct_sites(text):
    raw = text.split()
    ends = [w for w in raw if re.search(r"[.!?][\"')\]]*$", w)]
    commas = [w for w in raw if re.search(r"[,:;][\"')\]]*$", w)]
    return max(0, len(ends) - 1), len(commas)
sent_sites = sum(punct_sites(texts[t["line"]])[0] for t in chosen)
comma_sites = sum(punct_sites(texts[t["line"]])[1] for t in chosen)
f0s = [t["f0_median_hz"] for t in chosen if t["f0_median_hz"] is not None]
in_band = [t for t in chosen if t["f0_median_hz"] is not None and 125.91 <= t["f0_median_hz"] <= 175.35]
ranges = [t["f0_range_st"] for t in chosen if t["f0_range_st"] is not None]
stds = [t["f0_std_st"] for t in chosen if t["f0_std_st"] is not None]
rng_in = [t for t in chosen if t["f0_range_st"] is not None and 7.83 <= t["f0_range_st"] <= 16.11]
std_in = [t for t in chosen if t["f0_std_st"] is not None and 3.80 <= t["f0_std_st"] <= 6.28]
wps_in = [t for t in chosen if 2.67 <= t["wps"] <= 3.10]
dyn_in = [t for t in chosen if 12.59 <= t["rms_dynamic_db"] <= 16.47]
unp_chosen = [p for t in chosen for p in t["pauses_ge_025"] if p[2] == "unpunctuated"]
# all-pause counts at script sites in chosen: 9/9 sentence boundaries, 2/7 commas/colons
sent_realized = sum(1 for t in chosen for p in t["pauses_ge_025"] if p[2] == "sentence")
comma_realized = sum(1 for t in chosen for p in t["pauses_ge_025"] if p[2] == "comma")
chosen_dur = sum(t["dur_s"] for t in chosen)
chosen_words = sum(words_per_line[t["line"]] for t in chosen)
pooled_n25 = sum(t["n_pauses_ge_025"] for t in chosen)
tl = json.loads((OUT / "s2_ours_timeline.json").read_text(encoding="utf-8"))
cont = json.loads((OUT / "s2_ours_contours.json").read_text(encoding="utf-8"))
emph = json.loads((OUT / "s2_ours_emphasis.json").read_text(encoding="utf-8"))


def med(xs):
    return round(float(np.median(xs)), 2) if xs else None


film = {
    "n_lines": len(chosen),
    "n_f0_measurable": len(f0s),
    "f0_median_hz": med(f0s),
    "f0_in_band_n": len(in_band), "f0_in_band_pct": round(100 * len(in_band) / len(chosen), 1),
    "f0_spread_st": round(12 * math.log2(max(f0s) / min(f0s)), 2),
    "f0_range_median_st": med(ranges), "f0_std_median_st": med(stds),
    "range_in_band_n": len(rng_in), "range_in_band_pct": round(100 * len(rng_in) / len(chosen), 1),
    "std_in_band_n": len(std_in), "std_in_band_pct": round(100 * len(std_in) / len(chosen), 1),
    "wps_median": med([t["wps"] for t in chosen]), "wps_in_band_n": len(wps_in), "wps_in_band_pct": round(100 * len(wps_in) / len(chosen), 1),
    "total_dur_s": round(chosen_dur, 2), "total_words": chosen_words,
    "dyn_median_db": med([t["rms_dynamic_db"] for t in chosen]), "dyn_in_band_n": len(dyn_in), "dyn_in_band_pct": round(100 * len(dyn_in) / len(chosen), 1),
    "pause_ge_025_n": pooled_n25, "pause_rate_pooled_per_s": round(pooled_n25 / chosen_dur, 3),
    "pause_max_s": max(t["pause_max_s"] for t in chosen),
    "unpunctuated_pauses_ge_025": len(unp_chosen), "unpunctuated_pauses_list": unp_chosen,
    "density": tl["density"], "interline_gap_min_s": min(tl["gaps_s"]), "interline_gap_max_s": max(tl["gaps_s"]),
    "H1_pass_chosen": sum(1 for t in chosen if t["H1"]), "H_all_pass_chosen": sum(1 for t in chosen if t["H_all"]),
    "script_sentence_sites": sent_sites, "script_comma_colon_sites": comma_sites,
    "pauses_at_sentence_sites": sent_realized, "pauses_at_comma_sites": comma_realized,
    "tier3_endings": cont["summary"]["end_delta_lastword_st"],
    "tier3_endings_d25": cont["summary"]["end_delta_25_st"],
    "tier3_lengthening": cont["summary"]["final_word_lengthening"],
    "tier3_sentence_n": cont["summary"]["n_sentences"],
    "tier3_number_emphasis": None,
}
# number emphasis summary from s2_09
wr = [w for w in emph["words"] if w["emphasis_score"] is not None]
nums = [w for w in wr if w["is_number"]]
film["tier3_number_emphasis"] = {
    "n_tokens": len(nums), "mean_f0_st": round(float(np.mean([w["f0_st_vs_line_med"] for w in nums])), 2),
    "mean_rms_db": round(float(np.mean([w["rms_db_vs_line_med"] for w in nums])), 2),
    "mean_score": round(float(np.mean([w["emphasis_score"] for w in nums])), 2),
    "mean_dur_s": round(float(np.mean([w["dur"] for w in nums])), 2)}

# Tier 2 film-level gate evaluation for old chosen
checks = {
    "F1_identity_centre": (126 <= (film["f0_median_hz"] or 0) <= 175 and film["f0_in_band_pct"] >= 80),
    "F2_consistency_spread_le_4st": film["f0_spread_st"] <= 4.0,
    "F2_target_spread_le_3st": film["f0_spread_st"] <= 3.0,
    "F3_expressiveness": ((film["f0_range_median_st"] or 0) >= 10.5 and (film["f0_std_median_st"] or 0) >= 4.2
                          and film["range_in_band_pct"] >= 70 and film["std_in_band_pct"] >= 70),
    "F4_pace": (2.70 <= film["wps_median"] <= 3.05 and film["wps_in_band_pct"] >= 70 and 59.7 <= film["total_dur_s"] <= 69.3),
    "F5_dynamics": (13.0 <= film["dyn_median_db"] <= 16.0 and film["dyn_in_band_pct"] >= 70),
    "F6_pauses": (0.19 <= film["pause_rate_pooled_per_s"] <= 0.31 and film["pause_max_s"] <= 0.80),
    "F7_assembly": (film["interline_gap_max_s"] <= 0.80 and film["density"] >= 0.90),
}
film["tier2_checks"] = checks

# Alternative: can a film be assembled from old takes that pass Tier 1?
pass_by_line = {}
for lid in [f"L{i}" for i in range(1, 12)]:
    cand = [t for t in takes if t["line"] == lid and t["H_all"]]
    pass_by_line[lid] = [{"file": t["file"], "f0": t["f0_median_hz"], "wps": t["wps"], "range": t["f0_range_st"], "std": t["f0_std_st"], "dyn": t["rms_dynamic_db"]} for t in cand]
lines_with = [lid for lid, c in pass_by_line.items() if c]
lines_without = [lid for lid, c in pass_by_line.items() if not c]

print("\n=== Old chosen film-level (Tier 2 checks) ===")
for k in ["f0_median_hz", "f0_in_band_n", "f0_in_band_pct", "f0_spread_st", "f0_range_median_st", "f0_std_median_st",
          "range_in_band_n", "range_in_band_pct", "std_in_band_n", "std_in_band_pct", "wps_median", "wps_in_band_n", "wps_in_band_pct",
          "total_dur_s", "dyn_median_db", "dyn_in_band_n", "dyn_in_band_pct", "pause_ge_025_n", "pause_rate_pooled_per_s", "pause_max_s",
          "unpunctuated_pauses_ge_025", "script_sentence_sites", "script_comma_colon_sites", "pauses_at_sentence_sites", "pauses_at_comma_sites",
          "H1_pass_chosen", "H_all_pass_chosen", "density"]:
    print(f" {k}: {film[k]}")
print(" unpunctuated pauses:", [(t["line"], p) for t in chosen for p in t["pauses_ge_025"] if p[2] == "unpunctuated"])
print(" tier2 checks:", checks)
print(" tier3 endings:", film["tier3_endings"], "d25:", film["tier3_endings_d25"])
print(" tier3 number emphasis:", film["tier3_number_emphasis"])
print("\n lines with >=1 take passing all Tier-1 hard screens:", lines_with)
print(" lines with NO hard-pass take:", lines_without)
for lid in lines_with:
    print("  ", lid, pass_by_line[lid])

out = {"thresholds": {
    "H1": "f0 defined and voiced_pct_trimmed >= 15%",
    "H2": "118 <= f0_median_hz <= 194 (full min-max of 24 target 2026 clips)",
    "H3": "ASR non-numeric word similarity >= 0.80 (numbers stripped)",
    "H4": "unified max internal pause <= 0.80 s; 0 pauses >=0.40 s at non-punctuated positions in the ORIGINAL script; <=1 non-punctuated pause >=0.25 s (script-aligned via ASR word timings)",
    "F1": "film median f0 in 126-175 Hz; >=80% lines in 126-175 Hz",
    "F2": "chosen-line f0 median spread <=4.0 st hard (target <=3.0 st)",
    "F3": "film median range >=10.5 st, std >=4.2 st; >=70% lines inside matched bands (7.8-16.1 / 3.8-6.3)",
    "F4": "film median wps 2.70-3.05; >=70% lines in 2.67-3.10; total 59.7-69.3 s",
    "F5": "film median RMS dyn 13.0-16.0 dB; >=70% lines in 12.6-16.5 dB",
    "F6": "pooled unified pause rate >=0.25s in 0.19-0.31/s; max pause <=0.80 s",
    "F7": "inter-line gaps <=0.8 s except storyboarded; density >=0.90",
    "small_n": "Tier 3 gates only evaluated when n>=6 sentences (endings/lengthening) or n>=5 number tokens (number emphasis)"},
    "takes": takes, "tier1_counts": {h: sum(1 for t in takes if t[h]) for h in ["H1", "H2", "H3", "H4", "H_all"]},
    "film_old_chosen": film, "pass_by_line_old_pool": pass_by_line, "lines_without_hard_pass": lines_without}
(OUT / "s2_gate_redesign.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
