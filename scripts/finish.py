#!/usr/bin/env python3
"""Filmcraft finishing pass: turns a clean 3D render into a film print.

    sRGB frame -> Lanczos to the finishing size (native 2K by default) -> linear light
      -> grade + print curve (3-zone tint + saturation, per-channel LUT)
      -> halation (highlight isolation, warm red-orange fringe)
      -> soft glow / diffusion on bright sources
      -> Pro-Mist style optical diffusion (wide soft veil screened over mid/highs)
      -> soft highlight shoulder
      -> lens character (chromatic aberration, vignette)
      -> in-film watermark (opt-in: adaptive paper/ink mark, fade-in, composited before grain)
      -> animated luminance-weighted film grain (luma + chroma layers)
      -> dither, encode: H.264 High yuv420p bt709 + AAC 320k, and/or ProRes 422 HQ master

Pipe mode (ffmpeg decode -> numpy -> ffmpeg encode, no temp frames on disk):

    python finish.py --in raw/film.mp4 --audio mix.wav --out out/film-2k.mp4 \
        --scale 1440:2560 --preset presets/look-lunar-ink.json --prores out/film-master.mov

Still mode (A/B check on a single PNG, before on the left, after on the right):

    python finish.py --ab qa/clean.png qa/graded.png --preset presets/look-lunar-ink.json [--split]
    python finish.py --ab clean.png out.png --set watermark.enabled=true --ab-frame 1500

All strengths live in the preset JSON; pass --key value overrides for tuning.

Audio master gate: for new-standard films (docs/18, docs/21) the pipe mode now
runs the audio master gate by default whenever --audio is supplied -- the AAC
delivery is encoded, measured on the decoded file and only replaced when it
lands -14 LUFS +/-1 and <= -1 dBTP (bounded retries). Legacy archives can pass
--no-audio-master / --legacy-audio to restore the old direct AAC mux.
"""
import argparse
import io
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_FFMPEG = os.path.normpath(os.path.join(HERE, "..", "..", "projects", "remotion", "node_modules",
                                             "@remotion", "compositor-win32-x64-msvc", "ffmpeg.exe"))

DEFAULT_PRESET = {
    "halation": {"threshold": 0.62, "radius": 26, "strength": 0.50, "warm": [1.0, 0.36, 0.14], "sharp": 0.35},
    "glow": {"threshold": 0.55, "radius": 70, "strength": 0.16},
    "diffusion": {"threshold": 0.40, "radius": 96, "strength": 0.10, "tint": [1.0, 0.94, 0.86]},
    "curve": {"toe": 0.016, "contrast": 0.30, "shoulder": 0.86, "white": 0.985},
    "grade": {
        "saturation": 1.04,
        "shadowTint": [0.010, 0.004, -0.004],
        "midTint": [0.004, 0.001, -0.004],
        "highlightTint": [0.012, 0.005, -0.010],
        "lift": [0.004, 0.002, 0.000],
    },
    "lens": {"chroma": 0.0016, "vignette": 0.20, "vignetteStart": 0.48},
    "grain": {"strength": 0.030, "size": 1.25, "chroma": 0.35, "shadows": 1.0, "highlights": 0.45, "seed": 20261223},
    "watermark": {"enabled": False},
}

LUMA = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)


def ffmpeg_bin(cli_value=None):
    for c in (cli_value, os.environ.get("FFMPEG"), REPO_FFMPEG, "ffmpeg"):
        if c and (os.path.exists(c) or c == "ffmpeg"):
            return c
    raise SystemExit("ffmpeg not found (pass --ffmpeg)")


def deep_update(base, extra):
    out = json.loads(json.dumps(base))
    for k, v in (extra or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_update(out[k], v)
        else:
            out[k] = v
    return out


def parse_overrides(pairs):
    out = {}
    for p in pairs or []:
        k, v = p.split("=", 1)
        cur = out
        parts = k.split(".")
        for part in parts[:-1]:
            cur = cur.setdefault(part, {})
        try:
            cur[parts[-1]] = json.loads(v)
        except Exception:
            cur[parts[-1]] = v
    return out


def srgb_to_lin_lut():
    x = np.arange(256, dtype=np.float32) / 255.0
    lin = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
    return lin.astype(np.float32)


SRGB2LIN = srgb_to_lin_lut()


def lin_to_srgb(x):
    x = np.clip(x, 0.0, None)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1.0 / 2.4) - 0.055)


