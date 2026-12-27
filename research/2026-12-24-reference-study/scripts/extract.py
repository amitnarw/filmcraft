#!/usr/bin/env python3
"""Extract one reference video into a structured JSON record + contact sheet.

Usage:
  python extract.py --platform zack --ids-file data/batches/zack-01.txt --model small.en
  python extract.py --platform ver  --ids rQ64SjmogKg,2n5x7gSqNYE

For every video it downloads a small mp4 (<=480p; first 150 s only for ver),
transcribes with faster-whisper (word timestamps), measures voice prosody with
librosa (f0, pauses, rate, emphasis), measures picture/motion with OpenCV
(cuts, optical flow, brightness, colour, detail) and builds a 1 fps contact
sheet. Raw media is deleted after the record is written.
"""
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
FFMPEG_DIR = Path(r"C:\Users\Narwal\Desktop\projects\remotion\node_modules\@remotion\compositor-win32-x64-msvc")
FFMPEG = FFMPEG_DIR / "ffmpeg.exe"
RAW = ROOT / "data" / "raw"
CONTACT = ROOT / "contact"
ERRORS = ROOT / "data" / "errors"
for d in (RAW, CONTACT, ERRORS):
    d.mkdir(parents=True, exist_ok=True)

_whisper = None


def get_whisper(model_name):
    global _whisper
    if _whisper is None:
        from faster_whisper import WhisperModel
        _whisper = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=2)
    return _whisper


def run(cmd, timeout=900):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)


def download(vid, platform, max_seconds):
    mp4 = RAW / f"{vid}.mp4"
    info_json = RAW / f"{vid}.info.json"
    if mp4.exists() and info_json.exists():
        try:
            return mp4, json.loads(info_json.read_text(encoding="utf-8"))
        except Exception:
            pass
    url = f"https://www.youtube.com/watch?v={vid}"
    cmd = [sys.executable, "-m", "yt_dlp", "--no-warnings", "--no-progress",
           "--ffmpeg-location", str(FFMPEG_DIR),
           "--write-info-json", "--retries", "4", "--fragment-retries", "4",
           "-f", "bv*[height<=360][ext=mp4]+ba[ext=m4a]/bv*[height<=480][ext=mp4]+ba[ext=m4a]/b[height<=480]/b",
           "-o", str(RAW / f"{vid}.%(ext)s")]
    if platform == "ver":
        cmd += ["--download-sections", f"*0-{max_seconds}", "--force-keyframes-at-cuts"]
    cmd += [url]
    r = run(cmd, timeout=900)
    if not mp4.exists():
        # try any container that got written, then remux with ffmpeg
        cand = [p for p in RAW.glob(f"{vid}.*") if p.suffix in (".mp4", ".mkv", ".webm")]
        if cand and FFMPEG.exists():
            rr = run([str(FFMPEG), "-y", "-v", "error", "-i", str(cand[0]), "-c", "copy", str(mp4)], timeout=300)
        if not mp4.exists():
            raise RuntimeError(f"download failed: {r.stderr[-600:]}")
    info = {}
    if info_json.exists():
        try:
            info = json.loads(info_json.read_text(encoding="utf-8"))
        except Exception:
            info = {}
    return mp4, info


def extract_wav(mp4):
    wav = RAW / (mp4.stem + ".wav")
    r = run([str(FFMPEG), "-y", "-v", "error", "-i", str(mp4), "-vn", "-ac", "1", "-ar", "16000", str(wav)], timeout=300)
    if not wav.exists():
        raise RuntimeError(f"ffmpeg wav failed: {r.stderr[-400:]}")
    return wav


