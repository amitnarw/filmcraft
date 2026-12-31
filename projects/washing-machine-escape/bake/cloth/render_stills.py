"""Render Cycles stills / closeups / preview clip from baked cloth_blender.blend.

blender.exe -b <blend> -P render_stills.py -- --mode stills|closeup|clip [--res 640] [--samples 40]
   [--frames 61,91,...] [--closeups 151:towel,241:blanket] [--step 4] [--out-dir <dir>] [--preview-tag x]
"""
import bpy, sys, os, json, math, time
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
VIEW_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "review", "v5-plan", "cloth-proof-blender"))
ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default):
    return ARGV[ARGV.index(name) + 1] if name in ARGV else default
MODE = arg("--mode", "stills")
RES = int(arg("--res", "640"))
SAMPLES = int(arg("--samples", "40"))
OUT_DIR = arg("--out-dir", VIEW_DIR)
TAG = arg("--preview-tag", "")
os.makedirs(OUT_DIR, exist_ok=True)
scene = bpy.context.scene

# ---------------- cloth presentation modifiers (after cloth) ----------------
laundry = bpy.data.objects["Laundry"]
if not any(m.type == 'SUBSURF' for m in laundry.modifiers):
    ss = laundry.modifiers.new("PreviewSubsurf", 'SUBSURF')
    ss.subdivision_type = 'CATMULL_CLARK'
    ss.levels = 1; ss.render_levels = 1
    so = laundry.modifiers.new("PreviewSolidify", 'SOLIDIFY')
    so.thickness = 0.0028; so.offset = 0.0; so.use_rim = True
for p in laundry.data.polygons:
    p.use_smooth = True
# wet look tweak at render time (darker, more saturated, glossier than the dry asset maps)
for mat in bpy.data.materials:
    if mat.name.startswith("fabric_") and mat.use_nodes:
        for n in mat.node_tree.nodes:
            if n.type == 'HUE_SAT':
                n.inputs["Value"].default_value = float(arg("--wet-value", "0.52"))
                n.inputs["Saturation"].default_value = 1.0
            if n.type == 'BSDF_PRINCIPLED':
                for k, v in (("Coat Weight", float(arg("--wet-coat", "0.32"))), ("Coat Roughness", 0.10)):
                    if k in n.inputs:
                        n.inputs[k].default_value = v

# ---------------- presentation materials / objects ----------------
def principled(name, color, metallic=0.0, rough=0.4, coat=0.0, noise_bump=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
    if noise_bump > 0:
        tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = 220.0; tex.inputs["Detail"].default_value = 4.0
        bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = noise_bump; bump.inputs["Distance"].default_value = 0.002
        nt.links.new(tex.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return mat

steel = principled("drum_steel", (0.58, 0.60, 0.63), metallic=1.0, rough=0.30, noise_bump=0.25)
bezel_m = principled("door_ring", (0.70, 0.71, 0.73), metallic=1.0, rough=0.18)
panel_m = principled("machine_panel", (0.62, 0.61, 0.58), metallic=0.0, rough=0.32)
drum_col = bpy.data.objects["DrumCollider"]; drum_col.hide_render = True
drum = bpy.data.objects["DrumVisual"]
if not drum.get("front_cap_removed"):
    import bmesh as _bm
    _b = _bm.new(); _b.from_mesh(drum.data)
    _kill = [f for f in _b.faces if f.calc_center_median().x > 0.185]
    _bm.ops.delete(_b, geom=_kill, context='FACES'); _b.to_mesh(drum.data); _b.free(); drum.data.update()
    drum["front_cap_removed"] = True
drum.data.materials.clear(); drum.data.materials.append(steel)
for p in drum.data.polygons:
    p.use_smooth = True
try:
    drum.data.set_sharp_from_angle(angle=math.radians(35))
except Exception:
    pass

# glass: transparent + glossy mix (no refraction, cheap/noiseless)
glass_m = bpy.data.materials.get("door_glass") or bpy.data.materials.new("door_glass")
glass_m.use_nodes = True
nt = glass_m.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader")
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); gl = nt.nodes.new("ShaderNodeBsdfGlossy")
gl.inputs["Roughness"].default_value = 0.04; gl.inputs["Color"].default_value = (0.9, 0.95, 1.0, 1.0)
mix.inputs["Fac"].default_value = 0.10
nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(gl.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])

def add_mesh_obj(name, verts, faces, mat, smooth=False):
    me = bpy.data.meshes.new(name + "Mesh"); me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = smooth
    return ob

# front machine panel annulus at x=0.225, hole r=0.243, outer r=0.75
SEG = 96
def annulus(name, x, r_in, r_out, mat):
    vs, fs = [], []
    for i in range(SEG):
        a = 2 * math.pi * i / SEG
        vs.append((x, r_in * math.cos(a), r_in * math.sin(a)))
        vs.append((x, r_out * math.cos(a), r_out * math.sin(a)))
    for i in range(SEG):
        j = (i + 1) % SEG
        fs.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
    return add_mesh_obj(name, vs, fs, mat)
panel = annulus("FrontPanel", 0.225, 0.243, 0.80, panel_m)
# door ring: swept torus at x=0.228, major r=0.247, minor 0.013
def torus_x(name, x, R, r, mat, seg=96, mseg=16):
    vs, fs = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(mseg):
            b = 2 * math.pi * j / mseg
            rad = R + r * math.cos(b)
            vs.append((x + r * math.sin(b), rad * math.cos(a), rad * math.sin(a)))
    for i in range(seg):
        for j in range(mseg):
            a0 = i * mseg + j; a1 = i * mseg + (j + 1) % mseg
            b0 = ((i + 1) % seg) * mseg + j; b1 = ((i + 1) % seg) * mseg + (j + 1) % mseg
            fs.append((a0, b0, b1, a1))
    return add_mesh_obj(name, vs, fs, mat, smooth=True)
