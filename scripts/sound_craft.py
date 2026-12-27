#!/usr/bin/env python3
"""Sound-craft helpers for Filmcraft cue plans (measured, never played).

Three rules from the 2026-12-27 craft research that can be checked without
listening:

  1. Onset lateness - an audio hit should land on the picture frame or up to
     one frame late (0..+1 frame at the film's fps).  Audio that arrives early
     or more than a frame late is flagged and can be frame-snapped.
  2. Repeated-cue rotation - the same whoosh/tick on every cut is a tell; when
     a cue kind has several takes, rotate through them deterministically so a
     repeated cue never uses the same take twice in a row.
  3. Hit over bed - a hit should sit 3-6 dB over the bed at that moment.  A
     single gain suggestion moves a hit that is outside the band into it and
     leaves an in-band hit untouched.

All thresholds are STARTING VALUES from the rulebook (03-rulebook.md rules
36-37 and 18 in the 2026-12-27 dossier).  They flag/suggest; they do not fail a
build until calibrated on Filmcraft deliveries.  Human listening remains the
final gate; this tool does not decode or play audio.

Cue-sheet JSON (all fields optional except picture_s):
{
  "fps": 30,
  "cues": [
    {"name": "whoosh to cutaway", "kind": "whoosh", "picture_s": 11.0,
     "audio_s": 11.02, "takes": 3, "take_index": 0,
     "bed_rms_db": -26.0, "hit_rms_db": -21.4},
    ...
  ]
}

CLI:
  python sound_craft.py --cues cues.json [--json out.json] [--fps 30]
                        [--apply-snap] [--rotate-takes] [--seed 0] [--strict]
"""
import argparse
import json
import math
import os
import sys

ONSET_MIN_FRAMES = 0.0
ONSET_MAX_FRAMES = 1.0
ONSET_EPS = 1e-6
HIT_OVER_BED_MIN_DB = 3.0
HIT_OVER_BED_MAX_DB = 6.0
HIT_OVER_BED_TARGET_DB = 4.5
DEFAULT_TAKES = 3


def picture_frame(picture_s, fps):
    """Picture event's frame index (nearest frame) and its exact time."""
    frame = int(round(float(picture_s) * fps))
    return frame, frame / float(fps)


def classify_onset(picture_s, audio_s, fps):
    """Compare an audio onset time against a picture event time.

    Returns dict with picture_frame, picture_s_exact, lateness_frames,
    audio_frame and status: ok (0..+1 late), early (<0) or late (>+1).
    """
    pframe, ptime = picture_frame(picture_s, fps)
    delta_s = float(audio_s) - ptime
    lateness = delta_s * float(fps)
    if lateness < -ONSET_EPS:
        status = "early"
    elif lateness > ONSET_MAX_FRAMES + ONSET_EPS:
        status = "late"
    else:
        status = "ok"
    return {
        "picture_frame": pframe,
        "picture_time_s": round(ptime, 6),
        "audio_frame": int(round(float(audio_s) * fps)),
        "lateness_frames": round(lateness, 3),
        "lateness_s": round(delta_s, 4),
        "status": status,
    }


def snap_onset(picture_s, requested_s, fps):
    """Frame-snap an audio onset into the allowed 0..+1 frame window.

    The requested onset is rounded to the nearest audio frame, then clamped to
    the picture frame or the next frame.  If requested_s is None the picture
    frame itself is returned (0 frames late).
    """
    pframe, _ = picture_frame(picture_s, fps)
    if requested_s is None:
        aframe = pframe
    else:
        aframe = int(round(float(requested_s) * fps))
        aframe = max(pframe, min(pframe + 1, aframe))
    return aframe / float(fps)


def next_take(kind_index, n_takes=DEFAULT_TAKES, seed=0):
    """Deterministic take index for the kind_index-th occurrence of a kind.

    Use the same kind_index counter for each repeated kind; consecutive
    occurrences always use different takes when n_takes > 1.
    """
    n = int(max(1, n_takes))
    return (int(kind_index) + int(seed)) % n


