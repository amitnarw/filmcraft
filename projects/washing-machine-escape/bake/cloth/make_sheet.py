"""Contact sheet builder (system Python + Pillow). Usage: python make_sheet.py <out.png> <cols> <cell_px> <img1> [img2 ...]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

out, cols, cell = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
paths = sys.argv[4:]
rows = (len(paths) + cols - 1) // cols
PAD, LAB = 6, 22
W = cols * cell + (cols + 1) * PAD
H = rows * (cell + LAB) + (rows + 1) * PAD
sheet = Image.new("RGB", (W, H), (24, 24, 26))
dr = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
except Exception:
    font = ImageFont.load_default()
for i, p in enumerate(paths):
    r, c = divmod(i, cols)
    x = PAD + c * (cell + PAD); y = PAD + r * (cell + LAB + PAD)
    im = Image.open(p).convert("RGB").resize((cell, cell), Image.LANCZOS)
    sheet.paste(im, (x, y))
    dr.text((x + 2, y + cell + 2), os.path.basename(p).replace(".png", ""), fill=(215, 215, 210), font=font)
sheet.save(out)
print("SHEET", out, sheet.size)
