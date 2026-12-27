#!/usr/bin/env python3
"""S2 round-1 fix: one unified internal-pause detector applied to all 33 Film 003
takes (and the 11 chosen lines), plus ASR word timings for all 33 takes so pauses
can be classified against transcript punctuation. Also computes ASR similarity
(raw and with numeric tokens stripped) for the intelligibility screen.

Unified pause definition (raw take, 16 kHz mono):
  - trim top_db=35; frame RMS frame_length=1024 hop=256; speech frames = rms > p90-30 dB;
    med = median of speech frames; pause threshold = med - 25 dB.
  - internal pause run = consecutive quiet frames >= 0.18 s, not touching the
    trimmed boundaries (start >= 0.10 s from trim start and end <= trim_end - 0.10 s).
  - "P >= 0.25 s" = subset with duration >= 0.25 s.
Sensitivity is reported for drop 20/25/30 dB and min-run 0.15/0.18/0.20 s."""
import json, math, re, sys, warnings
from pathlib import Path
from difflib import SequenceMatcher
import numpy as np
import soundfile as sf
import librosa

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
OUT = ROOT / "data" / "analysis"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

NUM_WORDS = set("""zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen
fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred
thousand million billion trillion percent dollar dollars cent cents point half twice double dozen""".split())

script = json.loads((PB / "script.json").read_text(encoding="utf-8"))
texts = {l["id"]: l["text"] for l in script["lines"]}
chosen = json.loads((ROOT / "data" / "ours" / "voice_ours.json").read_text(encoding="utf-8"))["chosen"]


def tokenize_norm(text):
    toks = re.findall(r"[a-z0-9']+", text.lower().replace("’", "'"))
    return toks


def is_num(tok):
    return bool(re.search(r"\d", tok)) or tok in NUM_WORDS


def asr_similarity(ref, hyp):
    a, b = tokenize_norm(ref), tokenize_norm(hyp)
    raw = SequenceMatcher(None, a, b).ratio() if a or b else 0.0
    an = [t for t in a if not is_num(t)]
    bn = [t for t in b if not is_num(t)]
    nonnum = SequenceMatcher(None, an, bn).ratio() if an or bn else 0.0
    return round(raw, 3), round(nonnum, 3), len(a), len(b)


def detect_pauses(path, drop=25.0, min_run=0.18, min_edge=0.10):
    y, sr = librosa.load(str(path), sr=16000, mono=True)
    yt, idx = librosa.effects.trim(y, top_db=35)
    t0 = idx[0] / sr
    rms = librosa.feature.rms(y=yt, frame_length=1024, hop_length=256)[0]
    rdb = 20 * np.log10(np.maximum(rms, 1e-7))
    speech = rdb[rdb > (np.percentile(rdb, 90) - 30)]
    med = float(np.median(speech)) if len(speech) else -40.0
    thr = med - drop
    quiet = rdb < thr
    hop_s = 256.0 / sr
    dur_trim = len(yt) / sr
    runs, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            a, b = i * hop_s, j * hop_s
            d = b - a
            if d >= min_run and a >= min_edge and b <= dur_trim - min_edge:
                runs.append({"start": round(a + t0, 3), "end": round(b + t0, 3), "mid": round((a + b) / 2 + t0, 3),
                             "dur": round(d, 3)})
            i = j
        else:
            i += 1
    return {"trimmed_s": round(dur_trim, 2), "speech_med_db": round(med, 1), "runs": runs}


from faster_whisper import WhisperModel
model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)


def transcribe(path):
    segs, _ = model.transcribe(str(path), beam_size=5, word_timestamps=True, vad_filter=False)
    words, text = [], []
    for s in segs:
        text.append(s.text.strip())
        for w in s.words or []:
            words.append({"word": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3)})
    return " ".join(text).strip(), words


PARTIAL = OUT / "s2_unified_pauses.partial.json"
cache = {}
if PARTIAL.exists():
    try:
        cache = {t["file"]: t for t in json.loads(PARTIAL.read_text(encoding="utf-8"))}
    except Exception:
        cache = {}