def assign_takes(cues, seed=0, default_takes=DEFAULT_TAKES):
    """Return a copy of cues with rotate takes assigned per cue `kind`.

    Honours an explicit take_index if `keep_existing` is set on a cue; by
    default every cue of the same kind gets a rotating take index.
    """
    counters = {}
    out = []
    for cue in cues:
        c = dict(cue)
        kind = str(c.get("kind") or c.get("group") or c.get("name") or "cue")
        n = int(c.get("takes") or default_takes)
        if c.get("take_index") is None or c.get("rotate", True):
            idx = counters.get(kind, 0)
            c["take_index"] = next_take(idx, n, seed=seed)
            c["takes"] = n
            c["take_source"] = "rotated"
            counters[kind] = idx + 1
        out.append(c)
    return out


def classify_hit_over_bed(hit_rms_db, bed_rms_db):
    """Band check: hit minus bed in 3..6 dB is 'ok', otherwise too_quiet/loud."""
    diff = float(hit_rms_db) - float(bed_rms_db)
    if HIT_OVER_BED_MIN_DB - 1e-9 <= diff <= HIT_OVER_BED_MAX_DB + 1e-9:
        status = "ok"
    elif diff < HIT_OVER_BED_MIN_DB:
        status = "too_quiet"
    else:
        status = "too_loud"
    return {
        "hit_over_bed_db": round(diff, 2),
        "status": status,
        "target_band_db": [HIT_OVER_BED_MIN_DB, HIT_OVER_BED_MAX_DB],
    }


def hit_gain_db(hit_rms_db, bed_rms_db, target_over_db=None):
    """Gain to apply to a hit so it sits 3-6 dB over the bed (0 if in band)."""
    diff = float(hit_rms_db) - float(bed_rms_db)
    if HIT_OVER_BED_MIN_DB - 1e-9 <= diff <= HIT_OVER_BED_MAX_DB + 1e-9:
        return 0.0
    goal = HIT_OVER_BED_TARGET_DB if target_over_db is None else float(target_over_db)
    goal = min(HIT_OVER_BED_MAX_DB, max(HIT_OVER_BED_MIN_DB, goal))
    return round((float(bed_rms_db) + goal) - float(hit_rms_db), 2)


