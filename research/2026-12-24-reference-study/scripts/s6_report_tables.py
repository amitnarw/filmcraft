#!/usr/bin/env python3
"""S6: print markdown tables (sample + per-clip audio) from s6_summary.json."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
S = json.loads((ROOT / "data" / "analysis" / "s6_summary.json").read_text(encoding="utf-8"))
rows = S["per_clip"]


def f(x, n=1):
    if x is None:
        return "—"
    if isinstance(x, bool):
        return str(x)
    return f"{x:.{n}f}"


print("=== SAMPLE TABLE ===")
print("| Era | ID | Title | Upload | Views | Dur s | Words | wps | f0 Hz* | Sent. | Core turns | 1st turn s |")
print("|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
for r in rows:
    d = r["upload_date"]
    print(f"| {r['era']} | `{r['id']}` | {r['title']} | {d[:4]}-{d[4:6]}-{d[6:8]} | {r['views']/1e6:.2f} M | {r['dur_s']:.1f} | {r['words']} | {r['wps']:.2f} | {r['f0_hz']:.1f} | {r['n_sent']} | {r['core_turns']} | {r['first_turn_s'] if r['first_turn_s'] is not None else '—'} |")

print()
print("=== PER CLIP AUDIO TABLE ===")
print("| ID | Era | Speech RMS dB | Bed floor dB [p10,p90] | Below speech dB | Gap-floor >−45 | Whole-gap RMS dB | Gap med / max s | LF candidates (rate/min) | LF at sent/turn % | Onset full/min | Tempo [pulse r] | H/P full / gap dB | LUFS / LRA | Tail s | Tail >0.25s vs speech | Last 150 ms dB |")
print("|---|---|---:|---|---:|---:|---:|---|---|---|---:|---|---|---:|---:|---:|---:|")
for r in rows:
    cf = "—"
    if r["lf_events"] and r["lf_sent_frac"] is not None:
        cf = f"{r['lf_events']} ({r['lf_rate_per_min']:.2f})"
    align = "—"
    if r["lf_events"]:
        align = f"{r['lf_sent_frac']*100:.0f} / {r['lf_turn_frac']*100:.0f}"
    tailrel = "—" if r["tail_after_025_max_minus_speech_db"] is None else f"{r['tail_after_025_max_minus_speech_db']:+.1f}"
    print(f"| `{r['id']}` | {r['era']} | {r['speech_rms_db']:.1f} | {r['bed_floor_db']:.1f} [{r['bed_p10_db']:.1f}, {r['bed_p90_db']:.1f}] | {r['bed_below_speech_db']:.1f} | {r['bed_frac_above_m45']:.2f} | {r['whole_gap_rms_db']:.1f} | {r['gap_med_s']:.2f} / {r['gap_max_s']:.2f} | {cf} | {align} | {r['onset_full_rate']:.0f} | {r['tempo_bpm']:.0f} [{r['pulse_ac']:.2f}] | {r['hp_full_db']:.1f} / {r['hp_gap_db']:.1f} | {r['lufs']:.1f} / {r['lra']:.1f} | {r['tail_s']:.2f} | {tailrel} | {r['last_150ms_db']:.0f} |")
