#!/usr/bin/env python3
"""Merge the manual opening coding (s4/openings_coding.json) with s4_stats.json and summarise."""
import json, sys
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
S4 = Path(__file__).resolve().parent
stats = json.loads((S4 / "s4_stats.json").read_text(encoding="utf-8"))
coding = json.loads((S4 / "openings_coding.json").read_text(encoding="utf-8"))["videos"]
op = {o["id"]: o for o in stats["opening"]}
assert len(coding) == 30 and set(o["id"] for o in coding) == set(op), (len(coding), set(op) - set(o["id"] for o in coding))

rows = []
for c in coding:
    o = op[c["id"]]
    rows.append({**c, "group": o["group"], "views": o["views"], "first_sentence": o["first_sentence"],
                 "asr_first_word_start": o["first_word_start"],
                 "q_marks_first15s": o["q_marks_first15s"], "n_qmarks": o["counts"]["question_marks"]})

def med_views(arr):
    v = [r["views"] for r in arr if r["views"] is not None]
    return float(np.median(v)) if v else None

classes = {}
for r in rows:
    classes.setdefault(r["class"], []).append(r)
for k in sorted(classes, key=lambda k: -len(classes[k])):
    arr = classes[k]
    print(f"{k:22s} n={len(arr):2d} ({100*len(arr)/30:4.1f}%) median_views={med_views(arr)} | ids={','.join(x['id'] for x in arr)}")

print("\nfirst_form:")
for k in ("statement", "question", "imperative"):
    arr = [r for r in rows if r["first_form"] == k]
    print(f"  {k:12s} n={len(arr)} ids={[x['id'] for x in arr]}")
print("face_in_first5s true:", sum(1 for r in rows if r["face_in_first5s"]), "/ 30")
print("text_first5s nonempty:", sum(1 for r in rows if r["text_first5s"]), "/ 30")
print("ASR first sentence ends with ?:", sum(1 for r in rows if r["first_sentence"].strip().endswith("?")), "/ 30")
print("\nclass x group:")
for k in sorted(classes, key=lambda k: -len(classes[k])):
    g = {}
    for r in classes[k]:
        g[r["group"]] = g.get(r["group"], 0) + 1
    print(f"  {k:22s} {g}")

(S4 / "openings_coded_full.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
print("\nwrote s4/openings_coded_full.json")
