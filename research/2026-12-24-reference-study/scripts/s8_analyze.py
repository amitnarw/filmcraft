#!/usr/bin/env python3
"""S8: measure pilot outputs (pyin, wps, rms, pauses, ASR small.en, ending delta,
number emphasis) and write data/analysis/s8_pilot_metrics.json + table."""
import json, math, re, sys, difflib, warnings
from pathlib import Path
# avoid scripts/coverage.py shadowing the coverage package numba imports
sys.path = [p for p in sys.path if not p.replace("\\", "/").rstrip("/").endswith("/scripts")]
import numpy as np
import librosa

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
PILOT = ROOT / "data" / "pilot_s8" / "pilot"
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

raw = json.loads((OUT / "s8_pilot_raw.json").read_text(encoding="utf-8"))
gens = raw.get("gens", {})
cal = json.loads((OUT / "s8_calibration.json").read_text(encoding="utf-8"))
anchors = json.loads((OUT / "s8_anchors.json").read_text(encoding="utf-8"))
target = {
    "f0_median_hz": (125.91, 154.2, 175.35),
    "f0_range_st": (13.82, 15.57, 18.40),
    "f0_std_st": (5.40, 5.96, 6.98),
    "wps": (2.67, 2.84, 3.10),
    "rms_dynamic_db": (12.59, 14.20, 16.47),
    "pause_max_s": (0.44, 0.57, 0.72),
    "matched_f0_median_hz": (121.58, 149.3, 200.16),
    "matched_range_st": (7.83, 12.62, 16.11),
    "matched_std_st": (3.80, 5.19, 6.28),
}

NUM_WORDS = set("""zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen
fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred
thousand million billion trillion dollars dollar cents cent percent megawatt-day megawatt day""".split())
NUM_WORDS.discard("megawatt-day")


def norm_tokens(t):
    return re.sub(r"[^a-z0-9' ]+", " ", t.lower()).split()


def measure(y, sr=16000):
    """Same estimator as scripts/analyze_our_voice.py (+ voiced%, mean vprob)."""
    y = np.asarray(y, dtype=np.float32)
    dur = len(y) / sr
    if np.max(np.abs(y)) <= 0:
        return {"dur_s": round(dur, 2), "f0_median_hz": None}
    yt, idx = librosa.effects.trim(y, top_db=35)
    t0 = idx[0] / sr
    f0, vflag, vprob = librosa.pyin(yt, fmin=65, fmax=350, sr=sr, frame_length=2048, hop_length=512)
    v = ~np.isnan(f0)
    voiced = f0[v]
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0]
    rms_db = 20 * np.log10(np.maximum(rms, 1e-6))
    speech = rms_db[rms_db > (np.percentile(rms_db, 90) - 30)]
    thr = np.median(speech) - 22 if len(speech) else -40
    quiet = rms_db < thr
    pauses, run_start = [], None
    hop_s = 256.0 / sr
    for i, q in enumerate(quiet):
        if q and run_start is None:
            run_start = i
        if (not q or i == len(quiet) - 1) and run_start is not None:
            d = (i - run_start) * hop_s
            if d >= 0.15:
                pauses.append(round(d, 2))
            run_start = None
    if pauses:
        pauses = pauses[1:-1] if len(pauses) > 2 else []
    # unified audit-style energy pause detector: below speech median -25 dB, >=0.18 s, inside active span
    speech_med = float(np.median(speech)) if len(speech) else -40.0
    low = rms_db < (speech_med - 25.0)
    active = np.where(~low)[0]
    p25 = []
    if len(active) > 2:
        a, b = int(active[0]), int(active[-1])
        i = a
        while i <= b:
            if low[i]:
                j = i
                while j <= b and low[j]:
                    j += 1
                d = (j - i) * hop_s
                if d >= 0.18:
                    p25.append(round(d, 2))
                i = j
            else:
                i += 1
    med = float(np.median(voiced)) if len(voiced) else None
    p10 = float(np.percentile(voiced, 10)) if len(voiced) else None
    p90 = float(np.percentile(voiced, 90)) if len(voiced) else None
    return {
        "dur_s": round(dur, 3), "trimmed_s": round(len(yt) / sr, 3), "trim_t0_s": round(t0, 3),
        "f0_median_hz": round(med, 1) if med else None,
        "f0_p10_hz": round(p10, 1) if p10 else None, "f0_p90_hz": round(p90, 1) if p90 else None,
        "f0_range_st": round(float(12 * math.log2(p90 / p10)), 2) if p10 else None,
        "f0_std_st": round(float(np.std(12 * np.log2(voiced / med))), 2) if med else None,
        "voiced_pct": round(100.0 * float(v.mean()), 1) if len(v) else 0.0,
        "mean_vprob": round(float(np.nanmean(vprob)), 3) if vprob is not None and len(vprob) else 0.0,
        "rms_dynamic_db": round(float(np.percentile(speech, 90) - np.percentile(speech, 10)), 1) if len(speech) else None,
        "rms_dbfs": round(float(20 * np.log10(max(np.sqrt(np.mean(y * y)), 1e-9))), 1),
        "old_pauses_s": pauses, "old_pause_count": len(pauses),
        "old_pause_rate_per_s": round(len(pauses) / max(dur, 1e-3), 3),
        "old_pause_max_s": max(pauses) if pauses else 0.0,
        "unified_pauses_s": p25, "unified_pause_count": len(p25),
        "unified_pause_rate_per_s": round(len(p25) / max(dur, 1e-3), 3),
        "unified_pause_rate_per_speech_s": round(len(p25) / max(len(yt) / sr, 1e-3), 3),
        "unified_pause_max_s": max(p25) if p25 else 0.0,
    }


