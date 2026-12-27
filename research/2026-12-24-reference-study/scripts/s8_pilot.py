#!/usr/bin/env python3
"""S8 VoxCPM2 capability pilot (single model load).

Stages: model/API info -> determinism (same seed twice) -> conditions
(a) old weak anchor + old style, (b) old anchor + neutral single style,
(c) cleaner anchor proxy + neutral style, (d) no style -> prompt-cache build/reuse,
wrapper-vs-cached equality, merge_prompt_cache chained chunking, optional combined
ref+continuation ("ultimate cloning") with anchor proxy.

Writes wavs under data/pilot_s8/pilot/ and metadata data/analysis/s8_pilot_raw.json.
Read-only on power-bill; writes only under reference-study.
"""
import contextlib, hashlib, json, os, random, sys, time, wave
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("PYTHONUTF8", "1")
os.environ.setdefault("PYTHONIOENCODING", "utf-8")
# Remove the scripts dir from sys.path: its coverage.py shadows the coverage package numba imports
sys.path = [p for p in sys.path if not p.replace("\\", "/").rstrip("/").endswith("/scripts")]
ROOT = Path(__file__).resolve().parent.parent
PILOT = ROOT / "data" / "pilot_s8" / "pilot"
PILOT.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "data" / "analysis"
ANCHORS = ROOT / "data" / "pilot_s8" / "anchors"
PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
OLD_REF = PB / "public" / "voice" / "references" / "narrator-discovery" / "reference.wav"
CLEAN_PROXY = ANCHORS / "anchor_proxy_splice_L2t1_L4t1.wav"
OLD_L1_TAKE = PB / "public" / "voice" / "takes" / "L1_t3_s1103.wav"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import numpy as np
import soundfile as sf

BUDGET_S = 13 * 60
T0 = time.time()
results = {"stages": {}, "gens": {}, "comparisons": {}, "errors": {}}
meta_path = OUT / "s8_pilot_raw.json"


def save_progress():
    results["elapsed_s"] = round(time.time() - T0, 1)
    meta_path.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")


def log(*a):
    print(f"[s8 {time.time() - T0:6.1f}s]", *a, flush=True)


@contextlib.contextmanager
def bf16_default_dtype():
    import torch
    if not torch.cuda.is_available():
        yield
        return
    prev = torch.get_default_dtype()
    torch.set_default_dtype(torch.bfloat16)
    try:
        yield
    finally:
        torch.set_default_dtype(prev)


