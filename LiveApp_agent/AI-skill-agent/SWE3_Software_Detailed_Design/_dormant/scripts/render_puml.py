#!/usr/bin/env python3
"""[DORMANT: DIAGRAM_MODE=puml] Render SWE.3 PlantUML diagrams to PNG.

NOT part of the default LiveApp pipeline: the default is DIAGRAM_MODE=text (T-SEQ / T-CLS / T-STM tables inside the SDD,
no image files). Use this script only when the project owner explicitly switches the SDD front-matter to `diagram_mode: puml`.

Usage (from workspace root):
    py -3 _dormant/scripts/render_puml.py [file.puml ...] [--all] [--root <workspace>] [--component <Component>]

- No file argument: renders every docs/SWE.3/<Component>/*.puml whose PNG is missing or older than the .puml.
- --all: re-render every docs/SWE.3/<Component>/*.puml regardless of timestamps.
- The PNG is written next to the .puml (docs/SWE.3/<Component>/<name>.png) and is what the SDD embeds:
  ![<name>](<name>.png)

Renderer lookup order: env PLANTUML_JAR -> `plantuml` on PATH -> VS Code extension
jebbs.plantuml (bundled plantuml.jar) -> <workspace>/tools/plantuml.jar. Needs Java for
the jar variants.

Graphviz lookup order: env GRAPHVIZ_DOT -> `dot` on PATH -> default install directories
(Windows: Program Files\\Graphviz*\\bin\\dot.exe). Only when none is found, the built-in
Smetana layout is used — with a warning, because Smetana ignores `skinparam linetype ortho`
and lays out nodes differently from the VS Code PlantUML preview.

PLANTUML_LIMIT_SIZE is raised to 32768 px (unless already set) so that large class
diagrams and long SWE.3 sequence diagrams are not cropped at the 4096 px default.

Exit code: 0 = all rendered, 1 = at least one diagram failed (PlantUML syntax error),
2 = no renderer available (nothing rendered — report to user, do not fake the PNG).
"""

import argparse
import glob
import os
import shutil
import subprocess
import sys
from pathlib import Path


def find_renderer(root):
    """Return the command prefix to run PlantUML, or None."""
    java = shutil.which("java")
    jar = os.environ.get("PLANTUML_JAR")
    if jar and Path(jar).is_file() and java:
        return [java, "-Djava.awt.headless=true", "-jar", jar]
    exe = shutil.which("plantuml")
    if exe:
        return [exe]
    if java:
        home = Path.home()
        cands = sorted(glob.glob(str(home / ".vscode" / "extensions" / "jebbs.plantuml-*" / "plantuml.jar")))
        cands.append(str(root / "tools" / "plantuml.jar"))
        for c in reversed(cands):  # newest extension version first
            if Path(c).is_file():
                return [java, "-Djava.awt.headless=true", "-jar", c]
    return None


def find_dot():
    """Return the path of the Graphviz `dot` executable, or None."""
    env = os.environ.get("GRAPHVIZ_DOT")
    if env and Path(env).is_file():
        return env
    exe = shutil.which("dot")
    if exe:
        return exe
    cands = []
    for base in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)")):
        if base:
            cands += sorted(glob.glob(str(Path(base) / "Graphviz*" / "bin" / "dot.exe")))
    cands += ["/usr/bin/dot", "/usr/local/bin/dot", "/opt/homebrew/bin/dot"]
    for c in cands:
        if Path(c).is_file():
            return c
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--root", default=".")
    ap.add_argument("--component", default=None,
                    help="only docs/SWE.3/<Component>/*.puml (default: every docs/SWE.3/*/)")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    swe3 = root / "docs" / "SWE.3"
    if args.component:
        dd_dirs = [swe3 / args.component]
    else:
        dd_dirs = sorted(d for d in swe3.glob("*") if d.is_dir())
    if args.files:
        targets = [Path(f).resolve() for f in args.files]
    else:
        targets = sorted(p for d in dd_dirs for p in d.glob("*.puml"))
        if not args.all:
            targets = [p for p in targets
                       if not p.with_suffix(".png").exists()
                       or p.with_suffix(".png").stat().st_mtime < p.stat().st_mtime]
    if not targets:
        print("Nothing to render — every PNG is up to date.")
        return 0

    cmd = find_renderer(root)
    if cmd is None:
        print("[FAIL] No PlantUML renderer found (need Java + plantuml.jar, or `plantuml` on PATH). "
              "Set PLANTUML_JAR=<path to plantuml.jar> and re-run. Not rendered:")
        for t in targets:
            print(f"  - {t.name}")
        return 2

    opts = ["-tpng", "-charset", "UTF-8"]
    dot = find_dot()
    if dot:
        opts += ["-graphvizdot", dot]
    else:
        opts.append("-Playout=smetana")
        print("[WARN] Graphviz `dot` not found (set GRAPHVIZ_DOT or add Graphviz\\bin to PATH) — "
              "using Smetana layout: `linetype ortho` is ignored and class/state diagrams differ "
              "from the VS Code preview.")
    env = dict(os.environ)
    env.setdefault("PLANTUML_LIMIT_SIZE", "32768")

    failed = []
    for t in targets:
        if not t.exists():
            print(f"[FAIL] {t}: file not found")
            failed.append(t)
            continue
        lines = [l.strip() for l in t.read_text(encoding="utf-8", errors="replace").splitlines()]
        if not any(l.startswith("@startuml") for l in lines) or "@enduml" not in lines:
            print(f"[FAIL] {t.name}: missing @startuml / @enduml")
            failed.append(t)
            continue
        r = subprocess.run(cmd + opts + [str(t)], capture_output=True, text=True, env=env)
        if r.returncode != 0:
            msg = (r.stderr or r.stdout).strip().splitlines()
            print(f"[FAIL] {t.name}: PlantUML error — {' | '.join(msg[:3])}")
            t.with_suffix(".png").unlink(missing_ok=True)  # PlantUML writes an error image; never embed it
            failed.append(t)
        else:
            print(f"[OK] {t.name} -> {t.with_suffix('.png').name}")
    print(f"\n{len(targets) - len(failed)} rendered, {len(failed)} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
