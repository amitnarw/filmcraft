"""
bake_lightmap.py â€” diffuse GI lightmaps for the static room shell (floor, ceiling,
back wall, left wall, right wall) baked with Cycles on single-sided receiver planes.

Usage:
  blender.exe -b --factory-startup --python scripts/bake_lightmap.py -- \
      --out-dir out/lightmaps --samples 24

Method
  * The shell mesh pieces are hidden and replaced by receiver planes 2 mm inside
    the real interior surfaces (same window opening on the rear wall).
  * Each receiver carries its surface's real diffuse albedo (Lambertian, spec 0).
    Cycles bakes type=DIFFUSE, pass_filter={DIRECT, INDIRECT} in linear float:
        bake = albedo * E / pi      (E = irradiance, W/m2-equivalent scene units)
  * The map is converted to irradiance for three.js lightMap:
        E = pi * bake / albedo
    (three r178 lights_fragment_maps: irradiance += lightMapTexel.rgb * lightMapIntensity,
     outgoing diffuse = irradiance * albedo/pi). Set material.lightMapIntensity ~ 1.0.
  * Light gaussian blur (sigma 1.0 px) removes bake grain; maps are low-frequency GI.
  * Saved as scene-linear Radiance .hdr (flat RGBE), one file per surface.

Output: <out-dir>/lm_<surface>.hdr + <out-dir>/lightmaps_meta.json
"""
import bpy
import bmesh
import os
import sys
import json
import time
import math
import argparse
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import room_blockout as rb  # noqa: E402


def srgb_lin(hexstr):
    return np.array(rb.srgb(hexstr)[:3], dtype=np.float64)


def write_hdr(path, rgb_bottom_up, note=""):
    """Radiance RGBE with standard RLE scanlines (three.js RGBELoader requires RLE).
    Input rows bottom-up (v=0 first); file is top-down."""
    rgb = np.clip(np.asarray(rgb_bottom_up, dtype=np.float64)[::-1], 0.0, None)
    H, W, _ = rgb.shape
    m = rgb.max(axis=2)
    out = np.zeros((H, W, 4), dtype=np.uint8)
    mask = m > 1e-32
    mant, exp = np.frexp(m[mask])
    scale = mant * 256.0 / m[mask]
    out[mask, 0:3] = np.clip(rgb[mask] * scale[:, None], 0, 255).astype(np.uint8)
    out[mask, 3] = np.clip(exp + 128, 0, 255).astype(np.uint8)
    header = "#?RADIANCE\n# Filmcraft film001 baked lightmap %s\nFORMAT=32-bit_rle_rgbe\n\n" % note
    with open(path, "wb") as f:
        f.write(header.encode("ascii"))
        f.write(("-Y %d +X %d\n" % (H, W)).encode("ascii"))
        for y in range(H):
            scan = out[y]
            f.write(bytes([2, 2, (W >> 8) & 0xFF, W & 0xFF]))
            for c in range(4):
                ch = scan[:, c]
                i = 0
                while i < W:
                    # literal run chunks (<=128); RGBELoader reads count<=128 as literal
                    n = min(128, W - i)
                    f.write(bytes([n]))
                    f.write(ch[i:i + n].tobytes())
                    i += n


def gaussian_blur(rgb, sigma=1.0):
    if sigma <= 0:
        return rgb
    radius = int(math.ceil(sigma * 3))
    xs = np.arange(-radius, radius + 1)
    k = np.exp(-0.5 * (xs / sigma) ** 2)
    k /= k.sum()
    out = rgb.copy()
    for axis in (0, 1):
        pad = [(0, 0)] * out.ndim
        pad[axis] = (radius, radius)
        p = np.pad(out, pad, mode="reflect")
        acc = np.zeros_like(out)
        for i, w in enumerate(k):
            sl = [slice(None)] * out.ndim
            sl[axis] = slice(i, i + out.shape[axis])
            acc += w * p[tuple(sl)]
        out = acc
    return out