def transcribe(wav, model_name):
    model = get_whisper(model_name)
    segments, info = model.transcribe(str(wav), beam_size=5, word_timestamps=True,
                                      vad_filter=False, language="en", condition_on_previous_text=False)
    segs, words = [], []
    for s in segments:
        segs.append({"start": round(float(s.start), 3), "end": round(float(s.end), 3), "text": s.text.strip()})
        for w in (s.words or []):
            words.append({"start": round(float(w.start), 3), "end": round(float(w.end), 3),
                          "word": w.word.strip(), "prob": round(float(w.probability), 3)})
    return segs, words


def db(x):
    return 20.0 * math.log10(max(float(x), 1e-7))


def st_ratio(a, b):
    """semitone distance between two Hz values"""
    if not a or not b or a <= 0 or b <= 0:
        return None
    return 12.0 * math.log2(a / b)


def audio_features(wav, segs, words):
    import librosa
    y, sr = librosa.load(str(wav), sr=16000, mono=True)
    dur = len(y) / sr
    # trim leading / trailing silence for f0 work
    yt, idx = librosa.effects.trim(y, top_db=35)
    t0 = idx[0] / sr
    # pyin on whole clip (short clips; ver clips <=150s)
    f0, vflag, vprob = librosa.pyin(yt, fmin=65, fmax=350, sr=sr, frame_length=2048, hop_length=512)
    ft = np.arange(len(f0)) * 512.0 / sr + t0
    f0 = np.asarray(f0, dtype=float)
    voiced = f0[~np.isnan(f0)]
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0]
    rms_db = 20 * np.log10(np.maximum(rms, 1e-6))
    rt = np.arange(len(rms)) * 256.0 / sr
    speech_mask = rms_db > (np.percentile(rms_db, 90) - 30)
    speech_db = rms_db[speech_mask] if speech_mask.any() else rms_db

    def f0_at(a, b):
        m = (~np.isnan(f0)) & (ft >= a) & (ft <= b)
        return float(np.median(f0[m])) if m.any() else None

    def rms_at(a, b):
        m = (rt >= a) & (rt <= b)
        return float(np.mean(rms_db[m])) if m.any() else None

    # word-level durations and emphasis
    ws = []
    for w in words:
        d = max(w["end"] - w["start"], 1e-3)
        ws.append({"word": w["word"], "start": w["start"], "end": w["end"], "dur": round(d, 3)})
    med_f0 = float(np.median(voiced)) if len(voiced) else None
    med_rms = float(np.median(speech_db)) if len(speech_db) else None
    em = []
    if len(ws) >= 3 and med_f0:
        for w in ws:
            wf = f0_at(w["start"], w["end"])
            wr = rms_at(w["start"], w["end"])
            fst = st_ratio(wf, med_f0) if wf else 0.0
            rdb = (wr - med_rms) if (wr is not None and med_rms is not None) else 0.0
            w["f0_st_vs_med"] = round(fst, 2) if wf else None
            w["rms_db_vs_med"] = round(rdb, 1) if wr is not None else None
            w["emphasis_score"] = round(max(fst, 0) + max(rdb, 0) / 6.0, 2)
            em.append(w)
    emphasized = sorted([w for w in ws if w.get("emphasis_score") is not None],
                        key=lambda x: -x["emphasis_score"])[:12]

    # pauses from word gaps
    gaps = []
    for a, b in zip(ws, ws[1:]):
        g = b["start"] - a["end"]
        if g >= 0.12:
            gaps.append({"after": a["word"], "before": b["word"], "dur": round(g, 3),
                         "mid_sentence": not bool(re.search(r"[.!?][\"')\]]?$", a["word"]))})
    gap_vals = [g["dur"] for g in gaps]
    pauses = {
        "count_ge_0.12": len(gaps),
        "count_ge_0.25": sum(1 for g in gap_vals if g >= 0.25),
        "count_ge_0.50": sum(1 for g in gap_vals if g >= 0.50),
        "count_ge_0.80": sum(1 for g in gap_vals if g >= 0.80),
        "mean_s": round(float(np.mean(gap_vals)), 3) if gap_vals else 0.0,
        "max_s": round(float(np.max(gap_vals)), 3) if gap_vals else 0.0,
        "longest": sorted(gaps, key=lambda x: -x["dur"])[:6],
        "top": gaps[:30],
    }

    # sentence-level prosody from whisper segments
    seg_feats = []
    for s in segs:
        a, b = s["start"], s["end"]
        ws_in = [w for w in ws if w["start"] >= a - 0.05 and w["end"] <= b + 0.05]
        n_w = len(re.findall(r"[A-Za-z0-9']+", s["text"]))
        sent_f0 = []
        if f0 is not None:
            m = (~np.isnan(f0)) & (ft >= a) & (ft <= b)
            sent_f0 = f0[m]
        sf = float(np.median(sent_f0)) if len(sent_f0) else None
        # last 25% vs first 60% pitch contour
        end_delta = None
        if len(sent_f0) >= 6:
            k = max(1, int(len(sent_f0) * 0.25))
            end_delta = round(float(st_ratio(float(np.median(sent_f0[-k:])), float(np.median(sent_f0[:max(1, int(len(sent_f0)*0.6))])))), 2) if st_ratio(float(np.median(sent_f0[-k:])), float(np.median(sent_f0[:-k]))) is not None else None
            end_delta = round(float(st_ratio(float(np.median(sent_f0[-k:])), float(np.median(sent_f0[:max(1, len(sent_f0)-k)])))), 2) if len(sent_f0) > k else None
        gap_after = None
        if seg_feats is not None:
            pass
        seg_feats.append({
            "start": a, "end": b, "text": s["text"], "n_words": n_w,
            "wps": round(n_w / max(b - a, 1e-3), 2),
            "f0_median_hz": round(sf, 1) if sf else None,
            "f0_end_delta_st": end_delta,
            "rms_db": round(rms_at(a, b), 1) if rms_at(a, b) is not None else None,
            "first_word_start": round(ws_in[0]["start"], 3) if ws_in else None,
            "last_word_end": round(ws_in[-1]["end"], 3) if ws_in else None,
        })

    speech_span = None
    wps = None
    if ws:
        span = ws[-1]["end"] - ws[0]["start"]
        nwords = len(re.findall(r"[A-Za-z0-9']+", " ".join(w["word"] for w in ws)))
        speech_span = round(span, 3)
        wps = round(nwords / max(span, 1e-3), 2)

    feats = {
        "duration_s": round(dur, 3),
        "speech_span_s": speech_span,
        "words_per_s": wps,
        "f0_median_hz": round(med_f0, 1) if med_f0 else None,
        "f0_mean_hz": round(float(np.mean(voiced)), 1) if len(voiced) else None,
        "f0_p10_hz": round(float(np.percentile(voiced, 10)), 1) if len(voiced) else None,
        "f0_p90_hz": round(float(np.percentile(voiced, 90)), 1) if len(voiced) else None,
        "f0_range_p10_p90_st": round(float(st_ratio(float(np.percentile(voiced, 90)), float(np.percentile(voiced, 10)))), 2) if len(voiced) else None,
        "f0_std_st": round(float(np.std(12 * np.log2(voiced / med_f0))), 2) if len(voiced) and med_f0 else None,
        "voiced_frames_pct": round(100.0 * float(len(voiced)) / max(1, len(f0)), 1),
        "rms_median_db": round(float(med_rms), 1) if med_rms is not None else None,
        "rms_p10_p90_db": [round(float(np.percentile(speech_db, 10)), 1), round(float(np.percentile(speech_db, 90)), 1)] if len(speech_db) else None,
        "rms_dynamic_db": round(float(np.percentile(speech_db, 90) - np.percentile(speech_db, 10)), 1) if len(speech_db) else None,
        "pauses": pauses,
        "emphasized_words": [{"word": w["word"], "start": w["start"], "f0_st_vs_med": w.get("f0_st_vs_med"), "rms_db_vs_med": w.get("rms_db_vs_med")} for w in emphasized],
        "segments": seg_feats,
        "word_timings": ws,
        "f0_series_hz": [None if np.isnan(x) else round(float(x), 1) for x in f0[::4]],
        "f0_series_step_s": round(512.0 * 4 / sr, 3),
        "f0_series_start_s": round(float(t0), 3),
    }
    return feats


