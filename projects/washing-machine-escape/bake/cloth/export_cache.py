"""Open baked cloth_blender.blend, sample evaluated cloth mesh (base mesh, after Cloth) frame by frame,
write binary cache + metrics JSON.

Run: blender.exe -b <blend> -P export_cache.py -- [--out-dir <dir>]

Cache format FCBLT001 (little-endian):
  bytes  0..8   magic b"FCBLT001"
  int32         n_frames, n_verts, n_faces, json_len
  json_len bytes: UTF-8 metadata JSON (garments, vertex ranges, frame mapping, fps, quads, uv, rest positions)
  then per frame, frame-major:
     n_verts * 3 float32   positions (world space, metres; drum axis +X, Y/Z cross-section)
     n_verts * 3 float32   vertex normals
  then once: n_faces * 4 int32 quad indices; n_verts * 2 float32 rest UVs; n_verts * 3 float32 rest positions
"""
import bpy, sys, os, json, time, struct
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VIEW_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "review", "v5-plan", "cloth-proof-blender"))
ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default):
    return ARGV[ARGV.index(name) + 1] if name in ARGV else default
OUT_DIR = arg("--out-dir", VIEW_DIR)
STEP = int(arg("--step", "1"))
os.makedirs(OUT_DIR, exist_ok=True)

scene = bpy.context.scene
laundry = bpy.data.objects["Laundry"]
for m in list(laundry.modifiers):
    if m.type != 'CLOTH':
        laundry.modifiers.remove(m)
bm_meta = json.load(open(os.path.join(OUT_DIR, "build_meta.json")))
F0, F1 = 1, 301
FPS = 30
n_verts = len(laundry.data.vertices)
n_faces = len(laundry.data.polygons)
assert n_verts == bm_meta["vertex_count"], (n_verts, bm_meta["vertex_count"])

rest = np.zeros(n_verts * 3, dtype=np.float32)
laundry.data.vertices.foreach_get("co", rest)
rest = rest.reshape(-1, 3)
quads = np.zeros(n_faces * 4, dtype=np.int32)
laundry.data.polygons.foreach_get("vertices", quads)
quads = quads.reshape(-1, 4)
uvs = np.zeros(n_verts * 2, dtype=np.float32)
uvl = laundry.data.uv_layers[0].data
for li, lp in enumerate(laundry.data.loops):
    uvs[lp.vertex_index * 2:lp.vertex_index * 2 + 2] = uvl[li].uv

# unique edges for stretch metric
edges = np.unique(np.sort(np.stack([quads[:, [0, 1]], quads[:, [1, 2]], quads[:, [2, 3]], quads[:, [3, 0]]], axis=1).reshape(-1, 2), axis=1), axis=0)
rest_len = np.linalg.norm(rest[edges[:, 0]] - rest[edges[:, 1]], axis=1)

frames = list(range(F0, F1 + 1, STEP))
pos_all, nrm_all, metrics = [], [], []
t0 = time.time()
dg = bpy.context.evaluated_depsgraph_get()
for fi, f in enumerate(frames):
    scene.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = laundry.evaluated_get(dg)
    me = ev.to_mesh()
    assert len(me.vertices) == n_verts, (f, len(me.vertices))
    p = np.zeros(n_verts * 3, dtype=np.float32); me.vertices.foreach_get("co", p)
    n = np.zeros(n_verts * 3, dtype=np.float32); me.vertex_normals.foreach_get("vector", n)
    ev.to_mesh_clear()
    p = p.reshape(-1, 3); n = n.reshape(-1, 3)
    pos_all.append(p.copy()); nrm_all.append(n.copy())
    r = np.sqrt(p[:, 1] ** 2 + p[:, 2] ** 2)
    L = np.linalg.norm(p[edges[:, 0]] - p[edges[:, 1]], axis=1)
    stretch = L / np.maximum(rest_len, 1e-6) - 1.0
    metrics.append(dict(frame=f, t=round((f - 61) / FPS, 4),
                        r_max=float(r.max()), r_min=float(r.min()), x_absmax=float(np.abs(p[:, 0]).max()),
                        nan=int(np.isnan(p).sum()),
                        p95_stretch=float(np.percentile(stretch, 95)), max_stretch=float(stretch.max()),
                        collapse_p5=float(np.percentile(stretch, 5))))
    if fi % 50 == 0:
        print("sampled frame", f, flush=True)