takes = []
for p in sorted((PB / "public" / "voice" / "takes").glob("L*_t*_s*.wav")):
    m = re.match(r"(L\d+)_t(\d+)_s(\d+)", p.stem)
    lid, take, seed = m.group(1), int(m.group(2)), int(m.group(3))
    if p.name in cache:
        takes.append(cache[p.name])
        print(f"[cached {len(takes):2d}/33] {p.name}", flush=True)
        continue
    ref = texts[lid]
    hyp, words = transcribe(p)
    raw_sim, nonnum_sim, nr, nh = asr_similarity(ref, hyp)
    pa = detect_pauses(p)
    # classify each pause >=0.18 s against ASR word punctuation
    for r in pa["runs"]:
        # Round-1 fix: the word BEFORE the pause is the last word ending at/before
        # pause start (+0.12 s tolerance); not the word whose start precedes midpoint.
        before_ws = [w for w in words if w["end"] <= r["start"] + 0.12]
        if before_ws:
            prev = max(before_ws, key=lambda w: w["end"])
        else:
            starts = [w for w in words if w["start"] < r["start"]]
            prev = starts[-1] if starts else None
        wp = prev["word"] if prev else ""
        if re.search(r"[.!?][\"')\]]?$", wp):
            cls = "sentence"
        elif re.search(r"[,:;][\"')\]]?$", wp):
            cls = "comma"
        else:
            cls = "unpunctuated"
        r["after_word"] = wp
        r["class"] = cls
    runs25 = [r for r in pa["runs"] if r["dur"] >= 0.25]
    # sensitivity for chosen lines only later
    dur_s = round(p.stat().st_size / 0, 3) if False else None  # placeholder replaced below
    info = sf.info(str(p))
    dur_s = round(info.frames / float(info.samplerate), 3)
    item = {"file": p.name, "line": lid, "take": take, "seed": seed,
            "dur_s": dur_s,
            "asr": hyp, "asr_raw_sim": raw_sim, "asr_nonnum_sim": nonnum_sim,
            "asr_ref_words": nr, "asr_words": nh,
            "pauses_all_ge_018": pa["runs"], "pauses_ge_025": runs25,
            "n_ge_018": len(pa["runs"]), "n_ge_025": len(runs25),
            "pause_rate_025_per_s": round(len(runs25) / dur_s, 3),
            "pause_max_s": max([r["dur"] for r in pa["runs"]], default=0.0),
            "n_unpunctuated_ge_025": sum(1 for r in runs25 if r["class"] == "unpunctuated"),
            "n_sentence_ge_025": sum(1 for r in runs25 if r["class"] == "sentence"),
            "n_comma_ge_025": sum(1 for r in runs25 if r["class"] == "comma")}
    takes.append(item)
    cache[p.name] = item
    PARTIAL.write_text(json.dumps(list(cache.values()), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[{len(takes):2d}/33] {p.name} dur {item['dur_s']:.2f} pauses>=.25 {item['n_ge_025']} max {item['pause_max_s']:.2f} asr_nonnum {nonnum_sim:.3f} sent/comma/unp {item['n_sentence_ge_025']}/{item['n_comma_ge_025']}/{item['n_unpunctuated_ge_025']}", flush=True)

# resolve chosen takes exactly by matching chosen take number from tts-report
report = json.loads((PB / "audio" / "tts-report.json").read_text(encoding="utf-8"))
for t in takes:
    t["chosen"] = (report["lines"][t["line"]]["chosenTake"] == t["take"])

chosen_takes = [t for t in takes if t["chosen"]]

# sensitivity on chosen lines with unified detector variants
sens = []
for variant in [{"drop": 20, "min_run": 0.20, "name": "med-20,>=0.20s"},
                {"drop": 25, "min_run": 0.18, "name": "med-25,>=0.18s (unified)"},
                {"drop": 25, "min_run": 0.25, "name": "med-25,>=0.25s run"},
                {"drop": 30, "min_run": 0.18, "name": "med-30,>=0.18s"},
                {"drop": 22, "min_run": 0.15, "name": "old s2: med-22,>=0.15s"}]:
    tot_18 = tot_25 = 0
    mx = 0.0
    for t in chosen_takes:
        p = PB / "public" / "voice" / "takes" / t["file"]
        pa = detect_pauses(p, drop=variant["drop"], min_run=variant["min_run"])
        tot_18 += len(pa["runs"])
        tot_25 += sum(1 for r in pa["runs"] if r["dur"] >= 0.25)
        mx = max(mx, max([r["dur"] for r in pa["runs"]], default=0.0))
    total_dur = sum(t["dur_s"] for t in chosen_takes)
    sens.append({**variant, "n_ge_018": tot_18, "n_ge_025": tot_25,
                 "rate_018_per_s": round(tot_18 / total_dur, 3), "rate_025_per_s": round(tot_25 / total_dur, 3),
                 "max_pause_s": round(mx, 2), "total_dur_s": round(total_dur, 2)})

# also the old -38 dBFS detector (tts_takes analyze: |a| < -38 dBFS for >=0.18 s)
def detect_tts_old(path):
    y, sr = librosa.load(str(path), sr=16000, mono=True)
    sil = np.abs(y) < 10 ** (-38 / 20)
    runs, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]:
                j += 1
            d = (j - i) / sr
            if d >= 0.18 and i > 0 and j < len(sil):
                runs.append(round(d, 3))
            i = j
        else:
            i += 1
    return runs


old_tts = []
for t in chosen_takes:
    rs = detect_tts_old(PB / "public" / "voice" / "takes" / t["file"])
    old_tts.extend(rs)
old_tts_summary = {"n_ge_018": len(old_tts), "n_ge_025": sum(1 for d in old_tts if d >= 0.25),
                   "rate_018_per_s": round(len(old_tts) / sum(t["dur_s"] for t in chosen_takes), 3),
                   "rate_025_per_s": round(sum(1 for d in old_tts if d >= 0.25) / sum(t["dur_s"] for t in chosen_takes), 3),
                   "max_pause_s": max(old_tts) if old_tts else 0.0,
                   "durations_ge_018": old_tts}

# chosen-by-line table
chosen_rows = []
for lid in [f"L{i}" for i in range(1, 12)]:
    t = next(x for x in chosen_takes if x["line"] == lid)
    txt = texts[lid]
    n_sent = len([p for p in re.split(r"(?<=[.!?])\s+", txt.strip()) if p])
    n_commas = txt.count(",") + txt.count(":")
    row = {"line": lid, "file": t["file"], "dur_s": t["dur_s"], "text": txt, "n_sent": n_sent,
           "script_commas_colons": n_commas, "script_punct_sites": (n_sent - 1) + n_commas,
           "n_ge_025": t["n_ge_025"], "rate_025_per_s": t["pause_rate_025_per_s"], "max_pause_s": t["pause_max_s"],
           "pauses_ge_025": [{"start": r["start"], "dur": r["dur"], "class": r["class"], "after_word": r["after_word"]} for r in t["pauses_ge_025"]],
           "n_sentence": t["n_sentence_ge_025"], "n_comma": t["n_comma_ge_025"], "n_unpunctuated": t["n_unpunctuated_ge_025"],
           "asr_nonnum_sim": t["asr_nonnum_sim"], "asr_raw_sim": t["asr_raw_sim"], "asr": t["asr"]}
    chosen_rows.append(row)
    print(f"CHOSEN {lid} {t['file']}: n>=.25 {t['n_ge_025']} rate {t['pause_rate_025_per_s']:.3f}/s max {t['pause_max_s']:.2f}s sent/comma/unp {t['n_sentence_ge_025']}/{t['n_comma_ge_025']}/{t['n_unpunctuated_ge_025']} script punct sites {row['script_punct_sites']} | pauses {[(p['start'],p['dur'],p['class'],p['after_word']) for p in row['pauses_ge_025']]}")

out = {"unified_definition": "trim 35dB; RMS 1024/256; speech=p90-30dB; med=median(speech); quiet=rms<med-25dB; internal run >=0.18s, edges >=0.10s; >=0.25s subset",
       "takes": takes, "chosen_rows": chosen_rows, "sensitivity_chosen": sens,
       "legacy_tts_detector_minus38dbfs": old_tts_summary,
       "chosen_total": {"n_ge_025": sum(t["n_ge_025"] for t in chosen_takes),
                        "rate_025_per_s": round(sum(t["n_ge_025"] for t in chosen_takes) / sum(t["dur_s"] for t in chosen_takes), 3),
                        "max_pause_s": max(t["pause_max_s"] for t in chosen_takes),
                        "n_ge_018": sum(t["n_ge_018"] for t in chosen_takes),
                        "rate_018_per_s": round(sum(t["n_ge_018"] for t in chosen_takes) / sum(t["dur_s"] for t in chosen_takes), 3),
                        "total_dur_s": round(sum(t["dur_s"] for t in chosen_takes), 2)}}
(OUT / "s2_unified_pauses.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("\nCHOSEN TOTAL:", out["chosen_total"])
print("SENSITIVITY:", json.dumps(sens, indent=1))
print("LEGACY -38 dBFS:", json.dumps(old_tts_summary, indent=1))
