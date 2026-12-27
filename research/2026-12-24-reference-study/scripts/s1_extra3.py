#!/usr/bin/env python3
"""S1 extra 3: era split of counts; our-script structural counts; measure L1 pause from wav."""
import json, re, sys, glob
from pathlib import Path
from collections import Counter
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
Z = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(str(ROOT / "data" / "zack" / "*.json")))]
UNTRANSCRIBED = "fRB508Qj3eQ"  # ASR failed; NOT silent
NARR = [r for r in Z if r["id"] != UNTRANSCRIBED]
def era(r):
    y = int(r["upload_date"][:4])
    return "2022" if y == 2022 else ("2026" if y == 2026 else "2023-25")
def med(xs):
    xs = list(xs); return float(np.median(xs)) if xs else None

print("=== ERA SPLIT: counts (any occurrence in transcript) ===")
for e in ["2022", "2023-25", "2026"]:
    xs = [r for r in NARR if era(r) == e]
    tw = sum(r["language"]["n_words"] for r in xs)
    row = []
    for k in ["but", "so", "then", "now", "if", "when", "you_your", "they_their", "question_marks", "numbers_digits", "negation"]:
        tot = sum(r["language"]["counts"][k] for r in xs)
        vids = sum(1 for r in xs if r["language"]["counts"][k] > 0)
        row.append(f"{k}={tot}({vids}/{len(xs)}v,{100*tot/tw:.1f}/100w)")
    print(f" {e:8s} n={len(xs)} words={tw}: " + " ".join(row))

print("\n=== ERA: sentence-initial core turn videos ===")
CORE = ["But", "So", "Then", "Now", "You see", "Well", "Because"]
PATS = {"But": r"^but\b", "So": r"^so\b", "Then": r"^then\b", "Now": r"^now\b", "You see": r"^you see\b", "Well": r"^well\b", "Because": r"^because\b"}
for e in ["2022", "2023-25", "2026"]:
    xs = [r for r in NARR if era(r) == e]
    firsts = []
    ncore = []
    for r in xs:
        ss = r["language"]["sentences"][1:]
        hits = []
        for i, s in enumerate(ss, 1):
            for name, pat in PATS.items():
                if re.match(pat, s.strip(), re.I):
                    hits.append((name, i)); break
        ncore.append(len(hits))
        if hits: firsts.append(hits[0][0])
    print(f" {e:8s} n={len(xs)} vids_with_core={sum(1 for n in ncore if n)} turns/video={sum(ncore)/len(xs):.2f} first-turn-words={dict(Counter(firsts))}")

print("\n=== OUR SCRIPT: structural audit ===")
PB = json.load(open(r"C:\Users\Narwal\Desktop\projects\remotion\power-bill\script.json", encoding="utf-8"))
text = " ".join(l["text"] for l in PB["lines"])
sents = []
for l in PB["lines"]:
    for s in re.split(r"(?<=[.!?])\s+", l["text"].strip()):
        sents.append((l["id"], s))
print("lines:", len(PB["lines"]), "sentences:", len(sents), "words:", len(re.findall(r"[A-Za-z0-9']+", text)))
core_pat = {"But": r"^but\b", "So": r"^so\b", "Then": r"^then\b", "Now": r"^now\b", "You see": r"^you see\b", "Well": r"^well\b", "Because": r"^because\b"}
for i, (lid, s) in enumerate(sents, 1):
    hits = [k for k, p in core_pat.items() if re.match(p, s.strip(), re.I)]
    youn = len(re.findall(r"\byou(?:r)?\b", s, re.I))
    print(f"  s{i:2d} {lid:3s} {'CORE:' + ','.join(hits) if hits else '':8s} you={youn} q={int(s.strip().endswith('?'))} | {s}")
# middle block s6-s17 (L4..L10)
mid_s = [s for i, (lid, s) in enumerate(sents, 1) if 6 <= i <= 17]
print("middle s6-s17 words:", sum(len(re.findall(r"[A-Za-z0-9']+", s)) for s in mid_s), "of", len(re.findall(r"[A-Za-z0-9']+", text)))
print("middle s6-s17 with you/your:", sum(1 for s in mid_s if re.search(r"\byou(?:r)?\b", s, re.I)))
print("sentences s10-s15 (L6-L10):", [s for i, (lid, s) in enumerate(sents, 1) if 10 <= i <= 15])
print("words s10-s15:", sum(len(re.findall(r"[A-Za-z0-9']+", s)) for i, (lid, s) in enumerate(sents, 1) if 10 <= i <= 15))

# measure L1 pause from wav
try:
    import librosa
    import soundfile as sf
    p = r"C:\Users\Narwal\Desktop\projects\remotion\power-bill\public\voice\L1.wav"
    y, sr = librosa.load(p, sr=16000, mono=True)
    rms = librosa.feature.rms(y=y, frame_length=512, hop_length=160)[0]
    db = 20 * np.log10(np.maximum(rms, 1e-6))
    thr = np.percentile(db, 95) - 35
    sil = db < thr
    # find runs of silence >= 0.25 s
    runs = []
    start = None
    for i, v in enumerate(sil):
        if v and start is None: start = i
        if not v and start is not None:
            if (i - start) * 160 / sr >= 0.25:
                runs.append((round(start * 160 / sr, 2), round(i * 160 / sr, 2)))
            start = None
    if start is not None and (len(sil) - start) * 160 / sr >= 0.25:
        runs.append((round(start * 160 / sr, 2), round(len(sil) * 160 / sr, 2)))
    print("\nL1.wav duration:", round(len(y) / sr, 2), "silence runs >=0.25s:", runs)
except Exception as ex:
    print("wav measure failed:", ex)

# Ours first sentence word share timing
l1 = [v for v in json.load(open(ROOT / "data" / "ours" / "voice_ours.json", encoding="utf-8"))["chosen"].values()][0]
print("ours L1 chosen dur:", l1["dur_s"], "words:", l1["words"], "pause:", l1["pauses_s"])

# zack: words per line vs sentence not applicable; ours line words list
print("\nours line word counts:", [len(re.findall(r"[A-Za-z0-9']+", l["text"])) for l in PB["lines"]])
