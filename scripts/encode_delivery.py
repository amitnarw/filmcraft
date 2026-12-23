#!/usr/bin/env python3
"""Encode the YouTube delivery MP4 (H.264 High yuv420p + AAC 320k) from the finished
ProRes master and the mastered mix. Rev 3 finishes ProRes-only (lower memory) and then
runs this fast transcode (ProRes 422 HQ 10-bit -> H.264 8-bit 4:2:0).

    python encode_delivery.py --master out/moon-film-master.mov --audio public/mix.wav \
        --out out/moon-film-2k.mp4 --title "The Moon Gets a Blueprint" --comment "..."

Uses the same x264 settings as finish.py's inline encoder: CRF 15, maxrate 20M, bufsize 40M,
preset medium, profile high, level 4.2, GOP = 2 s, bt709 tags, +faststart.
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FFMPEG = HERE.parent.parent / "projects" / "remotion" / "node_modules" / "@remotion" / "compositor-win32-x64-msvc" / "ffmpeg.exe"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--master", required=True)
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--comment", default="")
    ap.add_argument("--crf", default="15")
    ap.add_argument("--maxrate", default="20M")
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--ffmpeg", default=os.environ.get("FFMPEG") or str(FFMPEG))
    args = ap.parse_args()
    ff = args.ffmpeg if os.path.exists(args.ffmpeg) or args.ffmpeg == "ffmpeg" else "ffmpeg"
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    vf = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
    mb = int(float(args.maxrate.rstrip("Mk")) * 2)
    cmd = [ff, "-y", "-v", "error",
           "-i", str(args.master), "-i", str(args.audio),
           "-map", "0:v:0", "-map", "1:a:0",
           "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2",
           "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf),
           "-maxrate", args.maxrate, "-bufsize", f"{mb}{args.maxrate[-1]}",
           "-profile:v", "high", "-level", "4.2", "-g", str(int(round(args.fps * 2))),
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
           "-movflags", "+faststart",
           "-metadata", f"title={args.title}", "-metadata", f"comment={args.comment}",
           str(out)]
    t0 = time.time()
    print("[encode] " + " ".join(cmd), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-1200:])
        raise SystemExit(f"encode failed ({r.returncode})")
    print(f"[encode] done in {time.time() - t0:.0f}s -> {out} ({out.stat().st_size / 1e6:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
