"""S7: frame-accurate burned-in caption detection (native ~30 fps).

For each clip (12 Zack 2026 refs at 480x854 + old Film 003 resized to 480x854):
  - detect caption presence per frame from white fill + dark outline mask in a
    narrow lower band (0.72-0.86 H), using best sliding-row-window mass;
  - detect caption chunk boundaries from white-text-mask IoU drop inside the
    caption line box;
  - measure onset, chunk durations, gaps, word counts (using data/zack word
    timings), vertical position, white-fill glyph height, height incl. an
    outline-inclusive envelope capped at +-3 px per side (fill + <=6 px at 854),
    and fill/outline colours.

Film 003's captions are ~2x smaller after normalising to 480x854, so its
detection thresholds are scaled (window 18 rows, min mass 120, min peak 15).

Writes data/analysis/s7_captions.json.
Usage: python scripts/s7_captions.py [id ...]
"""
import json, os, sys
import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AN = os.path.join(ROOT, "data", "analysis")
RAW = os.path.join(ROOT, "data", "raw_s7")
FILM003 = r"C:\Users\Narwal\Desktop\projects\remotion\power-bill\out\power-bill-1080.mp4"
OUT = os.path.join(AN, "s7_captions.json")
WORK_W, WORK_H = 480, 854


def load_manifest():
    m = json.load(open(os.path.join(AN, "s7_manifest.json"), encoding="utf-8"))
    return {c["id"]: c for c in m["clips"]}


def capture_sources():
    src = {}
    for cid in load_manifest():
        src[cid] = {"path": os.path.join(RAW, cid + ".mp4"), "kind": "zack"}
    src["film003"] = {"path": FILM003, "kind": "ours"}
    return src


