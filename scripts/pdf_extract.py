#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Filmcraft PDF -> Markdown text extractor (pypdf).

Extracts text per page from a PDF and writes Markdown with an HTML comment
marker before each page:

    <!-- page 1 -->

    ...page text...

    <!-- page 2 -->

    ...page text...

Usage:
    python pdf_extract.py input.pdf
    python pdf_extract.py input.pdf --pages 1-3
    python pdf_extract.py input.pdf --pages 1-3,7 --out extracted.md
    python pdf_extract.py input.pdf > extracted.md

Metadata (page count, PDF header, title/author/subject/creator/producer and
dates) is printed to stderr so stdout stays pure Markdown. Page numbers are
1-based, inclusive; pages are emitted in ascending order. Encrypted PDFs are
accepted only when they open with an empty password.

Requires: pypdf (already present in the Filmcraft Python 3.11 environment).
No OCR: scanned/image-only pages yield no text and are reported on stderr.

Exit codes: 0 = success, 1 = unreadable/extraction/write error, 2 = usage or
missing pypdf.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

META_FIELDS = ("title", "author", "subject", "creator", "producer", "creation_date", "mod_date")


def configure_streams() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def parse_pages(spec: str, total: int) -> list[int]:
    """Parse '1-3,5' into sorted unique 1-based page numbers."""
    if not spec or not spec.strip():
        raise ValueError("--pages is empty; use e.g. 1-3 or 1,4,7")
    selected: set[int] = set()
    for raw_part in spec.split(","):
        part = raw_part.strip()
        if not part:
            raise ValueError(f"empty entry in --pages '{spec}'")
        if "-" in part:
            bounds = part.split("-")
            if len(bounds) != 2 or not bounds[0].strip().isdigit() or not bounds[1].strip().isdigit():
                raise ValueError(f"invalid page range '{part}' (expected N or N-M, e.g. 1-3)")
            start, end = int(bounds[0]), int(bounds[1])
            if start < 1 or end < 1:
                raise ValueError(f"page numbers are 1-based; got '{part}'")
            if start > end:
                raise ValueError(f"reversed page range '{part}'")
            if end > total:
                raise ValueError(f"page range '{part}' exceeds document length ({total} pages)")
            selected.update(range(start, end + 1))
        else:
            if not part.isdigit():
                raise ValueError(f"invalid page number '{part}'")
            page = int(part)
            if page < 1:
                raise ValueError(f"page numbers are 1-based; got '{part}'")
            if page > total:
                raise ValueError(f"page {page} exceeds document length ({total} pages)")
            selected.add(page)
    if not selected:
        raise ValueError("no pages selected")
    return sorted(selected)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="pdf_extract.py",
        description="Extract per-page PDF text to Markdown with '<!-- page N -->' markers.",
        epilog=(
            "Examples: python pdf_extract.py report.pdf --pages 1-3 | "
            "python pdf_extract.py report.pdf --out report.md. "
            "Exit codes: 0 ok, 1 read/extract error, 2 usage/missing pypdf."
        ),
    )
    p.add_argument("pdf", help="Path to the input PDF")
    p.add_argument(
        "--pages",
        default=None,
        metavar="SPEC",
        help="Pages to extract, 1-based inclusive, e.g. 1-3 or 1-3,5 (default: all pages)",
    )
    p.add_argument(
        "-o",
        "--out",
        default=None,
        metavar="FILE",
        help="Write Markdown to FILE (UTF-8) instead of stdout; use '-' for stdout",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    configure_streams()
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        from pypdf import PdfReader
    except ImportError:
        print(
            "ERROR: pypdf is not installed. Install it with: python -m pip install pypdf",
            file=sys.stderr,
        )
        return 2

    pdf_path = Path(args.pdf)
    if not pdf_path.is_file():
        print(f"ERROR: PDF not found: {pdf_path}", file=sys.stderr)
        return 1

    try:
        reader = PdfReader(str(pdf_path))
    except Exception as exc:  # pypdf raises several reader/parse exception types
        print(f"ERROR: could not read PDF '{pdf_path}': {exc}", file=sys.stderr)
        return 1

    encrypted = bool(reader.is_encrypted)
    decrypt_note = None
    if encrypted:
        try:
            result = reader.decrypt("")
        except Exception as exc:
            print(
                f"ERROR: PDF is encrypted and could not be opened with an empty password: {exc}",
                file=sys.stderr,
            )
            return 1
        if not result:
            print(
                "ERROR: PDF is encrypted and requires a password (not supported by this helper).",
                file=sys.stderr,
            )
            return 1
        decrypt_note = "opened with empty password"

    try:
        total_pages = len(reader.pages)
    except Exception as exc:
        print(f"ERROR: could not enumerate pages in '{pdf_path}': {exc}", file=sys.stderr)
        return 1
    if total_pages == 0:
        print(f"ERROR: PDF has no pages: {pdf_path}", file=sys.stderr)
        return 1

    try:
        page_numbers = parse_pages(args.pages, total_pages) if args.pages is not None else list(range(1, total_pages + 1))
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    # ---- metadata (stderr) ------------------------------------------------
    meta = reader.metadata
    header = None
    try:
        header = reader.pdf_header
    except Exception:
        pass
    print(f"PDF: {pdf_path}", file=sys.stderr)
    print(f"Pages: {total_pages}", file=sys.stderr)
    if args.pages is not None:
        print(
            "Selected pages: "
            + ",".join(str(n) for n in page_numbers)
            + f" ({len(page_numbers)} of {total_pages})",
            file=sys.stderr,
        )
    print(f"Encrypted: {'yes (' + decrypt_note + ')' if decrypt_note else 'no'}", file=sys.stderr)
    if header:
        print(f"PDF header: {header}", file=sys.stderr)
    for field in META_FIELDS:
        label = field.replace("_", " ").title()
        value = None
        if meta is not None:
            value = getattr(meta, field, None)
            if value is None:
                try:
                    value = meta.get("/" + label.replace(" ", ""), None)
                except Exception:
                    value = None
        if value is not None and str(value).strip():
            print(f"{label}: {value}", file=sys.stderr)
        else:
            print(f"{label}: (none)", file=sys.stderr)

    # ---- extraction -------------------------------------------------------
    blocks: list[str] = []
    empty_pages: list[int] = []
    for page_no in page_numbers:
        try:
            page = reader.pages[page_no - 1]
            text = page.extract_text() or ""
        except Exception as exc:
            print(
                f"ERROR: failed to extract text from page {page_no}: {exc}",
                file=sys.stderr,
            )
            return 1
        text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
        if not text:
            empty_pages.append(page_no)
        block = f"<!-- page {page_no} -->\n\n{text}".rstrip()
        blocks.append(block)

    markdown = "\n\n".join(blocks) + "\n"
    if empty_pages:
        print(
            "Warning: no extractable text on page(s) "
            + ", ".join(str(n) for n in empty_pages)
            + " (may be scanned images; OCR is not performed).",
            file=sys.stderr,
        )

    if args.out and args.out != "-":
        out_path = Path(args.out)
        try:
            if out_path.parent and str(out_path.parent) not in ("", "."):
                out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(markdown, encoding="utf-8", newline="\n")
        except OSError as exc:
            print(f"ERROR: could not write '{out_path}': {exc}", file=sys.stderr)
            return 1
        print(f"Wrote {len(markdown.encode('utf-8'))} bytes to {out_path}", file=sys.stderr)
    else:
        sys.stdout.write(markdown)
    return 0


if __name__ == "__main__":
    sys.exit(main())
