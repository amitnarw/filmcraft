"""
bake_probes.py — irradiance probe grid: Cycles equirect renders at every grid
point -> L2 spherical-harmonic radiance coefficients (Three.js SH3 basis).

Usage:
  blender.exe -b --factory-startup --python scripts/bake_probes.py -- \
      --out-dir out/probes --width 64 --height 32 --samples 32

Grid: 5 x 5 x 5 = 125 probes in the enclosed room at
  x in [-1.10, -0.55, 0.00, 0.55, 1.10]
  y in [ 0.20,  0.60, 1.10, 1.60, 2.15]
  z in [ 0.20,  0.75, 1.30, 1.85, 2.40]   (all in free air in front of fixtures)
All positions are Three.js film metres.

Output: <out-dir>/probes_sh_l2.json (also copied into the review proof folder).
Each probe stores 9 RGB radiance SH coefficients L_lm with the exact basis of
three.js SphericalHarmonics3.getBasisAt(dir) (order: Y00, Y1-1, Y10, Y11,
Y2-2, Y2-1, Y20, Y21, Y22, with Three's axis convention y-up).

To evaluate diffuse irradiance for a surface normal n (Three coords):
  E(n) = sum_lm A_l * L_lm * Y_lm(n),  A_0 = pi, A_1 = 2*pi/3, A_2 = pi/4
  outgoing diffuse radiance = albedo / pi * E(n)
  (equivalently: albedo * sum_lm (A_l/pi) * L_lm * Y_lm(n))
"""
import bpy
import os
import sys
import json
import time
import math
import platform
import argparse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import room_blockout as rb  # noqa: E402

# Three.js SphericalHarmonics3 basis (order used by shGetBasis / getBasisAt)
def sh_basis(x, y, z):
    return np.array([
        0.28209479177387814,
        0.4886025119029199 * y,
        0.4886025119029199 * z,
        0.4886025119029199 * x,
        1.0925484305920792 * x * y,
        1.0925484305920792 * y * z,
        0.31539156525252005 * (3.0 * z * z - 1.0),
        1.0925484305920792 * x * z,
        0.5462742152960396 * (x * x - y * y),
    ])


A_L = [math.pi, 2.0 * math.pi / 3.0, 2.0 * math.pi / 3.0, 2.0 * math.pi / 3.0,
       math.pi / 4.0, math.pi / 4.0, math.pi / 4.0, math.pi / 4.0, math.pi / 4.0]


