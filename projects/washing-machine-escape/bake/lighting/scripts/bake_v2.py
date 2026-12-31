"""
bake_v2.py â€” v2 real-asset Cycles bakes (targets, env equirect, SH probes, shell lightmaps).

Usage (from bake/lighting):
  blender -b --factory-startup --python scripts/bake_v2.py -- --stage all [--out-v2 out-v2]
  stages: targets | env | probes | lightmap | all

All stages use room_v2.build_all_v2() (real CC0 Poly Haven kit + CC-BY-4.0 hero washer)
with the calibrated v2 rig: sun 4.5 W/m2 at the same ~52 deg back-left direction,
Nishita sky (no disc) background 3.5. AgX targets use +5.0 EV, Base Contrast.
Targets use the full 1.07M-tri garden tree; env/probes/lightmaps use the decimated
tree proxy (garden_lod=True) to keep CPU time sane (documented in metadata).
"""
import bpy
import os
import sys
import json
import time
import math
import argparse
import platform
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import room_blockout as rb  # noqa: E402
import room_v2 as rv  # noqa: E402
import bake_lightmap as bl  # noqa: E402  (reuse RLE HDR writer / blur / receiver helpers)
import bake_probes as bp  # noqa: E402  (reuse SH basis / irradiance evaluate)

TARGET_CAMS = ("hero", "closeup", "wide_window")
PROBE_XS = [-1.10, -0.55, 0.0, 0.55, 1.10]
PROBE_YS = [0.20, 0.60, 1.10, 1.60, 2.15]
PROBE_ZS = [0.20, 0.75, 1.30, 1.85, 2.40]


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all", choices=["targets", "env", "probes", "lightmap", "all"])
    ap.add_argument("--out-v2", default="out-v2")
    ap.add_argument("--tmp-dir", default="tmp")
    ap.add_argument("--sun-strength", type=float, default=rv.V2_SUN_STRENGTH)
    ap.add_argument("--sky-strength", type=float, default=rv.V2_SKY_STRENGTH)
    ap.add_argument("--exposure", type=float, default=rv.V2_EXPOSURE_EV)
    ap.add_argument("--target-width", type=int, default=540)
    ap.add_argument("--target-height", type=int, default=960)
    ap.add_argument("--target-samples", type=int, default=128)
    ap.add_argument("--target-cams", default="hero,closeup,wide_window")
    ap.add_argument("--env-width", type=int, default=1024)
    ap.add_argument("--env-height", type=int, default=512)
    ap.add_argument("--env-samples", type=int, default=96)
    ap.add_argument("--probe-samples", type=int, default=32)
    ap.add_argument("--lm-samples", type=int, default=64)
    ap.add_argument("--lm-sigma", type=float, default=2.5)
    ap.add_argument("--tag", default="")
    return ap.parse_args(argv)


def rig(args):
    sky = dict(rb.SKY, background_strength=args.sky_strength)
    return dict(sun_strength=args.sun_strength, sky=sky)


def soc():
    info = {"garden_lod": True, "sun_strength": None, "sky_strength": None}
    try:
        c = bpy.context.scene.cycles
        info["samples"] = c.samples
    except Exception:
        pass
    return info