def video_features(mp4, platform, max_seconds=None):
    import cv2
    cap = cv2.VideoCapture(str(mp4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    nframes = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    dur = nframes / fps if nframes else 0.0
    if max_seconds:
        dur = min(dur or max_seconds, max_seconds)
    # sample every 0.25 s for motion, every 1.0 s for contact sheet
    step_m = max(1, int(round(fps * 0.25)))
    step_c = max(1, int(round(fps * 1.0)))
    prev_small = None
    frames_motion = []
    bri, con, sat, edge, colorfulness, warmcool = [], [], [], [], [], []
    cut_flags = []
    hist_prev = None
    contact_frames = []
    idx = 0
    total_read = 0
    read_cap = int((dur + 1) * fps) if dur else nframes
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        total_read += 1
        if max_seconds and total_read / fps > max_seconds + 0.5:
            break
        t = idx / fps
        small = cv2.resize(frame, (160, int(160 * H / max(W, 1))), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        if idx % step_m == 0:
            g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            hist = cv2.calcHist([g], [0], None, [32], [0, 256]).flatten()
            hist = hist / max(hist.sum(), 1)
            if prev_small is not None:
                flow = cv2.calcOpticalFlowFarneback(prev_small, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
                mag = np.sqrt(flow[..., 0] ** 2 + flow[..., 1] ** 2)
                frames_motion.append(round(float(np.mean(mag)), 3))
            prev_small = gray
            if hist_prev is not None:
                hd = float(0.5 * np.abs(hist - hist_prev).sum())
                cut_flags.append(round(hd, 3))
            hist_prev = hist
            hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
            bri.append(float(np.mean(gray)))
            con.append(float(np.std(gray)))
            sat.append(float(np.mean(hsv[..., 1])))
            ed = cv2.Canny(gray, 60, 140)
            edge.append(float(np.mean(ed > 0)))
            b, gg, r = [small[..., i].astype(float) for i in range(3)]
            rg = r - gg
            yb = 0.5 * (r + gg) - b
            cf = math.sqrt(float(np.std(rg) ** 2 + np.std(yb) ** 2)) + 0.3 * math.sqrt(float(np.mean(rg) ** 2 + np.mean(yb) ** 2))
            colorfulness.append(cf)
            lum = 0.299 * r + 0.587 * gg + 0.114 * b + 1e-3
            warmcool.append(float(np.mean((r - b) / lum)))
        if idx % step_c == 0 and t <= 90:
            contact_frames.append((t, frame.copy()))
        idx += 1
    cap.release()
    # contact sheet
    tiles = []
    for t, fr in contact_frames:
        tile = cv2.resize(fr, (180, 320), interpolation=cv2.INTER_AREA)
        cv2.putText(tile, f"{t:.0f}s", (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(tile, f"{t:.0f}s", (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
        tiles.append(tile)
    cols = 6 if len(tiles) <= 48 else 8
    rows = int(math.ceil(len(tiles) / cols)) if tiles else 1
    sheet = np.zeros((rows * 320, cols * 180, 3), dtype=np.uint8)
    for i, tile in enumerate(tiles):
        r, c = divmod(i, cols)
        sheet[r * 320:(r + 1) * 320, c * 180:(c + 1) * 180] = tile
    contact_path = CONTACT / f"{mp4.stem}.jpg"
    cv2.imwrite(str(contact_path), sheet, [int(cv2.IMWRITE_JPEG_QUALITY), 88])

    # cuts: peaks in hist diff
    cuts = []
    if len(cut_flags) >= 3:
        arr = np.array(cut_flags)
        thr = max(0.32, float(np.median(arr) + 3.0 * (np.std(arr) + 1e-6)))
        for i in range(1, len(arr) - 1):
            if arr[i] >= thr and arr[i] >= arr[i - 1] and arr[i] >= arr[i + 1]:
                cuts.append({"t": round((i + 1) * 0.25, 2), "hist_diff": round(float(arr[i]), 3)})
    # shot lengths (0.25 s resolution; approx)
    cut_t = [c["t"] for c in cuts]
    bounds = [0.0] + cut_t + [round(dur, 2)]
    shot_len = [round(b - a, 2) for a, b in zip(bounds, bounds[1:]) if b - a > 0.2]
    fm = np.array(frames_motion) if frames_motion else np.array([0.0])
    feats = {
        "fps": round(float(fps), 2), "width": W, "height": H, "duration_s": round(float(dur), 2),
        "sampled_frames": len(frames_motion),
        "motion_mean_px": round(float(np.mean(fm)), 3),
        "motion_p90_px": round(float(np.percentile(fm, 90)), 3),
        "motion_frac_strong": round(float(np.mean(fm > 5.0)), 3),
        "motion_series_step_s": 0.25,
        "motion_series": [round(float(x), 3) for x in frames_motion],
        "hist_diff_series": [round(float(x), 3) for x in cut_flags],
        "cuts": cuts,
        "n_cuts": len(cuts),
        "cuts_per_min": round(len(cuts) / max(dur / 60.0, 1e-3), 1) if dur else None,
        "shot_lengths_s": shot_len,
        "median_shot_s": round(float(np.median(shot_len)), 2) if shot_len else None,
        "brightness_mean": round(float(np.mean(bri)), 1) if bri else None,
        "brightness_p10_p90": [round(float(np.percentile(bri, 10)), 1), round(float(np.percentile(bri, 90)), 1)] if bri else None,
        "contrast_mean": round(float(np.mean(con)), 1) if con else None,
        "saturation_mean": round(float(np.mean(sat)), 1) if sat else None,
        "edge_density_mean": round(float(np.mean(edge)), 4) if edge else None,
        "colorfulness_mean": round(float(np.mean(colorfulness)), 1) if colorfulness else None,
        "warmcool_mean": round(float(np.mean(warmcool)), 3) if warmcool else None,
        "contact_frames": len(tiles),
    }
    return feats, str(contact_path.relative_to(ROOT)).replace("\\", "/")


def language_features(segs, words):
    try:
        import textstat
    except Exception:
        textstat = None
    text = " ".join(s["text"] for s in segs).strip()
    text = re.sub(r"\s+", " ", text)
    # sentence split
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    word_tokens = re.findall(r"[A-Za-z0-9']+", text)
    nw = len(word_tokens)
    low = text.lower()
    def cnt(p):
        return len(re.findall(p, low))
    first_sent = sents[0] if sents else ""
    first1 = re.match(r"[A-Za-z']+", first_sent)
    feats = {
        "full_text": text,
        "n_words": nw,
        "n_sentences": len(sents),
        "sentences": sents,
        "sentence_word_counts": [len(re.findall(r"[A-Za-z0-9']+", s)) for s in sents],
        "avg_sentence_words": round(float(np.mean([len(re.findall(r"[A-Za-z0-9']+", s)) for s in sents])), 1) if sents else None,
        "max_sentence_words": max([len(re.findall(r"[A-Za-z0-9']+", s)) for s in sents], default=0),
        "first_sentence": first_sent,
        "first_word": first1.group(0) if first1 else "",
        "opener_first_8_words": " ".join(first_sent.split()[:8]),
        "counts": {
            "you_your": cnt(r"\byou(?:r|'re|'ll|'ve)?\b"),
            "i_me_my": cnt(r"\b(?:i|me|my|mine)\b"),
            "we_our": cnt(r"\b(?:we|our|us)\b"),
            "they_their": cnt(r"\b(?:they|their|them)\b"),
            "but": cnt(r"\bbut\b"),
            "so": cnt(r"\bso\b"),
            "then": cnt(r"\bthen\b"),
            "now": cnt(r"\bnow\b"),
            "if": cnt(r"\bif\b"),
            "when": cnt(r"\bwhen\b"),
            "question_marks": text.count("?"),
            "numbers_digits": len(re.findall(r"\d", text)),
            "percent": cnt(r"%|percent"),
            "here_is": cnt(r"\bhere(?:'s| is| are)\b"),
            "imagine": cnt(r"\bimagine\b"),
            "negation": cnt(r"\b(?:not|never|no|nothing|nobody|none)\b"),
        },
        "flesch_reading_ease": round(float(textstat.flesch_reading_ease(text)), 1) if textstat and text else None,
        "flesch_kincaid_grade": round(float(textstat.flesch_kincaid_grade(text)), 1) if textstat and text else None,
        "lexical_diversity_ttr": round(len(set(w.lower() for w in word_tokens)) / nw, 3) if nw else None,
    }
    return feats


def process(vid, platform, model_name):
    out_dir = ROOT / "data" / platform
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{vid}.json"
    if out_path.exists():
        print(f"[skip] {vid} already extracted")
        return True
    try:
        t0 = time.time()
        mp4, info = download(vid, platform, 150 if platform == "ver" else None)
        wav = extract_wav(mp4)
        segs, words = transcribe(wav, model_name)
        af = audio_features(wav, segs, words)
        vf, contact = video_features(mp4, platform, 150 if platform == "ver" else None)
        lf = language_features(segs, words)
        rec = {
            "id": vid,
            "platform": platform,
            "url": f"https://www.youtube.com/watch?v={vid}",
            "title": info.get("title"),
            "channel": info.get("channel") or info.get("uploader"),
            "upload_date": info.get("upload_date"),
            "view_count": info.get("view_count"),
            "like_count": info.get("like_count"),
            "duration_full_s": info.get("duration"),
            "description": (info.get("description") or "")[:1200],
            "clip_seconds_cap": 150 if platform == "ver" else None,
            "processed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "elapsed_s": round(time.time() - t0, 1),
            "contact_sheet": contact,
            "language": lf,
            "audio": af,
            "video": vf,
        }
        out_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        # cleanup raw media
        for p in RAW.glob(f"{vid}.*"):
            try:
                p.unlink()
            except Exception:
                pass
        print(f"[ok] {vid} | {rec['title']} | {af['duration_s']}s | {lf['n_words']}w | {af['words_per_s']} wps | {af['f0_median_hz']}Hz | cuts {vf['n_cuts']} | contact {contact}")
        return True
    except Exception as e:
        err = {"id": vid, "platform": platform, "error": str(e), "trace": traceback.format_exc()[-1500:]}
        (ERRORS / f"{platform}-{vid}.json").write_text(json.dumps(err, indent=1), encoding="utf-8")
        print(f"[FAIL] {vid}: {str(e)[:200]}")
        for p in RAW.glob(f"{vid}.*"):
            try:
                p.unlink()
            except Exception:
                pass
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--platform", required=True, choices=["zack", "ver"])
    ap.add_argument("--ids", default="")
    ap.add_argument("--ids-file", default="")
    ap.add_argument("--model", default="small.en")
    args = ap.parse_args()
    ids = []
    if args.ids:
        ids += [x.strip() for x in args.ids.split(",") if x.strip()]
    if args.ids_file:
        for line in Path(args.ids_file).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                ids.append(line.split("\t")[0].split()[0])
    if not ids:
        print("no ids")
        return 1
    ok = 0
    for vid in ids:
        if process(vid, args.platform, args.model):
            ok += 1
    print(f"done {ok}/{len(ids)}")


if __name__ == "__main__":
    sys.exit(main())
