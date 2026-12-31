"""
assemble_metadata.py — merge bake stage metadata, copy review proof artefacts,
compute target-vs-Three luminance stats and build a side-by-side comparison sheet.

Run with system Python (stdlib + PIL + numpy) from bake/lighting:
  python scripts/assemble_metadata.py
"""
import json
import shutil
import time
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OUT = BASE / "out"
REVIEW = BASE.parent.parent / "review" / "v5-plan" / "lighting-proof"
CAMS = ["hero", "closeup", "wide_window", "high_cheat"]


def load(p):
    p = Path(p)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--review-dir", default=str(REVIEW))
    args = ap.parse_args()
    review = Path(args.review_dir).resolve()
    review.mkdir(parents=True, exist_ok=True)
    # clean stale proof images so the review folder only shows the current bake
    for pattern in ("target-*.png", "three-proof-*.png", "lm_*.hdr", "lightmap-preview.png", "comparison-sheet.png"):
        for f in review.glob(pattern):
            if f.is_file():
                f.unlink()

    targets = load(OUT / "targets" / "targets.json")
    env = load(OUT / "env" / "env_meta.json")
    probes = load(OUT / "probes" / "probes_meta.json")
    lightmaps = load(OUT / "lightmaps" / "lightmaps_meta.json")
    glb = load(OUT / "blockout_export.json")
    proof_env = load(OUT / "three-proof" / "three_proof_meta.json")
    proof_lm = load(OUT / "three-proof-lm" / "three_proof_meta.json")

    copied = []

    def copy(src, dst_name=None):
        src = Path(src)
        if not src.exists():
            return
        dst = review / (dst_name or src.name)
        shutil.copy2(src, dst)
        copied.append((dst.name, dst.stat().st_size))

    for f in sorted((OUT / "targets").glob("target-*.png")):
        copy(f)
    copy(OUT / "targets" / "targets.json")
    for f in ("env_equirect.hdr", "env_equirect_preview.png", "env_meta.json"):
        copy(OUT / "env" / f)
    for f in ("probes_sh_l2.json", "probes_meta.json"):
        copy(OUT / "probes" / f)
    for f in sorted((OUT / "lightmaps").glob("lm_*.hdr")):
        copy(f)
    copy(OUT / "lightmaps" / "lightmaps_meta.json")
    copy(OUT / "lightmaps" / "lightmap-preview.png")
    copy(OUT / "blockout_export.json")
    for f in sorted((OUT / "three-proof").glob("three-proof-*.png")):
        copy(f)
    copy(OUT / "three-proof" / "three_proof_meta.json", "three_proof_env_meta.json")
    for f in sorted((OUT / "three-proof-lm").glob("three-proof-*.png")):
        copy(f)
    copy(OUT / "three-proof-lm" / "three_proof_meta.json", "three_proof_lm_meta.json")

    stats = {}
    sheet_ok = False
    try:
        import numpy as np
        from PIL import Image
        lum = lambda x: 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]

        def img_stats(a):
            la = lum(a)
            return {
                "mean_srgb_lum": round(float(la.mean()), 4),
                "median": round(float(np.median(la)), 4),
                "p05": round(float(np.percentile(la, 5)), 4),
                "p95": round(float(np.percentile(la, 95)), 4),
                "mean_rgb": [round(float(v), 4) for v in a.reshape(-1, 3).mean(axis=0)],
            }

        rows = []
        for cam in CAMS:
            tp = OUT / "targets" / f"target-{cam}.png"
            pe = OUT / "three-proof" / f"three-proof-{cam}.png"
            pl = OUT / "three-proof-lm" / f"three-proof-{cam}-lm.png"
            if not tp.exists():
                continue
            ta = np.asarray(Image.open(tp).convert("RGB"), dtype=np.float32) / 255.0
            entry = {"target": img_stats(ta)}
            if pe.exists():
                ea = np.asarray(Image.open(pe).convert("RGB"), dtype=np.float32) / 255.0
                entry["three_env_sun"] = img_stats(ea)
                entry["ratio_env_sun"] = round(float(lum(ea).mean() / lum(ta).mean()), 3)
            if pl.exists():
                la = np.asarray(Image.open(pl).convert("RGB"), dtype=np.float32) / 255.0
                entry["three_lightmap"] = img_stats(la)
                entry["ratio_lightmap"] = round(float(lum(la).mean() / lum(ta).mean()), 3)
            stats[cam] = entry
            rows.append((cam, Image.open(tp).convert("RGB"),
                         Image.open(pe).convert("RGB") if pe.exists() else None,
                         Image.open(pl).convert("RGB") if pl.exists() else None))
        if rows:
            w, h, gap = 300, 533, 8
            cols = 3
            sheet = Image.new("RGB", (cols * w + (cols + 1) * gap, (h + gap) * len(rows) + gap), (18, 16, 14))
            for i, (cam, ta, te, tl) in enumerate(rows):
                y = gap + i * (h + gap)
                sheet.paste(ta.resize((w, h), Image.LANCZOS), (gap, y))
                if te is not None:
                    sheet.paste(te.resize((w, h), Image.LANCZOS), (gap * 2 + w, y))
                if tl is not None:
                    sheet.paste(tl.resize((w, h), Image.LANCZOS), (gap * 3 + 2 * w, y))
            sheet.save(review / "comparison-sheet.png", optimize=True)
            copied.append(("comparison-sheet.png", (review / "comparison-sheet.png").stat().st_size))
            sheet_ok = True
    except Exception as e:  # noqa
        stats["error"] = str(e)

    merged = {
        "format": "filmcraft.film001.lighting_bake.v1",
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "summary": "Cycles CPU path-traced window-light bake proof on the enclosed Film 001 laundry-room blockout. Final frames remain Three.js/Remotion; this folder holds target stills, IBL equirect, SH probe grid, static-shell GI lightmaps, a Three.js env-IBL+sun proof and a Three.js lightmap proof.",
        "licences": "Blender 4.5.9 LTS used as a headless bake tool (GPL, not linked into the film runtime); all baked outputs are Filmcraft originals. No third-party assets, no AI generation.",
        "coordinate_frame": "Three.js film metres, Y up; rear wall/window at z=-0.6 (opening x[-1.45,-0.55], y[0.95,2.05]); washer hero x[-0.3,0.3] y[0.06,0.85] z[-0.55,0]; room closed to 3.0 x 3.8 x 2.6 m for physical GI (front wall and full-depth side walls added; front wall is never on camera).",
        "stages": {
            "blockout_glb": glb, "targets": targets, "env_panorama": env,
            "probes_sh": probes, "lightmaps": lightmaps,
            "three_proof_env_sun": proof_env, "three_proof_lightmap": proof_lm,
        },
        "proof_comparison_stats": stats,
        "review_copies": [{"file": n, "bytes": s} for n, s in copied],
        "calibration_notes": [
            "Target stills: Cycles AgX, Base Contrast, exposure +2.2 EV, 540x960, 64 spp (adaptive thr 0.02, min 16) + OIDN ACCURATE. Sun lamp 4.0 W/m2, sun direction toward (-0.28, 0.788, -0.55) (elev ~52 deg), sun color (1.0,0.96,0.90), angular diameter 1.0 deg; Nishita sky (no sun disc) at background strength 2.5. Window/garden clips toward white like a real interior daylight exposure.",
            "Env equirect: 1024x512 Radiance RGBE (.hdr), scene-linear, Standard view / 0 EV, same sun+sky; OIDN. Preview PNG uses the target AgX exposure for eyeballing only.",
            "Three env+sun proof: exposure 4.0 (ACESFilmic), environmentIntensity 0.45, sun DirectionalLight intensity 4.0 (same W/m2 scale as Cycles sun), sun shadow 2048 PCF soft; bloom 0.35/0.85/0.55, vignette 0.45/0.30. Mean sRGB luminance within ~5-9% of target on hero/wide_window/high_cheat; closeup is brighter mainly because the glass door reflection of the env map is sharper/stronger than the olive-tinted Cycles pane. Three is cooler/bluer than AgX target (tone-map difference).",
            "Three lightmap proof: static shell (floor, ceiling, back/left/right walls) uses baked GI lightMap (lmi 0.42) and low shell envMapIntensity 0.08; dynamic bodies keep env IBL (environmentIntensity 0.28) + DirectionalLight 1.0; SH probes add a weak ambient emissive to washer body/front. Mean luminance within ~8-17% of target.",
            "Sky backdrop plane is added in both Three proofs because Three scene.background stays black; it approximates the Nishita world sky visible through the window (radiance tuned so the window reads bright-white without blowing the bloom).",
            "Probe SH grid is radiance coefficients (Three SphericalHarmonics3 order, y-up); irradiance E(n)=sum_lm A_l L_lm Y_lm(n), A0=pi, A1=2pi/3, A2=pi/4. 125 probes, 5x5x5, x[-1.1..1.1], y[0.2..2.15], z[0.2..2.4].",
        ],
    }
    (OUT / "bake_metadata.json").write_text(json.dumps(merged, indent=2), encoding="utf-8")
    shutil.copy2(OUT / "bake_metadata.json", review / "bake_metadata.json")
    print(f"[assemble] wrote {OUT/'bake_metadata.json'} and copied {len(copied)+1} files to {review}")
    total = sum(s for _, s in copied) + (review / "bake_metadata.json").stat().st_size
    print(f"[assemble] review folder total {total/1024/1024:.2f} MB; comparison sheet={sheet_ok}")
    for cam, st in stats.items():
        if isinstance(st, dict) and "target" in st:
            msg = f"   {cam}: target {st['target']['mean_srgb_lum']}"
            if "three_env_sun" in st:
                msg += f" | env+sun {st['three_env_sun']['mean_srgb_lum']} (x{st['ratio_env_sun']})"
            if "three_lightmap" in st:
                msg += f" | lightmap {st['three_lightmap']['mean_srgb_lum']} (x{st['ratio_lightmap']})"
            print(msg)


if __name__ == "__main__":
    main()
