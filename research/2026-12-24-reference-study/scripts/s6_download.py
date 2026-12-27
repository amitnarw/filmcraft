#!/usr/bin/env python3
"""S6: download original-English audio for 12 recent 2026 narrated Zack D. Films
Shorts + 4 2022 contrasts. Writes raw audio to data/raw_s6/audio and a manifest
to data/analysis/s6_download_manifest.json.

Original-English guard:
  * selects only formats whose language starts with 'en' and whose format_note
    contains 'original' (YouTube auto-dubs show up as other languages / dubbed);
  * records every audio format returned by yt-dlp (language + note) so the
    selection can be audited.
"""
import json, sys, time
from pathlib import Path
import yt_dlp

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw_s6"
AUD = RAW / "audio"
AUD.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "data" / "analysis" / "s6_download_manifest.json"

RECENT = ["rQ64SjmogKg", "E3eEJiceNrY", "HPz6XuudIVo", "Wan3zZ2efH0",
          "aMG9oMNiRXg", "f4maj812xzQ", "mCQOfy300tw", "zHEC3ojOCA0",
          "8H_kI3jisUc", "ku7gilLtrM8", "l6wc3_g3phc", "GwgYkoaKcGI"]
OLD = ["28tsWUtJP7U", "qKP5dQVvCfA", "77gFoiRxHto", "MMaQpXnMaDk"]
IDS = RECENT + OLD


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    manifest = {}
    if OUT.exists():
        manifest = json.loads(OUT.read_text(encoding="utf-8"))
    for vid in IDS:
        if vid in manifest and manifest[vid].get("downloaded") and any(AUD.glob(f"{vid}.*")):
            print(vid, "cached in manifest")
            continue
        url = f"https://www.youtube.com/watch?v={vid}"
        # 1) inspect formats
        with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True}) as ydl:
            info = ydl.extract_info(url, download=False)
        audio_formats = []
        for f in info.get("formats", []):
            if f.get("vcodec") in (None, "none") and f.get("acodec") not in (None, "none"):
                audio_formats.append({
                    "format_id": f.get("format_id"), "ext": f.get("ext"),
                    "language": f.get("language"), "format_note": f.get("format_note"),
                    "abr": f.get("abr"), "filesize": f.get("filesize"),
                })
        # 2) download best original English audio (video's own language track)
        # ba[language^=en] avoids auto-dubbed tracks (S2 lesson). Prefer the
        # 'original' note, then best abr.
        opts = {
            "quiet": True, "no_warnings": True,
            "format": "ba[language^=en][format_note*=original]/ba[language^=en]",
            "outtmpl": str(AUD / f"{vid}.%(ext)s"),
            "retries": 3, "socket_timeout": 30,
        }
        t0 = time.time()
        with yt_dlp.YoutubeDL(opts) as ydl:
            dinfo = ydl.extract_info(url, download=True)
            # actual selected format(s)
            req = dinfo.get("requested_downloads") or []
            chosen = [{"format_id": r.get("format_id"), "ext": r.get("ext"),
                       "language": r.get("language"), "format_note": r.get("format_note"),
                       "filepath": Path(r.get("filepath", "")).name}
                      for r in req] if req else []
        files = sorted(p.name for p in AUD.glob(f"{vid}.*"))
        manifest[vid] = {
            "id": vid, "url": url, "title": info.get("title"),
            "upload_date": info.get("upload_date"), "duration_s": info.get("duration"),
            "views_at_download": info.get("view_count"),
            "video_language": info.get("language"),
            "n_audio_formats": len(audio_formats),
            "audio_languages": sorted({str(a.get("language")) for a in audio_formats}),
            "audio_formats": audio_formats,
            "chosen_requested": chosen, "files": files,
            "downloaded": bool(files), "elapsed_s": round(time.time() - t0, 1),
        }
        OUT.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
        print(vid, info.get("language"), files, chosen, f"{time.time()-t0:.1f}s", flush=True)
    print("done", len(manifest))


if __name__ == "__main__":
    main()
