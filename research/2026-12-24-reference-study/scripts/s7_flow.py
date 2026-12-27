"""S7: 10 fps dense optical flow: global camera motion vs local residual.

For 12 Zack 2026 refs (480x854) and Film 003 (1080p) both resized to 270x480:
  - DIS dense flow (cv2.DISOpticalFlow_create, PRESET_MEDIUM) on frames sampled
    every 0.1 s (every 3rd native frame);
  - robust affine camera model (OpenCV estimateAffine2D, RANSAC, 2.5 px
    threshold) fitted to grid correspondences derived from the dense flow;
  - per step: raw flow magnitude, global affine magnitude, residual local
    magnitude (within-step 10%-trimmed means), translation/zoom/rotation
    components;
  - normalised metrics in % frame height per second (resolution/step robust)
    plus raw work-pixel values (270x480 grid);
  - cut/transition step flags from s7_cuts.json change points; cut-spike share
    and robust motion (excluding transition steps, and 10% trimmed);
  - custom camera-share index = sum(global)/[sum(global)+sum(trimmed local)] vs
    residual local motion (an affine-vs-residual magnitude share, not a
    decomposition of raw flow energy; affine inlier fraction reported separately).

Writes data/analysis/s7_flow.json.
Usage: python scripts/s7_flow.py [id ...]
"""
import json, os, sys
import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AN = os.path.join(ROOT, "data", "analysis")
RAW = os.path.join(ROOT, "data", "raw_s7")
FILM003 = r"C:\Users\Narwal\Desktop\projects\remotion\power-bill\out\power-bill-1080.mp4"
OUT = os.path.join(AN, "s7_flow.json")
W, H = 270, 480


def fit_global_affine(flow):
    # grid points (border 8 px), step 6 px; DIS flow is dense over the frame
    ys, xs = np.mgrid[8:H - 8:6, 8:W - 8:6]
    gx = xs.ravel().astype(np.float32); gy = ys.ravel().astype(np.float32)
    fx = flow[ys, xs, 0].ravel(); fy = flow[ys, xs, 1].ravel()
    p1 = np.stack([gx, gy], axis=1)
    p2 = np.stack([gx + fx, gy + fy], axis=1)
    M = None; inl = None
    try:
        M, inl = cv2.estimateAffine2D(p1, p2, method=cv2.RANSAC,
                                      ransacReprojThreshold=2.5, maxIters=2000,
                                      confidence=0.995, refineIters=10)
    except Exception:
        M = None
    if M is None:
        M = np.array([[1.0, 0.0, float(np.median(fx))], [0.0, 1.0, float(np.median(fy))]])
        inl = np.ones((len(gx), 1), dtype=np.uint8)
    gu = M[0, 0] * gx + M[0, 1] * gy + M[0, 2] - gx
    gv = M[1, 0] * gx + M[1, 1] * gy + M[1, 2] - gy
    global_px = np.sqrt(gu * gu + gv * gv)
    flow_px = np.sqrt(fx * fx + fy * fy)
    res_px = np.sqrt((fx - gu) ** 2 + (fy - gv) ** 2)

    def trim_mean(a, frac=0.10):
        a2 = np.sort(a)
        k = max(1, int(frac * len(a2)))
        return float(a2[:-k].mean()) if len(a2) > 20 else float(a2.mean())
    A = M[:, :2]
    scale = float(np.sqrt(max(np.linalg.det(A), 1e-9)))
    rot = float(np.arctan2(M[1, 0] - M[0, 1], M[0, 0] + M[1, 1] + 1e-9))
    cx, cy = W / 2.0, H / 2.0
    cu = M[0, 0] * cx + M[0, 1] * cy + M[0, 2] - cx
    cv2_ = M[1, 0] * cx + M[1, 1] * cy + M[1, 2] - cy
    trans = float(np.hypot(cu, cv2_) / H)
    return {
        "raw_px": trim_mean(flow_px, 0.10), "global_px": float(global_px.mean()),
        "local_px": trim_mean(res_px, 0.10),
        "raw_median_px": float(np.median(flow_px)),
        "raw_p90_px": float(np.percentile(flow_px, 90)),
        "global_median_px": float(np.median(global_px)),
        "local_median_px": float(np.median(res_px)),
        "local_p90_px": float(np.percentile(res_px, 90)),
        "inlier_frac": float(np.mean(inl)) if inl is not None else None,
        "scale_minus1": scale - 1.0, "rotation_rad": rot, "trans_fracH": trans,
        "translation_px": trans * H,
    }


