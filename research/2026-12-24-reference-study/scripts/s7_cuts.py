"""S7: frame-level cut / transition / composition-change detection + lighting.

Native ~30 fps pass on 270x480 frames (12 Zack 2026 refs + Film 003):
  - per-frame gray MAD, changed fraction, colour-hist L1, small SSIM (upper
    64% of frame, caption band excluded), brightness;
  - hysteresis 'change episodes' with endpoint thumbnail distance -> classify
    hard cut (1-2 frame jump), fast continuous reframe (<=0.5 s snap zoom /
    whip pan / motion-blurred move), gradual transition (dissolve / slow large
    reframing), flash (brightness spike returning), or non-setup motion;
  - independent setup estimate from held-composition clustering: low-motion
    holds, merge consecutive hold thumbnails below distance threshold; count
    composition changes/min;
  - replicate 1 s tile-jump rate; compare with JSON 0.25 s cuts;
  - brightness series + fades + flash/impact frames.

Writes data/analysis/s7_cuts.json.
Usage: python scripts/s7_cuts.py [id ...]
"""
import json, os, sys, math
import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AN = os.path.join(ROOT, "data", "analysis")
RAW = os.path.join(ROOT, "data", "raw_s7")
FILM003 = r"C:\Users\Narwal\Desktop\projects\remotion\power-bill\out\power-bill-1080.mp4"
OUT = os.path.join(AN, "s7_cuts.json")
UW, UH = 270, 480            # work frame for cuts/brightness (same for refs + ours)
THUMB = (24, 12)


def thumb_dist(a, b):
    return float(np.mean(np.abs(a - b)) / 255.0)


def ssim_gray(a, b):
    # a, b float32 small grayscale; Gaussian SSIM
    C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    mu1 = cv2.GaussianBlur(a, (7, 7), 1.5)
    mu2 = cv2.GaussianBlur(b, (7, 7), 1.5)
    s1 = cv2.GaussianBlur(a * a, (7, 7), 1.5) - mu1 * mu1
    s2 = cv2.GaussianBlur(b * b, (7, 7), 1.5) - mu2 * mu2
    s12 = cv2.GaussianBlur(a * b, (7, 7), 1.5) - mu1 * mu2
    smap = ((2 * mu1 * mu2 + C1) * (2 * s12 + C2)) / ((mu1 * mu1 + mu2 * mu2 + C1) * (s1 + s2 + C2))
    return float(np.mean(smap))


