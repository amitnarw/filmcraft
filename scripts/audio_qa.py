#!/usr/bin/env python3
"""Filmcraft sound QA for a rendered film or audio mix.

Measures delivered-track loudness (integrated LUFS, LRA, true peak), the head
(speech/bed present at 0.00 s, no intro sting), the tail (last 150 ms, tail
length, time to < -45 dBFS) and the pause bed floor (gap RMS proxy). Optional
word-timing JSON and dry voice stem sharpen the pause and tail detection.

Targets come from research/2026-24-reference-study 06 and 05 section 7:
  integrated -11 +/-1 LUFS (house -14 exception via --house-14)
  true peak  <= -1 dBTP
  LRA        6-8 LU (warn outside 5-10)
  head       0.00 s, first 300 ms within ~3 dB of speech median, no sting
  tail       last 150 ms <= -50 dBFS; total 0.55-0.65 s; < -45 dBFS by 0.45 s
  pause bed  floor -16 +/-3 dB rel speech (corridor -13..-22), never < -45 dBFS,
             count gaps with floor > speech-10 dB (house target <= 3 swells)

Usage:
  python audio_qa.py INPUT [--words words.json] [--vo voice.wav]
                     [--house-14] [--json report.json] [--ffmpeg PATH]

INPUT may be an MP4/MOV/WebM or WAV. Windows-friendly: the bundled Remotion
ffmpeg is found automatically. Exit code 0 on PASS/WARN, 1 on any FAIL, 2 on
usage/decoder errors. Measurements are automated proxies, not a substitute for
human audition.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

import numpy as np

SR = 48000
WIN = 0.020
HOP = 0.005
EPS = 1e-12
LAST150 = 0.150

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUNDLED_FFMPEG = os.path.join(
    _REPO_ROOT, "projects", "remotion", "node_modules", "@remotion",
    "compositor-win32-x64-msvc", "ffmpeg.exe")


# ------------------------------------------------------------------ utils

def rms_db(x):
    """RMS level in dBFS (digital silence floored at -120 dBFS)."""
    if x is None or len(x) == 0:
        return -120.0
    return float(10.0 * np.log10(max(float(np.mean(np.square(x, dtype=np.float64))), EPS)))


def frame_rms_db(x, win=WIN, hop=HOP, sr=SR):
    """Sliding RMS in dBFS. Returns (levels_db, window_start_times_s)."""
    w = int(round(win * sr))
    h = int(round(hop * sr))
    if len(x) < w:
        return np.array([rms_db(x)]), np.array([0.0])
    cs = np.concatenate(([0.0], np.cumsum(np.square(x, dtype=np.float64))))
    starts = np.arange(0, len(x) - w + 1, h)
    ms = (cs[starts + w] - cs[starts]) / w
    db = 10.0 * np.log10(np.maximum(ms, EPS))
    return db, starts / float(sr)


def worst(statuses):
    order = {"PASS": 0, "INFO": 0, "WARN": 1, "FAIL": 2}
    return max(statuses, key=lambda s: order.get(s, 0)) if statuses else "PASS"


# ------------------------------------------------------------------ ffmpeg

def find_ffmpeg(explicit=None):
    candidates = []
    if explicit:
        candidates.append(explicit)
    env = os.environ.get("FFMPEG")
    if env:
        candidates.append(env)
    here = os.path.dirname(os.path.abspath(__file__))
    candidates.append(BUNDLED_FFMPEG)
    candidates.append(os.path.normpath(os.path.join(
        _REPO_ROOT, "projects", "remotion", "node_modules", "@remotion",
        "compositor-win32-x64-msvc", "ffmpeg.exe")))
    found = shutil.which("ffmpeg")
    if found:
        candidates.append(found)
    for c in candidates:
        if c and os.path.isfile(c):
            return c
    raise SystemExit("ERROR: ffmpeg not found. Pass --ffmpeg PATH or set FFMPEG.")


def run_cmd(args, timeout=600):
    return subprocess.run(
        args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        timeout=timeout, check=False)


def decode_mono(ffmpeg, path):
    """Decode any audio/video file to 48 kHz mono float64 via ffmpeg.

    The bundled Remotion ffmpeg is built without the raw f32le muxer, so we
    decode to a temporary 24-bit WAV and read it with soundfile.
    """
    import tempfile
    import soundfile as sf
    with tempfile.TemporaryDirectory(prefix="filmcraft_audio_qa_") as td:
        tmp_wav = os.path.join(td, "decoded.wav")
        args = [ffmpeg, "-v", "error", "-nostdin", "-y", "-i", path, "-vn",
                "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s24le", "-f", "wav", tmp_wav]
        p = run_cmd(args, timeout=900)
        if p.returncode != 0 or not os.path.isfile(tmp_wav):
            msg = p.stderr.decode("utf-8", "replace").strip()
            raise RuntimeError("ffmpeg decode failed for %s: %s" % (path, msg[-500:]))
        x, sr = sf.read(tmp_wav, dtype="float64", always_2d=False)
    if sr != SR:
        raise RuntimeError("unexpected sample rate %s from ffmpeg for %s" % (sr, path))
    x = np.asarray(x, dtype=np.float64).reshape(-1)
    if x.size == 0:
        raise RuntimeError("no audio decoded from %s" % path)
    return x


_EBUR_CACHE = {}


def has_ebur128(ffmpeg):
    if ffmpeg not in _EBUR_CACHE:
        p = run_cmd([ffmpeg, "-hide_banner", "-filters"], timeout=60)
        txt = (p.stdout + p.stderr).decode("utf-8", "replace")
        _EBUR_CACHE[ffmpeg] = ("ebur128" in txt)
    return _EBUR_CACHE[ffmpeg]


def _parse_ebur128(text):
    idx = text.rfind("Summary:")
    if idx < 0:
        return None
    tail = text[idx:]
    m_i = re.search(r"Integrated loudness:\s*\n\s*I:\s*([-+0-9.inf]+)\s*LUFS", tail)
    m_l = re.search(r"Loudness range:\s*\n\s*LRA:\s*([-+0-9.inf]+)\s*LU", tail)
    m_p = re.search(r"True peak:\s*\n\s*Peak:\s*([-+0-9.inf]+)\s*dBFS", tail)
    if not (m_i and m_l and m_p):
        return None
    return {
        "integrated_lufs": float(m_i.group(1)),
        "lra_lu": float(m_l.group(1)),
        "true_peak_dbtp": float(m_p.group(1)),
    }


def _parse_loudnorm(text):
    matches = re.findall(r'\{[^{}]*"input_i"[^{}]*\}', text, flags=re.S)
    if not matches:
        return None
    norm = matches[-1].replace(":inf", ':"inf"').replace(":-inf", ':"-inf"')
    try:
        d = json.loads(norm)
    except Exception:
        return None
    return {
        "integrated_lufs": float(d["input_i"]),
        "true_peak_dbtp": float(d["input_tp"]),
        "lra_lu": float(d["input_lra"]),
    }


def measure_loudness(ffmpeg, path):
    """Integrated LUFS / LRA / true peak via ffmpeg ebur128 when available,
    else ffmpeg loudnorm's measurement report (bundled Remotion ffmpeg)."""
    if has_ebur128(ffmpeg):
        p = run_cmd([ffmpeg, "-hide_banner", "-nostats", "-nostdin", "-i", path,
                     "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
        txt = (p.stdout + p.stderr).decode("utf-8", "replace")
        vals = _parse_ebur128(txt)
        if vals:
            vals["method"] = "ffmpeg ebur128=peak=true"
            return vals
    p = run_cmd([ffmpeg, "-hide_banner", "-nostats", "-nostdin", "-i", path,
                 "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    txt = (p.stdout + p.stderr).decode("utf-8", "replace")
    if p.returncode != 0:
        raise RuntimeError("ffmpeg loudnorm failed for %s: %s" % (path, txt[-500:]))
    vals = _parse_loudnorm(txt)
    if not vals:
        raise RuntimeError("could not parse loudnorm measurement for %s" % path)
    vals["method"] = "ffmpeg loudnorm measurement (bundled ffmpeg has no ebur128)"
    return vals


# ------------------------------------------------------------- word timings

def _collect_word_lists(obj, out):
    if isinstance(obj, list):
        if obj and all(isinstance(it, dict) for it in obj):
            parsed = []
            for it in obj:
                s = it.get("start", it.get("start_time", it.get("startTime", it.get("from"))))
                e = it.get("end", it.get("end_time", it.get("endTime", it.get("to"))))
                if isinstance(s, (int, float)) and isinstance(e, (int, float)):
                    parsed.append((float(s), float(e)))
            if parsed and len(parsed) == len(obj):
                out.append(parsed)
        for it in obj:
            _collect_word_lists(it, out)
    elif isinstance(obj, dict):
        for v in obj.values():
            _collect_word_lists(v, out)


def load_words(path):
    with open(path, "r", encoding="utf-8") as f:
        obj = json.load(f)
    lists = []
    _collect_word_lists(obj, lists)
    if not lists:
        raise RuntimeError("no word timings (objects with numeric start/end) found in %s" % path)
    raw = max(lists, key=len)
    words = sorted(((max(0.0, s), e) for s, e in raw if e > s), key=lambda p: p[0])
    if not words:
        raise RuntimeError("word timings in %s are empty" % path)
    return [{"start": s, "end": e} for s, e in words]


# --------------------------------------------------------------- analysis

def speech_median_from_words(x, words, sr=SR):
    vals = []
    n = len(x)
    for w in words:
        a = int(round((w["start"] + 0.015) * sr))
        b = int(round((w["end"] - 0.015) * sr))
        a = max(0, a)
        b = min(n, b)
        if b - a >= int(0.03 * sr):
            vals.append(rms_db(x[a:b]))
    if not vals:
        return None, None
    return float(np.median(vals)), "median RMS of word interiors (15 ms trim)"


def speech_median_active(frames_db):
    """Fallback when no timings/stem: median of active (speech-level) frames."""
    hi = float(np.percentile(frames_db, 95))
    active = frames_db[frames_db >= hi - 12.0]
    if active.size == 0:
        active = frames_db
    return float(np.median(active)), "median of active 20 ms frames (>= p95 - 12 dB)"


def gaps_from_words(frames_db, frame_t, words, min_gap):
    gaps = []
    for w1, w2 in zip(words[:-1], words[1:]):
        e1, s2 = w1["end"], w2["start"]
        d = s2 - e1
        if d < min_gap - 1e-9:
            continue
        trim = min(0.14, 0.35 * d) if d >= 0.35 else min(0.08, 0.25 * d)
        a, b = e1 + trim, s2 - trim
        mask = (frame_t >= a) & (frame_t + WIN <= b + 1e-9)
        vals = frames_db[mask]
        if vals.size < 2:
            mask = (frame_t >= e1) & (frame_t + WIN <= s2 + 1e-9)
            vals = frames_db[mask]
        if vals.size == 0:
            continue
        gaps.append({
            "start": float(e1), "end": float(s2), "dur": float(d),
            "trim": float(trim),
            "floor_db": float(np.percentile(vals, 20)),
            "n_frames": int(vals.size),
        })
    return gaps


def gaps_from_dips(frames_db, frame_t, speech_med, min_gap, duration):
    """No-timing fallback: dips below speech-8 dB (then -6/-10/-5) with flanking
    speech-level audio, floor = p20 of trimmed interior frames."""
    for offset in (8.0, 6.0, 10.0, 5.0):
        th = speech_med - offset
        low = frames_db <= th
        gaps = []
        i = 0
        n = len(low)
        while i < n:
            if not low[i]:
                i += 1
                continue
            j = i
            while j + 1 < n and low[j + 1]:
                j += 1
            t0 = float(frame_t[i])
            t1 = float(frame_t[j] + WIN)
            d = t1 - t0
            i = j + 1
            if d < min_gap or t0 < 0.25 or t1 > duration - 0.25:
                continue
            before = frames_db[(frame_t >= t0 - 0.6) & (frame_t < t0)]
            after = frames_db[(frame_t > t1) & (frame_t <= t1 + 0.6)]
            if before.size == 0 or after.size == 0:
                continue
            if float(np.max(before)) < speech_med - 6.0:
                continue
            if float(np.max(after)) < speech_med - 6.0:
                continue
            trim = min(0.14, 0.35 * d)
            a, b = t0 + trim, t1 - trim
            mask = (frame_t >= a) & (frame_t + WIN <= b + 1e-9)
            vals = frames_db[mask]
            if vals.size < 2:
                vals = frames_db[(frame_t >= t0) & (frame_t + WIN <= t1 + 1e-9)]
            if vals.size == 0:
                continue
            gaps.append({
                "start": float(t0), "end": float(t1), "dur": float(d),
                "trim": float(trim),
                "floor_db": float(np.percentile(vals, 20)),
                "n_frames": int(vals.size),
            })
        if gaps:
            return gaps, "rms-dip proxy (dips <= speech - %.0f dB; no word timings)" % offset
    return [], "rms-dip proxy found no qualifying pauses"


def last_active_time(x, threshold_db, sr=SR):
    """Last time (s) a 50 ms frame is above threshold; estimate of speech end."""
    db, t = frame_rms_db(x, win=0.050, hop=0.005, sr=sr)
    above = np.where(db > threshold_db)[0]
    if above.size == 0:
        return 0.0
    return float(min(t[above[-1]] + 0.050, len(x) / float(sr)))


def quiet_time_after(x, tail_start, thr=-45.0, sr=SR):
    """Seconds after tail_start until 50 ms RMS stays below -45 dBFS."""
    db, t = frame_rms_db(x, win=0.050, hop=0.005, sr=sr)
    idx = np.where(db >= thr)[0]
    if idx.size == 0:
        return 0.0
    t_above_end = float(t[idx[-1]] + 0.050)
    return max(0.0, t_above_end - tail_start)


# ------------------------------------------------------------------ gates

def make_row(check, value, target, status, note=""):
    return {"check": check, "value": value, "target": target,
            "status": status, "note": note}


def gate_loudness(meas, house14):
    rows = []
    I = meas["integrated_lufs"]
    tp = meas["true_peak_dbtp"]
    lra = meas["lra_lu"]

    if house14:
        target_i, target_txt = -14.0, "-14.0 +/-1.0 LUFS (house exception)"
    else:
        target_i, target_txt = -11.0, "-11.0 +/-1.0 LUFS"
    l_ok = abs(I - target_i) <= 1.0
    note = ""
    if house14 and l_ok:
        note = "house -14 LUFS exception active"
    elif (not house14) and abs(I + 14.0) <= 1.0:
        note = "matches house -14 LUFS; use --house-14 if a signed exception applies"
    rows.append(make_row(
        "Integrated loudness", "%.2f LUFS" % I, target_txt,
        "PASS" if l_ok else "FAIL", note))

    rows.append(make_row(
        "True peak", "%.2f dBTP" % tp, "<= -1.0 dBTP",
        "PASS" if tp <= -1.0 else "FAIL"))

    if 6.0 <= lra <= 8.0:
        lra_st = "PASS"
    elif 5.0 <= lra <= 10.0:
        lra_st = "WARN"
    else:
        lra_st = "FAIL"
    rows.append(make_row(
        "Loudness range", "%.2f LU" % lra, "6-8 LU (warn outside 5-10)", lra_st))
    return rows


def gate_head(first300, first100, speech_med, lead_s):
    diff = first300 - speech_med
    rows = []
    if abs(diff) <= 3.0 and first100 > speech_med - 15.0:
        st = "PASS"
    elif abs(diff) <= 5.0 and first100 > speech_med - 20.0:
        st = "WARN"
    else:
        st = "FAIL"
    note = ""
    if diff < -3.0:
        note = "quiet head: possible intro/pre-roll gap or missing speech at 0.00 s"
    elif diff > 3.0:
        note = "loud head: possible intro sting/stinger over speech start"
    rows.append(make_row(
        "Head first 300 ms",
        "%.1f dBFS (%+.1f dB vs speech %.1f)" % (first300, diff, speech_med),
        "within +/-3 dB of speech median", st, note))
    if lead_s is not None:
        if lead_s <= 0.05:
            st = "PASS"
        elif lead_s <= 0.10:
            st = "WARN"
        else:
            st = "FAIL"
        rows.append(make_row(
            "Head lead (first word)", "%.3f s" % lead_s, "<= 0.05 s (speech at 0.00 s)", st))
    return rows


def gate_bed(gaps, speech_med, method):
    rows = []
    if not gaps:
        rows.append(make_row(
            "Bed floor in pauses", "no gaps found", "-16 +/-3 dB rel speech; > -45 dBFS",
            "FAIL", "no pauses detected (%s)" % method))
        return rows
    long_gaps = [g for g in gaps if g["dur"] >= 0.35 - 1e-9]
    headline = long_gaps if long_gaps else gaps
    floors = np.array([g["floor_db"] for g in headline], dtype=float)
    rel = floors - speech_med
    floor_med = float(np.median(floors))
    rel_med = float(np.median(rel))
    n = len(headline)
    n_below45 = int(np.sum(floors <= -45.0))
    n_swell = int(np.sum(rel > -10.0))

    if n_below45 > 0 or rel_med < -22.0 or rel_med > -10.0:
        st = "FAIL"
    elif -19.0 <= rel_med <= -13.0:
        st = "PASS"
    else:
        st = "WARN"
    note = ""
    if n_below45 > 0:
        note = "%d gap(s) at/below -45 dBFS (dry / dead air)" % n_below45
    elif rel_med < -22.0:
        note = "bed too quiet vs speech (drier than corridor -13..-22 dB)"
    elif rel_med > -10.0:
        note = "bed too loud vs speech"
    elif st == "WARN":
        note = "inside corridor but outside target -16 +/-3 dB"
    label = "long gaps >=0.35 s" if long_gaps else "all gaps >=0.12 s (no long gaps)"
    rows.append(make_row(
        "Bed floor in pauses",
        "%.1f dBFS (%+.1f dB rel speech; %d gaps)" % (floor_med, rel_med, n),
        "-16 +/-3 dB rel speech; corridor -13..-22", st, note))
    rows.append(make_row(
        "Dry gaps (floor <= -45)",
        "%d / %d %s" % (n_below45, n, label),
        "0 (never below -45 dBFS)",
        "PASS" if n_below45 == 0 else "FAIL"))
    rows.append(make_row(
        "Swell gaps (> speech-10)",
        "%d / %d gaps; floor p10..p90 %+.1f..%+.1f dB"
        % (n_swell, n, float(np.percentile(rel, 10)), float(np.percentile(rel, 90))),
        "<= 3 planned swells (> speech-10 dB)",
        "PASS" if n_swell <= 3 else "WARN",
        "house target: at most 2-3 planned turn/landing swells" if n_swell > 3 else ""))
    return rows


def gate_tail(last150, tail_len, tail_est, quiet_s):
    rows = []
    if last150 <= -50.0:
        st = "PASS"
    elif last150 <= -45.0:
        st = "WARN"
    else:
        st = "FAIL"
    rows.append(make_row(
        "Tail last 150 ms", "%.1f dBFS" % last150, "<= -50 dBFS", st,
        "tail not quiet enough (possible sting / held loud ending)" if st != "PASS" else ""))

    if 0.545 <= tail_len <= 0.655:
        st = "PASS"
    elif 0.45 <= tail_len <= 0.98:
        st = "WARN"
    else:
        st = "FAIL"
    val = "%.2f s%s" % (tail_len, " (estimated)" if tail_est else "")
    rows.append(make_row(
        "Tail length", val, "0.55-0.65 s (gate)", st,
        "tail source estimated from audio (no word timings / VO stem)" if tail_est else ""))

    if quiet_s is None:
        rows.append(make_row(
            "Time to < -45 dBFS", "never", "<= 0.45 s after last word", "FAIL",
            "audio never falls below -45 dBFS near the end"))
    else:
        if quiet_s <= 0.45:
            st = "PASS"
        elif quiet_s <= 0.60:
            st = "WARN"
        else:
            st = "FAIL"
        rows.append(make_row(
            "Time to < -45 dBFS", "%.2f s after last speech" % quiet_s,
            "<= 0.45 s after last word", st))
    return rows


# ------------------------------------------------------------------ main

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Filmcraft sound QA (loudness, head, tail, pause bed) for MP4/WAV.")
    ap.add_argument("input", help="rendered MP4/MOV/WebM or WAV mix")
    ap.add_argument("--words", help="word-timing JSON (objects with start/end seconds)")
    ap.add_argument("--vo", help="optional dry voice stem WAV for voice-only stats")
    ap.add_argument("--house-14", action="store_true",
                    help="apply the labelled house -14 LUFS exception (target -14 +/-1)")
    ap.add_argument("--json", dest="json_out", help="write full results to this JSON file")
    ap.add_argument("--ffmpeg", help="path to ffmpeg executable")
    ap.add_argument("--min-gap", type=float, default=0.12,
                    help="minimum word gap in seconds (default 0.12)")
    args = ap.parse_args(argv)

    input_path = os.path.abspath(args.input)
    if not os.path.isfile(input_path):
        raise SystemExit("ERROR: input not found: %s" % input_path)

    ffmpeg = find_ffmpeg(args.ffmpeg)
    try:
        x = decode_mono(ffmpeg, input_path)
    except RuntimeError as e:
        raise SystemExit("ERROR: %s" % e)
    duration = len(x) / float(SR)

    loud = measure_loudness(ffmpeg, input_path)
    frames_db, frame_t = frame_rms_db(x)

    words = None
    words_path = None
    if args.words:
        words_path = os.path.abspath(args.words)
        try:
            words = load_words(words_path)
        except Exception as e:
            raise SystemExit("ERROR: %s" % e)

    vo = None
    vo_loud = None
    vo_speech = None
    vo_last_speech = None
    if args.vo:
        vo_path = os.path.abspath(args.vo)
        if not os.path.isfile(vo_path):
            raise SystemExit("ERROR: VO stem not found: %s" % vo_path)
        try:
            vo = decode_mono(ffmpeg, vo_path)
        except RuntimeError as e:
            raise SystemExit("ERROR: %s" % e)
        vo_loud = measure_loudness(ffmpeg, vo_path)
        vo_frames_db, _ = frame_rms_db(vo)
        vo_active_med, _ = speech_median_active(vo_frames_db)
        vo_speech_from_words = None
        if words:
            vo_speech_from_words, _ = speech_median_from_words(vo, words)
        vo_speech = vo_speech_from_words if vo_speech_from_words is not None else vo_active_med
        vo_last_speech = last_active_time(vo, vo_speech - 12.0)

    # speech median: word interiors > VO-derived word interiors > active frames
    speech_med = None
    speech_method = None
    if words:
        speech_med, speech_method = speech_median_from_words(x, words)
    if speech_med is None:
        speech_med, speech_method = speech_median_active(frames_db)

    # head
    first300 = rms_db(x[:int(round(0.300 * SR))])
    first100 = rms_db(x[:int(round(0.100 * SR))])
    lead_s = words[0]["start"] if words else None

    # pause bed
    if words:
        gaps = gaps_from_words(frames_db, frame_t, words, args.min_gap)
        gap_method = "word timings (trim 0.14 s / 0.35 gap; p20 of 20 ms/5 ms frames)"
    else:
        gaps, gap_method = gaps_from_dips(frames_db, frame_t, speech_med, args.min_gap, duration)
    rel_vals = [g["floor_db"] - speech_med for g in gaps]

    # tail
    if words:
        tail_start = words[-1]["end"]
        tail_source = "last word end (word timings)"
        tail_est = False
    elif vo is not None:
        tail_start = vo_last_speech
        tail_source = "last active dry-VO frame (estimate)"
        tail_est = True
    else:
        tail_start = last_active_time(x, speech_med - 12.0)
        tail_source = "last active mix frame > speech-12 dB (estimate)"
        tail_est = True
    tail_start = min(max(tail_start, 0.0), duration)
    tail_len = duration - tail_start
    last150 = rms_db(x[-int(round(LAST150 * SR)):])
    quiet_s = quiet_time_after(x, tail_start)

    # rows
    rows = []
    rows += gate_loudness(loud, args.house_14)
    rows += gate_head(first300, first100, speech_med, lead_s)
    rows += gate_bed(gaps, speech_med, gap_method)
    rows += gate_tail(last150, tail_len, tail_est, quiet_s)

    if vo is not None:
        rows.append(make_row(
            "VO stem loudness",
            "%.2f LUFS, TP %.2f dBTP, LRA %.2f LU"
            % (vo_loud["integrated_lufs"], vo_loud["true_peak_dbtp"], vo_loud["lra_lu"]),
            "voice-only reference (no gate)", "INFO"))
        rows.append(make_row(
            "VO vs mix loudness",
            "mix - VO = %+.2f LU" % (loud["integrated_lufs"] - vo_loud["integrated_lufs"]),
            "stem comparison (no gate)", "INFO"))
        rows.append(make_row(
            "VO vs mix speech RMS",
            "VO %.1f, mix %.1f dBFS (%+.1f dB)"
            % (vo_speech, speech_med, speech_med - vo_speech),
            "voice-only reference (no gate)", "INFO",
            "speech median method (mix): " + speech_method))
        rows.append(make_row(
            "VO estimated last speech", "%.2f s of %.2f s" % (vo_last_speech, len(vo) / float(SR)),
            "used for tail start if no word timings", "INFO"))
    elif vo is None:
        pass

    statuses = [r["status"] for r in rows if r["status"] != "INFO"]
    overall = worst(statuses)
    n_fail = sum(1 for s in statuses if s == "FAIL")
    n_warn = sum(1 for s in statuses if s == "WARN")

    # console table
    print("Filmcraft sound QA -- %s" % input_path)
    print("duration %.2f s | analysis %d Hz mono | loudness: %s"
          % (duration, SR, loud["method"]))
    print("speech median: %.1f dBFS (%s)" % (speech_med, speech_method))
    print("gap method: %s | tail start: %.2f s (%s)"
          % (gap_method, tail_start, tail_source))
    if args.house_14:
        print("mode: HOUSE -14 LUFS EXCEPTION (labelled, target -14 +/-1 LUFS)")
    print("")
    widths = [22, 56, 40]
    hdr = ("Check", "Value", "Target", "Result")
    print("%-*s  %-*s  %-*s  %s" % (widths[0], hdr[0], widths[1], hdr[1],
                                    widths[2], hdr[2], hdr[3]))
    print("%s  %s  %s  %s" % ("-" * widths[0], "-" * widths[1], "-" * widths[2], "-" * 6))
    notes = []
    for r in rows:
        val = r["value"]
        if len(val) > widths[1]:
            val = val[:widths[1] - 1] + "~"
        print("%-*s  %-*s  %-*s  %s" % (widths[0], r["check"], widths[1], val,
                                        widths[2], r["target"], r["status"]))
        if r.get("note"):
            notes.append("%s: %s" % (r["check"], r["note"]))
    if notes:
        print("")
        for n in notes:
            print("note: " + n)
    print("")
    print("OVERALL: %s (%d fail, %d warn)" % (overall, n_fail, n_warn))

    result = {
        "file": input_path,
        "duration_s": round(duration, 4),
        "sample_rate_analysis": SR,
        "house_14": bool(args.house_14),
        "loudness": {
            "method": loud["method"],
            "integrated_lufs": round(float(loud["integrated_lufs"]), 3),
            "true_peak_dbtp": round(float(loud["true_peak_dbtp"]), 3),
            "lra_lu": round(float(loud["lra_lu"]), 3),
        },
        "speech_median_dbfs": round(float(speech_med), 3),
        "speech_median_method": speech_method,
        "head": {
            "first_100ms_dbfs": round(first100, 3),
            "first_300ms_dbfs": round(first300, 3),
            "first_300ms_vs_speech_db": round(first300 - speech_med, 3),
            "first_word_start_s": lead_s,
        },
        "bed": {
            "gap_method": gap_method,
            "n_gaps": len(gaps),
            "n_long_gaps": sum(1 for g in gaps if g["dur"] >= 0.35 - 1e-9),
            "floor_median_dbfs": round(float(np.median([g["floor_db"] for g in gaps])), 3) if gaps else None,
            "floor_median_rel_speech_db": round(float(np.median(rel_vals)), 3) if gaps else None,
            "n_floor_at_or_below_minus45": sum(1 for g in gaps if g["floor_db"] <= -45.0),
            "n_floor_above_speech_minus10": sum(1 for r in rel_vals if r > -10.0),
            "gaps": [
                {"start_s": round(g["start"], 3), "end_s": round(g["end"], 3),
                 "dur_s": round(g["dur"], 3),
                 "floor_dbfs": round(g["floor_db"], 2),
                 "floor_rel_speech_db": round(g["floor_db"] - speech_med, 2)}
                for g in gaps
            ],
        },
        "tail": {
            "start_s": round(tail_start, 3),
            "source": tail_source,
            "estimated": bool(tail_est),
            "tail_length_s": round(tail_len, 3),
            "last_150ms_dbfs": round(last150, 3),
            "time_to_below_minus45_s": None if quiet_s is None else round(quiet_s, 3),
        },
        "vo_stem": None,
        "checks": rows,
        "overall": overall,
        "fail_count": n_fail,
        "warn_count": n_warn,
    }
    if vo is not None:
        result["vo_stem"] = {
            "file": os.path.abspath(args.vo),
            "duration_s": round(len(vo) / float(SR), 4),
            "integrated_lufs": round(float(vo_loud["integrated_lufs"]), 3),
            "true_peak_dbtp": round(float(vo_loud["true_peak_dbtp"]), 3),
            "lra_lu": round(float(vo_loud["lra_lu"]), 3),
            "speech_median_dbfs": round(float(vo_speech), 3),
            "mix_minus_vo_speech_db": round(float(speech_med - vo_speech), 3),
            "mix_minus_vo_lufs": round(float(loud["integrated_lufs"] - vo_loud["integrated_lufs"]), 3),
            "estimated_last_speech_s": round(float(vo_last_speech), 3),
        }

    if args.json_out:
        out_path = os.path.abspath(args.json_out)
        parent = os.path.dirname(out_path)
        if parent and not os.path.isdir(parent):
            os.makedirs(parent, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=True)
        print("JSON: %s" % out_path)

    return 1 if n_fail > 0 else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
