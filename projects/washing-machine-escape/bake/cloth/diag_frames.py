"""Quick per-frame bounds diagnostic of a baked blend: blender -b file.blend -P diag_frames.py -- 1,5,10,..."""
import bpy, sys, json, math
import numpy as np
ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
frames = [int(x) for x in ARGV[0].split(",")] if ARGV else [1, 10, 20, 31]
scene = bpy.context.scene
ob = bpy.data.objects["Laundry"]
for f in frames:
    scene.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg); me = ev.to_mesh()
    p = np.zeros(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get("co", p); p = p.reshape(-1, 3)
    ev.to_mesh_clear()
    r = np.sqrt(p[:, 1] ** 2 + p[:, 2] ** 2)
    print("DIAG f=%d r[%.3f..%.3f] p50r=%.3f x[%.3f..%.3f] y[%.3f..%.3f] z[%.3f..%.3f] outside_r0.26=%d" %
          (f, r.min(), r.max(), np.median(r), p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max(), p[:, 2].min(), p[:, 2].max(), int((r > 0.26).sum())))
