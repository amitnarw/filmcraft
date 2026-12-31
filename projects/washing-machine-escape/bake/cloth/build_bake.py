"""Blender 4.5 headless: build front-loader drum + 4 garment cloth, bake with Blender Cloth.

Run: blender.exe -b --factory-startup -P build_bake.py -- [--out <blend>] [--fend 301] [--quality 8] [--collq 2]

Coordinates: drum axis = +X (toward camera/door). Visual inner shell radius 0.240 m, length 0.36 m
(X in [-0.18, +0.19]). Collision shell radius 0.242 m (cloth rests <=0.236, inside visual steel; 20 mm collider
thickness setting, small early pre-roll creep stays behind the steel) and X in [-0.188, +0.186]. Cross-section in YZ: phi=0 -> +Y,
phi=90deg -> +Z (up), phi=-90deg -> bottom. Drum rotation about +X (CCW in YZ).
Frames 1..301 @30fps: frame 1 = t=-2 s (pre-roll), frame 61 = t=0 s, frame 301 = t=8 s.
Pre-roll: frames 1..45 drum at rest (settle), frames 46..61 Hermite spin-up.
Loop drive t in [0,8]: theta(t) = 1.36 + 2*pi*(6*(t/8) - 0.4*sin(2*pi*t/8))  (6 rev / 8 s;
speed 0.435 rev/s at t=0/8, 1.064 rev/s at t=4). Periodic in 8 s.
"""
import bpy, bmesh, math, sys, os, time, json

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "review", "v5-plan", "cloth-proof-blender"))
os.makedirs(OUT_DIR, exist_ok=True)
ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default):
    return ARGV[ARGV.index(name) + 1] if name in ARGV else default
BLEND_OUT = arg("--out", os.path.join(OUT_DIR, "cloth_blender.blend"))

R_DRUM = 0.240
L_DRUM = 0.360
X0, X1 = -L_DRUM / 2, L_DRUM / 2
R_COLL = 0.242
CX0, CX1 = -0.188, 0.186
FPS = 30
F_START = 1
F_END = int(ARGV[ARGV.index("--fend") + 1]) if "--fend" in ARGV else 301
PREROLL = 60
N_TURNS = 6.0
AMP = 0.4
P0 = 1.36
GRAV = 6.0

def theta_at(t):
    if t < -0.5:
        return 0.0
    if t < 0.0:
        p = (t + 0.5) / 0.5
        v0 = 2 * math.pi * (N_TURNS - 2 * math.pi * AMP) / 8.0
        h01 = 3 * p * p - 2 * p * p * p
        h11 = p * p * p - p * p
        return h01 * P0 + h11 * 0.5 * v0
    u = t / 8.0
    return P0 + 2 * math.pi * (N_TURNS * u - AMP * math.sin(2 * math.pi * u))

# ---------------- pattern builders: verts [(px, py, layer, u_flat, v_flat)], faces [quad] ----------------
def grid(w, h, nx, ny):
    verts, faces = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            px = -w / 2 + w * i / nx
            py = h * j / ny
            verts.append((px, py, 0.0, px, py))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    return verts, faces

def tee(Wb, Hb, nbx, nby, n_arm, ns, fold_layer, reach=0.112):
    verts, faces = grid(Wb, Hb, nbx, nby)
    r0 = nby - n_arm
    ds = reach / ns
    def body_idx(i, j):
        return j * (nbx + 1) + i
    for side in (-1, 1):
        base = len(verts)
        for j in range(n_arm + 1):
            py = (r0 + j) * Hb / nby
            for k in range(1, ns + 1):
                px_fold = (-Wb / 2 + k * ds) if side < 0 else (Wb / 2 - k * ds)
                u_flat = side * (Wb / 2 + k * ds)
                verts.append((px_fold, py, fold_layer, u_flat, py))
        def s_idx(k, j):
            return base + j * ns + (k - 1)
        for j in range(n_arm):
            root_j = body_idx(0 if side < 0 else nbx, r0 + j)
            root_j1 = body_idx(0 if side < 0 else nbx, r0 + j + 1)
            faces.append((root_j, s_idx(1, j), s_idx(1, j + 1), root_j1))
            for k in range(2, ns + 1):
                faces.append((s_idx(k - 1, j), s_idx(k, j), s_idx(k, j + 1), s_idx(k - 1, j + 1)))
    return verts, faces

