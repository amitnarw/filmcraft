import re, sys
from pathlib import Path
p = Path(r"C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-24-reference-study\01-zack-script-language.md")
lines = p.read_text(encoding="utf-8").splitlines()
blocks = []
cur = []
for i, l in enumerate(lines, 1):
    if l.strip().startswith("|"):
        cur.append((i, l))
    else:
        if cur:
            blocks.append(cur); cur = []
if cur: blocks.append(cur)
bad = 0
for b in blocks:
    counts = [l.count("|") for _, l in b]
    if len(set(counts)) != 1:
        bad += 1
        print("MISMATCH block starting line", b[0][0], counts[:8])
        for i, l in b:
            if l.count("|") != counts[0]:
                print("   ", i, l.count("|"), l[:120])
print("table blocks:", len(blocks), "bad:", bad)
# check non-ascii unusual
chars = set("".join(lines))
print("non-ascii chars:", sorted(c for c in chars if ord(c) > 127)[:60])
print("total lines:", len(lines), "chars:", sum(len(x) for x in lines))
