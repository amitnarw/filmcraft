#!/usr/bin/env python3
"""S6: first-hand sound/music/SFX measurements on 12 recent 2026 Zack D. Films
Shorts + 4 2022 contrasts, from original-English audio only.

Outputs data/analysis/s6_features.json (per-clip features + definitions).
All measurements are on the delivered mix (voice + bed + SFX); no stem
separation is performed. See 06-zack-sound-music-sfx.md for definitions/limits.
"""
import json, re, sys, time, warnings
from pathlib import Path
# avoid local scripts/coverage.py shadowing the coverage package numba needs
sys.path = [p for p in sys.path if Path(p or ".").resolve() != Path(__file__).resolve().parent]
import numpy as np
import soundfile as sf
from scipy import signal
import librosa

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
WAV = ROOT / "data" / "raw_s6" / "wav"
OUT = ROOT / "data" / "analysis" / "s6_features.json"
SR = 48000
RECENT = ["rQ64SjmogKg", "E3eEJiceNrY", "HPz6XuudIVo", "Wan3zZ2efH0", "aMG9oMNiRXg",
          "f4maj812xzQ", "mCQOfy300tw", "zHEC3ojOCA0", "8H_kI3jisUc", "ku7gilLtrM8",
          "l6wc3_g3phc", "GwgYkoaKcGI"]
OLD = ["28tsWUtJP7U", "qKP5dQVvCfA", "77gFoiRxHto", "MMaQpXnMaDk"]
IDS = RECENT + OLD
BANDS = {"sub": (25, 90), "bass": (90, 250), "mid": (250, 2000), "hi": (2000, 8000), "air": (8000, 16000)}
TURN_CORE = {"but", "so", "then", "now", "well", "because"}
TURN_ANY = TURN_CORE | {"and", "next", "you"}


def db(x):
    return 20.0 * np.log10(np.maximum(1e-9, np.sqrt(np.mean(np.square(x)))))


def rms_db_seg(y, a, b, sr=SR):
    a = max(0, int(a * sr)); b = min(len(y), int(b * sr))
    if b - a < 8:
        return None
    return float(db(y[a:b]))


def sent_final(word):
    return bool(re.search(r"[.!?][\"')\]]?$", word.strip()))


def clean_word(w):
    return re.sub(r"^[^A-Za-z0-9']+|[^A-Za-z0-9']+$", "", w).lower()


def frame_env(x, win_s, hop_s, sr=SR):
    win = int(win_s * sr); hop = int(hop_s * sr)
    if len(x) < win:
        return np.array([db(x)]), np.array([0.0])
    n = 1 + (len(x) - win) // hop
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    fr = np.sqrt(np.mean(np.square(x[idx]), axis=1))
    return 20.0 * np.log10(np.maximum(fr, 1e-9)), np.arange(n) * hop_s + win_s / 2


def safe_pct(v, q):
    v = np.asarray(v, float); v = v[~np.isnan(v)]
    if len(v) == 0:
        return None
    return float(np.percentile(v, q))


def safe_med(v):
    v = np.asarray(v, float); v = v[~np.isnan(v)]
    if len(v) == 0:
        return None
    return float(np.median(v))


