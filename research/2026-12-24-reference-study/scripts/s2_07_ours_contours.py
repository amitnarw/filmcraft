#!/usr/bin/env python3
"""S2: sentence-final pitch contour and final-word lengthening of Film 003's chosen
VoxCPM2 lines, measured the same way as the Zack sentence contours, using
faster-whisper word timings + librosa.pyin on the raw chosen wavs."""
import json, math, re, sys
from pathlib import Path
import numpy as np
import librosa
from faster_whisper import WhisperModel

ROOT = Path(__file__).resolve().parent.parent
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
OUT = ROOT / "data" / "analysis"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def st(a, b):
    if not a or not b or a <= 0 or b <= 0:
        return None
    return 12.0 * math.log2(a / b)


def pct(xs, q):
    xs = [x for x in xs if x is not None]
    return float(np.percentile(xs, q)) if xs else None


def fstats(vals):
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    return {"n": len(vals), "p10": round(pct(vals, 10), 2), "median": round(float(np.median(vals)), 2),
            "mean": round(float(np.mean(vals)), 2), "p90": round(pct(vals, 90), 2),
            "fall_ge_1st_pct": round(100 * float(np.mean([v <= -1 for v in vals])), 1),
            "rise_ge_1st_pct": round(100 * float(np.mean([v >= 1 for v in vals])), 1),
            "fall_any_pct": round(100 * float(np.mean([v < 0 for v in vals])), 1)}


model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
sent_rows = []
line_rows = []
for lid in [f"L{i}" for i in range(1, 12)]:
    p = PB / "public" / "voice" / "raw" / f"{lid}.wav"
    y, sr = librosa.load(str(p), sr=16000, mono=True)
    f0, vf, vp = librosa.pyin(y, fmin=65, fmax=350, sr=sr, frame_length=2048, hop_length=512)
    ft = np.arange(len(f0)) * 512.0 / sr
    segs, _ = model.transcribe(str(p), beam_size=5, word_timestamps=True, vad_filter=False)
    words = []
    for s in segs:
        for w in s.words or []:
            words.append({"word": w.word.strip(), "start": float(w.start), "end": float(w.end)})
    # split sentences on punctuation in ASR words; also break on large gaps >0.45s
    sents, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        gap = (words[i + 1]["start"] - w["end"]) if i + 1 < len(words) else 0
        if re.search(r"[.!?][\"')\]]?$", w["word"]) or gap > 0.45:
            sents.append(cur)
            cur = []
    if cur:
        sents.append(cur)
    line_row = {"id": lid, "n_sent": len(sents), "sentences": []}
    for wi in sents:
        text = " ".join(words[i]["word"] for i in wi)
        s0, s1 = words[wi[0]]["start"], words[wi[-1]]["end"]
        last = words[wi[-1]]

        def vals(a, b):
            m = (~np.isnan(f0)) & (ft >= a) & (ft <= b)
            return f0[m]
        sv = vals(s0, s1)
        body = vals(s0, max(s0, last["start"] - 0.02))
        lv = vals(last["start"], last["end"])
        k = max(1, int(len(sv) * 0.25))
        dlw = st(float(np.median(lv)), float(np.median(body))) if (len(lv) >= 1 and len(body) >= 2) else None
        d25 = st(float(np.median(sv[-k:])), float(np.median(sv[:-k]))) if len(sv) > k else None
        wdurs = [words[i]["end"] - words[i]["start"] for i in wi]
        row = {"id": lid, "text": text, "n_words": len(wi), "dur_s": round(s1 - s0, 2),
               "end_delta_lastword_st": round(dlw, 2) if dlw is not None else None,
               "end_delta_25_st": round(d25, 2) if d25 is not None else None,
               "final_word_lengthening": round(last["end"] - last["start"], 3) / max(1e-3, float(np.mean(wdurs))) if wdurs else None,
               "f0_med_hz": round(float(np.median(sv)), 1) if len(sv) >= 3 else None,
               "sentence_wps": round(len(wi) / max(s1 - s0, 1e-3), 2)}
        sent_rows.append(row)
        line_row["sentences"].append(row)
    line_rows.append(line_row)

summary = {
    "n_sentences": len(sent_rows),
    "end_delta_lastword_st": fstats([s["end_delta_lastword_st"] for s in sent_rows]),
    "end_delta_25_st": fstats([s["end_delta_25_st"] for s in sent_rows]),
    "final_word_lengthening": (lambda v: {"n": len(v), "median": round(float(np.median(v)), 2), "p10": round(pct(v, 10), 2), "p90": round(pct(v, 90), 2)})([s["final_word_lengthening"] for s in sent_rows if s["final_word_lengthening"] is not None]),
    "sentence_wps": fstats([s["sentence_wps"] for s in sent_rows]),
    "sentence_dur_s": fstats([s["dur_s"] for s in sent_rows]),
    "sentence_words": fstats([s["n_words"] for s in sent_rows]),
}
print("OURS chosen sentences n=", len(sent_rows), "lines n=", len(line_rows), "with words=", sum(1 for l in line_rows if l["sentences"]))
for l in line_rows:
    print(f" {l['id']:3s} sentences={l['n_sent']}: " + " | ".join(f"[{s['n_words']}w {s['dur_s']}s end_lw={s['end_delta_lastword_st']} end25={s['end_delta_25_st']} len x{s['final_word_lengthening']:.2f}] {s['text'][:48]}" for s in l["sentences"]))
print("\nSUMMARY:", json.dumps(summary, indent=1))
(OUT / "s2_ours_contours.json").write_text(json.dumps({"summary": summary, "sentences": sent_rows, "lines": line_rows}, ensure_ascii=False, indent=1), encoding="utf-8")
