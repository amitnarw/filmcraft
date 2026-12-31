"""
room_v2.py â€” Film 001 real-asset laundry-room scene builder for Cycles v2 bakes.

Imports the curated CC0 Poly Haven room/garden kit (assets/staging/room) plus the
CC-BY-4.0 normalized hero washer (assets/derived/washer/topfrank-hero.glb), builds
the enclosed rear-left-window room shell with PBR texture sets, and configures the
same Nishita sky + Sun rig and proof cameras as v1 (room_blockout.py).

Coordinates (Three.js film metres, Y up, camera looks toward -Z):
  room x[-1.5,1.5] y[0,2.6] z[-0.6,3.2]; window opening x[-1.45,-0.55] y[0.95,2.05]
  at rear wall z=-0.6 (same as v1 / Set.tsx).
Blender is Z-up; Three(x,y,z) -> Blender(x,-z,y). glTF assets imported by Blender
keep glTF +Z front -> film +Z (front toward camera); exceptions are documented in
ASSET_PLACEMENTS / manifest (washer rotated -90 deg from +X, left-wall picture +90).

All asset normalisation rules are deterministic (measured glTF bbox -> uniform
scale / position), listed in `scene_manifest()` and written to out-v2/.
"""
import bpy
import bmesh
import math
import os
import sys
import json
import time
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import room_blockout as rb  # noqa: E402

LIGHTING_DIR = os.path.dirname(HERE)
BAKE_DIR = os.path.dirname(LIGHTING_DIR)
PROJECT_DIR = os.path.dirname(BAKE_DIR)
ROOM_ASSETS = os.path.join(PROJECT_DIR, "assets", "staging", "room")
WASHER_GLB = os.path.join(PROJECT_DIR, "assets", "derived", "washer", "topfrank-hero.glb")
WASHER_DIFFUSE_TEX = os.path.join(PROJECT_DIR, "assets", "staging", "washer", "sketchfab-downloads", "extracted",
                                  "textures", "WM_End1_diffuse.png")

# v2 calibrated look (real textures are darker than the v1 blockout: beige wall
# mean linear albedo ~0.34 vs 0.8, terracotta floor ~0.07 vs 0.45). Brighter sky
# fill + slightly stronger sun + higher AgX exposure keep the room daylight-open.
V2_SUN_STRENGTH = 4.5
V2_SKY_STRENGTH = 3.5
V2_EXPOSURE_EV = 4.7

# Surface average linear albedo sampled from the 2K diffuse maps (for lightmap
# receivers so E = pi * bake / albedo recovers true irradiance).
SURFACE_ALBEDO = {
    "floor": (0.074, 0.020, 0.010),   # terracotta_floor_tiles mean
    "wall": (0.340, 0.262, 0.188),    # beige_wall_001 mean
    "ceiling": (0.340, 0.262, 0.188), # same beige plaster
    "band": (0.611, 0.566, 0.466),    # long_white_tiles mean (splashback band)
}

_ASSET_LOG = []  # filled during build: role, asset, source, transform, tris, notes


# ----------------------------------------------------------------------------
# texture-set materials (Poly Haven 2K JPG sets)
# ----------------------------------------------------------------------------
def _asset_path(asset_id, filename):
    return os.path.join(ROOM_ASSETS, asset_id, filename)


