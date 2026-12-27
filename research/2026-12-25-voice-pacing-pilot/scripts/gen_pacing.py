#!/usr/bin/env python3
"""Voice pacing pilot: 10 lines of the 05 §4.7 draft, one take each.

Condition: proxy splice anchor + neutral style "(calm, conversational)",
reference-only cloning (s8 pilot C/G condition), seed 1103 per line,
cfg 2.0, timesteps 20, normalize True, denoise False, retry True (3, ratio 8.0).
Writes wavs to <pilot>/out/L1.wav..L10.wav and metadata to <pilot>/out/gen_log.json.
Read-only outside the pilot dir.
"""
import contextlib, hashlib, importlib.util, json, os, sys, time
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("PYTHONUTF8", "1")
os.environ.setdefault("PYTHONIOENCODING", "utf-8")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

STUDY = Path(r"C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-24-reference-study")
PILOT = Path(r"C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot")
OUT = PILOT / "out"
OUT.mkdir(parents=True, exist_ok=True)
ANCHOR = STUDY / "data" / "pilot_s8" / "anchors" / "anchor_proxy_splice_L2t1_L4t1.wav"
LEAN = STUDY / "scripts" / "s8_lean_load.py"

SEED = 1103
STYLE = "calm, conversational"
CFG = 2.0
TIMESTEPS = 20

LINES = [
    ("L1", "Your power bill is rising, and AI is part of why."),
    ("L2", "AI data centers use enormous power, paying for it."),
    ("L3", "So why does yours go up?"),
    ("L4", "Because the grid stays ready, pays power plants to sit ready and spreads costs across the grid, including your bill."),
    ("L5", "PJM's reserve power cost twenty-nine dollars a megawatt-day for the year starting June 2024."),
    ("L6", "But the latest auction capped at three hundred thirty-seven dollars, eighty-three cents a megawatt-day."),
    ("L7", "PJM's independent monitor estimates data centers added twenty-nine point four billion dollars to capacity costs."),
    ("L8", "Then a law made new data centers pay for their own grid upgrades."),
    ("L9", "Existing bill costs stay there."),
    ("L10", "AI isn't the only reason your bill is rising, but it's part of it now, and you're paying for it monthly."),
]

T0 = time.time()
log_path = OUT / "gen_log.json"


def log(*a):
    print(f"[pacing {time.time() - T0:6.1f}s]", *a, flush=True)


def seed_all(seed):
    import torch
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def sha(a):
    import numpy as np
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()[:16]


def main():
    import numpy as np
    import soundfile as sf
    import torch

    rec = {
        "condition": {
            "anchor": str(ANCHOR), "anchor_name": ANCHOR.name, "style": STYLE,
            "mode": "reference-only cloning via VoxCPM.generate(reference_wav_path=)",
            "calls": "one take per line", "seed": SEED, "cfg_value": CFG,
            "inference_timesteps": TIMESTEPS, "normalize": True, "denoise": False,
            "retry_badcase": True, "retry_badcase_max_times": 3,
            "retry_badcase_ratio_threshold": 8.0,
            "anchor_exists": ANCHOR.exists(),
        },
        "gens": {}, "errors": {}, "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }

    def save():
        rec["elapsed_s"] = round(time.time() - T0, 1)
        log_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")

    save()
    if not ANCHOR.exists():
        rec["errors"]["anchor_missing"] = str(ANCHOR)
        save()
        log("ERROR anchor missing:", ANCHOR)
        return 2

    log("torch", torch.__version__, "cuda", torch.cuda.is_available(),
        "device", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu")
    torch.set_num_threads(os.cpu_count() or 4)
    from voxcpm.utils.text_normalize import TextNormalizer

    spec = importlib.util.spec_from_file_location("s8_lean_load", str(LEAN))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tload = time.time()
    try:
        model, lean_info = mod.load_voxcpm_lean("openbmb/VoxCPM2", device=device, optimize=False, log=lambda *a, **k: log(*a))
    except Exception as e:
        rec["errors"]["load"] = repr(e)
        save()
        log("ERROR model load:", repr(e))
        return 3
    rec["load_seconds"] = round(time.time() - tload, 1)
    rec["lean_info"] = lean_info
    rec["vram_alloc_after_load_mb"] = round(torch.cuda.memory_allocated(0) / 1e6, 1) if torch.cuda.is_available() else None
    save()
    log("loaded in", rec["load_seconds"], "s")

    sr = int(model.tts_model.sample_rate)
    rec["sample_rate"] = sr
    normalizer = TextNormalizer()

    for name, text in LINES:
        spoken = f"({STYLE}) {text}"
        try:
            seed_all(SEED)
            t = time.time()
            wav = model.generate(
                text=spoken, reference_wav_path=str(ANCHOR), cfg_value=CFG,
                inference_timesteps=TIMESTEPS, normalize=True, denoise=False,
                retry_badcase=True, retry_badcase_max_times=3,
                retry_badcase_ratio_threshold=8.0,
            )
            dt = time.time() - t
            wav = np.asarray(wav, dtype=np.float32).reshape(-1)
            path = OUT / f"{name}.wav"
            sf.write(path, wav, sr)
            item = {
                "line": name, "text": text, "style": STYLE, "spoken_text": spoken,
                "normalized_text": normalizer.normalize(spoken), "seed": SEED,
                "anchor": ANCHOR.name, "gen_seconds": round(dt, 2), "sr": sr,
                "samples": int(len(wav)), "audio_seconds": round(len(wav) / sr, 3),
                "sha256_16": sha(wav), "path": str(path),
                "vram_peak_mb_so_far": round(torch.cuda.max_memory_allocated(0) / 1e6, 1) if torch.cuda.is_available() else None,
            }
            rec["gens"][name] = item
            save()
            log(f"GEN {name}: {item['audio_seconds']}s audio in {dt:.1f}s | {text[:60]}")
        except Exception as e:
            rec["errors"][name] = repr(e)
            save()
            log("ERROR generating", name, repr(e))
            return 4

    rec["elapsed_s"] = round(time.time() - T0, 1)
    rec["vram_peak_mb"] = round(torch.cuda.max_memory_allocated(0) / 1e6, 1) if torch.cuda.is_available() else None
    save()
    log("done; errors:", rec["errors"], "elapsed", rec["elapsed_s"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
