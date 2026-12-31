import sys
from PIL import Image
import numpy as np

pairs = [
    ("lockcheck-s06-f0450.png", "lockcheck-final-s02-f0450.png"),
    ("s05-f1080-lockref.png", "lockcheck-final-s05-f1080.png"),
    ("s05-f1185-lockref.png", "lockcheck-final-s05-f1185.png"),
    ("s05-f1289-lockref.png", "lockcheck-final-s05-f1289.png"),
]
root = sys.argv[1]
for a, b in pairs:
    try:
        ia = np.asarray(Image.open(root + "/" + a).convert("RGB"), dtype=np.int16)
        ib = np.asarray(Image.open(root + "/" + b).convert("RGB"), dtype=np.int16)
    except FileNotFoundError as e:
        print("MISSING", e.filename)
        continue
    if ia.shape != ib.shape:
        print(a, "shape mismatch", ia.shape, ib.shape)
        continue
    d = np.abs(ia - ib)
    print(f"{b}: max {int(d.max())} mean {d.mean():.4f} px>0 {int((d.max(axis=2) > 0).sum())}")
