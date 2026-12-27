#!/usr/bin/env python3
"""beat_visual_check.py - clean-room cue/beat -> visual-landmark alignment checker.

Idea source (ideas only, no code copied):
  * T7 (research/2026-12-25-tool-review/T7-openmontage.md): OpenMontage's
    verify_scene_pacing.py idea - walk a timing/step list, assert every
    narration cue has a visual landmark within tolerance, and fail on dead /
    underfilled stretches.  OpenMontage is AGPL-3.0; this is an independent
    implementation for our own timing sheets.
  * T12 (research/2026-12-25-tool-review/T12-rea-video.md): "measured vs
    inferred" evidence separation; detected change points are measured,
    supplied landmarks are authored markers, and both are reported explicitly.

It is deliberately project-agnostic: pass any timing sheet JSON and, optionally,
the JSON emitted by transition_qa.py (--out or --json) via --changes.  Every
beat must have a detected picture change and/or a supplied landmark marker
within tolerance of the beat; no gap between picture changes may exceed the
maximum quiet duration.

Timing-sheet schema (object, or a bare list of beats):
  {
    "title": "Film 003 timing sheet",          // optional
    "duration_s": 44.9,                        // optional; inferred if omitted
    "tolerance_s": 0.35,                       // optional default 0.35
    "max_quiet_s": 3.5,                        // optional default 3.5
    "beats": [
      // start/end = beat window in seconds (a matching event inside the
      // window has distance 0; outside, distance to nearest window edge).
      // Optional "at": target point in seconds instead of the window.
      // "expect": "change" | "landmark" | "either" (default "either")
      // "landmark": optional supplied landmark time for this beat (seconds)
      // keyword: free-text label for the script beat/number/turn
      {"id": "b01-hook",   "start": 0.0,  "end": 2.4,  "keyword": "So",
       "expect": "change"},
      {"id": "b02-because","start": 6.75, "end": 7.35, "keyword": "Because",
       "expect": "change"},
      {"id": "b03-180",    "start": 12.2, "end": 12.2, "keyword": "$180",
       "expect": "either", "landmark": 12.35},
      {"id": "b04-turn",   "start": 20.5, "end": 21.4, "keyword": "But",
       "expect": "landmark"}
    ],
    "landmarks": [                             // optional supplied markers
      {"id": "lm-frame0-caption", "t": 0.0,   "keyword": "caption onset"},
      {"id": "lm-bill-closeup",   "t": 12.35, "keyword": "bill close-up"}
    ],
    "change_points": [0.4, 1.8, 3.1]           // optional inline fallback
  }

--changes accepts:
  * transition_qa output: {"change_points": [{"t": 5.9, "type": "hard_cut"}, ...], ...}
  * {"changes": [...]} or {"events": [...]} or a bare list of numbers/dicts
    (dict keys checked: t, time, start, frame/analysis_fps).

Usage:
  python beat_visual_check.py timing_sheet.json --changes transition_qa.json
  python beat_visual_check.py timing_sheet.json --changes qa.json --json
  python beat_visual_check.py timing_sheet.json --tolerance 0.30 --max-quiet 3.5

Exit code: 0 all PASS, 1 any FAIL, 2 input error.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

DEFAULT_TOLERANCE = 0.35
DEFAULT_MAX_QUIET = 3.5


def _load_json(path: str):
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def _norm_sheet(raw) -> dict:
    if isinstance(raw, list):
        return {"beats": raw}
    if isinstance(raw, dict):
        sheet = dict(raw)
        if "beats" not in sheet:
            raise ValueError("timing sheet object must contain a 'beats' list")
        if not isinstance(sheet["beats"], list):
            raise ValueError("'beats' must be a list")
        return sheet
    raise ValueError("timing sheet must be a JSON object or a list of beats")


def _extract_events(obj) -> list:
    """Return list of dicts {t: float, type: str, id: str, keyword: str}."""
    items = None
    if isinstance(obj, list):
        items = obj
    elif isinstance(obj, dict):
        for key in ("change_points", "changes", "events", "landmarks", "markers"):
            if key in obj and isinstance(obj[key], list):
                items = obj[key]
                break
    out = []
    if items is None:
        return out
    for it in items:
        if isinstance(it, (int, float)):
            out.append({"t": float(it), "type": "change", "id": "", "keyword": ""})
        elif isinstance(it, dict):
            t = None
            for k in ("t", "time", "sec", "seconds", "start"):
                if k in it and isinstance(it[k], (int, float)):
                    t = float(it[k])
                    break
            if t is None and "frame" in it and isinstance(it["frame"], (int, float)):
                afps = it.get("analysis_fps") or it.get("fps") or 0
                if afps:
                    t = float(it["frame"]) / float(afps)
            if t is None:
                continue
            out.append({
                "t": t,
                "type": str(it.get("type") or it.get("class") or "change"),
                "id": str(it.get("id") or ""),
                "keyword": str(it.get("keyword") or it.get("label") or ""),
            })
    return out


def _norm_beat(b: dict, idx: int) -> dict:
    bid = str(b.get("id", "beat_%02d" % (idx + 1)))
    start = b.get("start", b.get("t", b.get("at")))
    if start is None:
        raise ValueError("beat %s has no start/t" % bid)
    start = float(start)
    end = float(b.get("end", start))
    if end < start:
        start, end = end, start
    at = b.get("at")
    if at is not None:
        at = float(at)
    lm = b.get("landmark", b.get("landmark_t", b.get("marker")))
    if isinstance(lm, dict):
        lm = lm.get("t", lm.get("time"))
    if lm is not None:
        lm = float(lm)
    return {
        "id": bid, "start": start, "end": end, "at": at, "landmark": lm,
        "keyword": str(b.get("keyword", "")),
        "expect": str(b.get("expect", b.get("expectation", "either"))).lower(),
        "tolerance_s": float(b["tolerance_s"]) if "tolerance_s" in b else None,
        "raw": b,
    }


def _dist_to_beat(t: float, beat: dict) -> float:
    if beat["at"] is not None:
        return abs(t - beat["at"])
    if beat["start"] <= t <= beat["end"]:
        return 0.0
    return min(abs(t - beat["start"]), abs(t - beat["end"]))


def check_sheet(sheet: dict, change_events=None, tolerance=None,
                max_quiet=None, duration_s=None) -> dict:
    tol = float(tolerance if tolerance is not None
                else sheet.get("tolerance_s", DEFAULT_TOLERANCE))
    mq = float(max_quiet if max_quiet is not None
               else sheet.get("max_quiet_s", DEFAULT_MAX_QUIET))
    beats = [_norm_beat(b, i) for i, b in enumerate(sheet["beats"])]
    sheet_landmarks = _extract_events(sheet.get("landmarks", []))
    for lm in sheet_landmarks:
        lm["type"] = "landmark"
    if change_events is None:
        inline = sheet.get("change_points", sheet.get("changes"))
        change_events = _extract_events(inline) if inline is not None else []
    changes = sorted([{"t": float(e["t"]), "type": str(e.get("type", "change")),
                       "id": str(e.get("id", "")), "keyword": str(e.get("keyword", ""))}
                      for e in change_events], key=lambda e: e["t"])

    # Infer duration if not supplied.
    if duration_s is not None:
        dur = float(duration_s)
    elif sheet.get("duration_s") is not None:
        dur = float(sheet["duration_s"])
    else:
        cand = [0.0] + [b["end"] for b in beats] + \
               ([b["at"] for b in beats if b["at"] is not None]) + \
               ([b["landmark"] for b in beats if b["landmark"] is not None]) + \
               [e["t"] for e in changes] + [e["t"] for e in sheet_landmarks]
        dur = max(cand) if cand else 0.0

    results = []
    n_pass = 0
    for b in beats:
        btol = b["tolerance_s"] if b["tolerance_s"] is not None else tol
        lm_events = list(sheet_landmarks)
        if b["landmark"] is not None:
            lm_events.append({"t": b["landmark"], "type": "landmark",
                              "id": b["id"] + ":landmark", "keyword": b["keyword"]})
        exp = b["expect"]
        if exp in ("landmark", "markers", "marker"):
            modes = ["landmark"]
        elif exp in ("change", "changes", "cut", "picture"):
            modes = ["change"]
        elif exp in ("either", "any", "both"):
            modes = ["change", "landmark"]
        else:
            modes = ["change", "landmark"]

        cands = []
        if "change" in modes:
            cands += [dict(e, kind="change") for e in changes]
        if "landmark" in modes:
            cands += [dict(e, kind="landmark") for e in lm_events]

        best = None
        if cands:
            best = min(cands, key=lambda e: (_dist_to_beat(e["t"], b), abs(e["t"] - b["start"])))
        if best is None:
            status = "FAIL"
            reason = "no %s events available" % "/".join(modes)
            dist = None
            signed = None
            best_t = None
            best_kind = None
            best_type = None
        else:
            dist = _dist_to_beat(best["t"], b)
            ref = b["at"] if b["at"] is not None else b["start"]
            signed = best["t"] - ref
            status = "PASS" if dist <= btol + 1e-9 else "FAIL"
            best_t = round(best["t"], 3)
            best_kind = best["kind"]
            best_type = best["type"]
            reason = "within tolerance" if status == "PASS" else \
                "nearest %s %.3f s is %.3f s away (> %.3f s)" % (best_kind, best["t"], dist, btol)
        if status == "PASS":
            n_pass += 1
        results.append({
            "id": b["id"], "keyword": b["keyword"],
            "start": b["start"], "end": b["end"],
            "at": b["at"], "landmark": b["landmark"],
            "expect": b["expect"], "tolerance_s": btol,
            "nearest_t_s": best_t, "nearest_kind": best_kind,
            "nearest_type": best_type,
            "distance_s": None if dist is None else round(dist, 3),
            "delta_vs_start_s": None if signed is None else round(signed, 3),
            "status": status, "detail": reason,
        })

    # Quiet-stretch check on detected picture changes.
    if changes:
        times = [e["t"] for e in changes]
        bounds = [0.0] + times + [dur]
        gaps = [round(b - a, 3) for a, b in zip(bounds, bounds[1:])]
        if gaps:
            k = max(range(len(gaps)), key=lambda i: gaps[i])
            max_gap = gaps[k]
            gap_start = bounds[k]
        else:
            max_gap, gap_start = dur, 0.0
        quiet_status = "PASS" if max_gap <= mq + 1e-9 else "FAIL"
        quiet_detail = "max gap %.3f s from %.3f s to %.3f s (n=%d changes)" % (
            max_gap, gap_start, gap_start + max_gap, len(changes))
    else:
        gaps = []
        max_gap = dur
        gap_start = 0.0
        quiet_status = "FAIL"
        quiet_detail = "no picture change points supplied to verify quiet stretches"

    gates = [
        {"check": "beats_aligned", "value": "%d/%d" % (n_pass, len(beats)),
         "target": "all %d beats within tolerance" % len(beats),
         "status": "PASS" if n_pass == len(beats) and len(beats) > 0 else
                   ("FAIL" if len(beats) > 0 else "PASS"),
         "detail": "tolerance default %.3f s" % tol},
        {"check": "longest_quiet_stretch_s", "value": round(max_gap, 3),
         "target": "<= %.2f s" % mq, "status": quiet_status, "detail": quiet_detail},
    ]
    overall = "PASS" if all(g["status"] == "PASS" for g in gates) else "FAIL"
    return {
        "title": str(sheet.get("title", "")),
        "duration_s": round(dur, 3),
        "tolerance_s": tol, "max_quiet_s": mq,
        "n_changes": len(changes),
        "change_times_s": [round(e["t"], 3) for e in changes],
        "change_types": [e["type"] for e in changes],
        "n_landmarks": len(sheet_landmarks),
        "beats": results,
        "gates": gates,
        "overall": overall,
        "quiet_gaps_s": gaps,
    }


def print_report(res: dict) -> None:
    print("=" * 96)
    title = res["title"] or "(untitled timing sheet)"
    print("BEAT -> VISUAL CHECK  %s   dur %.2f s   tol %.2f s   max quiet %.2f s" % (
        title, res["duration_s"], res["tolerance_s"], res["max_quiet_s"]))
    print("  picture changes supplied: %d%s" % (
        res["n_changes"], " at " + ", ".join("%.2f" % t for t in res["change_times_s"][:20]) +
        (" ..." if len(res["change_times_s"]) > 20 else "") if res["n_changes"] else ""))
    print("-" * 96)
    print("  %-18s %-14s %-10s %-8s %-18s %-9s %-8s %-6s" % (
        "beat id", "keyword", "window", "expect", "nearest event", "dist_s", "tol_s", "status"))
    for r in res["beats"]:
        win = "%.2f-%.2f" % (r["start"], r["end"])
        if r["at"] is not None:
            win = "@%.2f" % r["at"]
        kw = (r["keyword"] or "")[:14]
        if r["nearest_t_s"] is None:
            near = "-"
            dist = "-"
        else:
            near = "%s@%.2f" % (r["nearest_kind"], r["nearest_t_s"])
            near = near[:18]
            dist = "%.3f" % r["distance_s"]
        print("  %-18s %-14s %-10s %-8s %-18s %-9s %-8.2f %-6s" % (
            r["id"][:18], kw, win, r["expect"][:8], near, dist, r["tolerance_s"], r["status"]))
        if r["status"] != "PASS":
            print("      -> %s" % r["detail"])
    print("-" * 96)
    print("  %-28s %-16s %-24s %-6s  %s" % ("gate", "value", "target", "status", "detail"))
    for g in res["gates"]:
        print("  %-28s %-16s %-24s %-6s  %s" % (
            g["check"], g["value"], g["target"], g["status"], g["detail"]))
    print("-" * 96)
    print("OVERALL: %s" % res["overall"])
    print("=" * 96)


def _parse_args(argv=None):
    p = argparse.ArgumentParser(description="Check script beats against picture changes / landmarks")
    p.add_argument("timing_sheet", help="timing sheet JSON (see module docstring for schema)")
    p.add_argument("--changes", default=None,
                   help="change-point JSON from transition_qa.py (--out/--json)")
    p.add_argument("--tolerance", type=float, default=None,
                   help="override tolerance in seconds (default: sheet or 0.35)")
    p.add_argument("--max-quiet", type=float, default=None,
                   help="override max quiet stretch in seconds (default: sheet or 3.5)")
    p.add_argument("--duration", type=float, default=None,
                   help="override film duration in seconds (default: sheet or inferred)")
    p.add_argument("--json", action="store_true", help="print JSON only")
    return p.parse_args(argv)


def main(argv=None) -> int:
    args = _parse_args(argv)
    try:
        sheet = _norm_sheet(_load_json(args.timing_sheet))
        change_events = None
        if args.changes:
            change_events = _extract_events(_load_json(args.changes))
        res = check_sheet(sheet, change_events=change_events, tolerance=args.tolerance,
                          max_quiet=args.max_quiet, duration_s=args.duration)
    except Exception as e:  # noqa: BLE001
        print("ERROR: %s" % e, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print_report(res)
    return 0 if res["overall"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
