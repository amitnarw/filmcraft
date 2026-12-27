#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Filmcraft SKILL.md validator.

Validates one or more Agent Skills (SKILL.md files): YAML frontmatter with
``name`` + ``description``, kebab-case name matching its folder, description
length / trigger heuristics, SKILL.md line-count and byte-size sanity, and
dangling relative Markdown links.

Usage:
    python validate_skill.py                       # Filmcraft/skills (top level)
    python validate_skill.py --all                 # include nested/vendor skills
    python validate_skill.py path/to/skill         # single skill folder or SKILL.md
    python validate_skill.py path/to/skills --all --json

Exit codes: 0 = PASS/WARN only, 1 = at least one FAIL, 2 = usage/env error.

Attribution / licence
---------------------
Clean-room adaptation of validation and packaging-sanity concepts from
Anthropic's ``anthropics/skills`` repository (commit 719bc4d7, 22 Dec 2026),
specifically ``skills/skill-creator/scripts/quick_validate.py`` and
``package_skill.py``. Copyright 2026 Anthropic, PBC. Licensed under the
Apache License, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).
This is an independent implementation for Filmcraft, not a copy: checks and
thresholds have been extended (folder/name match, description trigger
heuristics, size sanity, relative-link checking, multi-skill discovery,
table/JSON output). See the skill-creator LICENSE.txt for the full licence.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

try:
    import yaml
except ImportError:  # pragma: no cover - environment guard
    print(
        "ERROR: PyYAML is required (python -m pip install pyyaml).",
        file=sys.stderr,
    )
    sys.exit(2)

DEFAULT_SKILLS_DIR = Path(__file__).resolve().parent.parent / "skills"

ALLOWED_KEYS = {
    "name",
    "description",
    "license",
    "allowed-tools",
    "metadata",
    "compatibility",
}

# Lowercase kebab-case: alphanumerics separated by single hyphens.
KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

# A description should tell the model WHEN to pick the skill, not just what it is.
TRIGGER_RE = re.compile(
    r"\b(?:"
    r"use\s+(?:when|whenever|for|before|after|this|to|on|in|if|during|while)"
    r"|when(?:ever)?\b"
    r"|before\b"
    r"|after\b"
    r"|trigger(?:s|ed|ing)?\b"
    r"|run\s+(?:when|whenever|before|after|this|until)"
    r"|apply\s+(?:when|before|to|during)"
    r"|if\s+(?:the\s+)?(?:user|you|a|an|it|the|any)\b"
    r"|for\s+(?:any|each|every|all|when|films?|videos?|scripts?|shots?|scenes?)\b"
    r")",
    re.IGNORECASE,
)

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv"}

# Markdown inline links/images: [text](target "optional title") or ![alt](target)
INLINE_LINK_RE = re.compile(
    r"!?\[[^\]]*\]\(\s*(<[^>]*>|[^)\s]+)(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)"
)
# Reference-style definitions: [id]: target "optional title"
REF_LINK_RE = re.compile(
    r"^[ \t]{0,3}\[[^\]]+\]:[ \t]*(<[^>]*>|\S+)", re.MULTILINE
)
SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
PLACEHOLDER_RE = re.compile(r"[<>{}*$|]|\.\.\.|\[.*?\]")
FENCE_RE = re.compile(r"^[ \t]{0,3}(```|~~~)")


def rel_display(path: Path, base: Path | None) -> str:
    if base is not None:
        try:
            return path.resolve().relative_to(base.resolve()).as_posix()
        except ValueError:
            pass
    return str(path)


def discover(target: Path, include_nested: bool) -> list[Path]:
    target = target.resolve()
    if target.is_file():
        return [target]
    if not target.is_dir():
        raise FileNotFoundError(f"Path not found: {target}")
    if (target / "SKILL.md").is_file():
        return [(target / "SKILL.md").resolve()]

    if include_nested:
        found = []
        for p in target.rglob("SKILL.md"):
            if not p.is_file():
                continue
            try:
                parts = p.relative_to(target).parts[:-1]
            except ValueError:
                continue
            if any(part in SKIP_DIRS or part.startswith(".") for part in parts):
                continue
            found.append(p.resolve())
        return sorted(set(found), key=lambda p: str(p).casefold())

    found = []
    for child in target.iterdir():
        if not child.is_dir() or child.name in SKIP_DIRS or child.name.startswith("."):
            continue
        # Filmcraft keeps third-party skills under skills/vendor; they are only
        # scanned with --all.
        if child.name == "vendor":
            continue
        md = child / "SKILL.md"
        if md.is_file():
            found.append(md.resolve())
    return sorted(found, key=lambda p: str(p).casefold())