def tex_material(name, asset_id, repeat, normal_strength=1.0, metallic=0.0,
                 rough_scale=1.0, tint=None, use_roughness_map=True, roughness=0.8,
                 specular=0.5):
    """UV-mapped PBR material from <asset_id>_diff/nor_gl/arm_2k.jpg (CC0 Poly Haven)."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    diff = bpy.data.images.load(_asset_path(asset_id, f"{asset_id}_diff_2k.jpg"), check_existing=True)
    diff.colorspace_settings.name = "sRGB"
    nor = bpy.data.images.load(_asset_path(asset_id, f"{asset_id}_nor_gl_2k.jpg"), check_existing=True)
    nor.colorspace_settings.name = "Non-Color"
    arm = bpy.data.images.load(_asset_path(asset_id, f"{asset_id}_arm_2k.jpg"), check_existing=True)
    arm.colorspace_settings.name = "Non-Color"
    tex_d = nt.nodes.new("ShaderNodeTexImage"); tex_d.image = diff
    tex_n = nt.nodes.new("ShaderNodeTexImage"); tex_n.image = nor
    tex_a = nt.nodes.new("ShaderNodeTexImage"); tex_a.image = arm
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = normal_strength
    sep = nt.nodes.new("ShaderNodeSeparateColor"); sep.mode = "RGB"
    nt.links.new(tex_d.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(tex_n.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], p.inputs["Normal"])
    nt.links.new(tex_a.outputs["Color"], sep.inputs["Color"])
    if use_roughness_map:
        if rough_scale != 1.0:
            mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
            mul.inputs[1].default_value = rough_scale
            nt.links.new(sep.outputs["Green"], mul.inputs[0])
            nt.links.new(mul.outputs[0], p.inputs["Roughness"])
        else:
            nt.links.new(sep.outputs["Green"], p.inputs["Roughness"])
    else:
        p.inputs["Roughness"].default_value = roughness
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Specular IOR Level"].default_value = specular
    if tint is not None and "Base Color" in p.inputs:
        mix = nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 1.0
        mix.inputs[2].default_value = (*tint, 1.0)
        nt.links.new(tex_d.outputs["Color"], mix.inputs[1])
        nt.links.new(mix.outputs["Color"], p.inputs["Base Color"])
    m["source_asset"] = asset_id
    m["source_licence"] = "CC0 1.0 Universal (Poly Haven)"
    return m


def build_materials_v2():
    M = {}
    M["wall"] = tex_material("v2_wall_beige_wall_001", "beige_wall_001", 3.0, normal_strength=0.12,
                             use_roughness_map=False, roughness=0.90, specular=0.20)
    M["ceiling"] = tex_material("v2_ceiling_beige_wall_001", "beige_wall_001", 3.0, normal_strength=0.05,
                                use_roughness_map=False, roughness=0.95, specular=0.12)
    M["floor"] = tex_material("v2_floor_terracotta_floor_tiles", "terracotta_floor_tiles", 2.08, normal_strength=0.8,
                              specular=0.35)
    M["band"] = tex_material("v2_wall_band_long_white_tiles", "long_white_tiles", 1.27, normal_strength=0.5,
                             use_roughness_map=False, roughness=0.32, specular=0.5)
    M["trim"] = tex_material("v2_trim_painted_concrete_02", "painted_concrete_02", 4.0, normal_strength=0.5,
                             use_roughness_map=False, roughness=0.82, specular=0.3)
    M["stucco"] = tex_material("v2_white_stucco", "white_stucco", 1.998, normal_strength=0.5, specular=0.3)
    M["garden_wall"] = tex_material("v2_garden_whitewashed_brick", "whitewashed_brick", 2.0, normal_strength=0.6, specular=0.3)
    M["lawn"] = tex_material("v2_garden_leafy_grass", "leafy_grass", 2.0, normal_strength=1.0, specular=0.3)
    M["window_paint"] = rb.principled("window_frame_paint", "#e9e6dd", 0.45, 0.0)
    M["glass"] = rb.glass_mat("glass_window")
    return M


# ----------------------------------------------------------------------------
# geometry helpers
# ----------------------------------------------------------------------------
def add_box_uv(name, center, size, mat, coll, repeat=1.0, uv_offset=(0.0, 0.0),
               props=None, bevel=0.0, rot_z=0.0):
    """Box in world coords with planar box-projected UVs (u,v in metres/repeat)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    c, s = Vector(center), Vector(size)
    cs, sn = math.cos(rot_z), math.sin(rot_z)
    for v in bm.verts:
        lx, ly, lz = v.co.x * s.x, v.co.y * s.y, v.co.z * s.z
        rx = lx * cs - ly * sn
        ry = lx * sn + ly * cs
        v.co = rb.T((c.x + rx, c.y + ry, c.z + lz))
    bm.normal_update()
    for f in bm.faces:
        n = f.normal
        for loop in f.loops:
            co = loop.vert.co
            if abs(n.z) >= max(abs(n.x), abs(n.y)):
                u, v = co.x, co.y
            elif abs(n.y) >= abs(n.x):
                u, v = co.x, co.z
            else:
                u, v = co.y, co.z
            loop[uv_layer].uv = (u / repeat + uv_offset[0], v / repeat + uv_offset[1])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    if bevel > 0:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(35)
    return rb._finish(obj, mat, coll, props, False)


