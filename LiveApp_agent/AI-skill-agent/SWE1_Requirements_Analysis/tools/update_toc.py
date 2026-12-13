#!/usr/bin/env python3
"""update_toc.py — (re)generate the Table of Contents of an SRS markdown file (stdlib only).

Usage: py -3 -I tools/update_toc.py <file.md> [--max-level 3]

The TOC is written between `<!-- TOC:BEGIN -->` and `<!-- TOC:END -->`. If the markers are absent,
they are inserted right after the `# Table of Contents` heading (which must exist).
Headings inside fenced code blocks are ignored. The title heading (first `# ` line) and
`# Table of Contents` itself are not listed.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

BEGIN, END = "<!-- TOC:BEGIN -->", "<!-- TOC:END -->"


def anchor(title: str) -> str:
    t = re.sub(r"[`*_~]", "", title.strip().lower())
    t = re.sub(r"[^\w\- ]", "", t)
    return t.replace(" ", "-")


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--max-level", type=int, default=3)
    a = ap.parse_args()
    p = Path(a.file)
    lines = p.read_text(encoding="utf-8").splitlines()

    toc: list[str] = []
    in_fence, skipped_title, counts = False, False, {}
    for l in lines:
        if l.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*$", l)
        if not m:
            continue
        lvl, title = len(m.group(1)), m.group(2)
        if lvl == 1 and not skipped_title:
            skipped_title = True
            continue
        if title.lower().startswith("table of contents"):
            continue
        if lvl > a.max_level:
            continue
        # headings that are scenario/diagram sub-blocks are excluded by max-level; keep numbering as written
        base = anchor(title)
        n = counts.get(base, 0)
        counts[base] = n + 1
        href = base if n == 0 else f"{base}-{n}"
        toc.append(f"{'  ' * (lvl - 1)}- [{title}](#{href})")

    text = "\n".join(lines)
    block = BEGIN + "\n" + "\n".join(toc) + "\n" + END
    if BEGIN in text and END in text:
        text = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END), lambda _m: block, text, flags=re.S)
    else:
        idx = next((i for i, l in enumerate(lines) if l.strip().lower() == "# table of contents"), None)
        if idx is None:
            print("ERROR: no '# Table of Contents' heading and no TOC markers", file=sys.stderr)
            return 1
        # drop any old hand-written TOC up to the next level-1 heading
        j = idx + 1
        while j < len(lines) and not re.match(r"^#\s", lines[j]):
            j += 1
        lines = lines[: idx + 1] + ["", block, ""] + lines[j:]
        text = "\n".join(lines)
    p.write_text(text + ("\n" if not text.endswith("\n") else ""), encoding="utf-8")
    print(f"TOC updated: {len(toc)} entries -> {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
