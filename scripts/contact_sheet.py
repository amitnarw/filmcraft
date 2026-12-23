#!/usr/bin/env python3
"""Contact sheet builder for look reviews.

    python contact_sheet.py --out sheet.jpg --cols 4 --thumb 360 img1.png img2.png ...
    python contact_sheet.py --out sheet.jpg --video film.mp4 --times 0,2.5,6,12 --ffmpeg path/to/ffmpeg
    python contact_sheet.py --out sheet.jpg --video film.mp4 --n 16 --cols 4

Each tile gets its label (filename or timestamp) in a small caption strip.
"""
import argparse
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont


def frame_at(ffmpeg, video, t, out):
    subprocess.run([ffmpeg, "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", out], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--thumb", type=int, default=360, help="tile height in px")
    ap.add_argument("--video")
    ap.add_argument("--times", default="")
    ap.add_argument("--n", type=int, default=0)
    ap.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"))
    ap.add_argument("images", nargs="*")
    a = ap.parse_args()

    items = [(p, os.path.basename(p)) for p in a.images]
    if a.video:
        tmp = tempfile.mkdtemp(prefix="filmcraft_sheet_")
        if a.n and not a.times:
            dur = float(subprocess.run([os.path.join(os.path.dirname(a.ffmpeg), "ffprobe.exe") if os.path.exists(os.path.join(os.path.dirname(a.ffmpeg), "ffprobe.exe")) else "ffprobe",
                                        "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.video], capture_output=True, text=True).stdout.strip() or 0)
            times = [dur * (i + 0.5) / a.n for i in range(a.n)]
        else:
            times = [float(x) for x in a.times.split(",") if x.strip()]
        for i, t in enumerate(times):
            p = os.path.join(tmp, f"f{i:03d}.png")
            frame_at(a.ffmpeg, a.video, t, p)
            items.append((p, f"{t:.2f}s"))
    if not items:
        raise SystemExit("no images")

    imgs = []
    for p, label in items:
        im = Image.open(p).convert("RGB")
        w = int(round(im.width * a.thumb / im.height))
        im = im.resize((w, a.thumb), Image.LANCZOS)
        tile = Image.new("RGB", (w, a.thumb + 30), (12, 12, 14))
        tile.paste(im, (0, 0))
        d = ImageDraw.Draw(tile)
        try:
            font = ImageFont.truetype("arial.ttf", 18)
        except Exception:
            font = ImageFont.load_default()
        d.text((8, a.thumb + 5), label, fill=(220, 220, 220), font=font)
        imgs.append(tile)
    cols = a.cols
    rows = (len(imgs) + cols - 1) // cols
    tw = max(i.width for i in imgs)
    th = max(i.height for i in imgs)
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * 6, rows * th + (rows + 1) * 6), (8, 8, 10))
    for i, im in enumerate(imgs):
        r, c = divmod(i, cols)
        sheet.paste(im, (6 + c * (tw + 6), 6 + r * (th + 6)))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    sheet.save(a.out, quality=90)
    print("sheet:", a.out, sheet.size, f"{len(imgs)} tiles")


if __name__ == "__main__":
    main()