def add_box_bounds_uv(name, bmin, bmax, mat, coll, repeat=1.0, **kw):
    c = [(bmin[i] + bmax[i]) * 0.5 for i in range(3)]
    s = [abs(bmax[i] - bmin[i]) for i in range(3)]
    return add_box_uv(name, c, s, mat, coll, repeat=repeat, **kw)


def bbox_three(objs):
    """World-space bbox of mesh objects converted to Three coords (x, z_b, -y_b)."""
    bpy.context.view_layer.update()
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    for o in objs:
        if o.type != "MESH":
            continue
        for corner in o.bound_box:
            w = o.matrix_world @ Vector(corner)
            p = (w.x, w.z, -w.y)
            for i in range(3):
                mn[i] = min(mn[i], p[i])
                mx[i] = max(mx[i], p[i])
    return mn, mx


def import_gltf_asset(name, asset_id, coll, pos=(0.0, 0.0, 0.0), rot_z_deg=0.0,
                      scale=1.0, role=None, group="static_dressing", path=None,
                      decimate_ratio=None):
    """Import a glTF, parent under a placed Empty, tag film_role, optionally decimate."""
    src = path or _asset_path(asset_id, f"{asset_id}_2k.gltf")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=src)
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    empty = bpy.data.objects.new("asset_" + name, None)
    empty.empty_display_size = 0.12
    coll.objects.link(empty)
    bpy.context.view_layer.update()
    for r in roots:
        r.parent = empty
        r.matrix_parent_inverse = Matrix.Identity(4)
    empty.location = rb.T(pos)
    empty.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    empty.scale = (scale, scale, scale)
    bpy.context.view_layer.update()
    meshes = []
    for o in new:
        if o.type == "MESH":
            o.name = f"{name}__{o.name.split('.')[0]}"
            o["film_role"] = role or name
            o["film_group"] = group
            o["source_asset"] = asset_id
            meshes.append(o)
    if decimate_ratio is not None:
        for o in meshes:
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            mod = o.modifiers.new("lod_decimate", "DECIMATE")
            mod.ratio = decimate_ratio
            bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.context.view_layer.update()
    tris = sum(len(o.data.polygons) for o in meshes)
    _ASSET_LOG.append({
        "role": role or name, "name": name, "asset_id": asset_id,
        "source": os.path.relpath(src, PROJECT_DIR).replace("\\", "/"),
        "pos_three": [round(v, 3) for v in pos], "rot_z_deg": rot_z_deg, "scale": round(scale, 4),
        "tris_after": tris, "decimate_ratio": decimate_ratio, "group": group,
    })
    print(f"[v2 import] {name}: asset={asset_id} tris={tris} decimate={decimate_ratio} at {pos}")
    return meshes, empty


