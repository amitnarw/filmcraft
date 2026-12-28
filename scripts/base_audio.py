#!/usr/bin/env python3
"""Filmcraft audio post library (numpy + scipy + soundfile only).

A small, tested toolkit used by every film's build-mix script:

    voice_chain(x, sr)            dialogue: rumble cut, mud cut, presence, air, compression, de-ess, room
    compress / deess / reverb / limiter
    sidechain_duck(stems, key)    music / sfx ducking under the voice
    master(x, sr, ffmpeg)         iterative loudness normalise (-14 LUFS) with true-peak ceiling (-1 dBTP)
    lufs(x, sr, ffmpeg)           measure via ffmpeg loudnorm (bundled ffmpeg works with -vn)
    load / save

Every function takes float32 arrays shaped (n,) mono or (n, 2) stereo at sr Hz.
"""
import json
import os
import re
import subprocess
import tempfile

import numpy as np
import soundfile as sf
from scipy import signal

SR = 48000


# ------------------------------------------------------------------ io

def load(path, sr=SR, stereo=True):
    x, s = sf.read(path, always_2d=True, dtype="float32")
    if s != sr:
        g = np.gcd(int(s), int(sr))
        x = signal.resample_poly(x, sr // g, s // g, axis=0).astype(np.float32)
    if stereo and x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    elif not stereo and x.shape[1] > 1:
        x = x.mean(axis=1, keepdims=True)
    return x.astype(np.float32)


def save(path, x, sr=SR, subtype="PCM_24"):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    sf.write(path, np.clip(x, -1.0, 1.0), sr, subtype=subtype)


def db_to_lin(db):
    return float(10.0 ** (db / 20.0))


def lin_to_db(x):
    return 20.0 * np.log10(max(1e-9, float(x)))


# ------------------------------------------------------------------ filters

def _apply_biquad(x, b, a):
    return signal.lfilter(b, a, x, axis=0).astype(np.float32)


def highpass(x, sr, fc, order=2):
    sos = signal.butter(order, fc / (sr / 2), btype="high", output="sos")
    return signal.sosfilt(sos, x, axis=0).astype(np.float32)


def lowpass(x, sr, fc, order=2):
    sos = signal.butter(order, fc / (sr / 2), btype="low", output="sos")
    return signal.sosfilt(sos, x, axis=0).astype(np.float32)


def peaking(x, sr, f0, gain_db, q=1.0):
    """RBJ peaking EQ biquad."""
    A = 10 ** (gain_db / 40.0)
    w0 = 2 * np.pi * f0 / sr
    alpha = np.sin(w0) / (2 * q)
    b0, b1, b2 = 1 + alpha * A, -2 * np.cos(w0), 1 - alpha * A
    a0, a1, a2 = 1 + alpha / A, -2 * np.cos(w0), 1 - alpha / A
    return _apply_biquad(x, [b0 / a0, b1 / a0, b2 / a0], [1.0, a1 / a0, a2 / a0])


def high_shelf(x, sr, f0, gain_db, slope=0.8):
    A = 10 ** (gain_db / 40.0)
    w0 = 2 * np.pi * f0 / sr
    alpha = np.sin(w0) / 2 * np.sqrt((A + 1 / A) * (1 / slope - 1) + 2)
    cw = np.cos(w0)
    sq = 2 * np.sqrt(A) * alpha
    b0 = A * ((A + 1) + (A - 1) * cw + sq)
    b1 = -2 * A * ((A - 1) + (A + 1) * cw)
    b2 = A * ((A + 1) + (A - 1) * cw - sq)
    a0 = (A + 1) - (A - 1) * cw + sq
    a1 = 2 * ((A - 1) - (A + 1) * cw)
    a2 = (A + 1) - (A - 1) * cw - sq
    return _apply_biquad(x, [b0 / a0, b1 / a0, b2 / a0], [1.0, a1 / a0, a2 / a0])


def low_shelf(x, sr, f0, gain_db, slope=0.8):
    A = 10 ** (gain_db / 40.0)
    w0 = 2 * np.pi * f0 / sr
    alpha = np.sin(w0) / 2 * np.sqrt((A + 1 / A) * (1 / slope - 1) + 2)
    cw = np.cos(w0)
    sq = 2 * np.sqrt(A) * alpha
    b0 = A * ((A + 1) - (A - 1) * cw + sq)
    b1 = 2 * A * ((A - 1) - (A + 1) * cw)
    b2 = A * ((A + 1) - (A - 1) * cw - sq)
    a0 = (A + 1) + (A - 1) * cw + sq
    a1 = -2 * ((A - 1) + (A + 1) * cw)
    a2 = (A + 1) + (A - 1) * cw - sq
    return _apply_biquad(x, [b0 / a0, b1 / a0, b2 / a0], [1.0, a1 / a0, a2 / a0])


# ------------------------------------------------------------------ dynamics

def _block_rms(x, sr, block_ms=1.0):
    mono = x.mean(axis=1) if x.ndim == 2 else x
    b = max(1, int(sr * block_ms / 1000.0))
    n = len(mono) // b
    return np.sqrt(np.mean(mono[: n * b].reshape(n, b) ** 2, axis=1) + 1e-12), b


def compress(x, sr, thresh_db=-20.0, ratio=3.0, attack_ms=8.0, release_ms=120.0, makeup_db=0.0, knee_db=6.0):
    """Feed-forward RMS compressor, 1 ms control blocks, smooth attack/release."""
    rms, b = _block_rms(x, sr)
    lvl = 20 * np.log10(rms + 1e-12)
    over = lvl - thresh_db
    gr = np.zeros_like(over)
    knee = knee_db / 2.0
    soft = np.clip((over + knee) / max(1e-6, knee_db), 0, 1)
    target = np.where(over <= -knee, 0.0, np.where(over >= knee, over * (1 - 1 / ratio), soft * (over + knee) * (1 - 1 / ratio) / 2 - 0))
    # simple: slope 1/ratio beyond knee, quadratic blend inside knee
    target = np.zeros_like(over)
    for i, o in enumerate(over):
        if o <= -knee:
            target[i] = 0.0
        elif o >= knee:
            target[i] = o * (1.0 - 1.0 / ratio)
        else:
            t = (o + knee) / (2 * knee)
            target[i] = (o - (o - knee * (1 - 1 / ratio)) * 0 + (o + knee) * 0) if False else (1.0 - 1.0 / ratio) * ((o + knee) ** 2) / (4 * knee)
    att = np.exp(-1.0 / max(1.0, attack_ms))
    rel = np.exp(-1.0 / max(1.0, release_ms))
    g = np.zeros_like(target)
    state = 0.0
    for i in range(len(target)):
        t = target[i]
        state = att * state + (1 - att) * t if t > state else rel * state + (1 - rel) * t
        g[i] = state
    gain_lin = 10 ** (-g / 20.0)
    gain = np.repeat(gain_lin, b)
    if len(gain) < len(x):
        gain = np.concatenate([gain, np.full(len(x) - len(gain), gain[-1])])
    gain = gain[: len(x)]
    # smooth block edges
    gain = signal.sosfiltfilt(signal.butter(2, 30 / (sr / 2), output="sos"), gain)
    out = x * (gain[:, None] if x.ndim == 2 else gain)
    return (out * db_to_lin(makeup_db)).astype(np.float32)


def deess(x, sr, freq=6200.0, thresh_db=-26.0, ratio=4.0, max_cut_db=9.0):
    """Split-band de-esser: compresses only the sibilant band."""
    band = highpass(x, sr, freq, order=2)
    rms, b = _block_rms(band, sr, 2.0)
    lvl = 20 * np.log10(rms + 1e-12)
    over = np.maximum(0.0, lvl - thresh_db)
    cut_db = np.minimum(max_cut_db, over * (1 - 1 / ratio))
    cut = 10 ** (-np.repeat(cut_db, b) / 20.0)
    if len(cut) < len(x):
        cut = np.concatenate([cut, np.full(len(x) - len(cut), cut[-1])])
    cut = cut[: len(x)]
    cut = signal.sosfiltfilt(signal.butter(2, 40 / (sr / 2), output="sos"), cut)
    if x.ndim == 2:
        cut = cut[:, None]
    return (x - band + band * cut).astype(np.float32)


def make_ir(sr, decay=1.8, predelay_ms=18.0, damp_hz=5200.0, seed=7):
    rng = np.random.default_rng(seed)
    n = int(sr * decay * 1.6)
    t = np.arange(n) / sr
    env = np.exp(-t * (6.9 / decay))
    ir = rng.standard_normal((n, 2)).astype(np.float32) * env[:, None]
    ir = signal.sosfilt(signal.butter(2, damp_hz / (sr / 2), btype="low", output="sos"), ir, axis=0)
    ir = highpass(ir, sr, 160.0)
    pd = int(sr * predelay_ms / 1000.0)
    ir = np.vstack([np.zeros((pd, 2), dtype=np.float32), ir])
    ir /= np.sqrt(np.sum(ir ** 2, axis=0, keepdims=True)) + 1e-9
    return ir.astype(np.float32)


def reverb(x, sr, decay=1.6, wet=0.14, predelay_ms=18.0, damp_hz=5200.0, seed=7, tail=True):
    if x.ndim == 1:
        x = np.stack([x, x], axis=-1)
    ir = make_ir(sr, decay, predelay_ms, damp_hz, seed)
    wl = signal.fftconvolve(x[:, 0], ir[:, 0])[: len(x) + (ir.shape[0] if tail else 0)]
    wr = signal.fftconvolve(x[:, 1], ir[:, 1])[: len(x) + (ir.shape[0] if tail else 0)]
    wet_sig = np.stack([wl, wr], axis=-1).astype(np.float32)
    dry = np.vstack([x, np.zeros((len(wet_sig) - len(x), 2), dtype=np.float32)]) if len(wet_sig) > len(x) else x
    return ((1 - wet) * dry + wet * wet_sig).astype(np.float32)


def limiter(x, sr, ceiling_db=-1.0, lookahead_ms=5.0, release_ms=80.0):
    """Look-ahead brickwall limiter on true-peak-safe sample peaks."""
    ceiling = db_to_lin(ceiling_db)
    if x.ndim == 1:
        x = x[:, None]
    la = max(1, int(sr * lookahead_ms / 1000.0))
    peak = np.max(np.abs(x), axis=1)
    need = np.minimum(1.0, ceiling / np.maximum(peak, 1e-9))
    # look-ahead: slide minimum over the next `la` samples
    from scipy.ndimage import minimum_filter1d
    g = minimum_filter1d(need, size=2 * la + 1, mode="nearest")
    # release smoothing (attack is instant because of the look-ahead min)
    rel = np.exp(-1.0 / (sr * release_ms / 1000.0))
    # vectorised release: g_final[i] = min(g[i], rel-decayed previous)
    out = np.empty_like(g)
    prev = 1.0
    # process in chunks for speed using a recursive filter approximation
    from scipy.signal import lfilter
    # one-pole release on (g - 1) when g rises, exact when g falls
    y = np.empty_like(g)
    prev = 1.0
    step = 256
    for s in range(0, len(g), step):
        e = min(len(g), s + step)
        seg = g[s:e]
        if np.all(seg >= prev):
            # release toward min(seg) slowly
            for i in range(s, e):
                prev = prev * rel + g[i] * (1 - rel)
                y[i] = min(g[i], prev)
        else:
            for i in range(s, e):
                if g[i] < prev:
                    prev = g[i]
                else:
                    prev = prev * rel + g[i] * (1 - rel)
                y[i] = prev
    gain = y[:, None] if x.ndim == 2 else y
    return np.clip(x * gain, -ceiling, ceiling).astype(np.float32)


def true_peak(x, sr, oversample=4):
    if x.ndim == 1:
        x = x[:, None]
    m = 0.0
    for ch in range(x.shape[1]):
        up = signal.resample_poly(x[:, ch], oversample, 1)
        m = max(m, float(np.max(np.abs(up))))
    return m


def sidechain_duck(stems, key, sr, depth_db=5.0, attack_ms=90.0, release_ms=420.0, floor=True):
    """Duck `stems` (n,2) under `key` (n,) or (n,2). Returns ducked stems."""
    k = key.mean(axis=1) if key.ndim == 2 else key
    env = np.abs(signal.sosfilt(signal.butter(2, 8.0 / (sr / 2), output="sos"), k))
    # windowed RMS ~ 60 ms
    win = int(sr * 0.06)
    env = np.sqrt(signal.fftconvolve(env ** 2, np.ones(win) / win, mode="same").clip(0))
    ref = np.percentile(env[env > 1e-5], 90) if np.any(env > 1e-5) else 1.0
    amt = np.clip(env / (ref * 0.35 + 1e-9), 0.0, 1.0)
    att = np.exp(-1.0 / (sr * attack_ms / 1000.0))
    rel = np.exp(-1.0 / (sr * release_ms / 1000.0))
    sm = np.empty_like(amt)
    prev = 0.0
    # decimate control to 5 ms for speed
    step = int(sr * 0.005)
    aidx = np.arange(0, len(amt), step)
    a = amt[aidx]
    out = np.empty_like(a)
    for i, v in enumerate(a):
        prev = att * prev + (1 - att) * v if v > prev else rel * prev + (1 - rel) * v
        out[i] = prev
    curve = np.interp(np.arange(len(amt)), aidx, out)
    gain = 10 ** (-depth_db * curve / 20.0)
    n = min(len(stems), len(gain))
    res = stems[:n] * gain[:n, None]
    return res.astype(np.float32)


# ------------------------------------------------------------------ voice chain

def voice_chain(x, sr=SR, room=0.07, presence_db=2.2, comp_ratio=2.6):
    """House dialogue cleanup chain for recorded human narration (48 kHz mono or stereo in)."""
    stereo = x.ndim == 2
    if not stereo:
        x = x[:, None]
    y = highpass(x, sr, 85.0, 2)
    y = peaking(y, sr, 260.0, -1.6, 1.0)
    y = peaking(y, sr, 3300.0, presence_db, 0.9)
    y = high_shelf(y, sr, 10500.0, 1.2, 0.7)
    y = compress(y, sr, thresh_db=-22.0, ratio=comp_ratio, attack_ms=6.0, release_ms=110.0, makeup_db=2.5)
    y = deess(y, sr, 6200.0, -27.0, 4.0, 8.0)
    # normalise voice to a known RMS before the room so mixes stay predictable
    rms = np.sqrt(np.mean(y ** 2) + 1e-12)
    y = y * (db_to_lin(-19.0) / rms)
    if room > 0:
        w = reverb(y, sr, decay=1.1, wet=room, predelay_ms=14.0, damp_hz=4500.0, seed=11, tail=False)
        y = w[: len(y)]
    y = lowpass(y, sr, 16500.0, 2)
    return y if stereo else y[:, 0]


# ------------------------------------------------------------------ loudness / master

def lufs(x, sr, ffmpeg, target=-14.0, tp=-1.0):
    """Measure integrated loudness / true peak with ffmpeg loudnorm (writes a temp wav)."""
    tmp = os.path.join(tempfile.gettempdir(), f"filmcraft_measure_{os.getpid()}.wav")
    sf.write(tmp, np.clip(x, -1.2, 1.2), sr, subtype="FLOAT")
    cmd = [ffmpeg, "-hide_banner", "-nostats", "-i", tmp, "-vn", f"-af", f"loudnorm=I={target}:TP={tp}:LRA=11:print_format=json", "-f", "null", os.devnull]
    r = subprocess.run(cmd, capture_output=True, text=True)
    try:
        os.remove(tmp)
    except OSError:
        pass
    m = re.search(r"\{\s*\"input_i\".*?\}", r.stderr, flags=re.S)
    if not m:
        raise RuntimeError("loudnorm parse failed: " + r.stderr[-400:])
    j = json.loads(m.group(0))
    return {"lufs": float(j["input_i"]), "tp": float(j["input_tp"]), "lra": float(j["input_lra"]),
            "thresh": float(j["input_thresh"]), "target_offset": float(j["target_offset"])}


def master(x, sr, ffmpeg, target_lufs=-14.0, ceiling_db=-1.2, verbose=True):
    """Iterative: gain to target, look-ahead limit, re-measure."""
    y = x.astype(np.float32).copy()
    hist = []
    for it in range(5):
        m = lufs(y, sr, ffmpeg)
        delta = target_lufs - m["lufs"]
        hist.append({"iter": it + 1, "lufs": m["lufs"], "tp": m["tp"], "delta": round(delta, 2)})
        if verbose:
            print(f"[master] iter {it + 1}: {m['lufs']:.2f} LUFS, TP {m['tp']:.2f} dBTP, delta {delta:+.2f} dB", flush=True)
        if abs(delta) < 0.12 and m["tp"] <= ceiling_db + 0.15:
            break
        y = y * db_to_lin(delta)
        # pre-limit a touch below ceiling to leave room for inter-sample peaks
        y = limiter(y, sr, ceiling_db=ceiling_db - 0.35, lookahead_ms=5.0, release_ms=120.0)
    final = lufs(y, sr, ffmpeg)
    return y, {"targetLufs": target_lufs, "ceilingDb": ceiling_db, "history": hist, "final": final}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Filmcraft audio post helpers")
    ap.add_argument("cmd", choices=["measure", "master"])
    ap.add_argument("wav")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"))
    ap.add_argument("--target", type=float, default=-14.0)
    a = ap.parse_args()
    x = load(a.wav, SR, stereo=True)
    if a.cmd == "measure":
        print(json.dumps(lufs(x, SR, a.ffmpeg), indent=2))
    else:
        y, rep = master(x, SR, a.ffmpeg, a.target)
        save(a.out, y, SR, "PCM_24")
        print(json.dumps(rep["final"], indent=2))
