"""
build_scene_v2.py â€” reproducible real-asset v2 scene builder + GLB export + manifest
(+ optional Cycles preview still for iteration).

Usage:
  blender -b --factory-startup --python scripts/build_scene_v2.py -- \
      --out-v2 out-v2 [--export-glb 1] [--manifest 1] \
      [--preview 1 --camera hero --width 270 --height 480 --samples 16 --exposure 2.2]
"""
import bpy
import os
import sys
import json
import time
import argparse
import platform

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import room_blockout as rb  # noqa: E402
import room_v2 as rv  # noqa: E402


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-v2", default="out-v2")
    ap.add_argument("--export-glb", type=int, default=1)
    ap.add_argument("--glb-garden-lod", type=float, default=0.10, help="tree decimate ratio for GLB")
    ap.add_argument("--glb-texture-max", type=int, default=1024, help="downscale embedded GLB textures to this max edge (keeps GLB modest)")
    ap.add_argument("--manifest", type=int, default=1)
    ap.add_argument("--preview", type=int, default=0)
    ap.add_argument("--camera", default="hero")
    ap.add_argument("--width", type=int, default=270)
    ap.add_argument("--height", type=int, default=480)
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--exposure", type=float, default=rv.V2_EXPOSURE_EV)
    ap.add_argument("--sun-strength", type=float, default=rv.V2_SUN_STRENGTH)
    ap.add_argument("--sky-strength", type=float, default=rv.V2_SKY_STRENGTH)
    ap.add_argument("--preview-dir", default="tmp")
    return ap.parse_args(argv)


