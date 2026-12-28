#!/usr/bin/env python3
"""One-command scene check for small coding models.

    python scripts/check_scene.py --project examples/the-last-match

Renders the project's first (or --scene-id) scene at low res through the
same render_command the Review-UI uses, captures the same frames at the
fixed timestamps in <project>/cues.json, runs scripts/craft_review.py on
the result, lays key frames beside any refs/ images (the vendored
world-taste workflow: fixed shots next to references), and writes a small
report with timestamps, issues and artifact paths:

    <project>/review/check/latest/
        preview.mp4        low-res render (previous run kept as preview-prev.mp4)
        frames/            t*.png captures + frames.json manifest
        compare.png        key cue frames beside refs/<cue>.* when present
        craft-review/      craft_review.py metrics.json / report.md / packet.png
        report.json/.md    the small report (also printed to stdout)

Exit 0 = render + checks ran; craft flags are advisory starting values
(they land under "Look at", not failures). Owner eye remains final.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import craft_review as cr  # noqa: E402
from audio_qa import find_ffmpeg  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

MAX_CHECK_FRAMES = 8


def rel(project: str, path: str) -> str:
    try:
        return os.path.relpath(path, project).replace("\\", "/")
    except ValueError:
        return path


def substitute(template: list[str], variables: dict[str, str]) -> list[str]:
    def repl(m: re.Match) -> str:
        return variables.get(m.group(1), m.group(0))

    return [re.sub(r"\{([a-z_]+)\}", repl, arg) for arg in template]


def find_ref(refs_dir: str, cue_name: str) -> str | None:
    if not os.path.isdir(refs_dir):
        return None
    stems = {
        cue_name,
        cue_name.replace("_", "-"),
        cue_name.replace("_", ""),
        cue_name.split("_")[0],
    }
    for name in sorted(os.listdir(refs_dir)):
        if os.path.splitext(name)[0].lower() in stems and name.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            return os.path.join(refs_dir, name)
    return None


def placeholder_tile(text: str, height: int = 360) -> Image.Image:
    tile = Image.new("RGB", (220, height + 48), (24, 22, 20))
    d = ImageDraw.Draw(tile)
    for i, line in enumerate(text.split("\n")[:2]):
        d.text((10, height + 8 + i * 18), line, fill=(200, 200, 200), font=cr.get_font(15))
    return tile


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Render one scene low-res, capture fixed frames, craft-review it.")
    ap.add_argument("--project", default=os.path.join(REPO, "examples", "the-last-match"),
                    help="project dir with review/scene-config.json (default: the example)")
    ap.add_argument("--scene-id", help="scene id to check (default: first scene)")
    ap.add_argument("--out", help="output dir (default: <project>/review/check/latest)")
    ap.add_argument("--scale", type=float, default=0.25, help="preview render scale (default 0.25)")
    ap.add_argument("--audio", help="optional audio file for craft_review onset matching")
    ap.add_argument("--ffmpeg", help="path to ffmpeg executable")
    args = ap.parse_args(argv)

    project = os.path.abspath(args.project)
    config_path = os.path.join(project, "review", "scene-config.json")
    render_config_path = os.path.join(project, "review", "render-config.json")
    if not os.path.isfile(config_path):
        raise SystemExit("ERROR: no review/scene-config.json in %s" % project)
    if not os.path.isfile(render_config_path):
        raise SystemExit("ERROR: no review/render-config.json in %s — copy templates/review-ui/render-config.example.json" % project)

    with open(config_path, encoding="utf-8-sig") as f:
        config = json.load(f)
    scenes = [s for s in config.get("scenes", []) if isinstance(s, dict)]
    scene = next((s for s in scenes if str(s.get("id")) == str(args.scene_id)), scenes[0] if scenes else None) if args.scene_id else (scenes[0] if scenes else None)
    if not scene:
        raise SystemExit("ERROR: no scenes in %s" % config_path)
    fps_cfg = float(config.get("fps") or 30)
    duration_s = (int(scene["end_frame"]) - int(scene["start_frame"])) / fps_cfg

    cues_path = os.path.join(project, "cues.json")
    cues = {}
    if os.path.isfile(cues_path):
        with open(cues_path, encoding="utf-8-sig") as f:
            cues = json.load(f)
    timestamps = [float(t) for t in cues.get("check_timestamps_s", [])]
    if not timestamps:
        timestamps = [round(duration_s * i / 7.0, 2) for i in range(8)]
    if len(timestamps) > MAX_CHECK_FRAMES:
        print("[check] WARNING: %d check timestamps, keeping first %d (craft packet cap)" % (len(timestamps), MAX_CHECK_FRAMES))
        timestamps = timestamps[:MAX_CHECK_FRAMES]
    labels = cues.get("check_labels", {}) or {}

    def label_for(t: float) -> str:
        for key in (str(t), ("%g" % t), ("%.1f" % t)):
            if key in labels:
                return str(labels[key])
        return ""

    out_dir = os.path.abspath(args.out) if args.out else os.path.join(project, "review", "check", "latest")
    frames_dir = os.path.join(out_dir, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    preview_mp4 = os.path.join(out_dir, "preview.mp4")
    prev_mp4 = os.path.join(out_dir, "preview-prev.mp4")
    if os.path.isfile(preview_mp4):
        os.replace(preview_mp4, prev_mp4)  # keep previous render for comparison / A-B

    # --- render through the project's own render_command (same as Review-UI) ---
    with open(render_config_path, encoding="utf-8-sig") as f:
        render_cfg = json.load(f)
    render_command = render_cfg.get("render_command")
    if not render_command:
        raise SystemExit("ERROR: render-config.json has no render_command")
    chunk_key = str((scene.get("render") or {}).get("chunk_key") or scene.get("slug") or scene.get("id"))
    digest = hashlib.sha256(json.dumps(
        {"scene": scene, "fps": config.get("fps"), "width": config.get("width"),
         "height": config.get("height"), "look_tokens": config.get("look_tokens")},
        sort_keys=True).encode("utf-8")).hexdigest()
    scene_json_path = os.path.join(out_dir, "scene.json")
    with open(scene_json_path, "w", encoding="utf-8") as f:
        json.dump({
            "schema_version": config.get("schema_version"),
            "film_number": config.get("film_number"),
            "title": config.get("title"),
            "fps": config.get("fps"),
            "width": config.get("width"),
            "height": config.get("height"),
            "look_tokens": config.get("look_tokens"),
            "scene": scene,
        }, f, indent=2)
    variables = {
        "scene": chunk_key, "scene_id": str(scene.get("id", "")), "slug": str(scene.get("slug", "")),
        "chunk_key": chunk_key, "out": preview_mp4, "config": config_path,
        "project": project, "scene_json": scene_json_path, "hash": digest, "repo": REPO,
    }
    cmd = substitute(list(render_command), variables)
    env = dict(os.environ)
    if "--scale" not in " ".join(cmd):
        env["FILMCRAFT_SCALE"] = str(args.scale)  # renderer default override (preview)
        scale_note = "%g (env override)" % args.scale
    else:
        scale_note = "from render_command"
    timeout_s = int(render_cfg.get("timeout_ms", 900000) or 900000) // 1000
    print("[check] rendering %s scale %s -> %s ..." % (chunk_key, scale_note, preview_mp4), flush=True)
    render_log = os.path.join(out_dir, "render.log")
    try:
        with open(render_log, "w", encoding="utf-8") as log:
            proc = subprocess.run(cmd, cwd=project, shell=False, env=env,
                                  stdout=log, stderr=subprocess.STDOUT, timeout=timeout_s)
    except subprocess.TimeoutExpired:
        print("[check] FAILED: render timed out after %ds (log: %s)" % (timeout_s, render_log))
        return 1
    if proc.returncode != 0 or not (os.path.isfile(preview_mp4) and os.path.getsize(preview_mp4) > 0):
        print("[check] FAILED: render exited %s (log: %s)" % (proc.returncode, render_log))
        return 1

    ffmpeg = find_ffmpeg(args.ffmpeg)
    info = cr.probe_video(ffmpeg, preview_mp4)
    fps = info["fps"] or fps_cfg

    # --- capture the same frames at the fixed timestamps ---
    frame_rows = []
    tile_frames: list[int] = []
    for t in timestamps:
        fi = int(round(t * fps))
        fi = max(0, min(fi, info["frames"] - 1))
        tile_frames.append(fi)
        png = os.path.join(frames_dir, "t%04.1f_f%05d.jpg" % (t, fi))
        cr.extract_frame(ffmpeg, preview_mp4, fi, fps, png)
        with Image.open(png) as im:
            stats = cr._frame_stats_from_image(im.convert("RGB"), 320)
        row = {"t_s": round(t, 3), "frame": fi, "label": label_for(t),
               "file": rel(project, png), **stats}
        frame_rows.append(row)
        print("[check] t=%5.1fs f%05d luma %.3f flat %.2f colour %.1f  %s"
              % (t, fi, stats["luma_mean"], stats["flat"], stats["colour"], row["label"]))
    with open(os.path.join(frames_dir, "frames.json"), "w", encoding="utf-8") as f:
        json.dump(frame_rows, f, indent=2)

    # --- craft review on the rendered MP4 (packet tiles = check frames) ---
    shots_path = os.path.join(out_dir, "shots.json")
    shots_data = cues.get("shots") or [{"name": scene.get("slug") or chunk_key, "start": 0, "end": duration_s}]
    with open(shots_path, "w", encoding="utf-8") as f:
        json.dump({"shots": shots_data}, f, indent=2)
    craft_dir = os.path.join(out_dir, "craft-review")
    craft_cmd = [sys.executable, os.path.join(HERE, "craft_review.py"),
                 "--video", preview_mp4, "--out", craft_dir,
                 "--brief", str(cues.get("brief", scene.get("title", chunk_key))),
                 "--camera-note", str(cues.get("camera_note", "")),
                 "--shots", shots_path,
                 "--tile-frames", ",".join(str(f) for f in tile_frames)]
    if args.audio:
        craft_cmd += ["--audio", os.path.abspath(args.audio), "--picture-cues", cues_path]
    craft_log = os.path.join(out_dir, "craft-review.log")
    with open(craft_log, "w", encoding="utf-8") as log:
        cproc = subprocess.run(craft_cmd, stdout=log, stderr=subprocess.STDOUT)
    metrics = None
    metrics_path = os.path.join(craft_dir, "metrics.json")
    if cproc.returncode == 0 and os.path.isfile(metrics_path):
        with open(metrics_path, encoding="utf-8") as f:
            metrics = json.load(f)
        print("[check] craft_review done -> %s" % craft_dir)
    else:
        print("[check] WARNING: craft_review exited %s (log: %s)" % (cproc.returncode, craft_log))

    # --- compare sheet: key cue frames beside refs/<cue> (world-taste pattern) ---
    refs_dir = os.path.join(project, "refs")
    moments: list[tuple[str, float]] = []
    for cue in cues.get("cues", []) or []:
        if isinstance(cue, dict) and isinstance(cue.get("t_s"), (int, float)):
            moments.append((str(cue.get("name", "cue")), float(cue["t_s"]) + 0.3))
    if frame_rows:
        moments.append(("end", frame_rows[-1]["t_s"]))
    tiles = []
    seen_frames: set[int] = set()
    for name, t in moments:
        if len(seen_frames) >= 4:
            break
        nearest = min(frame_rows, key=lambda r: abs(r["t_s"] - t)) if frame_rows else None
        if not nearest or nearest["frame"] in seen_frames:
            continue
        seen_frames.add(nearest["frame"])
        with Image.open(os.path.join(project, nearest["file"].replace("/", os.sep))) as im:
            tiles.append(cr._tile(im.convert("RGB"), "%s t=%.1fs" % (name, nearest["t_s"]), 360))
        ref = find_ref(refs_dir, name)
        if ref:
            with Image.open(ref) as im:
                tiles.append(cr._tile(im.convert("RGB"), "ref " + os.path.basename(ref), 360))
        else:
            tiles.append(placeholder_tile("no refs/%s.* yet\nsee refs/CREDITS.md" % name.replace("_", "-")))
    compare_png = os.path.join(out_dir, "compare.png")
    if tiles:
        cr.build_sheet(tiles, 2, compare_png)
    else:
        compare_png = None

    # --- issues: craft flags + generic cue-profile sanity (advisory) ---
    must_fix: list[str] = []
    look_at: list[str] = []
    if metrics is None:
        must_fix.append("craft_review did not produce metrics.json — see separate log")
    else:
        hook = metrics.get("hook", {})
        for flag in hook.get("flags", []):
            if "too dark" in flag or "flat" in flag:
                must_fix.append("hook: " + flag)
            else:
                look_at.append("hook: " + flag)
        dips = metrics.get("dips", {})
        if dips.get("dips_count", 0) or dips.get("flashes_count", 0):
            look_at.append("brightness outliers: %d dips, %d flashes (advisory)"
                           % (dips.get("dips_count", 0), dips.get("flashes_count", 0)))
        seam = metrics.get("seam", {})
        if seam and not seam.get("within_normal_motion", True):
            look_at.append("loop seam outside normal frame-motion range (advisory)")
        for sh in metrics.get("shots", []) or []:
            for flag in sh.get("flags", []):
                look_at.append("shot %s: %s" % (sh.get("name", "?"), flag))
    if frame_rows:
        lumas = [r["luma_mean"] for r in frame_rows]
        if max(lumas) - min(lumas) < 0.01:
            look_at.append("no visible brightness change across the check timestamps — do the cues read on screen?")
        peak = frame_rows[lumas.index(max(lumas))]
        if peak is frame_rows[0] or peak is frame_rows[-1]:
            look_at.append("brightest check frame is at the edge (t=%.1fs) — the main beat may sit outside the captured range" % peak["t_s"])

    artifacts = {
        "preview_mp4": rel(project, preview_mp4),
        "preview_prev_mp4": rel(project, prev_mp4) if os.path.isfile(prev_mp4) else None,
        "frames_dir": rel(project, frames_dir),
        "frames_manifest": rel(project, os.path.join(frames_dir, "frames.json")),
        "compare_png": rel(project, compare_png) if compare_png else None,
        "craft_review_dir": rel(project, craft_dir),
        "craft_metrics": rel(project, metrics_path) if metrics else None,
        "craft_report": rel(project, os.path.join(craft_dir, "report.md")) if metrics else None,
        "craft_packet": rel(project, os.path.join(craft_dir, "packet.png")) if metrics else None,
        "scene_json": rel(project, scene_json_path),
        "render_log": rel(project, render_log),
        "craft_log": rel(project, craft_log),
    }
    report = {
        "tool": "check_scene.py",
        "created_local": datetime.datetime.now().isoformat(timespec="seconds"),
        "project": project,
        "scene": {"id": scene.get("id"), "slug": scene.get("slug"), "chunk_key": chunk_key,
                  "start_frame": scene.get("start_frame"), "end_frame": scene.get("end_frame")},
        "render": {"scale": scale_note, "video_info": info},
        "brief": cues.get("brief", ""),
        "camera_note": cues.get("camera_note", ""),
        "cues": cues.get("cues", []),
        "timestamps": frame_rows,
        "issues": {"must_fix": must_fix, "look_at": look_at},
        "artifacts": artifacts,
        "note": "Fixed-timestamp captures + craft_review flags (advisory starting values). "
                "Inspect compare.png / craft packet, fix one visible issue, re-run this command.",
    }
    with open(os.path.join(out_dir, "report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    lines = ["# Check report — %s" % chunk_key, ""]
    if report["brief"]:
        lines += [report["brief"], ""]
    lines += ["**Video:** `%s` (%dx%d, %.0f fps, %d frames, scale %s)"
              % (artifacts["preview_mp4"], info["width"], info["height"], info["fps"], info["frames"], scale_note), "",
              "## Timestamps", "",
              "| t (s) | frame | luma | flat | colour | cue |", "|---|---|---|---|---|---|"]
    for r in frame_rows:
        lines.append("| %.1f | %d | %.3f | %.2f | %.1f | %s |"
                     % (r["t_s"], r["frame"], r["luma_mean"], r["flat"], r["colour"], r["label"]))
    lines += ["", "## Must fix"]
    lines += (["- " + x for x in must_fix] or ["- Nothing."])
    lines += ["", "## Look at these"]
    lines += (["- " + x for x in look_at] or ["- Nothing flagged."])
    lines += ["", "## Next", "",
              "Open `compare.png` (and `craft-review/packet.png`). Name the biggest visible difference, "
              "fix only that one thing, and re-run: `python scripts/check_scene.py --project <project>`. "
              "The previous render is kept as `preview-prev.mp4` for A/B. Flags here are advisory; the owner verdict is final.",
              "", "## Artifacts"]
    for k, v in artifacts.items():
        if v:
            lines.append("- %s: `%s`" % (k, v))
    lines.append("")
    with open(os.path.join(out_dir, "report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print("[check] must-fix %d, look-at %d" % (len(must_fix), len(look_at)))
    for x in must_fix:
        print("[check] MUST FIX: " + x)
    for x in look_at:
        print("[check] look-at: " + x)
    print("[check] report: %s" % rel(project, os.path.join(out_dir, "report.md")))
    if compare_png:
        print("[check] compare: %s" % rel(project, compare_png))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
