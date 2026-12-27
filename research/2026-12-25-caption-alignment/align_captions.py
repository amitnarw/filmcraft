import json, re, math, os, difflib
from statistics import median

BASE = os.path.dirname(os.path.abspath(__file__))
PILOT = r"C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\metrics.json"
FPS = 30.0
DUR = 50.392          # decoded audio duration
TOTAL_GRID = 50.4     # animatic timing total (frame-rounded)
LAYOUT = {
    1: (0.000, 3.424), 2: (3.424, 6.848), 3: (7.248, 9.232), 4: (9.232, 17.424),
    5: (17.424, 23.376), 6: (23.376, 28.688), 7: (28.688, 37.296), 8: (37.296, 41.744),
    9: (41.744, 43.696), 10: (44.096, 49.792),
}
PLANNED_PAUSES = [(6.848, 7.248), (43.696, 44.096)]

def snap(t):
    return math.floor(t * FPS + 0.5 + 1e-9) / FPS

def fsnap(t):
    return int(math.floor(t * FPS + 0.5 + 1e-9))

def norm(w):
    w = w.lower().replace("\u2019", "'")
    return re.sub(r"[^a-z0-9]", "", w)

m = json.load(open(PILOT, encoding="utf-8"))
S = {i: m["rows"][f"L{i}"]["text"] for i in range(1, 11)}

# ---- reference tokens: split every whitespace token on hyphens -> 134 tokens
ref = []
for i in range(1, 11):
    for w in S[i].split():
        parts = w.split("-")
        for p in parts:
            ref.append({"sentence": i, "script_part": p, "script_word": w, "norm": norm(p)})
assert len(ref) == 134, len(ref)

# ---- ASR atoms: expand number tokens, split spans by letter weight
asr = json.load(open(os.path.join(BASE, "asr-small-en.json"), encoding="utf-8"))
pieces = []
for seg in asr["segments"]:
    for w in seg["words"]:
        pieces.append({"raw": w["word"].strip(), "start": float(w["start"]), "end": float(w["end"]), "prob": w.get("probability")})
assert len(pieces) == 125, len(pieces)

def split_span(s, e, texts):
    ws = [len(re.sub(r"[^a-z]", "", t.lower())) for t in texts]
    tot = sum(ws)
    out, c = [], s
    for t, wt in zip(texts, ws):
        d = (e - s) * wt / tot
        out.append({"text": t, "start": c, "end": c + d, "method": "asr-number-expanded-char-split"})
        c += d
    return out

atoms = []
for p in pieces:
    raw, lo = p["raw"], p["raw"].lower()
    if lo == "$337":
        atoms += split_span(p["start"], p["end"], ["three", "hundred", "thirty", "seven"])
    elif raw == ".83":
        atoms += split_span(p["start"], p["end"], ["dollars", "eighty", "three", "cents"])
    elif lo == "$29":
        atoms += split_span(p["start"], p["end"], ["twenty", "nine"])
    elif raw == ".4":
        atoms += split_span(p["start"], p["end"], ["point", "four"])
    else:
        text = raw.strip("-").rstrip(".,?!")
        atoms.append({"text": text, "start": p["start"], "end": p["end"], "method": "asr-1to1", "raw": raw})
for a in atoms:
    a["norm"] = norm(a["text"])
assert len(atoms) == 133, len(atoms)

