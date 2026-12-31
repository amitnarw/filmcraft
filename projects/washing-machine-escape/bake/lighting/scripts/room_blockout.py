"""
room_blockout.py â€” Film 001 laundry-room blockout for Cycles path-tracing bakes.

Shared by bake_targets.py / bake_panorama.py / bake_probes.py / export_blockout.py.
Run inside Blender 4.5 LTS only.

COORDINATE CONVENTION
  All dimensions below are in Three.js film metres (Y up, camera looks toward -Z),
  extracted from projects/washing-machine-escape/src/film/Set.tsx + camera.ts:
    room interior   x[-1.5, 1.5]  y[0, 2.6]  z[-0.6, 3.2]
    window opening  x[-1.45, -0.55] y[0.95, 2.05] in rear wall z=-0.6
                    (0.90 x 1.10 m, centre x=-1.0, y=1.5; matches v4 Set.tsx)
    washer hero     x[-0.30, 0.30] y[0.06, 0.85] z[-0.55, 0.0], door centre (0,0.52,0)
    dryer sibling   same box shifted +0.70 in x
    sink cabinet    x[-1.40, -0.60] y[0.06, 0.90] z[-0.60, -0.10]
    shelf           x[-0.61, 0.85] y=1.48 z[-0.60, -0.36]
  Blender is Z-up. Mapping Three(x,y,z) -> Blender(x, -z, y) is a proper rotation
  (same one glTF export applies), so exported GLB lands back in Three coords.

This is a BLOCKOUT: massing + materials only, hand-built primitives, no copied
v4 prop meshes. Every object is named and tagged with a `film_role` custom
property so the final pipeline can swap in sourced assets one for one.
"""
import bpy
import bmesh
import math
import random
from mathutils import Vector, Quaternion, Matrix, Euler

# ----------------------------------------------------------------------------
# spec constants (Three coords, metres)
# ----------------------------------------------------------------------------
ROOM = {
    "x_min": -1.5, "x_max": 1.5,
    "y_min": 0.0, "y_max": 2.6,
    "z_min": -0.6, "z_max": 3.2,
    "wall_t": 0.12, "back_t": 0.16,
}
WINDOW = {
    "x_min": -1.45, "x_max": -0.55, "y_min": 0.95, "y_max": 2.05,
    "cx": -1.0, "cy": 1.5, "z": -0.6,
}
WASHER = {"cx": 0.0, "y0": 0.06, "y1": 0.85, "z0": -0.55, "z1": 0.0, "w": 0.6}
DRYER = {"cx": 0.7, "y0": 0.06, "y1": 0.85, "z0": -0.55, "z1": 0.0, "w": 0.6}

# Default sun: direction from scene toward the sun (Three coords). High spring
# daylight from back-left (outside the rear wall, left of the window), so the
# window-shaped beam lands on the floor in front of the washer/sink where the
# hero camera actually sees it, with the mullion cross inside the patch.
SUN_TOWARD = (-0.28, 0.788, -0.55)
SUN_STRENGTH = 4.0          # W/m2 (Blender sun lamp 'Strength'); calibrated by target stills
SUN_COLOR = (1.0, 0.96, 0.90)
SUN_ANGLE_DEG = 1.0         # angular diameter of the solar disc (soft-ish penumbra)
SKY = {
    "sky_type": "NISHITA",
    "sun_disc": False,      # sun disc disabled: Sun lamp carries direct light
    "sun_elevation_deg": 52.0,
    "sun_rotation_deg": 140.0,
    "altitude": 0.0, "air_density": 1.0, "dust_density": 1.0, "ozone_density": 1.0,
    "background_strength": 2.5,
}

# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def T(p):
    """Three.js point (x, y, z) -> Blender Vector (x, -z, y)."""
    return Vector((p[0], -p[2], p[1]))


def Td(p):
    """Three.js direction -> Blender direction."""
    return Vector((p[0], -p[2], p[1]))


def srgb(hex_or_str, alpha=1.0):
    """sRGB hex string or (r,g,b) tuple -> linear RGBA tuple."""
    if isinstance(hex_or_str, str):
        h = hex_or_str.lstrip("#")
        r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    else:
        r, g, b = hex_or_str[:3]
        if max(r, g, b) > 1.0:
            r, g, b = r / 255.0, g / 255.0, b / 255.0
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b), alpha)


def _collection(name, parent=None):
    coll = bpy.data.collections.get(name)
    if coll is None:
        coll = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(coll)
    return coll


