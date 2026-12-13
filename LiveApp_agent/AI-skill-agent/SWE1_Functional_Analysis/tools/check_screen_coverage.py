#!/usr/bin/env python3
"""
tools/check_screen_coverage.py  (LiveApp, stdlib only, SOFT check)

Screen coverage for ONE Function, against the 14 screens S01..S14 that the app's own source spec
defines (table `| S10 | Live Mode |`). There is no transition/screen file from a customer any more:
the screen list IS the source spec's table.

Three soft checks (it never fails the flow; exit 0 unless a file is unreadable -> exit 2):
  1. FORMAT   every `Screen = ...` entry in the SRS uses `Screen = Snn (name)` with a valid Snn and the
              name equal to the source-spec name (prefix match is accepted, e.g. "Onboarding").
  2. EXPECTED every screen you list in --expect (the screens this Function's UI touches, decided at
              Step 0 from the source spec) is mentioned in at least one `Screen = Snn` entry.
  3. UNEXPECTED screens mentioned in the SRS but not in --expect (only when --expect is given) are listed
              so you can confirm they belong to this Function.

Usage (Windows):
  py -3 -I tools/check_screen_coverage.py --source-spec SPEC.md --srs LD_SWE1_LiveGuardian_SRS.md --expect S10
  py -3 -I tools/check_screen_coverage.py --source-spec SPEC.md --list-screens
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    sys.stderr.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

RE_SCREEN_ROW = re.compile(r"^\|\s*(S\d\d)\s*\|\s*([^|]+?)\s*\|")
RE_SCREEN_USE = re.compile(r"Screen\s*=\s*(S\d{2}\b|[A-Za-z0-9_]+)\s*(?:\(([^)]*)\))?")
RE_SCID = re.compile(r"\bLD_[A-Za-z0-9]+_UC_\d{3}_SC_(?:MAIN|ALTERNATE|EDGE|EXCEPTION)_\d{3}\b")


def load_screens(path: str) -> dict[str, str]:
    screens: dict[str, str] = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = RE_SCREEN_ROW.match(line)
        if m and m.group(1) not in screens:
            screens[m.group(1)] = m.group(2).strip()
    return screens


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source-spec", required=True)
    ap.add_argument("--srs")
    ap.add_argument("--expect", help="comma-separated screens this Function touches, e.g. S10 or S10,S11")
    ap.add_argument("--list-screens", action="store_true")
    a = ap.parse_args()
    try:
        screens = load_screens(a.source_spec)
    except OSError as e:
        print(f"ERROR reading --source-spec: {e}", file=sys.stderr)
        return 2
    if not screens:
        print("ERROR: no `| Snn | name |` rows found in the source spec", file=sys.stderr)
        return 2
    if a.list_screens:
        print("| Screen | Name (source spec) |\n|---|---|")
        for k, v in screens.items():
            print(f"| {k} | {v} |")
        print(f"\nTotal: {len(screens)} screens")
        return 0
    if not a.srs:
        print("ERROR: --srs is required (or use --list-screens)", file=sys.stderr)
        return 2
    try:
        text = Path(a.srs).read_text(encoding="utf-8")
    except OSError as e:
        print(f"ERROR reading --srs: {e}", file=sys.stderr)
        return 2

    used: dict[str, list[str]] = {}
    problems: list[str] = []
    cur = "(doc)"
    for line in text.splitlines():
        m = re.match(r"^\|\s*ID\s*\|\s*\|\s*(\S+)\s*\|", line)
        if m and RE_SCID.search(m.group(1)):
            cur = m.group(1)
        for mt in RE_SCREEN_USE.finditer(line):
            sid, name = mt.group(1), (mt.group(2) or "").strip()
            if not re.fullmatch(r"S\d{2}", sid):
                problems.append(f"{cur}: `Screen = {sid}` is not a screen code S01..S14 (use `Screen = Snn (name)`)")
                continue
            if sid not in screens:
                problems.append(f"{cur}: {sid} does not exist in the source spec (valid: S01..S{len(screens):02d})")
                continue
            used.setdefault(sid, [])
            if cur not in used[sid]:
                used[sid].append(cur)
            if not name:
                problems.append(f"{cur}: `Screen = {sid}` has no name; write `Screen = {sid} ({screens[sid]})`")
            elif not (screens[sid].lower().startswith(name.lower()) or name.lower().startswith(screens[sid].lower().split(" (")[0])):
                problems.append(f"{cur}: `Screen = {sid} ({name})` differs from source-spec name '{screens[sid]}'")

    expect = [s.strip() for s in a.expect.split(",") if s.strip()] if a.expect else None
    print(f"# Screen coverage (soft) - {Path(a.srs).name}\n")
    print("| Screen | Name | Mentioned in | Status |\n|---|---|---|---|")
    for sid, name in screens.items():
        if expect is not None and sid not in expect and sid not in used:
            continue
        where = ", ".join(used.get(sid, [])) or "-"
        if expect is not None and sid in expect:
            status = "OK" if sid in used else "MISSING (expected by this Function)"
        elif expect is not None:
            status = "UNEXPECTED (confirm it belongs to this Function)"
        else:
            status = "used" if sid in used else "not used"
        print(f"| {sid} | {name} | {where} | {status} |")
    if expect:
        bad = [s for s in expect if s not in screens]
        if bad:
            print(f"\nWARNING: --expect has unknown screen(s): {', '.join(bad)}")
    if problems:
        print("\nFORMAT problems:")
        for p in problems:
            print(f"  - {p}")
    miss = [s for s in (expect or []) if s in screens and s not in used]
    print(f"\nSummary: used={len(used)} expected-missing={len(miss)} format-problems={len(problems)} (soft check, exit 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
