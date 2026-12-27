#!/usr/bin/env python3
"""S2: word-level emphasis in the chosen Film 003 takes (same metric as Zack:
f0 st vs line median, RMS dB vs median) using faster-whisper word timings + pyin."""
import json, math, re, sys
from pathlib import Path
import numpy as np
import librosa
from faster_whisper import WhisperModel

ROOT = Path(__file__).resolve().parent.parent
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
OUT = ROOT / "data" / "analysis"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
NUM_RE = re.compile(r"(\d|twenty|thirty|forty|fifty|hundred|thousand|million|billion|thirteen|four|nine|eighty|three|seven|one|two|six|ten)\b", re.I)

model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
allw = []
for lid in [f"L{i}" for i in range(1, 12)]:
    p = PB / "public" / "voice" / "raw" / f"{lid}.wav"
    y, sr = librosa.load(str(p), sr=16000, mono=True)
    f0, _, _ = librosa.pyin(y, fmin=65, fmax=350, sr=sr, frame_length=2048, hop_length=512)
    ft = np.arange(len(f0)) * 512.0 / sr
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0]
    rdb = 20 * np.log10(np.maximum(rms, 1e-6))
    rt = np.arange(len(rdb)) * 256.0 / sr
    soft = rdb > (np.percentile(rdb, 90) - 30)
    voiced = f0[~np.isnan(f0)]
    med_f0 = float(np.median(voiced)) if len(voiced) else None
    med_rms = float(np.median(rdb[soft])) if soft.any() else None
    segs, _ = model.transcribe(str(p), beam_size=5, word_timestamps=True, vad_filter=False)
    words = []
    for s in segs:
        for w in s.words or []:
            a, b = float(w.start), float(w.end)
            mm = (~np.isnan(f0)) & (ft >= a) & (ft <= b)
            wf = float(np.median(f0[mm])) if mm.any() else None
            mr = (rt >= a) & (rt <= b)
            wr = float(np.mean(rdb[mr])) if mr.any() else None
            fst = 12 * math.log2(wf / med_f0) if (wf and med_f0) else None
            rdbv = (wr - med_rms) if (wr is not None and med_rms is not None) else None
            score = (max(fst, 0) + max(rdbv, 0) / 6.0) if (fst is not None and rdbv is not None) else None
            row = {"line": lid, "word": w.word.strip(), "start": round(a, 2), "end": round(b, 2), "dur": round(b - a, 2),
                   "f0_st_vs_line_med": round(fst, 2) if fst is not None else None,
                   "rms_db_vs_line_med": round(rdbv, 1) if rdbv is not None else None,
                   "emphasis_score": round(score, 2) if score is not None else None,
                   "is_number": bool(NUM_RE.search(w.word)), "is_you": w.word.lower().strip(".,?!") in {"you", "your", "you're", "you'll", "you've"}}
            words.append(row)
    allw.extend(words)
    nums = [w for w in words if w["is_number"]]
    print(f"{lid}: words={len(words)} | numbers: " + ", ".join(f"{w['word']}({w['f0_st_vs_line_med']}st,{w['rms_db_vs_line_med']}dB,dur{w['dur']})" for w in nums))

scored = [w for w in allw if w["emphasis_score"] is not None]
print("\nnumber words: n=%d mean f0 %.2f st mean rms %.2f dB mean dur %.2f s mean score %.2f" % (
    len([w for w in scored if w["is_number"]]),
    np.mean([w["f0_st_vs_line_med"] for w in scored if w["is_number"]]),
    np.mean([w["rms_db_vs_line_med"] for w in scored if w["is_number"]]),
    np.mean([w["dur"] for w in scored if w["is_number"]]),
    np.mean([w["emphasis_score"] for w in scored if w["is_number"]])))
print("you/your words: n=%d mean f0 %.2f st mean score %.2f" % (
    len([w for w in scored if w["is_you"]]),
    np.mean([w["f0_st_vs_line_med"] for w in scored if w["is_you"]]) if any(w["is_you"] for w in scored) else 0,
    np.mean([w["emphasis_score"] for w in scored if w["is_you"]]) if any(w["is_you"] for w in scored) else 0))
print("all words: n=%d mean score %.2f" % (len(scored), np.mean([w["emphasis_score"] for w in scored])))
print("\ntop 15 emphasized words in chosen takes:", [(w["line"], w["word"], w["emphasis_score"], w["f0_st_vs_line_med"], w["rms_db_vs_line_med"]) for w in sorted(scored, key=lambda x: -x["emphasis_score"])[:15]])
(OUT / "s2_ours_emphasis.json").write_text(json.dumps({"words": allw}, ensure_ascii=False, indent=1), encoding="utf-8")
