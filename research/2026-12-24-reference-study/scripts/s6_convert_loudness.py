#!/usr/bin/env python3
"""S6: decode downloaded original-English webm/m4a to 48 kHz stereo WAV in
data/raw_s6/wav using the Remotion-bundled ffmpeg, and measure delivered-track
loudness with a numpy implementation of ITU-R BS.1770-4 (K-weighting + gating)
plus sample/true-ish peak. Writes data/analysis/s6_loudness.json."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw_s6"
AUD = RAW / "audio"
WAV = RAW / "wav"
WAV.mkdir(parents=True, exist_ok=True)
FF = r"C:\Users\Narwal\Desktop\projects\remotion\node_modules\@remotion\compositor-win32-x64-msvc\ffmpeg.exe"
OUT = ROOT / "data" / "analysis" / "s6_loudness.json"


def k_weight(x, sr):
    """BS.1770 K-weighting for arbitrary sr (48 kHz coefficients re-derived)."""
    # stage 1: high-shelf (+4 dB at high freq) ; stage 2: RLB high-pass
    # coefficients from ITU-R BS.1770-4 for 48 kHz:
    if sr == 48000:
        b1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]
        a1 = [1.0, -1.69065929318241, 0.73248077421585]
        b2 = [1.0, -2.0, 1.0]
        a2 = [1.0, -1.99004745483398, 0.99007225036621]
    else:
        raise ValueError("use 48k")
    y = signal.lfilter(b1, a1, x, axis=0)
    y = signal.lfilter(b2, a2, y, axis=0)
    return y


def integrated_lufs(x, sr):
    """x shape (n, ch). BS.1770-4 integrated loudness, 400 ms blocks, 75% overlap,
    absolute -70 LUFS and relative -10 LU gates."""
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = x[:, None]
    y = k_weight(x, sr)
    blk = int(0.4 * sr)
    hop = int(0.1 * sr)
    if len(y) < blk:
        return None
    nblk = 1 + (len(y) - blk) // hop
    # channel weights 1.0 L/R
    p = np.zeros(nblk)
    for i in range(nblk):
        seg = y[i * hop:i * hop + blk]
        p[i] = np.mean(np.sum(seg ** 2, axis=1))
    l = -0.691 + 10 * np.log10(np.maximum(p, 1e-20))
    abs_g = l > -70
    if not np.any(abs_g):
        return None
    rel_thr = -0.691 + 10 * np.log10(np.mean(p[abs_g])) - 10
    g = abs_g & (l > rel_thr)
    if not np.any(g):
        return None
    lufs = -0.691 + 10 * np.log10(np.mean(p[g]))
    lra_low = -0.691 + 10 * np.log10(np.mean(p[abs_g])) - 20
    lg = l[abs_g & (l > lra_low)]
    lra = (np.percentile(lg, 95) - np.percentile(lg, 10)) if len(lg) else None
    return dict(lufs=float(lufs), lra=float(lra) if lra is not None else None,
                n_blocks=int(nblk), n_gated=int(np.sum(g)))


def main():
    loud = {}
    if OUT.exists():
        loud = json.loads(OUT.read_text(encoding="utf-8"))
    for p in sorted(AUD.glob("*")):
        if p.suffix.lower() not in (".webm", ".m4a", ".mp4", ".opus"):
            continue
        vid = p.stem
        dst = WAV / f"{vid}.wav"
        if not dst.exists() or dst.stat().st_size < 10000:
            r = subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(p),
                                "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", str(dst)],
                               capture_output=True, text=True)
            if r.returncode != 0:
                print("FAIL", vid, r.stderr[:200])
                continue
        x, sr = sf.read(str(dst), dtype="float32", always_2d=True)
        dur = len(x) / sr
        peak = float(np.max(np.abs(x)))
        # channel identity check
        if x.shape[1] == 2:
            ch_diff = float(np.max(np.abs(x[:, 0] - x[:, 1])))
            ch_corr = float(np.corrcoef(x[:, 0], x[:, 1])[0, 1]) if np.std(x[:, 0]) > 0 and np.std(x[:, 1]) > 0 else None
        else:
            ch_diff, ch_corr = None, None
        l = integrated_lufs(x, sr)
        # sample peak dBFS
        pk_db = 20 * np.log10(max(peak, 1e-12))
        # fraction of samples near full scale (clipping proxy)
        clip = float(np.mean(np.abs(x) >= 0.999))
        loud[vid] = dict(sr=int(sr), channels=int(x.shape[1]), duration_s=round(dur, 3),
                         sample_peak_dbfs=round(pk_db, 2), clip_frac=clip,
                         ch_max_abs_diff=ch_diff, ch_corr=ch_corr,
                         integrated_lufs=round(l["lufs"], 2) if l else None,
                         lra_lu=round(l["lra"], 2) if l and l["lra"] is not None else None,
                         wav=str(dst))
        print(vid, round(dur, 2), "LUFS", loud[vid]["integrated_lufs"], "LRA", loud[vid]["lra_lu"],
              "peak", loud[vid]["sample_peak_dbfs"], "chdiff", round(ch_diff or 0, 5), flush=True)
    OUT.write_text(json.dumps(loud, indent=1), encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
