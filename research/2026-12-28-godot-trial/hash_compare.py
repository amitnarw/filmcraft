"""Compare two Godot Movie Maker PNG sequences frame-by-frame (SHA-256).

Usage: python hash_compare.py <dir_a> <dir_b>
Exit 0 = every frame byte-identical, 1 = any difference.
"""
import hashlib
import sys
from pathlib import Path


def hashes(directory: Path) -> dict[str, str]:
    result = {}
    for path in sorted(directory.glob("frame*.png")):
        result[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def main() -> int:
    a = hashes(Path(sys.argv[1]))
    b = hashes(Path(sys.argv[2]))
    names = sorted(set(a) | set(b))
    diffs = [n for n in names if a.get(n) != b.get(n)]
    print(f"frames_a={len(a)} frames_b={len(b)} identical={len(names) - len(diffs)} differ={len(diffs)}")
    for n in diffs[:20]:
        print(f"DIFF {n}: {a.get(n, '-'):12} vs {b.get(n, '-')[:12]}")
    return 1 if diffs else 0


if __name__ == "__main__":
    raise SystemExit(main())