def band_flags(m):
    fl = {}
    for k, (lo, med, hi) in target.items():
        v = m.get(k)
        if v is None:
            fl[k] = None
        else:
            fl[k] = {"in_p10_p90": bool(lo <= v <= hi), "delta_st_vs_med": (round(12 * math.log2(v / med), 2) if k.startswith("f0_median") else None)}
    return fl


from faster_whisper import WhisperModel
log = lambda *a: print(*a, flush=True)
log("loading faster-whisper small.en ...")
asr_model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)


def asr_with_words(path):
    segs, info = asr_model.transcribe(str(path), beam_size=5, word_timestamps=True, vad_filter=False)
    text_parts, words = [], []
    for s in segs:
        text_parts.append(s.text.strip())
        for w in (s.words or []):
            words.append({"word": w.word.strip(), "start": float(w.start), "end": float(w.end)})
    return " ".join(text_parts).strip(), words


def f0_word_feats(ypath):
    y, sr = librosa.load(str(ypath), sr=16000, mono=True)
    f0, vf, vp = librosa.pyin(y, fmin=65, fmax=350, sr=sr, frame_length=2048, hop_length=512)
    times = np.arange(len(f0)) * 512.0 / sr
    return y, sr, f0, times


def word_end_contours(f0, times, words):
    """Group ASR words into sentences by sentence-final punctuation in word text."""
    sents, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[.!?][\"')\]]?$", w["word"]):
            sents.append(cur)
            cur = []
    if cur:
        sents.append(cur)
    out = []
    for sent in sents:
        if len(sent) < 2:
            continue
        all_w = []
        for w in sent:
            m = (times >= w["start"]) & (times < w["end"]) & ~np.isnan(f0)
            all_w.append((w["word"], f0[m]))
        last = all_w[-1][1]
        body = np.concatenate([a[1] for a in all_w[:-1]]) if len(all_w) > 1 else np.array([])
        body = body[~np.isnan(body)]
        last = last[~np.isnan(last)]
        if len(last) < 1 or len(body) < 3:
            continue
        out.append({"last_word": sent[-1]["word"], "last_word_med_hz": round(float(np.median(last)), 1),
                    "body_med_hz": round(float(np.median(body)), 1),
                    "delta_st": round(float(12 * math.log2(np.median(last) / np.median(body))), 2)})
    return out


def number_emphasis(f0, times, words, clip_med):
    toks = []
    for w in words:
        raw_w = w["word"]
        clean = re.sub(r"^[^A-Za-z0-9]+|[^A-Za-z0-9]+$", "", raw_w).lower()
        if not clean:
            continue
        is_num = bool(re.search(r"\d", raw_w)) or clean in NUM_WORDS
        if not is_num:
            continue
        m = (times >= w["start"]) & (times < w["end"]) & ~np.isnan(f0)
        if m.sum() < 1:
            continue
        med = float(np.median(f0[m]))
        toks.append({"word": raw_w, "dur_s": round(w["end"] - w["start"], 3),
                     "f0_med_hz": round(med, 1),
                     "delta_st_vs_clip_med": round(float(12 * math.log2(med / clip_med)), 2) if clip_med else None})
    return toks


# ---------------- run over pilot files ----------------
metrics = {}
load_meta = json.loads((OUT / "s8_pilot_raw.json").read_text(encoding="utf-8")).get("gens", {})
order = ["A_old_oldstyle_s1103", "A_old_oldstyle_s1103_repeat", "B_old_neutral_s1103", "C_clean_neutral_s1103",
         "D_old_nostyle_s1103", "H_cache_L1_neutral_s1103", "J_chain_chunk1", "J_chain_chunk2", "J_chain_concat",
         "K_ultimate_ref_cont_proxy_s1103", "E_old_oldstyle_L7_s1103", "F_old_neutral_L7_s1103",
         "G_clean_neutral_L7_s1103", "I_cache_reuse_L7_neutral_s1103"]