pos_all = np.stack(pos_all); nrm_all = np.stack(nrm_all)
# speed metrics
dt = STEP / FPS
if len(frames) > 1:
    v = np.linalg.norm(np.diff(pos_all, axis=0), axis=2) / dt
    for i, m in enumerate(metrics):
        if i < len(frames) - 1:
            m["max_speed"] = float(v[i].max()); m["p99_speed"] = float(np.percentile(v[i], 99)); m["mean_speed"] = float(v[i].mean())
        else:
            m["max_speed"] = metrics[i - 1]["max_speed"]; m["p99_speed"] = metrics[i - 1]["p99_speed"]; m["mean_speed"] = metrics[i - 1]["mean_speed"]
    vmax_frame = max(m["max_speed"] for m in metrics)
    vmean_peak = max(m["mean_speed"] for m in metrics)
else:
    vmax_frame = 0.0; vmean_peak = 0.0

# loop closure: frame 61 (t=0) vs frame 301 (t=8)
i0, i8 = frames.index(61), frames.index(301)
loop_pos_diff = float(np.linalg.norm(pos_all[i8] - pos_all[i0], axis=1).mean())
loop_pos_max = float(np.linalg.norm(pos_all[i8] - pos_all[i0], axis=1).max())

# per-garment centroid displacement stats
gar_stats = {}
for g in bm_meta["garments"]:
    a, cnt = g["vertex_range"]
    c = pos_all[:, a:a + cnt, :].mean(axis=1)
    d = np.linalg.norm(np.diff(c, axis=0), axis=1) * FPS
    gar_stats[g["name"]] = dict(centroid_span_m=float(np.linalg.norm(c.max(axis=0) - c.min(axis=0))),
                                max_centroid_speed=float(d.max()) if len(d) else 0.0)

meta = dict(magic="FCBLT001",
            description="Blender 4.5 Cloth bake of 5 garments in front-loader drum. Positions/normals per frame of evaluated base cloth mesh (no subsurf/solidify). World space metres; drum axis +X, Y/Z cross-section, +Z up.",
            fps=FPS, frames=frames, n_frames=len(frames), n_verts=n_verts, n_faces=n_faces,
            clip_start_frame=61, clip_end_frame=301, preroll_frames=60,
            garment_vertex_ranges={g["name"]: g["vertex_range"] for g in bm_meta["garments"]},
            garment_materials={g["name"]: g["mat"] for g in bm_meta["garments"]},
            drive="theta(t)=P0+2*pi*(6*(t/8)-0.4*sin(2*pi*t/8)), P0=1.36 rad; t<0 pre-roll: rest 1.5 s then 0.5 s Hermite spin-up to (theta=P0, omega=2.736 rad/s); 0.435..1.064 rev/s, periodic 8 s",
            sim_params=bm_meta["params"],
            metrics_summary=dict(vmax_frame=vmax_frame, vmean_peak=vmean_peak, loop_mean_pos_diff_m=loop_pos_diff,
                                 loop_max_pos_diff_m=loop_pos_max, per_garment=gar_stats,
                                 r_max_all=max(m["r_max"] for m in metrics), x_absmax_all=max(m["x_absmax"] for m in metrics),
                                 p95_stretch_max=max(m["p95_stretch"] for m in metrics), max_stretch_all=max(m["max_stretch"] for m in metrics),
                                 nan_total=sum(m["nan"] for m in metrics)),
            quad_indices_layout="n_faces*4 int32 row-major after frame data",
            rest_layout="rest_uvs n_verts*2 float32 then rest_positions n_verts*3 float32")
json_bytes = json.dumps(meta, separators=(",", ":")).encode("utf-8")
bin_path = os.path.join(OUT_DIR, "laundry_cache.bin")
with open(bin_path, "wb") as fh:
    fh.write(b"FCBLT001")
    fh.write(struct.pack("<4i", len(frames), n_verts, n_faces, len(json_bytes)))
    fh.write(json_bytes)
    for i in range(len(frames)):
        fh.write(pos_all[i].astype("<f4").tobytes())
        fh.write(nrm_all[i].astype("<f4").tobytes())
    fh.write(quads.astype("<i4").tobytes())
    fh.write(uvs.astype("<f4").tobytes())
    fh.write(rest.astype("<f4").tobytes())
with open(os.path.join(OUT_DIR, "cache_metrics.json"), "w") as fh:
    json.dump(dict(summary=meta["metrics_summary"], per_frame=metrics), fh, indent=1)
# standalone meta json too (for loader without parsing bin header)
with open(os.path.join(OUT_DIR, "cache_meta.json"), "w") as fh:
    json.dump(meta, fh, indent=1)
print("EXPORTED", bin_path, "%.1f MB" % (os.path.getsize(bin_path) / 1e6), "in %.1fs" % (time.time() - t0))
print("SUMMARY", json.dumps(meta["metrics_summary"]))
