"""Memory-lean VoxCPM2 loader for S8 (same model/weights, minimal CPU peak RAM).

Replicates VoxCPM2Model.from_local + VoxCPM shell, but:
  1. constructs the (bf16, uninitialised) model under default dtype,
  2. moves it to the GPU BEFORE loading weights (frees ~5 GB CPU commit),
  3. streams model.safetensors tensor-by-tensor with a tiny safetensors reader
     (header JSON + file seeks) and copies each tensor straight to its GPU param.
     This avoids load_file()'s whole-state-dict CPU allocation (which failed with
     Windows error 1455 / not enough memory at this machine's commit limit) and
     the safe_open-after-CUDA-init access violation seen on this build.
"""
import contextlib, gc, json, os, struct
import numpy as np
import torch
from transformers import LlamaTokenizerFast
from huggingface_hub import snapshot_download
from voxcpm import VoxCPM
from voxcpm.model.voxcpm2 import VoxCPM2Model, VoxCPMConfig
from voxcpm.modules.audiovae import AudioVAEV2

_ST_DTYPES = {
    "F64": ("f8", np.float64), "F32": ("f4", np.float32), "F16": ("f2", np.float16),
    "I64": ("i8", np.int64), "I32": ("i4", np.int32), "I16": ("i2", np.int16), "I8": ("i1", np.int8),
    "U8": ("u1", np.uint8), "BOOL": ("b1", np.bool_),
}


@contextlib.contextmanager
def bf16_default_dtype():
    if not torch.cuda.is_available():
        yield
        return
    prev = torch.get_default_dtype()
    torch.set_default_dtype(torch.bfloat16)
    try:
        yield
    finally:
        torch.set_default_dtype(prev)


def _read_st_header(f):
    n = struct.unpack("<Q", f.read(8))[0]
    header = json.loads(f.read(n).decode("utf-8"))
    header.pop("__metadata__", None)
    return header, 8 + n


def _tensor_from_bytes(buf, dtype_str, shape):
    if dtype_str == "BF16":
        arr = np.frombuffer(buf, dtype=np.uint16).copy()
        return torch.from_numpy(arr).view(torch.bfloat16).reshape(shape)
    np_dt = _ST_DTYPES[dtype_str][1]
    arr = np.frombuffer(buf, dtype=np_dt).copy()
    return torch.from_numpy(arr).reshape(shape)


def load_voxcpm_lean(repo_id="openbmb/VoxCPM2", device="cuda", optimize=False, log=print):
    model_dir = snapshot_download(repo_id, local_files_only=True)
    with open(os.path.join(model_dir, "config.json"), "r", encoding="utf-8") as f:
        config = VoxCPMConfig.model_validate_json(f.read())
    log("[lean] config loaded; snapshot", model_dir)
    tokenizer = LlamaTokenizerFast.from_pretrained(model_dir)
    audio_vae = AudioVAEV2(config=config.audio_vae_config)
    log("[lean] constructing VoxCPM2Model ...")
    with bf16_default_dtype():
        ttm = VoxCPM2Model(config, tokenizer, audio_vae, None, device=device)
    nparam_mb = sum(p.numel() * p.element_size() for p in ttm.parameters()) / 1e6
    log("[lean] model constructed; params MB", round(nparam_mb, 1))
    del audio_vae
    gc.collect()
    log("[lean] moving uninitialised model to", device, "...")
    ttm = ttm.to(device).eval()
    ttm.audio_vae = ttm.audio_vae.to(torch.float32)
    gc.collect()
    log("[lean] model on device; streaming safetensors ...")
    st_path = os.path.join(model_dir, "model.safetensors")
    with open(st_path, "rb") as f:
        header, data_start = _read_st_header(f)
        sd = ttm.state_dict()
        loaded = 0
        total_bytes = 0
        unknown = [k for k in header if k not in sd]
        for k in list(sd.keys()):
            meta = header.get(k)
            if meta is None:
                continue
            s, e = meta["data_offsets"]
            f.seek(data_start + s)
            buf = f.read(e - s)
            shape = tuple(meta["shape"])
            t = _tensor_from_bytes(buf, meta["dtype"], shape)
            with torch.no_grad():
                sd[k].copy_(t.to(device=sd[k].device, dtype=sd[k].dtype))
            del t, buf
            loaded += 1
            total_bytes += (e - s)
            if loaded % 100 == 0:
                log(f"[lean] copied {loaded} tensors ...")
    missing_non_vae = [k for k in sd.keys() if k not in header and not k.startswith("audio_vae.")]
    del sd
    gc.collect()
    log("[lean] safetensors streamed:", loaded, "tensors", round(total_bytes / 1e6, 1), "MB; unknown", len(unknown), "missing_non_vae", len(missing_non_vae))
    vae_ckpt = torch.load(os.path.join(model_dir, "audiovae.pth"), map_location="cpu", weights_only=True)
    vae_sd = vae_ckpt.get("state_dict", vae_ckpt)
    vae_map = ttm.audio_vae.state_dict()
    vae_loaded = 0
    for k, v in vae_sd.items():
        kk = k if k in vae_map else f"audio_vae.{k}"
        if kk in vae_map:
            with torch.no_grad():
                vae_map[kk].copy_(v.to(device=vae_map[kk].device, dtype=vae_map[kk].dtype))
            vae_loaded += 1
    del vae_sd, vae_ckpt
    gc.collect()
    if optimize:
        ttm = ttm.optimize(disable=False)
    else:
        ttm.optimize(disable=True)
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    gc.collect()
    log("[lean] VAE keys loaded:", vae_loaded)
    api = object.__new__(VoxCPM)
    api.tts_model = ttm
    api.text_normalizer = None
    api.denoiser = None
    info = {"model_dir": model_dir, "safetensors_keys_loaded": loaded, "safetensors_bytes_mb": round(total_bytes / 1e6, 1),
            "safetensors_keys_unknown": len(unknown), "missing_non_vae_keys": len(missing_non_vae),
            "missing_non_vae_sample": missing_non_vae[:5], "vae_keys_loaded": vae_loaded,
            "optimize": optimize, "loader": "s8_lean_load(streaming safetensors reader)"}
    log("lean load done:", info)
    return api, info
