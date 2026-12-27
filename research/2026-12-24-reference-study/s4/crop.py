from PIL import Image
import glob, os
os.makedirs("s4/crops", exist_ok=True)
for p in sorted(glob.glob("contact/*.jpg")):
    vid=os.path.basename(p)[:-4]
    # only ver ids
    if not os.path.exists(f"data/ver/{vid}.json"): continue
    im=Image.open(p)
    # 8 cols x 12 rows, tile 180x320; crop top 3 rows = 0..23 s
    c=im.crop((0,0,1440,960))
    c.save(f"s4/crops/{vid}_24s.jpg", quality=90)
print("done", len(glob.glob("s4/crops/*.jpg")))