def make_receiver(name, quads, mat, coll, flip=False):
    """quads: list of (4 three-space corners, 4 uvs). CCW from interior side; flip reverses winding."""
    verts, uvs, faces = [], [], []
    for corners, quv in quads:
        base = len(verts)
        cs, us = (list(reversed(corners)), list(reversed(quv))) if flip else (corners, quv)
        for c, uv in zip(cs, us):
            verts.append(rb.T(c))
            uvs.append(uv)
        faces.append((base, base + 1, base + 2, base + 3))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uvl.data[li].uv = uvs[vi]
    obj = bpy.data.objects.new(name, me)
    coll.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def receiver_material(name, albedo_lin, img):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (float(albedo_lin[0]), float(albedo_lin[1]), float(albedo_lin[2]), 1.0)
    p.inputs["Roughness"].default_value = 1.0
    p.inputs["Metallic"].default_value = 0.0
    p.inputs["Specular IOR Level"].default_value = 0.0
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.nodes.active = tex
    return m


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="out/lightmaps")
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--sigma", type=float, default=2.5)
    ap.add_argument("--sun-strength", type=float, default=rb.SUN_STRENGTH)
    ap.add_argument("--sky-strength", type=float, default=rb.SKY["background_strength"])
    ap.add_argument("--only", default="", help="comma list of surface names to bake (debug)")
    ap.add_argument("--portal", type=int, default=1, help="Cycles window portal on/off")
    ap.add_argument("--denoise", type=int, default=0, help="OIDN denoise during bake (not effective in 4.5 bake; off)" )
    ap.add_argument("--tag", default="")
    args = ap.parse_args(argv)
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)

    sky = dict(rb.SKY); sky["background_strength"] = args.sky_strength
    scene, info = rb.build_all(sun_strength=args.sun_strength, sky=sky)
    rb.setup_cycles(scene, width=64, height=64, samples=args.samples, denoise=False,
                    view_transform="Standard", look="None", exposure_ev=0.0)
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_light_tree = False
    scene.cycles.use_denoising = bool(args.denoise)
    if args.denoise:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.denoising_prefilter = "ACCURATE"
        scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    try:
        scene.render.bake.use_denoising = bool(args.denoise)
    except Exception:
        pass
    scene.render.bake.margin = 8

    # Cycles light portal at the window opening: guides sky/world sampling through
    # the 0.9 x 1.1 m opening instead of blind BSDF rays, cutting GI noise massively.
    if args.portal:
        pd = bpy.data.lights.new("WindowPortal", "AREA")
        pd.shape = "RECTANGLE"
        pd.size = 0.90
        pd.size_y = 1.10
        pd.cycles.is_portal = True
        portal = bpy.data.objects.new("WindowPortal", pd)
        rb._collection("Lighting", scene.collection).objects.link(portal)
        portal.location = rb.T((rb.WINDOW["cx"], rb.WINDOW["cy"], -0.66))
        portal.rotation_mode = "QUATERNION"
        portal.rotation_quaternion = rb.Td((0.0, 0.0, 1.0)).to_track_quat("-Z", "Y")

    # The original shell meshes STAY visible: they only act as the outer occluder
    # (wall thickness / floor slab / ceiling slab) so sky and sun cannot leak through
    # the zero-thickness receiver planes from outside the room. Receiver planes sit
    # 2 mm inside the interior surface and carry the surface's real diffuse albedo.

    coll = bpy.data.collections.new("BakeReceivers")
    scene.collection.children.link(coll)

    WX0, WX1 = rb.WINDOW["x_min"], rb.WINDOW["x_max"]
    WY0, WY1 = rb.WINDOW["y_min"], rb.WINDOW["y_max"]
    R = rb.ROOM
    y_ = 0.002
    floor_alb = srgb_lin("#b7a996")
    wall_alb = srgb_lin("#e8e0d2")
    ceil_alb = srgb_lin("#ddd5c4")

    specs = []

    def add_spec(name, quads, size, albedo, uv_note):
        specs.append({"name": name, "quads": quads, "size": size, "albedo": albedo, "uv_note": uv_note})

    # --- floor (y=0.002), uv u=(x+1.5)/3, v=(z+0.6)/3.8 ---
    def fuv(x, z):
        return ((x - R["x_min"]) / (R["x_max"] - R["x_min"]), (z - R["z_min"]) / (R["z_max"] - R["z_min"]))
    corners = [(R["x_min"], y_, R["z_min"]), (R["x_max"], y_, R["z_min"]), (R["x_max"], y_, R["z_max"]), (R["x_min"], y_, R["z_max"])]
    add_spec("floor", [(corners, [fuv(*c[::2]) for c in corners])], (512, 640), floor_alb,
             "u=(x+1.5)/3.0, v=(z+0.6)/3.8, v toward camera (receiver winding flipped to face +Y)")
    # --- ceiling (y=2.598) same xz uv ---
    corners = [(R["x_min"], 2.598, R["z_min"]), (R["x_max"], 2.598, R["z_min"]), (R["x_max"], 2.598, R["z_max"]), (R["x_min"], 2.598, R["z_max"])]
    add_spec("ceiling", [(corners, [fuv(*c[::2]) for c in corners])], (384, 480), ceil_alb,
             "u=(x+1.5)/3.0, v=(z+0.6)/3.8")
    # --- back wall z=-0.598 with window hole, uv u=(x+1.5)/3, v=y/2.6 ---
    def buv(x, y):
        return ((x - R["x_min"]) / (R["x_max"] - R["x_min"]), (y - R["y_min"]) / (R["y_max"] - R["y_min"]))
    def quad_xy(x0, x1, y0, y1, z):
        return ([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)],
                [buv(x0, y0), buv(x1, y0), buv(x1, y1), buv(x0, y1)])
    zf = -0.598
    back_quads = [quad_xy(R["x_min"], WX0, 0.0, R["y_max"], zf),
                  quad_xy(WX1, R["x_max"], 0.0, R["y_max"], zf),
                  quad_xy(WX0, WX1, 0.0, WY0, zf),
                  quad_xy(WX0, WX1, WY1, R["y_max"], zf)]
    add_spec("back_wall", back_quads, (576, 512), wall_alb, "u=(x+1.5)/3.0, v=y/2.6; window opening not baked")
    # --- left wall x=-1.498, uv u=(z+0.6)/3.8, v=y/2.6 ---
    def suv(z, y):
        return ((z - R["z_min"]) / (R["z_max"] - R["z_min"]), (y - R["y_min"]) / (R["y_max"] - R["y_min"]))
    def quad_zy(x, z0, z1, y0, y1):
        return ([(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)],
                [suv(z0, y0), suv(z1, y0), suv(z1, y1), suv(z0, y1)])
    add_spec("left_wall", [quad_zy(-1.498, R["z_min"], R["z_max"], 0.0, R["y_max"])], (576, 384), wall_alb,
             "u=(z+0.6)/3.8, v=y/2.6 (receiver winding flipped to face +X)")
    add_spec("right_wall", [quad_zy(1.498, R["z_min"], R["z_max"], 0.0, R["y_max"])], (576, 384), wall_alb,
             "u=(z+0.6)/3.8, v=y/2.6")

    only = [s.strip() for s in args.only.split(",") if s.strip()]
    receivers, images = [], {}
    for sp in specs:
        w, h = sp["size"]
        img = bpy.data.images.new("lm_" + sp["name"], width=w, height=h, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        mat = receiver_material("lm_receiver_" + sp["name"], sp["albedo"], img)
        obj = make_receiver("receiver_" + sp["name"], sp["quads"], mat, coll, flip=sp["name"] in ("floor", "left_wall"))
        receivers.append(obj)
        images[sp["name"]] = (img, obj, mat)

    meta_maps = {}
    t_all = time.time()
    for sp in specs:
        name = sp["name"]
        if only and name not in only:
            continue
        img, obj, mat = images[name]
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        mat.node_tree.nodes.active = [n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE"][0]
        t0 = time.time()
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=8, use_clear=True)
        dt = time.time() - t0
        w, h = sp["size"]
        px = np.array(img.pixels[:], dtype=np.float64).reshape(h, w, 4)[:, :, :3]
        alb = sp["albedo"]
        E = px * (math.pi / alb[None, None, :])
        E = np.clip(E, 0.0, None)
        E = gaussian_blur(E, args.sigma)
        suffix = ("-" + args.tag) if args.tag else ""
        fname = f"lm_{name}{suffix}.hdr"
        fpath = os.path.join(out_dir, fname)
        write_hdr(fpath, E, note=name)
        # preview statistics (linear irradiance values)
        meta_maps[name] = {
            "file": fname, "size": [w, h], "bytes": os.path.getsize(fpath),
            "bake_seconds": round(dt, 2),
            "uv": sp["uv_note"],
            "surface_albedo_srgb_hex": "#%02x%02x%02x" % tuple(int(round(c * 255)) for c in (
                np.where(alb <= 0.0031308, alb * 12.92, 1.055 * np.power(alb, 1 / 2.4) - 0.055))),
            "min_E": [round(float(v), 3) for v in E.min(axis=(0, 1))],
            "mean_E": [round(float(v), 3) for v in E.mean(axis=(0, 1))],
            "max_E": [round(float(v), 3) for v in E.max(axis=(0, 1))],
        }
        print(f"[lightmap] {name}: {dt:.1f}s -> {fpath} ({os.path.getsize(fpath)} bytes) mean_E={E.mean(axis=(0,1)).round(3)} max_E={E.max(axis=(0,1)).round(2)}")

    meta = {
        "stage": "lightmaps",
        "format": "film001.lightmaps.irradiance_hdr.v1",
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "blender_version": bpy.app.version_string,
        "description": "Diffuse GI irradiance E (direct sun+sky + indirect bounces) for the enclosed static shell, baked on receiver planes with real surface albedo; stored as scene-linear Radiance RGBE .hdr, one per surface",
        "conversion": "E = pi * diffuse_color_bake / receiver_albedo; three.js: material.lightMap = texture, material.lightMapIntensity ~ 1.0, lightMap.channel = 0",
        "bake": {"type": "DIFFUSE", "pass_filter": ["DIRECT", "INDIRECT"], "samples": args.samples,
                 "adaptive": False, "denoise": bool(args.denoise), "blur_sigma_px": args.sigma, "window_portal": bool(args.portal),
                 "bounces": {"max": 8, "diffuse": 4, "glossy": 3, "transmission": 4},
                 "output": "scene-linear, Standard view, exposure 0"},
        "lighting": {"sun_strength": args.sun_strength, "sky_strength": args.sky_strength, "sun_toward": list(rb.SUN_TOWARD),
                     "sun_color": list(rb.SUN_COLOR)},
        "notes": [
            "Receiver planes sit 2 mm in front of the real shell interior surfaces and carry the surface's real diffuse albedo; the original shell meshes remain as opaque outer occluders (no sky/sun leak from outside).",
            "Baseboards and window frame were present during bake and cast their real shadows. Window reveal thickness (0.16 m) is present.",
            "Maps are low-frequency diffuse GI only. Direct crisp sun on floor can be omitted when adding the realtime directional sun shadow (avoid double sun). Set lightMapIntensity / environmentIntensity during integration to avoid double counting; recommended: use lightmaps + directional sun for static shell and env-IBL/probes for dynamic bodies.",
            "lightMap UVs are simple planar projections listed per surface; apply them to shell geometry from world positions in the integration pass.",
        ],
        "surfaces": meta_maps,
        "total_bake_seconds": round(time.time() - t_all, 1),
    }
    with open(os.path.join(out_dir, "lightmaps_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(f"[lightmap] done in {time.time()-t_all:.1f}s")


if __name__ == "__main__":
    main()