def trousers(Ww, leg_len, h_waist, cols, nl, nw, vgap=0.008):
    ncols = cols + 1
    dx = Ww / cols
    verts, faces = [], []
    for j in range(nw + 1):
        py = leg_len + h_waist * j / nw
        for i in range(ncols):
            px = -Ww / 2 + i * dx
            verts.append((px, py, 0.0, px, py))
    def up_idx(i, j):
        return j * ncols + i
    for j in range(nw):
        for i in range(cols):
            a = up_idx(i, j)
            faces.append((a, a + 1, a + ncols + 1, a + ncols))
    half = cols // 2
    for side in (0, 1):
        base = len(verts)
        for r in range(1, nl + 1):
            py = leg_len * (1 - r / nl)
            layer = (1 if side else -1) * vgap * (r / nl)   # legs splay in depth (one leg lies on the other)
            for k in range(half + 1):
                px = -Ww / 2 + (k + (half if side else 0)) * dx
                verts.append((px, py, layer, px, py))
        def leg_idx(k, r):
            if r == 0:
                return up_idx(k + (half if side else 0), 0)
            return base + (r - 1) * (half + 1) + k
        for r in range(nl):
            for k in range(half):
                faces.append((leg_idx(k, r), leg_idx(k, r + 1), leg_idx(k + 1, r + 1), leg_idx(k + 1, r)))
    return verts, faces

# ---------------- garments ----------------
GARMENTS = []
def add_garment(name, mat_key, pattern, x_c, r, phi_center_deg, uv_scale, arc_len):
    verts, faces = pattern
    span = arc_len / r
    phi0 = math.radians(phi_center_deg) - span / 2
    out_v, out_uv = [], []
    for (px, py, layer, uf, vf) in verts:
        rr = r - layer
        th = phi0 + py / r
        out_v.append((x_c + px, rr * math.cos(th), rr * math.sin(th)))
        out_uv.append((uf * uv_scale + 0.5, vf * uv_scale + 0.5))
    GARMENTS.append(dict(name=name, mat=mat_key, verts=out_v, uvs=out_uv, faces=faces, r=r,
                         phi_center_deg=phi_center_deg, x_c=x_c, arc_len=arc_len))

add_garment("blanket", "fleece", grid(0.32, 0.40, 30, 34), x_c=-0.005, r=0.230, phi_center_deg=-122, uv_scale=3.4, arc_len=0.40)
add_garment("bath_towel", "terry", grid(0.30, 0.34, 28, 30), x_c=+0.004, r=0.198, phi_center_deg=-42, uv_scale=3.6, arc_len=0.34)
add_garment("trousers", "denim", trousers(0.32, 0.42, 0.12, 24, 30, 9, 0.008), x_c=0.0, r=0.166, phi_center_deg=-98, uv_scale=4.0, arc_len=0.54)
add_garment("shirt", "jersey", tee(0.28, 0.36, 24, 31, 12, 9, 0.014), x_c=+0.004, r=0.134, phi_center_deg=-62, uv_scale=4.5, arc_len=0.36)

# ---------------- scene ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30
scene.frame_start, scene.frame_end = F_START, F_END
scene.gravity = (0.0, 0.0, -GRAV)
scene.frame_set(F_START)

# --- collider mesh: inner shell + discs + 3 lifters (slightly larger than visual steel) ---
def build_drum(name, radius, x0, x1, lifter_x0, lifter_x1, coll=True, front_cap=True):
    seg = 96
    bm = bmesh.new()
    rings = []
    for x in (x0, x1):
        ring = [bm.verts.new((x, radius * math.cos(2 * math.pi * i / seg), radius * math.sin(2 * math.pi * i / seg))) for i in range(seg)]
        rings.append(ring)
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    for x, ring in ((x0, rings[0]), (x1, rings[1])):
        if x == x1 and not front_cap:
            continue
        c = bm.verts.new((x, 0, 0))
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((c, ring[i], ring[j]))
    for deg in (-120.0, 0.0, 120.0):
        ph = math.radians(deg)
        r_in, r_out = 0.202, radius + (-0.002 if coll else 0.004)
        hw_in = 0.017 / r_in
        hw_out = 0.017 / r_out
        vs = []
        for x in (lifter_x0, lifter_x1):
            for (rr, hw, sgn) in ((r_in, hw_in, -1), (r_in, hw_in, 1), (r_out, hw_out, 1), (r_out, hw_out, -1)):
                a = ph + sgn * hw
                vs.append(bm.verts.new((x, rr * math.cos(a), rr * math.sin(a))))
        for k in range(4):
            k1 = (k + 1) % 4
            bm.faces.new((vs[k], vs[k1], vs[4 + k1], vs[4 + k]))
        bm.faces.new((vs[0], vs[1], vs[2], vs[3]))
        bm.faces.new((vs[4], vs[7], vs[6], vs[5]))
    bm.faces.ensure_lookup_table()
    bmesh.ops.reverse_faces(bm, faces=list(bm.faces))   # normals inward (toward cloth)
    me = bpy.data.meshes.new(name + "Mesh")
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob

