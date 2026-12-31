"""
export_blockout.py — export the static room blockout as a GLB in Three.js coords.

Usage:
  blender.exe -b --factory-startup --python scripts/export_blockout.py -- --out out/blockout.glb

Notes:
  * export_yup=True + Blender(x,-z,y) mapping puts every mesh back in the film's
    Three.js coordinate frame (metres, Y up).
  * Modifiers (bevel/solidify) are applied by the exporter (export_apply=True).
  * Custom properties (`film_role`, `film_group`) are carried in glTF extras.
  * Procedural Cycles materials (tile grid, foliage noise) cannot travel through
    glTF as nodes; the Three.js proof overrides materials by Blender material
    name with matching MeshStandard/Physical materials + a world-space tile shader.
"""
import bpy
import os
import sys
import json
import time
import argparse

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import room_blockout as rb  # noqa: E402


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/blockout.glb")
    args = ap.parse_args(argv)
    out = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    scene, info = rb.build_all()
    # export mesh objects only (no cameras/lights/world); film_role stays in extras
    t0 = time.time()
    bpy.ops.export_scene.gltf(
        filepath=out,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_yup=True,
        export_extras=True,
        export_cameras=False,
        export_lights=False,
        export_animations=False,
        export_skins=False,
        export_morph=False,
        export_materials="EXPORT",
        export_image_format="AUTO",
        export_texcoords=True,
        export_normals=True,
    )
    dt = time.time() - t0
    names = sorted(o.name for o in bpy.data.objects if o.type == "MESH")
    roles = sorted({str(o.get("film_role", "")) for o in bpy.data.objects if o.type == "MESH"})
    meta = {
        "stage": "glb_export",
        "file": os.path.basename(out),
        "bytes": os.path.getsize(out),
        "mesh_objects": len(names),
        "materials": sorted(m.name for m in bpy.data.materials if m.users > 0),
        "film_roles": roles,
        "export_seconds": round(dt, 2),
        "coordinate_frame": "Three.js metres, Y up (x_three = x_blender, y_three = z_blender, z_three = -y_blender)",
        "up_axis": "+Y",
        "front_axis": "+Z (toward camera / open side; rear wall at z=-0.6)",
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    meta_path = os.path.join(os.path.dirname(out), "blockout_export.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print("[export] wrote", out, meta["bytes"], "bytes,", len(names), "meshes in", round(dt, 2), "s")


if __name__ == "__main__":
    main()