def build_grade_lut(P, n=1024):
    """3 per-channel LUTs over [0,1]: film curve + zone tint + saturation. n=256 gives a direct uint8 lookup."""
    x = np.linspace(0.0, 1.0, n, dtype=np.float32)
    c = P["curve"]
    s = x * x * (3.0 - 2.0 * x)                      # smoothstep: soft toe, soft shoulder
    y = (1.0 - c["contrast"]) * x + c["contrast"] * s
    y = c["toe"] + (1.0 - c["toe"]) * y
    y = y * (c["white"] / max(1e-6, y[-1]))
    y = np.clip(y, 0.0, 1.0)
    rgb = np.stack([y, y, y], axis=-1)
    g = P["grade"]
    st = np.array(g["shadowTint"], dtype=np.float32)
    mt = np.array(g["midTint"], dtype=np.float32)
    ht = np.array(g["highlightTint"], dtype=np.float32)
    lift = np.array(g["lift"], dtype=np.float32)
    y0 = rgb[..., 0]
    ws = (1.0 - y0) ** 2.4
    wh = y0 ** 2.2
    wm = 4.0 * y0 * (1.0 - y0)
    rgb = rgb + ws[..., None] * st + wm[..., None] * mt + wh[..., None] * ht + lift
    lum = (rgb * LUMA).sum(axis=-1, keepdims=True)
    rgb = lum + g["saturation"] * (rgb - lum)
    rgb = np.clip(rgb, 0.0, 1.0)
    return [rgb[:, ch].astype(np.float32) for ch in range(3)], None


def gather_lut(lut, values):
    return np.interp(values, np.linspace(0.0, 1.0, len(lut), dtype=np.float32), lut).astype(np.float32)


# ------------------------------------------------------------------ in-film watermark

def _resolve_asset(path_str, base_dirs):
    p = Path(path_str)
    if p.is_absolute() and p.exists():
        return p
    for b in base_dirs:
        if b is None:
            continue
        c = Path(b) / p
        if c.exists():
            return c
    raise SystemExit(f"watermark layer not found: {path_str}")


def _load_wm_layer(path, width_px):
    """Tight RGBA mark -> straight RGB float + alpha float, premultiplied Lanczos to width_px."""
    im = Image.open(path).convert("RGBA")
    h = max(1, int(round(im.height * width_px / im.width)))
    im = im.convert("RGBa").resize((width_px, h), Image.LANCZOS).convert("RGBA")
    arr = np.asarray(im, dtype=np.float32) / 255.0
    return arr[..., :3].copy(), arr[..., 3].copy()