def main():
    args = parse_args()
    out = os.path.abspath(args.out_v2)
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    sky = dict(rb.SKY); sky["background_strength"] = args.sky_strength
    scene, info = rv.build_all_v2(garden_lod=bool(args.export_glb) if args.export_glb else False,
                                  sun_strength=args.sun_strength, sky=sky)

    export_meta = None
    if args.export_glb:
        glb_path = os.path.join(out, "real_set.glb")
        mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
        roles = sorted({str(o.get("film_role", "")) for o in mesh_objs})
        # downscale embedded textures for a modest GLB (source staging keeps the 2K originals)
        scaled = 0
        for img in bpy.data.images:
            if img.size[0] > args.glb_texture_max or img.size[1] > args.glb_texture_max:
                w, h = img.size
                if w >= h:
                    nw, nh = args.glb_texture_max, max(1, round(h * args.glb_texture_max / w))
                else:
                    nw, nh = max(1, round(w * args.glb_texture_max / h)), args.glb_texture_max
                img.scale(nw, nh)
                scaled += 1
        print(f"[v2 export] downscaled {scaled} images to <= {args.glb_texture_max}px for GLB")
        t_export = time.time()
        kwargs = dict(
            filepath=glb_path, export_format="GLB", use_selection=False, export_apply=True,
            export_yup=True, export_extras=True, export_cameras=False, export_lights=False,
            export_animations=False, export_skins=False, export_morph=False,
            export_materials="EXPORT", export_image_format="JPEG", export_image_quality=62,
            export_texcoords=True, export_normals=True,
        )
        try:
            bpy.ops.export_scene.gltf(**kwargs)
        except TypeError as e:
            print("[v2 export] retry without image quality args:", e)
            kwargs.pop("export_image_quality", None)
            bpy.ops.export_scene.gltf(**kwargs)
        export_meta = {
            "file": os.path.basename(glb_path), "bytes": os.path.getsize(glb_path),
            "export_seconds": round(time.time() - t_export, 1),
            "mesh_objects": len(mesh_objs), "film_roles": roles,
            "garden_tree_decimate_ratio": args.glb_garden_lod,
            "texture_max_edge": args.glb_texture_max,
            "coordinate_frame": "Three.js film metres, Y up (x=x_blender, y=z_blender, z=-y_blender); rear wall z=-0.6",
            "note": "Curated real-asset scene for Three.js integration; Poly Haven models + texture sets CC0, hero washer topfrank2013 CC-BY-4.0 (credit required). Some glTF material fidelity (specular/transmission) may be approximated by Blender's exporter; Three.js integration can also use the same sources directly.",
        }
        with open(os.path.join(out, "real_set_export.json"), "w", encoding="utf-8") as f:
            json.dump(export_meta, f, indent=2)
        print("[v2 export] wrote", glb_path, export_meta["bytes"], "bytes in", export_meta["export_seconds"], "s")

    if args.manifest:
        manifest = {
            "format": "filmcraft.film001.lighting_bake.v2.manifest",
            "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "blender_version": bpy.app.version_string,
            "platform": platform.platform(),
            "scene": info,
            "glb_export": export_meta,
            "provenance": {
                "washer": {
                    "asset": "Washing Machine (topfrank2013 / Francesco Coldesina)",
                    "source": "https://sketchfab.com/3d-models/washing-machine-67549616d13246cfb1a540f9d6969078",
                    "licence": "CC-BY-4.0 (attribution required: Francesco Coldesina / topfrank2013)",
                    "file_used": "assets/derived/washer/topfrank-hero.glb (normalized 0.85 m tall, 26 welded components, PBR-converted by manager)",
                    "changes": "scaled/normalized to 0.85 m tall, welded, PBR-converted; rotated -90 deg to face film +Z for the laundry room; door fixed open",
                },
                "room_kit": {
                    "source": "Poly Haven (https://polyhaven.com), downloaded kit in assets/staging/room (manifest.json: 66 assets, CC0 1.0 Universal)",
                    "licence": "CC0 1.0 Universal, commercial use yes, no attribution required (courtesy credit Poly Haven creators)",
                    "assets_used": sorted({a["asset_id"] for a in info["assets"]}) + [
                        "beige_wall_001", "terracotta_floor_tiles", "long_white_tiles", "painted_concrete_02",
                        "white_stucco", "whitewashed_brick", "leafy_grass"],
                },
                "ai_or_paid": "none",
            },
            "scale_rules": {
                "painted_wooden_cabinet": "uniform scale 0.86/1.181 = 0.7276 (height 0.86 m), back against rear wall, centred x=-1.0",
                "steel_frame_shelves_01": "uniform scale 0.1 (glTF raw is 10x too large) -> 1.097 x 2.14 x 0.502 m, base y=0, x=0.89",
                "topfrank-hero.glb": "already 0.85 m tall; rot -90 deg (source front +X -> film +Z), body back at z=-0.548, open door reaches z=+0.308",
                "bottles/clock/picture/plant/basket/watering can/power box": "native glTF metres scale 1.0 (plant pot scale 0.56), see scene.assets positions",
                "island_tree_02": "scale 1.0, pos (-2.30,-0.10,-4.55), rot Y 18 deg; full 1.07M tris for targets; decimate 0.10 (collapse) for env/probes/lightmaps/GLB (frames the window view; full tree + window portal for sampling)",
                "shrub_02": "scale 0.50, pos (-1.35,0.26,-3.95); celandine_01 scale 1.20 pos (-1.10,-0.10,-2.65); fern_02 scale 0.78 pos (-1.45,-0.10,-1.95)",
            },
            "known_gaps": [
                "No sink basin or faucet model exists in the curated kit; painted_wooden_cabinet stands under the window with its own wood top dressed with plant + watering can; sink/faucet remains a gap.",
                "Full island_tree_02 (1.07M tris) is used only in target stills; proxy decimate 0.10 for env/probes/lightmaps/GLB.",
                "No curtain/blind model in kit; v1 hand-built sheer curtains dropped (cleaner real-kit window).",
                "Ceiling and window frame/glass/sill remain simple set geometry + texture sets (no ceiling/window model in kit).",
                "washers open door is fixed open in source (lighting proof only).",
                "Material normalisation for Cycles: beige_wall_001 walls/ceiling use constant roughness (0.90/0.95), specular 0.20/0.12 and reduced normal strength (0.12/0.05) because the full-strength plaster normal map + arm roughness read as glossy embossed smears; terracotta floor/other sets keep mapped roughness.",
                "Washer material override: derived GLB carries Sketchfab specular-gloss extension (KHR specularColorTexture + IOR 1000) which Cycles imports as a mirror/mottled metal; v2 builds a clean washer_enamel_pbr Principled material from the source diffuse atlas WM_End1_diffuse.png (roughness 0.26, coat 0.18). Derived GLB itself is untouched; Three.js integration can use its own PBR conversion or this recipe.",
                "real_set.glb: embedded textures downscaled to <=1024 px, JPEG quality 62, garden tree decimated ratio 0.10 to keep size modest; use assets/staging 2K sources for final Three.js integration.",
            ],
        }
        with open(os.path.join(out, "scene_manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2)
        print("[v2] manifest written")

    if args.preview:
        pdir = os.path.abspath(args.preview_dir)
        os.makedirs(pdir, exist_ok=True)
        rb.setup_cycles(scene, width=args.width, height=args.height, samples=args.samples,
                        adaptive_threshold=0.05, adaptive_min_samples=8, denoise=True,
                        view_transform="AgX", look="AgX - Base Contrast", exposure_ev=args.exposure)
        scene.cycles.use_light_tree = False
        cams = rv.parsed_cameras()
        spec = cams[args.camera]
        cam = rb.add_camera(scene, scene.collection, "cam_" + args.camera, spec["pos"], spec["target"], spec["fov"], spec["roll"])
        scene.camera = cam
        fpath = os.path.join(pdir, f"v2-preview-{args.camera}.png")
        scene.render.filepath = fpath
        t1 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"[v2 preview] {args.camera} {args.width}x{args.height} {args.samples}spp: {time.time()-t1:.1f}s -> {fpath}")
    print(f"[v2] total {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()

