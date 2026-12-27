#!/usr/bin/env python3
"""Exploratory retry draws (same anchor/style/params, seed 1203) for 5 slow/failing lines.

Budget-limited (5 retries; total calls 15). Writes out/retry/L*_s1203.wav + gen_retry_log.json.
"""
import hashlib, importlib.util, json, os, sys, time
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("PYTHONUTF8", "1")
os.environ.setdefault("PYTHONIOENCODING", "utf-8")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

STUDY = Path(r"C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-24-reference-study")
PILOT = Path(r"C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot")
OUT = PILOT / "out"
RETRY = OUT / "retry"
RETRY.mkdir(parents=True, exist_ok=True)
ANCHOR = STUDY / "data" / "pilot_s8" / "anchors" / "anchor_proxy_splice_L2t1_L4t1.wav"
LEAN = STUDY / "scripts" / "s8_lean_load.py"

SEED = 1203
STYLE = "calm, conversational"
RETRY_LINES = ["L2", "L4", "L5", "L7", "L9"]

T0 = time.time()
log_path = RETRY / "gen_retry_log.json"


def log(*a):
    print(f"[retry {time.time() - T0:6.1f}s]", *a, flush=True)


def seed_all(seed):
    import torch
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def main():
    import numpy as np
    import soundfile as sf
    import torch

    base = json.loads((OUT / "gen_log.json").read_text(encoding="utf-8"))["gens"]
    rec = {"condition": {"anchor": str(ANCHOR), "style": STYLE, "seed": SEED, "lines": RETRY_LINES,
                          "note": "exploratory targeted retries inside 15-call budget; seed mixed across lines (not protocol-compliant session)"},
           "gens": {}, "errors": {}}

    def save():
        rec["elapsed_s"] = round(time.time() - T0, 1)
        log_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")

    save()
    torch.set_num_threads(os.cpu_count() or 4)
    spec = importlib.util.spec_from_file_location("s8_lean_load", str(LEAN))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    tload = time.time()
    try:
        model, lean_info = mod.load_voxcpm_lean("openbmb/VoxCPM2", device="cuda", optimize=False, log=lambda *a, **k: log(*a))
    except Exception as e:
        rec["errors"]["load"] = repr(e)
        save()
        log("ERROR load", repr(e))
        return 3
    rec["load_seconds"] = round(time.time() - tload, 1)
    save()
    log("loaded in", rec["load_seconds"], "s; model threads", torch.get_num_threads(), "cuda", torch.cuda.is_available())
    sr = int(model.tts_model.sample_rate)

    for name in RETRY_LINES:
        text = base[name]["text"]
        spoken = f"({STYLE}) {text}"
        try:
            seed_all(SEED)
            t = time.time()
            wav = model.generate(
                text=spoken, reference_wav_path=str(ANCHOR), cfg_value=2.0,
                inference_timesteps=20, normalize=True, denoise=False,
                retry_badcase=True, retry_badcase_max_times=3,
                retry_badcase_ratio_threshold=8.0,
            )
            dt = time.time() - t
            wav = np.asarray(wav, dtype=np.float32).reshape(-1)
            path = RETRY / f"{name}_s{SEED}.wav"
            sf.write(path, wav, sr)
            rec["gens"][name] = {
                "line": name, "text": text, "style": STYLE, "seed": SEED,
                "gen_seconds": round(dt, 2), "sr": sr, "samples": int(len(wav)),
                "audio_seconds": round(len(wav) / sr, 3),
                "sha256_16": hashlib.sha256(np.ascontiguousarray(wav).tobytes()).hexdigest()[:16],
                "path": str(path),
            }
            save()
            log(f"GEN {name} seed {SEED}: {rec['gens'][name]['audio_seconds']}s in {dt:.1f}s")
        except Exception as e:
            rec["errors"][name] = repr(e)
            save()
            log("ERROR", name, repr(e))
            return 4
    rec["elapsed_s"] = round(time.time() - T0, 1)
    rec["vram_peak_mb"] = round(torch.cuda.max_memory_allocated(0) / 1e6, 1)
    save()
    log("done", rec["elapsed_s"], "errors", rec["errors"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
