"""S7: merge cuts/captions/flow into summary tables + zack aggregates.

Writes data/analysis/s7_summary.json and prints compact tables for the md report.
Usage: python scripts/s7_summarize.py
"""
import json, os
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AN = os.path.join(ROOT, "data", "analysis")


def q(vals, p):
    vals = [v for v in vals if v is not None and not (isinstance(v, float) and np.isnan(v))]
    return round(float(np.percentile(vals, p)), 3) if vals else None


def stats(vals):
    vals = [v for v in vals if v is not None]
    if not vals:
        return {}
    a = np.array(vals, dtype=float)
    return {"n": int(len(a)), "median": round(float(np.median(a)), 3),
            "p10": round(float(np.percentile(a, 10)), 3),
            "p90": round(float(np.percentile(a, 90)), 3),
            "mean": round(float(a.mean()), 3),
            "min": round(float(a.min()), 3), "max": round(float(a.max()), 3)}


def main():
    manifest = json.load(open(os.path.join(AN, "s7_manifest.json"), encoding="utf-8"))
    cuts = json.load(open(os.path.join(AN, "s7_cuts.json"), encoding="utf-8"))
    caps = json.load(open(os.path.join(AN, "s7_captions.json"), encoding="utf-8"))
    flow = json.load(open(os.path.join(AN, "s7_flow.json"), encoding="utf-8"))
    ids = [c["id"] for c in manifest["clips"]]
    rows = {}
    pooled_intervals = []
    pooled_chunk_dur = []
    pooled_words = []
    pooled_gaps = []
    pooled_wc = []
    for cid in ids + ["film003"]:
        c = cuts[cid]; cap = caps[cid]; fl = flow[cid]
        meta = next((x for x in manifest["clips"] if x["id"] == cid), None)
        intervals = c["inter_setup_intervals_s"]
        if cid != "film003":
            pooled_intervals += intervals
            pooled_chunk_dur += [ch["dur"] for ch in cap["chunks"]]
            pooled_gaps += [ch["gap_before"] for ch in cap["chunks"][1:] if ch["gap_before"] is not None]
            pooled_wc += [ch["n_words"] for ch in cap["chunks"] if ch["n_words"] is not None]
        rows[cid] = {
            "id": cid, "kind": c["kind"],
            "upload_date": meta["upload_date"] if meta else None,
            "view_count": meta["view_count"] if meta else None,
            "title": meta["title"] if meta else "Film 003 (ours)",
            "duration_s": c["duration_s"], "orig_dims": [c["orig_width"], c["orig_height"]],
            "fps": c["fps"],
            # cuts / transitions
            "n_setup_changes": c["n_setup_changes"],
            "setup_change_rate_per_min": c["setup_change_rate_per_min"],
            "n_hard_cuts": c["n_hard_cuts"],
            "hard_cut_rate_per_min": c["hard_cut_rate_per_min"],
            "n_fast_reframes": c["n_fast_reframes"],
            "n_long_reframes": c["n_long_reframes"],
            "n_dissolve_or_fade": c["n_dissolve_or_fade"],
            "hard_cut_share": c["hard_cut_share"],
            "continuous_reframe_share": c["continuous_reframe_share"],
            "inter_setup_median_s": round(float(np.median(intervals)), 3) if intervals else None,
            "inter_setup_p10_s": q(intervals, 10), "inter_setup_p90_s": q(intervals, 90),
            "frac_intervals_lt_1s": round(float(np.mean(np.array(intervals) < 1.0)), 3) if intervals else None,
            "frac_intervals_lt_2s": round(float(np.mean(np.array(intervals) < 2.0)), 3) if intervals else None,
            "frac_intervals_gt_3s": round(float(np.mean(np.array(intervals) > 3.0)), 3) if intervals else None,
            "frac_intervals_gt_5s": round(float(np.mean(np.array(intervals) > 5.0)), 3) if intervals else None,
            "hold_change_rate_per_min": c["hold_change_rate_per_min"],
            "episode_setup_rate_per_min": c["episode_setup_rate_per_min"],
            "tile_1s_jump_rate_per_min": c["tile_1s_jump_rate_per_min"],
            "tile_1s_jump_mean_hist": c["tile_1s_jump_mean_hist"],
            "json_cut_n": c["json_cut_n"],
            "json_cut_match_setup_frac": c["json_cut_match_setup_frac"],
            "json_cut_match_hard_frac": c["json_cut_match_hard_frac"],
            # captions
            "caption_present_fraction": cap["caption_present_fraction"],
            "caption_present_0_2s_fraction": cap["caption_present_0_2s_fraction"],
            "first_caption_onset_s": cap["first_caption_onset_s"],
            "last_caption_end_s": cap["last_caption_end_s"],
            "caption_clears_before_end_s": cap["caption_clears_before_end_s"],
            "n_chunks": cap["n_chunks"], "chunks_per_min": cap["chunks_per_min"],
            "chunk_dur_median_s": cap["chunk_dur_median_s"],
            "chunk_dur_p10_s": cap["chunk_dur_p10_s"], "chunk_dur_p90_s": cap["chunk_dur_p90_s"],
            "gap_median_s": cap["gap_median_s"], "gap_p90_s": cap["gap_p90_s"],
            "gap_max_s": cap["gap_max_s"],
            "frac_chunk_boundaries_direct_swap": cap["frac_chunk_boundaries_direct_swap"],
            "word_chunk_median": cap["word_chunk_median"],
            "word_chunk_mean": cap["word_chunk_mean"],
            "word_chunk_p10": cap["word_chunk_p10"], "word_chunk_p90": cap["word_chunk_p90"],
            "words_in_chunks_total": cap["words_in_chunks_total"], "n_words_json": cap["n_words_json"],
            "boundary_align_median_abs_s": cap["boundary_align_median_abs_s"],
            "boundary_align_frac_within_0_10s": cap["boundary_align_frac_within_0_10s"],
            "boundary_align_frac_within_0_15s": cap["boundary_align_frac_within_0_15s"],
            "centre_y_frac_median": cap["centre_y_frac_median"],
            "centre_y_frac_p10_p90": cap["centre_y_frac_p10_p90"],
            "fill_height_frac_median": cap["fill_height_frac_median"],
            "fill_height_frac_p10_p90": cap["fill_height_frac_p10_p90"],
            "height_with_stroke_frac_median": cap["height_with_stroke_frac_median"],
            "height_with_stroke_frac_p10_p90": cap["height_with_stroke_frac_p10_p90"],
            "stroke_px_median_at_854": cap["stroke_px_median_at_854"],
            "width_frac_median": cap["width_frac_median"],
            "width_frac_p10_p90": cap["width_frac_p10_p90"],
            "fill_color": cap["fill_color"], "dark_color": cap["dark_color"],
            # lighting
            "brightness_mean": c["brightness_mean"],
            "brightness_p10_p90": c["brightness_p10_p90_10fps"],
            "brightness_span_p95_p5": c["brightness_span_p95_p5"],
            "brightness_min_max": c["brightness_min_max_10fps"],
            "brightness_cv": c["brightness_cv"],
            "n_white_flash_spikes": c["n_white_flash_spikes"],
            "white_flash_rate_per_min": c["white_flash_rate_per_min"],
            "n_black_spikes": c["n_black_spikes"],
            "n_fades": c["n_fades"],
            "fades": c["fades"],
            "flash_white_spikes": c["flash_white_spikes"],
            "flash_black_spikes": c["flash_black_spikes"],
            # flow
            "raw_mean_px_per_step": fl["raw_mean_px_per_step"],
            "raw_mean_pctH_per_s": fl["raw_mean_pctH_per_s"],
            "raw_median_pctH_per_s": fl["raw_median_pctH_per_s"],
            "global_mean_px_per_step": fl["global_mean_px_per_step"],
            "local_mean_px_per_step": fl["local_mean_px_per_step"],
            "global_mean_pctH_per_s": fl["global_mean_pctH_per_s"],
            "local_mean_pctH_per_s": fl["local_mean_pctH_per_s"],
            "camera_energy_share": fl["camera_energy_share"],
            "camera_share_medians": fl.get("camera_share_medians"),
            "frac_steps_global_gt_local": fl["frac_steps_global_gt_local"],
            "frac_steps_global_gt_local_excl": fl.get("frac_steps_global_gt_local_excl"),
            "frac_steps_transition": fl["frac_steps_transition"],
            "cut_spike_share_energy": fl["cut_spike_share_energy"],
            "raw_excl_transitions_pctH_per_s": fl["raw_excl_transitions_pctH_per_s"],
            "raw_trimmed10_pctH_per_s": fl["raw_trimmed10_pctH_per_s"],
            "raw_excl_transitions_trimmed10_pctH_per_s": fl["raw_excl_transitions_trimmed10_pctH_per_s"],
            "camera_energy_share_excl_transitions": fl.get("camera_energy_share_excl_transitions"),
            "camera_share_medians_excl": fl.get("camera_share_medians_excl"),
            "global_excl_transitions_pctH_per_s": fl.get("global_excl_transitions_pctH_per_s"),
            "local_excl_transitions_pctH_per_s": fl.get("local_excl_transitions_pctH_per_s"),
            "mean_inlier_frac_overall": fl.get("mean_inlier_frac_overall"),
            "mean_inlier_frac_excl_transitions": fl.get("mean_inlier_frac_excl_transitions"),
            "zoom_pct_per_s": fl.get("zoom_pct_per_s"),
            "translation_pctH_per_s": fl.get("translation_pctH_per_s"),
            "rotation_deg_per_s": fl.get("rotation_deg_per_s"),
        }

    z = [rows[i] for i in ids]
    keys_num = [
        "setup_change_rate_per_min", "hard_cut_rate_per_min", "hard_cut_share",
        "continuous_reframe_share", "inter_setup_median_s", "inter_setup_p10_s", "inter_setup_p90_s",
        "frac_intervals_lt_1s", "frac_intervals_lt_2s", "frac_intervals_gt_3s", "frac_intervals_gt_5s",
        "hold_change_rate_per_min", "episode_setup_rate_per_min", "tile_1s_jump_rate_per_min",
        "tile_1s_jump_mean_hist", "json_cut_n", "json_cut_match_setup_frac",
        "caption_present_fraction", "caption_present_0_2s_fraction", "first_caption_onset_s",
        "last_caption_end_s", "caption_clears_before_end_s", "n_chunks", "chunks_per_min",
        "chunk_dur_median_s", "chunk_dur_p10_s", "chunk_dur_p90_s", "gap_median_s", "gap_p90_s",
        "gap_max_s", "frac_chunk_boundaries_direct_swap", "word_chunk_median", "word_chunk_mean",
        "word_chunk_p10", "word_chunk_p90", "boundary_align_median_abs_s",
        "boundary_align_frac_within_0_10s", "boundary_align_frac_within_0_15s",
        "centre_y_frac_median", "fill_height_frac_median", "height_with_stroke_frac_median",
        "stroke_px_median_at_854", "width_frac_median",
        "brightness_mean", "brightness_span_p95_p5", "brightness_cv",
        "n_white_flash_spikes", "white_flash_rate_per_min", "n_black_spikes", "n_fades",
        "raw_mean_px_per_step", "raw_mean_pctH_per_s", "raw_median_pctH_per_s",
        "global_mean_px_per_step", "local_mean_px_per_step",
        "global_mean_pctH_per_s", "local_mean_pctH_per_s",
        "camera_energy_share", "camera_share_medians", "frac_steps_global_gt_local",
        "frac_steps_global_gt_local_excl", "frac_steps_transition",
        "cut_spike_share_energy", "raw_excl_transitions_pctH_per_s", "raw_trimmed10_pctH_per_s",
        "raw_excl_transitions_trimmed10_pctH_per_s", "camera_energy_share_excl_transitions",
        "camera_share_medians_excl", "mean_inlier_frac_overall", "mean_inlier_frac_excl_transitions",
        "zoom_pct_per_s", "translation_pctH_per_s", "rotation_deg_per_s",
    ]
    agg = {}
    for k in keys_num:
        agg[k] = stats([r.get(k) for r in z])
    # film003 summary extra
    agg["film003"] = {k: rows["film003"].get(k) for k in keys_num}
    # totals
    tot_classes = {"hard_cut": 0, "fast_reframe": 0, "long_reframe": 0, "dissolve_or_gradual": 0, "fade": 0}
    for cid in ids:
        for cp in cuts[cid]["change_points"]:
            tot_classes[cp["type"]] = tot_classes.get(cp["type"], 0) + 1
    total_changes = sum(tot_classes.values())
    pooled_stats = {
        "n_change_points_zack": total_changes, "class_counts_zack": tot_classes,
        "hard_cut_share_pooled": round(tot_classes["hard_cut"] / max(total_changes, 1), 3),
        "continuous_share_pooled": round((total_changes - tot_classes["hard_cut"]) / max(total_changes, 1), 3),
        "pooled_inter_setup_intervals_s": stats(pooled_intervals),
        "pooled_chunk_dur_s": stats(pooled_chunk_dur),
        "pooled_chunk_gaps_s": stats(pooled_gaps),
        "pooled_word_chunk": stats(pooled_wc),
        "n_chunks_total_zack": sum(caps[i]["n_chunks"] for i in ids),
        "chars_total_zack": None,
        "caption_boundaries_align_median_pooled": None,
        "total_words_zack": sum((caps[i]["n_words_json"] or 0) for i in ids),
        "total_words_mapped_zack": sum((caps[i]["words_in_chunks_total"] or 0) for i in ids),
    }
    # pooled boundary alignment errors
    errs = []
    for cid in ids:
        for c in caps[cid]["chunks"][1:]:
            pass
    # recompute from stored events? store in manifest word timings vs chunks
    all_err = []
    for cid in ids:
        words = next(c["word_timings"] for c in manifest["clips"] if c["id"] == cid)
        ws = np.array([w["start"] for w in words])
        for ch in caps[cid]["chunks"][1:]:
            all_err.append(abs(ch["start"] - ws[int(np.argmin(np.abs(ws - ch["start"])))]))
    if all_err:
        ae = np.array(all_err)
        pooled_stats["caption_boundaries_n_zack"] = int(len(ae))
        pooled_stats["caption_boundary_abs_err_median_s"] = round(float(np.median(ae)), 3)
        pooled_stats["caption_boundary_abs_err_p90_s"] = round(float(np.percentile(ae, 90)), 3)
        pooled_stats["caption_boundary_frac_within_0_10s"] = round(float(np.mean(ae <= 0.10)), 3)
        pooled_stats["caption_boundary_frac_within_0_15s"] = round(float(np.mean(ae <= 0.15)), 3)

    summary = {"n_zack": len(ids), "ids": ids, "rows": rows, "zack_aggregate": agg,
               "pooled": pooled_stats}
    json.dump(summary, open(os.path.join(AN, "s7_summary.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    # ---- print tables ----
    print("IDS:", ids)
    print("\nPER-CLIP CUTS/CHANGES")
    print("id | dur | changes/min | hard/min | hard% | hold/min | ep/min | tile1s/min | json_n | json~cp")
    for r in z:
        print("%s | %.1f | %.1f | %.1f | %.0f%% | %.1f | %.1f | %.1f | %s | %s" % (
            r["id"], r["duration_s"], r["setup_change_rate_per_min"], r["hard_cut_rate_per_min"],
            100 * r["hard_cut_share"], r["hold_change_rate_per_min"], r["episode_setup_rate_per_min"],
            r["tile_1s_jump_rate_per_min"], r["json_cut_n"],
            r["json_cut_match_setup_frac"]))
    print("\nPER-CLIP CAPTIONS")
    print("id | onset | 0-2s% | chunks | ch_min | dur_med | p10-p90 | gap_med | wc_med | words | cy | h_fill | h_stroke")
    for r in z:
        print("%s | %s | %.2f | %d | %.1f | %.2f | %.2f-%.2f | %.2f | %s | %s/%s | %.3f | %.4f | %.4f" % (
            r["id"], r["first_caption_onset_s"], r["caption_present_0_2s_fraction"], r["n_chunks"],
            r["chunks_per_min"], r["chunk_dur_median_s"], r["chunk_dur_p10_s"], r["chunk_dur_p90_s"],
            r["gap_median_s"], r["word_chunk_median"], r["words_in_chunks_total"], r["n_words_json"],
            r["centre_y_frac_median"], r["fill_height_frac_median"], r["height_with_stroke_frac_median"]))
    print("\nPER-CLIP LIGHTING + FLOW")
    print("id | bri_mean | span95-5 | wflash/min | fades | raw_px | raw%H/s | glob/local px | camshare | cutshare | excl%H/s | trim10%H/s")
    for r in z:
        print("%s | %.1f | %.1f | %.2f | %d | %.2f | %.1f | %.2f/%.2f | %.2f | %.2f | %.2f | %.2f" % (
            r["id"], r["brightness_mean"], r["brightness_span_p95_p5"], r["white_flash_rate_per_min"],
            r["n_fades"], r["raw_mean_px_per_step"], r["raw_mean_pctH_per_s"],
            r["global_mean_px_per_step"], r["local_mean_px_per_step"], r["camera_energy_share"],
            r["cut_spike_share_energy"], r["raw_excl_transitions_pctH_per_s"],
            r["raw_trimmed10_pctH_per_s"]))
    print("\nFILM003:", json.dumps({k: rows["film003"][k] for k in [
        "duration_s", "n_setup_changes", "setup_change_rate_per_min", "n_hard_cuts",
        "hard_cut_share", "inter_setup_median_s", "first_caption_onset_s", "n_chunks",
        "chunk_dur_median_s", "chunk_dur_p10_s", "chunk_dur_p90_s", "gap_median_s",
        "centre_y_frac_median", "fill_height_frac_median", "height_with_stroke_frac_median",
        "brightness_span_p95_p5", "n_fades", "raw_mean_px_per_step", "raw_mean_pctH_per_s",
        "global_mean_px_per_step", "local_mean_px_per_step", "camera_energy_share",
        "cut_spike_share_energy", "raw_excl_transitions_pctH_per_s", "raw_trimmed10_pctH_per_s"]}, indent=1))
    print("\nZACK AGGREGATE")
    for k in keys_num:
        a = agg[k]
        if a:
            print("%-45s med %8s  p10 %8s  p90 %8s  mean %8s  min %8s max %8s" % (
                k, a["median"], a["p10"], a["p90"], a["mean"], a["min"], a["max"]))
    print("\nPOOLED:", json.dumps(pooled_stats, indent=1))
    print("wrote s7_summary.json")


if __name__ == "__main__":
    main()
