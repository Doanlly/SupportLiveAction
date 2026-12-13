#!/usr/bin/env python3
"""SDD content hash for the staleness check (design-code-review skill, LiveApp).

Hashes the SDD body EXCLUDING the YAML front-matter block, so that orchestrator updates to
pipeline_status / dd_reviewed_hash do not change the hash. Line endings are normalised to LF before hashing.

DIAGRAM_MODE:
  text (DEFAULT) - diagrams live inside the SDD (T-SEQ / T-CLS / T-STM tables) -> hash = SDD body only.
  puml (DORMANT) - additionally folds in sibling diagram source files (*.puml) of the SDD folder, in sorted name order.
  If --diagram-mode is omitted, the SDD front-matter key `diagram_mode` is used (default text).

Usage (from the workspace root; Windows: py -3 ...):
    py -3 sdd_hash.py <Component>            # docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md
    py -3 sdd_hash.py --file <path-to-sdd>   # explicit path
    py -3 sdd_hash.py <Component> --root <workspace> [--diagram-mode text|puml]

Prints: sha256 hex digest (single line). Exit codes: 0 ok, 1 file not found / unreadable.
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path


def strip_front_matter(text: str) -> str:
    """Remove a leading YAML front-matter block delimited by '---' lines."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return "\n".join(lines[i + 1:])
    return text  # unterminated front-matter: treat whole file as body (defect surfaces elsewhere)


def norm(raw: str) -> str:
    return raw.replace("\r\n", "\n").replace("\r", "\n")


def front_matter_mode(raw: str) -> str:
    m = re.match(r"^---\n(.*?)\n---", norm(raw), re.DOTALL)
    if m:
        mm = re.search(r"(?m)^diagram_mode:\s*(\w+)", m.group(1))
        if mm:
            return mm.group(1).strip().lower()
    return "text"


def sdd_hash(path: Path, mode: str = "text") -> str:
    raw = path.read_text(encoding="utf-8", errors="replace")
    h = hashlib.sha256()
    h.update(strip_front_matter(norm(raw)).encode("utf-8"))
    if mode == "puml":
        for p in sorted(path.parent.glob("*.puml")):
            h.update(b"\n--puml:" + p.name.encode("utf-8") + b"--\n")
            h.update(norm(p.read_text(encoding="utf-8", errors="replace")).encode("utf-8"))
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description="Hash SDD body (front-matter excluded)")
    ap.add_argument("component", nargs="?", help="Component name, e.g. matcher")
    ap.add_argument("--file", dest="file", help="Explicit path to the SDD markdown file")
    ap.add_argument("--root", default=".", help="Workspace root (default: current directory)")
    ap.add_argument("--diagram-mode", choices=["text", "puml"], default=None)
    args = ap.parse_args()

    if args.file:
        path = Path(args.file)
    elif args.component:
        path = Path(args.root) / "docs" / "SWE.3" / args.component / f"LD_SWE3_SDD_{args.component}.md"
    else:
        ap.error("provide <Component> or --file <path>")
        return 1

    if not path.is_file():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 1

    mode = args.diagram_mode or front_matter_mode(path.read_text(encoding="utf-8", errors="replace"))
    print(sdd_hash(path, mode))
    return 0


if __name__ == "__main__":
    sys.exit(main())