def review_cue_sheet(sheet, fps=None, seed=0, apply_snap=False,
                     rotate_takes=False):
    """Evaluate a cue sheet; returns a copy with statuses and suggestions.

    Flags never fail the review by themselves; `overall` is PASS when no cue
    was flagged, WARN otherwise.
    """
    fps = float(fps or sheet.get("fps") or 30.0)
    cues = list(sheet.get("cues") or [])
    if rotate_takes:
        cues = assign_takes(cues, seed=seed)
    out_cues = []
    checks = {"onset": 0, "hit_over_bed": 0}
    for c in cues:
        item = dict(c)
        flags = []
        if ("picture_s" in item and item.get("audio_s") is not None
                and item.get("picture_s") is not None):
            classify = classify_onset(item["picture_s"], item["audio_s"], fps)
            item["onset"] = classify
            checks["onset"] += 1
            if classify["status"] != "ok":
                flags.append("onset_%s (%.2f frames)" % (classify["status"], classify["lateness_frames"]))
                if apply_snap:
                    item["audio_s_snapped"] = round(snap_onset(item["picture_s"], item["audio_s"], fps), 6)
        if item.get("hit_rms_db") is not None and item.get("bed_rms_db") is not None:
            hit = classify_hit_over_bed(item["hit_rms_db"], item["bed_rms_db"])
            gain = hit_gain_db(item["hit_rms_db"], item["bed_rms_db"])
            item["hit_over_bed"] = hit
            item["suggested_hit_gain_db"] = gain
            checks["hit_over_bed"] += 1
            if hit["status"] != "ok":
                flags.append("hit_over_bed_%s (%+.1f dB; suggest %+.1f dB)"
                             % (hit["status"], hit["hit_over_bed_db"], gain))
                item["hit_rms_db_suggested"] = round(float(item["hit_rms_db"]) + gain, 2)
        item["flags"] = flags
        out_cues.append(item)

    # Explicit repeated-take check across consecutive cues of the same kind.
    last_take = {}
    for item in out_cues:
        kind = str(item.get("kind") or item.get("group") or item.get("name") or "cue")
        ti = item.get("take_index")
        if ti is not None:
            if kind in last_take and last_take[kind] == ti and int(item.get("takes") or 1) > 1:
                item["flags"].append("repeat_take_%s_%s" % (kind, ti))
            last_take[kind] = ti
    flagged = sum(1 for item in out_cues if item["flags"])
    result = dict(sheet)
    result["fps"] = fps
    result["cues"] = out_cues
    result["cue_count"] = len(out_cues)
    result["checks_run"] = checks
    result["flagged_cues"] = flagged
    result["overall"] = "PASS" if flagged == 0 else "WARN"
    result["notes"] = [
        "onset window: 0..+%g frame late at %g fps (starting value)" % (ONSET_MAX_FRAMES, fps),
        "hit-over-bed band: %g..%g dB over the bed (starting value)"
        % (HIT_OVER_BED_MIN_DB, HIT_OVER_BED_MAX_DB),
        "measured only; human listening is still the final gate",
    ]
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description="Filmcraft sound-craft checks on a cue sheet JSON.")
    ap.add_argument("--cues", required=True, help="cue-sheet JSON (see module docstring)")
    ap.add_argument("--fps", type=float, help="override fps from the cue sheet")
    ap.add_argument("--json", dest="json_out", help="write the reviewed cue sheet JSON")
    ap.add_argument("--apply-snap", action="store_true", help="record frame-snapped audio_s for flagged onsets")
    ap.add_argument("--rotate-takes", action="store_true", help="assign rotated takes per repeated cue kind")
    ap.add_argument("--seed", type=int, default=0, help="rotation offset (default 0)")
    ap.add_argument("--strict", action="store_true", help="exit 1 when any cue is flagged")
    args = ap.parse_args(argv)

    with open(args.cues, "r", encoding="utf-8-sig") as f:
        sheet = json.load(f)
    result = review_cue_sheet(sheet, fps=args.fps, seed=args.seed,
                              apply_snap=args.apply_snap,
                              rotate_takes=args.rotate_takes)

    print("Filmcraft sound-craft review -- %s" % os.path.abspath(args.cues))
    print("fps %.3g | cues %d | checks: onset %d, hit-over-bed %d | flagged %d"
          % (result["fps"], result["cue_count"], result["checks_run"]["onset"],
             result["checks_run"]["hit_over_bed"], result["flagged_cues"]))
    for item in result["cues"]:
        name = item.get("name") or item.get("cue") or "(unnamed)"
        bits = []
        if item.get("onset"):
            o = item["onset"]
            bits.append("onset %+.2f fr %s" % (o["lateness_frames"], o["status"]))
        if item.get("take_index") is not None:
            bits.append("take %s/%s" % (item["take_index"], item.get("takes", "?")))
        if item.get("hit_over_bed"):
            h = item["hit_over_bed"]
            bits.append("hit %+.1f dB %s (gain %+.1f)"
                        % (h["hit_over_bed_db"], h["status"], item.get("suggested_hit_gain_db", 0.0)))
        flag = ("  FLAGS: " + ", ".join(item["flags"])) if item.get("flags") else ""
        print("- %s | %s%s" % (name, " | ".join(bits) if bits else "no checks", flag))
    print("OVERALL: %s (%d flagged; flags are advisory, not hard gates)"
          % (result["overall"], result["flagged_cues"]))
    if args.json_out:
        parent = os.path.dirname(os.path.abspath(args.json_out))
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=True)
        print("JSON: %s" % os.path.abspath(args.json_out))
    if args.strict and result["flagged_cues"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
