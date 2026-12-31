"""Derive the Scene 2 cutaway washer GLB from the separated topfrank hero.

Loads assets/derived/washer/topfrank-hero-separated.glb, welds glTF-split
vertices, removes the two opaque porthole glass parts (fixed porthole disc in
WasherCabinet + door bowl lens in WasherDoor) so the model's real perforated
drum interior is visible through the door ring. Everything else (cabinet,
door ring, handle, hinge, doors stays closed/hinged as in the separated GLB)
is kept. Exports topfrank-hero-cutaway.glb with the same single atlas
material and node names.

Run: blender.exe -b --factory-startup -P make_cutaway.py
"""
import bpy, bmesh, os

ROOT = r"D:\amit\filmcraft\projects\washing-machine-escape"
SRC = os.path.join(ROOT, "assets", "derived", "washer", "topfrank-hero-separated.glb")
OUT_LOCAL = os.path.join(ROOT, "assets", "derived", "washer", "topfrank-hero-cutaway.glb")
OUT_PUBLIC = os.path.join(ROOT, "public", "assets", "washer", "topfrank-hero-cutaway.glb")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)

def components(bm):
    bm.verts.ensure_lookup_table()
    seen = set()
    parts = []
    for v in bm.verts:
        if v.index in seen:
            continue
        stack = [v]
        comp = []
        while stack:
            u = stack.pop()
            if u.index in seen:
                continue
            seen.add(u.index)
            comp.append(u)
            for e in u.link_edges:
                ov = e.other_vert(u)
                if ov.index not in seen:
                    stack.append(ov)
        parts.append(comp)
    return parts

def bbox(comp, mw):
    cos = [mw @ v.co for v in comp]
    mn = [min(c[i] for c in cos) for i in range(3)]
    mx = [max(c[i] for c in cos) for i in range(3)]
    return mn, mx

removed = 0
for o in list(bpy.context.scene.objects):
    if o.type != 'MESH':
        continue
    mw = o.matrix_world.copy()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0005)
    comps = components(bm)
    kill = []
    for comp in comps:
        mn, mx = bbox(comp, mw)
        size = [mx[i] - mn[i] for i in range(3)]
        # fixed porthole glass disc: ~4 mm thick, ~275 mm diameter, cabinet front
        is_fixed_glass = (o.name == "WasherCabinet" and size[0] < 0.01 and 0.25 < size[1] < 0.30 and 0.25 < size[2] < 0.30 and mn[0] < 0.10)
        # door bowl lens: ~100 mm deep, ~254 mm square, in front of the ring
        is_door_bowl = (o.name == "WasherDoor" and 0.08 < size[0] < 0.12 and 0.23 < size[1] < 0.28 and 0.23 < size[2] < 0.28)
        if is_fixed_glass or is_door_bowl:
            kill.extend(comp)
            print("REMOVE from", o.name, len(comp), "verts bbox", [round(v, 4) for v in mn], [round(v, 4) for v in mx])
    if kill:
        bmesh.ops.delete(bm, geom=kill, context='VERTS')
        removed += len(kill)
        bm.to_mesh(o.data)
        o.data.update()
    bm.free()

print("removed verts", removed)
for path in (OUT_LOCAL, OUT_PUBLIC):
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format='GLB',
        export_yup=True,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials='EXPORT',
        export_image_format='AUTO',
        use_selection=False,
    )
    print("wrote", path, os.path.getsize(path))
