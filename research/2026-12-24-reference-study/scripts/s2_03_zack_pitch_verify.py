#!/usr/bin/env python3
"""S2: independent pitch verification on re-downloaded Zack audio (pyin vs YIN,
full range 65-350 vs male-restricted 55-200) + sentence-final contours computed
on the real audio timeline using stored Whisper word timings. Also flags
clips whose stored pyin f0 may be octave-doubled."""
import json, math, re, sys, time, warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
AUD = ROOT / "data" / "analysis" / "s2_audio_wav"
OUT = ROOT / "data" / "analysis"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

NUM_WORDS = set("""zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen
fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred
thousand million billion trillion percent dollars dollar cents half twice double dozen pair couple""".split())


def st(a, b):
    if not a or not b or a <= 0 or b <= 0:
        return None
    return 12.0 * math.log2(a / b)


def fstats(f0, mask=None):
    v = f0 if mask is None else f0[mask]
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    if len(v) == 0:
        return None
    med = float(np.median(v))
    p10, p90 = float(np.percentile(v, 10)), float(np.percentile(v, 90))
    return {"f0_median_hz": round(med, 1), "f0_p10_hz": round(p10, 1), "f0_p90_hz": round(p90, 1),
            "f0_range_st": round(st(p90, p10), 2), "f0_std_st": round(float(np.std(12 * np.log2(v / med))), 2),
            "n": int(len(v))}


def sentence_end(tok):
    return bool(re.search(r"[.!?][\"')\]]?$", tok))


def split_sentences(wt):
    sents, cur = [], []
    for i, w in enumerate(wt):
        cur.append(i)
        if sentence_end(w["word"]):
            sents.append(cur)
            cur = []
    if cur:
        sents.append(cur)
    return sents


def classify(text):
    t = text.strip()
    if t.endswith("?"):
        return "question"
    low = [re.sub(r"^[^A-Za-z0-9']+|[^A-Za-z0-9']+$", "", x).lower() for x in t.split()]
    if re.search(r"\d", t) or any(c in NUM_WORDS for c in low):
        return "number"
    return "statement"


def work(vid):
    import librosa
    p = next(AUD.glob(f"{vid}.wav"))
    y, sr = librosa.load(str(p), sr=16000, mono=True)
    dur = len(y) / sr
    yt, idx = librosa.effects.trim(y, top_db=35)
    t0 = idx[0] / sr
    r = {"id": vid, "audio_dur_s": round(dur, 2), "trimmed_dur_s": round(len(yt) / sr, 2)}
    f0a, va, pa = librosa.pyin(yt, fmin=65, fmax=350, sr=sr, frame_length=2048, hop_length=512)
    r["pyin_65_350"] = fstats(f0a)
    f0b, vb, pb = librosa.pyin(yt, fmin=55, fmax=200, sr=sr, frame_length=2048, hop_length=512)
    r["pyin_55_200"] = fstats(f0b)
    f0c = librosa.yin(yt, fmin=65, fmax=350, sr=sr, frame_length=2048, hop_length=512)
    f0d = librosa.yin(yt, fmin=55, fmax=200, sr=sr, frame_length=2048, hop_length=512)
    m = min(len(f0a), len(f0c), len(f0d))
    vmask = ~np.isnan(f0a[:m])
    r["yin_65_350_voicedmask"] = fstats(f0c[:m], vmask)
    r["yin_55_200_voicedmask"] = fstats(f0d[:m], vmask)
    if vmask.any():
        ratio = f0c[:m][vmask] / np.maximum(f0a[:m][vmask], 1e-6)
        r["yin_over_pyin_ratio_med"] = round(float(np.median(ratio)), 3)
        r["share_yin_half_of_pyin"] = round(float(np.mean(np.abs(ratio - 0.5) < 0.12)), 3)
        r["share_yin_double_of_pyin"] = round(float(np.mean(np.abs(ratio - 2.0) < 0.25)), 3)
    # sentence contours on real audio timeline
    rec = json.loads((ROOT / "data" / "zack" / f"{vid}.json").read_text(encoding="utf-8"))
    wt = rec["audio"]["word_timings"]
    ft = np.arange(len(f0a)) * 512.0 / sr + t0
    r["voiced_frames_pct"] = round(100.0 * float(np.mean(vmask)), 1)
    sents = []
    for si, wi in enumerate(split_sentences(wt)):
        words = [wt[i]["word"] for i in wi]
        text = " ".join(words)
        s0, s1 = wt[wi[0]]["start"], wt[wi[-1]]["end"]
        last = wt[wi[-1]]
        def vals(a, b):
            mm = (~np.isnan(f0a)) & (ft >= a) & (ft <= b)
            return f0a[mm]
        sv = vals(s0, s1)
        body = vals(s0, max(s0, last["start"] - 0.02))
        lv = vals(last["start"], last["end"])
        k = max(1, int(len(sv) * 0.25))
        dlw = st(float(np.median(lv)), float(np.median(body))) if (len(lv) >= 1 and len(body) >= 2) else None
        d25 = st(float(np.median(sv[-k:])), float(np.median(sv[:-k]))) if len(sv) > k else None
        wdurs = [wt[i]["dur"] for i in wi]
        sents.append({"id": vid, "sent_idx": si, "text": text, "type": classify(text), "n_words": len(wi),
                      "start": round(s0, 2), "end": round(s1, 2),
                      "end_delta_lastword_st": round(dlw, 2) if dlw is not None else None,
                      "end_delta_25_st": round(d25, 2) if d25 is not None else None,
                      "final_word_lengthening": round(last["dur"] / float(np.mean(wdurs)), 2) if wdurs else None,
                      "sentence_wps": round(len(wi) / max(s1 - s0, 1e-3), 2),
                      "gap_after_s": round(wt[wi[-1] + 1]["start"] - wt[wi[-1]]["end"], 3) if wi[-1] + 1 < len(wt) else None,
                      "f0_med_hz": round(float(np.median(sv)), 1) if len(sv) >= 3 else None})
    r["sentences"] = sents
    return r


def main():
    ids = sorted(p.stem for p in (ROOT / "data" / "zack").glob("*.json"))
    have = sorted(p.stem for p in AUD.glob("*.wav"))
    todo = [v for v in have if v != "fRB508Qj3eQ"]
    print(f"{len(todo)} audio files to analyze", flush=True)
    res = []
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(work, v): v for v in todo}
        for i, f in enumerate(as_completed(futs), 1):
            v = futs[f]
            try:
                r = f.result()
                res.append(r)
                A = (r.get("pyin_65_350") or {}).get("f0_median_hz")
                B = (r.get("pyin_55_200") or {}).get("f0_median_hz")
                C = (r.get("yin_65_350_voicedmask") or {}).get("f0_median_hz")
                D = (r.get("yin_55_200_voicedmask") or {}).get("f0_median_hz")
                print(f"[{i}/{len(todo)}] {v} pyin350 {A} pyin200 {B} yin350 {C} yin200 {D} voiced {r.get('voiced_frames_pct')}% ({round(time.time()-t0)}s)", flush=True)
            except Exception as e:
                print(f"[{i}/{len(todo)}] {v} ERROR {type(e).__name__}: {e}", flush=True)
            (OUT / "s2_zack_pitch_verify.partial.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "s2_zack_pitch_verify.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("done", round(time.time() - t0, 1), "s", flush=True)


if __name__ == "__main__":
    main()
