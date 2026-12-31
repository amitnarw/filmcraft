import sys
from PIL import Image
import numpy as np

a = np.asarray(Image.open(sys.argv[1]).convert("RGB"), dtype=np.int16)
b = np.asarray(Image.open(sys.argv[2]).convert("RGB"), dtype=np.int16)
if a.shape != b.shape:
    print("shape mismatch", a.shape, b.shape)
    raise SystemExit(1)
d = np.abs(a - b)
dm = d.max(axis=2)
print(f"overall: mean {d.mean():.4f} max {int(d.max())} px>12 {int((dm > 12).sum())} px>0 {int((dm > 0).sum())}")
h, w = dm.shape
for name, (y0, y1, x0, x1) in {
    "washer window (y300-700,x190-430)": (300, 700, 190, 430),
    "left half (x0-190)": (0, h, 0, 190),
    "caption band (y720-779,x60-480)": (720, 779, 60, 480),
}.items():
    w_ = dm[y0:y1, x0:x1]
    d_ = d[y0:y1, x0:x1]
    print(f"  {name}: mean {d_.mean():.4f} max {int(w_.max())} px>12 {int((w_ > 12).sum())}")