# ----------------------------------------------------------------------------
# builders
# ----------------------------------------------------------------------------
def build_shell_v2(M, root):
    R = rb.ROOM
    W = rb.WINDOW
    xt, bt = R["wall_t"], R["back_t"]
    coll = rb._collection("RoomShell", root)
    p = {"film_group": "static_shell"}
    rp = 3.0  # beige_wall_001 physical repeat 3.0 m (UV already divided by repeat via repeat arg)

    # floor slab, ceiling slab, side/front walls, rear wall around real opening
    add_box_bounds_uv("shell_floor", (R["x_min"], -0.10, R["z_min"]), (R["x_max"], 0.0, R["z_max"]),
                      M["floor"], coll, repeat=2.08, props={**p, "film_role": "floor"})
    add_box_bounds_uv("shell_ceiling", (R["x_min"], R["y_max"], R["z_min"]), (R["x_max"], R["y_max"] + 0.12, R["z_max"]),
                      M["ceiling"], coll, repeat=rp, props={**p, "film_role": "ceiling"})
    add_box_bounds_uv("shell_wall_left", (R["x_min"] - xt, -0.12, R["z_min"] - bt), (R["x_min"], R["y_max"] + 0.12, R["z_max"] + xt),
                      M["wall"], coll, repeat=rp, props={**p, "film_role": "wall_left"})
    add_box_bounds_uv("shell_wall_right", (R["x_max"], -0.12, R["z_min"] - bt), (R["x_max"] + xt, R["y_max"] + 0.12, R["z_max"] + xt),
                      M["wall"], coll, repeat=rp, props={**p, "film_role": "wall_right"})
    add_box_bounds_uv("shell_wall_front", (R["x_min"] - xt, -0.12, R["z_max"]), (R["x_max"] + xt, R["y_max"] + 0.12, R["z_max"] + xt),
                      M["wall"], coll, repeat=rp, props={**p, "film_role": "wall_front"})
    z0, z1 = R["z_min"] - bt, R["z_min"]
    y0, y1 = -0.12, R["y_max"] + 0.12
    add_box_bounds_uv("shell_wall_back_left", (-1.5 - xt, y0, z0), (W["x_min"], y1, z1),
                      M["wall"], coll, repeat=rp, props={**p, "film_role": "wall_back"})
    add_box_bounds_uv("shell_wall_back_right", (W["x_max"], y0, z0), (1.5 + xt, y1, z1),
                      M["wall"], coll, repeat=rp, props={**p, "film_role": "wall_back"})
    add_box_bounds_uv("shell_wall_back_below", (W["x_min"], y0, z0), (W["x_max"], W["y_min"], z1),
                      M["wall"], coll, repeat=rp, props={**p, "film_role": "wall_back"})
    add_box_bounds_uv("shell_wall_back_above", (W["x_min"], W["y_max"], z0), (W["x_max"], y1, z1),
                      M["wall"], coll, repeat=rp, props={**p, "film_role": "wall_back"})

    # wainscot / splashback band: long_white_tiles above counter height (left wall + back wall strip right of window)
    bp = {**p, "film_role": "wall_band_white_tiles"}
    add_box_bounds_uv("band_left_wall", (R["x_min"], 0.88, R["z_min"]), (R["x_min"] + 0.012, 1.44, 0.16),
                      M["band"], coll, repeat=1.27, props=bp)
    add_box_bounds_uv("band_back_wall_right", (-0.55, 0.88, R["z_min"]), (-0.28, 1.44, R["z_min"] + 0.012),
                      M["band"], coll, repeat=1.27, props=bp)

    # dark skirting painted_concrete_02 (0.09 high, 0.018 proud)
    dp = {**p, "film_role": "baseboard_painted_concrete"}
    add_box_bounds_uv("trim_baseboard_back", (R["x_min"], 0.0, R["z_min"]), (R["x_max"], 0.09, R["z_min"] + 0.018),
                      M["trim"], coll, repeat=4.0, props=dp)
    add_box_bounds_uv("trim_baseboard_left", (R["x_min"], 0.0, R["z_min"]), (R["x_min"] + 0.018, 0.09, R["z_max"]),
                      M["trim"], coll, repeat=4.0, props=dp)
    add_box_bounds_uv("trim_baseboard_right", (R["x_max"] - 0.018, 0.0, R["z_min"]), (R["x_max"], 0.09, R["z_max"]),
                      M["trim"], coll, repeat=4.0, props=dp)

    # window: real rear-left opening 0.9x1.1, white frame/mullions, white_stucco sill + reveal, thin glass
    wc = rb._collection("Window", root)
    cx, cy, wz = W["cx"], W["cy"], W["z"]
    f = M["window_paint"]
    wp = {"film_group": "window", "film_role": "window_frame"}

    def bx(name, dx, dy, dz, ox=0.0, oy=0.0, oz=0.0, role="window_frame", mat=f):
        rb.add_box(name, (cx + ox, cy + oy, wz + oz), (dx, dy, dz), mat, wc,
                   props={"film_group": "window", "film_role": role})

    bx("window_outer_top", 0.98, 0.07, 0.09, 0.0, 0.535, 0.0)
    bx("window_outer_bottom", 0.98, 0.07, 0.09, 0.0, -0.535, 0.0)
    bx("window_outer_jamb_l", 0.07, 1.14, 0.09, -0.455, 0.0, 0.0)
    bx("window_outer_jamb_r", 0.07, 1.14, 0.09, 0.455, 0.0, 0.0)
    for i, oy in enumerate((-0.5, 0.5)):
        bx(f"window_sash_h{i}", 0.86, 0.04, 0.04, 0.0, oy, 0.02)
    for i, ox in enumerate((-0.43, 0.43)):
        bx(f"window_sash_v{i}", 0.04, 1.0, 0.04, ox, 0.0, 0.02)
    bx("window_mullion_v", 0.045, 1.06, 0.05, 0.0, 0.0, 0.01)
    bx("window_mullion_h", 0.90, 0.045, 0.05, 0.0, 0.0, 0.01)
    add_box_uv("window_sill_white_stucco", (cx, 0.922, wz + 0.075), (1.04, 0.05, 0.21),
               M["stucco"], wc, repeat=1.998,
               props={"film_group": "window", "film_role": "window_sill_white_stucco"})
    # white_stucco reveal lining around the opening (sides/top), 0.012 proud of wall
    add_box_uv("window_reveal_left", (W["x_min"] - 0.006, cy, wz - 0.07), (0.014, 1.10, 0.17),
               M["stucco"], wc, repeat=1.998, props={"film_group": "window", "film_role": "window_reveal"})
    add_box_uv("window_reveal_right", (W["x_max"] + 0.006, cy, wz - 0.07), (0.014, 1.10, 0.17),
               M["stucco"], wc, repeat=1.998, props={"film_group": "window", "film_role": "window_reveal"})
    add_box_uv("window_reveal_top", (cx, W["y_max"] + 0.006, wz - 0.07), (0.90, 0.014, 0.17),
               M["stucco"], wc, repeat=1.998, props={"film_group": "window", "film_role": "window_reveal"})
    rb.add_box("window_glass_pane", (cx, cy, wz - 0.022), (0.90, 1.10, 0.006), M["glass"], wc,
               props={"film_group": "window", "film_role": "window_glass"})
    rb.add_box("window_handle", (cx + 0.38, cy - 0.05, wz + 0.05), (0.025, 0.11, 0.025), M["window_paint"], wc,
               props={"film_group": "window", "film_role": "window_handle"})


