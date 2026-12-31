#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Restore a film's runtime picture assets (like ``npm install`` for assets).

Runtime assets under ``projects/<film>/public/assets/`` are deliberately NOT
committed to git: they are large CC0/CC-BY downloads and local Blender bake
outputs. Each film commits a small ``assets-manifest.json`` (SHA-256, bytes,
origin URL or rebuild recipe) instead.

What this script does:
  * verifies every manifest file already on disk (size + SHA-256);
  * downloads upstream files (Poly Haven CC0 direct URLs) into ``public/assets/``;
  * reproduces the 1024 px q86 cloth textures from Poly Haven 2K maps (Pillow);
  * reports derived Filmcraft outputs that cannot be downloaded and prints the
    local rebuild recipe/doc for each (they ship in the film transfer kit and
    are rebuilt with Blender scripts under ``bake/``).

It is idempotent: correct files are skipped. Never run it against a locked
scene's files expecting changes - a differing hash is treated as an error
unless you pass ``--force`` to repair it from the manifest.

Usage (from the repo root):
    python scripts/fetch_assets.py --film washing-machine-escape
    python scripts/fetch_assets.py --film washing-machine-escape --verify-only
    python scripts/fetch_assets.py --film washing-machine-escape --force
    python scripts/fetch_assets.py --manifest projects/<film>/assets-manifest.json --dest <dir>

Exit codes: 0 = all manifest files verified (or only derived files missing with
``--allow-missing-derived``), 1 = missing/mismatched files or errors, 2 = usage.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "filmcraft-asset-fetch/1.0 (+local studio script)"}
CHUNK = 1 << 20


class AssetError(RuntimeError):
    pass


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def is_valid(path: Path, entry: dict) -> bool:
    return (
        path.is_file()
        and path.stat().st_size == int(entry["bytes"])
        and sha256_file(path) == entry["sha256"]
    )


def fetch_url(url: str, retries: int = 3) -> bytes:
    last = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=180) as resp:
                return resp.read()
        except (urllib.error.URLError, OSError, TimeoutError) as exc:
            last = exc
            if attempt < retries:
                time.sleep(2 * attempt)
    raise AssetError(f"download failed after {retries} tries: {url} ({last})")