def _finish(obj, mat, coll, props=None, smooth=False):
    coll.objects.link(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    if smooth and obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True
    for k, v in (props or {}).items():
        obj[k] = v
    return obj


# ----------------------------------------------------------------------------
# materials
# ----------------------------------------------------------------------------
def principled(name, base, rough, metal=0.0, **kw):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = srgb(base) if isinstance(base, str) else (*base, 1.0)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    for k, v in kw.items():
        if k in p.inputs:
            p.inputs[k].default_value = v
    m.diffuse_color = p.inputs["Base Color"].default_value
    return m


def noise_mat(name, col_a, col_b, scale, rough=0.9, detail=4.0, metal=0.0, **kw):
    """Two-tone procedural colour variation (blockout stand-in for sourced textures)."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = detail
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.38
    ramp.color_ramp.elements[0].color = srgb(col_a)
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = srgb(col_b)
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    for k, v in kw.items():
        if k in p.inputs:
            p.inputs[k].default_value = v
    return m


def floor_mat(name="floor_tiles"):
    """Warm square tile grid, ~0.217 m tiles / dark grout (Set.tsx: 4x4 tiles, 6x4.4 repeats over 5.2x3.8)."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0            # stacked square grid, not running bond
    brick.offset_frequency = 1
    brick.squash = 1.0
    brick.inputs["Color1"].default_value = srgb("#c3b4a2")
    brick.inputs["Color2"].default_value = srgb("#a99b8b")
    brick.inputs["Mortar"].default_value = srgb("#35322e")
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.005
    brick.inputs["Mortar Smooth"].default_value = 0.05
    brick.inputs["Bias"].default_value = 0.0
    brick.inputs["Brick Width"].default_value = 0.2167
    brick.inputs["Row Height"].default_value = 0.2167
    # slight roughness change between tile and grout
    mixr = nt.nodes.new("ShaderNodeMapRange")
    mixr.inputs["To Min"].default_value = 0.42
    mixr.inputs["To Max"].default_value = 0.88
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(brick.outputs["Fac"], mixr.inputs["Value"])
    nt.links.new(mixr.outputs["Result"], p.inputs["Roughness"])
    p.inputs["Specular IOR Level"].default_value = 0.5
    return m


def glass_mat(name="glass_window"):
    """Thin window pane: Fresnel-weighted transparent + sharp glossy (no refraction/caustics noise)."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.96, 0.975, 1.0, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    gloss.inputs["Roughness"].default_value = 0.015
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.32
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    add.inputs[1].default_value = 0.04
    nt.links.new(lw.outputs["Facing"], add.inputs[0])
    nt.links.new(add.outputs[0], mix.inputs[0])
    nt.links.new(trans.outputs[0], mix.inputs[1])
    nt.links.new(gloss.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def build_materials():
    M = {}
    # shell
    M["wall"] = principled("wall_paint_warm_white", "#e8e0d2", 0.92, 0.0)
    M["ceiling"] = principled("ceiling_off_white", "#ddd5c4", 0.95, 0.0)
    M["floor"] = floor_mat()
    M["baseboard"] = principled("baseboard_paint", "#d8d0bf", 0.8, 0.0)
    # window
    M["frame"] = principled("window_frame_paint", "#e9e6dd", 0.5, 0.0)
    M["glass"] = glass_mat()
    c = principled("curtain_sheer_cream", "#ece2cc", 1.0, 0.0)
    c.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.42
    M["curtain"] = c
    # appliances
    enamel_kw = {"Coat Weight": 0.35, "Coat Roughness": 0.22, "Specular IOR Level": 0.5}
    M["enamel"] = principled("enamel_washer_white", "#edf0f2", 0.26, 0.04, **enamel_kw)
    M["enamel_dryer"] = principled("enamel_dryer_grey", "#dde3e6", 0.28, 0.04, **enamel_kw)
    M["dark_panel"] = principled("washer_dark_panel", "#22272c", 0.45, 0.25)
    M["black_plastic"] = principled("black_plastic", "#16181a", 0.62, 0.05)
    M["chrome_dark"] = principled("chrome_door_ring", "#9aa1a8", 0.2, 1.0)
    M["brushed"] = principled("brushed_steel", "#b9bec2", 0.32, 1.0)
    M["chrome"] = principled("chrome_faucet", "#d9dde0", 0.12, 1.0)
    M["door_glass"] = principled("washer_door_glass", "#232d31", 0.07, 0.0, **{"Coat Weight": 1.0, "Coat Roughness": 0.05})
    M["rubber"] = principled("rubber_dark", "#1d1f21", 0.9, 0.0)
    # display: tiny emissive accent like the v4 cyan countdown
    d = principled("display_cyan_off_black", "#0a1418", 0.25, 0.0)
    p = d.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = (*srgb("#4fd8f0")[:3], 1.0)
    p.inputs["Emission Strength"].default_value = 0.28
    M["display"] = d
    b = principled("bulb_warm_emissive", "#ffdfae", 0.3, 0.0)
    p = b.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = (*srgb("#ffdfae")[:3], 1.0)
    p.inputs["Emission Strength"].default_value = 3.0
    M["bulb"] = b
    # cabinetry / decor
    M["wood"] = noise_mat("shelf_wood", "#8a6436", "#b18553", 6.0, 0.55, 5.0)
    M["counter_wood"] = noise_mat("counter_wood", "#9b744a", "#c39a68", 4.0, 0.45, 5.0)
    M["counter"] = principled("counter_top_white", "#e6e4de", 0.3, 0.0)
    M["towel_cream"] = principled("towel_cream", "#efe6d3", 0.95, 0.0)
    M["towel_blue"] = principled("towel_blue", "#7d9bbd", 0.95, 0.0)
    M["basin"] = principled("basin_dark_steel", "#4d555c", 0.28, 0.85)
    M["clock_face"] = principled("clock_face_cream", "#efe8d6", 0.85, 0.0)
    M["clock_rim"] = principled("clock_rim_dark_steel", "#30363c", 0.4, 0.6)
    M["frame_wood"] = principled("picture_frame_wood", "#5a4630", 0.6, 0.0)
    M["picture"] = principled("picture_paper_cream", "#efe5cf", 0.9, 0.0)
    M["picture_amber"] = principled("picture_amber_disc", "#d9902c", 0.9, 0.0)
    M["bottle_sage"] = principled("bottle_sage", "#7a9e8f", 0.35, 0.0)
    M["bottle_beige"] = principled("bottle_beige", "#c9b48a", 0.35, 0.0)
    M["bottle_blue"] = principled("bottle_blue", "#5f7f9e", 0.35, 0.0)
    M["bottle_grey"] = principled("bottle_grey", "#a3a38f", 0.4, 0.0)
    M["bottle_cap"] = principled("bottle_cap_dark", "#2b3a34", 0.5, 0.0)
    M["terracotta"] = principled("terracotta", "#a85f3f", 0.85, 0.0)
    M["lamp_shade"] = principled("pendant_shade_slate", "#31404a", 0.45, 0.35)
    # garden
    M["lawn"] = noise_mat("garden_lawn_grass", "#3f5a2a", "#6a8a45", 2.2, 0.95, 5.0)
    M["gravel"] = noise_mat("garden_gravel_path", "#a99c82", "#d3c6a8", 14.0, 0.92, 4.0)
    M["hedge"] = noise_mat("garden_hedge_foliage", "#2f4a20", "#5f7f45", 7.0, 0.9, 6.0)
    M["canopy_a"] = noise_mat("garden_tree_canopy_a", "#355026", "#6d8f4c", 4.5, 0.9, 6.0)
    M["canopy_b"] = noise_mat("garden_tree_canopy_b", "#3d5a28", "#7a9a52", 5.5, 0.9, 6.0)
    M["bark"] = noise_mat("garden_tree_bark", "#3b2c1d", "#7a6046", 9.0, 0.9, 5.0)
    M["fence_a"] = noise_mat("garden_fence_wood_a", "#7c6b55", "#b09c80", 9.0, 0.9, 5.0)
    M["fence_b"] = noise_mat("garden_fence_wood_b", "#8a7a63", "#bfae91", 11.0, 0.9, 5.0)
    return M


# ----------------------------------------------------------------------------
# geometry builders
# ----------------------------------------------------------------------------
def add_box(name, center, size, mat, coll, rot_z=0.0, bevel=0.0, bevel_segs=2,
            props=None, smooth=False):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    c, s = Vector(center), Vector(size)
    cs, sn = math.cos(rot_z), math.sin(rot_z)
    for v in bm.verts:
        lx, ly, lz = v.co.x * s.x, v.co.y * s.y, v.co.z * s.z
        rx = lx * cs - ly * sn
        ry = lx * sn + ly * cs
        v.co = T((c.x + rx, c.y + ry, c.z + lz))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    if bevel > 0:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = bevel_segs
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(35)
    return _finish(obj, mat, coll, props, smooth)


def add_box_bounds(name, bmin, bmax, mat, coll, **kw):
    c = [(bmin[i] + bmax[i]) * 0.5 for i in range(3)]
    s = [abs(bmax[i] - bmin[i]) for i in range(3)]
    return add_box(name, c, s, mat, coll, **kw)


def add_cylinder(name, center, radius, depth, mat, coll, axis="y", r_top=None,
                 segments=24, props=None, smooth=True):
    """Three-axis cylinder/cone. axis: 'x'|'y'|'z' of the Three frame."""
    bm = bmesh.new()
    r1 = radius
    r2 = radius if r_top is None else r_top
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments,
                          radius1=r1, radius2=r2, depth=depth)
    if axis == "z":
        rot = Matrix.Rotation(math.pi / 2, 3, "X")      # Blender Z -> -Y = Three +Z
    elif axis == "x":
        rot = Matrix.Rotation(math.pi / 2, 3, "Y")      # Blender Z -> +X = Three +X
    else:
        rot = Matrix.Identity(3)                        # Blender Z = Three +Y
    ct = T(center)
    for v in bm.verts:
        v.co = rot @ v.co + ct
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    return _finish(obj, mat, coll, props, smooth)


def add_ellipsoid(name, center, radii, mat, coll, subdiv=3, noise_amp=0.0, noise_seed=0.0,
                  noise_freq=1.0, props=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    ct = T(center)
    for v in bm.verts:
        d = v.co.normalized()
        if noise_amp > 0:
            f = 1.0 + noise_amp * (
                math.sin(d.x * 5.1 * noise_freq + noise_seed) * 0.5
                + math.sin(d.y * 6.3 * noise_freq - noise_seed * 1.7) * 0.3
                + math.sin(d.z * 4.2 * noise_freq + noise_seed * 2.3) * 0.35
                + math.sin((d.x + d.y) * 9.0 * noise_freq - noise_seed) * 0.18
            )
        else:
            f = 1.0
        p = (ct.x + d.x * radii[0] * f, ct.y + d.z * radii[2] * f, ct.z + d.y * radii[1] * f)
        v.co = Vector(p)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    return _finish(obj, mat, coll, props, smooth=True)


def add_torus(name, center, major, minor, mat, coll, facing="z", props=None):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major, minor_radius=minor, major_segments=48, minor_segments=12,
        location=T(center), rotation=(math.pi / 2, 0, 0) if facing == "z" else (0, 0, 0))
    obj = bpy.context.object
    obj.name = name
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    return _finish(obj, mat, coll, props, smooth=True)


def add_grid_sheet(name, center_x, z_base, width, y0, y1, mat, coll, phase, cols=12, rows=3,
                   ripple=0.02, props=None):
    """Wavy sheer curtain panel in the Three XY plane at z ~ z_base."""
    verts, faces = [], []
    for j in range(rows + 1):
        fy = j / rows
        y = y0 + (y1 - y0) * fy
        for i in range(cols + 1):
            fx = i / cols
            x = center_x - width / 2 + width * fx
            z = z_base + ripple * math.sin(fx * math.pi * 2 * 2.5 + phase) * (1.0 - 0.25 * abs(fy - 0.5))
            verts.append(T((x, y, z)))
    for j in range(rows):
        for i in range(cols):
            a = j * (cols + 1) + i
            faces.append((a, a + 1, a + cols + 2, a + cols + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    obj = bpy.data.objects.new(name, me)
    # solidify so the sheer has a hint of body; modifiers export into glb
    mod = obj.modifiers.new("solidify", "SOLIDIFY")
    mod.thickness = 0.004
    return _finish(obj, mat, coll, props, smooth=True)


# ----------------------------------------------------------------------------
# scene assembly
# ----------------------------------------------------------------------------
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    return scene


def build_shell(M, root):
    R = ROOM
    xt = R["wall_t"]
    bt = R["back_t"]
    W = WINDOW
    coll = _collection("RoomShell", root)
    p = {"film_group": "static_shell"}

    # floor slab (top face at y=0), ceiling slab (bottom face at y=2.6)
    add_box_bounds("shell_floor", (R["x_min"], -0.10, R["z_min"]), (R["x_max"], 0.0, R["z_max"]),
                   M["floor"], coll, props={**p, "film_role": "floor"})
    add_box_bounds("shell_ceiling", (R["x_min"], R["y_max"], R["z_min"]), (R["x_max"], R["y_max"] + 0.12, R["z_max"]),
                   M["ceiling"], coll, props={**p, "film_role": "ceiling"})
    # side walls (full depth to enclose the camera side for physical GI)
    add_box_bounds("shell_wall_left", (R["x_min"] - xt, -0.12, R["z_min"] - bt), (R["x_min"], R["y_max"] + 0.12, R["z_max"] + xt),
                   M["wall"], coll, props={**p, "film_role": "wall_left"})
    add_box_bounds("shell_wall_right", (R["x_max"], -0.12, R["z_min"] - bt), (R["x_max"] + xt, R["y_max"] + 0.12, R["z_max"] + xt),
                   M["wall"], coll, props={**p, "film_role": "wall_right"})
    # front wall behind the cameras (never on camera; closes the room)
    add_box_bounds("shell_wall_front", (R["x_min"] - xt, -0.12, R["z_max"]), (R["x_max"] + xt, R["y_max"] + 0.12, R["z_max"] + xt),
                   M["wall"], coll, props={**p, "film_role": "wall_front"})
    # rear wall, four boxes around the real window opening
    z0, z1 = R["z_min"] - bt, R["z_min"]
    y0, y1 = -0.12, R["y_max"] + 0.12
    add_box_bounds("shell_wall_back_left", (-1.5 - xt, y0, z0), (W["x_min"], y1, z1),
                   M["wall"], coll, props={**p, "film_role": "wall_back"})
    add_box_bounds("shell_wall_back_right", (W["x_max"], y0, z0), (1.5 + xt, y1, z1),
                   M["wall"], coll, props={**p, "film_role": "wall_back"})
    add_box_bounds("shell_wall_back_below", (W["x_min"], y0, z0), (W["x_max"], W["y_min"], z1),
                   M["wall"], coll, props={**p, "film_role": "wall_back"})
    add_box_bounds("shell_wall_back_above", (W["x_min"], W["y_max"], z0), (W["x_max"], y1, z1),
                   M["wall"], coll, props={**p, "film_role": "wall_back"})

    # baseboards (Set.tsx: 0.1 high, 0.018 proud)
    add_box_bounds("trim_baseboard_back", (R["x_min"], 0.0, R["z_min"]), (R["x_max"], 0.10, R["z_min"] + 0.018),
                   M["baseboard"], coll, props={**p, "film_role": "baseboard"})
    add_box_bounds("trim_baseboard_left", (R["x_min"], 0.0, R["z_min"]), (R["x_min"] + 0.018, 0.10, R["z_max"]),
                   M["baseboard"], coll, props={**p, "film_role": "baseboard"})
    add_box_bounds("trim_baseboard_right", (R["x_max"] - 0.018, 0.0, R["z_min"]), (R["x_max"], 0.10, R["z_max"]),
                   M["baseboard"], coll, props={**p, "film_role": "baseboard"})


def build_window(M, root):
    W = WINDOW
    cx, cy, wz = W["cx"], W["cy"], W["z"]
    coll = _collection("Window", root)
    f = M["frame"]
    p = {"film_group": "window", "film_role": "window_frame"}

    def bx(name, dx, dy, dz, ox=0.0, oy=0.0, oz=0.0, role="window_frame"):
        # offsets relative to window centre in Three coords (x, y, z)
        add_box(name, (cx + ox, cy + oy, wz + oz), (dx, dy, dz), f, coll,
                props={**p, "film_role": role})

    # sill, outer frame, sash, mullions â€” dimensions copied from Set.tsx lines 1875-1905
    bx("window_sill", 1.02, 0.045, 0.17, 0.0, -0.575, 0.07, role="window_sill")
    bx("window_outer_top", 0.98, 0.07, 0.09, 0.0, 0.535, 0.0)
    bx("window_outer_bottom", 0.98, 0.07, 0.09, 0.0, -0.535, 0.0)
    bx("window_outer_jamb_l", 0.07, 1.14, 0.09, -0.455, 0.0, 0.0)
    bx("window_outer_jamb_r", 0.07, 1.14, 0.09, 0.455, 0.0, 0.0)
    for i, oy in enumerate((-0.5, 0.5)):
        bx(f"window_sash_h{i}", 0.86, 0.04, 0.04, 0.0, oy, 0.02)
    for i, ox in enumerate((-0.43, 0.43)):
        bx(f"window_sash_v{i}", 0.04, 1.0, 0.04, ox, 0.0, 0.02)
    # center mullions (the ones that throw the cross pattern)
    bx("window_mullion_v", 0.045, 1.06, 0.05, 0.0, 0.0, 0.01)
    bx("window_mullion_h", 0.90, 0.045, 0.05, 0.0, 0.0, 0.01)
    # glass pane: thin, set just outside the mullions (Set local z=-0.02)
    add_box("window_glass_pane", (cx, cy, wz - 0.022), (0.90, 1.10, 0.006), M["glass"], coll,
            props={"film_group": "window", "film_role": "window_glass"})
    # handle
    add_box("window_handle", (cx + 0.38, cy - 0.05, wz + 0.05), (0.025, 0.11, 0.025), M["brushed"], coll,
            props={"film_group": "window", "film_role": "window_handle"})
    # curtain rod + finials + sheer panels
    add_cylinder("curtain_rod", (cx, 2.14, -0.50), 0.012, 1.30, M["brushed"], coll, axis="x",
                 props={"film_group": "window", "film_role": "curtain_rod"})
    for i, ox in enumerate((-0.66, 0.66)):
        add_ellipsoid(f"curtain_finial_{i}", (cx + ox, 2.14, -0.50), (0.026, 0.026, 0.026),
                      M["brushed"], coll, subdiv=2, props={"film_group": "window", "film_role": "curtain_rod"})
    add_grid_sheet("curtain_left", -1.36, -0.47, 0.18, 0.98, 2.06, M["curtain"], coll, phase=0.7,
                   props={"film_group": "window", "film_role": "curtain_sheer"})
    add_grid_sheet("curtain_right", -0.64, -0.47, 0.16, 0.98, 2.06, M["curtain"], coll, phase=2.4,
                   props={"film_group": "window", "film_role": "curtain_sheer"})


def build_garden(M, root):
    coll = _collection("Garden", root)
    p = {"film_group": "garden"}
    # exterior lawn (top at y=-0.10) + gravel path under the window
    add_box_bounds("garden_lawn", (-10.0, -0.16, -18.0), (10.0, -0.10, -0.755),
                   M["lawn"], coll, props={**p, "film_role": "garden_ground"})
    add_box_bounds("garden_gravel_path", (-1.36, -0.105, -3.9), (-0.66, -0.085, -0.76),
                   M["gravel"], coll, props={**p, "film_role": "garden_path"})
    # fence: 30 weathered pales + rails at z=-4.3 (Set.tsx lines 1765-1768, 1955-1966)
    rng = random.Random(555)
    for i in range(30):
        x = -3.4 + i * 0.19
        h = 1.4 + rng.random() * 0.14
        add_box(f"garden_fence_pale_{i:02d}", (x, -0.10 + h / 2, -4.30), (0.10, h, 0.025),
                M["fence_a"] if i % 3 else M["fence_b"], coll, props={**p, "film_role": "garden_fence"})
    for y in (0.55, 1.25):
        add_box(f"garden_fence_rail_{y:.2f}", (-0.7, y, -4.33), (5.8, 0.09, 0.03), M["fence_b"], coll,
                props={**p, "film_role": "garden_fence"})
    # clipped hedge at z=-3.55
    add_box("garden_hedge", (-0.6, 0.64, -3.55), (5.4, 0.90, 0.55), M["hedge"], coll, bevel=0.17, bevel_segs=3,
            props={**p, "film_role": "garden_hedge"})
    # tree at x=-2.3, z=-3.4 (trunk, 3 limbs, 5 canopy blobs; Set.tsx canopyCentres)
    tx, tz, ty = -2.3, -3.4, -0.10
    add_cylinder("garden_tree_trunk", (tx, ty + 1.25, tz), 0.16, 2.55, M["bark"], coll, axis="y",
                 r_top=0.09, segments=14, props={**p, "film_role": "garden_tree_trunk"})
    limbs = [((tx, ty + 2.55, tz), (0.12, 2.5, 0.08)), ((tx - 0.4, ty + 2.35, tz), (0.07, 1.2, 0.30)),
             ((tx + 0.38, ty + 2.45, tz + 0.05), (0.07, 1.2, -0.34))]
    for i, ((lx, ly, lz), (dsx, dsy, dsz)) in enumerate(limbs):
        # angled limb via cylinder along Y rotated about Three Z (converted to Blender)
        obj = add_cylinder(f"garden_tree_limb_{i}", (0, 0, 0), 0.055, dsy, M["bark"], coll, axis="y",
                           r_top=0.025, segments=10, props={**p, "film_role": "garden_tree_trunk"})
        # move origin from world 0 to limb base then rotate about Three Z / X
        obj.matrix_world = (
            Matrix.Translation(T((lx, ly, lz)))
            @ Matrix.Rotation(math.radians(35 if i else 5), 4, "Y")   # around Blender Y = -Three Z
            @ Matrix.Translation(Vector((0, 0, dsy * 0.5)))
        )
    canopy = [((-0.75, 3.0, -3.40), 1.15, 0.0), ((0.65, 3.2, -3.25), 1.30, 1.7),
              ((0.10, 3.55, -3.60), 1.05, 3.1), ((-0.20, 2.85, -3.10), 0.90, 4.4),
              ((0.35, 2.95, -3.75), 0.85, 5.6)]
    for i, ((ox, oy, oz), s, seed) in enumerate(canopy):
        add_ellipsoid(f"garden_tree_canopy_{i}", (tx + ox, oy, tz + (oz + 3.4)),
                      (0.70 * s, 0.56 * s, 0.70 * s), M["canopy_a"] if i % 2 == 0 else M["canopy_b"],
                      coll, subdiv=3, noise_amp=0.16, noise_seed=seed, noise_freq=1.3,
                      props={**p, "film_role": "garden_tree_canopy"})
    # low shrubs just outside the window (Set.tsx 2020-2029)
    for i, (sx, sz, r) in enumerate(((-1.35, -1.15, 0.34), (-1.0, -1.27, 0.40), (-0.65, -1.15, 0.34))):
        add_ellipsoid(f"garden_shrub_{i}", (sx, 0.36, sz), (r, r * 0.70, r * 0.9),
                      M["hedge"], coll, subdiv=3, noise_amp=0.24, noise_seed=seed_i(i),
                      noise_freq=1.8, props={**p, "film_role": "garden_shrub"})


def seed_i(i):
    return (1.3, 4.1, 7.7)[i % 3]


def build_appliances(M, root):
    coll = _collection("Appliances", root)
    # ---- washer hero ----
    W = WASHER
    yc = 0.5 * (W["y0"] + 0.06 + W["y1"])
    body_y0, body_y1 = 0.06, W["y1"]
    zc = 0.5 * (W["z0"] + W["z1"])
    depth = W["z1"] - W["z0"]
    p = {"film_group": "dynamic_body", "film_role": "washer"}
    add_box("washer_body", (W["cx"], 0.5 * (body_y0 + body_y1), zc), (W["w"], body_y1 - body_y0, depth - 0.025),
            M["enamel"], coll, bevel=0.02, bevel_segs=3, props={**p, "film_role": "washer_body"})
    # front face plate (rounded look via bevel)
    add_box("washer_front", (W["cx"], 0.5 * (body_y0 + body_y1), -0.0125),
            (W["w"] - 0.04, body_y1 - body_y0 - 0.03, 0.025), M["enamel"], coll, bevel=0.012,
            props={**p, "film_role": "washer_front"})
    for i, (fx, fz) in enumerate(((-0.24, -0.06), (0.24, -0.06), (-0.24, -0.49), (0.24, -0.49))):
        add_cylinder(f"washer_foot_{i}", (fx, 0.03, fz), 0.022, 0.06, M["rubber"], coll, axis="y",
                     segments=14, props={**p, "film_role": "washer_foot"})
    # door: dark glass disc + chrome ring at centre (0, 0.52, 0)
    add_cylinder("washer_door_glass", (0.0, 0.52, 0.004), 0.185, 0.010, M["door_glass"], coll, axis="z",
                 segments=48, props={**p, "film_role": "washer_door"})
    add_torus("washer_door_ring", (0.0, 0.52, 0.012), 0.205, 0.026, M["chrome_dark"], coll, facing="z",
              props={**p, "film_role": "washer_door"})
    # control strip, display, knob
    add_box("washer_control_strip", (0.0, 0.7825, 0.006), (0.6, 0.135, 0.022), M["dark_panel"], coll,
            bevel=0.004, props={**p, "film_role": "washer_control"})
    add_box("washer_display", (0.03, 0.80, 0.019), (0.16, 0.062, 0.003), M["display"], coll,
            props={**p, "film_role": "washer_display"})
    add_box("washer_drawer", (-0.19, 0.7825, 0.020), (0.185, 0.10, 0.012), M["brushed"], coll,
            props={**p, "film_role": "washer_control"})
    add_cylinder("washer_knob", (0.21, 0.7825, 0.024), 0.03, 0.024, M["chrome_dark"], coll, axis="z",
                 segments=24, props={**p, "film_role": "washer_control"})
    add_box("washer_kick_plate", (0.0, 0.11, 0.006), (0.56, 0.10, 0.014), M["enamel_dryer"], coll,
            props={**p, "film_role": "washer_kick"})
    # ---- dryer sibling at +0.70 ----
    D = DRYER
    q = {"film_group": "static_dressing", "film_role": "dryer"}
    add_box("dryer_body", (D["cx"], 0.5 * (body_y0 + body_y1), zc), (D["w"], body_y1 - body_y0, depth),
            M["enamel_dryer"], coll, bevel=0.02, bevel_segs=3, props={**q, "film_role": "dryer_body"})
    add_cylinder("dryer_door", (D["cx"], 0.52, 0.004), 0.20, 0.02, M["dark_panel"], coll, axis="z",
                 segments=44, props={**q, "film_role": "dryer_door"})
    add_torus("dryer_door_ring", (D["cx"], 0.52, 0.017), 0.20, 0.014, M["brushed"], coll, facing="z",
              props={**q, "film_role": "dryer_door"})
    add_torus("dryer_door_glass_ring", (D["cx"], 0.52, 0.018), 0.15, 0.011, M["chrome_dark"], coll, facing="z",
              props={**q, "film_role": "dryer_door"})
    add_cylinder("dryer_door_hub", (D["cx"], 0.52, 0.019), 0.05, 0.01, M["brushed"], coll, axis="z",
                 segments=20, props={**q, "film_role": "dryer_door"})
    add_box("dryer_control_strip", (D["cx"], 0.78, 0.009), (0.6, 0.13, 0.02), M["dark_panel"], coll,
            bevel=0.004, props={**q, "film_role": "dryer_control"})
    add_cylinder("dryer_knob", (D["cx"] + 0.22, 0.78, 0.024), 0.028, 0.03, M["chrome_dark"], coll, axis="z",
                 segments=20, props={**q, "film_role": "dryer_control"})
    for i, (fx, fz) in enumerate(((-0.24, -0.06), (0.24, -0.06), (-0.24, -0.49), (0.24, -0.49))):
        add_cylinder(f"dryer_foot_{i}", (D["cx"] + fx, 0.03, fz), 0.022, 0.06, M["rubber"], coll, axis="y",
                     segments=14, props={**q, "film_role": "dryer_foot"})


def build_sink_and_decor(M, root):
    coll = _collection("Fixtures", root)
    p = {"film_group": "static_dressing", "film_role": "sink_cabinet"}
    # utility sink under the window: cabinet x[-1.4,-0.6], y[0.06,0.86], z[-0.60,-0.10]
    add_box("sink_cabinet", (-1.0, 0.46, -0.35), (0.80, 0.80, 0.50), M["enamel_dryer"], coll,
            bevel=0.015, bevel_segs=2, props=p)
    add_box("sink_kick", (-1.0, 0.045, -0.10), (0.74, 0.09, 0.02), M["black_plastic"], coll,
            props={**p, "film_role": "sink_kick"})
    for i, dx in enumerate((-0.195, 0.195)):
        add_box(f"sink_door_{i}", (-1.0 + dx, 0.48, -0.093), (0.36, 0.62, 0.018), M["enamel"], coll,
                bevel=0.008, props={**p, "film_role": "sink_door"})
    add_cylinder("sink_handle_l", (-1.0 - 0.07, 0.73, -0.078), 0.008, 0.11, M["chrome"], coll, axis="x",
                 segments=12, props={**p, "film_role": "sink_handle"})
    add_cylinder("sink_handle_r", (-1.0 + 0.07, 0.73, -0.078), 0.008, 0.11, M["chrome"], coll, axis="x",
                 segments=12, props={**p, "film_role": "sink_handle"})
    # wood counter top (Set y=0.88, 0.04 thick, x width 0.86, z depth 0.54)
    add_box("sink_counter", (-1.0, 0.90, -0.33), (0.86, 0.04, 0.54), M["counter_wood"], coll,
            bevel=0.01, props={**p, "film_role": "sink_counter"})
    # basin rim + dark interior + chrome ring (vessel-sink simplification)
    add_cylinder("sink_basin", (-1.0, 0.945, -0.34), 0.175, 0.09, M["basin"], coll, axis="y",
                 r_top=0.19, segments=36, props={**p, "film_role": "sink_basin"})
    add_torus("sink_basin_ring", (-1.0, 0.925, -0.34), 0.195, 0.014, M["chrome"], coll, facing="y",
              props={**p, "film_role": "sink_basin"})
    # faucet: riser + horizontal arm + spout
    add_cylinder("faucet_riser", (-1.0, 1.045, -0.56), 0.015, 0.30, M["chrome"], coll, axis="y",
                 segments=16, props={**p, "film_role": "sink_faucet"})
    add_cylinder("faucet_arm", (-1.0, 1.185, -0.44), 0.013, 0.26, M["chrome"], coll, axis="z",
                 segments=14, props={**p, "film_role": "sink_faucet"})
    add_cylinder("faucet_spout", (-1.0, 1.155, -0.315), 0.014, 0.07, M["chrome"], coll, axis="y",
                 segments=14, props={**p, "film_role": "sink_faucet"})
    add_torus("faucet_elbow", (-1.0, 1.185, -0.56), 0.03, 0.013, M["chrome"], coll, facing="x",
              props={**p, "film_role": "sink_faucet"})
    # soap dispenser + cup + hanging towel on cabinet front
    add_cylinder("sink_soap_bottle", (-1.3, 0.975, -0.20), 0.03, 0.11, M["terracotta"], coll, axis="y",
                 segments=16, props={**p, "film_role": "sink_prop"})
    add_cylinder("sink_soap_pump", (-1.3, 1.045, -0.20), 0.009, 0.04, M["black_plastic"], coll, axis="y",
                 segments=10, props={**p, "film_role": "sink_prop"})
    add_cylinder("sink_cup", (-0.66, 0.975, -0.44), 0.035, 0.09, M["towel_cream"], coll, axis="y",
                 segments=16, props={**p, "film_role": "sink_prop"})
    add_box("sink_towel", (-1.22, 0.58, -0.072), (0.26, 0.40, 0.018), M["towel_blue"], coll,
            props={**p, "film_role": "sink_towel"})
    # shelf above washer (Set.tsx 2245): x[-0.61,0.85], y[1.465,1.495], z[-0.60,-0.36]
    add_box("shelf_board", (0.12, 1.48, -0.48), (1.46, 0.03, 0.24), M["wood"], coll, bevel=0.005,
            props={**p, "film_role": "shelf"})
    for i, sx in enumerate((-0.45, 0.69)):
        add_box(f"shelf_bracket_wall_{i}", (sx, 1.375, -0.59), (0.035, 0.20, 0.015), M["clock_rim"], coll,
                props={**p, "film_role": "shelf_bracket"})
        add_box(f"shelf_bracket_arm_{i}", (sx, 1.458, -0.50), (0.035, 0.015, 0.20), M["clock_rim"], coll,
                props={**p, "film_role": "shelf_bracket"})
    # bottles on shelf (Set.tsx bottles array)
    bottles = [(-0.42, 0.22, 0.038, "bottle_sage"), (-0.27, 0.17, 0.045, "bottle_beige"),
               (-0.10, 0.25, 0.033, "bottle_blue"), (0.08, 0.15, 0.050, "bottle_grey")]
    for i, (bx, h, r, mk) in enumerate(bottles):
        add_cylinder(f"shelf_bottle_{i}", (bx, 1.495 + h / 2, -0.48), r, h, M[mk], coll, axis="y",
                     r_top=r * 0.82, segments=18, props={**p, "film_role": "shelf_bottle"})
        add_cylinder(f"shelf_bottle_cap_{i}", (bx, 1.495 + h + 0.018, -0.48), r * 0.55, 0.036, M["bottle_cap"], coll,
                     axis="y", segments=14, props={**p, "film_role": "shelf_bottle"})
    for i, mk in enumerate(("towel_cream", "towel_blue", "towel_cream")):
        add_box(f"shelf_towel_{i}", (0.50, 1.495 + 0.025 + i * 0.05, -0.48), (0.27, 0.048, 0.20),
                M[mk], coll, rot_z=0.06 if i % 2 == 0 else -0.05, bevel=0.02, bevel_segs=2,
                props={**p, "film_role": "shelf_towel"})
    # small potted plant at shelf end
    add_cylinder("shelf_pot", (0.76, 1.525, -0.48), 0.038, 0.06, M["terracotta"], coll, axis="y",
                 r_top=0.03, segments=14, props={**p, "film_role": "shelf_plant"})
    add_ellipsoid("shelf_plant_leaf_a", (0.76, 1.59, -0.48), (0.075, 0.06, 0.07), M["canopy_a"], coll,
                  subdiv=2, noise_amp=0.3, noise_seed=2.1, noise_freq=2.0, props={**p, "film_role": "shelf_plant"})
    add_ellipsoid("shelf_plant_leaf_b", (0.79, 1.565, -0.465), (0.05, 0.045, 0.05), M["canopy_b"], coll,
                  subdiv=2, noise_amp=0.3, noise_seed=5.3, noise_freq=2.0, props={**p, "film_role": "shelf_plant"})
    # wall clock above rail (Set 0.74, 2.24, -0.58, r 0.17)
    add_cylinder("clock_rim", (0.74, 2.22, -0.58), 0.17, 0.035, M["clock_rim"], coll, axis="z", segments=40,
                 props={**p, "film_role": "clock"})
    add_cylinder("clock_face", (0.74, 2.22, -0.560), 0.147, 0.004, M["clock_face"], coll, axis="z", segments=40,
                 props={**p, "film_role": "clock"})
    add_box("clock_hand_hour", (0.74 - 0.025, 2.22 + 0.02, -0.555), (0.012, 0.085, 0.004), M["black_plastic"], coll,
            rot_z=math.radians(-0.95), props={**p, "film_role": "clock"})
    add_box("clock_hand_min", (0.74 + 0.03, 2.22 + 0.045, -0.553), (0.009, 0.12, 0.004), M["black_plastic"], coll,
            rot_z=math.radians(2.25), props={**p, "film_role": "clock"})
    # hanging rail right of washer (Set x 1.0..1.62, y 1.82, z -0.42)
    add_cylinder("rail", (1.3, 1.82, -0.42), 0.014, 0.62, M["brushed"], coll, axis="x", segments=14,
                 props={**p, "film_role": "rail"})
    for i, rx in enumerate((1.08, 1.52)):
        add_cylinder(f"rail_bracket_{i}", (rx, 1.82, -0.51), 0.01, 0.18, M["brushed"], coll, axis="z",
                     segments=10, props={**p, "film_role": "rail"})
        add_box(f"rail_wall_plate_{i}", (rx, 1.82, -0.592), (0.05, 0.09, 0.014), M["clock_rim"], coll,
                props={**p, "film_role": "rail"})
    # picture on left wall (Set x=-1.48, y=1.5, z=0.05, 0.5 wide x 0.62 tall)
    add_box("picture_frame", (-1.492, 1.5, 0.05), (0.03, 0.62, 0.50), M["frame_wood"], coll, bevel=0.006,
            props={**p, "film_role": "picture"})
    add_box("picture_paper", (-1.475, 1.5, 0.05), (0.006, 0.54, 0.42), M["picture"], coll,
            props={**p, "film_role": "picture"})
    add_cylinder("picture_disc", (-1.470, 1.53, 0.05), 0.14, 0.004, M["picture_amber"], coll, axis="x",
                 segments=36, props={**p, "film_role": "picture"})
    # pendant lamp (Set 0.85, 2.52 cord, shade y=2.38 r 0.07..0.17, bulb y=2.33)
    add_cylinder("pendant_cord", (0.85, 2.54, 0.35), 0.006, 0.16, M["black_plastic"], coll, axis="y",
                 segments=8, props={**p, "film_role": "pendant"})
    add_cylinder("pendant_shade", (0.85, 2.385, 0.35), 0.17, 0.14, M["lamp_shade"], coll, axis="y",
                 r_top=0.065, segments=32, props={**p, "film_role": "pendant"})
    add_ellipsoid("pendant_bulb", (0.85, 2.335, 0.35), (0.032, 0.036, 0.032), M["bulb"], coll, subdiv=2,
                  props={**p, "film_role": "pendant_bulb"})
    # detergent bottle on floor right of washer (Set ~0.42? simple)
    add_cylinder("floor_detergent", (1.24, 0.14, 0.72), 0.055, 0.28, M["bottle_blue"], coll, axis="y",
                 r_top=0.045, segments=20, props={**p, "film_role": "floor_prop"})
    add_cylinder("floor_detergent_cap", (1.24, 0.31, 0.72), 0.025, 0.06, M["bottle_cap"], coll, axis="y",
                 segments=14, props={**p, "film_role": "floor_prop"})
    # (laundry basket is a dynamic prop in the film, not part of the static bake blockout)


def build_lighting(scene, root, sun_toward=SUN_TOWARD, sun_strength=SUN_STRENGTH,
                   sun_color=SUN_COLOR, sun_angle_deg=SUN_ANGLE_DEG, sky=None, exposure_ev=0.0):
    """Physical sky (Nishita, no disc) + Sun lamp aligned to the beam direction."""
    sky = dict(SKY, **(sky or {}))
    world = bpy.data.worlds.new("World_Daylight")
    world.use_nodes = True
    wnt = world.node_tree
    bg = wnt.nodes.get("Background")
    bg.inputs["Strength"].default_value = sky["background_strength"]
    skyn = wnt.nodes.new("ShaderNodeTexSky")
    skyn.sky_type = sky["sky_type"]
    skyn.sun_disc = sky["sun_disc"]
    skyn.sun_elevation = math.radians(sky["sun_elevation_deg"])
    skyn.sun_rotation = math.radians(sky["sun_rotation_deg"])
    skyn.altitude = sky["altitude"]
    skyn.air_density = sky["air_density"]
    skyn.dust_density = sky["dust_density"]
    skyn.ozone_density = sky["ozone_density"]
    wnt.links.new(skyn.outputs["Color"], bg.inputs["Color"])
    scene.world = world

    coll = _collection("Lighting", root)
    light = bpy.data.lights.new("Sun_Key", "SUN")
    light.energy = sun_strength
    light.color = sun_color
    light.angle = math.radians(sun_angle_deg)
    sun = bpy.data.objects.new("Sun_Key", light)
    coll.objects.link(sun)
    toward = Td(sun_toward).normalized()
    # Sun lamp emits along local -Z; aim local -Z along the ray direction (-toward).
    quat = (-toward).to_track_quat("-Z", "Y")
    sun.rotation_mode = "QUATERNION"
    sun.rotation_quaternion = quat
    sun.location = toward * 12.0
    return world, sun


def add_camera(scene, root, name, pos, target, fov_v_deg, roll_deg=0.0):
    """Three.js PerspectiveCamera equivalent (vertical fov, roll about view axis after lookAt)."""
    cam = bpy.data.cameras.new(name)
    cam.sensor_fit = "VERTICAL"
    cam.sensor_height = 24.0
    cam.lens = 12.0 / math.tan(math.radians(fov_v_deg) * 0.5)
    cam.clip_start = 0.03
    cam.clip_end = 250.0
    obj = bpy.data.objects.new(name, cam)
    _collection("Cameras", root).objects.link(obj)
    p = T(pos)
    tgt = T(target)
    quat = (tgt - p).to_track_quat("-Z", "Y")
    if roll_deg:
        quat = quat @ Quaternion((0.0, 0.0, 1.0), math.radians(roll_deg))
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = quat
    obj.location = p
    return obj


def setup_cycles(scene, width=720, height=1280, samples=128, adaptive_threshold=0.02,
                 adaptive_min_samples=16, denoise=True, view_transform="AgX",
                 look="AgX - Base Contrast", exposure_ev=0.0, max_bounces=8,
                 diffuse_bounces=4, glossy_bounces=3, transmission_bounces=4,
                 transparent_max_bounces=12, seed=7, film_transparent=False, use_light_tree=False):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = adaptive_threshold
    scene.cycles.adaptive_min_samples = adaptive_min_samples
    scene.cycles.use_denoising = denoise
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_prefilter = "ACCURATE"
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    scene.cycles.max_bounces = max_bounces
    scene.cycles.diffuse_bounces = diffuse_bounces
    scene.cycles.glossy_bounces = glossy_bounces
    scene.cycles.transmission_bounces = transmission_bounces
    scene.cycles.transparent_max_bounces = transparent_max_bounces
    scene.cycles.volume_bounces = 0
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.sample_clamp_indirect = 8.0
    scene.cycles.use_light_tree = use_light_tree
    scene.cycles.seed = seed
    scene.cycles.use_animated_seed = False
    scene.render.use_persistent_data = True
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = film_transparent
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.view_settings.view_transform = view_transform
    try:
        scene.view_settings.look = look
    except Exception:
        scene.view_settings.look = "None"
        print(f"[blockout] look '{look}' unavailable; using None")
    scene.view_settings.exposure = exposure_ev
    scene.view_settings.gamma = 1.0
    scene.render.threads_mode = "AUTO"
    return scene


# Proof cameras. hero + closeup are exact film camera.ts keyframes; wide_window is
# an extra proof angle (never in the film) chosen to show the window itself.
PROOF_CAMERAS = {
    "hero": {"pos": (0.28, 0.42, 1.05), "target": (0.0, 0.58, 0.05), "fov": 95.0, "roll": 0.0,
             "source": "camera.ts shot 1 start (frame 0)"},
    "closeup": {"pos": (0.0, 0.60, 0.62), "target": (0.0, 0.55, 0.0), "fov": 71.0, "roll": 0.0,
                "source": "camera.ts shot 3 end (frame 600 / t=20s, glass close-up)"},
    "wide_window": {"pos": (-0.55, 1.15, 2.85), "target": (-0.55, 0.85, -0.40), "fov": 66.0, "roll": 0.0,
                    "source": "proof-only angle: shows window, garden, beam and washer together"},
    "high_cheat": {"pos": (0.0, 2.35, 1.05), "target": (0.0, 0.35, -0.15), "fov": 90.0, "roll": 0.0,
                   "source": "camera.ts shot 5 start (frame 720 / t=24s, high cheat)"},
}


def build_all(exposure_ev=0.0, sun_toward=SUN_TOWARD, sun_strength=SUN_STRENGTH, sky=None):
    """Reset and build the complete blockout scene. Returns (scene, info)."""
    scene = reset_scene()
    root = scene.collection
    M = build_materials()
    build_shell(M, root)
    build_window(M, root)
    build_garden(M, root)
    build_appliances(M, root)
    build_sink_and_decor(M, root)
    world, sun = build_lighting(scene, root, sun_toward=sun_toward, sun_strength=sun_strength, sky=sky,
                                exposure_ev=exposure_ev)
    info = {
        "room": ROOM, "window": WINDOW,
        "sun_toward": list(sun_toward), "sun_strength": sun_strength,
        "sun_color": list(SUN_COLOR), "sun_angle_deg": SUN_ANGLE_DEG,
        "sky": dict(SKY, **(sky or {})), "objects": len([o for o in bpy.data.objects if o.type == "MESH"]),
    }
    return scene, info


