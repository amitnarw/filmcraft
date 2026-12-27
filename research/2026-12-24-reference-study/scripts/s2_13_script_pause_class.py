#!/usr/bin/env python3
"""S2 round-1 fix (F-C4/F-C12): classify the unified-detector pauses against the
ORIGINAL SCRIPT punctuation (not ASR punctuation, which under-reports periods and
commas). Re-transcribes each of the 33 takes for word timestamps and aligns ASR
words to script tokens. Cached per take in s2_script_pauses.partial.json."""
import json, re, sys, warnings
from difflib import SequenceMatcher
from pathlib import Path
import soundfile as sf

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
OUT = ROOT / "data" / "analysis"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

script = json.loads((PB / "script.json").read_text(encoding="utf-8"))
texts = {l["id"]: l["text"] for l in script["lines"]}
up = json.loads((OUT / "s2_unified_pauses.json").read_text(encoding="utf-8"))
up_takes = {t["file"]: t for t in up["takes"]}

from faster_whisper import WhisperModel
model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)


def norm(t):
    t = t.lower().replace("’", "'")
    t = re.sub(r"^[^a-z0-9$]+|[^a-z0-9']+$", "", t)
    t = t.replace("$", "").replace(",", "")
    return t


def script_tokens(text):
    toks = []
    for raw in text.split():
        n = norm(raw)
        if not n:
            continue
        m = re.search(r"([.!?,:;]+)[\"')\]]*$", raw)
        punct = m.group(1) if m else ""
        toks.append({"raw": raw, "norm": n, "punct": punct})
    return toks


PARTIAL = OUT / "s2_script_pauses.partial.json"
cache = {}
if PARTIAL.exists():
    try:
        cache = {x["file"]: x for x in json.loads(PARTIAL.read_text(encoding="utf-8"))}
    except Exception:
        cache = {}


def classify_script(script_toks, asr_words, pauses):
    a = [norm(w["word"]) for w in asr_words]
    b = [t["norm"] for t in script_toks]
    sm = SequenceMatcher(None, a, b, autojunk=False)
    a2b = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            a2b[blk.a + k] = blk.b + k
    # nearest mapping for unmatched ASR indices
    mapped = sorted(a2b)
    def map_idx(i):
        if i in a2b:
            return a2b[i]
        if not mapped:
            return None
        lo = [m for m in mapped if m < i]
        hi = [m for m in mapped if m > i]
        if lo and hi:
            return a2b[lo[-1]] + round((a2b[hi[0]] - a2b[lo[-1]]) * (i - lo[-1]) / (hi[0] - lo[-1]))
        return a2b[lo[-1]] if lo else a2b[hi[0]]
    out = []
    for p in pauses:
        before = [w for w in asr_words if w["end"] <= p["start"] + 0.12]
        if not before:
            starts = [w for w in asr_words if w["start"] < p["start"]]
            prev = starts[-1] if starts else None
            prev_idx = asr_words.index(prev) if prev else None
        else:
            prev = max(before, key=lambda w: w["end"])
            prev_idx = asr_words.index(prev)
        si = map_idx(prev_idx) if prev_idx is not None else None
        if si is None:
            cls = "unmapped"
            sw = ""
        else:
            sw = script_toks[si]["raw"]
            punct = script_toks[si]["punct"]
            if re.search(r"[.!?]$", punct):
                cls = "sentence"
            elif re.search(r"[,:;]$", punct):
                cls = "comma"
            else:
                cls = "unpunctuated"
        out.append({**p, "class_script": cls, "script_word": sw, "asr_prev_word": prev["word"] if prev else ""})
    return out


for fname, u in up_takes.items():
    if fname in cache:
        continue
    p = PB / "public" / "voice" / "takes" / fname
    segs, _ = model.transcribe(str(p), beam_size=5, word_timestamps=True, vad_filter=False)
    words = []
    for s in segs:
        for w in s.words or []:
            words.append({"word": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3)})
    stoks = script_tokens(texts[u["line"]])
    cl = classify_script(stoks, words, [{"start": r["start"], "dur": r["dur"]} for r in u["pauses_ge_025"]])
    n_sent_sites = sum(1 for t in stoks if re.search(r"[.!?]$", t["punct"]))
    # sentence boundaries between sentences = sentence-ending tokens excluding the last one of the script
    n_sentence_boundaries = max(0, n_sent_sites - 1) if not texts[u["line"]].rstrip().endswith((".", "!", "?")) else max(0, n_sent_sites - 1)
    n_commas = sum(1 for t in stoks if re.search(r"[,:;]$", t["punct"]))
    item = {"file": fname, "line": u["line"], "take": u["take"], "chosen": u["chosen"],
            "n_pauses_ge_025": len(cl), "pauses": cl,
            "n_sentence": sum(1 for x in cl if x["class_script"] == "sentence"),
            "n_comma": sum(1 for x in cl if x["class_script"] == "comma"),
            "n_unpunctuated": sum(1 for x in cl if x["class_script"] == "unpunctuated"),
            "n_unpunctuated_ge_040": sum(1 for x in cl if x["class_script"] == "unpunctuated" and x["dur"] >= 0.40),
            "n_unmapped": sum(1 for x in cl if x["class_script"] == "unmapped"),
            "script_sentence_boundaries": n_sentence_boundaries, "script_commas_colons": n_commas,
            "script_punct_sites": n_sentence_boundaries + n_commas}
    cache[fname] = item
    PARTIAL.write_text(json.dumps(list(cache.values()), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[{len(cache):2d}/33] {fname} pauses {len(cl)} sent/comma/unp {item['n_sentence']}/{item['n_comma']}/{item['n_unpunctuated']} (unp>=.4 {item['n_unpunctuated_ge_040']}) punct sites {item['script_punct_sites']} | {[(x['start'],x['dur'],x['class_script'],x['script_word']) for x in cl]}", flush=True)

res = list(cache.values())
chosen = [x for x in res if x["chosen"]]
print("\nCHOSEN totals: pauses>=.25", sum(x["n_pauses_ge_025"] for x in chosen),
      "sent/comma/unp", sum(x["n_sentence"] for x in chosen), sum(x["n_comma"] for x in chosen), sum(x["n_unpunctuated"] for x in chosen),
      "script punct sites", sum(x["script_punct_sites"] for x in chosen))
(OUT / "s2_script_pauses.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