# ----------------------------------------------------------------------------
# targets
# ----------------------------------------------------------------------------
def stage_targets(args, out):
    import shutil
    out_dir = os.path.join(out, "targets")
    os.makedirs(out_dir, exist_ok=True)
    scene, info = rv.build_all_v2(garden_lod=False, **rig(args))
    rb.setup_cycles(scene, width=args.target_width, height=args.target_height, samples=args.target_samples,
                    adaptive_threshold=0.012, adaptive_min_samples=24, denoise=True,
                    view_transform="AgX", look="AgX - Base Contrast", exposure_ev=args.exposure)
    scene.cycles.use_light_tree = False
    cams = {}
    for name in TARGET_CAMS:
        spec = rb.PROOF_CAMERAS[name]
        cams[name] = rb.add_camera(scene, scene.collection, "cam_" + name, spec["pos"], spec["target"], spec["fov"], spec["roll"])
    outputs, timings = {}, {}
    names = [c.strip() for c in args.target_cams.split(",") if c.strip()]
    for name in names:
        scene.camera = cams[name]
        suffix = ("-" + args.tag) if args.tag else ""
        fname = f"target-{name}{suffix}.png"
        fpath = os.path.join(out_dir, fname)
        scene.render.filepath = fpath
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        dt = time.time() - t0
        timings[name] = round(dt, 1)
        spec = rb.PROOF_CAMERAS[name]
        outputs[name] = {"file": fname, "pos": spec["pos"], "target": spec["target"], "fov": spec["fov"],
                         "roll": spec["roll"], "source": spec["source"], "render_seconds": round(dt, 2)}
        print(f"[v2 targets] {name}: {dt:.1f}s -> {fpath}")
    meta = {
        "stage": "targets_v2", "version": "v2-real-assets",
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "blender_version": bpy.app.version_string, "platform": platform.platform(),
        "resolution": [args.target_width, args.target_height], "samples": args.target_samples,
        "adaptive_threshold": 0.012, "adaptive_min_samples": 24, "denoise": "OPENIMAGEDENOISE/ACCURATE",
        "view_transform": "AgX", "look": scene.view_settings.look, "exposure_ev": args.exposure,
        "sun_strength": args.sun_strength, "sun_toward": list(rb.SUN_TOWARD), "sun_color": list(rb.SUN_COLOR),
        "sun_angle_deg": rb.SUN_ANGLE_DEG, "sky": info["sky"],
        "garden_tree": "full island_tree_02 (1.07M tris)", "scene": {"mesh_objects": info["mesh_objects"], "triangles": info["triangles"]},
        "cameras": outputs, "timings_seconds": timings,
    }
    with open(os.path.join(out_dir, "targets_v2.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print("[v2 targets] done", json.dumps(timings))


# ----------------------------------------------------------------------------
# env equirect
# ----------------------------------------------------------------------------
def stage_env(args, out):
    out_dir = os.path.join(out, "env")
    os.makedirs(out_dir, exist_ok=True)
    scene, info = rv.build_all_v2(garden_lod=True, **rig(args))
    cam_data = bpy.data.cameras.new("cam_env_pano")
    cam_data.type = "PANO"; cam_data.panorama_type = "EQUIRECTANGULAR"
    for k, v in (("latitude_min", -math.pi / 2), ("latitude_max", math.pi / 2),
                 ("longitude_min", -math.pi), ("longitude_max", math.pi)):
        if hasattr(cam_data, k):
            setattr(cam_data, k, v)
    cam_data.clip_start = 0.05; cam_data.clip_end = 250.0
    cam = bpy.data.objects.new("cam_env_pano", cam_data)
    rb._collection("Cameras", scene.collection).objects.link(cam)
    cam.rotation_mode = "XYZ"; cam.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    cam.location = rb.T((0.0, 1.30, 1.45))
    scene.camera = cam

    rb.setup_cycles(scene, width=args.env_width, height=args.env_height, samples=args.env_samples,
                    adaptive_threshold=0.03, adaptive_min_samples=12, denoise=True,
                    view_transform="Standard", look="None", exposure_ev=0.0)
    scene.cycles.use_light_tree = False
    scene.render.image_settings.file_format = "HDR"; scene.render.image_settings.color_mode = "RGB"; scene.render.image_settings.color_depth = "32"
    suffix = ("-" + args.tag) if args.tag else ""
    hdr_name = f"env_equirect{suffix}.hdr"; hdr_path = os.path.join(out_dir, hdr_name)
    scene.render.filepath = hdr_path
    t0 = time.time(); bpy.ops.render.render(write_still=True); dt_hdr = time.time() - t0
    print(f"[v2 env] HDR {dt_hdr:.1f}s -> {hdr_path} ({os.path.getsize(hdr_path)} bytes)")

    scene.render.image_settings.file_format = "PNG"; scene.render.image_settings.color_mode = "RGB"; scene.render.image_settings.color_depth = "8"
    scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Base Contrast"; scene.view_settings.exposure = args.exposure
    scene.cycles.samples = max(24, args.env_samples // 2)  # preview is LDR eyeball only
    png_name = f"env_equirect_preview{suffix}.png"; png_path = os.path.join(out_dir, png_name)
    scene.render.filepath = png_path
    t1 = time.time(); bpy.ops.render.render(write_still=True); dt_png = time.time() - t1
    print(f"[v2 env] preview {dt_png:.1f}s -> {png_path}")

    meta = {
        "stage": "panorama_v2", "version": "v2-real-assets",
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "blender_version": bpy.app.version_string, "platform": platform.platform(),
        "camera": {"type": "PANO/EQUIRECTANGULAR", "position_three": [0.0, 1.30, 1.45],
                   "centre_direction_three": [0, 0, -1], "up_three": [0, 1, 0], "right_three": [1, 0, 0]},
        "resolution": [args.env_width, args.env_height], "samples": args.env_samples,
        "garden_tree": "decimated proxy (island_tree_02 ratio 0.10)", "denoise": "OPENIMAGEDENOISE/ACCURATE",
        "hdr": {"file": hdr_name, "format": "Radiance RGBE .hdr (RLE, Blender-written)",
                "color": "scene-linear, exposure 0 EV, Standard view", "bytes": os.path.getsize(hdr_path), "render_seconds": round(dt_hdr, 2)},
        "preview": {"file": png_name, "format": f"PNG 8-bit sRGB, AgX Base Contrast, exposure +{args.exposure} EV, {max(24, args.env_samples // 2)} spp", "bytes": os.path.getsize(png_path), "render_seconds": round(dt_png, 2)},
        "sun_strength": args.sun_strength, "sky_strength": args.sky_strength,
        "three_usage": {"loader": "RGBELoader -> EquirectangularReflectionMapping -> PMREMGenerator.fromEquirectangular -> scene.environment",
                        "orientation": "scene.environmentRotation.y = -Math.PI/2", "note": "calibrate exposure/environmentIntensity against the +5.0 EV AgX target, not the v1 +2.2 EV values"},
    }
    with open(os.path.join(out_dir, "env_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print("[v2 env] done")


# ----------------------------------------------------------------------------
# SH probes
# ----------------------------------------------------------------------------
def stage_probes(args, out):
    out_dir = os.path.join(out, "probes"); os.makedirs(out_dir, exist_ok=True)
    tmp_dir = os.path.join(os.path.abspath(args.tmp_dir), "v2probes"); os.makedirs(tmp_dir, exist_ok=True)
    scene, info = rv.build_all_v2(garden_lod=True, **rig(args))
    W, H = 64, 32
    rb.setup_cycles(scene, width=W, height=H, samples=args.probe_samples, denoise=True,
                    view_transform="Standard", look="None", exposure_ev=0.0)
    scene.cycles.use_light_tree = False; scene.cycles.use_adaptive_sampling = False
    cam_data = bpy.data.cameras.new("cam_probe"); cam_data.type = "PANO"; cam_data.panorama_type = "EQUIRECTANGULAR"
    cam_data.clip_start = 0.04; cam_data.clip_end = 100.0
    cam = bpy.data.objects.new("cam_probe", cam_data); rb._collection("Cameras", scene.collection).objects.link(cam)
    cam.rotation_mode = "XYZ"; cam.rotation_euler = (math.pi / 2.0, 0.0, 0.0)
    scene.camera = cam
    scene.render.image_settings.file_format = "OPEN_EXR"; scene.render.image_settings.color_mode = "RGB"; scene.render.image_settings.color_depth = "32"

    us = (np.arange(W) + 0.5) / W; vs = (np.arange(H) + 0.5) / H
    phi = (us - 0.5) * 2.0 * math.pi; lat = (vs - 0.5) * math.pi
    coslat = np.cos(lat)[:, None]
    dx = coslat * np.sin(phi)[None, :]; dy = np.sin(lat)[:, None] * np.ones((1, W)); dz = -coslat * np.cos(phi)[None, :]
    dw = (2.0 * math.pi / W) * (math.pi / H) * coslat * np.ones((1, W))
    dxx, dyy, dzz, ww = dx.ravel(), dy.ravel(), dz.ravel(), dw.ravel()
    yy = np.zeros((9, len(dxx)))
    yy[0] = 0.28209479177387814
    yy[1] = 0.4886025119029199 * dyy; yy[2] = 0.4886025119029199 * dzz; yy[3] = 0.4886025119029199 * dxx
    yy[4] = 1.0925484305920792 * dxx * dyy; yy[5] = 1.0925484305920792 * dyy * dzz
    yy[6] = 0.31539156525252005 * (3.0 * dzz * dzz - 1.0)
    yy[7] = 1.0925484305920792 * dxx * dzz; yy[8] = 0.5462742152960396 * (dxx * dxx - dyy * dyy)
    wy = yy * ww[None, :]

    probes = []; t_all = time.time(); n = 0; total = len(PROBE_XS) * len(PROBE_YS) * len(PROBE_ZS)
    for iz, z in enumerate(PROBE_ZS):
        for iy, y in enumerate(PROBE_YS):
            for ix, x in enumerate(PROBE_XS):
                cam.location = rb.T((x, y, z))
                tmp_path = os.path.join(tmp_dir, "probe.exr")
                scene.render.filepath = tmp_path
                bpy.ops.render.render(write_still=True)
                img = bpy.data.images.load(tmp_path, check_existing=False)
                img.colorspace_settings.name = "Linear Rec.709"
                px = np.array(img.pixels[:], dtype=np.float64).reshape(H, W, 4)[:, :, :3]
                bpy.data.images.remove(img)
                sh = wy @ px.reshape(-1, 3)
                e_up = bp.irradiance_from_sh(sh, 0.0, 1.0, 0.0)
                e_win = bp.irradiance_from_sh(sh, 0.0, 0.0, -1.0)
                probes.append({"index": n, "grid": [ix, iy, iz], "pos": [x, y, z],
                               "sh": [[round(float(v), 6) for v in row] for row in sh],
                               "irradiance_samples": {"up": [round(float(v), 5) for v in e_up],
                                                      "toward_window": [round(float(v), 5) for v in e_win]}})
                n += 1
                if n % 10 == 0 or n == total:
                    print(f"[v2 probes] {n}/{total} ({time.time()-t_all:.1f}s) last irr up={e_up.round(3)}", flush=True)
    for f in os.listdir(tmp_dir):
        if f.endswith(".exr"):
            os.remove(os.path.join(tmp_dir, f))
    payload = {
        "format": "film001.probes.sh_l2.v2",
        "description": "L2 spherical-harmonic radiance probes baked with Cycles from the v2 real-asset laundry room; Three.js SphericalHarmonics3 basis, Three.js world metres",
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "blender_version": bpy.app.version_string,
        "bake": {"equirect_resolution": [W, H], "samples": args.probe_samples, "denoise": "OPENIMAGEDENOISE/ACCURATE",
                 "bounces": {"max": 8, "diffuse": 4, "glossy": 3, "transmission": 4},
                 "output": "scene-linear radiance (Standard view, exposure 0)", "seed": 7, "garden_tree": "decimated proxy ratio 0.10"},
        "lighting": {"sun_strength": args.sun_strength, "sky_strength": args.sky_strength, "sun_toward": list(rb.SUN_TOWARD)},
        "grid": {"x": PROBE_XS, "y": PROBE_YS, "z": PROBE_ZS, "dims": [len(PROBE_XS), len(PROBE_YS), len(PROBE_ZS)], "total": total},
        "basis": {"type": "real SH, L2, three.js SphericalHarmonics3.getBasisAt order (y-up)",
                  "order": ["Y00", "Y1-1", "Y10", "Y11", "Y2-2", "Y2-1", "Y20", "Y21", "Y22"],
                  "irradiance_convolution": {"A0": math.pi, "A1": 2.0 * math.pi / 3.0, "A2": math.pi / 4.0},
                  "evaluate": "E(n) = sum_lm A_l * sh[lm] * Y_lm(n); diffuse_out = albedo/pi * E(n)"},
        "probes": probes,
    }
    p = os.path.join(out_dir, "probes_sh_l2.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"))
    meta = {"stage": "probes_v2", "version": "v2-real-assets", "timestamp_utc": payload["timestamp_utc"],
            "bytes": os.path.getsize(p), "total": total, "render_seconds": round(time.time() - t_all, 1),
            "equirect_resolution": [W, H], "samples": args.probe_samples, "grid": payload["grid"],
            "garden_tree": "decimated proxy ratio 0.10"}
    with open(os.path.join(out_dir, "probes_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(f"[v2 probes] done {total} probes in {time.time()-t_all:.1f}s -> {p}")


# ----------------------------------------------------------------------------
# shell lightmaps
# ----------------------------------------------------------------------------
def stage_lightmap(args, out):
    out_dir = os.path.join(out, "lightmaps"); os.makedirs(out_dir, exist_ok=True)
    scene, info = rv.build_all_v2(garden_lod=True, **rig(args))
    rb.setup_cycles(scene, width=64, height=64, samples=args.lm_samples, denoise=False,
                    view_transform="Standard", look="None", exposure_ev=0.0)
    scene.cycles.use_adaptive_sampling = False; scene.cycles.use_light_tree = False
    scene.cycles.use_denoising = False
    try:
        scene.render.bake.use_denoising = False
    except Exception:
        pass
    scene.render.bake.margin = 8

    # (the window portal is added by room_v2.build_all_v2 for every stage)
    coll = bpy.data.collections.new("BakeReceivers"); scene.collection.children.link(coll)
    R = rb.ROOM; WX0, WX1 = rb.WINDOW["x_min"], rb.WINDOW["x_max"]; WY0, WY1 = rb.WINDOW["y_min"], rb.WINDOW["y_max"]
    floor_alb = np.array(rv.SURFACE_ALBEDO["floor"], dtype=np.float64)
    wall_alb = np.array(rv.SURFACE_ALBEDO["wall"], dtype=np.float64)
    ceil_alb = np.array(rv.SURFACE_ALBEDO["ceiling"], dtype=np.float64)

    def fuv(x, z):
        return ((x - R["x_min"]) / (R["x_max"] - R["x_min"]), (z - R["z_min"]) / (R["z_max"] - R["z_min"]))
    def buv(x, y):
        return ((x - R["x_min"]) / (R["x_max"] - R["x_min"]), (y - R["y_min"]) / (R["y_max"] - R["y_min"]))
    def suv(z, y):
        return ((z - R["z_min"]) / (R["z_max"] - R["z_min"]), (y - R["y_min"]) / (R["y_max"] - R["y_min"]))
    def quad_xy(x0, x1, y0, y1, z):
        return ([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [buv(x0, y0), buv(x1, y0), buv(x1, y1), buv(x0, y1)])
    def quad_zy(x, z0, z1, y0, y1):
        return ([(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], [suv(z0, y0), suv(z1, y0), suv(z1, y1), suv(z0, y1)])

    specs = []
    y_ = 0.002
    corners = [(R["x_min"], y_, R["z_min"]), (R["x_max"], y_, R["z_min"]), (R["x_max"], y_, R["z_max"]), (R["x_min"], y_, R["z_max"])]
    specs.append({"name": "floor", "quads": [(corners, [fuv(c[0], c[2]) for c in corners])], "size": (512, 640), "albedo": floor_alb, "flip": True,
                  "uv": "u=(x+1.5)/3.0, v=(z+0.6)/3.8 (v toward camera)"})
    corners = [(R["x_min"], 2.598, R["z_min"]), (R["x_max"], 2.598, R["z_min"]), (R["x_max"], 2.598, R["z_max"]), (R["x_min"], 2.598, R["z_max"])]
    specs.append({"name": "ceiling", "quads": [(corners, [fuv(c[0], c[2]) for c in corners])], "size": (384, 480), "albedo": ceil_alb, "flip": False,
                  "uv": "u=(x+1.5)/3.0, v=(z+0.6)/3.8"})
    zf = -0.598
    specs.append({"name": "back_wall", "quads": [quad_xy(R["x_min"], WX0, 0.0, R["y_max"], zf), quad_xy(WX1, R["x_max"], 0.0, R["y_max"], zf),
                                                 quad_xy(WX0, WX1, 0.0, WY0, zf), quad_xy(WX0, WX1, WY1, R["y_max"], zf)],
                  "size": (576, 512), "albedo": wall_alb, "flip": False, "uv": "u=(x+1.5)/3.0, v=y/2.6; window opening excluded"})
    specs.append({"name": "left_wall", "quads": [quad_zy(-1.498, R["z_min"], R["z_max"], 0.0, R["y_max"])], "size": (576, 384), "albedo": wall_alb, "flip": True,
                  "uv": "u=(z+0.6)/3.8, v=y/2.6"})
    specs.append({"name": "right_wall", "quads": [quad_zy(1.498, R["z_min"], R["z_max"], 0.0, R["y_max"])], "size": (576, 384), "albedo": wall_alb, "flip": False,
                  "uv": "u=(z+0.6)/3.8, v=y/2.6"})

    receivers = {}
    for sp in specs:
        w, h = sp["size"]
        img = bpy.data.images.new("lm_" + sp["name"], width=w, height=h, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        mat = bl.receiver_material("lm_receiver_v2_" + sp["name"], sp["albedo"], img)
        obj = bl.make_receiver("receiver_v2_" + sp["name"], sp["quads"], mat, coll, flip=sp["flip"])
        receivers[sp["name"]] = (img, obj, mat)

    meta_maps = {}; t_all = time.time()
    suffix = ("-" + args.tag) if args.tag else ""
    for sp in specs:
        name = sp["name"]; img, obj, mat = receivers[name]
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True); bpy.context.view_layer.objects.active = obj
        mat.node_tree.nodes.active = [n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE"][0]
        t0 = time.time()
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=8, use_clear=True)
        dt = time.time() - t0
        w, h = sp["size"]
        px = np.array(img.pixels[:], dtype=np.float64).reshape(h, w, 4)[:, :, :3]
        # Cycles DIFFUSE direct+indirect bake returns incoming radiance/pi (the receiver
        # Base Color only affects secondary bounces; sun-patch check is channel-neutral).
        # three.js lightMap needs irradiance E, so E = pi * px (no albedo division).
        alb = sp["albedo"]
        E = np.clip(px * math.pi, 0.0, None)
        E = bl.gaussian_blur(E, args.lm_sigma)
        fname = f"lm_{name}{suffix}.hdr"; fpath = os.path.join(out_dir, fname)
        bl.write_hdr(fpath, E, note="v2-" + name)
        meta_maps[name] = {"file": fname, "size": [w, h], "bytes": os.path.getsize(fpath), "bake_seconds": round(dt, 2),
                           "uv": sp["uv"], "receiver_albedo_linear": [round(float(v), 3) for v in alb],
                           "min_E": [round(float(v), 3) for v in E.min(axis=(0, 1))],
                           "mean_E": [round(float(v), 3) for v in E.mean(axis=(0, 1))],
                           "max_E": [round(float(v), 2) for v in E.max(axis=(0, 1))]}
        print(f"[v2 lightmap] {name}: {dt:.1f}s -> {fpath} ({os.path.getsize(fpath)} B) mean_E={E.mean(axis=(0,1)).round(3)} max_E={E.max(axis=(0,1)).round(2)}", flush=True)
        bpy.data.images.remove(img)

    meta = {
        "stage": "lightmaps_v2", "version": "v2-real-assets", "format": "film001.lightmaps.irradiance_hdr.v2",
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "blender_version": bpy.app.version_string,
        "description": "Diffuse GI irradiance E (direct sun+sky + indirect bounces) for the v2 real-asset static shell (terracotta floor, beige plaster walls/ceiling), baked on receiver planes with the texture-mean albedo of each surface; scene-linear Radiance RGBE .hdr per surface",
        "conversion": "E = pi * diffuse_color_bake (Cycles DIFFUSE direct+indirect bake outputs incoming radiance/pi; receiver Base Color only enters secondary bounces; verified by channel-neutral sun patch and plausible E magnitudes). three.js lightMap: material.lightMap=texture, lightMapIntensity ~ 1, channel 0 (calibrate env/sun split against +4.7 EV AgX target)",
        "bake": {"type": "DIFFUSE", "pass_filter": ["DIRECT", "INDIRECT"], "samples": args.lm_samples, "adaptive": False,
                 "denoise": False, "blur_sigma_px": args.lm_sigma, "window_portal": True,
                 "bounces": {"max": 8, "diffuse": 4, "glossy": 3, "transmission": 4},
                 "garden_tree": "decimated proxy ratio 0.10", "output": "scene-linear, Standard view, exposure 0"},
        "lighting": {"sun_strength": args.sun_strength, "sky_strength": args.sky_strength, "sun_toward": list(rb.SUN_TOWARD), "sun_color": list(rb.SUN_COLOR)},
        "notes": [
            "Receiver planes sit 2 mm inside the v2 shell surfaces (real textured shell boxes stay visible as opaque occluders; no sky leak).",
            "Receiver albedo = mean linear albedo of the v2 diffuse texture per surface (terracotta floor [0.074,0.020,0.010], beige walls/ceiling [0.340,0.262,0.188]). Real albedo enters secondary bounces; division recovers true E.",
            "v2 props (cabinet, washer, shelves, bottles, clock, power box, plant, basket, garden) were present during the bake and cast their real shadows/occlusion into the maps.",
            "Not represented in maps: white-tile splashback band (small), window reveal/stucco sill, skirting, front wall. Use lightmap GI + calibrated env/sun or probes for those and for dynamic bodies.",
            "Lightmaps use real-texture surface albedos on receivers for secondary bounces; E is recovered as pi * bake (no albedo division), so dark terracotta albedo does not amplify noise. Maps are blurred sigma 2.5 px from 64 spp.",
        ],
        "surfaces": meta_maps, "total_bake_seconds": round(time.time() - t_all, 1),
    }
    with open(os.path.join(out_dir, "lightmaps_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(f"[v2 lightmap] done in {time.time()-t_all:.1f}s")


def main():
    args = parse_args()
    out = os.path.abspath(args.out_v2)
    os.makedirs(out, exist_ok=True)
    print(f"[v2] stage={args.stage} out={out} sun={args.sun_strength} sky={args.sky_strength} exposure=+{args.exposure} EV")
    t0 = time.time()
    if args.stage in ("targets", "all"):
        stage_targets(args, out)
    if args.stage in ("env", "all"):
        stage_env(args, out)
    if args.stage in ("probes", "all"):
        stage_probes(args, out)
    if args.stage in ("lightmap", "all"):
        stage_lightmap(args, out)
    print(f"[v2] all done in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()