def split_frontmatter(text: str) -> tuple[str | None, str, str | None]:
    """Return (frontmatter_text, body, error)."""
    if not text.lstrip("\ufeff").startswith("---"):
        return None, text, "no YAML frontmatter (file must start with '---')"
    m = re.match(
        r"\A---[ \t]*\r?\n(.*?)\r?\n?^---[ \t]*\r?$(?:\r?\n|\Z)",
        text,
        re.DOTALL | re.MULTILINE,
    )
    if not m:
        return None, text, "invalid or unclosed YAML frontmatter (missing closing '---')"
    return m.group(1), text[m.end():], None


def iter_link_targets(body: str):
    """Yield (line_number, raw_target) for Markdown links outside code fences."""
    in_fence = False
    fence_marker = ""
    for lineno, line in enumerate(body.splitlines(), start=1):
        fm = FENCE_RE.match(line)
        if fm:
            marker = fm.group(1)
            if not in_fence:
                in_fence, fence_marker = True, marker
            elif marker == fence_marker:
                in_fence, fence_marker = False, ""
            continue
        if in_fence:
            continue
        for m in INLINE_LINK_RE.finditer(line):
            yield lineno, m.group(1)
        rm = REF_LINK_RE.match(line)
        if rm:
            yield lineno, rm.group(1)


def check_links(skill_dir: Path, body: str) -> tuple[list[str], list[str], list[str]]:
    """Return (fails, warns, info_checked_targets)."""
    fails: list[str] = []
    warns: list[str] = []
    checked: list[str] = []
    seen: set[str] = set()
    for lineno, raw in iter_link_targets(body):
        target = raw.strip()
        if target.startswith("<") and target.endswith(">"):
            target = target[1:-1].strip()
        if not target or target.startswith("#"):
            continue
        if target.startswith("//") or SCHEME_RE.match(target):
            continue  # external URL, mailto:, data:, file:, etc.
        if target.startswith(("/", "\\")) or re.match(r"^[a-zA-Z]:[\\/]", target):
            continue  # absolute path, not a relative link
        if PLACEHOLDER_RE.search(target):
            continue  # template/placeholder link, not expected to resolve
        path_part = target.split("#", 1)[0].split("?", 1)[0]
        if not path_part:
            continue
        decoded = unquote(path_part).replace("\\", "/")
        key = f"{lineno}:{decoded}"
        if key in seen:
            continue
        seen.add(key)
        checked.append(decoded)
        resolved = (skill_dir / decoded).resolve()
        try:
            resolved.relative_to(skill_dir.resolve())
        except ValueError:
            warns.append(
                f"line {lineno}: relative link '{target}' points outside the skill folder"
            )
            continue
        if not resolved.exists():
            fails.append(f"line {lineno}: dangling relative link '{target}'")
    return fails, warns, checked


