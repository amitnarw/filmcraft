#!/usr/bin/env python3
"""Measure Film 003's picture with the same video features as the references."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import extract  # noqa

PB = Path(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill")
out = ROOT / "data" / "ours"
out.mkdir(parents=True, exist_ok=True)
v = PB / "out" / "power-bill-1080.mp4"
# copy so the contact sheet is named film003
tmp = extract.RAW / "film003.mp4"
import shutil
if not tmp.exists():
    shutil.copy(v, tmp)
try:
    vf, contact = extract.video_features(tmp, "zack", None)
finally:
    pass
rec = {"id": "film003", "platform": "ours", "title": "Film 003 Your power bill is paying for AI (old delivery)", "video": vf,
       "contact_sheet": contact}
(out / "film003_video.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
print({k: vf[k] for k in ["duration_s", "n_cuts", "cuts_per_min", "median_shot_s", "shot_lengths_s", "motion_mean_px",
                          "motion_p90_px", "motion_frac_strong", "brightness_mean", "contrast_mean", "saturation_mean",
                          "colorfulness_mean", "warmcool_mean", "edge_density_mean"]})
print("contact ->", contact)
# remove copied video, keep contact
try:
    tmp.unlink()
except Exception:
    pass
