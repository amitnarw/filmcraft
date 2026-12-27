#!/usr/bin/env python3
"""Write consolidated tables for synthesis agents: transcripts, openings, per-video metrics."""
import json, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent


def load(platform):
    recs = []
    for p in sorted((ROOT / "data" / platform).glob("*.json")):
        try:
            recs.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception:
            pass
    return recs


for platform in ("zack", "ver"):
    recs = load(platform)
    if not recs:
        continue
    out = []
    out.append(f"# {platform} consolidated transcripts and metrics ({len(recs)} videos)\n")
    for r in recs:
        a, v, l = r["audio"], r["video"], r["language"]
        out.append(f"\n## {r['id']} - {r.get('title')}\n")
        out.append(f"- views: {r.get('view_count')} | uploaded: {r.get('upload_date')} | full duration: {r.get('duration_full_s')} s | clip analysed: {v.get('duration_s')} s")
        out.append(f"- words: {l.get('n_words')} | sentences: {l.get('n_sentences')} | avg sentence words: {l.get('avg_sentence_words')} | max sentence words: {l.get('max_sentence_words')} | grade: {l.get('flesch_kincaid_grade')} | reading ease: {l.get('flesch_reading_ease')}")
        out.append(f"- wps: {a.get('words_per_s')} | f0 median: {a.get('f0_median_hz')} Hz | f0 p10-p90: {a.get('f0_p10_hz')}-{a.get('f0_p90_hz')} Hz | range: {a.get('f0_range_p10_p90_st')} st | f0 std: {a.get('f0_std_st')} st | rms dynamic: {a.get('rms_dynamic_db')} dB")
        p = a.get("pauses", {})
        out.append(f"- pauses >=0.12s: {p.get('count_ge_0.12')} | >=0.25s: {p.get('count_ge_0.25')} | >=0.50s: {p.get('count_ge_0.50')} | >=0.80s: {p.get('count_ge_0.80')} | mean: {p.get('mean_s')} s | max: {p.get('max_s')} s")
        out.append(f"- cuts: {v.get('n_cuts')} ({v.get('cuts_per_min')}/min) | median shot: {v.get('median_shot_s')} s | motion mean: {v.get('motion_mean_px')} px | motion p90: {v.get('motion_p90_px')} | strong-motion frames: {v.get('motion_frac_strong')}")
        out.append(f"- picture: brightness {v.get('brightness_mean')} | contrast {v.get('contrast_mean')} | saturation {v.get('saturation_mean')} | colourfulness {v.get('colorfulness_mean')} | warm/cool {v.get('warmcool_mean')} | edge density {v.get('edge_density_mean')} | contact: {r.get('contact_sheet')}")
        out.append(f"- speech span: {a.get('speech_span_s')} s of {a.get('duration_s')} s clip")
        out.append(f"- first sentence: \"{l.get('first_sentence')}\"")
        out.append("- opening 8 words: \"" + str(l.get("opener_first_8_words")) + "\"")
        out.append("- sentence word counts: " + str(l.get("sentence_word_counts")))
        out.append("- counts: " + json.dumps(l.get("counts"), ensure_ascii=False))
        out.append("- full transcript:\n")
        out.append("```text\n" + (l.get("full_text") or "") + "\n```\n")
        out.append("- segments (start-end s | wps | f0 | end-delta st | text):")
        for s in a.get("segments", []):
            out.append(f"  - {s['start']:.2f}-{s['end']:.2f} | {s['wps']} | {s['f0_median_hz']} | {s['f0_end_delta_st']} | {s['text']}")
        out.append("- emphasized words (f0 st vs median, rms dB vs median): " + "; ".join(
            f"{w['word']} ({w['f0_st_vs_med']},{w['rms_db_vs_med']})" for w in a.get("emphasized_words", [])[:8]))
        out.append("- pauses: " + "; ".join(f"after '{g['after']}' {g['dur']}s" + (" [mid]" if g["mid_sentence"] else " [boundary]") for g in p.get("top", [])[:12]))
    path = ROOT / "data" / f"{platform}-transcripts.md"
    path.write_text("\n".join(out), encoding="utf-8")
    print("wrote", path, len(out), "lines")
