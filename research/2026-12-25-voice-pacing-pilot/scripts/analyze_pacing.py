#!/usr/bin/env python3
"""Measure the 10 pacing-pilot takes (runs in system Python: librosa + faster-whisper).

Metrics mirror scripts/s8_analyze.py (16 kHz mono, trim 35 dB, pyin 65-350 Hz,
frame 2048 hop 512, RMS frame 1024 hop 256; ASR faster-whisper small.en CPU int8 beam 5).
Adds number-word normalisation for ASR content similarity, ASR word-gap pauses,
projected film total, Tier 1 / Tier 3 gate checks, optional concat preview.
"""
import difflib, json, math, re, sys, warnings
from pathlib import Path

PILOT = Path(r"C:\Users\Narwal\Desktop\Filmcraft\research\2026-12-25-voice-pacing-pilot")
OUT = PILOT / "out"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
warnings.filterwarnings("ignore")

import numpy as np
import librosa
import soundfile as sf

log = lambda *a: print(*a, flush=True)

# ---------------- number normalisation ----------------
UNITS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
         "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
         "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
         "eighteen": 18, "nineteen": 19}
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60,
        "seventy": 70, "eighty": 80, "ninety": 90}
SCALES = {"thousand": 1000, "million": 1000000, "billion": 1000000000, "trillion": 1000000000000}
NUMWORDS = set(UNITS) | set(TENS) | set(SCALES) | {"hundred", "point"}


def parse_int_words(ws):
    total, cur = 0, 0
    for w in ws:
        if w in UNITS:
            cur += UNITS[w]
        elif w in TENS:
            cur += TENS[w]
        elif w == "hundred":
            cur = max(cur, 1) * 100
        elif w in SCALES:
            total += max(cur, 1) * SCALES[w]
            cur = 0
    return total + cur


def convert_num_words_tokens(tokens):
    out, i = [], 0
    while i < len(tokens):
        if tokens[i] in NUMWORDS:
            j = i
            while j < len(tokens) and tokens[j] in NUMWORDS:
                j += 1
            seq = tokens[i:j]
            if len(seq) == 1 and seq[0] in SCALES:
                out.append(seq[0])  # e.g. ASR "29.4 billion": keep scale word as-is
            elif "point" in seq:
                k = seq.index("point")
                ipart, fpart = seq[:k], seq[k + 1:]
                iv = parse_int_words(ipart) if ipart else 0
                scales = [w for w in fpart if w in SCALES]
                fpart = [w for w in fpart if w not in SCALES]
                fdigits = "".join(str(UNITS.get(w, 0)) for w in fpart)
                out.append(f"{iv}.{fdigits}" if fdigits else str(iv))
                out.extend(scales)
            else:
                out.append(str(parse_int_words(seq)))
            i = j
        else:
            out.append(tokens[i])
            i += 1
    return out


def normalize_text(t):
    t = t.lower()
    t = re.sub(r"(\d),(\d)", r"\1\2", t)
    # currency: $29 -> 29 dollars ; $29.4 billion -> 29.4 billion dollars
    def _cur(m):
        num, scale = m.group(1), m.group(2)
        return f"{num} {scale} dollars" if scale else f"{num} dollars"
    t = re.sub(r"\$\s*(\d+(?:\.\d+)?)(?:\s+(billion|million|thousand))?", _cur, t)
    t = re.sub(r"(\d+(?:\.\d+)?)\s*([bm])\b", lambda m: f"{m.group(1)} " + ("billion" if m.group(2) == "b" else "million"), t)
    t = re.sub(r"\bdatacenters\b", "data centers", t)
    t = re.sub(r"\bdatacenter\b", "data center", t)
    toks = re.findall(r"[a-z0-9]+(?:'[a-z]+)?(?:\.[0-9]+)?", t)
    # split trailing '.' off non-decimal tokens already handled by regex; fuse dollar-cent pairs later
    toks = convert_num_words_tokens(toks)
    # merge "X dollars (and)? Y cents" -> "X.YY dollars"
    merged, i = [], 0
    while i < len(toks):
        if (i + 3 < len(toks) and re.fullmatch(r"\d+", toks[i]) and toks[i + 1] in ("dollars", "dollar")
                and re.fullmatch(r"\d+", toks[i + 2]) and toks[i + 3] == "cents"):
            merged.extend([f"{int(toks[i])}.{int(toks[i + 2]):02d}", "dollars"])
            i += 4
        elif i + 4 < len(toks) and toks[i + 1] == "and" and re.fullmatch(r"\d+", toks[i]) and toks[i + 2] in ("dollars", "dollar") and re.fullmatch(r"\d+", toks[i + 3]) and toks[i + 4] == "cents":
            merged.extend([f"{int(toks[i])}.{int(toks[i + 3]):02d}", "dollars"])
            i += 5
        else:
            merged.append(toks[i])
            i += 1
    return merged


