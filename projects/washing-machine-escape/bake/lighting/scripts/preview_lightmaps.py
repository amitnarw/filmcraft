"""
preview_lightmaps.py — tone-map the baked irradiance .hdr lightmaps into one
contact-sheet PNG for human review (system Python + numpy + PIL).

Usage: python scripts/preview_lightmaps.py
Output: out/lightmaps/lightmap-preview.png  (not used by Three.js; view only)
"""
import numpy as np
from PIL import Image
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
LM = BASE / "out" / "lightmaps"
NAMES = ["lm_floor", "lm_ceiling", "lm_back_wall", "lm_left_wall", "lm_right_wall"]


def read_hdr_rle(path):
    data = path.read_bytes()
    i = data.find(b"\n\n")
    rest = data[i + 2:]
    nl = rest.find(b"\n")
    parts = rest[:nl].decode("ascii").split()
    H, W = int(parts[1]), int(parts[3])
    buf = rest[nl + 1:]
    pos = 0
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    for y in range(H):
        pos += 4
        scan = np.zeros((4, W), dtype=np.uint8)
        for c in range(4):
            p = 0
            while p < W:
                cnt = buf[pos]; pos += 1
                if cnt > 128:
                    cnt -= 128
                    scan[c, p:p + cnt] = buf[pos]; pos += 1
                else:
                    scan[c, p:p + cnt] = np.frombuffer(buf[pos:pos + cnt], dtype=np.uint8)
                    pos += cnt
                p += cnt
        arr[y] = scan.T
    e = arr[:, :, 3].astype(np.float32)
    scale = np.power(2.0, e - 128.0) / 255.0
    return arr[:, :, :3].astype(np.float32) * scale[:, :, None]


def tonemap(rgb, gain=2.2, gamma=1 / 2.2):
    return (np.clip(rgb * gain, 0, 1) ** gamma * 255).astype(np.uint8)


def main():
    tiles = []
    for n in NAMES:
        rgb = read_hdr_rle(LM / f"{n}.hdr")
        im = Image.fromarray(tonemap(rgb))
        im.thumbnail((360, 360), Image.LANCZOS)
        tile = Image.new("RGB", (368, 368), (18, 16, 14))
        tile.paste(im, ((368 - im.width) // 2, (368 - im.height) // 2))
        tiles.append(tile)
    sheet = Image.new("RGB", (368 * 3, 368 * 2), (18, 16, 14))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 3) * 368, (i // 3) * 368))
    out = LM / "lightmap-preview.png"
    sheet.save(out, optimize=True)
    print("wrote", out, out.stat().st_size, "bytes (order: floor, ceiling, back wall / left wall, right wall)")


if __name__ == "__main__":
    main()