# ---- sequence alignment ref(134) vs ASR atoms(133)
sm = difflib.SequenceMatcher(None, [r["norm"] for r in ref], [a["norm"] for a in atoms], autojunk=False)
alignment = [None] * len(ref)
used_atoms = set()
mismatches = []
prev_end = 0.0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        for k in range(i2 - i1):
            r, a = ref[i1 + k], atoms[j1 + k]
            alignment[i1 + k] = {"start": a["start"], "end": a["end"], "asr_text": a["text"], "method": a["method"], "raw": a.get("raw", a["text"]), "atom_index": j1 + k}
            used_atoms.add(j1 + k)
    elif tag == "delete":
        for k in range(i1, i2):
            nxt_start = atoms[j2]["start"] if j2 < len(atoms) else prev_end
            alignment[k] = {"start": prev_end, "end": nxt_start, "asr_text": None, "method": "interpolated-ASR-deletion", "raw": None, "atom_index": None}
            mismatches.append({"type": "ASR deletion (script token not emitted by ASR)", "sentence": ref[k]["sentence"], "script_token": ref[k]["script_part"], "index": k, "interpolated_start": round(prev_end, 4), "interpolated_end": round(nxt_start, 4)})
    elif tag == "replace":
        for k in range(i1, i2):
            nxt = atoms[j2]["start"] if j2 < len(atoms) else prev_end
            alignment[k] = {"start": prev_end, "end": nxt, "asr_text": None, "method": "interpolated-ASR-substitution", "raw": None, "atom_index": None}
            mismatches.append({"type": "substitution", "sentence": ref[k]["sentence"], "script_token": ref[k]["script_part"], "asr_tokens": [atoms[j]["text"] for j in range(j1, j2)]})
    elif tag == "insert":
        for j in range(j1, j2):
            mismatches.append({"type": "ASR insertion (ignored)", "asr_token": atoms[j]["text"], "start": atoms[j]["start"], "end": atoms[j]["end"]})
    if i2 > i1 and alignment[i2 - 1]:
        prev_end = alignment[i2 - 1]["end"]

# repair ASR deletions: split the following ASR atom's span across [deleted tokens..., matched token] by letter weight
for k, r in enumerate(ref):
    a = alignment[k]
    if a is None or a["method"] != "interpolated-ASR-deletion":
        continue
    m = k
    while m < len(ref) and alignment[m]["method"] == "interpolated-ASR-deletion":
        m += 1
    if m >= len(ref) or alignment[m]["atom_index"] is None:
        continue
    na = alignment[m]
    span = na["end"] - na["start"]
    if span <= 1e-6:
        continue
    group = list(range(k, m + 1))
    texts = [ref[g]["script_part"] for g in group]
    wts = [max(1, len(re.sub(r"[^a-z]", "", t.lower()))) for t in texts]
    tot = sum(wts)
    c = na["start"]
    for g, wt in zip(group[:-1], wts[:-1]):
        d = span * wt / tot
        alignment[g] = {"start": c, "end": c + d, "asr_text": None, "method": "interpolated-ASR-deletion-char-split-of-next-asr-word", "raw": na["raw"], "atom_index": None}
        c += d
    alignment[m]["start"] = c
    alignment[m]["method"] = "asr-1to1-after-deletion-split"
    for mm in mismatches:
        if mm.get("index") == k:
            mm["interpolated_start"] = round(alignment[k]["start"], 4)
            mm["interpolated_end"] = round(alignment[k]["end"], 4)
            mm["repair"] = "next ASR word '%s' span split by letter weight across %s" % (na["raw"], texts)

words = []
for idx, (r, a) in enumerate(zip(ref, alignment)):
    words.append({
        "index": idx, "sentence": r["sentence"], "text": r["script_part"], "script_word": r["script_word"],
        "start": round(a["start"], 4), "end": round(a["end"], 4),
        "asr_text": a["asr_text"], "method": a["method"], "word_probability": next((p["prob"] for p in pieces if p["raw"].lstrip("-") == (a["raw"] or "").lstrip("-")), None) if a["raw"] else None,
    })

