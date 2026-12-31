"""
bake_panorama.py — Cycles equirectangular Radiance .hdr environment bake from room interior.

Usage:
  blender.exe -b --factory-startup --python scripts/bake_panorama.py -- \
      --out-dir out/env --width 1024 --height 512 --samples 64 --exposure 2.2

Outputs:
  <out-dir>/env_equirect.hdr          scene-linear Radiance RGBE (IBL / scene.environment)
  <out-dir>/env_equirect_preview.png  AgX view-transformed LDR preview of the same pixels
  <out-dir>/env_meta.json

Equirect convention: Cycles panorama camera, full 360x180 deg, image centre looks
along film -Z (toward window wall), image up = film +Y, image right = film +X.
Three.js EquirectangularReflectionMapping has u=0.5 along +X, so set
scene.environmentRotation.y = -PI/2 to align the room with the world.
"""
import bpy
import os
import sys
import json
import time
import platform
import math
import argparse

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import room_blockout as rb  # noqa: E402


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out/env")
    ap.add_argument("--width", type=int, default=1024)
    ap.add_argument("--height", type=int, default=512)
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--exposure", type=float, default=2.2, help="AgX exposure for the PNG preview only")
    ap.add_argument("--sun-strength", type=float, default=rb.SUN_STRENGTH)
    ap.add_argument("--sky-strength", type=float, default=rb.SKY["background_strength"])
    ap.add_argument("--pos", default="0.0,1.30,1.45", help="probe eye position (Three coords)")
    ap.add_argument("--tag", default="")
    args = ap.parse_args(argv)
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    sky = dict(rb.SKY); sky["background_strength"] = args.sky_strength
    scene, info = rb.build_all(sun_strength=args.sun_strength, sky=sky)
    px, py, pz = (float(v) for v in args.pos.split(","))
    cam_data = bpy.data.cameras.new("cam_env_pano")
    cam_data.type = "PANO"
    cam_data.panorama_type = "EQUIRECTANGULAR"
    for k, v in (("latitude_min", -math.pi / 2), ("latitude_max", math.pi / 2),
                 ("longitude_min", -math.pi), ("longitude_max", math.pi)):
        if hasattr(cam_data, k):
            setattr(cam_data, k, v)
    cam_data.clip_start = 0.05
    cam_data.clip_end = 250.0
    cam = bpy.data.objects.new("cam_env_pano", cam_data)
    rb._collection("Cameras", scene.collection).objects.link(cam)
    # rotation (pi/2, 0, 0): local -Z (view centre) -> Blender +Y = film -Z; local +Y (up) -> Blender +Z = film +Y
    cam.rotation_mode = "XYZ"
    cam.rotation_euler = (math.pi / 2, 0.0, 0.0)
    cam.location = rb.T((px, py, pz))
    scene.camera = cam

    # 1) scene-linear HDR bake: Standard view + exposure 0 (HDR stores raw linear radiance)
    rb.setup_cycles(scene, width=args.width, height=args.height, samples=args.samples,
                    adaptive_threshold=0.03, adaptive_min_samples=16, denoise=True,
                    view_transform="Standard", look="None", exposure_ev=0.0)
    scene.cycles.use_light_tree = False
    hdr_name = f"env_equirect{('-'+args.tag) if args.tag else ''}.hdr"
    hdr_path = os.path.join(out_dir, hdr_name)
    scene.render.image_settings.file_format = "HDR"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "32"
    scene.render.filepath = hdr_path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt_hdr = time.time() - t0
    print(f"[panorama] HDR bake: {dt_hdr:.1f}s -> {hdr_path} ({os.path.getsize(hdr_path)} bytes)")

    # 2) AgX preview PNG of the same panorama (same exposure as target stills)
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Base Contrast"
    scene.view_settings.exposure = args.exposure
    png_name = f"env_equirect_preview{('-'+args.tag) if args.tag else ''}.png"
    png_path = os.path.join(out_dir, png_name)
    scene.render.filepath = png_path
    t1 = time.time()
    bpy.ops.render.render(write_still=True)
    dt_png = time.time() - t1
    print(f"[panorama] preview: {dt_png:.1f}s -> {png_path}")

    meta = {
        "stage": "panorama",
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "blender_version": bpy.app.version_string,
        "platform": platform.platform(),
        "camera": {"type": "PANO/EQUIRECTANGULAR", "position_three": [px, py, pz],
                   "centre_direction_three": [0, 0, -1], "up_three": [0, 1, 0], "right_three": [1, 0, 0],
                   "projection": "full sphere 360x180 deg equirectangular"},
        "resolution": [args.width, args.height],
        "samples": args.samples, "adaptive_threshold": 0.03, "adaptive_min_samples": 16,
        "denoise": "OPENIMAGEDENOISE/ACCURATE (RGB_ALBEDO_NORMAL)",
        "hdr": {"file": hdr_name, "format": "Radiance RGBE .hdr",
                "color": "scene-linear, exposure 0 EV, Standard view (no display transform)",
                "bytes": os.path.getsize(hdr_path), "render_seconds": round(dt_hdr, 2)},
        "preview": {"file": png_name, "format": "PNG 8-bit sRGB, AgX Base Contrast, exposure +%.2f EV" % args.exposure,
                    "bytes": os.path.getsize(png_path), "render_seconds": round(dt_png, 2)},
        "sun_strength": args.sun_strength, "sky_strength": args.sky_strength,
        "three_usage": {
            "loader": "RGBELoader -> texture.mapping = EquirectangularReflectionMapping",
            "pmrem": "PMREMGenerator.fromEquirectangular(texture).texture -> scene.environment",
            "orientation": "set scene.environmentRotation.y = -Math.PI/2 so the baked room aligns with mesh world directions",
        },
    }
    with open(os.path.join(out_dir, "env_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print("[panorama] done")


if __name__ == "__main__":
    main()
