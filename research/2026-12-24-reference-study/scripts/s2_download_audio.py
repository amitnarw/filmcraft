#!/usr/bin/env python3
"""S2: re-download low-bitrate audio for all 56 Zack reference clips so pitch can
be checked with a second estimator (pyin in the original extract may have octave
errors). Writes to data/analysis/s2_audio/<id>.m4a (skips existing files)."""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "analysis" / "s2_audio"
OUT.mkdir(parents=True, exist_ok=True)

import yt_dlp

ids = sorted(p.stem for p in (ROOT / "data" / "zack").glob("*.json"))
print("ids:", len(ids))


def fetch(vid):
    dst = OUT / f"{vid}.m4a"
    if dst.exists() and dst.stat().st_size > 10000:
        return vid, "cached"
    opts = {
        "quiet": True,
        "no_warnings": True,
        # IMPORTANT: restrict to the original English track. A bare "worstaudio"
        # selector picks a random auto-dubbed track (different narrator/pitch).
        "format": "ba[language^=en][ext=m4a]/ba[language^=en]",
        "outtmpl": str(OUT / f"{vid}.%(ext)s"),
        "retries": 2,
        "socket_timeout": 20,
    }
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([f"https://www.youtube.com/watch?v={vid}"])
        ok = any(OUT.glob(f"{vid}.*"))
        return vid, "ok" if ok else "missing"
    except Exception as e:
        return vid, f"ERR {type(e).__name__}: {str(e)[:120]}"


t0 = time.time()
with ThreadPoolExecutor(max_workers=4) as ex:
    futs = [ex.submit(fetch, v) for v in ids]
    for i, f in enumerate(as_completed(futs), 1):
        vid, st = f.result()
        print(f"[{i}/{len(ids)}] {vid} {st}", flush=True)
print("done in", round(time.time() - t0, 1), "s")