def analyze_clip(cid, path, kind, cuts):
    cap = cv2.VideoCapture(path)
    fps = float(cap.get(cv2.CAP_PROP_FPS))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    W0 = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H0 = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    step = max(1, int(round(fps / 10.0)))       # 3 frames at 29.97/30 fps
    dt = step / fps
    # transition intervals from change points
    cps = cuts.get("change_points", []) if cuts else []
    trans_intervals = []
    for cp in cps:
        trans_intervals.append((cp["t"] - cp["dur_s"] / 2.0 - 0.06,
                                cp["t"] + cp["dur_s"] / 2.0 + 0.06))
    for e in (cuts.get("hard_cuts", []) if cuts else []):
        trans_intervals.append((e["t_center"] - 0.06, e["t_center"] + 0.06))

    def in_transition(t0, t1):
        for a, b in trans_intervals:
            if t1 >= a and t0 <= b:
                return True
        return False

    prev = None; prev_idx = None
    rows = []; times = []; flags = []
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % step == 0:
            im = cv2.resize(frame, (W, H), interpolation=cv2.INTER_AREA)
            gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            if prev is not None:
                flow = dis.calc(prev, gray, None)
                st = fit_global_affine(flow)
                t0 = prev_idx / fps; t1 = idx / fps
                st["t_mid"] = round((t0 + t1) / 2.0, 3)
                st["is_transition_step"] = bool(in_transition(t0, t1))
                rows.append(st); times.append(st["t_mid"]); flags.append(st["is_transition_step"])
            prev = gray; prev_idx = idx
        idx += 1
    cap.release()
    dur = n / fps
    raw = np.array([r["raw_px"] for r in rows]); glob = np.array([r["global_px"] for r in rows])
    loc = np.array([r["local_px"] for r in rows]); fl = np.array(flags, dtype=bool)
    zoom = np.abs(np.array([r["scale_minus1"] for r in rows]))
    rot = np.abs(np.array([r["rotation_rad"] for r in rows]))
    trans = np.array([r["translation_px"] for r in rows])
    k_norm = 100.0 / dt / H   # px(work) per step -> % frame height per second
    nsteps = len(rows)
    sum_raw = float(raw.sum()); sum_glob = float(glob.sum()); sum_loc = float(loc.sum())
    # cut spike share: share of total raw flow energy on transition steps
    cut_share = float(raw[fl].sum() / max(sum_raw, 1e-9)) if nsteps else None
    # robust motion: exclude transition steps
    keep = ~fl
    raw_excl = raw[keep].mean() if keep.any() else None
    glob_excl = glob[keep].mean() if keep.any() else None
    loc_excl = loc[keep].mean() if keep.any() else None
    # trimmed 10% by raw magnitude
    cut10 = int(np.floor(0.10 * nsteps))
    order = np.argsort(raw)
    keep10 = order[:nsteps - cut10] if cut10 > 0 else np.arange(nsteps)
    raw_trim = float(raw[keep10].mean()) if len(keep10) else None
    # trimmed robust: also exclude transition steps (top 10% of non-transition)
    rn = raw[keep]
    if len(rn):
        c2 = int(np.floor(0.10 * len(rn)))
        raw_excl_trim = float(np.sort(rn)[:len(rn) - c2].mean()) if c2 > 0 else float(rn.mean())
    else:
        raw_excl_trim = None
    out = {
        "id": cid, "kind": kind, "fps": round(fps, 3), "orig_width": W0, "orig_height": H0,
        "work_width": W, "work_height": H, "flow_fps": round(1.0 / dt, 2), "n_steps": nsteps,
        "duration_s": round(dur, 3),
        "raw_mean_px_per_step": round(float(raw.mean()), 3),          # within-step 10% trimmed
        "global_mean_px_per_step": round(float(glob.mean()), 3),
        "local_mean_px_per_step": round(float(loc.mean()), 3),        # within-step 10% trimmed residual
        "raw_median_px_per_step": round(float(np.median(raw)), 3),
        "global_median_px_per_step": round(float(np.median(glob)), 3),
        "local_median_px_per_step": round(float(np.median(loc)), 3),
        "raw_p90_px_per_step": round(float(np.percentile(raw, 90)), 3),
        "local_p90_px_per_step": round(float(np.percentile(loc, 90)), 3),
        "mean_of_step_medians_raw_px": round(float(np.mean([r.get("raw_median_px", 0) for r in rows])), 3),
        "mean_of_step_medians_local_px": round(float(np.mean([r.get("local_median_px", 0) for r in rows])), 3),
        "raw_mean_pctH_per_s": round(float(raw.mean()) * k_norm, 2),
        "global_mean_pctH_per_s": round(float(glob.mean()) * k_norm, 2),
        "local_mean_pctH_per_s": round(float(loc.mean()) * k_norm, 2),
        "raw_median_pctH_per_s": round(float(np.median(raw)) * k_norm, 2),
        "global_median_pctH_per_s": round(float(np.median(glob)) * k_norm, 2),
        "local_median_pctH_per_s": round(float(np.median(loc)) * k_norm, 2),
        "norm_factor_px_to_pctH_per_s": round(k_norm, 4),
        # robust
        "frac_steps_transition": round(float(fl.mean()), 3) if nsteps else None,
        "cut_spike_share_energy": round(cut_share, 4) if cut_share is not None else None,
        "raw_excl_transitions_px_per_step": round(float(raw_excl), 3) if raw_excl is not None else None,
        "raw_excl_transitions_pctH_per_s": round(float(raw_excl) * k_norm, 2) if raw_excl is not None else None,
        "raw_trimmed10_px_per_step": round(float(raw_trim), 3) if raw_trim is not None else None,
        "raw_trimmed10_pctH_per_s": round(float(raw_trim) * k_norm, 2) if raw_trim is not None else None,
        "raw_excl_transitions_trimmed10_pctH_per_s":
            round(float(raw_excl_trim) * k_norm, 2) if raw_excl_trim is not None else None,
        "global_excl_transitions_pctH_per_s": round(float(glob_excl) * k_norm, 2) if glob_excl is not None else None,
        "local_excl_transitions_pctH_per_s": round(float(loc_excl) * k_norm, 2) if loc_excl is not None else None,
        # camera share
        "camera_energy_share": round(sum_glob / max(sum_glob + sum_loc, 1e-9), 4),
        "local_energy_share": round(sum_loc / max(sum_glob + sum_loc, 1e-9), 4),
        "camera_share_medians": round(
            (np.mean([r.get("global_median_px", 0) for r in rows])) /
            max(np.mean([r.get("global_median_px", 0) for r in rows]) +
                np.mean([r.get("local_median_px", 0) for r in rows]), 1e-9), 4) if nsteps else None,
        "mean_inlier_frac_overall": round(float(np.mean([r.get("inlier_frac") or 0 for r in rows])), 4) if nsteps else None,
        "mean_inlier_frac_excl_transitions": round(float(np.mean([r.get("inlier_frac") or 0 for r, kp in zip(rows, keep) if kp])), 4) if keep.any() else None,
        "frac_steps_global_gt_local": round(float(np.mean(glob > loc)), 4),
        "frac_steps_global_gt_local_excl": round(float(np.mean(glob[keep] > loc[keep])), 4) if keep.any() else None,
        "camera_energy_share_excl_transitions": round(float(glob[keep].sum() / max(glob[keep].sum() + loc[keep].sum(), 1e-9)), 4) if keep.any() else None,
        "camera_share_medians_excl": round(float(np.mean([r.get("global_median_px", 0) for r, kp in zip(rows, keep) if kp]) /
                                                max(np.mean([r.get("global_median_px", 0) for r, kp in zip(rows, keep) if kp]) +
                                                    np.mean([r.get("local_median_px", 0) for r, kp in zip(rows, keep) if kp]), 1e-9)), 4) if keep.any() else None,
        # affine components
        "zoom_pct_per_s": round(float(np.mean(zoom)) * 100.0 / dt, 2),
        "translation_pctH_per_s": round(float(np.mean(trans) / H) * 100.0 / dt, 2),
        "rotation_deg_per_s": round(float(np.mean(rot)) * 180.0 / np.pi / dt, 2),
        "zoom_pct_per_s_median_step": round(float(np.median(zoom)) * 100.0 / dt, 2),
        "translation_pctH_per_s_median_step": round(float(np.median(trans) / H) * 100.0 / dt, 2),
        # series
        "raw_px_series": [round(float(x), 2) for x in raw],
        "global_px_series": [round(float(x), 2) for x in glob],
        "local_px_series": [round(float(x), 2) for x in loc],
        "transition_step_flags": [int(x) for x in fl],
    }
    print(cid, "raw px", out["raw_mean_px_per_step"], "(pctH/s %.1f)" % out["raw_mean_pctH_per_s"],
          "global", out["global_mean_px_per_step"], "local", out["local_mean_px_per_step"],
          "camshare", out["camera_energy_share"], "cam_excl", out["camera_energy_share_excl_transitions"],
          "cutshare", out["cut_spike_share_energy"],
          "excl", out["raw_excl_transitions_pctH_per_s"], "trim", out["raw_trimmed10_pctH_per_s"],
          "inl", out["mean_inlier_frac_overall"], "inl_excl", out["mean_inlier_frac_excl_transitions"])
    return out


def main():
    args = sys.argv[1:]
    manifest = json.load(open(os.path.join(AN, "s7_manifest.json"), encoding="utf-8"))
    clips = manifest["clips"]
    cuts = json.load(open(os.path.join(AN, "s7_cuts.json"), encoding="utf-8")) if os.path.exists(os.path.join(AN, "s7_cuts.json")) else {}
    out = {}
    if os.path.exists(OUT):
        out = json.load(open(OUT, encoding="utf-8"))
    wanted = args if args else [c["id"] for c in clips] + ["film003"]
    for cid in wanted:
        if cid == "film003":
            out[cid] = analyze_clip(cid, FILM003, "ours", cuts.get("film003"))
        else:
            out[cid] = analyze_clip(cid, os.path.join(RAW, cid + ".mp4"), "zack", cuts.get(cid))
        json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
