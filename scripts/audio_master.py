#!/usr/bin/env python3
"""Bounded audio-master gate for Filmcraft deliveries.

The house delivery target for new-standard films is -14 LUFS integrated (+/-1 LU) with
true peak <= -1 dBTP.  Lossy AAC encoding moves true peak after the lossless
master is rendered: a WAV that passes can land above -1 dBTP, and lowering the
WAV ceiling from one encode to the next is not monotonic.  Trimming the lossy
file in place was also tried and failed (-14.74 LUFS / -0.11 dBTP on the 2026-12
benchmark fixture).

This script therefore works the way the benchmark fix did:

  1. take the mix out as lossless 24-bit 48 kHz WAV;
  2. two-pass loudnorm on the WAV, repeated (bounded rounds) until it settles
     at -14 LUFS +/-0.3 LU with peaks under the current WAV ceiling;
  3. encode one AAC candidate (video stream copied, never re-encoded) into a
     temp file and measure the AAC itself with scripts/audio_qa.py;
  4. accept the candidate and atomically replace the delivery only when the
     encoded file passes both gates (|LUFS + 14| <= 1, true peak <= -1 dBTP);
     otherwise discard it, lower the WAV ceiling by at least 0.5 dB (enough to
     cover the measured overshoot plus a safety margin) and try again, up to a
     fixed number of encodes (default 8, hard ceiling 12).

Never trim the lossy AAC in place, never replace the delivery with a failing
candidate.  If no candidate passes, the delivery keeps its original audio
(when one is supplied) and the function reports applied=False, exit code 1.
No audio is played: this is a measurement gate only; human listening remains
the final gate.

Standalone usage:
  python audio_master.py --video out/film.mp4 --audio mix.wav --out out/film-2k.mp4
  python audio_master.py --video out/film.mp4 --out out/film-2k.mp4   # master existing audio
  python audio_master.py --video out/film.mp4 --audio mix.wav --in-place --json master.json

Library usage from finish.py:
  from audio_master import master_and_mux
  res = master_and_mux(out_path, args.audio, ffmpeg=ff,
                       audio_offset=args.audio_offset,
                       max_encodes=args.audio_master_attempts)
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from audio_qa import find_ffmpeg, measure_loudness  # noqa: E402

TARGET_LUFS = -14.0
LOUDNESS_GATE_LU = 1.0
TRUE_PEAK_CEILING_DBTP = -1.0
# The lossless master aims a little under the ceiling so AAC overshoot has room.
WORK_PEAK_DBTP = -1.5
SETTLE_TOL_LU = 0.3
SETTLE_PEAK_SLACK_DB = 0.1
SETTLE_ROUNDS = 6
DEFAULT_MAX_ENCODES = 8
HARD_MAX_ENCODES = 12
PEAK_STEP_DB = 0.5
PEAK_MARGIN_DB = 0.4
MIN_PEAK_DBTP = -12.0
AAC_BITRATE = "320k"


def _run(ffmpeg, args, timeout=900):
    return subprocess.run([ffmpeg] + args, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, timeout=timeout, check=False)


def _text(proc):
    return (proc.stdout + proc.stderr).decode("utf-8", "replace")


def next_peak_target(current_peak, encoded_peak):
    """Next WAV true-peak ceiling after an AAC candidate lands too hot.

    Returns None while the encode passes, or when the ceiling is already at
    MIN_PEAK_DBTP and cannot go lower.  Pure helper, easy to test.
    """
    if encoded_peak <= TRUE_PEAK_CEILING_DBTP:
        return None
    if current_peak <= MIN_PEAK_DBTP + 1e-6:
        return None
    drop = max(PEAK_STEP_DB, encoded_peak - TRUE_PEAK_CEILING_DBTP + PEAK_MARGIN_DB)
    nxt = max(MIN_PEAK_DBTP, current_peak - drop)
    if nxt >= current_peak - 1e-6:
        return None
    return round(nxt, 3)


def passes_master_gate(meas, target_lufs=TARGET_LUFS,
                       loudness_gate=LOUDNESS_GATE_LU,
                       peak_ceiling=TRUE_PEAK_CEILING_DBTP):
    """Both master gates: loudness within +/-1 LU and true peak at/below -1."""
    if not meas:
        return False
    i = meas.get("integrated_lufs")
    tp = meas.get("true_peak_dbtp")
    if i is None or tp is None:
        return False
    return abs(float(i) - target_lufs) <= loudness_gate + 1e-9 and float(tp) <= peak_ceiling + 1e-9


def _settled(meas, peak_ceiling):
    i = meas.get("integrated_lufs")
    tp = meas.get("true_peak_dbtp")
    if i is None or tp is None:
        return False
    return (abs(float(i) - TARGET_LUFS) <= SETTLE_TOL_LU and
            float(tp) <= peak_ceiling + SETTLE_PEAK_SLACK_DB)


def extract_wav(ffmpeg, source, dst):
    p = _run(ffmpeg, ["-y", "-v", "error", "-i", source, "-vn", "-ar", "48000",
                      "-c:a", "pcm_s24le", dst])
    if p.returncode != 0 or not os.path.isfile(dst):
        raise RuntimeError("could not extract 48 kHz WAV from %s: %s"
                           % (source, _text(p)[-400:]))
    return dst


def _loudnorm_af(peak, measured=None):
    base = "loudnorm=I=%.2f:TP=%.2f:LRA=11" % (TARGET_LUFS, peak)
    if measured is None:
        return base + ":print_format=json"
    return (base + ":measured_I=%s:measured_TP=%s:measured_LRA=%s:"
            "measured_thresh=%s:offset=%s:linear=true"
            % (measured["input_i"], measured["input_tp"], measured["input_lra"],
               measured["input_thresh"], measured["target_offset"]))


def loudnorm_wav(ffmpeg, src, dst, peak):
    """Two-pass loudnorm from one WAV to another (linear when the mix allows)."""
    pass1 = _run(ffmpeg, ["-hide_banner", "-nostats", "-nostdin", "-i", src,
                          "-af", _loudnorm_af(peak), "-f", "null", "-"])
    txt = _text(pass1)
    matches = re.findall(r'\{[^{}]*"input_i"[^{}]*\}', txt, flags=re.S)
    if not matches:
        return False
    try:
        measured = json.loads(matches[-1].replace(":inf", ':"inf"').replace(":-inf", ':"-inf"'))
    except Exception:
        return False
    pass2 = _run(ffmpeg, ["-hide_banner", "-loglevel", "error", "-y", "-i", src,
                          "-af", _loudnorm_af(peak, measured),
                          "-ar", "48000", "-c:a", "pcm_s24le", dst])
    return pass2.returncode == 0 and os.path.isfile(dst)


def master_wav(ffmpeg, wav_path, peak, log=print):
    """Settle the lossless WAV at -14 LUFS under `peak`; bounded rounds.

    Returns (wav_path, last_measurement, ok).  Never raises on loudnorm failure:
    caller treats ok=False as a failed attempt and keeps the original delivery.
    """
    meas = measure_loudness(ffmpeg, wav_path)
    for rnd in range(SETTLE_ROUNDS):
        if _settled(meas, peak):
            break
        tmp = wav_path + ".ln.wav"
        try:
            if not loudnorm_wav(ffmpeg, wav_path, tmp, peak):
                return wav_path, meas, False
            os.replace(tmp, wav_path)
        finally:
            if os.path.exists(tmp):
                try:
                    os.remove(tmp)
                except OSError:
                    pass
        meas = measure_loudness(ffmpeg, wav_path)
        log("[audio-master] wav round %d: %.2f LUFS, %.2f dBTP (ceiling %.2f)"
            % (rnd + 1, meas["integrated_lufs"], meas["true_peak_dbtp"], peak))
    return wav_path, meas, True


def mux_candidate(ffmpeg, video_path, audio_source, dst, audio_offset=0.0,
                  bitrate=AAC_BITRATE):
    """Mux video (stream copy) + AAC audio from `audio_source` into `dst`."""
    args = ["-y", "-v", "error", "-i", video_path, "-i", audio_source,
            "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
            "-c:a", "aac", "-b:a", bitrate, "-ar", "48000", "-ac", "2"]
    if audio_offset:
        args += ["-af", "adelay=%d:all=1" % int(round(audio_offset * 1000))]
    args += ["-movflags", "+faststart", dst]
    p = _run(ffmpeg, args)
    if p.returncode != 0 or not os.path.isfile(dst):
        raise RuntimeError("could not encode candidate %s: %s" % (dst, _text(p)[-400:]))
    return dst


def _measure_file(ffmpeg, path):
    try:
        return measure_loudness(ffmpeg, path)
    except Exception:
        return None


def master_and_mux(video_path, audio_source=None, out_path=None, ffmpeg=None,
                   audio_offset=0.0, max_encodes=DEFAULT_MAX_ENCODES,
                   target_lufs=TARGET_LUFS, bitrate=AAC_BITRATE, log=print):
    """Master the audio and replace the delivery only with a passing candidate.

    video_path : video file to carry (its picture stream is copied, never re-encoded)
    audio_source : optional separate audio mix; if None, the video's own audio is used
    out_path : optional destination; if different from video_path, the input is
               copied there first so the source file is never modified
    Returns a dict: applied, reason, before, after, attempts, peak_targets,
    fallback_muxed, output.
    """
    ffmpeg = find_ffmpeg(ffmpeg)
    video_path = os.path.abspath(video_path)
    out_path = os.path.abspath(out_path or video_path)
    if not os.path.isfile(video_path):
        return {"applied": False, "reason": "video missing", "output": out_path}
    max_encodes = int(max(1, min(HARD_MAX_ENCODES, max_encodes or DEFAULT_MAX_ENCODES)))
    audio_source_abs = os.path.abspath(audio_source) if audio_source else None
    if audio_source_abs and not os.path.isfile(audio_source_abs):
        return {"applied": False, "reason": "audio source missing", "output": out_path}

    work_dir = os.path.dirname(out_path) or os.getcwd()
    os.makedirs(work_dir, exist_ok=True)
    if out_path != video_path:
        if os.path.exists(out_path):
            os.remove(out_path)
        shutil.copy2(video_path, out_path)

    result = {"applied": False, "reason": "", "before": None, "after": None,
              "attempts": 0, "peak_targets": [], "fallback_muxed": False,
              "output": out_path, "target_lufs": target_lufs,
              "loudness_gate_lu": LOUDNESS_GATE_LU,
              "true_peak_ceiling_dbtp": TRUE_PEAK_CEILING_DBTP}
    with tempfile.TemporaryDirectory(prefix="filmcraft_master_", dir=work_dir) as td:
        wav = os.path.join(td, "mix.wav")
        source_for_audio = audio_source_abs or out_path
        try:
            extract_wav(ffmpeg, source_for_audio, wav)
        except Exception as e:
            result["reason"] = str(e)
            return result
        before_m = _measure_file(ffmpeg, source_for_audio)
        if before_m:
            result["before"] = {"lufs": round(float(before_m["integrated_lufs"]), 3),
                                "true_peak_dbtp": round(float(before_m["true_peak_dbtp"]), 3)}
        peak = WORK_PEAK_DBTP
        last_after = None
        accepted = False
        for attempt in range(1, max_encodes + 1):
            result["attempts"] = attempt
            result["peak_targets"].append(round(peak, 3))
            # Work on a fresh lossless copy each attempt so a rejected attempt
            # never accumulates loudnorm generations.
            attempt_wav = os.path.join(td, "attempt_%02d.wav" % attempt)
            shutil.copyfile(wav, attempt_wav)
            attempt_wav, wav_m, ok = master_wav(ffmpeg, attempt_wav, peak, log=log)
            if not ok or not _settled(wav_m, peak):
                result["reason"] = "loudnorm pass did not settle (%.2f LUFS / %.2f dBTP)" % (
                    wav_m["integrated_lufs"] if wav_m else float("nan"),
                    wav_m["true_peak_dbtp"] if wav_m else float("nan"))
                break
            cand = os.path.join(td, "candidate_%02d.mp4" % attempt)
            try:
                mux_candidate(ffmpeg, out_path, attempt_wav, cand,
                              audio_offset=audio_offset, bitrate=bitrate)
            except Exception as e:
                result["reason"] = str(e)
                break
            after_m = _measure_file(ffmpeg, cand)
            last_after = after_m
            if after_m is None:
                result["reason"] = "encoded candidate could not be measured"
                break
            log("[audio-master] attempt %d/%d: AAC %.2f LUFS / %.2f dBTP "
                "(wav ceiling %.2f dBTP)"
                % (attempt, max_encodes, after_m["integrated_lufs"],
                   after_m["true_peak_dbtp"], peak))
            if passes_master_gate(after_m, target_lufs=target_lufs):
                os.replace(cand, out_path)
                accepted = True
                break
            try:
                os.remove(cand)
            except OSError:
                pass
            tp = float(after_m["true_peak_dbtp"])
            if tp <= TRUE_PEAK_CEILING_DBTP:
                result["reason"] = ("peak passed but loudness missed the gate "
                                    "(%.2f LUFS)" % after_m["integrated_lufs"])
                break
            nxt = next_peak_target(peak, tp)
            if nxt is None:
                result["reason"] = ("true peak stayed above the ceiling at the "
                                    "lowest WAV ceiling tried")
                break
            peak = nxt

        if accepted:
            after_final = _measure_file(ffmpeg, out_path) or last_after
            result["applied"] = True
            result["reason"] = "candidate passed loudness and true-peak gates"
            result["after"] = {"lufs": round(float(after_final["integrated_lufs"]), 3),
                               "true_peak_dbtp": round(float(after_final["true_peak_dbtp"]), 3)}
            return result

        # Gate failed: keep a complete, playable deliverable with the original
        # audio (when a separate source was supplied); never ship video-only.
        if audio_source_abs:
            try:
                fallback = os.path.join(td, "fallback.mp4")
                mux_candidate(ffmpeg, out_path, audio_source_abs, fallback,
                              audio_offset=audio_offset, bitrate=bitrate)
                os.replace(fallback, out_path)
                result["fallback_muxed"] = True
            except Exception as e:
                result["reason"] = (result["reason"] + "; fallback mux failed: %s" % e)
        if last_after:
            result["after"] = {"lufs": round(float(last_after["integrated_lufs"]), 3),
                               "true_peak_dbtp": round(float(last_after["true_peak_dbtp"]), 3)}
        if not result["reason"]:
            result["reason"] = "no candidate passed within %d attempts" % max_encodes
        return result


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Bounded -14 LUFS / -1 dBTP master gate for a Filmcraft delivery.")
    ap.add_argument("--video", required=True, help="video file to carry (or to master in place)")
    ap.add_argument("--audio", help="separate audio mix, e.g. mastered WAV; default: video's own audio")
    ap.add_argument("--out", help="write mastered copy here (default: replace --video in place)")
    ap.add_argument("--in-place", action="store_true", help="explicitly replace --video")
    ap.add_argument("--audio-offset", type=float, default=0.0,
                    help="adelay in seconds applied when muxing the supplied --audio")
    ap.add_argument("--max-encodes", type=int, default=DEFAULT_MAX_ENCODES,
                    help="bounded AAC candidate encodes (1-%d, default %d)"
                         % (HARD_MAX_ENCODES, DEFAULT_MAX_ENCODES))
    ap.add_argument("--bitrate", default=AAC_BITRATE, help="AAC bitrate (default 320k)")
    ap.add_argument("--json", dest="json_out", help="write the gate result JSON here")
    ap.add_argument("--ffmpeg", help="path to ffmpeg executable")
    args = ap.parse_args(argv)

    if not args.out and not args.in_place:
        ap.error("pass --out PATH or --in-place (refusing to overwrite --video implicitly)")

    res = master_and_mux(args.video, args.audio, out_path=args.out,
                         ffmpeg=args.ffmpeg, audio_offset=args.audio_offset,
                         max_encodes=args.max_encodes, bitrate=args.bitrate)
    before = res.get("before")
    after = res.get("after")
    print("Filmcraft audio master -- %s" % res.get("output"))
    if before:
        print("before: %.2f LUFS / %.2f dBTP" % (before["lufs"], before["true_peak_dbtp"]))
    if after:
        print("after:  %.2f LUFS / %.2f dBTP (best/last attempt)" % (after["lufs"], after["true_peak_dbtp"]))
    print("attempts: %d  peak ceilings: %s" % (res.get("attempts", 0), res.get("peak_targets")))
    print("RESULT: %s -- %s" % ("PASS" if res.get("applied") else "FAIL", res.get("reason")))
    if not res.get("applied") and res.get("fallback_muxed"):
        print("note: original audio was muxed back; delivery is complete but not master-passing")
    if args.json_out:
        parent = os.path.dirname(os.path.abspath(args.json_out))
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2, ensure_ascii=True)
        print("JSON: %s" % os.path.abspath(args.json_out))
    return 0 if res.get("applied") else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