def build_garden_v2(M, root, garden_lod=False):
    coll = rb._collection("Garden", root)
    p = {"film_group": "garden"}
    add_box_bounds_uv("garden_lawn", (-10.0, -0.16, -18.0), (10.0, -0.10, -0.755),
                      M["lawn"], coll, repeat=2.0, props={**p, "film_role": "garden_ground"})
    add_box_bounds_uv("garden_wall_whitewashed_brick", (-6.0, -0.10, -4.85), (6.0, 1.45, -4.63),
                      M["garden_wall"], coll, repeat=2.0, props={**p, "film_role": "garden_wall"})
    add_box_bounds_uv("garden_wall_cap_white_stucco", (-6.05, 1.45, -4.90), (6.05, 1.52, -4.58),
                      M["stucco"], coll, repeat=1.998, props={**p, "film_role": "garden_wall_cap"})
    # hero tree (full for targets; decimated proxy for probes/env/lightmaps/export)
    import_gltf_asset("garden_tree", "island_tree_02", coll, pos=(-2.30, -0.10, -4.55), rot_z_deg=18.0,
                      scale=1.0, role="garden_tree", group="garden",
                      decimate_ratio=(0.10 if garden_lod else None))
    import_gltf_asset("garden_shrub_row", "shrub_02", coll, pos=(-1.35, 0.26, -3.95), rot_z_deg=0.0,
                      scale=0.50, role="garden_shrub", group="garden")
    import_gltf_asset("garden_celandine", "celandine_01", coll, pos=(-1.10, -0.10, -2.65), rot_z_deg=0.0,
                      scale=1.20, role="garden_celandine", group="garden")
    import_gltf_asset("garden_ferns", "fern_02", coll, pos=(-1.45, -0.10, -1.95), rot_z_deg=0.0,
                      scale=0.78, role="garden_ferns", group="garden")


