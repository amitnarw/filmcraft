import bpy, sys, os
from mathutils import Vector

# inspect separated washer GLB: list loose parts in world space (after node transforms)
bpy.ops.wm.read_factory_settings(use_empty=True)
src = r"D:\amit\filmcraft\projects\washing-machine-escape\assets\derived\washer\topfrank-hero-separated.glb"
bpy.ops.import_scene.gltf(filepath=src)
print("OBJECTS:")
for o in bpy.context.scene.objects:
    print(" ", o.name, o.type, "parent", o.parent.name if o.parent else None, "loc", tuple(round(v,3) for v in o.location), "rot", tuple(round(v,3) for v in o.rotation_euler), "scale", tuple(round(v,3) for v in o.scale))
deps = bpy.context.evaluated_depsgraph_get()
for o in list(bpy.context.scene.objects):
    if o.type != 'MESH':
        continue
    mw = o.matrix_world
    mesh = o.data
    n = len(mesh.vertices)
    co = [mw @ v.co for v in mesh.vertices]
    mn = Vector((min(c.x for c in co), min(c.y for c in co), min(c.z for c in co)))
    mx = Vector((max(c.x for c in co), max(c.y for c in co), max(c.z for c in co)))
    print("MESH", o.name, "verts", n, "polys", len(mesh.polygons), "world bbox", tuple(round(v,3) for v in mn), tuple(round(v,3) for v in mx))
    # count loose parts
    import bmesh
    bm = bmesh.new(); bm.from_mesh(mesh)
    seen = set(); parts = []
    for v in bm.verts:
        if v.index in seen: continue
        stack = [v]; comp = []
        while stack:
            u = stack.pop()
            if u.index in seen: continue
            seen.add(u.index); comp.append(u.index)
            for e in u.link_edges:
                ov = e.other_vert(u)
                if ov.index not in seen: stack.append(ov)
        parts.append(len(comp))
    bm.free()
    print("  loose parts:", len(parts), sorted(parts, reverse=True)[:30])