def write_atomic(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_bytes(data)
    part.replace(path)


def make_resized_jpg(source_bytes: bytes) -> bytes:
    try:
        from PIL import Image  # type: ignore
    except Exception as exc:  # pragma: no cover - environment specific
        raise AssetError(
            "Pillow is required to rebuild the 1024 px cloth textures: "
            "`python -m pip install pillow`"
        ) from exc
    im = Image.open(io.BytesIO(source_bytes)).convert("RGB")
    im = im.resize((1024, 1024), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=86, progressive=True)
    return buf.getvalue()


def restore_entry(entry: dict, dest_root: Path, force: bool) -> tuple[str, bytes]:
    """Return (status, downloaded_bytes); status in ok/downloaded/repaired/derived."""
    rel = entry["path"]
    target = dest_root / rel
    origin = entry["origin"]
    kind = origin["type"]

    if is_valid(target, entry) and not force:
        return "ok", b""

    if kind == "derived":
        return "derived-missing", b""

    existed = target.exists()
    if kind == "url":
        print(f"  [download] {rel} ({int(entry['bytes']) / 1048576:.1f} MB)")
        data = fetch_url(origin["url"])
    elif kind == "polyhaven-resize":
        print(f"  [make]     {rel} (1024px LANCZOS q86 from {origin['asset']})")
        source = fetch_url(origin["source_url"])
        data = make_resized_jpg(source)
    else:
        raise AssetError(f"unknown origin type {kind!r}")

    got = sha256_bytes(data)
    if got != entry["sha256"] or len(data) != int(entry["bytes"]):
        raise AssetError(
            f"hash/size mismatch for {rel}: expected {entry['sha256'][:16]} "
            f"({entry['bytes']} B), got {got[:16]} ({len(data)} B). "
            f"Upstream may have changed; check the manifest/source."
        )
    write_atomic(target, data)
    return ("repaired" if existed else "downloaded"), data


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Restore a film's runtime assets from its committed manifest.")
    ap.add_argument("--film", help="Project folder under projects/ (e.g. washing-machine-escape)")
    ap.add_argument("--manifest", type=Path, help="Explicit assets-manifest.json path (alternative to --film)")
    ap.add_argument("--dest", type=Path, help="Override destination assets dir (default: <project>/public/assets)")
    ap.add_argument("--verify-only", action="store_true", help="Check files only; download/rebuild nothing")
    ap.add_argument("--force", action="store_true", help="Re-download/rebuild even when a file already verifies")
    ap.add_argument(
        "--allow-missing-derived",
        action="store_true",
        help="Exit 0 when only local Blender bake outputs are missing (fresh clone without the transfer kit)",
    )
    args = ap.parse_args(argv)

    if args.manifest:
        manifest_path = args.manifest.resolve()
        project_dir = manifest_path.parent
    elif args.film:
        project_dir = ROOT / "projects" / args.film
        manifest_path = project_dir / "assets-manifest.json"
    else:
        ap.error("pass --film <project> or --manifest <path>")

    if not manifest_path.is_file():
        print(f"error: manifest not found: {manifest_path}", file=sys.stderr)
        return 1
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema") != "filmcraft.runtime-assets.v1":
        print(f"error: unexpected manifest schema: {manifest.get('schema')!r}", file=sys.stderr)
        return 1

    dest_root = (args.dest.resolve() if args.dest else project_dir / manifest.get("public_dir", "public/assets"))
    files = manifest.get("files", [])
    print(f"assets manifest: {manifest_path}")
    print(f"destination:     {dest_root}")
    print(f"mode:            {'verify only' if args.verify_only else 'restore/verify'}"
          + (" (force)" if args.force else ""))
    print(f"manifest files:  {len(files)}")

    counts = {"ok": 0, "downloaded": 0, "repaired": 0, "derived-missing": 0, "missing": 0, "mismatch": 0, "error": 0}
    downloaded_bytes = 0
    derived_missing: list[dict] = []
    errors: list[str] = []

    for entry in files:
        rel = entry["path"]
        target = dest_root / rel
        origin = entry["origin"]
        try:
            if args.verify_only:
                if is_valid(target, entry):
                    counts["ok"] += 1
                elif origin["type"] == "derived":
                    counts["missing" if not target.exists() else "mismatch"] += 1
                    derived_missing.append(entry)
                elif target.exists():
                    counts["mismatch"] += 1
                    print(f"  [mismatch] {rel}")
                else:
                    counts["missing"] += 1
                    print(f"  [missing]  {rel}")
                continue

            status, data = restore_entry(entry, dest_root, args.force)
            if status == "derived-missing":
                if target.exists():
                    counts["mismatch"] += 1
                    print(f"  [mismatch] {rel} (derived file differs from manifest; see recipe below)")
                else:
                    counts["derived-missing"] += 1
                derived_missing.append(entry)
            else:
                counts[status] += 1
                downloaded_bytes += len(data)
        except (AssetError, OSError) as exc:
            counts["error"] += 1
            msg = f"{rel}: {exc}"
            errors.append(msg)
            print(f"  [error]    {msg}")

    print()
    if args.verify_only:
        print(f"verified: {counts['ok']}/{len(files)} files ok, missing={counts['missing']}, mismatch={counts['mismatch']}")
    else:
        print(
            f"verified {counts['ok']} ok, downloaded {counts['downloaded']} "
            f"({downloaded_bytes / 1048576:.1f} MB), repaired {counts['repaired']}, "
            f"derived missing {counts['derived-missing']}, errors {counts['error']}"
        )

    if derived_missing:
        print("\nDerived Filmcraft outputs not downloadable from upstream (rebuild recipe):")
        groups: dict[tuple[str, str], list[str]] = {}
        for entry in derived_missing:
            o = entry["origin"]
            groups.setdefault((o.get("recipe_doc", "?"), o.get("note", "")), []).append(entry["path"])
        for (doc, note), paths in groups.items():
            print(f"  - {doc}")
            if note:
                print(f"    {note}")
            for p in paths:
                print(f"    missing: {p}")
        print(
            "\nOn the film laptops these derived files are already present (transfer kit). "
            "For a fresh clone, rebuild with the scripts/docs above or restore from the kit."
        )

    if errors:
        print("\nErrors:")
        for msg in errors:
            print(f"  - {msg}")
        return 1

    bad = counts["missing"] + counts["mismatch"]
    if bad and args.verify_only:
        return 1
    if counts["derived-missing"] and not args.allow_missing_derived:
        return 1
    if counts["missing"] or counts["mismatch"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