def analyze(vid):
    x, sr = sf.read(str(WAV / f"{vid}.wav"), dtype="float32", always_2d=True)
    assert sr == SR
    y = x.mean(axis=1).astype(np.float64)
    T = len(y) / SR
    js = json.loads((ROOT / "data" / "zack" / f"{vid}.json").read_text(encoding="utf-8"))
    wt = js["audio"]["word_timings"]
    n_words = len(wt)
    r = {
        "id": vid, "era": "2026" if vid in RECENT else "2022",
        "title": js["title"], "upload_date": js["upload_date"],
        "view_count": js["view_count"], "duration_full_s": js["duration_full_s"],
        "asr_duration_s": js["audio"]["duration_s"], "audio_duration_s": round(T, 3),
        "n_words": n_words, "wps_asr": js["audio"]["words_per_s"],
        "f0_median_hz_stored": js["audio"]["f0_median_hz"],
    }
    # sentence structure from ASR words
    sents = []; cur = []
    for i, w in enumerate(wt):
        cur.append(i)
        if sent_final(w["word"]):
            sents.append(cur); cur = []
    if cur:
        sents.append(cur)
    sent_starts = [wt[s[0]]["start"] for s in sents]
    sent_ends = [wt[s[-1]]["end"] for s in sents]
    sent_word0 = [clean_word(wt[s[0]]["word"]) for s in sents]
    r["n_sentences"] = len(sents)
    r["n_sentence_initial_core_turns"] = sum(w in TURN_CORE for w in sent_word0)
    r["n_sentence_initial_any_turn"] = sum(w in TURN_ANY for w in sent_word0)
    r["final_sentence_n_words"] = len(sents[-1]) if sents else None
    r["final_sentence_start_s"] = round(sent_starts[-1], 2) if sents else None
    r["final_sentence_start_frac"] = round(sent_starts[-1] / T, 3) if sents else None
    r["first_turn_time_s"] = next((round(sent_starts[i], 2) for i, w in enumerate(sent_word0) if i > 0 and w in TURN_CORE), None)
    r["speech_span_s"] = round(wt[-1]["end"] - wt[0]["start"], 2)
    r["tail_after_last_word_s"] = round(T - wt[-1]["end"], 2)
    r["lead_s"] = round(wt[0]["start"], 3)

    # ---------- band filters & frame envelopes ----------
    filt = {}
    for k, (lo, hi) in BANDS.items():
        sos = signal.butter(4, [lo, hi], btype="bandpass", fs=SR, output="sos")
        filt[k] = signal.sosfilt(sos, y)
    sos150 = signal.butter(4, [30, 150], btype="bandpass", fs=SR, output="sos")
    y150 = signal.sosfilt(sos150, y)
    sos_sub60 = signal.butter(4, [25, 60], btype="bandpass", fs=SR, output="sos")
    sos_6090 = signal.butter(4, [60, 90], btype="bandpass", fs=SR, output="sos")
    y_sub60 = signal.sosfilt(sos_sub60, y)
    y_6090 = signal.sosfilt(sos_6090, y)

    # ---------- speech stats (word interiors trimmed 15 ms per edge) ----------
    sp_total = []; sp_band = {k: [] for k in BANDS}
    for w in wt:
        a = int((w["start"] + 0.015) * SR); b = int((w["end"] - 0.015) * SR)
        if b - a < int(0.04 * SR):
            continue
        sp_total.append(float(db(y[a:b])))
        for k in BANDS:
            sp_band[k].append(float(db(filt[k][a:b])))
    speech_rms = safe_med(sp_total)
    speech_p10 = safe_pct(sp_total, 10); speech_p90 = safe_pct(sp_total, 90)
    sp_sub60 = []; sp_6090 = []
    for w in wt:
        a = int((w["start"] + 0.02) * SR); b = int((w["end"] - 0.02) * SR)
        if b - a >= int(0.04 * SR):
            sp_sub60.append(float(db(y_sub60[a:b]))); sp_6090.append(float(db(y_6090[a:b])))
    r["speech"] = {
        "sub60_median_dbfs": round(safe_med(sp_sub60), 2), "band60_90_median_dbfs": round(safe_med(sp_6090), 2),
        "rms_median_dbfs": round(speech_rms, 2),
        "rms_p10_dbfs": round(speech_p10, 2), "rms_p90_dbfs": round(speech_p90, 2),
        "dynamics_p90_p10_db": round(speech_p90 - speech_p10, 2),
        "band_median_dbfs": {k: round(safe_med(sp_band[k]), 2) for k in BANDS},
        "n_word_intervals_used": len(sp_total),
    }
    # low-band (30-150) speech median, frame envelope (25 ms / 10 ms)
    e150, t_env = frame_env(y150, 0.025, 0.010)
    sp150_vals = []
    for w in wt:
        i0 = int((w["start"] + 0.03) / 0.010); i1 = int((w["end"] - 0.03) / 0.010)
        if i1 > i0 + 1:
            sp150_vals.append(e150[i0:i1])
    speech_low150 = safe_med(np.concatenate(sp150_vals)) if sp150_vals else None
    r["speech"]["low150_rms_median_dbfs"] = round(speech_low150, 2)

    # ---------- gaps ----------
    gaps_raw = []
    for i, (w1, w2) in enumerate(zip(wt[:-1], wt[1:])):
        g = w2["start"] - w1["end"]
        if g >= 0.12:
            gaps_raw.append({
                "i": i, "start": w1["end"], "end": w2["start"], "dur": g,
                "prev": w1["word"], "next": w2["word"],
                "prev_sent_final": sent_final(w1["word"]),
                "next_sent_start": any(abs(w2["start"] - s) < 1e-6 for s in sent_starts),
                "next_core_turn": clean_word(w2["word"]) in TURN_CORE,
                "next_any_turn": clean_word(w2["word"]) in TURN_ANY,
            })
    r["gaps"] = {
        "n_ge_012": len(gaps_raw),
        "n_ge_025": sum(g["dur"] >= 0.25 for g in gaps_raw),
        "n_ge_050": sum(g["dur"] >= 0.50 for g in gaps_raw),
        "median_s": round(safe_med([g["dur"] for g in gaps_raw]), 3) if gaps_raw else None,
        "max_s": round(max([g["dur"] for g in gaps_raw]), 3) if gaps_raw else None,
        "rate_ge_025_per_min": round(sum(g["dur"] >= 0.25 for g in gaps_raw) / (T / 60), 2),
        "frac_ge_025_sent_final": round(np.mean([g["prev_sent_final"] for g in gaps_raw if g["dur"] >= 0.25]), 3) if any(g["dur"] >= 0.25 for g in gaps_raw) else None,
        "frac_ge_025_next_core_turn": round(np.mean([g["next_core_turn"] for g in gaps_raw if g["dur"] >= 0.25]), 3) if any(g["dur"] >= 0.25 for g in gaps_raw) else None,
    }

    # frame (20 ms / 5 ms) cache for gap frame stats
    micro_win = int(0.020 * SR); micro_hop = int(0.005 * SR)

    def micro_frames(a, b):
        idx = np.arange(a, max(a, b - micro_win + 1), micro_hop)
        idx = idx[idx + micro_win <= b]
        if len(idx) == 0:
            return None, None
        tot = np.array([db(y[i:i + micro_win]) for i in idx])
        bands = {k: np.array([db(filt[k][i:i + micro_win]) for i in idx]) for k in BANDS}
        return tot, bands

    # bed floor: gaps >= 0.24 s, trim min(0.10, 0.30*g) each side
    gap_bed_rows = []
    floor_tot_frames = []
    floor_band_frames = {k: [] for k in BANDS}
    for g in gaps_raw:
        if g["dur"] < 0.24:
            continue
        pad = min(0.10, 0.30 * g["dur"])
        a = int((g["start"] + pad) * SR); b = int((g["end"] - pad) * SR)
        if b - a < int(0.05 * SR):
            continue
        tot, bands = micro_frames(a, b)
        if tot is None:
            continue
        fl = float(np.percentile(tot, 20))
        sel = tot <= fl + 1.5
        for k in BANDS:
            floor_band_frames[k].extend(bands[k][sel].tolist())
        floor_tot_frames.extend(tot[sel].tolist())
        gap_bed_rows.append({"start": g["start"], "end": g["end"], "dur": g["dur"], "floor_db": fl,
                             "med_db": float(np.median(tot)), "n_frames": int(len(tot)),
                             "prev": g["prev"], "next": g["next"]})
    floor_med = safe_med(floor_tot_frames)
    floor_band_med = {k: safe_med(floor_band_frames[k]) for k in BANDS}
    r["bed"] = {
        "n_gaps_used": len(gap_bed_rows),
        "gap_floor_median_dbfs": round(floor_med, 2) if floor_med is not None else None,
        "gap_floor_p10_dbfs": round(safe_pct([g["floor_db"] for g in gap_bed_rows], 10), 2) if gap_bed_rows else None,
        "gap_floor_p90_dbfs": round(safe_pct([g["floor_db"] for g in gap_bed_rows], 90), 2) if gap_bed_rows else None,
        "gap_floor_spread_p90_p10_db": round(safe_pct([g["floor_db"] for g in gap_bed_rows], 90) - safe_pct([g["floor_db"] for g in gap_bed_rows], 10), 2) if gap_bed_rows else None,
        "floor_band_median_dbfs": {k: round(floor_band_med[k], 2) for k in BANDS},
        "floor_below_speech_db": round(speech_rms - floor_med, 2) if floor_med is not None else None,
        "floor_below_speech_band_db": {k: round(safe_med(sp_band[k]) - floor_band_med[k], 2) for k in BANDS},
        "frac_gaps_floor_above_m45_dbfs": round(float(np.mean([g["floor_db"] > -45 for g in gap_bed_rows])), 3) if gap_bed_rows else None,
        "frac_gaps_floor_above_m40_dbfs": round(float(np.mean([g["floor_db"] > -40 for g in gap_bed_rows])), 3) if gap_bed_rows else None,
        "frac_gaps_floor_above_speech_minus_30_db": round(float(np.mean([g["floor_db"] > speech_rms - 30 for g in gap_bed_rows])), 3) if gap_bed_rows else None,
        "min_gap_floor_dbfs": round(min([g["floor_db"] for g in gap_bed_rows]), 2) if gap_bed_rows else None,
        "gap_rows": gap_bed_rows,
    }
    # whole-gap median RMS (all gaps >=.24, raw gap including edges) for comparison
    whole = []
    for g in gaps_raw:
        if g["dur"] >= 0.24:
            whole.append(rms_db_seg(y, g["start"], g["end"]))
    r["bed"]["whole_gap_rms_median_dbfs"] = round(safe_med(whole), 2)
    r["bed"]["whole_gap_rms_below_speech_db"] = round(speech_rms - safe_med(whole), 2)

    # ---- strict bed estimate: gaps >= 0.35 s, trim min(0.14, 0.35*g) each side, floor = 20th pct per gap ----
    strict_rows = []
    st_band = {k: [] for k in BANDS}; st_sub60 = []; st_6090 = []
    for g in gaps_raw:
        if g["dur"] < 0.35:
            continue
        pad = min(0.14, 0.35 * g["dur"])
        a = int((g["start"] + pad) * SR); b = int((g["end"] - pad) * SR)
        if b - a < int(0.06 * SR):
            continue
        tot, bands = micro_frames(a, b)
        if tot is None:
            continue
        q = float(np.percentile(tot, 20))
        sel = tot <= q + 1.0
        idxs = np.arange(a, b - micro_win + 1, micro_hop)[sel]
        for i2 in idxs:
            st_sub60.append(float(db(y_sub60[i2:i2 + micro_win])))
            st_6090.append(float(db(y_6090[i2:i2 + micro_win])))
        for k in BANDS:
            st_band[k].extend(bands[k][sel].tolist())
        strict_rows.append({"start": round(g["start"], 3), "end": round(g["end"], 3), "dur": round(g["dur"], 3),
                            "floor_db": round(q, 2), "med_db": round(float(np.median(tot)), 2),
                            "n_frames": int(len(tot)), "prev": g["prev"], "next": g["next"]})
    if strict_rows:
        fl_med = safe_med([x["floor_db"] for x in strict_rows])
        r["bed"]["strict"] = {
            "n_gaps_used": len(strict_rows),
            "gap_floor_median_across_gaps_dbfs": round(fl_med, 2),
            "gap_floor_p10_dbfs": round(safe_pct([x["floor_db"] for x in strict_rows], 10), 2),
            "gap_floor_p90_dbfs": round(safe_pct([x["floor_db"] for x in strict_rows], 90), 2),
            "gap_floor_spread_p90_p10_db": round(safe_pct([x["floor_db"] for x in strict_rows], 90) - safe_pct([x["floor_db"] for x in strict_rows], 10), 2),
            "floor_below_speech_db": round(speech_rms - fl_med, 2),
            "floor_band_median_dbfs": {k: round(safe_med(st_band[k]), 2) for k in BANDS},
            "floor_sub60_median_dbfs": round(safe_med(st_sub60), 2),
            "floor_band60_90_median_dbfs": round(safe_med(st_6090), 2),
            "floor_minus_speech_sub60_db": round(safe_med(st_sub60) - safe_med(sp_sub60), 2),
            "floor_minus_speech_band60_90_db": round(safe_med(st_6090) - safe_med(sp_6090), 2),
            "frac_gaps_floor_above_m45_dbfs": round(float(np.mean([x["floor_db"] > -45 for x in strict_rows])), 3),
            "frac_gaps_floor_above_m40_dbfs": round(float(np.mean([x["floor_db"] > -40 for x in strict_rows])), 3),
            "frac_gaps_floor_above_speech_minus_30_db": round(float(np.mean([x["floor_db"] > speech_rms - 30 for x in strict_rows])), 3),
            "min_gap_floor_dbfs": round(min([x["floor_db"] for x in strict_rows]), 2),
            "max_gap_floor_dbfs": round(max([x["floor_db"] for x in strict_rows]), 2),
            "gap_rows": strict_rows,
        }

    # ---------- central-gap transients & low-frequency events (gaps >= 0.30, trim 0.15 / 35%) ----------
    center_rows = []
    lf_events = []
    n_center_gaps = 0
    for g in gaps_raw:
        if g["dur"] < 0.30:
            continue
        pad = min(0.15, 0.35 * g["dur"])
        i0 = int((g["start"] + pad) / 0.010); i1 = int((g["end"] - pad) / 0.010)
        if i1 - i0 < 2:
            continue
        n_center_gaps += 1
        a = int((g["start"] + pad) * SR); b = int((g["end"] - pad) * SR)
        tot, bands = micro_frames(a, b)
        if tot is None:
            continue
        fl = float(np.percentile(tot, 20)); pk = float(np.max(tot)); imax = int(np.argmax(tot))
        pk_t = (a + imax * micro_hop + micro_win / 2) / SR
        pk_bands = {k: float(bands[k][imax]) for k in BANDS}
        low_sum = 10 * np.log10(10 ** (pk_bands["sub"] / 10) + 10 ** (pk_bands["bass"] / 10))
        hi_sum = 10 * np.log10(10 ** (pk_bands["hi"] / 10) + 10 ** (pk_bands["air"] / 10))
        mid_sum = pk_bands["mid"]
        dom = max([("lf", low_sum), ("mid", mid_sum), ("hf", hi_sum)], key=lambda z: z[1])[0]
        center_trans = (pk - fl >= 8.0) and (pk >= speech_rms - 12.0)
        # low-band 150 env in same central window
        lf_pk = float(np.max(e150[i0:i1])); lf_fl = float(np.percentile(e150[i0:i1], 20)); ilf = int(np.argmax(e150[i0:i1]))
        lf_t = t_env[i0 + ilf]
        lf_event = (lf_pk - lf_fl >= 8.0) and (lf_pk >= speech_low150)  # stricter: >= speech low-band median
        c = {
            "start": g["start"], "end": g["end"], "dur": round(g["dur"], 3),
            "peak_time": round(pk_t, 2), "peak_db": round(pk, 2), "floor_db": round(fl, 2),
            "peak_above_floor_db": round(pk - fl, 2), "peak_minus_speech_db": round(pk - speech_rms, 2),
            "peak_dominant_band": dom, "peak_bands_db": {k: round(v, 1) for k, v in pk_bands.items()},
            "center_transient": bool(center_trans),
            "lf_peak_db": round(lf_pk, 2), "lf_floor_db": round(lf_fl, 2), "lf_peak_time": round(lf_t, 2),
            "lf_minus_speech_low_db": round(lf_pk - speech_low150, 2),
            "lf_event": bool(lf_event),
            "prev": g["prev"], "next": g["next"], "prev_sent_final": g["prev_sent_final"],
            "next_core_turn": g["next_core_turn"], "next_any_turn": g["next_any_turn"],
            "lag_from_prev_end_s": round(pk_t - g["start"], 3),
            "lead_to_next_start_s": round(g["end"] - pk_t, 3),
        }
        center_rows.append(c)
        if lf_event:
            lf_events.append({
                "time": round(lf_t, 2), "dur_gap": round(g["dur"], 3),
                "gap_start": g["start"], "gap_end": g["end"],
                "peak_db": round(lf_pk, 2), "floor_db": round(lf_fl, 2),
                "above_speech_low_db": round(lf_pk - speech_low150, 2),
                "prev": g["prev"], "next": g["next"],
                "prev_sent_final": g["prev_sent_final"], "next_core_turn": g["next_core_turn"],
                "next_any_turn": g["next_any_turn"],
                "lag_from_prev_word_end_s": round(lf_t - g["start"], 3),
                "lead_to_next_word_s": round(g["end"] - lf_t, 3),
                "gap_pos_frac": round((lf_t - g["start"]) / g["dur"], 2) if g["dur"] > 0 else None,
            })
    ct = [c for c in center_rows if c["center_transient"]]
    r["events"] = {
        "n_gaps_ge_030_center_analysed": n_center_gaps,
        "n_center_transients": len(ct),
        "center_transient_rate_per_min": round(len(ct) / (T / 60), 2),
        "center_transient_speech_aligned_frac": round(float(np.mean([c["prev_sent_final"] or c["next_any_turn"] for c in ct])), 3) if ct else None,
        "n_center_transients_hf_dominant": sum(c["peak_dominant_band"] == "hf" for c in ct),
        "n_center_transients_lf_dominant": sum(c["peak_dominant_band"] == "lf" for c in ct),
        "center_transient_peak_minus_speech_median_db": round(safe_med([c["peak_minus_speech_db"] for c in ct]), 2) if ct else None,
        "n_far_center_transients": sum(1 for c in ct if c["lag_from_prev_end_s"] >= 0.22 and c["lead_to_next_start_s"] >= 0.22),
        "far_center_transient_rate_per_min": round(sum(1 for c in ct if c["lag_from_prev_end_s"] >= 0.22 and c["lead_to_next_start_s"] >= 0.22) / (T / 60), 2),
        "lf_gap_events": lf_events,
        "n_lf_gap_events": len(lf_events),
        "lf_gap_event_rate_per_min": round(len(lf_events) / (T / 60), 2),
        "lf_event_frac_prev_sent_final": round(float(np.mean([e["prev_sent_final"] for e in lf_events])), 3) if lf_events else None,
        "lf_event_frac_next_any_turn": round(float(np.mean([e["next_any_turn"] for e in lf_events])), 3) if lf_events else None,
        "lf_event_frac_sent_or_turn": round(float(np.mean([e["prev_sent_final"] or e["next_any_turn"] for e in lf_events])), 3) if lf_events else None,
        "lf_event_lag_from_prev_word_end_median_s": round(safe_med([e["lag_from_prev_word_end_s"] for e in lf_events]), 3) if lf_events else None,
        "lf_event_lead_to_next_word_median_s": round(safe_med([e["lead_to_next_word_s"] for e in lf_events]), 3) if lf_events else None,
        "center_rows": center_rows,
    }

    # ---------- low-band onset strength over full track ----------
    y22 = librosa.resample(y, orig_sr=SR, target_sr=22050)
    y150_22 = librosa.resample(y150, orig_sr=SR, target_sr=22050)
    hop = 512
    oenv_low = librosa.onset.onset_strength(y=y150_22, sr=22050, hop_length=hop, aggregate=np.mean)
    t_low = librosa.times_like(oenv_low, sr=22050, hop_length=hop)
    pk_low = librosa.util.peak_pick(oenv_low, pre_max=3, post_max=3, pre_avg=10, post_avg=10, delta=0.07, wait=5)
    # classify each low-band onset as near a sentence boundary (within 0.25 s before/after) or not
    sent_t = np.array(sent_ends + sent_starts)
    near_sent = [bool(np.min(np.abs(sent_t - t_low[p])) <= 0.25) if len(sent_t) else False for p in pk_low]
    r["low_onset"] = {
        "full_low150_onset_rate_per_min": round(len(pk_low) / (T / 60), 2),
        "n_peaks": int(len(pk_low)),
        "frac_within_025s_sentence_boundary": round(float(np.mean(near_sent)), 3) if pk_low.size else None,
        "median_onset_strength": round(float(np.median(oenv_low)), 3),
        "p95_onset_strength": round(float(np.percentile(oenv_low, 95)), 3),
    }

    # ---------- onset strength / tempo / HPSS / centroid on full mix (22.05 kHz) ----------
    oenv = librosa.onset.onset_strength(y=y22, sr=22050, hop_length=hop, aggregate=np.median)
    t_on = librosa.times_like(oenv, sr=22050, hop_length=hop)
    pk_on = librosa.util.peak_pick(oenv, pre_max=3, post_max=3, pre_avg=10, post_avg=10, delta=0.07, wait=5)
    pt = t_on[pk_on]
    in_word = np.array([any(w["start"] + 0.02 <= t <= w["end"] - 0.02 for w in wt) for t in pt], dtype=bool) if len(pt) else np.array([], bool)
    in_center = np.array([any(c["start"] - 0.001 <= t <= c["end"] + 0.001 and (c["start"] + min(0.15, 0.35 * c["dur"]) <= t <= c["end"] - min(0.15, 0.35 * c["dur"])) for c in center_rows) for t in pt], dtype=bool) if len(pt) else np.array([], bool)
    tempo, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=22050, hop_length=hop)
    tempo = float(np.asarray(tempo).ravel()[0])
    # pulse autocorrelation confidence (50-200 BPM)
    env = oenv - np.mean(oenv)
    ac = np.correlate(env, env, mode="full")[len(env) - 1:]
    ac = ac / (ac[0] + 1e-9)
    lo_lag = max(1, int(60 / 200 / (hop / 22050))); hi_lag = max(lo_lag + 1, int(60 / 50 / (hop / 22050)))
    seg = ac[lo_lag:hi_lag]
    lag = lo_lag + int(np.argmax(seg))
    pulse_bpm = 60 / (lag * hop / 22050)
    # HPSS
    yh, yp = librosa.effects.hpss(y22)
    hp_full = 10 * np.log10((np.mean(yh ** 2) + 1e-12) / (np.mean(yp ** 2) + 1e-12))
    # gap central mask at 22050 samples
    gap_mask22 = np.zeros(len(y22), bool)
    for c in center_rows:
        a = int((c["start"] + min(0.15, 0.35 * c["dur"])) * 22050); b = int((c["end"] - min(0.15, 0.35 * c["dur"])) * 22050)
        if b > a:
            gap_mask22[a:b] = True
    word_mask22 = np.zeros(len(y22), bool)
    for w in wt:
        a = int((w["start"] + 0.04) * 22050); b = int((w["end"] - 0.04) * 22050)
        if b > a:
            word_mask22[a:b] = True
    def hp_masked(mask):
        if not np.any(mask):
            return None
        return round(float(10 * np.log10((np.mean(yh[mask] ** 2) + 1e-12) / (np.mean(yp[mask] ** 2) + 1e-12))), 2)
    r["onset_music"] = {
        "onset_rate_full_per_min": round(len(pk_on) / (T / 60), 2),
        "onset_rate_word_frames_per_min": round(float(np.sum(in_word)) / (T / 60), 2),
        "onset_rate_gap_centers_per_min": round(float(np.sum(in_center)) / (T / 60), 2),
        "n_onsets": int(len(pk_on)), "n_onset_in_gap_centers": int(np.sum(in_center)),
        "tempo_bpm_librosa_full": round(tempo, 1),
        "n_beats": int(len(beats)),
        "pulse_autocorr_peak": round(float(seg.max()), 3),
        "pulse_autocorr_bpm": round(float(pulse_bpm), 1),
        "hp_ratio_full_db": round(float(hp_full), 2),
        "hp_ratio_words_db": hp_masked(word_mask22),
        "hp_ratio_gap_centers_db": hp_masked(gap_mask22),
    }

    # ---------- spectral centroid (48k STFT, 2048/512) ----------
    f, t_s, S = signal.stft(y, fs=SR, nperseg=2048, noverlap=1536, boundary=None, padded=False)
    mag = np.abs(S)
    cent = (f[:, None] * mag).sum(0) / (mag.sum(0) + 1e-12)
    frame_energy = np.sqrt(np.mean(mag ** 2, axis=0))
    # speech frames: STFT times inside word trimmed 0.04; gap-floor frames: inside gap interiors with frame rms <= floor+1.5
    sp_mask = np.zeros(len(t_s), bool)
    for w in wt:
        sp_mask |= (t_s >= w["start"] + 0.04) & (t_s <= w["end"] - 0.04)
    # gap mask for centroid: use full interior of gaps >=0.24; floor frames selected via frame_energy low quantile
    gf_cent = []
    gap_floor_frame_mask = np.zeros(len(t_s), bool)
    for g in gaps_raw:
        if g["dur"] < 0.24:
            continue
        pad = min(0.10, 0.30 * g["dur"])
        m = (t_s >= g["start"] + pad) & (t_s <= g["end"] - pad)
        if np.sum(m) < 2:
            continue
        fe = frame_energy[m]
        thr = np.percentile(fe, 30)
        gap_floor_frame_mask |= m & (frame_energy <= thr)
    r["centroid"] = {
        "full_median_hz": round(float(np.median(cent)), 0),
        "speech_median_hz": round(float(np.median(cent[sp_mask])), 0) if np.any(sp_mask) else None,
        "gap_floor_median_hz": round(float(np.median(cent[gap_floor_frame_mask])), 0) if np.any(gap_floor_frame_mask) else None,
        "gap_floor_p10_p90_hz": [round(float(np.percentile(cent[gap_floor_frame_mask], 10)), 0), round(float(np.percentile(cent[gap_floor_frame_mask], 90)), 0)] if np.any(gap_floor_frame_mask) else None,
    }

    # ---------- intro / outro ----------
    last_end = wt[-1]["end"]
    tail = T - last_end
    def rnd(v, n=2):
        return round(float(v), n) if v is not None else None
    r["intro_outro"] = {
        "lead_s": round(wt[0]["start"], 3),
        "rms_first_100ms_dbfs": rnd(rms_db_seg(y, 0, 0.10)),
        "rms_first_300ms_dbfs": rnd(rms_db_seg(y, 0, 0.30)),
        "rms_first_300ms_minus_speech_db": rnd(rms_db_seg(y, 0, 0.30) - speech_rms),
        "pre_speech_rms_dbfs": rnd(rms_db_seg(y, 0, wt[0]["start"])) if wt[0]["start"] >= 0.05 else None,
        "tail_s": round(tail, 3),
        "tail_rms_0_010s_dbfs": rnd(rms_db_seg(y, last_end, last_end + 0.10)),
        "tail_rms_010_025s_dbfs": rnd(rms_db_seg(y, last_end + 0.10, last_end + 0.25)),
        "tail_rms_025_050s_dbfs": rnd(rms_db_seg(y, last_end + 0.25, last_end + 0.50)),
        "tail_rms_050_100s_dbfs": rnd(rms_db_seg(y, last_end + 0.50, last_end + 1.00)),
        "last_150ms_rms_dbfs": rnd(rms_db_seg(y, T - 0.15, T)),
        "end_quiet_below_m45": bool(rms_db_seg(y, T - 0.15, T) < -45),
        "tail_after_025_max_50ms_dbfs": None,
        "tail_after_025_minus_speech_db": None,
        "last_2s_rms_dbfs": rnd(rms_db_seg(y, T - 2.0, T)),
        "last_1s_rms_dbfs": rnd(rms_db_seg(y, T - 1.0, T)),
        "last_500ms_rms_dbfs": rnd(rms_db_seg(y, T - 0.5, T)),
        "last_2s_profile_500ms_dbfs": [rnd(rms_db_seg(y, T - 2.0 + k * 0.5, T - 2.0 + (k + 1) * 0.5)) for k in range(4)],
        "time_to_quiet_m45_after_last_word_s": None,
    }
    # max 50 ms RMS after last_end+0.25
    if tail > 0.30:
        vals = []
        tcur = last_end + 0.25
        while tcur + 0.05 <= T + 1e-6:
            vals.append(rms_db_seg(y, tcur, tcur + 0.05))
            tcur += 0.025
        if vals:
            mx = max(vals)
            r["intro_outro"]["tail_after_025_max_50ms_dbfs"] = round(mx, 2)
            r["intro_outro"]["tail_after_025_minus_speech_db"] = round(mx - speech_rms, 2)
    # time after last word until last time a 50 ms window is >= -45 dBFS (i.e., quiet starts)
    if tail > 0.05:
        last_loud = last_end
        tcur = last_end
        while tcur + 0.05 <= T + 1e-6:
            if rms_db_seg(y, tcur, tcur + 0.05) >= -45:
                last_loud = tcur + 0.05
            tcur += 0.025
        if last_loud < T - 0.06:
            r["intro_outro"]["time_to_quiet_m45_after_last_word_s"] = round(last_loud - last_end, 3)

    # ---------- loudness / verify ----------
    try:
        loud = json.loads((ROOT / "data" / "analysis" / "s6_loudness.json").read_text(encoding="utf-8"))
        if vid in loud:
            r["loudness"] = {k: loud[vid].get(k) for k in ("integrated_lufs", "lra_lu", "sample_peak_dbfs", "clip_frac", "ch_corr")}
    except Exception:
        pass
    try:
        ver = json.loads((ROOT / "data" / "analysis" / "s6_verify.json").read_text(encoding="utf-8"))
        if vid in ver:
            r["verify_asr_wer_first12s"] = ver[vid].get("wer")
    except Exception:
        pass
    return r


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    which = sys.argv[1:] or IDS
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for vid in which:
        t0 = time.time()
        r = analyze(vid)
        out[vid] = r
        print(f"{vid} {r['era']} speech {r['speech']['rms_median_dbfs']} floor {r['bed']['gap_floor_median_dbfs']} "
              f"below {r['bed']['floor_below_speech_db']} | LF ev {r['events']['n_lf_gap_events']} ct {r['events']['n_center_transients']} "
              f"| {time.time()-t0:.1f}s", flush=True)
        OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