def raw_tokens(t):
    return re.sub(r"[^a-z0-9' ]+", " ", t.lower()).split()


def token_count(text):
    return len(re.findall(r"[A-Za-z0-9']+", text))


# ---------------- audio / prosody ----------------
def measure(y, sr=16000):
    y = np.asarray(y, dtype=np.float32)
    dur = len(y) / sr
    if np.max(np.abs(y)) <= 0:
        return {"dur_s": round(dur, 3), "f0_median_hz": None}
    yt, idx = librosa.effects.trim(y, top_db=35)
    t0 = idx[0] / sr
    f0, vflag, vprob = librosa.pyin(yt, fmin=65, fmax=350, sr=sr, frame_length=2048, hop_length=512)
    v = ~np.isnan(f0)
    voiced = f0[v]
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0]
    rms_db = 20 * np.log10(np.maximum(rms, 1e-6))
    speech = rms_db[rms_db > (np.percentile(rms_db, 90) - 30)]
    speech_med = float(np.median(speech)) if len(speech) else -40.0
    low = rms_db < (speech_med - 25.0)
    active = np.where(~low)[0]
    p25 = []
    hop_s = 256.0 / sr
    if len(active) > 2:
        a, b = int(active[0]), int(active[-1])
        i = a
        while i <= b:
            if low[i]:
                j = i
                while j <= b and low[j]:
                    j += 1
                d = (j - i) * hop_s
                if d >= 0.18:
                    p25.append(round(d, 2))
                i = j
            else:
                i += 1
    med = float(np.median(voiced)) if len(voiced) else None
    p10 = float(np.percentile(voiced, 10)) if len(voiced) else None
    p90 = float(np.percentile(voiced, 90)) if len(voiced) else None
    return {
        "dur_s": round(dur, 3), "trimmed_s": round(len(yt) / sr, 3), "trim_t0_s": round(t0, 3),
        "f0_median_hz": round(med, 1) if med else None,
        "f0_p10_hz": round(p10, 1) if p10 else None, "f0_p90_hz": round(p90, 1) if p90 else None,
        "f0_range_st": round(float(12 * math.log2(p90 / p10)), 2) if p10 else None,
        "f0_std_st": round(float(np.std(12 * np.log2(voiced / med))), 2) if med else None,
        "voiced_pct": round(100.0 * float(v.mean()), 1) if len(v) else 0.0,
        "mean_vprob": round(float(np.nanmean(vprob)), 3) if vprob is not None and len(vprob) else 0.0,
        "rms_dynamic_db": round(float(np.percentile(speech, 90) - np.percentile(speech, 10)), 1) if len(speech) else None,
        "rms_dbfs": round(float(20 * np.log10(max(np.sqrt(np.mean(y * y)), 1e-9))), 1),
        "unified_pauses_s": p25, "unified_pause_count": len(p25),
        "unified_pause_max_s": max(p25) if p25 else 0.0,
        "energy_pause_total_s": round(sum(p25), 2),
    }


def st(a, b):
    return 12.0 * math.log2(a / b)


