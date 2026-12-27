import json, time, sys, os
from faster_whisper import WhisperModel

BASE = r"C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-caption-alignment"
WAV = r"C:\Users\Narwal\Desktop\projects\remotion\power-bill-v2-audio\out\voice-trimmed.wav"
METRICS = r"C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot\out\metrics.json"

m = json.load(open(METRICS, encoding="utf-8"))
sents = [m["rows"]["L%d" % i]["text"] for i in range(1, 11)]
prompt = " ".join(sents)

t0 = time.time()
model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
t_load = time.time() - t0
print("load_s", round(t_load, 2), flush=True)

def decode(use_prompt=True, beam=5):
    t1 = time.time()
    segments, info = model.transcribe(
        WAV,
        language="en",
        beam_size=beam,
        word_timestamps=True,
        initial_prompt=prompt if use_prompt else None,
        vad_filter=False,
        condition_on_previous_text=False,
        temperature=0.0,
    )
    segs = []
    for s in segments:
        segs.append({
            "id": s.id, "start": s.start, "end": s.end, "text": s.text,
            "avg_logprob": s.avg_logprob, "no_speech_prob": s.no_speech_prob,
            "words": [{"word": w.word, "start": w.start, "end": w.end, "probability": w.probability} for w in (s.words or [])],
        })
    return segs, info, time.time() - t1

segs, info, t_dec = decode(True)
out = {
    "model": "small.en", "device": "cpu", "compute_type": "int8",
    "beam_size": 5, "language": "en", "vad_filter": False,
    "condition_on_previous_text": False, "temperature": 0.0,
    "initial_prompt": prompt,
    "load_seconds": round(t_load, 2), "decode_seconds": round(t_dec, 2),
    "audio_duration": info.duration, "language_probability": info.language_probability,
    "segments": segs,
}
json.dump(out, open(os.path.join(BASE, "asr-small-en.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
allw = [w for s in segs for w in s["words"]]
print("segments", len(segs), "words", len(allw), "decode_s", round(t_dec, 2), flush=True)
print("TEXT:", " ".join(s["text"].strip() for s in segs), flush=True)
