#!/usr/bin/env python3
"""flash_check.py - frame-level exposure QA for rendered films (white flashes,
dark impact frames and fade ramps).

WHAT IT DOES
  Decodes every native frame of a video with OpenCV (no ffmpeg/ffprobe needed on
  PATH), converts to a small gray grid and records one mean luma value per frame
  (0-255, native fps). It then reports:
    * WHITE_FLASH  - luma rises > --white-dev above the rolling local median
                     for 1+ frames, then falls back (2026 refs: rare).
    * DARK_IMPACT  - luma drops > --dark-dev below the rolling local median
                     for 1+ frames, then returns (brief black/impact frames).
    * FADE_RAMP    - a mostly monotonic luma window of >= --fade-delta over
                     0.20-1.00 s that reaches/leaves near-black (< --black-level)
                     or near-white (> --white-level). This is the 07 study's
                     window definition: it also matches a ~1 s hold that ends in
                     a step (old Film 003's 4 "fade ramps" are such holds). Set
                     --fade-active 0.5 to reject long flat-hold + step windows
                     (short abrupt black hits can still show as a 0.2 s ramp).

  The definitions mirror the Filmcraft 2026 reference study so results are
  comparable with its norms (n=12 2026 Zack D. Films Shorts + old Film 003):
    research/2026-12-24-reference-study/07-frame-level-motion-captions.md
    (sections 0 #11, 5 and comparison table), and the Film 003 target in
    research/2026-12-24-reference-study/05-synthesis-film003-rebuild-spec.md 6.5.

REFERENCE NORMS (measured, 12 clips, 457.6 s, native 30 fps)
  white flashes : 3/12 clips, 1 each, +32..43 luma, 1-3 frames
  dark impacts  : 16 in 11/12 clips, median 1/clip (mean 1.33, max 4), 1-5 frames
  fade ramps    : 12 in 5/12 clips, 0-4/clip, 0.3-1.0 s; old Film 003 has 4 (~1 s)
  House target  : 0-1 white flash total, <=1 fade ramp <=0.3 s, optional 1 dark
                  impact inside a snap reframe, no per-cut flash template.

USAGE (Windows, system Python 3.11 with cv2 + numpy; no other deps)
  python scripts/flash_check.py VIDEO.mp4
  python scripts/flash_check.py VIDEO.mp4 --json out.json
  python scripts/flash_check.py VIDEO.mp4 --csv luma.csv --max-fades 1
  python scripts/flash_check.py VIDEO.mp4 --white-dev 30 --dark-dev 25 --any

EXIT CODES
  0  pass: no event class exceeds its budget
  1  gate fail: white flashes > --max-white, dark impacts > --max-dark, or
     fade ramps > --max-fades (with defaults: >1 white, >4 dark, >1 fade).
     --any fails on the first detected event of any class (strict, original
     single-flash-checker behaviour).
  2  could not open/decode the file, or no frames decoded.

THRESHOLDS / BUDGETS (all configurable)
  --white-dev 25     rise above local median for a white-flash frame
  --dark-dev 25      fall below local median for a dark-impact frame
  --window N         rolling median window in frames (default ~11 at 30 fps)
  --fade-delta 45    minimum |luma change| across a fade ramp
  --fade-min 0.20    minimum fade duration in seconds
  --fade-max 1.00    maximum fade duration in seconds
  --fade-mono 0.70   minimum fraction of steps moving in the ramp direction
  --fade-active 0.0  minimum fraction of smoothed steps moving >= 0.25 luma
                     per frame in the ramp direction (0 = 07 study behaviour;
                     try 0.5 for gradual-only fades)
  --black-level 22   luma below which a frame counts as near-black
  --white-level 235  luma above which a frame counts as near-white
  --max-white 1 / --max-dark 4 / --max-fades 1   gate budgets
  --grid-height 480  analysis grid height (aspect kept; 1080x1920 -> 270x480)

ATTRIBUTION
  The original idea and CLI shape (per-frame luma scan for near-white frames
  and local luma jumps, non-zero exit for render gates) are adapted from
  "flash_check.py" in AustinZ21/cinematic-skills (still-to-film/scripts/),
  reviewed in Filmcraft research/2026-12-25-tool-review/T15-cinematic-skills.md.
  This file is a clean rewrite for cv2/numpy that adds dark-impact and
  fade-ramp detection plus reference-norm budgets.

  MIT License - Copyright (c) 2026 AustinZ21

  Permission is hereby granted, free of charge, to any person obtaining a copy
  of this software and associated documentation files (the "Software"), to deal
  in the Software without restriction, including without limitation the rights
  to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
  copies of the Software, and to permit persons to whom the Software is
  furnished to do so, subject to the following conditions:

  The above copyright notice and this permission notice shall be included in all
  copies or substantial portions of the Software.

  THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
  IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
  FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
  AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
  LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
  OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
  SOFTWARE.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np

# Measured 2026 reference norms (07-frame-level-motion-captions.md sections 0 #11, 5).
REFERENCE_NORMS = {
    "source": "Filmcraft research 2026-12-24-reference-study/07-frame-level-motion-captions.md "
              "sections 0 #11 and 5 (n=12 2026 refs, 457.6 s, native ~30 fps; Film 003 85.63 s)",
    "white_flash": {
        "clips_with_any": "3/12",
        "per_clip": "1 each in 3 clips; 0 in 9/12",
        "dev_luma": "+32 to +43",
        "frames": "1-3",
        "house_target": "0-1 white flash total, never a per-cut template",
    },
    "dark_impact": {
        "total": 16,
        "clips_with_any": "11/12",
        "per_clip_median": 1,
        "per_clip_mean": 1.33,
        "per_clip_max": 4,
        "frames": "1-5",
        "house_target": "optional 1 brief impact (1-5 frames) inside a snap reframe",
    },
    "fade_ramp": {
        "total": 12,
        "clips_with_any": "5/12",
        "per_clip_median": 0,
        "per_clip_max": 4,
        "dur_s": "0.3-1.0",
        "house_target": "<=1 fade ramp <=0.3 s",
        "old_film003": "4 ramps ~1 s at 4.90-5.90, 28.17-29.17, 30.37-31.37, 53.60-54.60 s",
    },
}

FADE_LENGTH_STEPS_S = (0.20, 0.30, 0.40, 0.60, 0.80, 1.00)


def moving_average(x: np.ndarray, w: int) -> np.ndarray:
    """Edge-padded moving average (output length == len(x))."""
    if w <= 1:
        return x.astype(np.float64, copy=True)
    left = w // 2
    right = w - 1 - left
    xp = np.pad(x, (left, right), mode="edge")
    return np.convolve(xp, np.ones(w) / w, mode="valid")


def rolling_median(x: np.ndarray, w: int) -> np.ndarray:
    """Rolling median with edge padding (output length == len(x))."""
    w = max(3, int(w) | 1)
    pad = w // 2
    xp = np.pad(x, (pad, pad), mode="edge")
    return np.array([np.median(xp[i:i + w]) for i in range(len(x))], dtype=np.float64)


def find_fade_ramps(luma: np.ndarray, fps: float, delta_min: float, mono_min: float,
                    black: float, white: float, active_min: float = 0.0) -> list[dict]:
    """Ramp detector following the study definition: a mostly monotonic luma move
    of >= delta_min over 0.20-1.00 s that ends or starts near black/white.
    active_min > 0 additionally requires that fraction of smoothed frames to
    move >= 0.25 luma in the ramp direction (rejects hold-then-step windows)."""
    n = len(luma)
    smooth = moving_average(luma, max(1, int(round(0.10 * fps))))
    lengths = sorted({max(2, int(round(s * fps))) for s in FADE_LENGTH_STEPS_S})
    ramps: list[dict] = []
    i = 0
    used_until = -1
    while i < n:
        best = None
        for length in lengths:
            if i + length >= n:
                continue
            seg = smooth[i:i + length + 1]
            delta = float(seg[-1] - seg[0])
            if abs(delta) < delta_min:
                continue
            dif = np.diff(seg)
            mono = float(np.mean(dif >= -1.0) if delta > 0 else np.mean(dif <= 1.0))
            if mono < mono_min:
                continue
            if active_min > 0:
                moving = float(np.mean(dif >= 0.25) if delta > 0 else np.mean(dif <= -0.25))
                if moving < active_min:
                    continue
            start_v, end_v = float(seg[0]), float(seg[-1])
            touches = ((end_v < black and delta < 0) or (end_v > white and delta > 0)
                       or (start_v < black and delta > 0) or (start_v > white and delta < 0))
            if touches:
                best = (length, delta, start_v, end_v, mono)
                break
        if best and i > used_until:
            length, delta, start_v, end_v, mono = best
            if start_v < black and delta > 0:
                kind = "fade_in"
            elif end_v < black and delta < 0:
                kind = "fade_out"
            elif end_v > white and delta > 0:
                kind = "to_white"
            else:
                kind = "from_white"
            ramps.append({
                "kind": kind,
                "t_start": round(i / fps, 3),
                "t_end": round((i + length) / fps, 3),
                "dur_s": round(length / fps, 3),
                "frame_start": i,
                "frame_end": i + length,
                "frames": length,
                "delta": round(delta, 1),
                "start_luma": round(float(luma[i]), 1),
                "end_luma": round(float(luma[i + length]), 1),
                "start_luma_smooth": round(start_v, 1),
                "end_luma_smooth": round(end_v, 1),
                "mono": round(mono, 2),
            })
            used_until = i + length - 1
            i += length
        else:
            i += 1
    return ramps


def find_spikes(luma: np.ndarray, fps: float, window: int, white_dev: float,
                dark_dev: float) -> tuple[list[dict], list[dict]]:
    """Runs where luma sits > white_dev above / > dark_dev below its rolling median."""
    local_med = rolling_median(luma, window)
    dev = luma - local_med
    n = len(luma)

    def collect(mask: np.ndarray, sign: int) -> list[dict]:
        events: list[dict] = []
        i = 0
        while i < n:
            if mask[i]:
                j = i
                while j < n and mask[j]:
                    j += 1
                seg = dev[i:j]
                events.append({
                    "t_start": round(i / fps, 3),
                    "t_end": round((j - 1) / fps, 3),
                    "dur_s": round((j - i) / fps, 3),
                    "frame_start": i,
                    "frame_end": j - 1,
                    "frames": j - i,
                    "peak_dev": round(float(seg.max() if sign > 0 else seg.min()), 1),
                    "peak_luma": round(float(luma[i:j].max() if sign > 0 else luma[i:j].min()), 1),
                    "local_median": round(float(local_med[i:j][int(np.argmax(seg) if sign > 0 else np.argmin(seg))]), 1),
                })
                i = j
            else:
                i += 1
        return events

    return collect(dev > white_dev, +1), collect(dev < -dark_dev, -1)


def analyze(path: Path, grid_height: int = 480, window: int = 0,
            white_dev: float = 25.0, dark_dev: float = 25.0, fade_delta: float = 45.0,
            fade_min: float = 0.20, fade_max: float = 1.00, fade_mono: float = 0.70,
            fade_active: float = 0.0, black: float = 22.0, white: float = 235.0) -> dict:
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise RuntimeError(f"could not open video: {path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    if not np.isfinite(fps) or fps <= 0:
        fps = 30.0
    src_w = int(round(cap.get(cv2.CAP_PROP_FRAME_WIDTH)))
    src_h = int(round(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))
    grid_h = max(32, int(grid_height))
    grid_w = max(16, int(round(grid_h * (src_w / src_h)))) if src_w > 0 and src_h > 0 else int(round(grid_h * 9 / 16))

    means: list[float] = []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if frame.ndim == 3:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        else:
            gray = frame
        small = cv2.resize(gray, (grid_w, grid_h), interpolation=cv2.INTER_AREA)
        means.append(float(cv2.mean(small)[0]))
    cap.release()

    n = len(means)
    if n == 0:
        raise RuntimeError(f"no frames decoded: {path}")
    luma = np.asarray(means, dtype=np.float64)
    duration = n / fps
    win = int(window) if window and window > 0 else max(5, int(round(fps * 11.0 / 30.0)) | 1)
    win = max(3, win | 1)

    white_flashes, dark_impacts = find_spikes(luma, fps, win, white_dev, dark_dev)
    fade_ramps = [r for r in find_fade_ramps(luma, fps, fade_delta, fade_mono, black, white, fade_active)
                  if fade_min - 1e-9 <= r["dur_s"] <= fade_max + 1e-9]
    local_med = rolling_median(luma, win)
    dev = luma - local_med

    return {
        "file": str(path),
        "decoded": {
            "frames": n, "fps": round(float(fps), 3), "duration_s": round(duration, 3),
            "source_width": src_w, "source_height": src_h,
            "luma_grid": f"{grid_w}x{grid_h}",
        },
        "luma_stats": {
            "mean": round(float(luma.mean()), 1),
            "median": round(float(np.median(luma)), 1),
            "std": round(float(luma.std()), 1),
            "min": round(float(luma.min()), 1),
            "max": round(float(luma.max()), 1),
            "p5": round(float(np.percentile(luma, 5)), 1),
            "p95": round(float(np.percentile(luma, 95)), 1),
            "near_black_frames_lt_black": int(np.count_nonzero(luma < black)),
            "near_white_frames_gt_white": int(np.count_nonzero(luma > white)),
        },
        "thresholds": {
            "window_frames": win, "window_s": round(win / fps, 3),
            "white_dev": white_dev, "dark_dev": dark_dev,
            "fade_delta": fade_delta, "fade_min_s": fade_min, "fade_max_s": fade_max,
            "fade_mono": fade_mono, "fade_active": fade_active,
            "black_level": black, "white_level": white,
        },
        "events": {
            "white_flashes": white_flashes,
            "dark_impacts": dark_impacts,
            "fade_ramps": fade_ramps,
        },
        "counts": {
            "white_flashes": len(white_flashes),
            "dark_impacts": len(dark_impacts),
            "fade_ramps": len(fade_ramps),
            "all_events": len(white_flashes) + len(dark_impacts) + len(fade_ramps),
        },
        "reference_norms": REFERENCE_NORMS,
        "_series": {"luma": luma, "local_median": local_med, "dev": dev, "fps": fps},
    }


def _fmt_event_rows(result: dict) -> list[str]:
    rows: list[tuple[float, str, str]] = []
    for e in result["events"]["white_flashes"]:
        rows.append((e["t_start"], "WHITE_FLASH",
                     f"{e['frames']:>6d}  {e['dur_s']:>6.3f}  dev {e['peak_dev']:+6.1f}     peak {e['peak_luma']:6.1f}   (local {e['local_median']:.1f})"))
    for e in result["events"]["dark_impacts"]:
        rows.append((e["t_start"], "DARK_IMPACT",
                     f"{e['frames']:>6d}  {e['dur_s']:>6.3f}  dev {e['peak_dev']:+6.1f}     min  {e['peak_luma']:6.1f}   (local {e['local_median']:.1f})"))
    for e in result["events"]["fade_ramps"]:
        rows.append((e["t_start"], "FADE_RAMP",
                     f"{e['frames']:>6d}  {e['dur_s']:>6.3f}  delta {e['delta']:+6.1f}   {e['start_luma']:6.1f} -> {e['end_luma']:6.1f}  {e['kind']} (mono {e['mono']:.2f})"))
    rows.sort(key=lambda r: r[0])
    out = []
    for t, name, detail in rows:
        out.append(f"{t:8.3f}  {name:<12}  {detail}")
    return out


def print_report(result: dict, budgets: dict, verdict: dict) -> None:
    d = result["decoded"]
    s = result["luma_stats"]
    c = result["counts"]
    th = result["thresholds"]
    print(f"flash_check: {result['file']}")
    print(f"  {d['source_width']}x{d['source_height']} -> {d['luma_grid']} gray | "
          f"{d['frames']} frames @ {d['fps']:.3f} fps | {d['duration_s']:.2f} s")
    print(f"  luma 0-255: mean {s['mean']:.1f} | median {s['median']:.1f} | std {s['std']:.1f} | "
          f"min {s['min']:.1f} | p5 {s['p5']:.1f} | p95 {s['p95']:.1f} | max {s['max']:.1f}")
    print(f"  near-black (<{th['black_level']:.0f}): {s['near_black_frames_lt_black']} frames | "
          f"near-white (>{th['white_level']:.0f}): {s['near_white_frames_gt_white']} frames")
    print(f"  thresholds: white>+{th['white_dev']:.0f}, dark>-{th['dark_dev']:.0f} "
          f"(rolling median {th['window_frames']} f = {th['window_s']:.2f} s) | "
          f"fade >={th['fade_delta']:.0f} luma over {th['fade_min_s']:.2f}-{th['fade_max_s']:.2f} s, "
          f"mono >={th['fade_mono']:.2f}, active >={th['fade_active']:.2f}, "
          f"reaches <{th['black_level']:.0f} or >{th['white_level']:.0f}")
    print()
    print(f"  {'class':<12} {'n':>3}  {'budget':<9} {'status':<5}  2026 reference norm (07, n=12)")
    print(f"  {'-' * 12} {'-' * 3}  {'-' * 9} {'-' * 5}  {'-' * 58}")
    norms = result["reference_norms"]
    rows = [
        ("white_flashes", "white flash", "3/12 clips, 1 each, +32..+43 luma, 1-3 frames"),
        ("dark_impacts", "dark impact", "16 in 11/12 clips, 0-4/clip (median 1), 1-5 frames"),
        ("fade_ramps", "fade ramp", "12 in 5/12 clips, 0-4/clip, 0.3-1.0 s; old Film 003: 4"),
    ]
    budget_by_key = {"white_flashes": budgets["max_white"], "dark_impacts": budgets["max_dark"],
                     "fade_ramps": budgets["max_fades"]}
    for key, name, norm in rows:
        flag = "FAIL" if verdict["failed_classes"].get(key, False) else "ok"
        print(f"  {name:<12} {c[key]:>3}  <={budget_by_key[key]:<7} {flag:<5}  {norm}")
    print(f"  house target (05 6.5): {norms['white_flash']['house_target']}; "
          f"{norms['dark_impact']['house_target']}; {norms['fade_ramp']['house_target']}")
    print()

    if not _fmt_event_rows(result):
        print("  events: none above threshold")
    else:
        print(f"  {'time':>8}  {'type':<12}  {'frames':>6}  {'dur_s':>6}  {'metric':<18}  luma / detail")
        print(f"  {'-' * 8}  {'-' * 12}  {'-' * 6}  {'-' * 6}  {'-' * 18}  {'-' * 44}")
        for line in _fmt_event_rows(result):
            print("  " + line)
    print()
    print(f"  verdict: {verdict['status']}" + (f" ({verdict['reason']})" if verdict["reason"] else ""))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Frame-level exposure QA: white flashes, dark impact frames, fade ramps.",
        epilog="Attribution: clean rewrite after flash_check.py in AustinZ21/cinematic-skills "
               "(MIT, Copyright (c) 2026 AustinZ21); see docstring and T15 review.",
    )
    ap.add_argument("video", help="video file (mp4/mov/mkv/webm as OpenCV can decode)")
    ap.add_argument("--json", metavar="OUT.json", help="write full results as JSON")
    ap.add_argument("--csv", metavar="OUT.csv", help="write per-frame t,luma,local_median,dev at native fps")
    ap.add_argument("--grid-height", type=int, default=480, help="analysis grid height, aspect kept (default 480)")
    ap.add_argument("--window", type=int, default=0,
                    help="rolling median window in frames (default ~11 at 30 fps, scaled by fps)")
    ap.add_argument("--white-dev", type=float, default=25.0, help="white flash: rise above local median (default 25)")
    ap.add_argument("--dark-dev", type=float, default=25.0, help="dark impact: drop below local median (default 25)")
    ap.add_argument("--fade-delta", type=float, default=45.0, help="fade ramp: minimum |luma change| (default 45)")
    ap.add_argument("--fade-min", type=float, default=0.20, help="fade ramp: minimum seconds (default 0.20)")
    ap.add_argument("--fade-max", type=float, default=1.00, help="fade ramp: maximum seconds (default 1.00)")
    ap.add_argument("--fade-mono", type=float, default=0.70, help="fade ramp: minimum monotonic fraction (default 0.70)")
    ap.add_argument("--fade-active", type=float, default=0.0,
                    help="fade ramp: minimum fraction of smoothed frames moving >=0.25 luma/frame in ramp direction "
                         "(default 0.0 = 07 study; try 0.5 for gradual-only fades)")
    ap.add_argument("--black-level", type=float, default=22.0, help="near-black luma level (default 22)")
    ap.add_argument("--white-level", type=float, default=235.0, help="near-white luma level (default 235)")
    ap.add_argument("--max-white", type=int, default=1, help="fail when white flashes > N (default 1)")
    ap.add_argument("--max-dark", type=int, default=4, help="fail when dark impacts > N (default 4; 2026 ref max per clip)")
    ap.add_argument("--max-fades", type=int, default=1, help="fail when fade ramps > N (default 1; house target)")
    ap.add_argument("--any", action="store_true", help="fail on ANY detected white flash, dark impact or fade ramp")
    args = ap.parse_args(argv)

    path = Path(args.video)
    if not path.is_file():
        print(f"flash_check: file not found: {path}", file=sys.stderr)
        return 2
    try:
        result = analyze(path, grid_height=args.grid_height, window=args.window,
                         white_dev=args.white_dev, dark_dev=args.dark_dev,
                         fade_delta=args.fade_delta, fade_min=args.fade_min,
                         fade_max=args.fade_max, fade_mono=args.fade_mono,
                         fade_active=args.fade_active,
                         black=args.black_level, white=args.white_level)
    except Exception as exc:  # noqa: BLE001 - report decode/setup errors cleanly
        print(f"flash_check: {exc}", file=sys.stderr)
        return 2

    c = result["counts"]
    budgets = {"max_white": args.max_white, "max_dark": args.max_dark, "max_fades": args.max_fades, "any": args.any}
    result["budgets"] = budgets
    failed = {
        "white_flashes": c["white_flashes"] > args.max_white,
        "dark_impacts": c["dark_impacts"] > args.max_dark,
        "fade_ramps": c["fade_ramps"] > args.max_fades,
    }
    if args.any:
        for key in failed:
            failed[key] = failed[key] or c[key] > 0
    reasons = []
    if args.any:
        if c["white_flashes"] > 0:
            reasons.append(f"white flashes detected: {c['white_flashes']} (--any)")
        if c["dark_impacts"] > 0:
            reasons.append(f"dark impacts detected: {c['dark_impacts']} (--any)")
        if c["fade_ramps"] > 0:
            reasons.append(f"fade ramps detected: {c['fade_ramps']} (--any)")
    else:
        if failed["white_flashes"]:
            reasons.append(f"white flashes {c['white_flashes']} > {args.max_white}")
        if failed["dark_impacts"]:
            reasons.append(f"dark impacts {c['dark_impacts']} > {args.max_dark}")
        if failed["fade_ramps"]:
            reasons.append(f"fade ramps {c['fade_ramps']} > {args.max_fades}")
    verdict = {
        "status": "FAIL" if any(failed.values()) else "PASS",
        "reason": "; ".join(reasons),
        "failed_classes": failed,
        "exit_code": 1 if any(failed.values()) else 0,
    }
    result["verdict"] = verdict
    print_report(result, budgets, verdict)

    series = result.pop("_series")
    if args.csv:
        csv_path = Path(args.csv)
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        arr = np.column_stack([
            np.arange(len(series["luma"])) / series["fps"],
            series["luma"], series["local_median"], series["dev"],
        ])
        np.savetxt(csv_path, arr, delimiter=",", header="t,luma,local_median,dev", comments="", fmt="%.3f")
        result["csv"] = str(csv_path)
        print(f"  csv: {csv_path}")
    if args.json:
        json_path = Path(args.json)
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(result, indent=2, ensure_ascii=True), encoding="utf-8")
        print(f"  json: {json_path}")
    return verdict["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
