#!/usr/bin/env python3
"""S3 audit round-1 (F-B8): measure the low-res/compression bias on our own film.

Transcodes the 1080x1920 old Film 003 delivery to 144x256 H.264 ~260 kbps (the
reference transcode profile) with the bundled static ffmpeg, runs the identical
extract.video_features() math on both, and writes the deltas to
data/analysis/s3_transcode_bias.json.

No reference files are modified; the temporary transcode and its contact sheet
are removed afterwards.
"""
import json, subprocess, sys, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import extract  # noqa

SRC = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill\out\power-bill-1080.mp4")
OUT = ROOT / "data" / "analysis"
TMP = ROOT / "tmp" / "film003_144p_test.mp4"


def main():
    if not SRC.exists():
        print("source missing", SRC); return
    TMP.parent.mkdir(exist_ok=True)
    cmd = [str(extract.FFMPEG), "-y", "-v", "error", "-i", str(SRC),
           "-vf", "scale=144:256:flags=bicubic", "-c:v", "libx264", "-preset", "medium",
           "-b:v", "260k", "-maxrate", "300k", "-bufsize", "600k", "-an", str(TMP)]
    subprocess.run(cmd, check=True)
    sz = SRC.stat().st_size
    tsz = TMP.stat().st_size
    dur = 85.63
    print(f"transcode: {sz/1e6:.1f} MB -> {tsz/1e6:.2f} MB  (src {sz*8/dur/1000:.0f} kbps -> {tsz*8/dur/1000:.0f} kbps avg)")
    v144, contact = extract.video_features(TMP, "zack", None)
    # remove the test contact sheet & temp mp4 so contact/ stays clean
    cpath = ROOT / contact
    try:
        cpath.unlink()
    except Exception:
        pass
    try:
        TMP.unlink()
    except Exception:
        pass
    v1080 = json.loads((ROOT / "data" / "ours" / "film003_video.json").read_text(encoding="utf-8"))["video"]
    keys = ["brightness_mean", "contrast_mean", "saturation_mean", "colorfulness_mean", "warmcool_mean",
            "edge_density_mean", "motion_mean_px", "motion_p90_px", "motion_frac_strong"]
    res = {"source": str(SRC), "transcode": "144x256 H.264 ~260 kbps, 30 fps, no audio", "metrics": {}}
    for k in keys:
        a = float(v1080[k]); b = float(v144[k])
        res["metrics"][k] = {"hd_1080": round(a, 4), "lr_144": round(b, 4), "pct_change": round((b - a) / a * 100, 2)}
        print(f"  {k:20s} 1080={a:8.4f}  144p={b:8.4f}  {res['metrics'][k]['pct_change']:+.1f}%")
    import numpy as np
    hd = np.asarray(v1080["hist_diff_series"], dtype=float); lr = np.asarray(v144["hist_diff_series"], dtype=float)
    res["hist_diff_mean"] = {"hd_1080": round(float(hd.mean()), 4), "lr_144": round(float(lr.mean()), 4),
                             "pct_change": round((float(lr.mean()) - float(hd.mean())) / float(hd.mean()) * 100, 1)}
    print("  hist_diff_mean", res["hist_diff_mean"])
    res["note"] = "One transcode trial; codec/preset noise ~±0.5-1%. Reference clips are 144x256/202x360 low-bitrate, so their edge density and motion are understated and histogram-change metrics inflated relative to 1080p footage."
    (OUT / "s3_transcode_bias.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("wrote", OUT / "s3_transcode_bias.json")


if __name__ == "__main__":
    main()