seen = set()
for name in order + sorted(p.stem for p in PILOT.glob("*.wav")):
    if name in seen or not (PILOT / f"{name}.wav").exists():
        continue
    seen.add(name)
    p = PILOT / f"{name}.wav"
    meta = load_meta.get(name, {})
    y16, sr = librosa.load(str(p), sr=16000, mono=True)
    m = measure(y16)
    text = meta.get("text") or ("Your power bill is going up. AI is part of why." if "J_chain_concat" in name else "")
    if "J_chain_chunk" in name:
        text = "Your power bill is going up." if name.endswith("chunk1") else "AI is part of why."
    nw = len(norm_tokens(text))
    m["wps"] = round(nw / max(m["trimmed_s"], 1e-3), 2) if m.get("trimmed_s") else None
    m["words"] = nw
    m["text"] = text
    m["style"] = meta.get("style")
    m["anchor"] = meta.get("anchor") or meta.get("anchor_path")
    m["seed"] = meta.get("seed")
    m["gen_seconds"] = meta.get("gen_seconds")
    m["band_flags"] = band_flags(m)
    # ASR
    try:
        hyp, words = asr_with_words(p)
        sm = difflib.SequenceMatcher(None, norm_tokens(text), norm_tokens(hyp))
        m["asr"] = hyp
        m["asr_word_similarity"] = round(sm.ratio(), 3)
        m["asr_exact_word_match"] = bool(norm_tokens(text) == norm_tokens(hyp))
        try:
            _, _, f0, times = f0_word_feats(p)
            m["asr_end_contours"] = word_end_contours(f0, times, words)
            if m.get("f0_median_hz"):
                m["asr_number_tokens"] = number_emphasis(f0, times, words, m["f0_median_hz"])
        except Exception as e:
            m["asr_word_feat_error"] = repr(e)
    except Exception as e:
        m["asr_error"] = repr(e)
    metrics[name] = m
    log(f"{name:36s} dur {m['dur_s']:5.2f}s wps {str(m['wps']):>4} f0 {str(m['f0_median_hz']):>6} Hz range {str(m['f0_range_st']):>5} std {str(m['f0_std_st']):>4} voiced {m['voiced_pct']:5.1f}% vprob {m['mean_vprob']:.3f} dyn {str(m['rms_dynamic_db']):>5} ASR_sim {m.get('asr_word_similarity')} | {m.get('asr','')[:90]}")

# determinism spectral/embedding proxy between A1/A2 and A1 oldtrim vs stored old take
def mfcc_cos(p1, p2):
    y1, sr = librosa.load(str(p1), sr=16000, mono=True)
    y2, _ = librosa.load(str(p2), sr=16000, mono=True)
    m1 = librosa.feature.mfcc(y=y1, sr=sr, n_mfcc=13)
    m2 = librosa.feature.mfcc(y=y2, sr=sr, n_mfcc=13)
    return float(np.mean(np.abs(m1.mean(axis=1) - m2.mean(axis=1)))), float(np.mean(m1.mean(axis=1) * m2.mean(axis=1) / (np.linalg.norm(m1.mean(axis=1)) * np.linalg.norm(m2.mean(axis=1)) + 1e-9)))


det = raw.get("comparisons", {})
det_extra = {}
for a, b in [("A_old_oldstyle_s1103", "A_old_oldstyle_s1103_repeat"), ("B_old_neutral_s1103", "H_cache_L1_neutral_s1103"),
             ("F_old_neutral_L7_s1103", "I_cache_reuse_L7_neutral_s1103")]:
    if (PILOT / f"{a}.wav").exists() and (PILOT / f"{b}.wav").exists():
        det_extra[f"{a}_vs_{b}"] = {"mfcc_mean_abs_diff": round(mfcc_cos(PILOT / f"{a}.wav", PILOT / f"{b}.wav")[0], 4),
                                    "mfcc_mean_cos": round(mfcc_cos(PILOT / f"{a}.wav", PILOT / f"{b}.wav")[1], 4)}
# compare trimmed A1 with stored old take metadata
stored = PB / "public" / "voice" / "takes" / "L1_t3_s1103.wav"
if stored.exists() and (PILOT / "A_old_oldstyle_s1103.wav").exists():
    det_extra["A1_vs_stored_old_L1_t3_mfcc"] = {"mfcc_mean_abs_diff": round(mfcc_cos(PILOT / "A_old_oldstyle_s1103.wav", stored)[0], 4)}

out = {"metrics": metrics, "determinism": {**det, **det_extra}, "targets_2026": target,
       "anchors": anchors}
(OUT / "s8_pilot_metrics.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
log("\nwrote s8_pilot_metrics.json")