def build_fixtures_v2(M, root):
    coll = rb._collection("Fixtures", root)
    # --- hero washer: topfrank2013 CC-BY-4.0, 0.85 m tall, normalized (front +X in
    #     Blender import -> rotate -90 deg about vertical to face +Z_three) ---
    washer_meshes, _ = import_gltf_asset("washer_hero", "topfrank2013_washing_machine", coll,
                                         pos=(0.0, 0.0, -0.12), rot_z_deg=-90.0, scale=1.0,
                                         role="washer", group="dynamic_body", path=WASHER_GLB)
    # Clean PBR enamel override: the derived GLB carries the Sketchfab specular-gloss
    # hack (KHR specularColorTexture + IOR 1000) which Cycles reads as a mirror/mottled
    # metal. Use the source diffuse atlas with a white-enamel Principled BSDF instead.
    wm = bpy.data.materials.new("washer_enamel_pbr")
    wm.use_nodes = True
    wnt = wm.node_tree
    wp = wnt.nodes.get("Principled BSDF")
    wimg = bpy.data.images.load(WASHER_DIFFUSE_TEX, check_existing=True)
    wimg.colorspace_settings.name = "sRGB"
    wtex = wnt.nodes.new("ShaderNodeTexImage"); wtex.image = wimg
    wnt.links.new(wtex.outputs["Color"], wp.inputs["Base Color"])
    wp.inputs["Roughness"].default_value = 0.26
    wp.inputs["Metallic"].default_value = 0.02
    wp.inputs["Specular IOR Level"].default_value = 0.5
    wp.inputs["Coat Weight"].default_value = 0.18
    wp.inputs["Coat Roughness"].default_value = 0.18
    wm["source_asset"] = "topfrank2013_washing_machine (diffuse atlas WM_End1_diffuse.png)"
    wm["source_licence"] = "CC-BY-4.0 Francesco Coldesina (topfrank2013)"
    for o in washer_meshes:
        o.data.materials.clear()
        o.data.materials.append(wm)
    # --- painted wooden cabinet under window (scale to 0.86 m tall) ---
    cab_s = 0.86 / 1.181
    import_gltf_asset("sink_cabinet", "painted_wooden_cabinet", coll,
                      pos=(-1.0, 0.0, -0.60 + 0.282 * cab_s), rot_z_deg=0.0, scale=cab_s,
                      role="sink_cabinet", group="static_dressing")
    # --- steel frame shelves right of washer (glTF is 10x; uniform 0.1 -> 2.14 m tall) ---
    import_gltf_asset("steel_shelves", "steel_frame_shelves_01", coll, pos=(0.89, 0.0, -0.349),
                      rot_z_deg=0.0, scale=0.1, role="shelf_unit", group="static_dressing")
    # --- shelf bottles on second-from-top shelf (board top ~1.495 m) ---
    bottle_specs = [
        ("bottle_cleaner_white", "multi_cleaner_bottle", (0.555, 1.50, -0.345), 0.0, "shelf_bottle"),
        ("bottle_gallon", "plastic_bottle_gallon", (0.725, 1.50, -0.34), 0.0, "shelf_bottle"),
        ("bottle_pink_cleaner", "all_purpose_cleaner", (0.925, 1.50, -0.34), 180.0, "shelf_bottle"),
        ("bottle_5l_jug", "multi_cleaner_5_litre", (1.16, 1.50, -0.345), 200.0, "shelf_bottle"),
    ]
    for nm, aid, pos, rz, role in bottle_specs:
        import_gltf_asset(nm, aid, coll, pos=pos, rot_z_deg=rz, scale=1.0, role=role, group="static_dressing")
    # small shelf plant on top shelf (y ~ 2.005)
    import_gltf_asset("shelf_plant_aloe", "potted_plant_04", coll, pos=(0.50, 2.005, -0.43),
                      rot_z_deg=0.0, scale=1.0, role="shelf_plant", group="static_dressing")
    # --- potted plant + watering can on the cabinet top (cabinet top y=0.86) ---
    import_gltf_asset("cabinet_plant", "potted_plant_01", coll, pos=(-0.71, 0.867, -0.36),
                      rot_z_deg=0.0, scale=0.56, role="potted_plant", group="static_dressing")
    import_gltf_asset("cabinet_watering_can", "watering_can_metal_01", coll, pos=(-1.27, 0.861, -0.40),
                      rot_z_deg=15.0, scale=1.0, role="watering_can", group="static_dressing")
    # --- wicker basket on floor between cabinet and washer ---
    import_gltf_asset("floor_wicker_basket", "wicker_basket_02", coll, pos=(-0.68, 0.0, 0.34),
                      rot_z_deg=10.0, scale=1.0, role="laundry_basket", group="static_dressing")
    # --- wall clock above shelving (wall z=-0.6; asset origin = dial centre) ---
    import_gltf_asset("wall_clock", "wall_clock", coll, pos=(0.80, 2.33, -0.60),
                      rot_z_deg=0.0, scale=1.0, role="wall_clock", group="static_dressing")
    # --- hanging picture on left wall (rotate +90 about vertical to face +X) ---
    import_gltf_asset("wall_picture", "hanging_picture_frame_02", coll, pos=(-1.50, 1.66, 0.16),
                      rot_z_deg=90.0, scale=1.0, role="wall_picture", group="static_dressing")
    # --- power box on rear wall between window and shelf unit ---
    import_gltf_asset("power_box", "power_box_01", coll, pos=(-0.04, 1.76, -0.595),
                      rot_z_deg=0.0, scale=1.0, role="power_box", group="static_dressing")