drum_col = build_drum("DrumCollider", R_COLL, CX0, CX1, -0.178, 0.178, coll=True)
modc = drum_col.modifiers.new("Collision", "COLLISION")
THICK = float(arg("--thick", "0.02"))
for k, v in (("use", True), ("thickness_outer", THICK), ("thickness_inner", THICK), ("cloth_friction", 3.0),
             ("damping", 0.3), ("use_normal", False), ("use_culling", False)):
    if hasattr(modc.settings, k):
        setattr(modc.settings, k, v)
drum_vis = build_drum("DrumVisual", R_DRUM, X0, X1 + 0.01, -0.178, 0.172, coll=False, front_cap=False)
for ob in (drum_col, drum_vis):
    for f in range(F_START, F_END + 1):
        t = (f - (F_START + PREROLL)) / 30.0
        ob.rotation_euler = (theta_at(t), 0.0, 0.0)
        ob.keyframe_insert(data_path="rotation_euler", index=0, frame=f)
    for fc in ob.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    ob.rotation_euler = (0.0, 0.0, 0.0)

# --- materials ---
TEX_ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "public", "assets", "cloth"))
def fabric_material(key, wet_dark=0.62, wet_rough=0.5, coat=0.22):
    mat = bpy.data.materials.new("fabric_" + key)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    def img(fn, cs):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(os.path.join(TEX_ROOT, key, fn), check_existing=True)
        n.image.colorspace_settings.name = cs
        return n
    d = img("diff.jpg", "sRGB")
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.9
    hsv.inputs["Value"].default_value = wet_dark
    nt.links.new(d.outputs["Color"], hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    n = img("nor.jpg", "Non-Color")
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 0.8
    nt.links.new(n.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    r = img("rough.jpg", "Non-Color")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Max"].default_value = wet_rough
    nt.links.new(r.outputs["Color"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    for k, v in (("Coat Weight", coat), ("Coat Roughness", 0.12), ("Sheen Weight", 0.15), ("Sheen Roughness", 0.4)):
        if k in bsdf.inputs:
            bsdf.inputs[k].default_value = v
    return mat
MATS = {k: fabric_material(k) for k in ("fleece", "terry", "jersey", "waffle", "denim")}

# --- combined laundry mesh ---
all_v, all_uv, all_f, all_mat, ranges = [], [], [], [], {}
for gi, g in enumerate(GARMENTS):
    off = len(all_v)
    ranges[g["name"]] = [off, len(g["verts"])]
    all_v.extend(g["verts"]); all_uv.extend(g["uvs"])
    for f in g["faces"]:
        all_f.append(tuple(off + i for i in f)); all_mat.append(gi)
me = bpy.data.meshes.new("LaundryMesh")
me.from_pydata(all_v, [], all_f); me.update()
for m in [MATS[g["mat"]] for g in GARMENTS]:
    me.materials.append(m)
for p, mi in zip(me.polygons, all_mat):
    p.material_index = mi; p.use_smooth = True
uvl = me.uv_layers.new(name="UVMap")
for poly in me.polygons:
    for li in poly.loop_indices:
        uvl.data[li].uv = all_uv[me.loops[li].vertex_index]
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
me.update()
laundry = bpy.data.objects.new("Laundry", me)
scene.collection.objects.link(laundry)
bpy.context.view_layer.objects.active = laundry
laundry.select_set(True)

# --- cloth modifier ---
mod = laundry.modifiers.new("Cloth", "CLOTH")
s = mod.settings
s.gravity = (0.0, 0.0, -GRAV)
s.quality = int(arg("--quality", "8"))
s.mass = 1.2
s.air_damping = float(arg("--air", "2.0"))
s.tension_stiffness = 20.0; s.tension_stiffness_max = 20.0; s.tension_damping = 5.0
s.compression_stiffness = 20.0; s.compression_stiffness_max = 20.0; s.compression_damping = 5.0
s.shear_stiffness = 8.0; s.shear_stiffness_max = 8.0; s.shear_damping = 5.0
s.bending_stiffness = float(arg("--bend", "0.5")); s.bending_stiffness_max = s.bending_stiffness; s.bending_damping = 0.5
s.bending_model = 'ANGULAR'
s.time_scale = 1.0
s.use_dynamic_mesh = False
c = mod.collision_settings
c.use_collision = True
c.collision_quality = int(arg("--collq", "2"))
c.distance_min = float(arg("--colldist", "0.006"))
c.friction = float(arg("--collfric", "3.0"))
c.damping = 0.2
c.use_self_collision = ("--noself" not in ARGV)
c.self_distance_min = float(arg("--selfdist", "0.008"))
c.self_friction = 3.0
c.self_impulse_clamp = float(arg("--selfclamp", "0.0"))
mod.point_cache.frame_start = F_START
mod.point_cache.frame_end = F_END

# --- force field: Drag inside drum (wet drag proxy) ---
bpy.ops.object.effector_add(type='DRAG', location=(0.0, 0.0, 0.0))
drag = bpy.context.object
drag.name = "WetDrag"
drag.field.strength = float(arg("--drag", "3.0"))
drag.field.falloff_type = 'SPHERE'
drag.field.use_max_distance = False
drag.field.shape = 'POINT'
print("DRAG field:", drag.field.type, drag.field.strength, drag.field.falloff_type, flush=True)
if "--nodrag" in ARGV:
    drag.field.strength = 0.0

# --- bake ---
t0 = time.time()
bpy.ops.ptcache.free_bake_all()
scene.frame_set(F_START)
with bpy.context.temp_override(scene=scene):
    bpy.ops.ptcache.bake_all(bake=True)
bake_s = time.time() - t0
print("BAKE_SECONDS %.2f frames=%d per_frame=%.2f" % (bake_s, F_END - F_START + 1, bake_s / (F_END - F_START + 1)), flush=True)

meta = dict(garments=[dict(name=g["name"], mat=g["mat"], vertex_range=ranges[g["name"]], faces=len(g["faces"]),
                           init_r=g["r"], init_phi_center_deg=g["phi_center_deg"], init_x_c=g["x_c"], arc_len=g["arc_len"])
                      for g in GARMENTS],
            vertex_count=len(all_v), face_count=len(all_f),
            params=dict(fps=30, frames=[F_START, 301], preroll_frames=PREROLL, drum_radius=R_DRUM, drum_length=L_DRUM,
                        collider_radius=R_COLL, collider_x=[CX0, CX1],
                        turns_per_8s=N_TURNS, spin_amp=AMP, drive="theta(t)=1.36+2*pi*(6*t/8-0.4*sin(2*pi*t/8)); 0.435..1.064 rev/s; pre-roll settle 1.5s + 0.5s Hermite spin-up",
                        gravity=GRAV, cloth_quality=s.quality, cloth_mass=s.mass, air_damping=s.air_damping,
                        tension=s.tension_stiffness, compression=s.compression_stiffness, shear=s.shear_stiffness,
                        bending=s.bending_stiffness, collision_distance=c.distance_min, self_distance=c.self_distance_min,
                        self_collision=c.use_self_collision, collision_quality=c.collision_quality,
                        self_friction=c.self_friction, cloth_collision_friction=c.friction,
                        drag_strength=drag.field.strength, bake_seconds=bake_s),
            rest_vertices=[[round(v[0], 6), round(v[1], 6), round(v[2], 6)] for v in all_v])
with open(os.path.join(OUT_DIR, "build_meta.json"), "w") as fh:
    json.dump(meta, fh)

last = min(F_END, 61)
scene.frame_set(last)
dg = bpy.context.evaluated_depsgraph_get()
ev = laundry.evaluated_get(dg); em = ev.to_mesh()
import numpy as _np
p = _np.zeros(len(em.vertices) * 3, dtype=_np.float32); em.vertices.foreach_get("co", p); p = p.reshape(-1, 3)
r = _np.sqrt(p[:, 1] ** 2 + p[:, 2] ** 2)
print("CHECK f%d verts=%d r[%.3f..%.3f] out_r0.252=%d x[%.3f..%.3f] z[%.3f..%.3f]" %
      (last, len(p), r.min(), r.max(), int((r > 0.252).sum()), p[:, 0].min(), p[:, 0].max(), p[:, 2].min(), p[:, 2].max()), flush=True)
ev.to_mesh_clear()
scene.frame_set(F_START)
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
print("SAVED", BLEND_OUT, "verts", len(all_v), "faces", len(all_f), flush=True)
