"""
bake_targets.py â€” Cycles path-traced target stills from the film's proof cameras.

Usage (from projects/washing-machine-escape/bake/lighting):
  blender.exe -b --factory-startup --python scripts/bake_targets.py -- \
      --out-dir out/targets --width 540 --height 960 --samples 64 \
      --exposure 2.2 --cameras hero,closeup,wide_window,high_cheat

Output: <out-dir>/target-<camera>.png + <out-dir>/targets.json (timings/settings).
"""
import bpy
import os
import sys
import json
import time
import platform
import argparse

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import room_blockout as rb  # noqa: E402


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out/targets")
    ap.add_argument("--width", type=int, default=540)
    ap.add_argument("--height", type=int, default=960)
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--adaptive-threshold", type=float, default=0.02)
    ap.add_argument("--adaptive-min-samples", type=int, default=16)
    ap.add_argument("--exposure", type=float, default=2.2, help="AgX exposure in EV")
    ap.add_argument("--look", default="AgX - Base Contrast")
    ap.add_argument("--sun-strength", type=float, default=rb.SUN_STRENGTH)
    ap.add_argument("--sun-toward", default=",".join(str(v) for v in rb.SUN_TOWARD))
    ap.add_argument("--sky-strength", type=float, default=rb.SKY["background_strength"])
    ap.add_argument("--cameras", default="hero,closeup,wide_window,high_cheat")
    ap.add_argument("--tag", default="")
    ap.add_argument("--denoise", type=int, default=1)
    return ap.parse_args(argv)


def main():
    args = parse_args()
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    sun_toward = tuple(float(v) for v in args.sun_toward.split(","))
    sky = dict(rb.SKY)
    sky["background_strength"] = args.sky_strength
    scene, info = rb.build_all(sun_toward=sun_toward, sun_strength=args.sun_strength, sky=sky)
    rb.setup_cycles(scene, width=args.width, height=args.height, samples=args.samples,
                    adaptive_threshold=args.adaptive_threshold, adaptive_min_samples=args.adaptive_min_samples,
                    denoise=bool(args.denoise), view_transform="AgX", look=args.look,
                    exposure_ev=args.exposure)
    root = scene.collection
    cams = {}
    for name, spec in rb.PROOF_CAMERAS.items():
        cams[name] = rb.add_camera(scene, root, "cam_" + name, spec["pos"], spec["target"], spec["fov"], spec["roll"])

    timings = {}
    outputs = {}
    names = [c.strip() for c in args.cameras.split(",") if c.strip()]
    for name in names:
        cam = cams[name]
        spec = rb.PROOF_CAMERAS[name]
        scene.camera = cam
        suffix = f"-{args.tag}" if args.tag else ""
        fname = f"target-{name}{suffix}.png"
        fpath = os.path.join(out_dir, fname)
        scene.render.filepath = fpath
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        dt = time.time() - t0
        timings[name] = round(dt, 2)
        outputs[name] = {"file": fname, "pos": spec["pos"], "target": spec["target"],
                         "fov": spec["fov"], "roll": spec["roll"], "source": spec["source"],
                         "render_seconds": round(dt, 2)}
        print(f"[targets] {name}: {dt:.1f}s -> {fpath}")

    meta = {
        "stage": "targets",
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "blender_version": bpy.app.version_string,
        "platform": platform.platform(),
        "resolution": [args.width, args.height],
        "samples": args.samples, "adaptive_threshold": args.adaptive_threshold,
        "adaptive_min_samples": args.adaptive_min_samples, "denoise": bool(args.denoise),
        "denoiser": "OPENIMAGEDENOISE/ACCURATE" if args.denoise else None,
        "view_transform": "AgX", "look": scene.view_settings.look,
        "exposure_ev": args.exposure,
        "sun_strength": args.sun_strength, "sun_toward": list(sun_toward),
        "sky_strength": args.sky_strength,
        "cameras": outputs, "timings_seconds": timings,
        "mesh_objects": info["objects"],
    }
    with open(os.path.join(out_dir, "targets.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print("[targets] done", json.dumps(timings))


if __name__ == "__main__":
    main()