class Watermark:
    """In-film Contact Sheet mark, applied after grade/lens and before grain so the grain passes
    over it. Two states: paper letters + wax dot (dark frames) and ink letters + burnt dot (bright
    frames), chosen from the mean luma under the mark with a smoothed crossfade. Fades in over
    fadeInSec from the first frame and then holds to the end of the film."""

    def __init__(self, cfg, W, H, fps=30.0, base_dirs=None):
        cfg = cfg or {}
        self.enabled = bool(cfg.get("enabled", False))
        self.fps = float(fps)
        self.mix = 0.0
        self.frame_hits = {"paper": 0, "mixed": 0, "ink": 0}
        self._active = False
        if not self.enabled:
            return
        base_dirs = base_dirs or []
        self.W, self.H = W, H
        self.width = int(cfg.get("width", 108))
        self.x = int(cfg.get("x", 96))
        self.y = int(cfg.get("y", 200))
        self.opacity = float(cfg.get("opacity", 0.68))
        self.adaptive = bool(cfg.get("adaptive", True))
        self.low = float(cfg.get("lumaLow", 0.40))
        self.high = float(cfg.get("lumaHigh", 0.62))
        self.pad = int(cfg.get("samplePadding", 18))
        self.fade_in = float(cfg.get("fadeInSec", 0.5))
        self.smooth = float(cfg.get("smooth", 0.22))
        self.force = str(cfg.get("force", "auto")).lower()  # auto | paper | ink
        try:
            p_path = _resolve_asset(cfg["paper"], base_dirs)
            i_path = _resolve_asset(cfg["ink"], base_dirs)
        except KeyError as exc:
            raise SystemExit(f"watermark preset missing layer path: {exc}")
        self.p_rgb, self.p_a = _load_wm_layer(p_path, self.width)
        self.i_rgb, self.i_a = _load_wm_layer(i_path, self.width)
        self.h = self.p_rgb.shape[0]
        self._active = (self.x >= 0 and self.y >= 0 and self.x + self.width <= W and self.y + self.h <= H)

    def apply(self, c, frame_idx):
        if not self._active:
            return c
        x0, y0 = self.x, self.y
        x1, y1 = x0 + self.width, y0 + self.h
        if self.force == "ink":
            target = 1.0
        elif self.force == "paper":
            target = 0.0
        elif self.adaptive:
            sx0, sy0 = max(0, x0 - self.pad), max(0, y0 - self.pad)
            sx1, sy1 = min(self.W, x1 + self.pad), min(self.H, y1 + self.pad)
            l = float(np.mean(c[sy0:sy1, sx0:sx1] @ LUMA))
            u = min(1.0, max(0.0, (l - self.low) / max(1e-6, self.high - self.low)))
            target = u * u * (3.0 - 2.0 * u)
        else:
            target = 0.0
        self.mix += (target - self.mix) * self.smooth
        if self.mix < 0.02:
            self.mix = 0.0 if target == 0.0 else self.mix
        t = frame_idx / self.fps
        fade = 1.0 if self.fade_in <= 0 else min(1.0, max(0.0, t / self.fade_in))
        fade = fade * fade * (3.0 - 2.0 * fade)
        op = self.opacity * fade
        if op <= 1e-6:
            return c
        m = min(1.0, max(0.0, self.mix))
        if m < 0.5:
            self.frame_hits["paper"] += 1
        elif m > 0.98:
            self.frame_hits["ink"] += 1
        else:
            self.frame_hits["mixed"] += 1
        region = c[y0:y1, x0:x1]
        if m < 0.999:
            a = (op * (1.0 - m) * self.p_a)[..., None]
            region = region * (1.0 - a) + self.p_rgb * a
        if m > 0.001:
            a = (op * m * self.i_a)[..., None]
            region = region * (1.0 - a) + self.i_rgb * a
        c[y0:y1, x0:x1] = region
        return c


