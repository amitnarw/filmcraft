"""
render_proof.py — local static server + headless Chrome (Playwright, system Python)
screenshots for the Three.js baked-lighting proof. Local only, no network.

Usage (from bake/lighting):
  python scripts/three_proof/render_proof.py ^
      --out ../../../review/v5-plan/lighting-proof ^
      --cams hero,closeup,wide_window,high_cheat ^
      --exposure 4.0 --env 0.45 --sun 4.0 [--probes 1] [--tag "..."]

Requires: Python 3 with playwright + an installed Chrome/Edge executable
(uses C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe by default).
"""
import argparse
import functools
import http.server
import json
import os
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIGHTING_DIR = HERE.parent.parent
PROJECT_DIR = LIGHTING_DIR.parent.parent
THREE_DIR = PROJECT_DIR / "node_modules" / "three"
OUT_DIR = LIGHTING_DIR / "out"
PROOF_DIR = HERE


class Handler(http.server.BaseHTTPRequestHandler):
    routes = [("/proof/", PROOF_DIR), ("/three/", THREE_DIR), ("/out/", OUT_DIR)]

    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        if path == "/":
            self.send_response(302)
            self.send_header("Location", "/proof/index.html" + ("?" + self.path.split("?", 1)[1] if "?" in self.path else ""))
            self.end_headers()
            return
        for prefix, root in self.routes:
            if path.startswith(prefix):
                rel = path[len(prefix):].lstrip("/")
                fp = (root / rel).resolve()
                if not str(fp).lower().startswith(str(root.resolve()).lower()) or not fp.is_file():
                    self.send_response(404)
                    self.end_headers()
                    return
                ext = fp.suffix.lower()
                ctype = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
                         ".mjs": "text/javascript; charset=utf-8", ".json": "application/json",
                         ".hdr": "application/octet-stream", ".glb": "model/gltf-binary",
                         ".png": "image/png", ".css": "text/css"}.get(ext, "application/octet-stream")
                data = fp.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(data)
                return
        self.send_response(404)
        self.end_headers()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT_DIR / "three-proof"))
    ap.add_argument("--cams", default="hero,closeup,wide_window,high_cheat")
    ap.add_argument("--exposure", default="4.0")
    ap.add_argument("--env", default="0.45")
    ap.add_argument("--sun", default="4.0")
    ap.add_argument("--envrot", default="")
    ap.add_argument("--probes", default="0")
    ap.add_argument("--probek", default="")
    ap.add_argument("--lm", default="0")
    ap.add_argument("--lmi", default="")
    ap.add_argument("--lme", default="")
    ap.add_argument("--tag", default="")
    ap.add_argument("--chrome", default=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    ap.add_argument("--port", type=int, default=8137)
    args = ap.parse_args()
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    cams = [c.strip() for c in args.cams.split(",") if c.strip()]

    server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    th = threading.Thread(target=server.serve_forever, daemon=True)
    th.start()
    print(f"[proof] server http://127.0.0.1:{args.port} out={out_dir} exposure={args.exposure} env={args.env} sun={args.sun} probes={args.probes}")

    from playwright.sync_api import sync_playwright
    timings, notes = {}, []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=args.chrome, headless=True,
            args=["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-webgl", "--disable-gpu-sandbox",
                  "--enable-unsafe-swiftshader", "--hide-scrollbars", "--force-device-scale-factor=1"])
        for cam in cams:
            ctx = browser.new_context(viewport={"width": 540, "height": 960}, device_scale_factor=1)
            page = ctx.new_page()
            logs = []
            page.on("console", lambda m, logs=logs: logs.append(f"{m.type}: {m.text}"))
            page.on("pageerror", lambda e, logs=logs: logs.append(f"PAGEERROR: {e}"))
            qs = f"cam={cam}&exposure={args.exposure}&env={args.env}&sun={args.sun}&probes={args.probes}"
            if args.envrot:
                qs += f"&envrot={args.envrot}"
            if args.probek:
                qs += f"&probek={args.probek}"
            if args.lm == "1":
                qs += "&lm=1"
            if args.lmi:
                qs += f"&lmi={args.lmi}"
            if args.lme:
                qs += f"&lme={args.lme}"
            t0 = time.time()
            page.goto(f"http://127.0.0.1:{args.port}/proof/index.html?{qs}", wait_until="load", timeout=60000)
            try:
                page.wait_for_function("window.__proofReady === true", timeout=90000)
            except Exception as e:
                notes.append(f"{cam}: wait failed: {e}; title={page.title()}")
            page.wait_for_timeout(400)
            suffix = f"-{args.tag}" if args.tag else ""
            shot = out_dir / f"three-proof-{cam}{suffix}.png"
            page.screenshot(path=str(shot))
            dt = time.time() - t0
            timings[cam] = round(dt, 2)
            title = page.title()
            print(f"[proof] {cam}: {dt:.1f}s title='{title}' -> {shot}")
            for line in logs:
                if "error" in line.lower() or "warn" in line.lower() or line.startswith("PAGEERROR") or "[probe]" in line:
                    print("   ", line[:300])
            notes.extend([f"{cam}: {line[:200]}" for line in logs if line.startswith("PAGEERROR") or line.startswith("error")])
            ctx.close()
        browser.close()
    server.shutdown()

    meta_dir = out_dir
    meta_dir.mkdir(parents=True, exist_ok=True)
    meta = {
        "stage": "three_proof", "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "cams": cams, "exposure": float(args.exposure), "environmentIntensity": float(args.env),
        "sunIntensity": float(args.sun), "lightmapsDemo": args.lm == "1",
        "lightMapIntensity": float(args.lmi) if args.lmi else None,
        "shellEnvMapIntensity": float(args.lme) if args.lme else None,
        "probesDemo": args.probes == "1",
        "resolution": [540, 960], "timings_seconds": timings, "out_dir": str(out_dir),
        "three": "three r178 (project node_modules)", "headless": "Chrome via Playwright python, ANGLE d3d11",
        "post": "RenderPass -> UnrealBloom(0.35, r0.55, thr0.85) -> vignette(0.45/0.30) -> OutputPass ACESFilmic; DoF/grain off",
        "sky_backdrop": "proof-only gradient plane approximating the Cycles Nishita sky visible through the window (Three scene.background is black)",
        "notes": notes,
    }
    (meta_dir / "three_proof_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("[proof] done", json.dumps(timings), ("NOTES: " + "; ".join(notes)) if notes else "")


if __name__ == "__main__":
    main()