def validate_one(skill_md: Path) -> dict:
    skill_md = skill_md.resolve()
    skill_dir = skill_md.parent
    folder = skill_dir.name

    fails: list[str] = []
    warns: list[str] = []
    passes: list[str] = []
    stats: dict = {"bytes": 0, "lines": 0, "content_lines": 0, "links_checked": 0}
    name_value = None
    description_value = None

    if not skill_md.is_file():
        fails.append(f"SKILL.md not found at {skill_md}")
        return _result(skill_md, None, None, fails, warns, passes, stats)

    raw_bytes = skill_md.read_bytes()
    stats["bytes"] = len(raw_bytes)
    try:
        text = raw_bytes.decode("utf-8-sig")
        passes.append("UTF-8 encoding")
    except UnicodeDecodeError as exc:
        fails.append(f"SKILL.md is not valid UTF-8: {exc}")
        text = raw_bytes.decode("utf-8-sig", errors="replace")

    fm_text, body, fm_err = split_frontmatter(text)
    data = None
    fm_parsed = False
    if fm_err:
        fails.append(fm_err)
    else:
        passes.append("frontmatter present")
        try:
            data = yaml.safe_load(fm_text) if fm_text.strip() else None
            fm_parsed = True
        except yaml.YAMLError as exc:
            fails.append(f"invalid YAML in frontmatter: {exc}")
    if fm_parsed:
        if data is None:
            fails.append("frontmatter is empty (must be a YAML mapping)")
        elif not isinstance(data, dict):
            fails.append(
                f"frontmatter must be a YAML mapping, got {type(data).__name__}"
            )
        else:
            extra = sorted(set(map(str, data.keys())) - ALLOWED_KEYS)
            if extra:
                warns.append(
                    "unexpected frontmatter key(s): "
                    + ", ".join(extra)
                    + " (allowed: "
                    + ", ".join(sorted(ALLOWED_KEYS))
                    + ")"
                )

            # ---- name -------------------------------------------------
            name = data.get("name")
            if name is None:
                fails.append("missing 'name' in frontmatter")
            elif not isinstance(name, str):
                fails.append(f"'name' must be a string, got {type(name).__name__}")
            else:
                name = name.strip()
                name_value = name
                if not name:
                    fails.append("'name' is empty")
                else:
                    name_ok = True
                    if len(name) > 64:
                        fails.append(
                            f"name '{name}' is too long ({len(name)} chars; max 64)"
                        )
                        name_ok = False
                    if not KEBAB_RE.match(name):
                        fails.append(
                            f"name '{name}' must be lowercase kebab-case "
                            "(a-z, 0-9, single hyphens; no leading/trailing/double hyphens)"
                        )
                        name_ok = False
                    if name != folder:
                        fails.append(
                            f"name '{name}' does not match folder name '{folder}'"
                        )
                        name_ok = False
                    if name_ok:
                        passes.append("name matches folder and kebab rules")

            # ---- description ------------------------------------------
            desc = data.get("description")
            if desc is None:
                fails.append("missing 'description' in frontmatter")
            elif not isinstance(desc, str):
                fails.append(
                    f"'description' must be a string, got {type(desc).__name__}"
                )
            else:
                desc_clean = desc.strip()
                description_value = desc_clean
                if not desc_clean:
                    fails.append("'description' is empty")
                else:
                    dlen = len(desc_clean)
                    desc_ok = True
                    if dlen > 1024:
                        fails.append(
                            f"description is too long ({dlen} chars; max 1024)"
                        )
                        desc_ok = False
                    elif dlen > 600:
                        warns.append(
                            f"description is long ({dlen} chars; >600 costs context every step)"
                        )
                    if dlen < 60:
                        warns.append(
                            f"description is very short ({dlen} chars; <60 may under-trigger)"
                        )
                    if "<" in desc_clean or ">" in desc_clean:
                        fails.append("description contains angle brackets (< or >)")
                        desc_ok = False
                    if not TRIGGER_RE.search(desc_clean):
                        warns.append(
                            "description has no clear trigger cue "
                            "(e.g. 'Use when...', 'before...')"
                        )
                    if desc_ok:
                        passes.append(f"description length {dlen} chars")

            # ---- compatibility (optional) -----------------------------
            compat = data.get("compatibility")
            if compat is not None and not isinstance(compat, str):
                fails.append(
                    f"'compatibility' must be a string, got {type(compat).__name__}"
                )
            elif isinstance(compat, str) and len(compat) > 500:
                fails.append(
                    f"'compatibility' is too long ({len(compat)} chars; max 500)"
                )

    # ---- body / size sanity -------------------------------------------
    total_lines = len(text.splitlines())
    body_lines = len(body.splitlines())
    stats["lines"] = total_lines
    stats["content_lines"] = body_lines
    if not body.strip():
        fails.append("SKILL.md body is empty (no instructions after frontmatter)")
    else:
        passes.append("body present")

    if total_lines > 1500 or stats["bytes"] > 128 * 1024:
        fails.append(
            f"SKILL.md is unreasonably large ({total_lines} lines, {stats['bytes']} bytes)"
        )
    elif total_lines > 500 or stats["bytes"] > 32 * 1024:
        warns.append(
            f"long/large SKILL.md ({total_lines} lines, {stats['bytes']} bytes); "
            "consider moving detail to references/ (progressive disclosure)"
        )

    # ---- relative links ------------------------------------------------
    link_fails, link_warns, checked = check_links(skill_dir, body)
    fails.extend(link_fails)
    warns.extend(link_warns)
    stats["links_checked"] = len(checked)
    if checked and not link_fails:
        passes.append(f"{len(checked)} relative link(s) resolve")
    elif not checked:
        passes.append("no relative links to check")

    return _result(
        skill_md, name_value, description_value, fails, warns, passes, stats
    )


def _result(
    skill_md: Path,
    name: str | None,
    description: str | None,
    fails: list[str],
    warns: list[str],
    passes: list[str],
    stats: dict,
) -> dict:
    status = "FAIL" if fails else ("WARN" if warns else "PASS")
    return {
        "path": str(skill_md),
        "skill": skill_md.parent.name,
        "name": name,
        "description_length": len(description) if description else 0,
        "status": status,
        "errors": fails,
        "warnings": warns,
        "passed": passes,
        "stats": stats,
    }


def display_width(s: str) -> int:
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in s)


def pad(s: str, width: int) -> str:
    return s + " " * max(0, width - display_width(s))


def wrap_text(text: str, width: int) -> list[str]:
    if not text:
        return [""]
    lines: list[str] = []
    for raw_line in text.splitlines() or [""]:
        words = raw_line.split(" ")
        cur = ""
        for word in words:
            candidate = f"{cur} {word}".strip()
            if display_width(candidate) <= width:
                cur = candidate
            else:
                if cur:
                    lines.append(cur)
                while display_width(word) > width:
                    lines.append(word[:width])
                    word = word[width:]
                cur = word
        lines.append(cur)
    return lines or [""]


