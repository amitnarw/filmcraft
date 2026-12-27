#!/usr/bin/env python3
"""S2: pause anatomy for 2026 Zack clips: where the longest pause sits, what
precedes/follows pauses, comma vs boundary pauses, discourse-turn markers."""
import json, math, re, sys
from pathlib import Path
from collections import Counter
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Round-1 fix (F-C6), round-2 relabel (R2-A10): report seven COMMON pause-following
# turn/boundary tokens separately (includes and/next, only 'you'; NOT the 01 core-turn set)
# (but 16, so 11, you 9, then 9, and 8, now 6, next 4 = 63/110 = 57.3%) and a
# broader connective set (adds if/when/because/hours etc. -> 69/110 = 62.7%).
TURN_COMMON7 = set("but so you then and now next".split())
TURN_BROAD = set("""but so then now yet instead meanwhile finally eventually next still even after later until when if
and or because one day at first from then hours days weeks years suddenly soon once you""".split())
TURN = TURN_BROAD  # used for examples/debug only
EXCLUDE = {"fRB508Qj3eQ"}


def pct(xs, q):
    return float(np.percentile(xs, q)) if xs else None


rows = []
clips = []
for p in sorted((ROOT / "data" / "zack").glob("*.json")):
    vid = p.stem
    if vid in EXCLUDE:
        continue
    d = json.loads(p.read_text(encoding="utf-8"))
    if not (d.get("upload_date") or "").startswith("2026"):
        continue
    a = d["audio"]
    wt = a["word_timings"]
    span = a["speech_span_s"] or 1
    gaps = []
    for i in range(len(wt) - 1):
        g = wt[i + 1]["start"] - wt[i]["end"]
        if g >= 0.12:
            gaps.append({"i": i, "dur": g, "after": wt[i]["word"], "before": wt[i + 1]["word"],
                         "pos_frac": round(wt[i]["end"] / span, 3),
                         "boundary": bool(re.search(r"[.!?][\"')\]]?$", wt[i]["word"])),
                         "comma": bool(re.search(r"[,:;][\"')\]]?$", wt[i]["word"])),
                         "before_cap": wt[i + 1]["word"][:1].isupper() if wt[i + 1]["word"] else False})
    for g in gaps:
        g["id"] = vid
        rows.append(g)
    lp = max(gaps, key=lambda g: g["dur"]) if gaps else None
    clips.append({"id": vid, "title": d["title"], "n_ge_025": sum(1 for g in gaps if g["dur"] >= 0.25),
                  "n_ge_050": sum(1 for g in gaps if g["dur"] >= 0.5), "n_ge_080": sum(1 for g in gaps if g["dur"] >= 0.8),
                  "max": lp, "n_sentences": d["language"]["n_sentences"],
                  "span": span, "dur": d["video"]["duration_s"],
                  "head_tail_silence_s": round(d["video"]["duration_s"] - span, 2)})

r25 = [g for g in rows if g["dur"] >= 0.25]
print("2026 clips:", len(clips), "gaps>=0.12:", len(rows), "gaps>=0.25:", len(r25))

# longest pause per clip position
lps = [c["max"] for c in clips if c["max"]]
print("\n=== longest pause per 2026 clip (n=%d) ===" % len(lps))
print("dur s: p10 %.2f median %.2f p90 %.2f max %.2f" % (pct([g["dur"] for g in lps], 10), np.median([g["dur"] for g in lps]), pct([g["dur"] for g in lps], 90), max(g["dur"] for g in lps)))
print("boundary share: %.1f%% | comma-mid share: %.1f%% | other-mid: %.1f%%" % (
    100 * np.mean([g["boundary"] for g in lps]),
    100 * np.mean([(not g["boundary"]) and g["comma"] for g in lps]),
    100 * np.mean([(not g["boundary"]) and (not g["comma"]) for g in lps])))
print("position frac in speech span: p10 %.2f median %.2f p90 %.2f" % (pct([g["pos_frac"] for g in lps], 10), np.median([g["pos_frac"] for g in lps]), pct([g["pos_frac"] for g in lps], 90)))
print("longest pause details:")
for c in sorted(clips, key=lambda c: -(c["max"]["dur"] if c["max"] else 0)):
    g = c["max"]
    if not g:
        continue
    print(f"  {c['id']:12s} {g['dur']:.2f}s pos {g['pos_frac']:.2f} {'BND' if g['boundary'] else 'mid'} after='{g['after']}' before='{g['before']}'")

# mid-sentence pauses: comma-bounded vs not
mid25 = [g for g in r25 if not g["boundary"]]
bnd25 = [g for g in r25 if g["boundary"]]
print("\n=== pauses >=0.25 (n=%d): boundary %d (%.1f%%), mid %d (%.1f%%) ===" % (len(r25), len(bnd25), 100 * len(bnd25) / len(r25), len(mid25), 100 * len(mid25) / len(r25)))
print("mid pauses comma/semicolon-colon-bounded: %.1f%% (%d/%d), unpunctuated: %.1f%%" % (
    100 * np.mean([g["comma"] for g in mid25]), sum(g["comma"] for g in mid25), len(mid25), 100 * np.mean([not g["comma"] for g in mid25])))