def irradiance_from_sh(sh, nx, ny, nz):
    """sh: (9,3) radiance coeffs -> irradiance RGB for normal n."""
    y = sh_basis(nx, ny, nz)
    a = np.array(A_L)
    return (a * y) @ sh  # (3,)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out/probes")
    ap.add_argument("--tmp-dir", default="tmp/probes")
    ap.add_argument("--width", type=int, default=64)
    ap.add_argument("--height", type=int, default=32)
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--sun-strength", type=float, default=rb.SUN_STRENGTH)
    ap.add_argument("--sky-strength", type=float, default=rb.SKY["background_strength"])
    args = ap.parse_args(argv)
    out_dir = os.path.abspath(args.out_dir)
    tmp_dir = os.path.abspath(args.tmp_dir)
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(tmp_dir, exist_ok=True)

    sky = dict(rb.SKY); sky["background_strength"] = args.sky_strength
    scene, info = rb.build_all(sun_strength=args.sun_strength, sky=sky)
    rb.setup_cycles(scene, width=args.width, height=args.height, samples=args.samples,
                    denoise=True, view_transform="Standard", look="None", exposure_ev=0.0)
    scene.cycles.use_light_tree = False
    scene.cycles.use_adaptive_sampling = False
    # tiny equirect renders: every pixel is a direction; noise is averaged by SH integration + OIDN
    cam_data = bpy.data.cameras.new("cam_probe")
    cam_data.type = "PANO"
    cam_data.panorama_type = "EQUIRECTANGULAR"
    cam_data.clip_start = 0.04
    cam_data.clip_end = 100.0
    cam = bpy.data.objects.new("cam_probe", cam_data)
    rb._collection("Cameras", scene.collection).objects.link(cam)
    cam.rotation_mode = "XYZ"
    cam.rotation_euler = (math.pi / 2, 0.0, 0.0)  # centre looks toward film -Z, up = film +Y
    scene.camera = cam
    scene.render.image_settings.file_format = "OPEN_EXR"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "32"

    W, H = args.width, args.height
    # direction table for equirect pixels (Blender image rows are bottom-up: v=0 bottom)
    us = (np.arange(W) + 0.5) / W
    vs = (np.arange(H) + 0.5) / H
    phi = (us - 0.5) * 2.0 * math.pi
    lat = (vs - 0.5) * math.pi
    coslat = np.cos(lat)[:, None]
    # d = (coslat*sin(phi), sin(lat), -coslat*cos(phi)) ; shape (H, W)
    dx = coslat * np.sin(phi)[None, :]
    dy = np.sin(lat)[:, None] * np.ones((1, W))
    dz = -coslat * np.cos(phi)[None, :]
    dw = (2.0 * math.pi / W) * (math.pi / H) * coslat * np.ones((1, W))
    # basis table (9, H, W)
    basis = np.zeros((9, H, W))
    for k in range(9):
        pass
    dxx, dyy, dzz = dx.ravel(), dy.ravel(), dz.ravel()
    yy = np.zeros((9, len(dxx)))
    yy[0] = 0.28209479177387814
    yy[1] = 0.4886025119029199 * dyy
    yy[2] = 0.4886025119029199 * dzz
    yy[3] = 0.4886025119029199 * dxx
    yy[4] = 1.0925484305920792 * dxx * dyy
    yy[5] = 1.0925484305920792 * dyy * dzz
    yy[6] = 0.31539156525252005 * (3.0 * dzz * dzz - 1.0)
    yy[7] = 1.0925484305920792 * dxx * dzz
    yy[8] = 0.5462742152960396 * (dxx * dxx - dyy * dyy)
    ww = dw.ravel()
    wy = yy * ww[None, :]  # (9, N)

    xs = [-1.10, -0.55, 0.0, 0.55, 1.10]
    ys = [0.20, 0.60, 1.10, 1.60, 2.15]
    zs = [0.20, 0.75, 1.30, 1.85, 2.40]

    probes = []
    t_all = time.time()
    n = 0
    total = len(xs) * len(ys) * len(zs)
    for iz, z in enumerate(zs):
        for iy, y in enumerate(ys):
            for ix, x in enumerate(xs):
                cam.location = rb.T((x, y, z))
                tmp_path = os.path.join(tmp_dir, "probe.exr")
                scene.render.filepath = tmp_path
                bpy.ops.render.render(write_still=True)
                img = bpy.data.images.load(tmp_path, check_existing=False)
                img.colorspace_settings.name = "Linear Rec.709"
                px = np.array(img.pixels[:], dtype=np.float64).reshape(H, W, 4)[:, :, :3]
                bpy.data.images.remove(img)
                L = px.reshape(-1, 3)  # (N,3)
                sh = (wy @ L)  # (9,3) since wy[k,i] * L[i,c]
                # sanity values
                e_up = irradiance_from_sh(sh, 0.0, 1.0, 0.0)
                e_win = irradiance_from_sh(sh, 0.0, 0.0, -1.0)
                probes.append({
                    "index": n, "grid": [ix, iy, iz], "pos": [x, y, z],
                    "sh": [[round(float(v), 6) for v in row] for row in sh],
                    "irradiance_samples": {"up": [round(float(v), 5) for v in e_up],
                                            "toward_window": [round(float(v), 5) for v in e_win]},
                })
                n += 1
                if n % 10 == 0 or n == total:
                    print(f"[probes] {n}/{total} ({time.time()-t_all:.1f}s) last irr up={e_up.round(3)}")

    # remove temp EXR renders
    for f in os.listdir(tmp_dir):
        if f.endswith(".exr"):
            os.remove(os.path.join(tmp_dir, f))

    payload = {
        "format": "film001.probes.sh_l2.v1",
        "description": "L2 spherical-harmonic radiance probes baked with Cycles from the enclosed laundry-room blockout; Three.js SphericalHarmonics3 basis, Three.js world metres",
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "blender_version": bpy.app.version_string,
        "bake": {"equirect_resolution": [W, H], "samples": args.samples,
                 "denoise": "OPENIMAGEDENOISE/ACCURATE", "bounces": {"max": 8, "diffuse": 4, "glossy": 3, "transmission": 4},
                 "output": "scene-linear radiance (Standard view, exposure 0)", "seed": 7},
        "lighting": {"sun_strength": args.sun_strength, "sky_strength": args.sky_strength, "sun_toward": list(rb.SUN_TOWARD)},
        "grid": {"x": xs, "y": ys, "z": zs, "dims": [len(xs), len(ys), len(zs)], "total": total},
        "basis": {
            "type": "real SH, L2, three.js SphericalHarmonics3.getBasisAt order (y-up)",
            "order": ["Y00", "Y1-1", "Y10", "Y11", "Y2-2", "Y2-1", "Y20", "Y21", "Y22"],
            "irradiance_convolution": {"A0": math.pi, "A1": 2.0 * math.pi / 3.0, "A2": math.pi / 4.0},
            "evaluate": "E(n) = sum_lm A_l * sh[lm] * Y_lm(n); diffuse_out = albedo/pi * E(n)",
        },
        "probes": probes,
    }
    with open(os.path.join(out_dir, "probes_sh_l2.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"))
    meta = {"stage": "probes", "bytes": os.path.getsize(os.path.join(out_dir, "probes_sh_l2.json")),
            "total": total, "render_seconds": round(time.time() - t_all, 1),
            "equirect_resolution": [W, H], "samples": args.samples,
            "grid": payload["grid"], "timestamp_utc": payload["timestamp_utc"]}
    with open(os.path.join(out_dir, "probes_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(f"[probes] done {total} probes in {time.time()-t_all:.1f}s -> {os.path.join(out_dir, 'probes_sh_l2.json')}")


if __name__ == "__main__":
    main()
