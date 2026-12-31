"""
assemble_v2.py â€” merge v2 bake metadata, copy key outputs into
review/v5-plan/lighting-proof-v2, compute target image stats and build contact
sheets (targets + lightmap preview). System Python + PIL + numpy.

Run from bake/lighting: python scripts/assemble_v2.py
"""
import json
import os
import shutil
import sys
import time
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OUT = BASE / "out-v2"
REVIEW = BASE.parent.parent / "review" / "v5-plan" / "lighting-proof-v2"
sys.path.insert(0, str(HERE))
from preview_lightmaps import read_hdr_rle, tonemap  # noqa: E402

CAMS = ["hero", "closeup", "wide_window"]
LM_NAMES = ["lm_floor", "lm_ceiling", "lm_back_wall", "lm_left_wall", "lm_right_wall"]


def load(p):
    p = Path(p)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--review-dir", default=str(REVIEW))
    args = ap.parse_args()
    review = Path(args.review_dir).resolve()
    review.mkdir(parents=True, exist_ok=True)
    for pattern in ("target-*.png", "lm_*.hdr", "lightmap-preview.png", "v2-targets-sheet.png"):
        for f in review.glob(pattern):
            if f.is_file():
                f.unlink()

    targets = load(OUT / "targets" / "targets_v2.json")
    env = load(OUT / "env" / "env_meta.json")
    probes = load(OUT / "probes" / "probes_meta.json")
    lightmaps = load(OUT / "lightmaps" / "lightmaps_meta.json")
    manifest = load(OUT / "scene_manifest.json")
    glb = load(OUT / "real_set_export.json")

    copied = []

    def copy(src, name=None):
        src = Path(src)
        if not src.exists():
            return
        dst = review / (name or src.name)
        shutil.copy2(src, dst)
        copied.append((dst.name, dst.stat().st_size))

    for f in sorted((OUT / "targets").glob("target-*.png")):
        copy(f)
    copy(OUT / "targets" / "targets_v2.json")
    for f in ("env_equirect.hdr", "env_equirect_preview.png", "env_meta.json"):
        copy(OUT / "env" / f)
    for f in ("probes_sh_l2.json", "probes_meta.json"):
        copy(OUT / "probes" / f)
    for f in sorted((OUT / "lightmaps").glob("lm_*.hdr")):
        copy(f)
    copy(OUT / "lightmaps" / "lightmaps_meta.json")
    copy(OUT / "scene_manifest.json")
    copy(OUT / "real_set_export.json")

    # --- lightmap preview contact sheet ---
    lm_ok = False
    try:
        from PIL import Image
        tiles = []
        for n in LM_NAMES:
            p = OUT / "lightmaps" / f"{n}.hdr"
            if not p.exists():
                continue
            im = Image.fromarray(tonemap(read_hdr_rle(p), gain=5.0))
            im.thumbnail((360, 360), Image.LANCZOS)
            tile = Image.new("RGB", (368, 368), (18, 16, 14))
            tile.paste(im, ((368 - im.width) // 2, (368 - im.height) // 2))
            tiles.append(tile)
        if tiles:
            sheet = Image.new("RGB", (368 * 3, 368 * 2), (18, 16, 14))
            for i, t in enumerate(tiles):
                sheet.paste(t, ((i % 3) * 368, (i // 3) * 368))
            out = OUT / "lightmaps" / "lightmap-preview.png"
            sheet.save(out, optimize=True)
            copy(out)
            lm_ok = True
    except Exception as e:  # noqa
        print("[v2 assemble] lightmap preview error:", e)

    # --- target stats + contact sheet ---
    stats = {}
    sheet_ok = False
    try:
        import numpy as np
        from PIL import Image
        lum = lambda x: 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
        imgs = []
        for cam in CAMS:
            p = OUT / "targets" / f"target-{cam}.png"
            if not p.exists():
                continue
            a = np.asarray(Image.open(p).convert("RGB"), dtype=np.float32) / 255.0
            la = lum(a)
            stats[cam] = {"mean_srgb_lum": round(float(la.mean()), 4), "median": round(float(np.median(la)), 4),
                          "p05": round(float(np.percentile(la, 5)), 4), "p95": round(float(np.percentile(la, 95)), 4),
                          "mean_rgb": [round(float(v), 4) for v in a.reshape(-1, 3).mean(axis=0)]}
            imgs.append(Image.open(p).convert("RGB"))
        if imgs:
            w, h, gap = 360, 640, 8
            sheet = Image.new("RGB", (len(imgs) * w + (len(imgs) + 1) * gap, h + 2 * gap), (18, 16, 14))
            for i, im in enumerate(imgs):
                sheet.paste(im.resize((w, h), Image.LANCZOS), (gap + i * (w + gap), gap))
            out = review / "v2-targets-sheet.png"
            sheet.save(out, optimize=True)
            copied.append((out.name, out.stat().st_size))
            sheet_ok = True
    except Exception as e:  # noqa
        stats["error"] = str(e)

    merged = {
        "format": "filmcraft.film001.lighting_bake.v2",
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "summary": "v2 real-asset Cycles bake: curated CC0 Poly Haven room/garden kit + CC-BY-4.0 topfrank2013 hero washer in the Film 001 laundry room. Target stills (hero, closeup, wide_window), equirect .hdr env, SH L2 probe grid, static-shell GI lightmaps and real_set.glb + manifest. v1 blockout outputs remain intact under out/ and review/v5-plan/lighting-proof/.",
        "licences": {
            "tool": "Blender 4.5.9 LTS headless Cycles CPU (GPL tool, not linked into runtime)",
            "room_kit": "Poly Haven CC0 1.0 Universal (commercial use yes, no attribution required; courtesy credit recorded in manifest)",
            "washer": "Washing Machine by Francesco Coldesina (topfrank2013), CC-BY-4.0 â€” attribution required (credit text in scene_manifest.json)",
            "ai_or_paid": "none",
        },
        "coordinate_frame": "Three.js film metres, Y up; rear wall/window z=-0.6, opening x[-1.45,-0.55] y[0.95,2.05]; enclosed 3.0x3.8x2.6 m room; front wall never on camera.",
        "lighting_v2": {
            "sun": {"strength": 4.5, "color": [1.0, 0.96, 0.9], "angle_deg": 1.0, "toward": [-0.28, 0.788, -0.55], "elevation_deg_approx": 52},
            "sky": {"type": "NISHITA", "sun_disc": False, "elevation_deg": 52.0, "rotation_deg": 140.0, "background_strength": 3.5},
            "target_view": {"view_transform": "AgX", "look": "AgX - Base Contrast", "exposure_ev": 4.7},
            "change_vs_v1": "v1 used sun 4.0 / sky 2.5 / exposure +2.2 EV on bright blockout materials; v2 real textures are darker (beige wall mean linear albedo 0.34 vs 0.8, terracotta floor 0.07 vs 0.45), so sky fill (2.5->3.5), sun (4.0->4.5) and AgX exposure (+2.2->+4.7 EV) were raised and a Cycles window portal added for low-noise sky sampling through the window. Target stills use 128 spp + OIDN; env 96 spp; probes 32 spp; lightmaps 64 spp.",
        },
        "stages": {"targets": targets, "env": env, "probes": probes, "lightmaps": lightmaps, "manifest": manifest, "glb_export": glb},
        "target_stats": stats,
        "review_copies": [{"file": n, "bytes": s} for n, s in copied],
        "notes_limits": [
            "No sink basin/faucet model exists in the curated kit: painted_wooden_cabinet (scaled 0.86 m tall) sits under the window with its own dark wood top dressed with potted plant + watering can; no hand-modelled sink was added.",
            "Hero washer topfrank2013 CC-BY-4.0 has the door fixed open (source); door close/split is handled separately. Credit required in film description/ledger.",
            "island_tree_02 full 1.07M tris is used only for the three target stills; env/probes/lightmaps and real_set.glb use a decimated proxy (ratio 0.10).",
            "v1 hand-built sheer curtains dropped (no curtain model in kit); window is clean white frame/mullions + thin glass + white stucco sill/reveal.",
            "Ceiling, window frame/mullions, glass and skirting are set geometry with kit texture sets (no ceiling/window models in kit).",
            "Lightmaps are blurred (sigma 3.0 px) from 160 spp with a window portal; E = pi * bake (Cycles DIFFUSE direct+indirect returns incoming radiance/pi; no albedo division; sun patch channel-neutral at E ~ 1.49). Maps exclude splashback band/window reveal/skirting/front wall.",
            "Lighting sampling note: v2 targets need 128 spp + OIDN (cycles adaptive thr 0.012); at 24-48 spp the darker real PBR interior is very noisy and OIDN ACCURATE/albedo guides paint smeared/embossed patches instead of clean surfaces. If time-constrained, keep >=128 spp for targets.",
            "Wall/ceiling normalisation: beige_wall_001 uses constant roughness 0.9/0.95, specular 0.2/0.12, normal strength 0.12/0.05 (full plaster normal/roughness maps read as glossy smeared metal under daylight); washer uses clean white-enamel Principled over the source diffuse atlas instead of the derived GLB's Sketchfab spec-gloss/IOR-1000 setup.",
            "No v2 Three.js proof was rendered in this pass (not requested); v1 Three proof (env-IBL+sun + lightmap mode) remains the integration demonstration. v2 Three integration should re-calibrate exposure/environmentIntensity against the +4.7 EV AgX targets.",
            "real_set.glb has embedded textures downscaled to <=1024 px/JPEG q62 to keep size modest; use assets/staging sources for full 2K.",
        ],
    }
    (OUT / "bake_metadata_v2.json").write_text(json.dumps(merged, indent=2), encoding="utf-8")
    copy(OUT / "bake_metadata_v2.json")
    total = sum(s for _, s in copied)
    print(f"[v2 assemble] copied {len(copied)} files to {review} ({total/1024/1024:.1f} MB); targets sheet={sheet_ok}, lightmap preview={lm_ok}")
    for cam, st in stats.items():
        if isinstance(st, dict):
            print(f"   target {cam}: mean_lum {st['mean_srgb_lum']} rgb {st['mean_rgb']}")


if __name__ == "__main__":
    main()



