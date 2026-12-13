#!/usr/bin/env python3
"""
tools/generate_toc.py  (LiveApp, stdlib only)
Generate / refresh the "# Table of Contents" block of an SRS file `LD_SWE1_<Function>_SRS.md`
with GitHub-style heading anchors, so the ToC stays clickable in VS Code / GitHub preview.

Output is byte-compatible with SWE1_Requirements_Analysis/tools/update_toc.py:
  # Table of Contents
  <!-- TOC:BEGIN -->
  - [1 Introduction](#1-introduction)
    - [1.1 Purpose](#11-purpose)
  ...
  <!-- TOC:END -->

Rules
  - Headings inside fenced code blocks are ignored.
  - Headings BEFORE `# Table of Contents` (the title/cover) and the ToC heading itself are not listed.
  - Only headings up to --max-depth (default 3 = "# / ## / ###") are listed: the Scenario-level headings
    (`#### 3.2.1.1 Main Scenario`, `##### 3.2.1.1.1 <Scenario title>`) are intentionally left out.
  - Duplicate heading texts get -1, -2 ... suffixes like GitHub.
  - If the markers exist, only the text between them is replaced. If only a `# Table of Contents`
    heading exists, the list (up to the next level-1 heading) is replaced and markers are added.
    If there is no ToC at all, a new one is inserted above the first `# 1 ...` heading.
  - --check : do not write; exit 1 if the ToC on disk is out of date (use it in the self-check).

Usage (Windows):
  py -3 -I tools/generate_toc.py --file docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md
  py -3 -I tools/generate_toc.py --file OUT.md --max-depth 4
  py -3 -I tools/generate_toc.py --file OUT.md --check

Exit codes: 0 = success / up to date, 1 = error or (with --check) out of date
"""

import argparse
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

BEGIN, END = "<!-- TOC:BEGIN -->", "<!-- TOC:END -->"
HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$")
FENCE_RE = re.compile(r"^(```|~~~)")


def _read(path):
    with open(path, "r", encoding="utf-8", newline="") as f:
        return f.read()


def _write(path, content):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(content)


def clean_heading_text(raw):
    """Strip Markdown escaping/links/code/emphasis so the ToC shows plain text."""
    text = re.sub(r"\\([\\`*_{}\[\]()#+.!>~|-])", r"\1", raw)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"(\*{1,3}|_{1,3})(.+?)\1", r"\2", text)
    return text.strip()


def escape_link_text(text):
    # literal [ ] < inside link text would break the link / be parsed as HTML
    return text.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]").replace("<", "\\<")


def slugify(text, seen):
    # GitHub: lowercase, drop everything that is not a unicode word char / hyphen / space,
    # then each space becomes one hyphen (no collapsing: "a – b" -> "a--b").
    s = re.sub(r"[^\w\- ]", "", text.strip().lower(), flags=re.UNICODE).replace(" ", "-")
    if s in seen:
        seen[s] += 1
        return f"{s}-{seen[s]}"
    seen[s] = 0
    return s


def collect_headings(text):
    headings, in_fence, offset = [], False, 0
    for line in text.splitlines(keepends=True):
        stripped = line.strip("\r\n")
        if FENCE_RE.match(stripped.strip()):
            in_fence = not in_fence
        elif not in_fence:
            m = HEADING_RE.match(stripped)
            if m:
                headings.append({"level": len(m.group(1)), "raw": m.group(2).strip(),
                                 "start": offset, "end": offset + len(line)})
        offset += len(line)
    return headings


def build_toc_lines(headings, max_depth):
    seen, lines = {}, []
    for h in headings:
        if h["level"] > max_depth:
            continue
        clean = clean_heading_text(h["raw"])
        slug = slugify(clean, seen)
        lines.append(f"{'  ' * (h['level'] - 1)}- [{escape_link_text(clean)}](#{slug})")
    return lines


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", required=True, help="Path to the SRS .md file")
    ap.add_argument("--max-depth", type=int, default=3, help="Deepest heading level (#=1) to list (default 3)")
    ap.add_argument("--check", action="store_true", help="Do not write; exit 1 if the ToC is out of date")
    args = ap.parse_args()

    if not os.path.exists(args.file):
        print(f"ERROR: --file not found: {args.file}", file=sys.stderr)
        return 1
    text = _read(args.file)
    nl = "\r\n" if "\r\n" in text else "\n"
    headings = collect_headings(text)
    if not headings:
        print("ERROR: no ATX headings found in file", file=sys.stderr)
        return 1

    toc_idx = next((i for i, h in enumerate(headings)
                    if h["level"] == 1 and clean_heading_text(h["raw"]).lower() == "table of contents"), None)
    # headings that belong to the ToC list: everything after the ToC heading (or all if there is none,
    # except the very first level-1 title)
    if toc_idx is not None:
        listed = headings[toc_idx + 1:]
    else:
        first_numbered = next((h for h in headings if h["level"] == 1 and re.match(r"^1[\.\s]", h["raw"])), None)
        listed = headings[headings.index(first_numbered):] if first_numbered else headings[1:]
    toc_lines = build_toc_lines(listed, args.max_depth)
    if not toc_lines:
        print("ERROR: no headings left after applying --max-depth", file=sys.stderr)
        return 1
    block = BEGIN + nl + nl.join(toc_lines) + nl + END

    if BEGIN in text and END in text:
        pat = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END), re.S)
        result, how = pat.sub(lambda _m: block, text, count=1), "refreshed ToC between markers"
    elif toc_idx is not None:
        h = headings[toc_idx]
        nxt = headings[toc_idx + 1] if toc_idx + 1 < len(headings) else None
        end = nxt["start"] if nxt else len(text)
        result = text[:h["end"]] + nl + block + nl + nl + text[end:]
        how = "replaced hand-written ToC and added markers"
    else:
        anchor = first_numbered if first_numbered else headings[0]
        result = text[:anchor["start"]] + "# Table of Contents" + nl + nl + block + nl + nl + text[anchor["start"]:]
        how = f"inserted a new ToC above \"{anchor['raw']}\""

    if args.check:
        if result == text:
            print(f"OK ToC up to date ({len(toc_lines)} entries)")
            return 0
        print("OUT OF DATE: ToC differs from the current headings -- run without --check to refresh", file=sys.stderr)
        return 1
    if result == text:
        print(f"OK ToC already up to date ({len(toc_lines)} entries) - file unchanged")
        return 0
    _write(args.file, result)
    print(f"OK {how} ({len(toc_lines)} entries)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