def analyze_clip(cid, info, debug=False):
    cap = cv2.VideoCapture(info["path"])
    fps = float(cap.get(cv2.CAP_PROP_FPS))
    W0 = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H0 = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n0 = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    W, H = WORK_W, WORK_H
    ours = info["kind"] == "ours"
    y0 = int(round(0.72 * H)); y1 = int(round(0.86 * H))
    bh = y1 - y0
    k = 5  # outline adjacency radius (2 px each side at 480x854)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    win = 18 if ours else 26                     # expected caption line height in band
    min_mass = 120 if ours else 180              # filtered white-mask mass in window
    min_peak = 15 if ours else 18                # filtered white-mask peak row count
    white_v = 175 if ours else 185
    white_s = 75 if ours else 60
    dark_v = 100 if ours else 90
    comp_amin = 4 if ours else 6
    comp_amax = 260 if ours else 520
    comp_hmin = 4 if ours else 6
    comp_hmax = 30 if ours else 36
    comp_wmax = 40 if ours else 52

    presence = np.zeros(n0, dtype=bool)
    geom = np.zeros((n0, 8), dtype=float)  # cy(top+bot), top, bot, height_fill, height_stroke, x0, x1, area
    ev_score = np.zeros(n0, dtype=float)   # stable-mask change score (caption swap)
    raw_ev = np.zeros(n0, dtype=float)     # frame-to-frame mask IoU drop (localiser)
    band_mad = np.zeros(n0, dtype=float)
    white_vals = []
    dark_vals = []
    prev_gray = None
    prev_tm = None
    prev_box = (0, bh, 0, W)
    prev_pres = False
    from collections import deque
    tm_hist = deque(maxlen=8)
    srow0 = int(round(0.015 * H)); srow1 = int(round(0.115 * H))  # central caption strip
    idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if frame.shape[1] != W or frame.shape[0] != H:
            frame = cv2.resize(frame, (W, H), interpolation=cv2.INTER_AREA)
        band = frame[y0:y1]
        hsv = cv2.cvtColor(band, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(band, cv2.COLOR_BGR2GRAY)
        v = hsv[:, :, 2]; s = hsv[:, :, 1]
        white = (v >= white_v) & (s <= white_s)
        dark = (v <= dark_v)
        near_dark = cv2.dilate(dark.astype(np.uint8), ker)
        tm_raw = (white & (near_dark > 0)).astype(np.uint8)
        # keep glyph-sized white components only (drops large white paper/shirt blobs)
        nlab, lab, stats, _ = cv2.connectedComponentsWithStats(tm_raw, 8)
        tm = np.zeros_like(tm_raw)
        for ci in range(1, nlab):
            cx, cy2, cw, ch, ca = stats[ci]
            if (comp_amin <= ca <= comp_amax and comp_hmin <= ch <= comp_hmax and
                    2 <= cw <= comp_wmax and cw <= 2.8 * ch and ch <= 3.5 * cw):
                tm[lab == ci] = 1
        rp = tm.sum(axis=1).astype(float)
        # best win-row window
        css = np.concatenate([[0.0], np.cumsum(rp)])
        wsum = css[win:] - css[:-win]
        kbest = int(np.argmax(wsum))
        best_mass = float(wsum[kbest])
        peak = float(rp[kbest:kbest + win].max())
        pres = (best_mass >= min_mass) and (peak >= min_peak)
        box = None
        if pres:
            pk = kbest + int(np.argmax(rp[kbest:kbest + win]))
            thr = max(4.0, 0.16 * peak)
            # contiguous row group containing pk with rp >= thr
            a = pk
            while a > 0 and rp[a - 1] >= thr and (pk - a) < win:
                a -= 1
            b = pk + 1
            while b < bh and rp[b] >= thr and (b - pk) < win:
                b += 1
            if b - a < (7 if ours else 12):
                a, b = kbest, kbest + win
            sub = tm[a:b]
            cols = np.where(sub.sum(axis=0) > 0)[0]
            if len(cols) >= 10:
                x0c, x1c = int(cols[0]), int(cols[-1])
                area = int(sub.sum())
                # stroke: extend rows by up to 3 px while dark present in x range
                dmax = max(4.0, 0.025 * (x1c - x0c + 1))
                xa, xb = max(0, x0c - 5), min(W, x1c + 6)
                a2 = a
                while a2 > 0 and (a - a2) < 3 and dark[a2 - 1, xa:xb].sum() >= dmax:
                    a2 -= 1
                b2 = b
                while b2 < bh and (b2 - b) < 3 and dark[b2, xa:xb].sum() >= dmax:
                    b2 += 1
                presence[idx] = True
                geom[idx] = [(a + b - 1) / 2.0, a, b, b - a, b2 - a2, x0c, x1c, area]
                box = (a, b, x0c, x1c)
                if idx % 3 == 0:
                    subw = white[a:b, x0c:x1c + 1]
                    pixw = band[a:b, x0c:x1c + 1][subw]
                    if len(pixw) > 20 and len(white_vals) < 4000:
                        white_vals.append(pixw[::max(1, len(pixw) // 50)])
                    subd = dark[a:b, xa:xb]
                    pixd = band[a:b, xa:xb][subd]
                    if len(pixd) > 20 and len(dark_vals) < 4000:
                        dark_vals.append(pixd[::max(1, len(pixd) // 50)])
            else:
                pres = False
        if prev_gray is not None:
            band_mad[idx] = float(np.mean(np.abs(gray.astype(np.int16) - prev_gray.astype(np.int16))) / 255.0)
        if prev_tm is not None and (pres or prev_pres):
            if pres and prev_pres:
                ra = max(0, min(a, prev_box[0]) - 4)
                rb = min(bh, max(b, prev_box[1]) + 4)
                xa = max(0, min(int(cols[0]), prev_box[2]) - 20)
                xb = min(W, max(int(cols[-1]), prev_box[3]) + 21)
                t1 = tm[ra:rb, xa:xb]; t0 = prev_tm[ra:rb, xa:xb]
            else:
                t1 = tm; t0 = prev_tm
            inter = int(np.logical_and(t1, t0).sum())
            union = int(np.logical_or(t1, t0).sum())
            if union > 20:
                raw_ev[idx] = 1.0 - inter / float(union)
        prev_tm = tm
        prev_gray = gray
        prev_pres = pres
        if pres:
            prev_box = (a, b, int(cols[0]), int(cols[-1]))
        tm_hist.append(tm[srow0:srow1].copy())
        if len(tm_hist) == 8:
            f = idx - 3
            before = tm_hist[0].copy()
            for q in range(1, 4):
                before &= tm_hist[q]
            after = tm_hist[4].copy()
            for q in range(5, 8):
                after &= tm_hist[q]
            inter = int(np.logical_and(before, after).sum())
            union = int(np.logical_or(before, after).sum())
            if union >= 20:
                ev_score[f] = 1.0 - inter / float(union)
        idx += 1
    cap.release()
    n = idx
    dur = n / fps if n else 0.0

    # smooth presence: remove islands <=2, fill gaps <=3
    p = presence.copy()
    i = 0
    while i < n:
        if p[i]:
            j = i
            while j < n and p[j]:
                j += 1
            if j - i <= 2:
                p[i:j] = False
            i = j
        else:
            i += 1
    i = 0
    while i < n:
        if not p[i]:
            j = i
            while j < n and not p[j]:
                j += 1
            if i > 0 and j < n and (j - i) <= 3:
                p[i:j] = True
            i = j
        else:
            i += 1

    swaps = ev_score >= 0.55
    swap_groups = []
    for f in np.where(swaps)[0]:
        f = int(f)
        if swap_groups and (f - swap_groups[-1][-1]) <= max(4, int(round(0.16 * fps))):
            swap_groups[-1].append(f)
        else:
            swap_groups.append([f])
    swap_frames = []
    for grp in swap_groups:
        lo = max(0, grp[0] - 5); hi = min(n, grp[-1] + 6)
        seg = raw_ev[lo:hi]
        pk = int(np.argmax(seg)) + lo
        if raw_ev[pk] >= 0.30 and p[max(0, pk - 2)] and p[min(n - 1, pk + 2)]:
            swap_frames.append((pk, float(ev_score[grp].max()), float(raw_ev[pk])))
    # presence onsets / offsets
    toggle_frames = []
    for f in range(1, n):
        if p[f] != p[f - 1]:
            toggle_frames.append((f, "onset" if p[f] else "offset", 1.0))
    if p[0]:
        toggle_frames.append((0, "onset", 1.0))
    allev = [{"frame": f, "type": "swap", "score": round(sc, 3), "raw": round(rw, 3)} for f, sc, rw in swap_frames]
    allev += [{"frame": f, "type": t, "score": 1.0, "raw": 1.0} for f, t, _ in toggle_frames]
    allev.sort(key=lambda x: x["frame"])
    boundaries = []
    last_b = -999
    for e in allev:
        f0 = e["frame"]
        if f0 - last_b < int(round(0.16 * fps)):
            continue
        boundaries.append({"frame": int(f0), "frame_end": int(f0),
                           "t": round(float(f0 / fps), 3), "type": e["type"],
                           "swap_score": e["score"], "raw_score": e["raw"]})
        last_b = f0

    # build chunks from smoothed presence, split at swap boundaries
    chunks = []
    i = 0
    while i < n:
        if not p[i]:
            i += 1
            continue
        j = i
        while j < n and p[j]:
            j += 1
        cuts_in = [b["t"] for b in boundaries if b["type"] == "swap" and i / fps + 0.08 < b["t"] < j / fps - 0.08]
        starts = [i / fps] + cuts_in
        ends = cuts_in + [j / fps]
        for s, e in zip(starts, ends):
            if e - s >= 0.08:
                chunks.append({"start": round(float(s), 3), "end": round(float(e), 3),
                               "dur": round(float(e - s), 3), "gap_before": 0.0})
        i = j
    for k2 in range(1, len(chunks)):
        chunks[k2]["gap_before"] = round(max(0.0, chunks[k2]["start"] - chunks[k2 - 1]["end"]), 3)
    if chunks:
        chunks[0]["gap_before"] = None

    # geometry over present frames
    idx_present = np.where(p & (geom[:, 3] > 0))[0]
    if len(idx_present):
        g = geom[idx_present]
        cy_frac = (y0 + g[:, 0] + 0.5) / H
        h_fill = g[:, 3] / H
        h_stroke = g[:, 4] / H
        top_frac = (y0 + g[:, 1]) / H
        bot_frac = (y0 + g[:, 2]) / H
        w_frac = (g[:, 6] - g[:, 5]) / W
    else:
        cy_frac = h_fill = h_stroke = top_frac = bot_frac = w_frac = np.array([])

    def colstats(vals):
        if not vals:
            return None
        a = np.concatenate(vals).astype(float)
        med = np.median(a, axis=0)
        return {"n_px": int(len(a)),
                "median_rgb": [int(round(med[2])), int(round(med[1])), int(round(med[0]))],
                "p10_rgb": [int(np.percentile(a[:, 2], 10)), int(np.percentile(a[:, 1], 10)), int(np.percentile(a[:, 0], 10))],
                "p90_rgb": [int(np.percentile(a[:, 2], 90)), int(np.percentile(a[:, 1], 90)), int(np.percentile(a[:, 0], 90))]}

    words = info.get("words") or []
    word_starts = np.array([w["start"] for w in words]) if words else np.array([])
    word_ends = np.array([w["end"] for w in words]) if words else np.array([])
    for c in chunks:
        if len(word_starts):
            mids = (word_starts + word_ends) / 2.0
            mask = (mids >= c["start"] - 0.04) & (mids < c["end"] - 0.04)
            c["n_words"] = int(mask.sum())
            c["words"] = [words[i2]["word"] for i2 in np.where(mask)[0]]
        else:
            c["n_words"] = None; c["words"] = None

    align = []
    if len(word_starts) and len(chunks) > 1:
        for c in chunks[1:]:
            d = word_starts - c["start"]
            j2 = int(np.argmin(np.abs(d)))
            align.append({"t": c["start"], "nearest_word_start": round(float(word_starts[j2]), 3),
                          "err_s": round(float(c["start"] - word_starts[j2]), 3)})
    errs = np.array([abs(a2["err_s"]) for a2 in align]) if align else np.array([])

    last_end = chunks[-1]["end"] if chunks else None
    first_start = chunks[0]["start"] if chunks else None
    dur_chunks = np.array([c["dur"] for c in chunks]) if chunks else np.array([])
    gaps = np.array([c["gap_before"] for c in chunks[1:] if c["gap_before"] is not None]) if len(chunks) > 1 else np.array([])
    wc = np.array([c["n_words"] for c in chunks if c["n_words"] is not None]) if chunks else np.array([])

    summary = {
        "id": cid, "kind": info["kind"], "fps": round(fps, 3),
        "orig_width": W0, "orig_height": H0, "work_width": W, "work_height": H,
        "duration_s": round(dur, 3), "n_frames": int(n),
        "caption_present_fraction": round(float(p.mean()), 4),
        "caption_present_0_2s_fraction": round(float(p[:min(n, int(2 * fps) + 1)].mean()), 4),
        "first_caption_onset_s": first_start,
        "last_caption_end_s": last_end,
        "caption_clears_before_end_s": round(dur - last_end, 3) if last_end is not None else None,
        "n_chunks": len(chunks),
        "chunks_per_min": round(len(chunks) / (dur / 60.0), 2) if dur else None,
        "chunk_dur_median_s": round(float(np.median(dur_chunks)), 3) if len(dur_chunks) else None,
        "chunk_dur_p10_s": round(float(np.percentile(dur_chunks, 10)), 3) if len(dur_chunks) else None,
        "chunk_dur_p90_s": round(float(np.percentile(dur_chunks, 90)), 3) if len(dur_chunks) else None,
        "chunk_dur_mean_s": round(float(np.mean(dur_chunks)), 3) if len(dur_chunks) else None,
        "chunk_dur_min_s": round(float(np.min(dur_chunks)), 3) if len(dur_chunks) else None,
        "chunk_dur_max_s": round(float(np.max(dur_chunks)), 3) if len(dur_chunks) else None,
        "gap_median_s": round(float(np.median(gaps)), 3) if len(gaps) else (0.0 if len(chunks) > 1 else None),
        "gap_p90_s": round(float(np.percentile(gaps, 90)), 3) if len(gaps) else (0.0 if len(chunks) > 1 else None),
        "gap_max_s": round(float(np.max(gaps)), 3) if len(gaps) else (0.0 if len(chunks) > 1 else None),
        "frac_chunk_boundaries_direct_swap": round(float(np.mean(gaps <= 0.034)), 3) if len(gaps) else None,
        "word_chunk_median": round(float(np.median(wc)), 2) if len(wc) else None,
        "word_chunk_mean": round(float(np.mean(wc)), 2) if len(wc) else None,
        "word_chunk_p10": round(float(np.percentile(wc, 10)), 2) if len(wc) else None,
        "word_chunk_p90": round(float(np.percentile(wc, 90)), 2) if len(wc) else None,
        "words_in_chunks_total": int(np.nansum(wc)) if len(wc) else None,
        "n_words_json": len(words) if words else None,
        "boundary_align_median_abs_s": round(float(np.median(errs)), 3) if len(errs) else None,
        "boundary_align_p90_abs_s": round(float(np.percentile(errs, 90)), 3) if len(errs) else None,
        "boundary_align_frac_within_0_10s": round(float(np.mean(errs <= 0.10)), 3) if len(errs) else None,
        "boundary_align_frac_within_0_15s": round(float(np.mean(errs <= 0.15)), 3) if len(errs) else None,
        "centre_y_frac_median": round(float(np.median(cy_frac)), 4) if len(cy_frac) else None,
        "centre_y_frac_p10_p90": [round(float(np.percentile(cy_frac, 10)), 4), round(float(np.percentile(cy_frac, 90)), 4)] if len(cy_frac) else None,
        "fill_height_frac_median": round(float(np.median(h_fill)), 4) if len(h_fill) else None,
        "fill_height_frac_p10_p90": [round(float(np.percentile(h_fill, 10)), 4), round(float(np.percentile(h_fill, 90)), 4)] if len(h_fill) else None,
        "height_with_stroke_frac_median": round(float(np.median(h_stroke)), 4) if len(h_stroke) else None,
        "height_with_stroke_frac_p10_p90": [round(float(np.percentile(h_stroke, 10)), 4), round(float(np.percentile(h_stroke, 90)), 4)] if len(h_stroke) else None,
        "stroke_px_median_at_854": round(float(np.median((g[:, 4] - g[:, 3]))) if len(idx_present) else 0.0, 2) if len(idx_present) else None,
        "top_frac_median": round(float(np.median(top_frac)), 4) if len(top_frac) else None,
        "bot_frac_median": round(float(np.median(bot_frac)), 4) if len(bot_frac) else None,
        "width_frac_median": round(float(np.median(w_frac)), 4) if len(w_frac) else None,
        "width_frac_p10_p90": [round(float(np.percentile(w_frac, 10)), 4), round(float(np.percentile(w_frac, 90)), 4)] if len(w_frac) else None,
        "fill_color": colstats(white_vals),
        "dark_color": colstats(dark_vals),
        "events": boundaries,
        "chunks": chunks,
        "presence_10fps": [int(p[min(n - 1, int(round(t * fps)))]) for t in np.arange(0, dur, 0.1)],
    }
    if debug:
        print(cid, "dur", summary["duration_s"], "first", first_start, "nchunks", len(chunks),
              "chunkmed", summary["chunk_dur_median_s"], "wc", summary["word_chunk_median"],
              "cy", summary["centre_y_frac_median"], "hfill", summary["fill_height_frac_median"],
              "hstr", summary["height_with_stroke_frac_median"],
              "gap", summary["gap_median_s"], "align0.10", summary["boundary_align_frac_within_0_10s"],
              "words", summary["words_in_chunks_total"], "/", summary["n_words_json"])
        print("  events:", [(e["t"], e["type"], e.get("swap_score")) for e in boundaries[:30]])
        print("  chunks:", [(c["start"], c["end"], c["n_words"]) for c in chunks[:16]])
    return summary, {"presence": presence, "smoothed": p, "ev": ev_score, "raw_ev": raw_ev,
                     "geom": geom, "fps": fps}


def main():
    args = sys.argv[1:]
    manifest = load_manifest()
    src = capture_sources()
    out = {}
    if os.path.exists(OUT):
        out = json.load(open(OUT, encoding="utf-8"))
    ids = args if args else list(src.keys())
    for cid in ids:
        info = dict(src[cid])
        if cid in manifest:
            info["words"] = manifest[cid]["word_timings"]
        if cid == "film003":
            for cand in [os.path.join(ROOT, "data", "analysis", "s2_ours_asr.json"),
                         os.path.join(ROOT, "data", "ours", "script_ours.json")]:
                if os.path.exists(cand):
                    try:
                        d = json.load(open(cand, encoding="utf-8"))
                        info["words"] = d.get("word_timings") or d.get("words") or []
                    except Exception:
                        pass
        s, _ = analyze_clip(cid, info, debug=True)
        out[cid] = s
        json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