class Finisher:
    def __init__(self, P, W, H, fps=30.0, wm_base_dirs=None):
        self.P = P
        self.W, self.H = W, H
        self.fps = float(fps)
        self.luts, _ = build_grade_lut(P, 256)  # direct uint8 -> float32 lookup tables
        # vignette mask
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - (W - 1) / 2) / ((W - 1) / 2)) ** 2 + ((yy - (H - 1) / 2) / ((H - 1) / 2)) ** 2) / np.sqrt(2.0)
        v = P["lens"]["vignette"]
        r0 = P["lens"]["vignetteStart"]
        t = np.clip((r - r0) / (1.0 - r0), 0.0, 1.0)
        t = t * t * (3.0 - 2.0 * t)
        self.vig = (1.0 - v * t)[..., None].astype(np.float32)
        self.down = 4
        self.wm = Watermark(P.get("watermark", {}), W, H, fps=fps, base_dirs=wm_base_dirs)

    # -- helpers -----------------------------------------------------------
    def _blur_map(self, m, radius, down):
        H, W = m.shape
        h, w = H // down, W // down
        small = m[: h * down, : w * down].reshape(h, down, w, down).mean(axis=(1, 3))
        small = gaussian_filter(small, sigma=max(0.3, radius / down), mode="nearest")
        img = Image.fromarray(small.astype(np.float32), mode="F").resize((W, H), Image.BICUBIC)
        return np.asarray(img, dtype=np.float32)

    def _chroma(self, frame):
        k = self.P["lens"]["chroma"]
        if k <= 0:
            return frame
        H, W = self.H, self.W
        out = np.empty_like(frame)
        scales = (1.0 + k, 1.0, 1.0 - k)
        for ch, sc in enumerate(scales):
            if sc == 1.0:
                out[..., ch] = frame[..., ch]
                continue
            cw, chh = int(round(W * sc)), int(round(H * sc))
            # sample the channel slightly resized, keeping the centre fixed
            img = Image.fromarray(frame[..., ch].astype(np.float32), mode="F").resize((cw, chh), Image.BICUBIC)
            arr = np.asarray(img, dtype=np.float32)
            canvas = np.empty((H, W), dtype=np.float32)
            if sc > 1.0:
                x0, y0 = (cw - W) // 2, (chh - H) // 2
                canvas[:] = arr[y0:y0 + H, x0:x0 + W]
            else:
                x0, y0 = (W - cw) // 2, (H - chh) // 2
                canvas[:] = arr[0, 0]
                canvas[y0:y0 + chh, x0:x0 + cw] = arr
            out[..., ch] = canvas
        return out

    # -- main per-frame ----------------------------------------------------
    def process(self, frame_u8, frame_idx=0):
        P = self.P
        H, W = self.H, self.W

        # grade + film curve: direct uint8 lookup into 3 float32 LUTs
        c = np.empty((H, W, 3), dtype=np.float32)
        for ch in range(3):
            c[..., ch] = self.luts[ch][frame_u8[..., ch]]

        # highlight isolation for halation / glow / diffusion (display-referred luminance)
        lum = c @ LUMA
        ha = P["halation"]
        if ha["strength"] > 0:
            t = np.clip((lum - ha["threshold"]) / max(1e-4, 1.0 - ha["threshold"]), 0.0, 1.5)
            mask = np.power(t, 1.35) + ha.get("sharp", 0.0) * t
            hmap = self._blur_map(mask, ha["radius"], self.down)
            warm = np.array(ha["warm"], dtype=np.float32)
            c += hmap[..., None] * warm[None, None, :] * ha["strength"]

        gl = P["glow"]
        if gl["strength"] > 0:
            t = np.clip((lum - gl["threshold"]) / max(1e-4, 1.0 - gl["threshold"]), 0.0, 1.5)
            gmap = self._blur_map(t, gl["radius"], 8 if H % 8 == 0 else self.down)
            c += gmap[..., None] * (gl["strength"] * 0.8) * np.array([1.0, 0.93, 0.86], dtype=np.float32)

        # rev 3: Pro-Mist style optical diffusion. A wide, low gaussian of the whole mid/high
        # range screened over the frame: lifts the blacks slightly around light, softens digital
        # edge contrast, leaves a veil that feels like light scattering in the lens.
        df = P.get("diffusion") or {}
        if float(df.get("strength", 0.0)) > 0:
            t = np.clip((lum - df.get("threshold", 0.40)) / max(1e-4, 1.0 - df.get("threshold", 0.40)), 0.0, 1.0)
            dmap = self._blur_map(t, df.get("radius", 96), 8 if H % 8 == 0 else self.down)
            tint = np.array(df.get("tint", [1.0, 0.94, 0.86]), dtype=np.float32)
            veil = (dmap[..., None] * float(df["strength"])) * tint[None, None, :]
            c = 1.0 - (1.0 - c) * (1.0 - veil)

        # soft highlight shoulder so halation never clips hard
        hi = c > 0.86
        if hi.any():
            c = np.where(hi, 0.86 + 0.14 * (1.0 - np.exp(-(c - 0.86) / 0.14)), c)
        np.clip(c, 0.0, 1.0, out=c)

        # lens: chromatic aberration + vignette
        c = self._chroma(c)
        c *= self.vig

        # rev 3: in-film watermark (pre-grain so the grain passes over it; adaptive paper/ink)
        if self.wm.enabled:
            c = self.wm.apply(c, frame_idx)

        # film grain: low-res gaussian resized up (clumps like real grain), luma + cheap chroma
        gr = P["grain"]
        if gr["strength"] > 0:
            size = float(gr["size"])
            rng = np.random.default_rng(int(gr["seed"]) + frame_idx * 7919)
            gh, gw = int(H / size) + 2, int(W / size) + 2
            n1 = rng.standard_normal((gh, gw), dtype=np.float32)
            n1 = np.asarray(Image.fromarray(n1, mode="F").resize((W, H), Image.BICUBIC), dtype=np.float32)[:H, :W]
            l = c @ LUMA
            wgt = 0.55 + gr["shadows"] * 0.45 * (1.0 - l) ** 2 + gr["highlights"] * 0.45 * l ** 2
            amp = float(gr["strength"])
            enc = c + (amp * wgt * n1)[..., None]
            if gr["chroma"] > 0:
                n2 = np.roll(n1, 7, axis=1)
                enc[..., 0] += amp * gr["chroma"] * wgt * (n2 - 0.5 * n1) * 2.2
                enc[..., 2] -= amp * gr["chroma"] * wgt * (n2 - 0.5 * n1) * 1.6
        else:
            enc = c

        # dither and quantise
        rngd = np.random.default_rng(int(gr["seed"]) + frame_idx * 104729 + 17)
        d = (rngd.random((H, W, 1), dtype=np.float32) - 0.5) / 255.0
        out = np.clip(enc + d, 0.0, 1.0)
        return (out * 255.0 + 0.5).astype(np.uint8)