json.dump(words, open(os.path.join(BASE, "aligned-words.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# ---- per-sentence windows
sent_stats = []
for i in range(1, 11):
    ws = [w for w in words if w["sentence"] == i]
    ls, le = LAYOUT[i]
    sent_stats.append({
        "sentence": i, "tokens": len(ws), "aligned": sum(1 for w in ws if w["method"] != "interpolated-ASR-deletion"),
        "aligned_start_s": round(ws[0]["start"], 4), "aligned_end_s": round(ws[-1]["end"], 4),
        "layout_start_s": ls, "layout_end_s": le,
        "onset_lag_vs_layout_s": round(ws[0]["start"] - ls, 4),
        "tail_trim_vs_layout_s": round(le - ws[-1]["end"], 4),
        "first_word": ws[0]["text"], "last_word": ws[-1]["text"],
    })

# ---- speech gaps across aligned words (token boundaries)
gaps = []
for a, b in zip(words[:-1], words[1:]):
    d = b["start"] - a["end"]
    if d >= 0.12 - 1e-9:
        gaps.append({"after": a["text"], "before": b["text"], "start_s": round(a["end"], 4), "end_s": round(b["start"], 4), "dur_s": round(d, 4),
                     "kind": "sentence_boundary" if a["sentence"] != b["sentence"] else "intra_sentence",
                     "planned_pause": any(abs(a["end"] - p[0]) < 0.05 and abs(b["start"] - p[1]) < 0.08 for p in PLANNED_PAUSES)})

# ---- chunks from captions.json words (tokens = hyphen split)
caps_in = json.load(open(os.path.join(BASE, "captions-input-copy.json"), encoding="utf-8"))
assert len(caps_in) == 51
tid = 0
chunks = []
for c in caps_in:
    toks = []
    for w in c["words"]:
        toks += w.split("-")
    idxs = list(range(tid, tid + len(toks)))
    tid += len(toks)
    aw = [words[k] for k in idxs]
    raw_start = aw[0]["start"]
    raw_end = aw[-1]["end"]
    chunks.append({"chunk": c["chunk"], "sentence": c["sentence"], "words": c["words"], "text": c["text"], "tokens": [w["text"] for w in aw], "idxs": idxs,
                   "raw_start": raw_start, "raw_end": raw_end, "old_start": c["start"], "old_end": c["end"], "old_word_start": c["word_start"], "old_word_end": c["word_end"]})
assert tid == 134, tid

# display schedule: start snapped, end = next chunk snapped start; last = legacy total-0.35
for j, ch in enumerate(chunks):
    ch["start_frame"] = fsnap(ch["raw_start"])
    ch["start"] = ch["start_frame"] / FPS
for j, ch in enumerate(chunks):
    if j < len(chunks) - 1:
        ch["end_frame"] = chunks[j + 1]["start_frame"]
        ch["end"] = chunks[j + 1]["start"]
    else:
        last_end = TOTAL_GRID - 0.35
        ch["end_frame"] = fsnap(last_end)
        ch["end"] = ch["end_frame"] / FPS
    ch["dur"] = ch["end"] - ch["start"]

out_caps = []
worst = []
for ch in chunks:
    aw = [{"text": words[k]["text"], "start": words[k]["start"], "end": words[k]["end"], "method": words[k]["method"]} for k in ch["idxs"]]
    hold = max(0.0, ch["end"] - ch["raw_end"])
    out_caps.append({
        "chunk": ch["chunk"], "sentence": ch["sentence"], "words": ch["words"], "text": ch["text"],
        "start": round(ch["start"], 4), "end": round(ch["end"], 4),
        "word_start": round(ch["raw_start"], 4), "word_end": round(ch["raw_end"], 4),
        "start_frame": ch["start_frame"], "end_frame": ch["end_frame"],
        "aligned_words": aw,
        "hold_after_words_s": round(hold, 4),
        "holds_in_pause": bool(hold >= 0.12 and (ch["raw_end"] < ch["end"] - 0.12)),
        "prev_start": round(ch["old_start"], 4), "prev_end": round(ch["old_end"], 4),
    })
    err = ch["start"] - ch["old_start"]
    worst.append({"chunk": ch["chunk"], "sentence": ch["sentence"], "text": ch["text"], "old_start": round(ch["old_start"], 4), "aligned_raw_start": round(ch["raw_start"], 4),
                  "aligned_start": round(ch["start"], 4), "start_frame": ch["start_frame"], "switch_error_s": round(err, 4), "abs_error_s": round(abs(err), 4),
                  "old_dur": round(ch["old_end"] - ch["old_start"], 4), "aligned_dur": round(ch["dur"], 4)})

json.dump(out_caps, open(os.path.join(BASE, "caption-schedule-aligned.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# ---- metrics
old_starts = [c["old_start"] for c in chunks]
new_starts = [ch["start"] for ch in chunks]
raw_starts = [ch["raw_start"] for ch in chunks]
errs = [n - o for n, o in zip(new_starts, old_starts)]
raw_errs = [n - o for n, o in zip(raw_starts, old_starts)]
abs_errs = sorted(abs(e) for e in errs)
def q(vals, p):
    s = sorted(vals); k = (len(s) - 1) * p; f = math.floor(k); c = math.ceil(k)
    return s[f] if f == c else s[f] + (s[c] - s[f]) * (k - f)
def stats(v):
    return {"median": round(median(v), 4), "mean": round(sum(v) / len(v), 4), "p90": round(q(v, 0.9), 4), "max": round(max(v), 4), "min": round(min(v), 4)}
old_durs = [c["old_end"] - c["old_start"] for c in chunks]
new_durs = [ch["dur"] for ch in chunks]
old_ws = [c["old_word_end"] - c["old_word_start"] for c in chunks]
new_ws = [ch["raw_end"] - ch["raw_start"] for ch in chunks]

# chunks whose words are not actually spoken within display window (tolerance: 1 frame for snapped start)
bad_window = []
early_within_half_frame = []
minor_end_overhang = []
for ch in chunks:
    for k in ch["idxs"]:
        w = words[k]
        if w["method"].startswith("interpolated") and abs(w["end"] - w["start"]) < 1e-9:
            continue  # zero-duration placeholder for ASR-deleted token (not a spoken word)
        if w["start"] < ch["start"] - 1.0 / FPS - 1e-6 or w["end"] > ch["end"] + 1.0 / FPS + 1e-6 or w["start"] >= ch["end"] or w["end"] > DUR:
            bad_window.append({"chunk": ch["chunk"], "token": w["text"], "word_start": w["start"], "word_end": w["end"], "display_start": round(ch["start"], 4), "display_end": round(ch["end"], 4)})
        elif w["end"] > ch["end"] + 1e-6:
            minor_end_overhang.append({"chunk": ch["chunk"], "token": w["text"], "word_end": w["end"], "display_end": round(ch["end"], 4), "overhang_s": round(w["end"] - ch["end"], 4)})
        if w["start"] < ch["start"] - 1e-6 and w["start"] >= ch["start"] - 1.0 / FPS - 1e-6:
            early_within_half_frame.append({"chunk": ch["chunk"], "token": w["text"], "word_start": w["start"], "display_start": round(ch["start"], 4), "delta_s": round(w["start"] - ch["start"], 4)})
# word end after swap? check last token end <= next start
late_words = []
for ch in chunks[:-1]:
    last = words[ch["idxs"][-1]]
if True:
    for a, b in zip(chunks[:-1], chunks[1:]):
        # tokens of chunk a ending after next chunk start
        for k in a["idxs"]:
            if words[k]["end"] > chunks[a["chunk"]]["end"] + 1e-6:  # end == next start
                late_words.append({"chunk": a["chunk"], "token": words[k]["text"], "end": words[k]["end"], "next_start": chunks[a["chunk"]]["end"]})

coverage_new = sum(new_durs) / DUR
coverage_old = sum(old_durs) / TOTAL_GRID
asr_mask = sum(1 for w in words if w["method"] != "interpolated-ASR-deletion")
total_token_dur = sum(w["end"] - w["start"] for w in words)

stats_out = {
    "inputs": {"audio": r"C:\Users\Narwal\Desktop\projects\remotion\power-bill-v2-audio\out\voice-trimmed.wav", "captions": "captions-input-copy.json", "metrics": PILOT},
    "fps": FPS, "audio_duration_s": DUR, "grid_total_s": TOTAL_GRID,
    "asr": {"model": asr["model"], "device": asr["device"], "compute_type": asr["compute_type"], "beam_size": asr["beam_size"], "language": asr["language"],
            "load_seconds": asr["load_seconds"], "decode_seconds": asr["decode_seconds"], "raw_pieces": len(pieces), "expanded_atoms": len(atoms), "tokens_after_hyphen_split_merge": len(atoms)},
    "asr_vs_script": {"script_tokens": len(ref), "asr_atoms": len(atoms), "matched_1to1_or_number_split": asr_mask, "unmatched": len(mismatches), "mismatches": mismatches, "wer_like": round(len(mismatches) / len(ref), 4)},
    "sentence_windows": sent_stats,
    "gaps_ge_0.12s": gaps,
    "switch_error_snapped_vs_current": {**stats(errs), "abs": stats(abs_errs), "share_le_0.10": round(sum(1 for e in abs_errs if e <= 0.10 + 1e-9) / len(abs_errs), 4), "share_le_0.15": round(sum(1 for e in abs_errs if e <= 0.15 + 1e-9) / len(abs_errs), 4), "n_le_0.10": sum(1 for e in abs_errs if e <= 0.10 + 1e-9), "n_le_0.15": sum(1 for e in abs_errs if e <= 0.15 + 1e-9), "n": len(abs_errs)},
    "switch_error_raw_vs_current": {**stats(raw_errs), "abs": stats([abs(e) for e in raw_errs]), "share_le_0.10": round(sum(1 for e in raw_errs if abs(e) <= 0.10 + 1e-9) / len(raw_errs), 4), "share_le_0.15": round(sum(1 for e in raw_errs if abs(e) <= 0.15 + 1e-9) / len(raw_errs), 4)},
    "chunk_duration_snapped": {**stats(new_durs), "min_chunk": out_caps[new_durs.index(min(new_durs))]["chunk"], "max_chunk": out_caps[new_durs.index(max(new_durs))]["chunk"]},
    "chunk_duration_current": stats(old_durs),
    "chunk_word_span_aligned": stats(new_ws),
    "chunk_word_span_current": stats(old_ws),
    "chunks_per_minute": round(len(chunks) / (DUR / 60.0), 2),
    "first_onset_s": words[0]["start"],
    "last_word_end_s": words[-1]["end"],
    "last_caption_end_s": chunks[-1]["end"],
    "coverage_display_aligned": round(coverage_new, 4), "coverage_display_current": round(coverage_old, 4),
    "coverage_tokens_asr": round(asr_mask / len(ref), 4),
    "speech_token_duration_sum_s": round(total_token_dur, 4),
    "speech_span_first_to_last_s": round(words[-1]["end"] - words[0]["start"], 4),
    "words_outside_display_window_beyond_frame_tolerance": bad_window,
    "n_tokens_ending_within_one_frame_after_snapped_swap": len(minor_end_overhang),
    "tokens_ending_within_one_frame_after_snapped_swap": minor_end_overhang,
    "tokens_starting_within_half_frame_before_snapped_start": early_within_half_frame,
    "late_word_ends_after_swap": late_words,
    "pause_hold_chunks": [{"chunk": c["chunk"], "text": c["text"], "start": round(c["start"], 4), "end": round(c["end"], 4), "words_end": round(c["raw_end"], 4), "hold_s": round(c["end"] - c["raw_end"], 4)} for c in chunks if c["end"] - c["raw_end"] >= 0.12],
    "worst_10_switch_errors": sorted(worst, key=lambda x: -x["abs_error_s"])[:10],
    "all_chunks": worst,
}
json.dump(stats_out, open(os.path.join(BASE, "alignment-stats.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

print("ALIGNMENT", asr_mask, "/", len(ref), "atoms", len(atoms), "mismatches", mismatches)
print("SWITCH raw  :", stats(raw_errs), "abs", stats([abs(e) for e in raw_errs]))
print("SWITCH snap :", stats(errs), "abs", stats(abs_errs), "<=.10", stats_out["switch_error_snapped_vs_current"]["n_le_0.10"], "<=.15", stats_out["switch_error_snapped_vs_current"]["n_le_0.15"])
print("CHUNK DUR aligned:", stats(new_durs), "current:", stats(old_durs))
print("COVERAGE aligned", round(coverage_new, 4), "old", round(coverage_old, 4), "chunks/min", stats_out["chunks_per_minute"])
print("BAD WINDOW", len(bad_window), "LATE", len(late_words))
print("GAPS>=0.12:", len(gaps))
for g in gaps: print("  ", g)
print("SENT WINDOWS:")
for s in sent_stats: print("  ", s)
print("WORST 10:")
for w in stats_out["worst_10_switch_errors"]: print("  ", w["chunk"], w["sentence"], repr(w["text"]), "old", w["old_start"], "new", w["aligned_start"], "err", w["switch_error_s"])
print("HOLD CHUNKS:", [(c["chunk"], c["hold_s"]) for c in stats_out["pause_hold_chunks"]])