def add_window_portal(scene, root):
    """Cycles light portal at the real window opening (guides sky sampling; not visible / not a light)."""
    pd = bpy.data.lights.new("WindowPortal", "AREA")
    pd.shape = "RECTANGLE"
    pd.size = 0.90
    pd.size_y = 1.10
    pd.cycles.is_portal = True
    portal = bpy.data.objects.new("WindowPortal", pd)
    rb._collection("Lighting", root).objects.link(portal)
    portal.location = rb.T((rb.WINDOW["cx"], rb.WINDOW["cy"], -0.66))
    portal.rotation_mode = "QUATERNION"
    portal.rotation_quaternion = rb.Td((0.0, 0.0, 1.0)).to_track_quat("-Z", "Y")
    return portal


# ----------------------------------------------------------------------------
# scene assembly
# ----------------------------------------------------------------------------
def build_all_v2(garden_lod=False, sun_toward=rb.SUN_TOWARD, sun_strength=V2_SUN_STRENGTH,
                 sun_color=rb.SUN_COLOR, sun_angle_deg=rb.SUN_ANGLE_DEG, sky=None):
    """Reset and build the full v2 real-asset scene. Returns (scene, info)."""
    if sky is None:
        sky = dict(rb.SKY, background_strength=V2_SKY_STRENGTH)
    _ASSET_LOG.clear()
    t0 = time.time()
    scene = rb.reset_scene()
    root = scene.collection
    M = build_materials_v2()
    build_shell_v2(M, root)
    build_garden_v2(M, root, garden_lod=garden_lod)
    build_fixtures_v2(M, root)
    world, sun = rb.build_lighting(scene, root, sun_toward=sun_toward, sun_strength=sun_strength,
                                   sun_color=sun_color, sun_angle_deg=sun_angle_deg, sky=sky)
    add_window_portal(scene, root)  # sampling helper for sky through the 0.9x1.1 m opening
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    tris = sum(len(o.data.polygons) for o in mesh_objs)
    info = {
        "version": "v2-real-assets",
        "garden_lod": bool(garden_lod),
        "build_seconds": round(time.time() - t0, 1),
        "mesh_objects": len(mesh_objs), "triangles": tris,
        "room": rb.ROOM, "window": rb.WINDOW,
        "sun_toward": list(sun_toward), "sun_strength": sun_strength, "sun_color": list(sun_color),
        "sun_angle_deg": sun_angle_deg, "sky": dict(rb.SKY, **(sky or {})),
        "assets": list(_ASSET_LOG),
        "fixed_helpers": [
            "shell boxes (beige_wall_001 walls/ceiling, terracotta floor, long_white_tiles band, painted_concrete_02 skirting) with box-projected UVs",
            "window frame/mullions/sash paint, thin transparent+glossy glass pane, white_stucco sill/reveal",
            "garden lawn (leafy_grass), whitewashed_brick wall + white_stucco cap",
        ],
        "exposure_recommended_target": {"view_transform": "AgX", "look": "AgX - Base Contrast", "exposure_ev": V2_EXPOSURE_EV},
    }
    print(f"[v2] built scene: {len(mesh_objs)} meshes, {tris} tris, {info['build_seconds']}s, garden_lod={garden_lod}")
    return scene, info


def parsed_cameras():
    """v2 proof cameras = v1 hero/closeup/wide_window (same camera.ts-derived poses)."""
    return {k: rb.PROOF_CAMERAS[k] for k in ("hero", "closeup", "wide_window", "high_cheat")}


if __name__ == "__main__":
    # debug: build and print manifest summary
    scene, info = build_all_v2()
    print(json.dumps({k: info[k] for k in ("mesh_objects", "triangles", "build_seconds")}, indent=2))

