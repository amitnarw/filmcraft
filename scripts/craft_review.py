#!/usr/bin/env python3
"""Filmcraft craft-review measurements, 8-image packet and blind A/B sheet.

Built alongside scripts/contact_sheet.py (which is left untouched) for the
2026-12-27 craft research adoption (research/2026-12-27-craft-teardown/).
Program checks first, human judgement final: every threshold here is a STARTING
VALUE from the rulebook and flags, never silently grades a film.

What it does for a --video:
  * decodes the film once at phone-review width (default 320 px) and records
    per-frame luma mean, dominant-colour flatness, colourfulness and motion;
  * hook check on frame 0 vs frame 2 - lit, moving, readable at phone size;
  * loop seam (first vs last frame) compared with normal frame-to-frame motion;
  * single-frame brightness outliers (dips and flashes) against a local median;
  * per-shot metrics when --shots JSON (list or {"stages":[...]}/{"shots":[...]});
  * optional audio onset check (--audio/--picture-cues): detected onsets are
    matched to picture cues and classified 0..+1 frames late (starting value);
  * a contact packet of at most 8 tiles with burned frame number + time, plus
    a one-sentence --brief and --camera-note per shot.

Blind A/B (--ab-old / --ab-new): same-size matched frames, side order shuffled
per row from a recorded seed; sheet shows only A/B. The mapping is written to
blind/ab-key.json and NOT printed or opened by the script - do not read it
until your verdict is recorded. The user is judge #1.

Examples:
  python craft_review.py --video out/film.mp4 --out qa/review \
      --shots timeline.json --brief "opening window beat" --camera-note "slow push in"
  python craft_review.py --ab-old old.mp4 --ab-new new.mp4 --out qa/ab --ab-samples 4

No audio is ever played; audio is measured only. Nothing here is a substitute
for watching in motion and listening.
"""
import argparse
import datetime
import json
import math
import os
import random
import re
import secrets
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from audio_qa import decode_mono, find_ffmpeg, frame_rms_db  # noqa: E402
from sound_craft import classify_onset  # noqa: E402

REVIEW_LIMITS = {
    "hookMinLuma": 0.06,
    "hookMaxFlat": 0.55,
    "hookMinMotion": 0.003,
    "hookMinColour": 6.0,
    "dipThreshold": 0.08,
    "dipWindow": 2,
    "shotMinLuma": 0.06,
    "shotMaxFlat": 0.55,
    "shotMinColour": 6.0,
    "onsetMinFrames": 0.0,
    "onsetMaxFrames": 1.0,
    "onsetRiseDb": 6.0,
    "onsetMatchWindowS": 0.25,
    "packetMaxImages": 8,
}

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\arial.ttf",
    r"C:\Windows\Fonts\segoeui.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]


