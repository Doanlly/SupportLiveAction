#!/usr/bin/env python3
"""
update_sad_toc.py - (re)generate the "Table of Contents" of a SWE.2 SAD file (LiveApp / LD).

Usage (Windows: `py -3`; stdlib only, no network):
    py -3 -I tools/update_sad_toc.py ../../docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md [--max-depth 3] [--dry-run]

Behaviour:
  - Collects numbered headings ("# 1 Introduction", "## 2.2 ...", "### 2.2.1 ...")
    whose number depth <= --max-depth (default 3 => 2.x.x / 3.x.x). Headings inside
    code fences are ignored. Unnumbered headings such as "#### Sequence: <SEQ_ID> ..." (T-SEQ blocks)
    and "#### Component Model: ..." (T-CMP) never appear in the TOC.
  - Builds a nested markdown link list (same format as the SWE.1 SRS TOC):
        - [1 Introduction](#1-introduction)
          - [1.1 Purpose](#11-purpose)
  - Replaces the existing TOC block:
        1. "# Table of Contents" up to the first numbered top-level heading ("# 1 ...")
        2. else legacy plain-text "Contents" line up to the same heading
        3. else inserts a new "# Table of Contents" block before "# 1 ..."
  - Keeps the file's line-ending style (LF / CRLF).
  - Prints a one-line JSON summary (mode, entries, to_be_completed_placeholders, pending_markers) for the caller.
    Run it LAST (after /sad-dynamic-design), the SAD body must be complete first.
"""
import argparse
import json
import re
import sys

HEADING_RE = re.compile(r'^(#{1,6})\s+(\d+(?:\.\d+)*)\s+(.*\S)\s*$')
TOP_RE = re.compile(r'^#\s+\d')
TOC_TITLE = "# Table of Contents"


def slugify(title: str) -> str:
    """GitHub-style anchor: lowercase, drop punctuation, spaces -> hyphens."""
    s = title.lower()
    s = re.sub(r'[^\w\- ]', '', s)
    return s.replace(' ', '-')


def collect_headings(lines, max_depth):
    entries, in_code, seen = [], False, {}
    for line in lines:
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = HEADING_RE.match(line)
        if not m:
            continue
        number, text = m.group(2), m.group(3)
        depth = len(number.split("."))
        title = f"{number} {text}"
        slug = slugify(title)
        # GitHub de-duplicates repeated anchors with -1, -2, ...
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        anchor = slug if n == 0 else f"{slug}-{n}"
        if depth <= max_depth:
            entries.append((depth, title, anchor))
    return entries


def build_toc(entries):
    body = ["  " * (d - 1) + f"- [{t}](#{a})" for d, t, a in entries]
    return [TOC_TITLE, ""] + body + [""]


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Regenerate the Table of Contents of a SAD markdown file.")
    ap.add_argument("sad_file")
    ap.add_argument("--max-depth", type=int, default=3, help="deepest heading number depth listed (default 3)")
    ap.add_argument("--dry-run", action="store_true", help="print the TOC, do not write the file")
    args = ap.parse_args()

    raw = open(args.sad_file, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.split(nl)

    entries = collect_headings(lines, args.max_depth)
    if not entries:
        print(json.dumps({"error": "no numbered headings found"}))
        sys.exit(1)

    # end of TOC block = first numbered top-level heading ("# 1 ...")
    end = next((i for i, l in enumerate(lines) if TOP_RE.match(l)), None)
    if end is None:
        print(json.dumps({"error": "no '# 1 ...' top-level heading found"}))
        sys.exit(1)

    start = next((i for i, l in enumerate(lines[:end]) if l.strip() == TOC_TITLE), None)
    mode = "replaced"
    if start is None:
        start = next((i for i, l in enumerate(lines[:end]) if l.strip() == "Contents"), None)
    if start is None:
        start, mode = end, "inserted"

    new_lines = lines[:start] + build_toc(entries) + lines[end:]
    result = nl.join(new_lines)

    placeholders = sum(1 for l in lines if l.strip() == "*To be completed.*")
    markers = sum(1 for l in lines if re.match(r"^\s*<!--\s*(?:MATRIX|SEQUENCE):", l))
    summary = {
        "file": args.sad_file,
        "mode": mode,
        "entries": len(entries),
        "max_depth": args.max_depth,
        "to_be_completed_placeholders": placeholders,
        "pending_markers": markers,
        "dry_run": args.dry_run,
    }
    if args.dry_run:
        print("\n".join(build_toc(entries)))
    else:
        with open(args.sad_file, "wb") as f:
            f.write(result.encode("utf-8"))
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
