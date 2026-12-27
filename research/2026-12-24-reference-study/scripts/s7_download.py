"""S7: download 12 recent 2026 Zack D. Films Shorts (video-only, <=720p AVC mp4).

Usage: python scripts/s7_download.py
Reads metadata from data/zack/<id>.json, writes data/analysis/s7_manifest.json.
Raw files go to data/raw_s7/<id>.mp4 and are deleted by s7_extract.py after
features are computed.
"""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw_s7")
OUT = os.path.join(ROOT, "data", "analysis", "s7_manifest.json")
os.makedirs(RAW, exist_ok=True)

# 12 clips, 2026 only (skip fRB508Qj3eQ, silent outlier), mixed views/topics/dates.
IDS = [
    "l5sMyR89wBE",  # 2026-03-14, 7.0M, medical / choking
    "N0YLXIQ9wVI",  # 2026-06-14, 13.1M, craft / box cutter
    "XJdpCq0ZOLo",  # 2026-08-12, 10.5M, game / black hole
    "ltCg_3LlvkU",  # 2026-10-07, 9.4M, crime / tank
    "68QZgeWnMYo",  # 2026-10-15, 12.1M, nature / hawks
    "GwgYkoaKcGI",  # 2026-11-14, 12.2M, sport / basketball
    "mCQOfy300tw",  # 2026-12-20, 5.8M, physics / pencil
    "ku7gilLtrM8",  # 2026-12-21, 9.0M, holiday / Santa
    "zHEC3ojOCA0",  # 2026-12-22, 7.3M, internet / FNAF
    "8H_kI3jisUc",  # 2026-12-23, 8.1M, fable / student
    "l6wc3_g3phc",  # 2026-12-23, 9.8M, airplane bathroom
    "rQ64SjmogKg",  # 2026-12-24, 0.19M, low-view / gamer
]

# Note: Shorts are portrait; YouTube's "480p" is 480x854 (width<=480).
# Restricting by width keeps the 480p tier (height 854), ~0.3-1.0 MB per clip.
FMT = ("bestvideo[width<=480][vcodec^=avc1][ext=mp4]"
       "/bestvideo[width<=480][ext=mp4]"
       "/bestvideo[height<=480]/best")


def main():
    manifest = {"selection": {
        "rule": "upload_date startswith 2026, exclude fRB508Qj3eQ (silent clip); "
                "mix views (0.19M-13.1M), topics, dates Mar-Dec 2026",
        "n": len(IDS), "ids": IDS}, "clips": []}
    for cid in IDS:
        meta = json.load(open(os.path.join(ROOT, "data", "zack", cid + ".json"),
                              encoding="utf-8"))
        mp4 = os.path.join(RAW, cid + ".mp4")
        if not os.path.exists(mp4) or os.path.getsize(mp4) < 10000:
            cmd = [sys.executable, "-m", "yt_dlp", "--no-playlist", "-q",
                   "--no-warnings", "-f", FMT,
                   "-o", os.path.join(RAW, "%(id)s.%(ext)s"),
                   "https://www.youtube.com/watch?v=" + cid]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            if r.returncode != 0:
                print("FAIL", cid, r.stderr[-500:])
                continue
        size = os.path.getsize(mp4) if os.path.exists(mp4) else 0
        entry = {
            "id": cid, "url": meta["url"], "title": meta["title"],
            "upload_date": meta["upload_date"], "view_count": meta["view_count"],
            "duration_full_s": meta["duration_full_s"],
            "json_fps": meta["video"].get("fps"),
            "json_dims": [meta["video"].get("width"), meta["video"].get("height")],
            "n_words_json": len(meta["audio"].get("word_timings", [])),
            "word_timings": meta["audio"].get("word_timings", []),
            "json_n_cuts_025s": meta["video"].get("n_cuts"),
            "json_cuts_025s": meta["video"].get("cuts", []),
            "json_brightness_mean": meta["video"].get("brightness_mean"),
            "file": os.path.relpath(mp4, ROOT).replace("\\", "/"),
            "bytes": size, "downloaded": size > 10000,
        }
        manifest["clips"].append(entry)
        print(cid, meta["upload_date"], meta["view_count"], meta["duration_full_s"],
              size, "OK" if size > 10000 else "MISSING")
    json.dump(manifest, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
