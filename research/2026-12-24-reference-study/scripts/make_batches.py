#!/usr/bin/env python3
"""Select a stratified deep sample and write batch id files."""
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "data" / "batches"
B.mkdir(parents=True, exist_ok=True)
random.seed(20261224)

def read_auto(path):
    raw = path.read_bytes()
    if b"\x00" in raw[:200]:
        return raw.decode("utf-16", errors="replace")
    return raw.decode("utf-8", errors="replace")


# ---------- Zack D. Films Shorts (census is latest -> oldest)
zack_lines = [l.split("\t") for l in read_auto(ROOT / "data" / "census-zack-shorts.tsv").splitlines() if l.strip()]
zack = [(x[0], x[1].strip() if len(x) > 1 else "") for x in zack_lines]
seen = set(); zall = []
for vid, title in zack:
    if vid not in seen:
        seen.add(vid); zall.append((vid, title))
n = len(zall)
latest = zall[:18]
oldest = zall[-12:]
idx = list(range(20, n - 15))
random.shuffle(idx)
spread = [zall[i] for i in sorted(idx[:26])]
# ensure no duplicates
zs = []
for vid, t in latest + spread + oldest:
    if vid not in [v for v, _ in zs]:
        zs.append((vid, t))
print("zack total", n, "selected", len(zs))
# split into 5 batches of ~11
nb = 5
z_batches = [zs[i::nb] for i in range(nb)]
# contiguous instead of round-robin (keeps eras grouped for readability)
size = len(zs) / nb
z_batches = [zs[int(round(i * size)):int(round((i + 1) * size))] for i in range(nb)]
for i, b in enumerate(z_batches, 1):
    (B / f"zack-{i:02d}.txt").write_text("\n".join(f"{v}\t{t}" for v, t in b) + "\n", encoding="utf-8")
    print(f"zack-{i:02d}: {len(b)}")

# ---------- Veritasium
_vraw = (ROOT / "data" / "census-veritasium.tsv").read_bytes()
if b"\x00" in _vraw[:200]:
    _vtxt = _vraw.decode("utf-16", errors="replace")
else:
    _vtxt = _vraw.decode("utf-8", errors="replace")
ver_lines = [l.split("\t") for l in _vtxt.splitlines() if l.strip()]
ver = []
for x in ver_lines:
    if len(x) < 4:
        continue
    vid, title = x[0], x[1].strip()
    try:
        vc = int(x[2]); dur = float(x[3])
    except Exception:
        continue
    ver.append({"id": vid, "title": title, "views": vc, "dur": dur})
# dedupe
vv = {}; 
for v in ver:
    vv.setdefault(v["id"], v)
ver = list(vv.values())
eligible = [v for v in ver if 240 <= v["dur"] <= 2400]
top = sorted(eligible, key=lambda v: -v["views"])[:12]
new = [v for v in ver[:10] if v["id"] not in {x["id"] for x in top}][:8]
lowpool = sorted([v for v in eligible if v not in top and v not in new], key=lambda v: v["views"])
low = lowpool[:10]
vs = []
for v in top + new + low:
    if v["id"] not in [x["id"] for x in vs]:
        vs.append(v)
print("ver total", len(ver), "eligible", len(eligible), "selected", len(vs))
# 3 batches of ~10
size = len(vs) / 3
v_batches = [vs[int(round(i * size)):int(round((i + 1) * size))] for i in range(3)]
for i, b in enumerate(v_batches, 1):
    (B / f"ver-{i:02d}.txt").write_text("\n".join(f"{v['id']}\t{v['title']}" for v in b) + "\n", encoding="utf-8")
    print(f"ver-{i:02d}: {len(b)} | " + "; ".join(f"{v['views']//1000}k:{v['dur']:.0f}s" for v in b))
