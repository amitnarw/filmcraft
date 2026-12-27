#!/usr/bin/env python3
"""S6: aggregate per-clip features into 2026 (n=12), 2022 (n=4) and all (n=16)
summaries (median / p10 / p90), plus compact per-clip rows. Writes
data/analysis/s6_summary.json and prints markdown tables."""
import json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data" / "analysis" / "s6_features.json").read_text(encoding="utf-8"))
OUT = ROOT / "data" / "analysis" / "s6_summary.json"
RECENT = ["rQ64SjmogKg", "E3eEJiceNrY", "HPz6XuudIVo", "Wan3zZ2efH0", "aMG9oMNiRXg",
          "f4maj812xzQ", "mCQOfy300tw", "zHEC3ojOCA0", "8H_kI3jisUc", "ku7gilLtrM8",
          "l6wc3_g3phc", "GwgYkoaKcGI"]
OLD = ["28tsWUtJP7U", "qKP5dQVvCfA", "77gFoiRxHto", "MMaQpXnMaDk"]


def get(r, path, default=None):
    cur = r
    for k in path.split("."):
        if cur is None:
            return default
        if isinstance(cur, dict):
            cur = cur.get(k, default)
        else:
            return default
    return default if cur is None else cur


def pct(v, q):
    v = np.array([x for x in v if x is not None and not (isinstance(x, float) and np.isnan(x))], float)
    if len(v) == 0:
        return None
    return float(np.percentile(v, q))


def summarize(ids, metrics):
    out = {}
    for name, path in metrics.items():
        v2026 = [get(D[i], path) for i in RECENT]
        v2022 = [get(D[i], path) for i in OLD]
        vall = [get(D[i], path) for i in ids]
        vals = [x for x in vall if x is not None]
        out[name] = {
            "path": path,
            "n_valid": len(vals),
            "all_median": round(pct(vals, 50), 3) if vals else None,
            "all_p10": round(pct(vals, 10), 3) if vals else None,
            "all_p90": round(pct(vals, 90), 3) if vals else None,
            "r2026_median": round(pct(v2026, 50), 3) if any(x is not None for x in v2026) else None,
            "r2026_p10": round(pct(v2026, 10), 3) if any(x is not None for x in v2026) else None,
            "r2026_p90": round(pct(v2026, 90), 3) if any(x is not None for x in v2026) else None,
            "r2022_median": round(pct(v2022, 50), 3) if any(x is not None for x in v2022) else None,
            "r2022_p10": round(pct(v2022, 10), 3) if any(x is not None for x in v2022) else None,
            "r2022_p90": round(pct(v2022, 90), 3) if any(x is not None for x in v2022) else None,
        }
    return out