def analyze_clip(cid, path, kind, json_cuts=None, debug=False):
    cap = cv2.VideoCapture(path)
    fps = float(cap.get(cv2.CAP_PROP_FPS))
    W0 = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H0 = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n0 = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    mad_u = np.zeros(n0, dtype=np.float32); chg_u = np.zeros(n0, dtype=np.float32)
    mad_full = np.zeros(n0, dtype=np.float32); mad_band = np.zeros(n0, dtype=np.float32)
    hist_u = np.zeros(n0, dtype=np.float32); ssim_u = np.zeros(n0, dtype=np.float32)
    bright = np.zeros(n0, dtype=np.float32); sats = np.zeros(n0, dtype=np.float32)
    thumb = np.zeros((n0, THUMB[1], THUMB[0], 3), dtype=np.float32)
    prev_gray = None; prev_small = None; prev_hsv = None
    idx = 0
    up_h = int(0.64 * UH)
    band_y0 = int(0.72 * UH)
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        im = cv2.resize(frame, (UW, UH), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
        bright[idx] = float(gray.mean())
        sats[idx] = float(hsv[:, :, 1].mean())
        thumb[idx] = cv2.resize(im, THUMB, interpolation=cv2.INTER_AREA).astype(np.float32)
        if idx > 0:
            d = np.abs(gray.astype(np.int16) - prev_gray.astype(np.int16))
            mad_u[idx] = float(d[:up_h].mean() / 255.0)
            chg_u[idx] = float((d[:up_h] > 25).mean())
            mad_full[idx] = float(d.mean() / 255.0)
            mad_band[idx] = float(d[band_y0:].mean() / 255.0)
            # color hist L1 upper (8x8x8 HSV)
            h1 = cv2.calcHist([hsv[:up_h]], [0, 1, 2], None, [8, 8, 8], [0, 180, 0, 256, 0, 256]).flatten()
            h0 = cv2.calcHist([prev_hsv[:up_h]], [0, 1, 2], None, [8, 8, 8], [0, 180, 0, 256, 0, 256]).flatten()
            h1 /= max(h1.sum(), 1); h0 /= max(h0.sum(), 1)
            hist_u[idx] = float(0.5 * np.abs(h1 - h0).sum())
            # SSIM on small 90x160 upper gray
            a = cv2.resize(prev_gray[:up_h], (90, 106), interpolation=cv2.INTER_AREA).astype(np.float32)
            b = cv2.resize(gray[:up_h], (90, 106), interpolation=cv2.INTER_AREA).astype(np.float32)
            ssim_u[idx] = ssim_gray(a, b)
        prev_gray = gray; prev_hsv = hsv
        idx += 1
    cap.release()
    n = idx
    dur = n / fps
    md = float(np.median(mad_u[1:n])); cd = float(np.median(chg_u[1:n]))

    # ---- thresholds for activity episodes ----
    hi_m = min(0.10, max(0.045, 2.5 * md))
    lo_m = max(0.022, 1.5 * md)
    hi_c = max(0.16, 2.2 * cd)
    lo_c = max(0.075, 1.4 * cd)
    active = (mad_u >= hi_m) | (chg_u >= hi_c)
    extend = (mad_u >= lo_m) | (chg_u >= lo_c)

    # hysteresis episodes
    eps = []
    i = 1
    while i < n:
        if active[i]:
            a = i
            while a > 1 and (mad_u[a - 1] >= lo_m * 0.85 or extend[a - 1]):
                a -= 1
            b = i
            gaps = 0
            j = i + 1
            while j < n:
                if extend[j] or mad_u[j] >= lo_m * 0.85:
                    b = j; gaps = 0
                else:
                    gaps += 1
                    if gaps > 2:
                        break
                j += 1
            eps.append((a, b))
            i = b + 1
        else:
            i += 1
    # merge overlapping episodes
    merged = []
    for a, b in eps:
        if merged and a <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    eps = merged

    def thumb_med(s, e):
        s = max(0, min(n - 1, s)); e = max(s + 1, min(n, e))
        return np.median(thumb[s:e], axis=0)

    D_MIN = 0.075
    events = []
    for (a, b) in eps:
        length = b - a + 1
        before = thumb_med(a - 4, a)
        after = thumb_med(b, min(n, b + 4))
        edist = thumb_dist(before, after)
        # also compare immediate frames and 0.4s-later persistence
        bri_before = float(np.median(bright[max(0, a - 3):a]))
        bri_after = float(np.median(bright[b:min(n, b + 3)]))
        bri_peak = float(np.max(bright[max(0, a - 1):min(n, b + 2)]))
        bri_min = float(np.min(bright[max(0, a - 1):min(n, b + 2)]))
        pm = float(np.max(mad_u[a:b + 1])); pc = float(np.max(chg_u[a:b + 1]))
        hmax = float(np.max(hist_u[a:b + 1]))
        dur_ep = length / fps
        # flash: bright peak and returns to similar thumbnail
        later = thumb_med(min(n - 2, b + 10), min(n, b + 16))
        ret_dist = thumb_dist(before, later)
        # isolated single-frame hard cut inside the episode (neighbours quiet)
        is_hard = False
        hard_f = None
        for q in range(a, b + 1):
            mq = float(mad_u[q])
            prevm = float(mad_u[q - 1]) if q - 1 >= 1 else 0.0
            nextm = float(mad_u[q + 1]) if q + 1 < n else 0.0
            if (mq >= max(0.09, 5.0 * md) and float(chg_u[q]) >= 0.30 and
                    prevm <= 0.5 * mq and nextm <= 0.5 * mq and
                    thumb_dist(thumb[q - 1], thumb[q]) > 0.08):
                is_hard = True; hard_f = int(q); break
        if (bri_peak - max(bri_before, bri_after) > 35) and edist < D_MIN and ret_dist < D_MIN:
            cls = "flash"
        elif (max(bri_before, bri_after) - bri_min > 35) and edist < D_MIN and ret_dist < D_MIN:
            cls = "black_frame"
        elif edist < D_MIN:
            cls = "motion_same_comp"
        elif length <= 2 or is_hard:
            cls = "hard_cut"
        elif dur_ep <= 0.50:
            cls = "fast_reframe"
        else:
            cls = "long_reframe"
        events.append({
            "f0": int(a), "f1": int(b), "t_start": round((a - 1) / fps, 3),
            "t_center": round((a + b) / 2.0 / fps, 3), "dur_frames": int(length),
            "dur_s": round(dur_ep, 3), "class": cls, "hard_cut_frame": hard_f,
            "endpoint_dist": round(edist, 4), "return_dist": round(ret_dist, 4),
            "peak_mad": round(pm, 4), "peak_chg": round(pc, 3), "peak_hist": round(hmax, 3),
            "bri_before": round(bri_before, 1), "bri_after": round(bri_after, 1),
            "bri_peak": round(bri_peak, 1),
        })

    setup = [e for e in events if e["class"] in ("hard_cut", "fast_reframe", "long_reframe")]
    hard = [e for e in setup if e["class"] == "hard_cut"]
    fast = [e for e in setup if e["class"] == "fast_reframe"]
    grad = [e for e in setup if e["class"] == "long_reframe"]
    flashes = [e for e in events if e["class"] == "flash"]
    blacks = [e for e in events if e["class"] == "black_frame"]

    # ---- independent held-composition clustering ----
    low = (mad_u < lo_m) & (chg_u < lo_c)
    low[0] = False
    holds = []
    i = 1
    while i < n:
        if low[i]:
            j = i
            while j < n and low[j]:
                j += 1
            if j - i >= 5:
                holds.append((i, j))
            i = j
        else:
            i += 1
    hold_thumbs = []
    for (a, b) in holds:
        mid = (a + b) // 2
        hold_thumbs.append((a, b, thumb[mid], (a + b) / 2.0 / fps))
    hold_changes = []
    prev_t = None
    for (a, b, th, tc) in hold_thumbs:
        if prev_t is None:
            prev_t = th
            continue
        dd = thumb_dist(prev_t, th)
        if dd >= 0.08:
            hold_changes.append({"t": round(tc, 3), "dist": round(dd, 4)})
            prev_t = th
        else:
            # slowly update reference slightly to allow slow drift to accumulate
            prev_t = 0.7 * prev_t + 0.3 * th
    hold_rate = len(hold_changes) / (dur / 60.0) if dur else 0.0

    # ---- 1 s tile jump replication (1 fps thumbnails / hist) ----
    sec_frames = [int(round(t * fps)) for t in np.arange(0, dur, 1.0)]
    sec_frames = [f for f in sec_frames if f < n]
    jumps = 0
    steps = max(0, len(sec_frames) - 1)
    jump_vals = []
    for q in range(1, len(sec_frames)):
        a, b = sec_frames[q - 1], sec_frames[q]
        h1 = cv2.calcHist([cv2.cvtColor(cv2.resize(thumb[a].astype(np.uint8), (180, 320)), cv2.COLOR_BGR2HSV)],
                          [0, 1, 2], None, [4, 4, 8], [0, 180, 0, 256, 0, 256]).flatten()
        h0 = cv2.calcHist([cv2.cvtColor(cv2.resize(thumb[b].astype(np.uint8), (180, 320)), cv2.COLOR_BGR2HSV)],
                          [0, 1, 2], None, [4, 4, 8], [0, 180, 0, 256, 0, 256]).flatten()
        # use direct frame thumbs for hue hist instead of 24x12 resize artefacts
        h1 = cv2.calcHist([cv2.cvtColor(cv2.resize(thumb[a].astype(np.uint8), (90, 160)), cv2.COLOR_BGR2HSV)],
                          [0, 1, 2], None, [4, 4, 8], [0, 180, 0, 256, 0, 256]).flatten()
        h0 = cv2.calcHist([cv2.cvtColor(cv2.resize(thumb[b].astype(np.uint8), (90, 160)), cv2.COLOR_BGR2HSV)],
                          [0, 1, 2], None, [4, 4, 8], [0, 180, 0, 256, 0, 256]).flatten()
        h1 /= max(h1.sum(), 1); h0 /= max(h0.sum(), 1)
        hd = float(0.5 * np.abs(h1 - h0).sum())
        jump_vals.append(hd)
        if hd >= 0.20:
            jumps += 1
    jump_rate_per_min = jumps / (steps / 60.0) if steps else 0.0
    # also thumbnail-distance 1 s jump rate
    tj = [thumb_dist(thumb[sec_frames[q - 1]], thumb[sec_frames[q]]) for q in range(1, len(sec_frames))]
    jump_thumb_rate = float(np.mean(np.array(tj) >= 0.10) * 60.0) if tj else 0.0

    # ---- compare with JSON 0.25s cuts ----
    json_match = []
    if json_cuts:
        for jc in json_cuts:
            t = jc["t"]
            best = None
            for e in events:
                dt = abs(e["t_center"] - t)
                if best is None or dt < best[0]:
                    best = (dt, e)
            near_setup = [e for e in setup if abs(e["t_center"] - t) <= 0.45]
            near_hard = [e for e in hard if abs(e["t_center"] - t) <= 0.30]
            json_match.append({"json_t": t, "json_hist_diff": jc.get("hist_diff"),
                               "nearest_event_dt": round(best[0], 3) if best else None,
                               "nearest_event_class": best[1]["class"] if best else None,
                               "matched_setup_within_0_45s": bool(near_setup),
                               "matched_hard_within_0_30s": bool(near_hard)})

    # ---------- primary composition change-point detector on thumbnails ----------
    # edge novelty: mean thumbnail over [t-0.3s,t) vs [t,t+0.3s), evaluated at 10 fps
    cs = np.concatenate([np.zeros((1, THUMB[1], THUMB[0], 3), dtype=np.float64),
                         np.cumsum(thumb.astype(np.float64), axis=0)])
    w = max(3, int(round(0.30 * fps)))
    grid_fi = [i for i in range(w, n - w, max(1, int(round(0.1 * fps))))]
    grid_t = np.array([i / fps for i in grid_fi])
    ed_series = np.zeros(len(grid_fi), dtype=float)
    for q, gf in enumerate(grid_fi):
        mb = (cs[gf] - cs[gf - w]) / w
        ma = (cs[gf + w] - cs[gf]) / w
        ed_series[q] = thumb_dist(mb, ma)
    ed_med = float(np.median(ed_series)) if len(ed_series) else 0.0
    ed_thr = max(0.09, 1.5 * ed_med)
    raw_peaks = []
    q = 0
    m_ed = len(ed_series)
    while q < m_ed:
        if ed_series[q] >= ed_thr:
            q2 = q
            while q2 < m_ed and ed_series[q2] >= ed_thr:
                q2 += 1
            kbest = q + int(np.argmax(ed_series[q:q2]))
            raw_peaks.append((float(grid_t[kbest]), float(ed_series[kbest]), int(grid_fi[kbest])))
            q = q2
        else:
            q += 1
    # enforce minimum spacing 0.45 s, keep stronger peak
    raw_peaks.sort(key=lambda x: x[0])
    peaks = []
    for pk in raw_peaks:
        if peaks and pk[0] - peaks[-1][0] < 0.45:
            if pk[1] > peaks[-1][1]:
                peaks[-1] = pk
        else:
            peaks.append(pk)

    def classify_change(tpk, gframe):
        lo = max(1, gframe - int(round(0.55 * fps)))
        hi = min(n - 1, gframe + int(round(0.55 * fps)))
        loc_m = float(np.median(mad_u[lo:hi])) if hi > lo else md
        loc_c = float(np.median(chg_u[lo:hi])) if hi > lo else cd
        am = max(0.035, 1.6 * loc_m)
        ac = max(0.08, 1.6 * loc_c)
        # restrict search to +-0.45 s
        s0 = max(1, gframe - int(round(0.45 * fps)))
        s1 = min(n, gframe + int(round(0.45 * fps)))
        # strict hard-cut test: one frame jump, quiet/stable before and after
        hard_f = None
        for f in range(max(2, gframe - int(round(0.35 * fps))), min(n - 2, gframe + int(round(0.35 * fps)) + 1)):
            mf = float(mad_u[f]); cf = float(chg_u[f])
            if (mf >= max(0.10, 4.0 * loc_m) and cf >= 0.32 and
                    thumb_dist(thumb[f - 1], thumb[f]) >= 0.08 and
                    thumb_dist(thumb[f - 2], thumb[f - 1]) <= 0.045 and
                    thumb_dist(thumb[f], thumb[f + 1]) <= 0.045 and
                    float(mad_u[f - 1]) <= 0.55 * mf and float(mad_u[f + 1]) <= 0.55 * mf):
                hard_f = f
                break
        if hard_f is None:
            act = (mad_u[s0:s1] >= am) | (chg_u[s0:s1] >= ac)
            # contiguous runs with gap <=2, nearest to gframe
            runs = []
            j = 0
            while j < len(act):
                if act[j]:
                    end = j
                    jj = j + 1
                    gap = 0
                    while jj < len(act):
                        if act[jj]:
                            end = jj; gap = 0
                        else:
                            gap += 1
                            if gap > 2:
                                break
                        jj += 1
                    runs.append((s0 + j, s0 + end))
                    j = end + 1
                else:
                    j += 1
            if runs:
                best_run = min(runs, key=lambda r: abs((r[0] + r[1]) / 2.0 - gframe))
                ra, rb = best_run
                length = rb - ra + 1
            else:
                ra, rb = gframe, gframe
                length = 1
        else:
            ra = rb = hard_f
            length = 1
        dur_ep = length / fps
        pm = float(np.max(mad_u[ra:rb + 1])); pc = float(np.max(chg_u[ra:rb + 1]))
        bri_before = float(np.median(bright[max(0, ra - 4):ra])) if ra > 0 else float(bright[0])
        bri_after = float(np.median(bright[rb:min(n, rb + 4)]))
        bri_min = float(np.min(bright[max(0, ra - 2):min(n, rb + 3)]))
        bri_max = float(np.max(bright[max(0, ra - 2):min(n, rb + 3)]))
        before = thumb_med(ra - 5, ra)
        after = thumb_med(rb, min(n, rb + 5))
        edist = thumb_dist(before, after)
        # fade/dissolve if brightness reaches extreme, or change is gentle / slow
        extreme = (bri_min < 24 and min(bri_before, bri_after) - bri_min > 25) or \
                  (bri_max > 235 and bri_max - max(bri_before, bri_after) > 25)
        if hard_f is not None:
            typ = "hard_cut"
        elif extreme:
            typ = "fade"
        elif dur_ep <= 0.50:
            typ = "fast_reframe"
        elif pm <= 2.0 * loc_m + 0.005:
            typ = "dissolve_or_gradual"
        else:
            typ = "long_reframe"
        return {"t": round(float(ra / fps) if hard_f is not None else tpk, 3), "f": int(ra), "f_end": int(rb),
                "dur_frames": int(length), "dur_s": round(dur_ep, 3), "type": typ,
                "edge_novelty": None, "endpoint_dist": round(edist, 4),
                "peak_mad": round(pm, 4), "peak_chg": round(pc, 3),
                "local_median_mad": round(loc_m, 4),
                "bri_before": round(bri_before, 1), "bri_after": round(bri_after, 1),
                "bri_min": round(bri_min, 1), "bri_max": round(bri_max, 1)}

    change_points = []
    for (tpk, edv, gf) in peaks:
        cp = classify_change(tpk, gf)
        cp["edge_novelty"] = round(edv, 4)
        change_points.append(cp)
    change_points.sort(key=lambda c: c["t"])
    # drop change points with tiny endpoint change or identical to previous within 0.3s
    cps2 = []
    for cp in change_points:
        if cp["endpoint_dist"] < D_MIN:
            continue
        if cps2 and cp["t"] - cps2[-1]["t"] < 0.35:
            continue
        cps2.append(cp)
    change_points = cps2
    cp_hard = [c for c in change_points if c["type"] == "hard_cut"]
    cp_fast = [c for c in change_points if c["type"] == "fast_reframe"]
    cp_long = [c for c in change_points if c["type"] == "long_reframe"]
    cp_diss = [c for c in change_points if c["type"] in ("dissolve_or_gradual", "fade")]
    cp_cont = cp_fast + cp_long + cp_diss
    cp_times = [c["t"] for c in change_points]
    cp_intervals = [round(b - a, 3) for a, b in zip([0.0] + cp_times, cp_times + [round(dur, 3)])]

    # endpoints for JSON matching use change_points
    json_match = []
    if json_cuts:
        for jc in json_cuts:
            t = jc["t"]
            best = None
            for e in change_points:
                dt = abs(e["t"] - t)
                if best is None or dt < best[0]:
                    best = (dt, e)
            near_setup = [e for e in change_points if abs(e["t"] - t) <= 0.45]
            near_hard = [e for e in cp_hard if abs(e["t"] - t) <= 0.30]
            json_match.append({"json_t": t, "json_hist_diff": jc.get("hist_diff"),
                               "nearest_event_dt": round(best[0], 3) if best else None,
                               "nearest_event_class": best[1]["type"] if best else None,
                               "matched_setup_within_0_45s": bool(near_setup),
                               "matched_hard_within_0_30s": bool(near_hard)})

    # ---- brightness / lighting ----
    b10 = bright[[min(n - 1, int(round(t * fps))) for t in np.arange(0, dur, 0.1)]]
    bmean = float(np.mean(bright)); bp5, bp95 = np.percentile(b10, [5, 95])
    # flash spikes from brightness (single-frame/few-frame deviation from local median)
    # local median via sliding window 11 frames
    pad = np.pad(bright, (5, 5), mode="edge")
    loc = np.array([np.median(pad[i:i + 11]) for i in range(n)])
    dev = bright - loc
    wh_spikes = []
    bl_spikes = []
    i = 0
    while i < n:
        if dev[i] > 25:
            j = i
            while j < n and dev[j] > 25:
                j += 1
            # returns?
            k = j
            while k < n and dev[k] < -10:
                k += 1
            wh_spikes.append({"t": round(i / fps, 3), "dur_frames": j - i,
                              "peak_dev": round(float(np.max(dev[i:j])), 1),
                              "brightness_peak": round(float(np.max(bright[i:j])), 1)})
            i = j
        elif dev[i] < -25:
            j = i
            while j < n and dev[j] < -25:
                j += 1
            bl_spikes.append({"t": round(i / fps, 3), "dur_frames": j - i,
                              "peak_dev": round(float(np.min(dev[i:j])), 1),
                              "brightness_min": round(float(np.min(bright[i:j])), 1)})
            i = j
        else:
            i += 1
    # fades: brightness ramps over >=0.20 s ending near black (<20) or near white (>235), or starting there
    def find_fades():
        fades = []
        # smooth over 2 frames
        bs = np.convolve(bright, np.ones(3) / 3.0, mode="same")
        # look for windows of length 6..30 frames where brightness changes monotonically by >=45
        i = 0
        used_until = -1
        while i < n:
            best = None
            for L in (6, 9, 12, 18, 24, 30):
                if i + L < n:
                    seg = bs[i:i + L + 1]
                    delta = seg[-1] - seg[0]
                    if abs(delta) >= 45:
                        # monotonic fraction
                        dif = np.diff(seg)
                        mono = np.mean(dif >= -1.0) if delta > 0 else np.mean(dif <= 1.0)
                        if mono >= 0.7:
                            endv = seg[-1]; startv = seg[0]
                            if (endv < 22 and delta < 0) or (endv > 235 and delta > 0) or \
                               (startv < 22 and delta > 0) or (startv > 235 and delta < 0):
                                best = (L, delta, startv, endv, mono)
                                break
            if best and i > used_until:
                L, delta, sv, ev, mono = best
                fades.append({"t_start": round(i / fps, 3), "t_end": round((i + L) / fps, 3),
                              "dur_s": round(L / fps, 3), "delta": round(float(delta), 1),
                              "start_bri": round(float(sv), 1), "end_bri": round(float(ev), 1),
                              "mono": round(float(mono), 2),
                              "kind": ("fade_in" if sv < 22 and delta > 0 else
                                       "fade_out" if ev < 22 and delta < 0 else
                                       "to_white" if ev > 235 else "from_white")})
                used_until = i + L - 1
                i += L
            else:
                i += 1
        return fades
    fades = find_fades()

    # min / max over 10 fps series around start/end
    out = {
        "id": cid, "kind": kind, "fps": round(fps, 3), "orig_width": W0, "orig_height": H0,
        "work_width": UW, "work_height": UH, "duration_s": round(dur, 3), "n_frames": int(n),
        "thresholds": {"hi_m": round(hi_m, 4), "lo_m": round(lo_m, 4), "hi_c": round(hi_c, 3),
                       "lo_c": round(lo_c, 3), "median_mad_u": round(md, 4), "median_chg_u": round(cd, 4),
                       "D_MIN_endpoint": D_MIN, "hold_dist": 0.08,
                       "ed_novelty_threshold": round(ed_thr, 4), "ed_novelty_median": round(ed_med, 4)},
        # primary: appearance change points (mean-thumbnail edge novelty at 10 fps)
        "change_points": change_points,
        "n_setup_changes": len(change_points),
        "n_hard_cuts": len(cp_hard), "n_fast_reframes": len(cp_fast),
        "n_long_reframes": len(cp_long), "n_dissolve_or_fade": len(cp_diss),
        "setup_change_rate_per_min": round(len(change_points) / (dur / 60.0), 2) if dur else None,
        "hard_cut_rate_per_min": round(len(cp_hard) / (dur / 60.0), 2) if dur else None,
        "fast_reframe_rate_per_min": round(len(cp_fast) / (dur / 60.0), 2) if dur else None,
        "long_reframe_rate_per_min": round(len(cp_long) / (dur / 60.0), 2) if dur else None,
        "dissolve_or_fade_rate_per_min": round(len(cp_diss) / (dur / 60.0), 2) if dur else None,
        "hard_cut_share": round(len(cp_hard) / max(len(change_points), 1), 3),
        "continuous_reframe_share": round(len(cp_cont) / max(len(change_points), 1), 3),
        "setup_times_s": cp_times,
        "setup_class_sequence": [c["type"] for c in change_points],
        "inter_setup_intervals_s": cp_intervals,
        # secondary: motion-burst hysteresis episodes (sensitive to high continuous motion)
        "episode_events": events,
        "episode_hard_cuts": hard, "episode_fast_reframes": fast, "episode_long_reframes": grad,
        "n_episodes": len(events),
        "episode_setup_rate_per_min": round(len(setup) / (dur / 60.0), 2) if dur else None,
        "n_holds": len(holds),
        "hold_change_rate_per_min": round(hold_rate, 2),
        "hold_changes": hold_changes,
        "tile_1s_jump_rate_per_min": round(jump_rate_per_min, 2),
        "tile_1s_jump_mean_hist": round(float(np.mean(jump_vals)), 3) if jump_vals else None,
        "tile_1s_jump_frac_steps": round(jumps / steps, 3) if steps else None,
        "tile_1s_thumb_jump_rate_per_min": round(jump_thumb_rate, 2),
        "json_cut_match": json_match,
        "json_cut_n": len(json_cuts) if json_cuts else None,
        "json_cut_match_setup_frac": round(float(np.mean([m["matched_setup_within_0_45s"] for m in json_match])), 3) if json_match else None,
        "json_cut_match_hard_frac": round(float(np.mean([m["matched_hard_within_0_30s"] for m in json_match])), 3) if json_match else None,
        # lighting
        "brightness_mean": round(bmean, 1),
        "brightness_p10_p90_10fps": [round(float(np.percentile(b10, 10)), 1), round(float(np.percentile(b10, 90)), 1)],
        "brightness_span_p95_p5": round(float(bp95 - bp5), 1),
        "brightness_min_max_10fps": [round(float(b10.min()), 1), round(float(b10.max()), 1)],
        "brightness_cv": round(float(np.std(b10) / max(np.mean(b10), 1e-3)), 3),
        "brightness_series_10fps": [round(float(x), 1) for x in b10],
        "saturation_mean": round(float(np.mean(sats)), 1),
        "flash_white_spikes": wh_spikes,
        "flash_black_spikes": bl_spikes,
        "n_white_flash_spikes": len(wh_spikes),
        "n_black_spikes": len(bl_spikes),
        "white_flash_rate_per_min": round(len(wh_spikes) / (dur / 60.0), 2) if dur else None,
        "fades": fades,
        "n_fades": len(fades),
        # compact per-frame series for optional plots (10 fps arrays)
        "mad_u_series_10fps": [round(float(mad_u[min(n - 1, int(round(t * fps)))]), 4) for t in np.arange(0, dur, 0.1)],
        "ssim_u_series_10fps": [round(float(ssim_u[min(n - 1, int(round(t * fps)))]), 3) for t in np.arange(0, dur, 0.1)],
    }
    if debug:
        print(cid, "dur", round(dur, 2), "ed_thr", round(ed_thr, 3))
        print("  CHANGES", len(change_points), "hard", len(cp_hard), "fast", len(cp_fast),
              "long", len(cp_long), "diss", len(cp_diss),
              "setup/min", out["setup_change_rate_per_min"], "hard/min", out["hard_cut_rate_per_min"],
              "| hold/min", out["hold_change_rate_per_min"], "| ep/min", out["episode_setup_rate_per_min"],
              "tile1s/min", out["tile_1s_jump_rate_per_min"],
              "json cuts", out["json_cut_n"], "match_setup", out["json_cut_match_setup_frac"],
              "match_hard", out["json_cut_match_hard_frac"],
              "whiteflash", len(wh_spikes), "fades", len(fades))
        for c in change_points[:45]:
            print("   CP t=%6.2f dur=%3d(%.2fs) %-16s ed=%.3f nov=%.3f pm=%.3f pc=%.2f bri %.0f->%.0f" % (
                c["t"], c["dur_frames"], c["dur_s"], c["type"], c["endpoint_dist"], c["edge_novelty"],
                c["peak_mad"], c["peak_chg"], c["bri_before"], c["bri_after"]))
    return out


def main():
    args = sys.argv[1:]
    manifest = json.load(open(os.path.join(AN, "s7_manifest.json"), encoding="utf-8"))
    clips = manifest["clips"]
    out = {}
    if os.path.exists(OUT):
        out = json.load(open(OUT, encoding="utf-8"))
    wanted = args if args else [c["id"] for c in clips] + ["film003"]
    for cid in wanted:
        if cid == "film003":
            res = analyze_clip(cid, FILM003, "ours", None, debug=True)
        else:
            c = next(c for c in clips if c["id"] == cid)
            res = analyze_clip(cid, os.path.join(RAW, cid + ".mp4"), "zack", c.get("json_cuts_025s"), debug=True)
        out[cid] = res
        json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