def main():
    gen = json.loads((OUT / "gen_log.json").read_text(encoding="utf-8"))
    gens = gen.get("gens", {})
    if not gens:
        log("no generations found", gen.get("errors"))
        return 1
    log("loading faster-whisper small.en ...")
    from faster_whisper import WhisperModel
    asr_model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)

    def asr_with_words(path):
        segs, info = asr_model.transcribe(str(path), beam_size=5, word_timestamps=True, vad_filter=False)
        text_parts, words = [], []
        for s in segs:
            text_parts.append(s.text.strip())
            for w in (s.words or []):
                words.append({"word": w.word.strip(), "start": float(w.start), "end": float(w.end)})
        return " ".join(text_parts).strip(), words

    rows = {}
    rows_retry = {}
    jobs = []
    for i in range(1, 11):
        name = f"L{i}"
        if name in gens and (OUT / f"{name}.wav").exists():
            jobs.append({"name": name, "path": OUT / f"{name}.wav", "meta": gens[name], "kind": "base"})
        else:
            log("missing", name)
    retry_log_path = OUT / "retry" / "gen_retry_log.json"
    retry_log = None
    retry_files = sorted((OUT / "retry").glob("L*_s*.wav")) if (OUT / "retry").exists() else []
    if retry_log_path.exists() and retry_files:
        retry_log = json.loads(retry_log_path.read_text(encoding="utf-8"))
        for name, meta in retry_log.get("gens", {}).items():
            rp = Path(meta["path"])
            if rp.exists():
                meta2 = dict(gens[name])
                meta2.update({"seed": meta["seed"], "gen_seconds": meta.get("gen_seconds"), "sha256_16": meta.get("sha256_16")})
                jobs.append({"name": name, "path": rp, "meta": meta2, "kind": "retry"})
    for job in jobs:
        name, p, meta, kind = job["name"], job["path"], job["meta"], job["kind"]
        text = meta["text"]
        y16, sr = librosa.load(str(p), sr=16000, mono=True)
        m = measure(y16)
        nw = token_count(text)
        m["words"] = nw
        m["text"] = text
        m["seed"] = meta["seed"]
        m["wps"] = round(nw / max(m["trimmed_s"], 1e-3), 3)
        sp_excl = max(m["trimmed_s"] - m["energy_pause_total_s"], 1e-3)
        m["wps_excl_energy_pauses"] = round(nw / sp_excl, 3)
        m["gen_seconds"] = meta.get("gen_seconds")
        m["sha256_16"] = meta.get("sha256_16")
        # ASR
        hyp, words = asr_with_words(p)
        raw_sim = difflib.SequenceMatcher(None, raw_tokens(text), raw_tokens(hyp)).ratio()
        nt_ref, nt_hyp = normalize_text(text), normalize_text(hyp)
        norm_sim = difflib.SequenceMatcher(None, nt_ref, nt_hyp).ratio()
        m["asr"] = hyp
        m["asr_word_similarity_raw"] = round(raw_sim, 3)
        m["asr_content_similarity_norm"] = round(norm_sim, 3)
        m["asr_exact_norm"] = bool(nt_ref == nt_hyp)
        m["asr_ref_norm_tokens"] = nt_ref
        m["asr_hyp_norm_tokens"] = nt_hyp
        # ASR word-gap pauses >= 0.25 s
        gaps = []
        for a, b in zip(words, words[1:]):
            g = b["start"] - a["end"]
            if g >= 0.25:
                prev = a["word"]
                if re.search(r"[.!?][\"')\]]?$", prev):
                    cls = "sentence-boundary"
                elif prev.endswith(","):
                    cls = "comma-boundary"
                else:
                    cls = "unpunctuated-mid-clause"
                gaps.append({"gap_s": round(g, 2), "after": prev, "before": b["word"], "t0": round(a["end"], 2), "class": cls})
        m["asr_pauses"] = gaps
        m["asr_pause_count"] = len(gaps)
        m["asr_pause_max_s"] = max([g["gap_s"] for g in gaps], default=0.0)
        m["asr_pause_rate_per_s"] = round(len(gaps) / max(m["trimmed_s"], 1e-3), 3)
        # last-word ending contour (s8 diagnostic)
        nfr = len(y16)
        f0_full, _, _ = librosa.pyin(y16, fmin=65, fmax=350, sr=sr, frame_length=2048, hop_length=512)
        times = np.arange(len(f0_full)) * 512.0 / sr
        if len(words) >= 2:
            last = words[-1]
            lm = (times >= last["start"]) & (times < last["end"]) & ~np.isnan(f0_full)
            bm = np.zeros_like(times, dtype=bool)
            for w in words[:-1]:
                bm |= (times >= w["start"]) & (times < w["end"])
            bm &= ~np.isnan(f0_full)
            if lm.sum() >= 1 and bm.sum() >= 3:
                m["last_word_delta_st"] = round(st(float(np.median(f0_full[lm])), float(np.median(f0_full[bm]))), 2)
                m["last_word"] = last["word"]
        if kind == "retry":
            rows_retry[name] = m
        else:
            rows[name] = m
        tag = name if kind == "base" else f"{name}*S{meta['seed']}"
        log(f"{tag:8s} dur {m['dur_s']:5.2f} trim {m['trimmed_s']:5.2f}s words {nw:2d} wps {m['wps']:4.2f} "
            f"f0 {str(m['f0_median_hz']):>6} Hz range {str(m['f0_range_st']):>5} std {str(m['f0_std_st']):>4} "
            f"voiced {m['voiced_pct']:5.1f}% dyn {str(m['rms_dynamic_db']):>5} "
            f"ASR raw {m['asr_word_similarity_raw']:.3f} norm {m['asr_content_similarity_norm']:.3f} | {hyp[:80]}")

    # ---------------- aggregate / projected film ----------------
    names = [f"L{i}" for i in range(1, 11) if f"L{i}" in rows]
    sum_trim = sum(rows[n]["trimmed_s"] for n in names)
    sum_dur = sum(rows[n]["dur_s"] for n in names)
    total_words = sum(rows[n]["words"] for n in names)
    proj_total = sum_trim + 0.8 + 0.6
    proj_wps = total_words / max(sum_trim, 1e-9)
    meds = [rows[n]["f0_median_hz"] for n in names if rows[n].get("f0_median_hz")]
    med_f0 = float(np.median(meds)) if meds else None
    spread = st(max(meds), min(meds)) if meds else None
    film = {
        "n_lines": len(names), "total_words": total_words,
        "sum_trimmed_s": round(sum_trim, 2), "sum_raw_dur_s": round(sum_dur, 2),
        "projected_total_s": round(proj_total, 2),
        "projected_articulation_wps": round(proj_wps, 3),
        "projected_delivered_wps": round(total_words / (sum_trim + 0.8), 3),
        "film_median_f0_hz": round(med_f0, 1) if med_f0 else None,
        "film_line_median_f0_spread_st": round(spread, 2) if spread else None,
        "film_median_range_st": round(float(np.median([rows[n]["f0_range_st"] for n in names])), 2),
        "film_median_std_st": round(float(np.median([rows[n]["f0_std_st"] for n in names])), 2),
        "film_median_wps": round(float(np.median([rows[n]["wps"] for n in names])), 3),
        "film_median_dyn_db": round(float(np.median([rows[n]["rms_dynamic_db"] for n in names])), 1),
        "pct_lines_f0_in_121p6_200p2": round(100.0 * sum(121.6 <= rows[n]["f0_median_hz"] <= 200.2 for n in names) / len(names), 1),
        "pct_lines_range_in_7p83_16p11": round(100.0 * sum(7.83 <= rows[n]["f0_range_st"] <= 16.11 for n in names) / len(names), 1),
        "pct_lines_std_in_3p8_6p28": round(100.0 * sum(3.80 <= rows[n]["f0_std_st"] <= 6.28 for n in names) / len(names), 1),
        "pct_lines_dyn_in_12p6_16p5": round(100.0 * sum(12.6 <= rows[n]["rms_dynamic_db"] <= 16.5 for n in names) / len(names), 1),
        "n_asr_pauses_ge_0p25": int(sum(rows[n]["asr_pause_count"] for n in names)),
        "asr_pause_rate_per_s": round(sum(rows[n]["asr_pause_count"] for n in names) / max(sum_trim, 1e-9), 3),
        "asr_pause_max_s": max([rows[n]["asr_pause_max_s"] for n in names], default=0.0),
        "unpunctuated_mid_clause_pauses": int(sum(1 for n in names for g in rows[n]["asr_pauses"] if g["class"] == "unpunctuated-mid-clause")),
        "max_energy_pause_s": max([rows[n]["unified_pause_max_s"] for n in names], default=0.0),
        "n_lines_voiced_lt_15": int(sum(rows[n]["voiced_pct"] < 15 for n in names)),
        "n_lines_voiced_lt_30": int(sum(rows[n]["voiced_pct"] < 30 for n in names)),
        "n_lines_null_f0": int(sum(rows[n].get("f0_median_hz") is None for n in names)),
    }

    # ---------------- gate table ----------------
    def chk(cond, pass_s, fail_s):
        return pass_s if cond else fail_s

    gates = []
    gates.append({"gate": "Tier 1: no null f0 / voiced >=15% every line", "status": chk(film["n_lines_null_f0"] == 0 and film["n_lines_voiced_lt_15"] == 0, "PASS", "FAIL"),
                  "detail": f"null {film['n_lines_null_f0']}, voiced<15% {film['n_lines_voiced_lt_15']}, voiced<30% (warn) {film['n_lines_voiced_lt_30']}/{len(names)}"})
    bad_f0 = [n for n in names if not (rows[n].get("f0_median_hz") and 110 <= rows[n]["f0_median_hz"] <= 205)]
    gates.append({"gate": "Tier 1: per-line f0 median 110-205 Hz", "status": chk(not bad_f0, "PASS", "FAIL"),
                  "detail": "out of band: " + (", ".join(f"{n} {rows[n]['f0_median_hz']} Hz" for n in bad_f0) if bad_f0 else "none")})
    bad_wps1 = [n for n in names if not (2.4 <= rows[n]["wps"] <= 3.8)]
    gates.append({"gate": "Tier 1: per-line pace 2.4-3.8 wps", "status": chk(not bad_wps1, "PASS", "FAIL"),
                  "detail": "out of band: " + (", ".join(f"{n} {rows[n]['wps']}" for n in bad_wps1) if bad_wps1 else "none")})
    bad_pause = [n for n in names if rows[n]["unified_pause_max_s"] > 0.90]
    gates.append({"gate": "Tier 1: max internal pause <=0.90 s (energy)", "status": chk(not bad_pause, "PASS", "FAIL"),
                  "detail": f"film max energy pause {film['max_energy_pause_s']} s; ASR word-gap max {film['asr_pause_max_s']} s" +
                            ("; >0.90: " + ", ".join(bad_pause) if bad_pause else "")})
    bad_asr = [n for n in names if rows[n]["asr_content_similarity_norm"] < 0.95]
    gates.append({"gate": "Tier 1: ASR content >=95% per line (number-normalised)", "status": chk(not bad_asr, "PASS", "FAIL"),
                  "detail": "below 0.95: " + (", ".join(f"{n} {rows[n]['asr_content_similarity_norm']}" for n in bad_asr) if bad_asr else f"min {min(rows[n]['asr_content_similarity_norm'] for n in names):.3f}")})
    na = sum(1 for n in names for g in rows[n]["asr_pauses"] if g["class"] == "unpunctuated-mid-clause")
    gates.append({"gate": "Spurious unpunctuated mid-clause word-gaps >=0.25 s", "status": "PASS" if na == 0 else ("WARN" if na == 1 else "FAIL"),
                  "detail": f"{na} unpunctuated mid-clause gap(s)"})
    pace_ok = 3.08 <= film["projected_articulation_wps"] <= 3.10
    gates.append({"gate": "Articulation pace 3.08-3.10 wps (projected, 134 words / sum trimmed)", "status": chk(pace_ok, "PASS", ("AT RISK" if film["projected_articulation_wps"] >= 3.02 else "FAIL")),
                  "detail": f"{film['projected_articulation_wps']:.3f} wps (needs {134/3.10:.2f}-{134/3.08:.2f} s speech for 134 words; measured {sum_trim:.2f} s)"})
    tot_ok = 44.4 <= film["projected_total_s"] <= 45.0
    gates.append({"gate": "Projected total 44.4-45.0 s (sum trimmed + 0.8 pauses + 0.6 tail)", "status": chk(tot_ok, "PASS", ("AT RISK" if 43.8 <= film["projected_total_s"] <= 45.8 else "FAIL")),
                  "detail": f"{film['projected_total_s']:.2f} s = {sum_trim:.2f} + 1.40"})
    gates.append({"gate": "Film median f0 125.9-175.4 Hz and >=70% lines in 121.6-200.2", "status": chk(film["film_median_f0_hz"] and 125.9 <= film["film_median_f0_hz"] <= 175.4 and film["pct_lines_f0_in_121p6_200p2"] >= 70, "PASS", "FAIL"),
                  "detail": f"median {film['film_median_f0_hz']} Hz; {film['pct_lines_f0_in_121p6_200p2']}% lines in matched band"})
    gates.append({"gate": "Film line-median f0 spread <=5 st hard / <=3 st target", "status": "PASS" if spread <= 3.0 else ("PASS (hard; target missed)" if spread <= 5.0 else "FAIL"),
                  "detail": f"{spread:.2f} st (min {min(meds):.1f} - max {max(meds):.1f} Hz)" if meds else "n/a"})
    gates.append({"gate": "Film median range 10.0-17.0 st; >=60% lines in 7.83-16.11", "status": chk(10.0 <= film["film_median_range_st"] <= 17.0 and film["pct_lines_range_in_7p83_16p11"] >= 60, "PASS", "FAIL"),
                  "detail": f"median {film['film_median_range_st']} st; {film['pct_lines_range_in_7p83_16p11']}% in band"})
    gates.append({"gate": "Film median std 3.8-6.3 st; >=60% lines in 3.80-6.28", "status": chk(3.8 <= film["film_median_std_st"] <= 6.3 and film["pct_lines_std_in_3p8_6p28"] >= 60, "PASS", "FAIL"),
                  "detail": f"median {film['film_median_std_st']} st; {film['pct_lines_std_in_3p8_6p28']}% in band"})
    gates.append({"gate": "Film median wps 2.67-3.10 (target; raw line median 3.08-3.10 budget)", "status": chk(2.67 <= film["film_median_wps"] <= 3.10, "PASS", "FAIL"),
                  "detail": f"line median {film['film_median_wps']} wps"})
    gates.append({"gate": "Film median RMS dynamics 12.6-16.5 dB; >=60% lines in band", "status": chk(12.6 <= film["film_median_dyn_db"] <= 16.5 and film["pct_lines_dyn_in_12p6_16p5"] >= 60, "PASS", "FAIL"),
                  "detail": f"median {film['film_median_dyn_db']} dB; {film['pct_lines_dyn_in_12p6_16p5']}% in band"})
    gates.append({"gate": "Pause rate (ASR word-gap >=0.25 s) 0.19-0.31/s soft, hard 0.10-0.45", "status": "PASS" if 0.19 <= film["asr_pause_rate_per_s"] <= 0.31 else ("PASS (hard only)" if 0.10 <= film["asr_pause_rate_per_s"] <= 0.45 else "FAIL"),
                  "detail": f"{film['asr_pause_rate_per_s']}/s ({film['n_asr_pauses_ge_0p25']} gaps / {sum_trim:.2f} s); max {film['asr_pause_max_s']} s"})

    # ---------------- concat preview (trimmed 48k takes, 0.4 s before L3 and L10, 0.6 s tail) ----------------
    preview_ok = all((OUT / f"L{i}.wav").exists() for i in range(1, 11))
    preview_dur = None
    if preview_ok:
        chunks = []
        sr48 = None
        for i in range(1, 11):
            y, sr = sf.read(str(OUT / f"L{i}.wav"))
            if y.ndim > 1:
                y = y.mean(axis=1)
            sr48 = sr
            yt, _ = librosa.effects.trim(y.astype(np.float32), top_db=35)
            if i in (3, 10):
                chunks.append(np.zeros(int(0.4 * sr), dtype=np.float32))
            chunks.append(yt)
        chunks.append(np.zeros(int(0.6 * sr), dtype=np.float32))
        cat = np.concatenate(chunks)
        sf.write(OUT / "draft_preview_concat.wav", cat, sr48)
        preview_dur = round(len(cat) / sr48, 2)

    # ---------------- exploratory: substitute all 5 retry draws (seed 1203) for L2/L4/L5/L7/L9 ----------------
    sub_film = None
    if rows_retry and all(n in rows for n in names):
        sub_rows = dict(rows)
        sub_rows.update(rows_retry)
        sub_trim = sum(sub_rows[n]["trimmed_s"] for n in names)
        sub_meds = [sub_rows[n]["f0_median_hz"] for n in names if sub_rows[n].get("f0_median_hz")]
        sub_film = {
            "note": "EXPLORATORY, not protocol-compliant: mixes seed 1103 (L1,L3,L6,L8,L10) and seed 1203 (L2,L4,L5,L7,L9); all 5 retries substituted, not cherry-picked per line",
            "sum_trimmed_s": round(sub_trim, 2),
            "projected_total_s": round(sub_trim + 1.4, 2),
            "projected_articulation_wps": round(134 / sub_trim, 3),
            "film_median_f0_hz": round(float(np.median(sub_meds)), 1) if sub_meds else None,
            "film_line_median_f0_spread_st": round(st(max(sub_meds), min(sub_meds)), 2) if sub_meds else None,
            "film_median_range_st": round(float(np.median([sub_rows[n]["f0_range_st"] for n in names])), 2),
            "film_median_std_st": round(float(np.median([sub_rows[n]["f0_std_st"] for n in names])), 2),
            "film_median_wps": round(float(np.median([sub_rows[n]["wps"] for n in names])), 3),
            "film_median_dyn_db": round(float(np.median([sub_rows[n]["rms_dynamic_db"] for n in names])), 1),
            "n_lines_voiced_lt_15": int(sum(sub_rows[n]["voiced_pct"] < 15 for n in names)),
            "n_lines_voiced_lt_30": int(sum(sub_rows[n]["voiced_pct"] < 30 for n in names)),
            "bad_f0_tier1": [n for n in names if not (110 <= sub_rows[n]["f0_median_hz"] <= 205)],
            "bad_wps_tier1": [n for n in names if not (2.4 <= sub_rows[n]["wps"] <= 3.8)],
            "min_asr_norm": min(sub_rows[n]["asr_content_similarity_norm"] for n in names),
            "pct_lines_range_in_7p83_16p11": round(100.0 * sum(7.83 <= sub_rows[n]["f0_range_st"] <= 16.11 for n in names) / len(names), 1),
            "pct_lines_std_in_3p8_6p28": round(100.0 * sum(3.80 <= sub_rows[n]["f0_std_st"] <= 6.28 for n in names) / len(names), 1),
        }

    result = {"condition": gen.get("condition"), "rows": rows, "film": film, "gates": gates,
              "preview_concat_duration_s": preview_dur, "gen_errors": gen.get("errors"),
              "gen_elapsed_s": gen.get("elapsed_s"), "load_seconds": gen.get("load_seconds"),
              "vram_peak_mb": gen.get("vram_peak_mb"),
              "retry": {"rows": rows_retry, "condition": (retry_log or {}).get("condition"),
                        "errors": (retry_log or {}).get("errors"), "substituted_film": sub_film,
                        "elapsed_s": (retry_log or {}).get("elapsed_s")}}
    (OUT / "metrics.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    log("\nFILM:", json.dumps(film, indent=1))
    log("\nGATES:")
    for g in gates:
        log(f"  [{g['status']}] {g['gate']} :: {g['detail']}")
    if sub_film:
        log("\nEXPLORATORY SUBSTITUTED FILM (seed 1203 retries):", json.dumps(sub_film, indent=1))
    log("preview concat duration:", preview_dur)
    return 0


if __name__ == "__main__":
    sys.exit(main())
