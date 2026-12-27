#!/usr/bin/env python3
"""S3 audit round-1 (F-B1, F-B13): direct sheet-read setup and location counts for the 25 2026 clips.

Manual reading of the 1 s contact sheets (same sheets as s3_sheet_changes.py):
  setups    = number of visibly distinct camera set-ups / compositions (a new framing,
              insert, cutaway or graphic-led view counts; a continuing shot that only
              moves or swaps a caption does not).
  locations = distinct places / time-periods / worlds (e.g. taxi interior, 1980s porch,
              night map; anatomy interior and river bank count separately).
Counts are LOWER BOUNDS at 1 s resolution and subjective +/-2. They are reading aids,
not machine measurements. Durations are read from data/zack/<id>.json.
Compares against the 16-setups / 44.8 s blueprint rate. Writes data/analysis/s3_setups.json.
"""
import json, sys
from pathlib import Path
import numpy as np
import cv2

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# id: (setups, locations, short note)
READ = {
    "l6wc3_g3phc": (15, 3, "lavatory / cabin aisle + exterior wing; sign, ashtray, bin-circle, suit-man inserts"),
    "8H_kI3jisUc": (12, 2, "classroom + paper/answer-sheet macro world; ceiling grid, cloud-vignette inserts"),
    "bxVmMexAjII": (14, 8, "night taxi + street, day street, 1980s house/porch/living room, office, night taxi, aerial map"),
    "f4maj812xzQ": (9, 1, "single cyan studio + sofa; device close-ups with arrow/trail overlays"),
    "HPz6XuudIVo": (11, 5, "CT room, monitor room, 3D-printer bench, dark speaker studio, white reaction studio"),
    "zHEC3ojOCA0": (14, 6, "cartoon cabin, gamer room, forum screen, inventor office, desktop/taskbar, dark animatronic stage"),
    "2n5x7gSqNYE": (8, 2, "cafeteria line/counter/table zones + screen-only icon/black tiles"),
    "Wan3zZ2efH0": (20, 12, "pavement, subway entrance/car/platform/stairs, laptop, true-crime cards, night apartment, park/pergola/grass"),
    "GwgYkoaKcGI": (14, 2, "arena stands/court + macro ball/cross-section world"),
    "mCQOfy300tw": (14, 5, "space Earth/sun, blue tabletop, eraser/cutaway macros, space pencil"),
    "ku7gilLtrM8": (16, 8, "cabin, snowy village, space numbers, sleigh sky, chimney grotto, blue kitchen, bin courtyard, forest"),
    "aMG9oMNiRXg": (15, 3, "seabed, control room, exterior/deck + porthole macro"),
    "aqI-PuWGJi0": (12, 5, "sky/mast exterior, catwalk, look-down facade, 1930s office, Chrysler skyline"),
    "68QZgeWnMYo": (13, 1, "one continuous desert; perched/flying/run/tussle set-ups"),
    "nPMfBDL6FN8": (13, 2, "savanna + safari jeep; number-overlay set-ups"),
    "ltCg_3LlvkU": (18, 9, "yard/tank, car/tracker, phone, dark room, living room, washroom, desk, aerial barn, barn scan"),
    "fRB508Qj3eQ": (8, 2, "stove/counter, fridge interior, assembled bowls"),
    "E3eEJiceNrY": (11, 2, "blue workshop + dark puppet stage; scale/fur macros"),
    "IqXzCiuX2ck": (14, 7, "blue door, dim interior, street, morgue hall, office/desk, blue house/kitchen, yard"),
    "5hmhXdPHfW8": (12, 5, "timber structure, racecourse, results board, office/breakroom, blue living room"),
    "l5sMyR89wBE": (12, 4, "river bank, underwater, mouth/throat anatomy, dusk police shore"),
    "ubVMxzXaCcY": (11, 4, "snow mountain, helicopter sky, gallery, real Everest"),
    "N0YLXIQ9wVI": (11, 1, "single cyan studio set; box, resin, clamps, vise, presentation"),
    "XJdpCq0ZOLo": (12, 2, "top-down paper table + kids against sky"),
    "rQ64SjmogKg": (14, 4, "apartment, medical macro, game hangar, monitor over-shoulder"),
}


def main():
    recs = {}
    for cid in READ:
        p = ROOT / "data" / "zack" / f"{cid}.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        recs[cid] = {"duration_s": d["video"]["duration_s"], "setups": READ[cid][0], "locations": READ[cid][1],
                     "note": READ[cid][2], "date": str(d.get("upload_date"))}

    def dist(xs):
        return {"n": len(xs), "p10": round(float(np.percentile(xs, 10)), 2), "median": round(float(np.median(xs)), 2),
                "mean": round(float(np.mean(xs)), 2), "p90": round(float(np.percentile(xs, 90)), 2), "min": round(float(np.min(xs)), 2), "max": round(float(np.max(xs)), 2)}

    setups = [v["setups"] for v in recs.values()]
    locs = [v["locations"] for v in recs.values()]
    dur = [v["duration_s"] for v in recs.values()]
    spm = [v["setups"] / (v["duration_s"] / 60.0) for v in recs.values()]
    # setup duration implied by sheet counts
    sps = [v["duration_s"] / v["setups"] for v in recs.values()]
    res = {
        "note": "manual sheet-read counts (1 s tiles, lower bounds, +/-2); see docstring",
        "n": len(recs),
        "setups": dist(setups),
        "locations": dist(locs),
        "duration_s": dist(dur),
        "setups_per_min": dist(spm),
        "mean_setup_duration_s": dist(sps),
        "single_set_clips": [k for k, v in recs.items() if v["locations"] == 1],
        "multi_set_clips_ge3_locations": [k for k, v in recs.items() if v["locations"] >= 3],
        "clips_ge15_setups": [k for k, v in recs.items() if v["setups"] >= 15],
        "blueprint_16_setups_44p8s_per_min": round(16 / (44.8 / 60.0), 2),
        "blueprint_setup_duration_s": round(44.8 / 16, 2),
        "clips": recs,
    }
    (OUT / "s3_setups.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    for k in ("setups", "locations", "duration_s", "setups_per_min", "mean_setup_duration_s"):
        print(k, res[k])
    print("single-set:", res["single_set_clips"])
    print(">=3 locations:", len(res["multi_set_clips_ge3_locations"]), res["multi_set_clips_ge3_locations"])
    print(">=15 setups:", res["clips_ge15_setups"])
    print("blueprint 16/44.8 =", res["blueprint_16_setups_44p8s_per_min"], "per min; setup dur", res["blueprint_setup_duration_s"])
    # fraction of 1 s steps in the raw-jump rate vs setups
    print("mean setups/44.8s equivalent at mean density:", round(res["setups_per_min"]["mean"] * 44.8 / 60.0, 1))


if __name__ == "__main__":
    main()