def seed_all(seed):
    import torch
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def sha(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()[:16]


def cmp_arrays(a, b):
    a = np.asarray(a).reshape(-1).astype(np.float64)
    b = np.asarray(b).reshape(-1).astype(np.float64)
    n = min(len(a), len(b))
    out = {"len_a": int(len(a)), "len_b": int(len(b)), "exact_equal": bool(len(a) == len(b) and np.array_equal(a, b))}
    if n:
        d = a[:n] - b[:n]
        out.update({"max_abs_diff": float(np.max(np.abs(d))), "rms_diff": float(np.sqrt(np.mean(d * d))),
                    "corr": float(np.corrcoef(a[:n], b[:n])[0, 1]) if a[:n].std() > 0 and b[:n].std() > 0 else None})
    return out


# old tts_takes.trim_silence (exact copy, used to test whether new run reproduces stored old take)
def old_trim(audio, sr, keep=0.08, max_pause=0.55):
    mag = np.abs(audio.astype("float64"))
    thresh = max(mag.max() * 0.006, 1e-4)
    pad = int(keep * sr)
    pause_cap = int(max_pause * sr)
    out = []
    silence = 0
    for i, m in enumerate(mag):
        if m < thresh:
            silence += 1
            continue
        keep_n = min(silence, pause_cap if 0 < i < len(mag) - 1 else pad)
        if keep_n:
            out.append(np.zeros(max(0, keep_n)))
        out.append(audio[i:i + 1])
        silence = 0
    if silence:
        out.append(np.zeros(min(silence, pause_cap)))
    if not out:
        return audio
    trimmed = np.concatenate(out)
    return trimmed if len(trimmed) > len(audio) * 0.2 else audio


def trim35(path_a, sr):
    import librosa
    y = np.asarray(path_a, dtype=np.float32)
    if len(y) > 2000:
        try:
            yt, _ = librosa.effects.trim(y, top_db=35)
            return yt
        except Exception:
            return y
    return y


# ---------------- load model ----------------
import torch
log("torch", torch.__version__, "cuda", torch.cuda.is_available(), "device",
    torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu")
torch.set_num_threads(os.cpu_count() or 4)
from voxcpm import VoxCPM
from voxcpm.utils.text_normalize import TextNormalizer
import voxcpm
import importlib.util
_spec = importlib.util.spec_from_file_location("s8_lean_load", str(Path(__file__).resolve().parent / "s8_lean_load.py"))
_s8ll = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_s8ll)
load_voxcpm_lean = _s8ll.load_voxcpm_lean
device = "cuda" if torch.cuda.is_available() else "cpu"
tload = time.time()
model, lean_info = load_voxcpm_lean("openbmb/VoxCPM2", device=device, optimize=False, log=lambda *a, **k: log(*a))
load_s = time.time() - tload
sr = int(model.tts_model.sample_rate)
ttm = model.tts_model
info = {
    "voxcpm_version": getattr(voxcpm, "__version__", "2.0.3"),
    "voxcpm_file": str(Path(voxcpm.__file__).resolve()),
    "torch": torch.__version__,
    "cuda_available": bool(torch.cuda.is_available()),
    "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
    "vram_total_mb": int(torch.cuda.get_device_properties(0).total_memory / 1e6) if torch.cuda.is_available() else None,
    "vram_alloc_after_load_mb": round(torch.cuda.memory_allocated(0) / 1e6, 1) if torch.cuda.is_available() else None,
    "model_class": type(ttm).__name__,
    "device": str(ttm.device), "dtype": str(ttm.config.dtype),
    "sample_rate": sr, "encode_sample_rate": getattr(ttm, "_encode_sample_rate", None),
    "patch_size": int(ttm.patch_size), "chunk_size": int(getattr(ttm, "chunk_size", 0)),
    "config_max_length": int(ttm.config.max_length),
    "max_len_default_wrapper": 4096, "max_len_default_tts_model": 2000,
    "lm_token_rate_hz": 6.25,
    "load_seconds": round(load_s, 1),
    "has_wrapper_generate_with_prompt_cache": hasattr(model, "generate_with_prompt_cache"),
    "has_tts_model_build_prompt_cache": hasattr(ttm, "build_prompt_cache"),
    "has_tts_model_merge_prompt_cache": hasattr(ttm, "merge_prompt_cache"),
    "has_tts_model_generate_with_prompt_cache": hasattr(ttm, "generate_with_prompt_cache"),
    "has_tts_model_generate_streaming": hasattr(ttm, "generate_streaming"),
    "wrapper_generate_rebuilds_cache_each_call": True,
    "lean_loader": lean_info,
}
# tokenizer / style-tag handling probe
tok = ttm.text_tokenizer
L1 = "Your power bill is going up. AI is part of why."
L1_STYLE = "(calm, direct, telling you something you already suspected, slightly dry) Your power bill is going up. AI is part of why."
NEUTRAL_TAG = "(calm, conversational)"
L7 = "In PJM, reserve power cost twenty-nine dollars a megawatt-day for the year starting June twenty twenty-four."
L7_STYLE = "(flat, measured, like reading a number from a document) In PJM, reserve power cost twenty-nine dollars a megawatt-day for the year starting June twenty twenty-four."
try:
    ids_plain = tok(L1)
    ids_style = tok(L1_STYLE)
    ids_tag = tok("(")
    ids_tag2 = tok(")")
    info["tokenizer_probe"] = {
        "n_tokens_plain_L1": len(ids_plain), "n_tokens_styled_L1": len(ids_style),
        "n_tokens_style_prefix_only": len(ids_style) - len(ids_plain),
        "paren_ids": [ids_tag, ids_tag2],
        "decoded_styled": tok.decode(ids_style)[:200],
        "note": "style text is plain text tokens in the same sequence; no special style tokens/parser in package",
    }
except Exception as e:
    results["errors"]["tokenizer_probe"] = repr(e)
results["stages"]["info"] = info
log("loaded in", round(load_s, 1), "s; sr", sr, "dtype", info["dtype"], "device", info["device"])
log("tokenizer probe", info.get("tokenizer_probe"))
save_progress()

normalizer = TextNormalizer()
norm_log = {}
for t in [L1, L1_STYLE, NEUTRAL_TAG + " " + L1, L7, L7_STYLE]:
    norm_log[t[:50]] = normalizer.normalize(t)
results["stages"]["normalizer"] = norm_log


def gen_wrapper(name, text, anchor, seed, style=None, extra=None):
    spoken = f"({style}) {text}" if style else text
    seed_all(seed)
    t = time.time()
    wav = model.generate(
        text=spoken, reference_wav_path=str(anchor), cfg_value=2.0, inference_timesteps=20,
        normalize=True, denoise=False, retry_badcase=True, retry_badcase_max_times=3,
        retry_badcase_ratio_threshold=8.0,
    )
    dt = time.time() - t
    wav = np.asarray(wav, dtype=np.float32).reshape(-1)
    path = PILOT / f"{name}.wav"
    sf.write(path, wav, sr)
    rec = {"name": name, "api": "VoxCPM.generate(reference_wav_path=)", "text": text, "style": style,
           "spoken_text": spoken, "anchor": anchor.name, "anchor_path": str(anchor), "seed": seed,
           "cfg_value": 2.0, "inference_timesteps": 20, "normalize": True,
           "gen_seconds": round(dt, 2), "sr": sr, "samples": int(len(wav)),
           "audio_seconds": round(len(wav) / sr, 3), "sha256_16": sha(wav), "path": str(path.relative_to(ROOT)).replace("\\", "/")}
    if extra:
        rec.update(extra)
    results["gens"][name] = rec
    log(f"GEN {name}: {rec['audio_seconds']}s audio in {dt:.1f}s seed {seed} anchor {anchor.name}")
    save_progress()
    return wav


# ---------------- determinism: same text/style/anchor/seed twice ----------------
try:
    A1 = gen_wrapper("A_old_oldstyle_s1103", L1, OLD_REF, 1103, style="calm, direct, telling you something you already suspected, slightly dry")
    A2 = gen_wrapper("A_old_oldstyle_s1103_repeat", L1, OLD_REF, 1103, style="calm, direct, telling you something you already suspected, slightly dry")
    results["comparisons"]["determinism_same_process_A1_vs_A2"] = cmp_arrays(A1, A2)
    # compare with stored old take (which was trimmed by tts_takes.trim_silence)
    stored, ssr = sf.read(str(OLD_L1_TAKE))
    if stored.ndim > 1:
        stored = stored.mean(axis=1)
    A1_trim = old_trim(A1.astype(np.float32), sr)
    results["comparisons"]["A1_oldtrim_vs_stored_L1_t3_s1103"] = {**cmp_arrays(A1_trim, stored), "stored_sr": int(ssr), "trim_len": int(len(A1_trim)), "stored_len": int(len(stored))}
    log("determinism A1 vs A2:", results["comparisons"]["determinism_same_process_A1_vs_A2"])
    log("A1 oldtrim vs stored old take:", results["comparisons"]["A1_oldtrim_vs_stored_L1_t3_s1103"])
except Exception as e:
    results["errors"]["determinism"] = repr(e)
    log("ERROR determinism", repr(e))

# ---------------- conditions ----------------
jobs = [
    ("B_old_neutral_s1103", L1, OLD_REF, 1103, "calm, conversational"),
    ("C_clean_neutral_s1103", L1, CLEAN_PROXY, 1103, "calm, conversational"),
    ("D_old_nostyle_s1103", L1, OLD_REF, 1103, None),
    ("E_old_oldstyle_L7_s1103", L7, OLD_REF, 1103, "flat, measured, like reading a number from a document"),
    ("F_old_neutral_L7_s1103", L7, OLD_REF, 1103, "calm, conversational"),
    ("G_clean_neutral_L7_s1103", L7, CLEAN_PROXY, 1103, "calm, conversational"),
]
for name, text, anchor, seed, style in jobs:
    try:
        gen_wrapper(name, text, anchor, seed, style=style)
    except Exception as e:
        results["errors"][name] = repr(e)
        log("ERROR", name, repr(e))

# ---------------- prompt cache: build once, reuse ----------------
try:
    t = time.time()
    cache = ttm.build_prompt_cache(reference_wav_path=str(OLD_REF))
    cache_build_s = time.time() - t
    results["stages"]["prompt_cache"] = {
        "cache_build_s": round(cache_build_s, 3),
        "keys": sorted(cache.keys()), "mode": cache.get("mode"),
        "ref_audio_feat_shape": list(cache["ref_audio_feat"].shape),
        "ref_audio_feat_seconds_equiv_patches": int(cache["ref_audio_feat"].shape[0]),
    }
    log("cache built in", round(cache_build_s, 3), "s", results["stages"]["prompt_cache"])

    def gen_cached(name, text, c, seed, style=None):
        spoken = f"({style}) {text}" if style else text
        norm = normalizer.normalize(spoken)
        seed_all(seed)
        t = time.time()
        out = ttm.generate_with_prompt_cache(
            target_text=norm, prompt_cache=c, min_len=2, max_len=4096,
            inference_timesteps=20, cfg_value=2.0, retry_badcase=True,
            retry_badcase_max_times=3, retry_badcase_ratio_threshold=8.0,
        )
        dt = time.time() - t
        wav_t, txt_tok, feat = out
        wav = wav_t.squeeze(0).cpu().numpy() if hasattr(wav_t, "squeeze") else np.asarray(wav_t)
        wav = np.asarray(wav, dtype=np.float32).reshape(-1)
        path = PILOT / f"{name}.wav"
        sf.write(path, wav, sr)
        rec = {"name": name, "api": "VoxCPM2Model.generate_with_prompt_cache()", "text": text, "style": style,
               "normalized_text": norm, "anchor": "old_reference", "seed": seed, "gen_seconds": round(dt, 2),
               "sr": sr, "samples": int(len(wav)), "audio_seconds": round(len(wav) / sr, 3),
               "sha256_16": sha(wav), "feat_shape": list(feat.shape),
               "path": str(path.relative_to(ROOT)).replace("\\", "/")}
        results["gens"][name] = rec
        log(f"GEN(cached) {name}: {rec['audio_seconds']}s audio in {dt:.1f}s feat {rec['feat_shape']}")
        save_progress()
        return wav, feat

    # (i) cached path for text B should equal wrapper B (if cache/stateless & normalization match)
    wc1, feat1 = gen_cached("H_cache_L1_neutral_s1103", L1, cache, 1103, style="calm, conversational")
    if "B_old_neutral_s1103" in results["gens"]:
        bpath = PILOT / "B_old_neutral_s1103.wav"
        b_wav, _ = sf.read(str(bpath))
        results["comparisons"]["cached_H_vs_wrapper_B"] = cmp_arrays(wc1, b_wav.reshape(-1))
        log("cached vs wrapper equality:", results["comparisons"]["cached_H_vs_wrapper_B"])
    # (ii) reuse the SAME cache for text L7 with same seed -> compare against wrapper F
    wc2, feat2 = gen_cached("I_cache_reuse_L7_neutral_s1103", L7, cache, 1103, style="calm, conversational")
    if "F_old_neutral_L7_s1103" in results["gens"]:
        f_wav, _ = sf.read(str(PILOT / "F_old_neutral_L7_s1103.wav"))
        results["comparisons"]["cache_reuse_I_vs_wrapper_F"] = cmp_arrays(wc2, f_wav.reshape(-1))
        log("cache reuse vs wrapper equality:", results["comparisons"]["cache_reuse_I_vs_wrapper_F"])

    # (iii) merge_prompt_cache chained chunking (reference-only cache -> chunk1 -> merge -> chunk2)
    chunk1 = "Your power bill is going up."
    chunk2 = "AI is part of why."
    w1, feat_c1 = gen_cached("J_chain_chunk1", chunk1, cache, 1103)
    merged = ttm.merge_prompt_cache(cache, normalizer.normalize(chunk1), feat_c1.to("cpu"))
    results["stages"]["merge_chain"] = {
        "merged_keys": sorted(merged.keys()), "merged_mode": merged.get("mode"),
        "merged_prompt_text": merged.get("prompt_text"),
        "merged_audio_feat_shape": list(merged["audio_feat"].shape),
        "has_ref_audio_feat": "ref_audio_feat" in merged,
    }
    w2, feat_c2 = gen_cached("J_chain_chunk2", chunk2, merged, 1103)
    chain = np.concatenate([w1, w2])
    sf.write(PILOT / "J_chain_concat.wav", chain, sr)
    results["gens"]["J_chain_concat"] = {"name": "J_chain_concat", "audio_seconds": round(len(chain) / sr, 3),
                                         "samples": int(len(chain)), "sr": sr, "sha256_16": sha(chain),
                                         "path": "data/pilot_s8/pilot/J_chain_concat.wav",
                                         "text": chunk1 + " " + chunk2}
    # also chain with neutral style tag on both chunks (tag is part of prompt_text in merge if passed)
    log("merge chain:", results["stages"]["merge_chain"])
except Exception as e:
    results["errors"]["prompt_cache"] = repr(e)
    log("ERROR prompt_cache", repr(e))

# ---------------- optional: combined ref + continuation ("ultimate cloning") with proxy ----------------
try:
    if time.time() - T0 < BUDGET_S * 0.85:
        prompt_text = ("AI runs in data centers, and data centers use an enormous amount of power. "
                       "Because the grid has to be ready for them all the time.")
        seed_all(1103)
        t = time.time()
        wav = model.generate(
            text=L1, reference_wav_path=str(CLEAN_PROXY), prompt_wav_path=str(CLEAN_PROXY),
            prompt_text=prompt_text, cfg_value=2.0, inference_timesteps=20, normalize=True,
            denoise=False, retry_badcase=True, retry_badcase_max_times=3, retry_badcase_ratio_threshold=8.0,
        )
        dt = time.time() - t
        wav = np.asarray(wav, dtype=np.float32).reshape(-1)
        sf.write(PILOT / "K_ultimate_ref_cont_proxy_s1103.wav", wav, sr)
        results["gens"]["K_ultimate_ref_cont_proxy_s1103"] = {
            "name": "K_ultimate_ref_cont_proxy_s1103", "api": "VoxCPM.generate(reference_wav_path+prompt_wav_path+prompt_text)",
            "text": L1, "prompt_text": prompt_text, "anchor": CLEAN_PROXY.name, "seed": 1103,
            "gen_seconds": round(dt, 2), "sr": sr, "samples": int(len(wav)),
            "audio_seconds": round(len(wav) / sr, 3), "sha256_16": sha(wav),
            "path": "data/pilot_s8/pilot/K_ultimate_ref_cont_proxy_s1103.wav"}
        log(f"GEN K ultimate: {len(wav) / sr:.2f}s in {dt:.1f}s")
    else:
        results["stages"]["ultimate_skipped"] = "time budget"
except Exception as e:
    results["errors"]["ultimate"] = repr(e)
    log("ERROR ultimate", repr(e))

results["elapsed_s"] = round(time.time() - T0, 1)
results["vram_peak_mb"] = round(torch.cuda.max_memory_allocated(0) / 1e6, 1) if torch.cuda.is_available() else None
save_progress()
log("done in", results["elapsed_s"], "s; errors:", list(results["errors"].keys()))
