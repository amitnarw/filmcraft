#!/usr/bin/env python3
"""S2: decode original-English Zack audio (data/analysis/s2_audio/*.m4a) to 16 kHz
mono wav via the Remotion-bundled ffmpeg (librosa here has no m4a backend)."""
import subprocess, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
AUD = ROOT / "data" / "analysis" / "s2_audio"
WAV = ROOT / "data" / "analysis" / "s2_audio_wav"
WAV.mkdir(exist_ok=True)
FF = r"C:\Users\Narwal\Desktop\projects\remotion\node_modules\@remotion\compositor-win32-x64-msvc\ffmpeg.exe"
ok, bad = 0, []
for p in sorted(AUD.glob("*.m4a")):
    dst = WAV / (p.stem + ".wav")
    if dst.exists() and dst.stat().st_size > 10000:
        ok += 1
        continue
    r = subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(p), "-ac", "1", "-ar", "16000", str(dst)],
                       capture_output=True, text=True)
    if r.returncode == 0 and dst.exists() and dst.stat().st_size > 10000:
        ok += 1
    else:
        bad.append((p.name, r.stderr[:120]))
print("converted/cached", ok, "bad", bad)
