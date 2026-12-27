#!/usr/bin/env python3
"""S2: ASR check (faster-whisper small.en, same model as reference extraction) on
Film 003 chosen takes and the narrator-discovery reference. Catches takes that
do not actually say the script line (L4 etc.)."""
import json, re, sys, difflib
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
OUT = ROOT / "data" / "analysis"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from faster_whisper import WhisperModel
model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)

script = json.loads((PB / "script.json").read_text(encoding="utf-8"))
texts = {l["id"]: l["text"] for l in script["lines"]}


def norm(t):
    return re.sub(r"[^a-z0-9' ]+", " ", t.lower()).split()


def transcribe(p):
    segs, info = model.transcribe(str(p), beam_size=5, word_timestamps=False, vad_filter=False)
    txt = " ".join(s.text.strip() for s in segs).strip()
    return txt


res = {"chosen": {}, "reference": None}
for lid in [f"L{i}" for i in range(1, 12)]:
    p = PB / "public" / "voice" / "raw" / f"{lid}.wav"
    hyp = transcribe(p)
    ref = texts[lid]
    sm = difflib.SequenceMatcher(None, norm(ref), norm(hyp))
    res["chosen"][lid] = {"ref": ref, "asr": hyp, "word_similarity": round(sm.ratio(), 3),
                          "ref_words": len(norm(ref)), "asr_words": len(norm(hyp))}
    print(f"{lid} sim={sm.ratio():.2f} | ASR: {hyp}", flush=True)

rp = PB / "public" / "voice" / "references" / "narrator-discovery" / "reference.wav"
hyp = transcribe(rp)
res["reference"] = {"asr": hyp, "words": len(norm(hyp))}
print("REFERENCE ASR:", hyp, flush=True)
(OUT / "s2_ours_asr.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
