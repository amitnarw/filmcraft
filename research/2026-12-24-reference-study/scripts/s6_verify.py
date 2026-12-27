#!/usr/bin/env python3
"""S6: listen-proxy verification that the downloaded track is the original
English narration: transcribe the first ~12 s with faster-whisper small.en and
compare token sequence to the stored transcript for the same time window (WER).
Writes data/analysis/s6_verify.json."""
import json, re, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
WAV = ROOT / "data" / "raw_s6" / "wav"
OUT = ROOT / "data" / "analysis" / "s6_verify.json"


def norm(t):
    return re.findall(r"[a-z0-9']+", t.lower().replace("\u2019", "'"))


def wer(ref, hyp):
    # edit distance
    n, m = len(ref), len(hyp)
    d = np.zeros((n + 1, m + 1), dtype=int)
    d[:, 0] = np.arange(n + 1)
    d[0, :] = np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1,
                          d[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1]))
    return int(d[n, m])


def main():
    from faster_whisper import WhisperModel
    model = WhisperModel("small.en", device="cpu", compute_type="int8")
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for wav in sorted(WAV.glob("*.wav")):
        vid = wav.stem
        if vid in res and res[vid].get("hyp_n", 0) > 0:
            print("cached", vid, flush=True)
            continue
        js = json.loads((ROOT / "data" / "zack" / f"{vid}.json").read_text(encoding="utf-8"))
        dur = js["audio"]["duration_s"]
        t_end = min(12.0, dur)
        t0 = time.time()
        segs, info = model.transcribe(str(wav), language="en", beam_size=1,
                                      word_timestamps=True,
                                      condition_on_previous_text=False)
        # collect words until 12 s (transcribe full clip is slow; instead use clip_timestamps)
        # simpler: transcribe from full wav but stop after 12 s
        words = []
        for s in segs:
            for w in (s.words or []):
                if w.start <= t_end:
                    words.append((w.start, w.end, w.word))
            if s.start > t_end:
                break
        hyp = norm(" ".join(w[2] for w in words))
        ref_words = [w["word"] for w in js["audio"]["word_timings"] if w["start"] < t_end]
        ref = norm(" ".join(ref_words))
        dist = wer(ref, hyp)
        res[vid] = {
            "t_end_s": t_end,
            "ref_n": len(ref), "hyp_n": len(hyp),
            "wer": round(dist / max(1, len(ref)), 3),
            "ref_head": " ".join(ref[:14]), "hyp_head": " ".join(hyp[:14]),
            "hyp_full": " ".join(hyp), "elapsed_s": round(time.time() - t0, 1),
        }
        print(vid, "WER", res[vid]["wer"], "ref/hyp", len(ref), len(hyp),
              "|", res[vid]["hyp_head"][:80], flush=True)
        OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