METRICS = {
    "duration_s": "audio_duration_s",
    "n_words": "n_words",
    "wps": "wps_asr",
    "f0_stored_hz": "f0_median_hz_stored",
    "n_sentences": "n_sentences",
    "n_core_turns": "n_sentence_initial_core_turns",
    "first_turn_s": "first_turn_time_s",
    "final_sent_start_frac": "final_sentence_start_frac",
    "speech_rms_db": "speech.rms_median_dbfs",
    "speech_p10_db": "speech.rms_p10_dbfs",
    "speech_p90_db": "speech.rms_p90_dbfs",
    "speech_dynamics_db": "speech.dynamics_p90_p10_db",
    "speech_bass_band_db": "speech.band_median_dbfs.bass",
    "speech_mid_band_db": "speech.band_median_dbfs.mid",
    "speech_hi_band_db": "speech.band_median_dbfs.hi",
    "speech_sub60_db": "speech.sub60_median_dbfs",
    "gap_median_s": "gaps.median_s",
    "gap_max_s": "gaps.max_s",
    "gap_rate_ge_025_per_min": "gaps.rate_ge_025_per_min",
    "gap_frac_ge_025_sent_final": "gaps.frac_ge_025_sent_final",
    "gap_frac_ge_025_next_core_turn": "gaps.frac_ge_025_next_core_turn",
    "bed_n_gaps_strict": "bed.strict.n_gaps_used",
    "bed_floor_strict_db": "bed.strict.gap_floor_median_across_gaps_dbfs",
    "bed_floor_strict_p10_db": "bed.strict.gap_floor_p10_dbfs",
    "bed_floor_strict_p90_db": "bed.strict.gap_floor_p90_dbfs",
    "bed_floor_spread_db": "bed.strict.gap_floor_spread_p90_p10_db",
    "bed_below_speech_db": "bed.strict.floor_below_speech_db",
    "bed_frac_gaps_above_m45": "bed.strict.frac_gaps_floor_above_m45_dbfs",
    "bed_frac_gaps_above_m40": "bed.strict.frac_gaps_floor_above_m40_dbfs",
    "bed_floor_bass_db": "bed.strict.floor_band_median_dbfs.bass",
    "bed_floor_mid_db": "bed.strict.floor_band_median_dbfs.mid",
    "bed_floor_hi_db": "bed.strict.floor_band_median_dbfs.hi",
    "bed_floor_sub60_db": "bed.strict.floor_sub60_median_dbfs",
    "bed_sub60_minus_speech_db": "bed.strict.floor_minus_speech_sub60_db",
    "bed_whole_gap_rms_db": "bed.whole_gap_rms_median_dbfs",
    "bed_whole_gap_below_speech_db": "bed.whole_gap_rms_below_speech_db",
    "gap_center_transients_n": "events.n_center_transients",
    "gap_center_transient_rate": "events.center_transient_rate_per_min",
    "gap_far_center_transients_n": "events.n_far_center_transients",
    "gap_far_center_rate": "events.far_center_transient_rate_per_min",
    "lf_gap_events_n": "events.n_lf_gap_events",
    "lf_gap_event_rate": "events.lf_gap_event_rate_per_min",
    "lf_event_frac_prev_sent_final": "events.lf_event_frac_prev_sent_final",
    "lf_event_frac_next_any_turn": "events.lf_event_frac_next_any_turn",
    "lf_event_frac_sent_or_turn": "events.lf_event_frac_sent_or_turn",
    "lf_event_lag_from_prev_end_s": "events.lf_event_lag_from_prev_word_end_median_s",
    "lf_event_lead_to_next_s": "events.lf_event_lead_to_next_word_median_s",
    "low150_onset_rate_full_per_min": "low_onset.full_low150_onset_rate_per_min",
    "low150_onset_frac_near_sentence": "low_onset.frac_within_025s_sentence_boundary",
    "low150_onset_p95_strength": "low_onset.p95_onset_strength",
    "onset_rate_full_per_min": "onset_music.onset_rate_full_per_min",
    "onset_rate_word_frames_per_min": "onset_music.onset_rate_word_frames_per_min",
    "onset_rate_gap_centers_per_min": "onset_music.onset_rate_gap_centers_per_min",
    "tempo_bpm_full": "onset_music.tempo_bpm_librosa_full",
    "pulse_autocorr_peak": "onset_music.pulse_autocorr_peak",
    "pulse_autocorr_bpm": "onset_music.pulse_autocorr_bpm",
    "hp_ratio_full_db": "onset_music.hp_ratio_full_db",
    "hp_ratio_words_db": "onset_music.hp_ratio_words_db",
    "hp_ratio_gap_centers_db": "onset_music.hp_ratio_gap_centers_db",
    "centroid_full_hz": "centroid.full_median_hz",
    "centroid_speech_hz": "centroid.speech_median_hz",
    "centroid_gap_floor_hz": "centroid.gap_floor_median_hz",
    "lufs_integrated": "loudness.integrated_lufs",
    "lra_lu": "loudness.lra_lu",
    "sample_peak_dbfs": "loudness.sample_peak_dbfs",
    "lead_s": "intro_outro.lead_s",
    "first_300ms_rms_db": "intro_outro.rms_first_300ms_dbfs",
    "first_300ms_minus_speech_db": "intro_outro.rms_first_300ms_minus_speech_db",
    "tail_s": "intro_outro.tail_s",
    "tail_after_025_max_50ms_db": "intro_outro.tail_after_025_max_50ms_dbfs",
    "tail_after_025_minus_speech_db": "intro_outro.tail_after_025_minus_speech_db",
    "last_150ms_rms_db": "intro_outro.last_150ms_rms_dbfs",
    "time_to_quiet_m45_s": "intro_outro.time_to_quiet_m45_after_last_word_s",
    "last_2s_rms_db": "intro_outro.last_2s_rms_dbfs",
    "last_500ms_rms_db": "intro_outro.last_500ms_rms_dbfs",
    "asr_wer_first12s": "verify_asr_wer_first12s",
}


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ids = RECENT + OLD
    summ = summarize(ids, METRICS)
    # derived flags
    derived = {}
    for group_name, gids in [("2026", RECENT), ("2022", OLD), ("all", ids)]:
        tail_ev = []
        quiet_end = []
        for i in gids:
            r = D[i]; io = r["intro_outro"]
            m = io.get("tail_after_025_minus_speech_db")
            tail_ev.append(m is not None and m > -12)
            quiet_end.append(True if io.get("end_quiet_below_m45") else False)
        derived[group_name] = {
            "n": len(gids),
            "n_tail_content_after_025s_above_speech_minus12": int(sum(tail_ev)),
            "tail_content_ids": [i for i, v in zip(gids, tail_ev) if v],
            "n_end_quiet_below_m45": int(sum(quiet_end)),
            "end_not_quiet_ids": [i for i, v in zip(gids, quiet_end) if not v],
        }
    # per-clip compact table
    rows = []
    for i in ids:
        r = D[i]; b = r["bed"]["strict"]; e = r["events"]; o = r["onset_music"]; io = r["intro_outro"]; c = r["centroid"]; l = r.get("loudness", {})
        rows.append({
            "id": i, "era": r["era"], "title": r["title"], "upload_date": r["upload_date"],
            "views": r["view_count"], "dur_s": r["audio_duration_s"], "words": r["n_words"],
            "wps": r["wps_asr"], "f0_hz": r["f0_median_hz_stored"],
            "n_sent": r["n_sentences"], "core_turns": r["n_sentence_initial_core_turns"],
            "first_turn_s": r["first_turn_time_s"],
            "speech_rms_db": r["speech"]["rms_median_dbfs"], "speech_dyn_db": r["speech"]["dynamics_p90_p10_db"],
            "gap_med_s": r["gaps"]["median_s"], "gap_max_s": r["gaps"]["max_s"],
            "gap_ge025_rate": r["gaps"]["rate_ge_025_per_min"],
            "bed_gaps_n": b["n_gaps_used"], "bed_floor_db": b["gap_floor_median_across_gaps_dbfs"],
            "bed_p10_db": b["gap_floor_p10_dbfs"], "bed_p90_db": b["gap_floor_p90_dbfs"],
            "bed_below_speech_db": b["floor_below_speech_db"],
            "bed_frac_above_m45": b["frac_gaps_floor_above_m45_dbfs"],
            "bed_sub60_minus_speech_db": b["floor_minus_speech_sub60_db"],
            "bed_floor_sub60_db": b["floor_sub60_median_dbfs"],
            "whole_gap_rms_db": r["bed"]["whole_gap_rms_median_dbfs"],
            "whole_gap_below_speech_db": r["bed"]["whole_gap_rms_below_speech_db"],
            "center_transients": e["n_center_transients"], "far_center_transients": e["n_far_center_transients"],
            "lf_events": e["n_lf_gap_events"], "lf_rate_per_min": e["lf_gap_event_rate_per_min"],
            "lf_sent_frac": e["lf_event_frac_prev_sent_final"], "lf_turn_frac": e["lf_event_frac_next_any_turn"],
            "lf_lag_s": e["lf_event_lag_from_prev_word_end_median_s"],
            "lf_lead_s": e["lf_event_lead_to_next_word_median_s"],
            "onset_full_rate": o["onset_rate_full_per_min"], "onset_gap_rate": o["onset_rate_gap_centers_per_min"],
            "low_onset_rate": r["low_onset"]["full_low150_onset_rate_per_min"],
            "low_onset_near_sent_frac": r["low_onset"]["frac_within_025s_sentence_boundary"],
            "tempo_bpm": o["tempo_bpm_librosa_full"], "pulse_ac": o["pulse_autocorr_peak"], "pulse_bpm": o["pulse_autocorr_bpm"],
            "hp_full_db": o["hp_ratio_full_db"], "hp_gap_db": o["hp_ratio_gap_centers_db"],
            "cent_speech_hz": c["speech_median_hz"], "cent_gap_floor_hz": c["gap_floor_median_hz"],
            "lufs": l.get("integrated_lufs"), "lra": l.get("lra_lu"), "peak_dbfs": l.get("sample_peak_dbfs"),
            "tail_s": io["tail_s"], "tail_after_025_max_minus_speech_db": io.get("tail_after_025_minus_speech_db"),
            "last_150ms_db": io["last_150ms_rms_dbfs"], "time_to_quiet_s": io.get("time_to_quiet_m45_after_last_word_s"),
            "first_300ms_minus_speech_db": io["rms_first_300ms_minus_speech_db"],
            "asr_wer": r.get("verify_asr_wer_first12s"),
        })
    OUT.write_text(json.dumps({"summary": summ, "derived": derived, "per_clip": rows}, indent=1, ensure_ascii=False), encoding="utf-8")
    # print compact markdown-ready lines
    print("=== SUMMARY (2026 median [p10-p90]; 2022 median [p10-p90]; all median) ===")
    for k, v in summ.items():
        def f(x):
            return "NA" if x is None else (f"{x:.2f}".rstrip("0").rstrip(".") if abs(x) < 1000 else f"{x:.0f}")
        if v["n_valid"] == 0:
            continue
        print(f"{k:40s} n={v['n_valid']:2d} | all {f(v['all_median']):>7s} | 2026 {f(v['r2026_median']):>7s} [{f(v['r2026_p10']):>7s}, {f(v['r2026_p90']):>7s}] | 2022 {f(v['r2022_median']):>7s} [{f(v['r2022_p10']):>7s}, {f(v['r2022_p90']):>7s}]")
    print("=== derived ===")
    print(json.dumps(derived, indent=1))
    print("=== per clip ===")
    keys = ["id", "era", "views", "dur_s", "words", "wps", "n_sent", "core_turns", "first_turn_s", "speech_rms_db", "speech_dyn_db",
            "gap_med_s", "gap_max_s", "bed_gaps_n", "bed_floor_db", "bed_p10_db", "bed_p90_db", "bed_below_speech_db", "bed_frac_above_m45",
            "bed_sub60_minus_speech_db", "whole_gap_rms_db", "center_transients", "far_center_transients", "lf_events", "lf_rate_per_min",
            "lf_sent_frac", "lf_turn_frac", "onset_full_rate", "low_onset_rate", "low_onset_near_sent_frac", "tempo_bpm", "pulse_ac",
            "hp_full_db", "hp_gap_db", "cent_speech_hz", "cent_gap_floor_hz", "lufs", "lra", "peak_dbfs", "tail_s",
            "tail_after_025_max_minus_speech_db", "last_150ms_db", "time_to_quiet_s", "asr_wer"]
    print("| " + " | ".join(keys) + " |")
    print("|" + "---|" * len(keys))
    for row in rows:
        print("| " + " | ".join("" if row.get(k) is None else str(row.get(k)) for k in keys) + " |")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