for label, arr in [("boundary", bnd25), ("mid-comma", [g for g in mid25 if g["comma"]]), ("mid-other", [g for g in mid25 if not g["comma"]])]:
    ds = [g["dur"] for g in arr]
    if not ds:
        print(f"  {label:10s} n=0")
        continue
    print(f"  {label:10s} n={len(ds):3d} p10 {pct(ds,10):.2f} median {np.median(ds):.2f} mean {np.mean(ds):.2f} p90 {pct(ds,90):.2f} max {max(ds):.2f}")

# what follows a boundary pause: turn words
def is_turn(w, turnset=None):
    c = re.sub(r"[^A-Za-z' ]", "", w).lower().strip()
    return c.split()[0] in (turnset or TURN_BROAD) if c else False
bnd_turn = [g for g in bnd25 if is_turn(g["before"], TURN_COMMON7)]
bnd_turn_broad = [g for g in bnd25 if is_turn(g["before"], TURN_BROAD)]
bnd_other = [g for g in bnd25 if not is_turn(g["before"], TURN_COMMON7)]
print("\nboundary pauses followed by common turn/boundary token (but/so/you/then/and/now/next; includes and/next, not 01 core set): %d/%d (%.1f%%); broad connective set: %d/%d (%.1f%%); mean dur %.2f vs %.2f s" % (
    len(bnd_turn), len(bnd25), 100 * len(bnd_turn) / len(bnd25),
    len(bnd_turn_broad), len(bnd25), 100 * len(bnd_turn_broad) / len(bnd25),
    np.mean([g["dur"] for g in bnd_turn]), np.mean([g["dur"] for g in bnd_other])))
print("top words after boundary pauses >=0.25:", Counter(g["before"].strip(",.").lower() for g in bnd25).most_common(25))
print("top words before boundary pauses >=0.25:", Counter(g["after"].strip(",.").lower() for g in bnd25).most_common(25))
print("top words after mid pauses >=0.25:", Counter(g["before"].strip(",.").lower() for g in mid25).most_common(20))
print("top words before mid pauses >=0.25:", Counter(g["after"].strip(",.").lower() for g in mid25).most_common(20))

# head/tail silence
ht = [c["head_tail_silence_s"] for c in clips]
print("\nhead+tail silence (clip dur - speech span) s: p10 %.2f median %.2f p90 %.2f" % (pct(ht, 10), np.median(ht), pct(ht, 90)))
print("clips with any pause >=0.8s: %d/%d" % (sum(1 for c in clips if c["n_ge_080"] > 0), len(clips)))

# long boundary pauses count per clip vs sentences
print("\nper-clip boundary pauses >=0.25 / (n_sentences-1):")
for c in sorted(clips, key=lambda c: -c["n_ge_025"])[:8]:
    print(" ", c["id"], "gaps>=.25:", c["n_ge_025"], ">=.5:", c["n_ge_050"], "max", c["max"]["dur"] if c["max"] else None, "n_sent", c["n_sentences"])

# examples: boundary pause followed by turn
print("\nexamples (boundary >=0.40 followed by turn):")
for g in sorted([x for x in bnd25 if x["dur"] >= 0.4], key=lambda x: -x["dur"])[:15]:
    print(f"  {g['id']} {g['dur']:.2f}s  ...{g['after']} || {g['before']}...")

out = {"gaps_2026": rows, "clips_2026": clips,
       "longest": {"n": len(lps), "dur_p10": pct([g["dur"] for g in lps], 10), "dur_median": float(np.median([g["dur"] for g in lps])),
                   "dur_p90": pct([g["dur"] for g in lps], 90), "boundary_share": float(np.mean([g["boundary"] for g in lps])),
                   "pos_p10": pct([g["pos_frac"] for g in lps], 10), "pos_median": float(np.median([g["pos_frac"] for g in lps])),
                   "pos_p90": pct([g["pos_frac"] for g in lps], 90)},
       "turn_common7_share_of_boundary_ge_025": float(np.mean([is_turn(g["before"], TURN_COMMON7) for g in bnd25])),
       "turn_share_of_boundary_ge_025_broad": float(np.mean([is_turn(g["before"], TURN_BROAD) for g in bnd25])),
       "turn_common7_counts": {k: v for k, v in Counter(re.sub(r"[^A-Za-z' ]", "", g["before"]).lower().strip().split()[0] for g in bnd_turn if re.sub(r"[^A-Za-z' ]", "", g["before"]).lower().strip()).most_common(7)},
       "turn_common7_n": int(len(bnd_turn)), "turn_broad_n": int(len(bnd_turn_broad)), "boundary_ge_025_n": int(len(bnd25))}
(OUT / "s2_pauses_turns.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
