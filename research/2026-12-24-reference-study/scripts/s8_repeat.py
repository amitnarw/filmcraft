#!/usr/bin/env python3
"""S8: fresh-process repeat of B_old_neutral_s1103 (seed 1103) twice, plus tokenizer probe.
Compares fresh runs with each other and with the pilot-process B output."""
import json, sys, time, os, importlib.util, contextlib
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path = [p for p in sys.path if not p.replace("\\", "/").rstrip("/").endswith("/scripts")]
import numpy as np
import torch
import soundfile as sf

os.environ.setdefault("HF_HUB_OFFLINE", "1")
OUT = ROOT / "data" / "analysis"
PILOT = ROOT / "data" / "pilot_s8" / "pilot"
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
REF = PB / "public" / "voice" / "references" / "narrator-discovery" / "reference.wav"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
spec = importlib.util.spec_from_file_location("s8_lean_load", str(ROOT / "scripts" / "s8_lean_load.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

L1 = "Your power bill is going up. AI is part of why."
SPOKEN = "(calm, conversational) " + L1
model, info = m.load_voxcpm_lean("openbmb/VoxCPM2", device="cuda", optimize=False, log=lambda *a, **k: print(*a, flush=True))
ttm = model.tts_model
sr = int(ttm.sample_rate)

# tokenizer probe using actual tts_model.text_tokenizer (same object used in generation)
tok = ttm.text_tokenizer
try:
    ids_plain = list(tok(L1))
    ids_styled = list(tok(SPOKEN))
    probe = {"n_tokens_plain": len(ids_plain), "n_tokens_styled": len(ids_styled),
             "n_prefix_tokens": len(ids_styled) - len(ids_plain),
             "paren_token_ids": [list(tok("(")), list(tok(")"))],
             "style_is_plain_text_prefix": True,
             "first_styled_ids": ids_styled[:12]}
except Exception as e:
    probe = {"error": repr(e)}
print("tokenizer probe:", probe, flush=True)


def sha(a):
    import hashlib
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()[:16]


def cmp(a, b):
    a = np.asarray(a).reshape(-1).astype(np.float64); b = np.asarray(b).reshape(-1).astype(np.float64)
    n = min(len(a), len(b)); d = a[:n] - b[:n]
    return {"len_a": int(len(a)), "len_b": int(len(b)),
            "exact_equal": bool(len(a) == len(b) and np.array_equal(a, b)),
            "max_abs_diff": float(np.max(np.abs(d))), "rms_diff": float(np.sqrt(np.mean(d * d))),
            "corr": float(np.corrcoef(a[:n], b[:n])[0, 1])}


def gen(name, seed=1103):
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    t = time.time()
    wav = model.generate(text=SPOKEN, reference_wav_path=str(REF), cfg_value=2.0, inference_timesteps=20,
                         normalize=True, denoise=False, retry_badcase=True, retry_badcase_max_times=3,
                         retry_badcase_ratio_threshold=8.0)
    dt = time.time() - t
    wav = np.asarray(wav, dtype=np.float32).reshape(-1)
    p = PILOT / f"{name}.wav"
    sf.write(p, wav, sr)
    print(f"GEN {name}: {len(wav) / sr:.3f}s in {dt:.1f}s sha {sha(wav)}", flush=True)
    return wav


w1 = gen("B_fresh_run1_s1103")
w2 = gen("B_fresh_run2_s1103")
b_old, _ = sf.read(str(PILOT / "B_old_neutral_s1103.wav"))
b_old = b_old.reshape(-1)
out = {"tokenizer_probe": probe, "loader": info,
       "fresh1_vs_fresh2": cmp(w1, w2), "fresh1_vs_pilotB": cmp(w1, b_old), "fresh2_vs_pilotB": cmp(w2, b_old),
       "sha": {"fresh1": sha(w1), "fresh2": sha(w2)}}
print(json.dumps(out, indent=1), flush=True)
(OUT / "s8_repeat_check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