def get_font(size):
    for p in FONT_CANDIDATES:
        if os.path.isfile(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


# ------------------------------------------------------------------ probing

def ffprobe_bin(ffmpeg):
    cand = os.path.join(os.path.dirname(ffmpeg), "ffprobe.exe")
    if os.path.isfile(cand):
        return cand
    cand2 = os.path.join(os.path.dirname(ffmpeg), "ffprobe")
    if os.path.isfile(cand2):
        return cand2
    return "ffprobe"


def probe_video(ffmpeg, path):
    fp = ffprobe_bin(ffmpeg)
    p = subprocess.run([fp, "-v", "error", "-select_streams", "v:0",
                        "-show_entries",
                        "stream=width,height,r_frame_rate,nb_frames,duration:format=duration",
                        "-of", "json", path], capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError("ffprobe failed for %s: %s" % (path, p.stderr[-300:]))
    info = json.loads(p.stdout or "{}")
    st = (info.get("streams") or [{}])[0]
    num, den = (st.get("r_frame_rate", "30/1").split("/") + ["1"])[:2]
    fps = float(num) / float(den or 1)
    dur = float(st.get("duration") or (info.get("format") or {}).get("duration") or 0)
    nframes = int(st.get("nb_frames") or 0) or int(round(dur * fps))
    if not st.get("width") or not st.get("height"):
        raise RuntimeError("no video stream found in %s" % path)
    return {"width": int(st["width"]), "height": int(st["height"]),
            "fps": fps, "frames": nframes, "duration_s": dur or (nframes / fps)}


# ---------------------------------------------------------------- analysis

def review_height(orig_w, orig_h, width):
    h = int(round(orig_h * width / float(orig_w) / 2.0)) * 2
    return max(2, h)


def frame_metrics(rgb_u8):
    """Metrics for one RGB uint8 frame array (h, w, 3): luma mean, flat, colour."""
    h, w = rgb_u8.shape[:2]
    r = rgb_u8[..., 0].astype(np.float32)
    g = rgb_u8[..., 1].astype(np.float32)
    b = rgb_u8[..., 2].astype(np.float32)
    luma = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0
    q = (rgb_u8 >> 3).astype(np.int32)
    idx = (q[..., 0] << 10) | (q[..., 1] << 5) | q[..., 2]
    counts = np.bincount(idx.ravel(), minlength=32768)
    flat = float(counts.max()) / float(w * h)
    rg = r - g
    yb = 0.5 * (r + g) - b
    s_rg = float(rg.std())
    s_yb = float(yb.std())
    colour = s_rg + s_yb + 0.3 * math.sqrt(s_rg * s_rg + s_yb * s_yb)
    return {"luma": luma, "luma_mean": float(luma.mean()), "flat": flat,
            "colour": float(colour)}


def _read_exact(stream, n):
    chunks = []
    need = n
    while need > 0:
        b = stream.read(need)
        if not b:
            break
        chunks.append(b)
        need -= len(b)
    if not chunks:
        return b""
    return b"".join(chunks) if len(chunks) > 1 else chunks[0]


def analyze_video(ffmpeg, path, width=320):
    """Decode once at `width` and return per-frame series + hook/seam/dips."""
    info = probe_video(ffmpeg, path)
    w = int(min(width, info["width"])) if width else info["width"]
    w -= w % 2
    h = review_height(info["width"], info["height"], w)
    args = [ffmpeg, "-v", "error", "-nostdin", "-i", path, "-an",
            "-vf", "scale=%d:%d:flags=area" % (w, h), "-f", "image2pipe",
            "-vcodec", "rawvideo", "-pix_fmt", "rgb24", "-"]
    nbytes = w * h * 3
    means, flats, colours, motions = [], [], [], []
    luma0 = luma2 = luma_prev = luma_last = None
    proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        idx = 0
        while True:
            buf = _read_exact(proc.stdout, nbytes)
            if len(buf) < nbytes:
                break
            fr = np.frombuffer(buf, dtype=np.uint8).reshape(h, w, 3)
            m = frame_metrics(fr)
            means.append(m["luma_mean"])
            flats.append(m["flat"])
            colours.append(m["colour"])
            if luma_prev is None:
                motions.append(0.0)
            else:
                motions.append(float(np.mean(np.abs(m["luma"] - luma_prev))))
            if idx == 0:
                luma0 = m["luma"].copy()
            elif idx == 2:
                luma2 = m["luma"].copy()
            luma_prev = m["luma"]
            luma_last = m["luma"]
            idx += 1
    finally:
        try:
            proc.stdout.close()
        except Exception:
            pass
        err = proc.stderr.read().decode("utf-8", "replace") if proc.stderr else ""
        proc.wait()
    n = len(means)
    if n == 0:
        raise RuntimeError("no frames decoded from %s (%s)" % (path, err[-300:]))

    fps = info["fps"]
    # Hook: frame 0 vs frame 2 at phone width.
    hook_luma = means[0]
    hook_flat = flats[0]
    hook_colour = colours[0]
    hook_motion = float(np.mean(np.abs(luma0 - luma2))) if (luma0 is not None and luma2 is not None) else (motions[min(2, n - 1)])
    hook_flags = []
    if hook_luma < REVIEW_LIMITS["hookMinLuma"]:
        hook_flags.append("hook too dark: mean luma %.3f < %.2f" % (hook_luma, REVIEW_LIMITS["hookMinLuma"]))
    if hook_flat > REVIEW_LIMITS["hookMaxFlat"]:
        hook_flags.append("hook flat: one colour covers %.0f%% of the frame" % (hook_flat * 100.0))
    if hook_motion < REVIEW_LIMITS["hookMinMotion"]:
        hook_flags.append("hook does not move: frame 0 vs 2 differs by %.4f < %.3f"
                          % (hook_motion, REVIEW_LIMITS["hookMinMotion"]))
    if hook_colour < REVIEW_LIMITS["hookMinColour"]:
        hook_flags.append("hook washed out: colourfulness %.1f < %.1f" % (hook_colour, REVIEW_LIMITS["hookMinColour"]))
    lit = hook_luma >= REVIEW_LIMITS["hookMinLuma"] and hook_flat <= REVIEW_LIMITS["hookMaxFlat"]
    moving = hook_motion >= REVIEW_LIMITS["hookMinMotion"]
    hook = {"frame_checked": [0, min(2, n - 1)], "lit": bool(lit), "moving": bool(moving),
            "readable": bool(lit and moving), "luma": round(hook_luma, 4),
            "colour": round(hook_colour, 2), "flat": round(hook_flat, 4),
            "motion": round(hook_motion, 5), "flags": hook_flags}

    # Loop seam: first vs last frame, compared with normal frame-to-frame motion.
    seam_delta = float(np.mean(np.abs(luma0 - luma_last))) if (luma0 is not None and luma_last is not None) else 0.0
    motion_med = float(np.median(motions[1:])) if n > 2 else 0.0
    motion_p95 = float(np.percentile(motions[1:], 95)) if n > 2 else 0.0
    seam = {"first_last_mean_luma_diff": round(seam_delta, 5),
            "median_frame_motion": round(motion_med, 5),
            "p95_frame_motion": round(motion_p95, 5),
            "within_normal_motion": bool(seam_delta <= max(motion_p95, REVIEW_LIMITS["hookMinMotion"])),
            "note": "starting check: seam should sit inside the normal frame-to-frame motion range"}

    # Brightness outliers vs local median of neighbours.
    dips, flashes, outliers_out = [], [], []
    means_arr = np.asarray(means, dtype=float)
    win = REVIEW_LIMITS["dipWindow"]
    thr = REVIEW_LIMITS["dipThreshold"]
    for i in range(n):
        lo, hi = max(0, i - win), min(n, i + win + 1)
        neigh = [means_arr[j] for j in range(lo, hi) if j != i]
        if not neigh:
            continue
        neigh.sort()
        mid = len(neigh) >> 1
        local = neigh[mid] if len(neigh) % 2 else (neigh[mid - 1] + neigh[mid]) / 2.0
        delta = float(means_arr[i] - local)
        if abs(delta) > thr:
            item = {"frame": i, "t_s": round(i / fps, 3), "mean": round(float(means_arr[i]), 4),
                    "local": round(float(local), 4), "delta": round(delta, 4)}
            outliers_out.append(item)
            if delta < 0:
                dips.append(item)
            else:
                flashes.append(item)
    dips_block = {"threshold": thr, "window_frames": win, "total_frames": n,
                  "dips_count": len(dips), "flashes_count": len(flashes),
                  "outliers_count": len(outliers_out),
                  "dips": dips[:40], "flashes": flashes[:40],
                  "note": "single-frame brightness excursions vs local median; advisory"}

    series = {"frame_luma_mean": [round(v, 5) for v in means],
              "frame_flat": [round(v, 4) for v in flats],
              "frame_colour": [round(v, 2) for v in colours],
              "frame_motion": [round(v, 5) for v in motions]}
    return {"info": info, "analysis_size": [w, h], "series": series,
            "hook": hook, "seam": seam, "dips": dips_block}


def load_shots(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        obj = json.load(f)
    if isinstance(obj, dict):
        for key in ("shots", "stages"):
            if isinstance(obj.get(key), list):
                obj = obj[key]
                break
        else:
            obj = [obj]
    shots = []
    for i, s in enumerate(obj):
        if not isinstance(s, dict):
            continue
        if "startFrame" in s or "start_frame" in s:
            continue
        a = s.get("start", s.get("start_s", s.get("t0")))
        b = s.get("end", s.get("end_s", s.get("t1")))
        if a is None or b is None:
            continue
        shots.append({"index": i, "name": str(s.get("name") or s.get("id") or ("shot %d" % (i + 1))),
                      "start_s": float(a), "end_s": float(b)})
    return shots


def shot_metrics(analysis, shots):
    s = analysis["series"]
    fps = analysis["info"]["fps"]
    n = len(s["frame_luma_mean"])
    body_thr = REVIEW_LIMITS["dipThreshold"]
    out = []
    for sh in shots:
        a = max(0, int(round(sh["start_s"] * fps)))
        b = min(n, max(a + 1, int(round(sh["end_s"] * fps))))
        if a >= n:
            continue
        lum = s["frame_luma_mean"][a:b]
        flt = s["frame_flat"][a:b]
        col = s["frame_colour"][a:b]
        mot = s["frame_motion"][a:b]
        flags = []
        if float(np.mean(lum)) < REVIEW_LIMITS["shotMinLuma"]:
            flags.append("shot reads dark (mean luma %.3f)" % float(np.mean(lum)))
        if float(np.mean(flt)) > REVIEW_LIMITS["shotMaxFlat"]:
            flags.append("shot reads flat (one colour %.0f%%)" % (float(np.mean(flt)) * 100.0))
        if float(np.mean(col)) < REVIEW_LIMITS["shotMinColour"]:
            flags.append("shot reads washed out (colourfulness %.1f)" % float(np.mean(col)))
        out.append({"name": sh["name"], "start_s": round(a / fps, 3), "end_s": round(b / fps, 3),
                    "frames": b - a, "luma_mean": round(float(np.mean(lum)), 4),
                    "flat_mean": round(float(np.mean(flt)), 4),
                    "colour_mean": round(float(np.mean(col)), 2),
                    "motion_mean": round(float(np.mean(mot)), 5),
                    "flags": flags})
    return out


# ------------------------------------------------------------ audio onsets

def detect_audio_onsets(ffmpeg, audio_path, rise_db=None):
    """Detect upward energy onsets from decoded audio (measurement only)."""
    rise_db = REVIEW_LIMITS["onsetRiseDb"] if rise_db is None else float(rise_db)
    x = decode_mono(ffmpeg, audio_path)
    win_s = 0.020
    db, t = frame_rms_db(x, win=win_s, hop=0.005)
    onsets = []
    last_t = -10.0
    pre = 8
    for i in range(pre, len(db)):
        before = db[i - pre:i]
        base = float(np.median(before))
        rise = float(db[i]) - base
        if rise >= rise_db and float(db[i]) > -45.0:
            # The energy rise is detected inside a 20 ms window [t, t+win].
            # The pulse enters near the window end, so report the window end
            # (bias is then at most one 5 ms hop, ~0.15 frame at 30 fps).
            t_on = float(t[i]) + win_s
            if t_on - last_t > 0.05:
                onsets.append({"t_s": round(t_on, 3), "rise_db": round(rise, 2),
                               "level_dbfs": round(float(db[i]), 2),
                               "window_start_s": round(float(t[i]), 3)})
                last_t = t_on
    return onsets


def load_picture_cues(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        obj = json.load(f)
    items = obj
    if isinstance(obj, dict):
        for key in ("cues", "beats", "keyBeats", "events"):
            if isinstance(obj.get(key), list):
                items = obj[key]
                break
        else:
            items = []
    cues = []
    for i, it in enumerate(items):
        if isinstance(it, (int, float)):
            cues.append({"name": "cue %d" % (i + 1), "t_s": float(it)})
        elif isinstance(it, dict):
            t = None
            for k in ("t_s", "time", "t", "start", "picture_s"):
                if isinstance(it.get(k), (int, float)):
                    t = float(it[k])
                    break
            if t is not None:
                cues.append({"name": str(it.get("name") or it.get("label") or ("cue %d" % (i + 1))),
                             "t_s": t})
    return cues


def match_onsets_to_cues(onsets, picture_cues, fps, window_s=None):
    window_s = REVIEW_LIMITS["onsetMatchWindowS"] if window_s is None else float(window_s)
    matched, unmatched = [], []
    for cue in picture_cues:
        best = None
        for on in onsets:
            d = abs(on["t_s"] - cue["t_s"])
            if d <= window_s and (best is None or d < best[0]):
                best = (d, on)
        if best is None:
            unmatched.append(cue)
            continue
        on = best[1]
        cls = classify_onset(cue["t_s"], on["t_s"], fps)
        matched.append({"name": cue["name"], "picture_s": round(cue["t_s"], 3),
                        "onset_s": on["t_s"], "onset_rise_db": on["rise_db"],
                        "lateness_frames": cls["lateness_frames"], "status": cls["status"]})
    ok = sum(1 for m in matched if m["status"] == "ok")
    early = sum(1 for m in matched if m["status"] == "early")
    late = sum(1 for m in matched if m["status"] == "late")
    return {"checked": len(matched), "ok": ok, "early": early, "late": late,
            "flagged": early + late, "unmatched_picture_cues": unmatched,
            "matched": matched,
            "window_s": window_s,
            "note": "audio onsets detected from energy rise; onsets 0..+1 frame late is the starting check. "
                    "Lead-in whooshes designed to start before a cut will be flagged early; review by eye/ear."}


# ------------------------------------------------------------ sheets/packets

def _tile(img, label, thumb, strip=30, font_size=18):
    w = max(1, int(round(img.width * thumb / float(img.height))))
    im = img.resize((w, thumb), Image.LANCZOS)
    tile = Image.new("RGB", (w, thumb + strip), (12, 12, 14))
    tile.paste(im, (0, 0))
    d = ImageDraw.Draw(tile)
    d.text((8, thumb + 5), label, fill=(222, 222, 222), font=get_font(font_size))
    return tile


def build_sheet(tiles, cols, out_path):
    rows = (len(tiles) + cols - 1) // cols
    tw = max(t.width for t in tiles)
    th = max(t.height for t in tiles)
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * 6, rows * th + (rows + 1) * 6), (8, 8, 10))
    for i, tile in enumerate(tiles):
        r, c = divmod(i, cols)
        sheet.paste(tile, (6 + c * (tw + 6), 6 + r * (th + 6)))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    sheet.save(out_path, quality=92)
    return sheet


def extract_frame(ffmpeg, video, frame_idx, fps, out_path):
    # Input seeking with -ss picks the first frame whose timestamp is >= the
    # target: seek 1 ms before the frame start so the desired frame is picked
    # (seeking to mid-frame or past the last frame's centre returns the next
    # frame or nothing).
    t = max(0.0, frame_idx / float(fps) - 0.001)
    p = subprocess.run([ffmpeg, "-y", "-v", "error", "-ss", "%.6f" % t, "-i", video,
                        "-frames:v", "1", "-q:v", "2", out_path], capture_output=True, text=True)
    if p.returncode != 0 or not os.path.isfile(out_path):
        raise RuntimeError("could not extract frame %d from %s: %s" % (frame_idx, video, p.stderr[-300:]))


def make_packet(ffmpeg, video, info, analysis, out_dir, tiles=8, cols=4, thumb=360,
                brief="", camera_note="", tile_override=None):
    tiles = max(1, min(REVIEW_LIMITS["packetMaxImages"], int(tiles)))
    nframes = analysis["info"]["frames"] if analysis else info["frames"]
    fps = info["fps"]
    if tile_override:
        frames = list(tile_override)[:REVIEW_LIMITS["packetMaxImages"]]
    elif tiles == 1:
        frames = [0]
    else:
        frames = sorted(set(int(round(i * (nframes - 1) / float(tiles - 1))) for i in range(tiles)))
        if 0 not in frames:
            frames = [0] + frames[:-1]
    tile_dir = os.path.join(out_dir, "tiles")
    os.makedirs(tile_dir, exist_ok=True)
    entries, pil_tiles = [], []
    for fi in frames:
        p = os.path.join(tile_dir, "f%05d.jpg" % fi)
        extract_frame(ffmpeg, video, fi, fps, p)
        im = Image.open(p).convert("RGB")
        t_s = fi / fps
        label = "f%05d  %.2fs" % (fi, t_s)
        pil_tiles.append(_tile(im, label, thumb))
        entry = {"frame": fi, "t_s": round(t_s, 3), "file": os.path.relpath(p, out_dir).replace("\\", "/")}
        if analysis:
            entry.update({"luma_mean": analysis["series"]["frame_luma_mean"][fi],
                          "flat": analysis["series"]["frame_flat"][fi],
                          "colour": analysis["series"]["frame_colour"][fi],
                          "motion": analysis["series"]["frame_motion"][fi]})
        entries.append(entry)
    packet_path = os.path.join(out_dir, "packet.png")
    build_sheet(pil_tiles, cols, packet_path)
    packet = {"path": "packet.png", "images": entries, "image_count": len(entries),
              "max_images": REVIEW_LIMITS["packetMaxImages"], "cols": cols, "thumb_height": thumb,
              "brief": brief, "camera_note": camera_note,
              "rule": "one finished frame per shot or an 8-image packet; no 20-image dumps"}
    return packet


def _frame_stats_from_image(img, width):
    w = min(int(width), img.width)
    w -= w % 2
    h = review_height(img.width, img.height, w)
    small = img.resize((w, h), Image.BOX)
    m = frame_metrics(np.asarray(small.convert("RGB"), dtype=np.uint8))
    return {"luma_mean": round(m["luma_mean"], 4), "flat": round(m["flat"], 4),
            "colour": round(m["colour"], 2)}


def make_blind_ab(ffmpeg, old_path, new_path, out_dir, samples=4, thumb=360,
                  seed=None, width=320):
    """Build a blind matched A/B sheet; mapping written only to blind/ab-key.json."""
    samples = max(1, min(4, int(samples)))  # 4 rows x 2 sides = 8 images max
    io, inew = probe_video(ffmpeg, old_path), probe_video(ffmpeg, new_path)
    fps = inew["fps"]
    if abs(io["fps"] - fps) > 1e-3:
        print("WARNING: A/B fps differs (old %.3f, new %.3f)" % (io["fps"], fps))
    if abs(io["duration_s"] - inew["duration_s"]) > 0.1:
        print("WARNING: A/B duration differs (old %.2f s, new %.2f s); matched rows use new timeline"
              % (io["duration_s"], inew["duration_s"]))
    nframes = min(io["frames"], inew["frames"]) if io["frames"] and inew["frames"] else inew["frames"]
    seed = int(seed) if seed is not None else secrets.randbits(31)
    rng = random.Random(seed)
    if samples == 1:
        frames = [0]
    else:
        frames = sorted(set(int(round(i * (nframes - 1) / float(samples - 1))) for i in range(samples)))
    blind_dir = os.path.join(out_dir, "blind")
    tiles_dir = os.path.join(blind_dir, "tiles")
    os.makedirs(tiles_dir, exist_ok=True)
    rows, tiles, side_metrics = [], [], []
    for row, fi in enumerate(frames):
        stats_by_side = {}
        t_s = fi / fps
        po = os.path.join(tiles_dir, "row%02d_old.jpg" % row)
        pn = os.path.join(tiles_dir, "row%02d_new.jpg" % row)
        extract_frame(ffmpeg, old_path, fi, fps, po)
        extract_frame(ffmpeg, new_path, fi, fps, pn)
        im_o = Image.open(po).convert("RGB")
        im_n = Image.open(pn).convert("RGB")
        a_is_new = rng.choice([True, False])
        order = [("A", "new" if a_is_new else "old", im_n if a_is_new else im_o),
                 ("B", "old" if a_is_new else "new", im_o if a_is_new else im_n)]
        for side, source, im in order:
            stats_by_side[side] = dict(_frame_stats_from_image(im, width))
            label = "%s   f%05d  %.2fs" % (side, fi, t_s)
            tiles.append(_tile(im, label, thumb, strip=34, font_size=20))
        rows.append({"row": row, "frame": fi, "t_s": round(t_s, 3),
                     "A": "new" if a_is_new else "old", "B": "old" if a_is_new else "new"})
        side_metrics.append({"row": row, "frame": fi, "t_s": round(t_s, 3),
                             "A": stats_by_side["A"], "B": stats_by_side["B"]})
        print("blind row %d prepared (f%05d @ %.2fs)" % (row, fi, t_s))
    sheet_path = os.path.join(blind_dir, "ab-sheet.png")
    build_sheet(tiles, 2, sheet_path)
    key = {"seed": seed, "rows": rows, "old": os.path.abspath(old_path),
           "new": os.path.abspath(new_path), "fps": fps,
           "note": "UNOPENED until the reviewer records an A/B verdict. A/B side mapping per row."}
    key_path = os.path.join(blind_dir, "ab-key.json")
    with open(key_path, "w", encoding="utf-8") as f:
        json.dump(key, f, indent=2, ensure_ascii=True)
    with open(os.path.join(blind_dir, "ab-metrics.json"), "w", encoding="utf-8") as f:
        json.dump({"note": "side-labelled sample metrics only; choose A/B before opening ab-key.json",
                   "rows": side_metrics}, f, indent=2, ensure_ascii=True)
    print("blind sheet: %s (%d rows, %d images)" % (sheet_path, len(rows), len(tiles)))
    print("blind key written to %s - NOT printed; do not open it before your verdict." % key_path)


# ---------------------------------------------------------------- reports

def write_report_md(out_dir, metrics, packet):
    lines = []
    lines.append("# Craft review -- %s" % os.path.basename(metrics["video"]))
    lines.append("")
    lines.append("**Status:** automated measurements and advisory flags only. "
                 "Human eye/ear verdict is required; thresholds are starting values from the "
                 "2026-12-27 craft rulebook, not calibrated hard gates.")
    lines.append("")
    info = metrics["video_info"]
    lines.append("- video: `%s`" % metrics["video"])
    lines.append("- %dx%d @ %.3g fps, %d frames, %.2f s; analysis at %dx%d px (phone-review width)"
                 % (info["width"], info["height"], info["fps"], info["frames"], info["duration_s"],
                    metrics["analysis_size"][0], metrics["analysis_size"][1]))
    lines.append("")
    h = metrics["hook"]
    lines.append("## Hook (frame %d vs %d)" % tuple(h["frame_checked"]))
    lines.append("")
    lines.append("| lit | moving | readable | luma | flat | colour | motion | flags |")
    lines.append("|---|---|---|---|---|---|---|---|")
    lines.append("| %s | %s | %s | %.3f | %.3f | %.1f | %.4f | %s |"
                 % (h["lit"], h["moving"], h["readable"], h["luma"], h["flat"], h["colour"],
                    h["motion"], "; ".join(h["flags"]) if h["flags"] else "none"))
    lines.append("")
    s = metrics["seam"]
    lines.append("## Loop seam")
    lines.append("")
    lines.append("- first vs last frame mean luma diff: %.5f" % s["first_last_mean_luma_diff"])
    lines.append("- median frame motion: %.5f; p95: %.5f" % (s["median_frame_motion"], s["p95_frame_motion"]))
    lines.append("- within normal motion range (advisory): **%s**" % s["within_normal_motion"])
    lines.append("")
    d = metrics["dips"]
    lines.append("## Brightness outliers (local median window %d, threshold %.2f)" % (d["window_frames"], d["threshold"]))
    lines.append("")
    lines.append("- dips: **%d / %d** frames; flashes: **%d**" % (d["dips_count"], d["total_frames"], d["flashes_count"]))
    if d["dips"]:
        lines.append("- dips: " + ", ".join("f%d (%.2fs, %+.3f)" % (x["frame"], x["t_s"], x["delta"]) for x in d["dips"][:12]))
    if d["flashes"]:
        lines.append("- flashes: " + ", ".join("f%d (%.2fs, %+.3f)" % (x["frame"], x["t_s"], x["delta"]) for x in d["flashes"][:12]))
    lines.append("")
    if metrics.get("shots"):
        lines.append("## Per-shot metrics")
        lines.append("")
        lines.append("| shot | window | frames | luma | flat | colour | motion | flags |")
        lines.append("|---|---|---:|---:|---:|---:|---:|---|")
        for sh in metrics["shots"]:
            lines.append("| %s | %.2f-%.2f s | %d | %.3f | %.3f | %.1f | %.4f | %s |"
                         % (sh["name"], sh["start_s"], sh["end_s"], sh["frames"], sh["luma_mean"],
                            sh["flat_mean"], sh["colour_mean"], sh["motion_mean"],
                            "; ".join(sh["flags"]) if sh["flags"] else "none"))
        lines.append("")
    if metrics.get("audio_onsets"):
        ao = metrics["audio_onsets"]
        lines.append("## Audio onsets vs picture cues")
        lines.append("")
        if ao.get("checked", 0) == 0 and not ao.get("unmatched_picture_cues"):
            lines.append("- not run (no picture cue file supplied)" if ao.get("run") is False else "- no cues matched")
        else:
            lines.append("- matched: %d; ok (0..+1 frame late): %d; early: %d; late: %d; unmatched cues: %d"
                         % (ao.get("checked", 0), ao.get("ok", 0), ao.get("early", 0), ao.get("late", 0),
                            len(ao.get("unmatched_picture_cues", []))))
            for m in ao.get("matched", [])[:30]:
                if m["status"] != "ok":
                    lines.append("- %s: picture %.3f s, onset %.3f s, %+.2f frames (%s)"
                                 % (m["name"], m["picture_s"], m["onset_s"], m["lateness_frames"], m["status"]))
        lines.append("")
    if packet:
        lines.append("## Review packet")
        lines.append("")
        lines.append("- `packet.png` (%d images, max %d): %s" % (packet["image_count"], packet["max_images"], packet["path"]))
        if packet.get("brief"):
            lines.append("- brief: %s" % packet["brief"])
        if packet.get("camera_note"):
            lines.append("- camera note: %s" % packet["camera_note"])
        lines.append("- frames: " + ", ".join("f%d @ %.2fs" % (e["frame"], e["t_s"]) for e in packet["images"]))
        lines.append("")
    lines.append("## Not measured here")
    lines.append("")
    lines.append("- motion in real playback, audio character, hook readability in the viewer's eye; "
                 "run `scripts/audio_qa.py` for loudness/head/tail/bed and listen before sign-off.")
    lines.append("")
    with open(os.path.join(out_dir, "report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


# ------------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description="Filmcraft craft review: metrics, 8-image packet, blind A/B.")
    ap.add_argument("--video", help="film to review")
    ap.add_argument("--out", required=True, help="output directory for review artifacts")
    ap.add_argument("--width", type=int, default=320, help="analysis width in px (phone-review default 320)")
    ap.add_argument("--brief", default="", help="one-sentence brief for the packet")
    ap.add_argument("--camera-note", default="", help="camera note for the packet")
    ap.add_argument("--shots", help="shots JSON (list or timeline with stages) for per-shot metrics")
    ap.add_argument("--tiles", type=int, default=8, help="packet tiles (max 8)")
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--thumb", type=int, default=360, help="tile height in px")
    ap.add_argument("--tile-frames", default="", help="override packet frames, comma-separated")
    ap.add_argument("--no-packet", action="store_true", help="skip the contact packet")
    ap.add_argument("--audio", help="audio file for onset detection (default: --video's own audio when --picture-cues is given)")
    ap.add_argument("--picture-cues", help="picture cue times JSON (list, keyBeats, cues) for onset matching")
    ap.add_argument("--onset-window", type=float, help="seconds either side to match an onset to a cue (default 0.25)")
    ap.add_argument("--onset-rise-db", type=float, help="energy rise in dB to call an audio onset (default 6)")
    ap.add_argument("--ab-old", help="previous version for blind A/B")
    ap.add_argument("--ab-new", help="new version for blind A/B")
    ap.add_argument("--ab-samples", type=int, default=4, help="matched rows per side pair (max 4 -> 8 images)")
    ap.add_argument("--ab-seed", type=int, help="seed for side order (default random; recorded in blind key only)")
    ap.add_argument("--ab-thumb", type=int, default=360)
    ap.add_argument("--ffmpeg", help="path to ffmpeg executable")
    args = ap.parse_args(argv)

    if not args.video and not (args.ab_old and args.ab_new):
        ap.error("pass --video or both --ab-old and --ab-new")
    if bool(args.ab_old) != bool(args.ab_new):
        ap.error("--ab-old and --ab-new must be given together")
    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)
    ffmpeg = find_ffmpeg(args.ffmpeg)

    if args.video:
        video = os.path.abspath(args.video)
        if not os.path.isfile(video):
            raise SystemExit("ERROR: video not found: %s" % video)
        print("[review] analyzing %s at width %d px ..." % (video, args.width), flush=True)
        analysis = analyze_video(ffmpeg, video, width=args.width)
        info = analysis["info"]
        metrics = {
            "tool": "craft_review.py",
            "created_local": datetime.datetime.now().isoformat(timespec="seconds"),
            "video": video,
            "video_info": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in info.items()},
            "analysis_size": analysis["analysis_size"],
            "limits": REVIEW_LIMITS,
            "hook": analysis["hook"],
            "seam": analysis["seam"],
            "dips": analysis["dips"],
        }
        with open(os.path.join(out_dir, "series.json"), "w", encoding="utf-8") as f:
            json.dump({"analysis_size": analysis["analysis_size"], **analysis["series"]}, f, indent=1)
        if args.shots:
            shots_in = load_shots(args.shots)
            metrics["shots"] = shot_metrics(analysis, shots_in)
            metrics["shots_source"] = os.path.abspath(args.shots)

        if args.picture_cues:
            cue_path = os.path.abspath(args.picture_cues)
            audio_path = os.path.abspath(args.audio) if args.audio else video
            try:
                onsets = detect_audio_onsets(ffmpeg, audio_path, rise_db=args.onset_rise_db)
                cues = load_picture_cues(cue_path)
                ao = match_onsets_to_cues(onsets, cues, info["fps"], window_s=args.onset_window)
                ao["run"] = True
                ao["audio_file"] = audio_path
                ao["detected_onsets_count"] = len(onsets)
                ao["picture_cues_count"] = len(cues)
                metrics["audio_onsets"] = ao
                print("[review] audio onsets: %d detected, %d matched cues (%d ok, %d early, %d late)"
                      % (len(onsets), ao["checked"], ao["ok"], ao["early"], ao["late"]), flush=True)
            except Exception as e:
                metrics["audio_onsets"] = {"run": False, "error": str(e),
                                           "note": "audio onset check could not run"}
                print("[review] audio onset check failed: %s" % e, flush=True)
        else:
            metrics["audio_onsets"] = {"run": False, "checked": 0, "matched": [],
                                       "unmatched_picture_cues": [],
                                       "note": "not run: pass --picture-cues to check audio onsets"}

        packet = None
        if not args.no_packet:
            override = None
            if args.tile_frames:
                override = [int(x) for x in re.split(r"[,\s]+", args.tile_frames.strip()) if x.strip()]
            packet = make_packet(ffmpeg, video, info, analysis, out_dir, tiles=args.tiles,
                                 cols=args.cols, thumb=args.thumb, brief=args.brief,
                                 camera_note=args.camera_note, tile_override=override)
            metrics["packet"] = packet
        with open(os.path.join(out_dir, "metrics.json"), "w", encoding="utf-8") as f:
            json.dump(metrics, f, indent=2, ensure_ascii=True)
        write_report_md(out_dir, metrics, packet)
        h = metrics["hook"]
        d = metrics["dips"]
        print("[review] hook: lit=%s moving=%s readable=%s (luma %.3f, flat %.3f, colour %.1f, motion %.4f)"
              % (h["lit"], h["moving"], h["readable"], h["luma"], h["flat"], h["colour"], h["motion"]))
        print("[review] dips %d / %d frames; flashes %d; seam %.5f (normal <= p95 %.5f)"
              % (d["dips_count"], d["total_frames"], d["flashes_count"],
                 metrics["seam"]["first_last_mean_luma_diff"], metrics["seam"]["p95_frame_motion"]))
        if h["flags"]:
            print("[review] hook flags: " + "; ".join(h["flags"]))
        print("[review] wrote %s" % out_dir)

    if args.ab_old and args.ab_new:
        old_p, new_p = os.path.abspath(args.ab_old), os.path.abspath(args.ab_new)
        for p in (old_p, new_p):
            if not os.path.isfile(p):
                raise SystemExit("ERROR: A/B video not found: %s" % p)
        make_blind_ab(ffmpeg, old_p, new_p, out_dir, samples=args.ab_samples,
                      thumb=args.ab_thumb, seed=args.ab_seed, width=args.width)

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
