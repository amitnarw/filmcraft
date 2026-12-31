import bpy, bmesh, json, sys

SRC = r"D:\amit\filmcraft\projects\washing-machine-escape\assets\derived\washer\topfrank-hero-separated.glb"

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)

def parts_of(obj, merge_dist=0.0005):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=merge_dist)
    bm.verts.ensure_lookup_table()
    seen = set()
    parts = []
    for v in bm.verts:
        if v.index in seen:
            continue
        stack = [v]; comp = []
        while stack:
            u = stack.pop()
            if u.index in seen:
                continue
            seen.add(u.index); comp.append(u)
            for e in u.link_edges:
                ov = e.other_vert(u)
                if ov.index not in seen:
                    stack.append(ov)
        parts.append(comp)
    return bm, parts

for o in list(bpy.context.scene.objects):
    if o.type != 'MESH':
        continue
    mw = o.matrix_world
    bm, parts = parts_of(o)
    print("OBJECT", o.name, "welded verts", len(bm.verts), "parts", len(parts))
    rows = []
    for comp in parts:
        cos = [mw @ v.co for v in comp]
        mn = [min(c[i] for c in cos) for i in range(3)]
        mx = [max(c[i] for c in cos) for i in range(3)]
        rows.append((len(comp), [round(v, 4) for v in mn], [round(v, 4) for v in mx]))
    rows.sort(key=lambda r: -r[0])
    for r in rows[:12]:
        print("  part", r[0], r[1], r[2], "size", [round(r[2][i]-r[1][i], 4) for i in range(3)])
    bm.free()