ring = torus_x("DoorRing", 0.226, 0.248, 0.014, bezel_m)
# glass disc
def disc_x(name, x, R, mat, seg=96):
    vs = []; fs = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        vs.append((x, R * math.cos(a), R * math.sin(a)))
    c = len(vs)
    vs.append((x + 0.006, 0.0, 0.0))   # slight dome
    for i in range(seg):
        fs.append((c, i, (i + 1) % seg))
    return add_mesh_obj(name, vs, fs, mat, smooth=True)
glass = disc_x("DoorGlass", 0.207, 0.244, glass_m)

# ---------------- lights / world ----------------
def area(name, loc, target, power, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.size = size; ld.color = color
    ob = bpy.data.objects.new(name, ld); scene.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc); ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob
key = area("KeyDaylight", (0.95, 0.55, 0.80), (0.0, 0.02, -0.06), 70.0, 1.1, (1.0, 0.97, 0.93))
fill = area("FillDaylight", (0.85, -0.75, 0.10), (0.0, 0.0, -0.10), 28.0, 0.9, (0.88, 0.93, 1.0))
top = area("TopFront", (0.55, 0.05, 1.05), (0.0, 0.0, 0.0), 22.0, 0.7, (1.0, 1.0, 1.0))
world = bpy.data.worlds.new("DaylightWorld"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.45, 0.50, 0.58, 1.0); bg.inputs["Strength"].default_value = 0.25

# ---------------- render settings ----------------
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = SAMPLES
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.03
scene.cycles.use_denoising = True
try:
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
scene.cycles.max_bounces = 5
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 3
scene.cycles.transmission_bounces = 4
scene.cycles.transparent_max_bounces = 8
scene.render.resolution_x = RES; scene.render.resolution_y = RES; scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
try:
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass

def camera(name, loc, target, lens):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36.0
    cd.clip_start = 0.01; cd.clip_end = 20.0
    ob = bpy.data.objects.new(name, cd); scene.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc); ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob

cam_front = camera("CamFront", (0.68, -0.075, 0.065), (0.0, 0.01, -0.035), 34.0)
cam_close = camera("CamCloseup", (0.30, 0.05, 0.04), (0.0, 0.0, -0.15), 50.0)

granges = {}
for _p in (os.path.join(OUT_DIR, "build_meta.json"), os.path.join(VIEW_DIR, "build_meta.json")):
    if os.path.exists(_p):
        meta = json.load(open(_p))
        granges = {g["name"]: g["vertex_range"] for g in meta["garments"]}
        break
laundry.hide_render = False

# helper to aim closeup camera at a garment centroid (cloth-only positions)
def garment_centroid(frame, gname):
    ss.show_viewport = False; so.show_viewport = False
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = laundry.evaluated_get(dg); em = ev.to_mesh()
    a, cnt = granges[gname]
    c = Vector((0, 0, 0))
    for i in range(a, a + cnt):
        c += em.vertices[i].co
    c /= cnt
    ev.to_mesh_clear()
    ss.show_viewport = True; so.show_viewport = True
    return c

def render_to(path):
    scene.render.filepath = path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("RENDERED %s in %.1fs" % (path, time.time() - t0), flush=True)

if MODE == "stills":
    frames = [int(x) for x in arg("--frames", "61,91,121,151,181,211,241,301").split(",")]
    scene.camera = cam_front
    glass.hide_render = False
    for f in frames:
        scene.frame_set(f)
        t = (f - 61) / 30.0
        suffix = ("_p" + TAG) if TAG else ""
        render_to(os.path.join(OUT_DIR, "still%s_t%04.1fs_f%03d.png" % (suffix, t, f)))
elif MODE == "closeup":
    specs = arg("--closeups", "151:towel,241:blanket").split(",")
    scene.camera = cam_close
    glass.hide_render = True
    for sp in specs:
        fs, gname = sp.split(":")
        f = int(fs); scene.frame_set(f)
        c = garment_centroid(f, gname)
        # camera between axis and garment, slightly in front, looking at the garment
        camloc = Vector((0.305, c.y * 0.55, c.z * 0.55 + 0.015))
        cam_close.location = camloc
        d = c - camloc
        cam_close.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        cam_close.data.lens = float(arg("--close-lens", "48"))
        t = (f - 61) / 30.0
        render_to(os.path.join(OUT_DIR, "closeup_%s_t%04.1fs_f%03d.png" % (gname, t, f)))
        print("CLOSEUP target", gname, "centroid", tuple(round(x, 3) for x in c))
elif MODE == "clip":
    step = int(arg("--step", "4")); f0 = int(arg("--start", "61")); f1 = int(arg("--end", "300"))
    scene.camera = cam_front; glass.hide_render = False
    clipdir = os.path.join(OUT_DIR, "clip_frames"); os.makedirs(clipdir, exist_ok=True)
    frames = list(range(f0, f1 + 1, step))
    tt = time.time()
    for k, f in enumerate(frames):
        scene.frame_set(f)
        render_to(os.path.join(clipdir, "c_%04d.png" % k))
    print("CLIP_DONE frames=%d step=%d fps_out=%.2f total=%.1fs" % (len(frames), step, 30.0 / step, time.time() - tt))