# ---------------------------------------------------------------- still A/B

def run_ab(args, P, base_dirs):
    img = np.asarray(Image.open(args.ab[0]).convert("RGB"))
    H, W = img.shape[:2]
    fin = Finisher(P, W, H, fps=args.fps, wm_base_dirs=base_dirs)
    out = fin.process(img, args.ab_frame)
    Image.fromarray(out).save(args.ab[1])
    if args.split:
        sheet = np.concatenate([img, out], axis=1)
        split_path = os.path.splitext(args.ab[1])[0] + "_ab.jpg"
        Image.fromarray(sheet).save(split_path, quality=92)
        print("ab sheet:", split_path)
    print("graded still:", args.ab[1])


# ---------------------------------------------------------------- pipe mode

def run_pipe(args, P, base_dirs):
    ff = ffmpeg_bin(args.ffmpeg)
    W, H = args.width, args.height
    out_w, out_h = (args.scale or f"{W}:{H}").split("x") if "x" in (args.scale or "") else (args.scale or f"{W}:{H}").split(":")
    out_w, out_h = int(out_w), int(out_h)
    probe_cmd = [os.path.join(os.path.dirname(ff), "ffprobe.exe") if os.path.exists(os.path.join(os.path.dirname(ff), "ffprobe.exe")) else "ffprobe",
                 "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames,r_frame_rate,duration", "-of", "json", args.input]
    info = json.loads(subprocess.run(probe_cmd, capture_output=True, text=True).stdout or "{}")
    st = (info.get("streams") or [{}])[0]
    num, den = (st.get("r_frame_rate", "30/1").split("/") + ["1"])[:2]
    fps = float(num) / float(den or 1)
    total = int(st.get("nb_frames") or 0) or int(round(float(st.get("duration") or 0) * fps))
    start_f = int(round((args.start or 0) * fps))
    end_f = min(total, int(round(args.end * fps))) if args.end else total
    n_frames = max(0, end_f - start_f)
    native = (out_w, out_h) != (W, H)
    print(f"[finish] {args.input}: {W}x{H} @ {fps:g} fps, frames {start_f}..{end_f} ({n_frames}) -> finish native {out_w}x{out_h}"
          + (" (Lanczos prescale)" if native else ""), flush=True)
    if n_frames == 0:
        raise SystemExit("no frames selected")

    # Remotion's bundled ffmpeg has no rawvideo muxer/demuxer: raw frames go through image2pipe,
    # and encoded-input frames are sent as fast PNGs (compress_level=1) through image2pipe too.
    dec = [ff, "-v", "error"]
    if start_f > 0:
        dec += ["-ss", f"{start_f / fps:.6f}"]
    dec += ["-i", args.input, "-frames:v", str(n_frames), "-an",
            "-f", "image2pipe", "-vcodec", "rawvideo", "-pix_fmt", "rgb24", "-"]
    dproc = subprocess.Popen(dec, stdout=subprocess.PIPE, bufsize=10 ** 8)

    audio_args = []
    if args.audio:
        audio_args = ["-i", args.audio]
    # rev 3: --out is optional when --prores is given (ProRes-only pass). On machines near the
    # commit limit, running x264 and prores_ks in the same pass pushed Windows to grow the
    # pagefile by ~8 GB and fill the system drive; a ProRes-only pass followed by a fast
    # H.264 delivery encode from the master keeps memory flat.
    out_path = args.out or None
    eproc = None
    if out_path:
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        # Frames arrive already at out_w x out_h (rev 3 finishes at native 2K); only colour convert here.
        vf = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
        enc_h264 = [ff, "-y", "-v", "error", "-f", "image2pipe", "-vcodec", "png", "-r", f"{fps:g}", "-i", "-"]
        if args.audio and not args.audio_master:
            enc_h264 += ["-i", args.audio, "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2"]
            if args.audio_offset:
                enc_h264 += ["-af", f"adelay={int(args.audio_offset * 1000)}:all=1"]
        enc_h264 += ["-vf", vf, "-c:v", "libx264", "-preset", args.preset_speed, "-crf", str(args.crf), "-maxrate", args.maxrate,
                     "-bufsize", str(int(float(args.maxrate.rstrip("Mk")) * 2)) + args.maxrate[-1],
                     "-profile:v", "high", "-level", "4.2", "-g", str(int(round(fps * 2))),
                     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart",
                     "-metadata", f"title={args.title or ''}", "-metadata", f"comment={args.comment or ''}", out_path]
        eproc = subprocess.Popen(enc_h264, stdin=subprocess.PIPE)

    prores_proc = None
    if args.prores:
        os.makedirs(os.path.dirname(os.path.abspath(args.prores)), exist_ok=True)
        pr = [ff, "-y", "-v", "error", "-f", "image2pipe", "-vcodec", "png", "-r", f"{fps:g}", "-i", "-",
              "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv422p10le", "-c:v", "prores_ks", "-profile:v", "3",
              # rev 3: 1500 bits/MB = ~4.8 GB for this film at 2K (~635 Mbps), well above Apple's
              # ~390 Mbps ProRes 422 HQ reference for 1440x2560p30 (~3 GB). 8000 made an 8-9 GB file
              # and, with the pagefile growing, filled the system drive mid-pass.
              "-threads", "4", "-vendor", "apl0", "-bits_per_mb", "1500",
              "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", args.prores]
        prores_proc = subprocess.Popen(pr, stdin=subprocess.PIPE)
        if args.audio:
            pass  # master stays silent; audio is muxed into the delivery file

    fin = Finisher(P, out_w, out_h, fps=fps, wm_base_dirs=base_dirs)
    if fin.wm.enabled and not fin.wm._active:
        raise SystemExit("watermark is enabled but its box does not fit the finishing frame")
    nbytes = W * H * 3
    t0 = time.time()
    for i in range(n_frames):
        buf = dproc.stdout.read(nbytes)
        if len(buf) < nbytes:
            print(f"[finish] short read at frame {i}, stopping", flush=True)
            break
        fr = np.frombuffer(buf, dtype=np.uint8).reshape(H, W, 3)
        if native:
            fr = np.asarray(Image.fromarray(fr).resize((out_w, out_h), Image.LANCZOS))
        out = fin.process(fr, start_f + i)
        pbuf = io.BytesIO()
        Image.fromarray(out).save(pbuf, format="PNG", compress_level=1)
        b = pbuf.getvalue()
        if eproc:
            eproc.stdin.write(b)
        if prores_proc:
            prores_proc.stdin.write(b)
        if i % 50 == 0 or i == n_frames - 1:
            el = time.time() - t0
            rate = (i + 1) / max(1e-6, el)
            print(f"[finish] {i + 1}/{n_frames}  {rate:.2f} fps  eta {(n_frames - i - 1) / max(rate, 1e-6):.0f}s", flush=True)
    if eproc:
        try:
            eproc.stdin.close()
        except Exception:
            pass
    if prores_proc:
        try:
            prores_proc.stdin.close()
        except Exception:
            pass
    if eproc:
        eproc.wait()
    if prores_proc:
        prores_proc.wait()
    dproc.stdout.close()
    dproc.wait()
    if fin.wm.enabled:
        print(f"[finish] watermark frames: paper {fin.wm.frame_hits['paper']}, mixed {fin.wm.frame_hits['mixed']}, ink {fin.wm.frame_hits['ink']}", flush=True)
    master_result = None
    master_failed = False
    if out_path and args.audio and args.audio_master:
        import audio_master
        print("[finish] audio master gate: bounded AAC candidate loop "
              f"(-14 LUFS +/-1, true peak <= -1 dBTP, max {args.audio_master_attempts} encodes)", flush=True)
        master_result = audio_master.master_and_mux(
            out_path, args.audio, out_path=out_path, ffmpeg=ff,
            audio_offset=args.audio_offset, max_encodes=args.audio_master_attempts)
        before = master_result.get("before")
        after = master_result.get("after")
        if before:
            print("[finish] audio master before: %.2f LUFS / %.2f dBTP"
                  % (before["lufs"], before["true_peak_dbtp"]), flush=True)
        if after:
            print("[finish] audio master after:  %.2f LUFS / %.2f dBTP"
                  % (after["lufs"], after["true_peak_dbtp"]), flush=True)
        print(f"[finish] audio master RESULT: {'PASS' if master_result.get('applied') else 'FAIL'}"
              f" -- {master_result.get('reason')} (attempts {master_result.get('attempts', 0)})", flush=True)
        if not master_result.get("applied"):
            master_failed = True
            if master_result.get("fallback_muxed"):
                print("[finish] note: original audio muxed back; delivery is complete but not master-passing", flush=True)
    target_desc = " + ".join(x for x in [out_path, args.prores] if x)
    print(f"[finish] done in {time.time() - t0:.0f}s -> {target_desc}", flush=True)
    if args.report and (fin.wm.enabled or master_result is not None):
        ws = P.get("watermark", {})
        rep = {"finish": {"preset": args.preset, "finishSize": [out_w, out_h], "frames": n_frames, "seconds": round(time.time() - t0, 1),
                          "diffusion": P.get("diffusion"), "watermark": {k: v for k, v in ws.items() if k not in ("paper", "ink")},
                          "watermarkFrameHits": fin.wm.frame_hits}}
        if master_result is not None:
            rep["audioMaster"] = master_result
        Path(args.report).write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    if master_failed:
        raise SystemExit(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", default=os.path.join(HERE, "..", "presets", "look-lunar-ink.json"))
    ap.add_argument("--set", action="append", help="override preset values, e.g. --set grain.strength=0.02")
    ap.add_argument("--ffmpeg")
    ap.add_argument("--ab", nargs=2, metavar=("IN_PNG", "OUT_PNG"))
    ap.add_argument("--split", action="store_true")
    ap.add_argument("--ab-frame", type=int, default=0, help="frame index for still mode (drives watermark fade/adaptation)")
    ap.add_argument("--in", dest="input")
    ap.add_argument("--out")
    ap.add_argument("--audio")
    ap.add_argument("--audio-offset", type=float, default=0.0)
    ap.add_argument("--audio-master", dest="audio_master", action="store_true", default=True,
                    help="default for new-standard films: encode to a temp AAC candidate, measure it, replace only if -14 LUFS +/-1 and <= -1 dBTP (bounded retries)")
    ap.add_argument("--no-audio-master", "--legacy-audio", dest="audio_master", action="store_false",
                    help="legacy escape for archives: encode AAC directly with no audio master gate (do not use for new-standard films)")
    ap.add_argument("--audio-master-attempts", type=int, default=8,
                    help="max AAC candidate encodes for the audio master gate (1-12, default 8)")
    ap.add_argument("--prores")
    ap.add_argument("--scale", default="1440:2560")
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--crf", default="15")
    ap.add_argument("--maxrate", default="20M")
    ap.add_argument("--preset-speed", default="medium")
    ap.add_argument("--start", type=float)
    ap.add_argument("--end", type=float)
    ap.add_argument("--title", default="")
    ap.add_argument("--comment", default="")
    ap.add_argument("--report", default="")
    args = ap.parse_args()

    base_dirs = [args.preset and os.path.dirname(os.path.abspath(args.preset)), os.getcwd(),
                 os.path.normpath(os.path.join(HERE, "..", "..")), os.path.normpath(os.path.join(HERE, ".."))]
    P = json.loads(json.dumps(DEFAULT_PRESET))
    if args.preset and os.path.exists(args.preset):
        P = deep_update(P, json.load(open(args.preset, "r", encoding="utf-8")))
    P = deep_update(P, parse_overrides(args.set))

    if args.ab:
        run_ab(args, P, base_dirs)
    else:
        if not args.input or (not args.out and not args.prores):
            ap.error("--in and at least one of --out / --prores are required in pipe mode")
        run_pipe(args, P, base_dirs)


if __name__ == "__main__":
    main()