def render_table(results: list[dict], show_passed: bool = False) -> str:
    headers = ["STATUS", "SKILL", "DETAILS"]
    widths = [6, 32, 86]
    rows: list[list[str]] = []
    for r in results:
        detail_parts = [f"FAIL: {m}" for m in r["errors"]] + [
            f"WARN: {m}" for m in r["warnings"]
        ]
        if not detail_parts:
            detail_parts = [
                "ok"
                + (
                    f" ({len(r['passed'])} checks passed)"
                    if show_passed and r["passed"]
                    else ""
                )
            ]
        detail = "; ".join(detail_parts)
        wrapped = wrap_text(detail, widths[2])
        wrapped_name = wrap_text(r["skill"], widths[1])
        for i in range(max(len(wrapped), len(wrapped_name))):
            rows.append(
                [
                    r["status"] if i == 0 else "",
                    wrapped_name[i] if i < len(wrapped_name) else "",
                    wrapped[i] if i < len(wrapped) else "",
                ]
            )

    sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    out = [sep]
    out.append(
        "| "
        + " | ".join(pad(h, w) for h, w in zip(headers, widths))
        + " |"
    )
    out.append(sep)
    for row in rows:
        out.append(
            "| " + " | ".join(pad(c, w) for c, w in zip(row, widths)) + " |"
        )
    out.append(sep)
    return "\n".join(out)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="validate_skill.py",
        description=(
            "Validate Filmcraft Agent Skills (SKILL.md frontmatter, naming, "
            "description/trigger heuristics, size sanity and relative links)."
        ),
        epilog=(
            "With no PATH, validates top-level skills in Filmcraft/skills "
            "(use --all to include nested and vendor/ skills). "
            "Exit codes: 0 pass/warn, 1 fail, 2 usage/env error."
        ),
    )
    p.add_argument(
        "paths",
        nargs="*",
        help="Skill folder, SKILL.md file, or skills root (default: Filmcraft/skills)",
    )
    p.add_argument(
        "--all",
        dest="all_mode",
        action="store_true",
        help="recursively find SKILL.md files, including nested/vendor skills",
    )
    p.add_argument(
        "--json",
        dest="json_mode",
        action="store_true",
        help="print machine-readable JSON only",
    )
    p.add_argument(
        "--show-passed",
        action="store_true",
        help="include count of passed checks in the table",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.paths:
        targets = [Path(p) for p in args.paths]
        base_for_rel: Path | None = None
    else:
        if not DEFAULT_SKILLS_DIR.is_dir():
            print(
                f"ERROR: default skills directory not found: {DEFAULT_SKILLS_DIR}",
                file=sys.stderr,
            )
            return 2
        targets = [DEFAULT_SKILLS_DIR]
        base_for_rel = DEFAULT_SKILLS_DIR

    skill_files: list[Path] = []
    for target in targets:
        try:
            skill_files.extend(discover(target, args.all_mode))
        except OSError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2

    # De-duplicate while preserving order.
    seen: set[str] = set()
    unique_files: list[Path] = []
    for f in skill_files:
        key = str(f).casefold()
        if key not in seen:
            seen.add(key)
            unique_files.append(f)

    if not unique_files:
        print(
            "ERROR: no SKILL.md files found"
            + (" (try --all for nested/vendor skills)" if not args.all_mode else ""),
            file=sys.stderr,
        )
        return 2

    results = [validate_one(f) for f in unique_files]
    counts = {
        "PASS": sum(1 for r in results if r["status"] == "PASS"),
        "WARN": sum(1 for r in results if r["status"] == "WARN"),
        "FAIL": sum(1 for r in results if r["status"] == "FAIL"),
    }
    display_root = base_for_rel
    for r in results:
        r["display"] = rel_display(Path(r["path"]), display_root)
    exit_code = 1 if counts["FAIL"] else 0

    if args.json_mode:
        payload = {
            "root": str(DEFAULT_SKILLS_DIR if base_for_rel else targets[0].resolve()),
            "all": bool(args.all_mode),
            "summary": {
                "total": len(results),
                **counts,
                "ok": exit_code == 0,
            },
            "results": results,
        }
        print(json.dumps(payload, indent=2, ensure_ascii=True))
        return exit_code

    table_results = []
    for r in results:
        tr = dict(r)
        tr["skill"] = r["display"]
        table_results.append(tr)
    print(render_table(table_results, show_passed=args.show_passed))
    print(
        f"Summary: {len(results)} skill(s) | "
        f"{counts['PASS']} PASS | {counts['WARN']} WARN | {counts['FAIL']} FAIL"
    )
    if args.all_mode:
        print("Scope: recursive (--all)")
    else:
        print("Scope: top-level skills only (use --all for nested/vendor skills)")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
