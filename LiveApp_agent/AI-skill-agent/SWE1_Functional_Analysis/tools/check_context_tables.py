#!/usr/bin/env python3
"""
tools/check_context_tables.py  (LiveApp, stdlib only)

Self-check of SRS section 2 "System Context" (text-only: tables replace diagrams) and of its link to
the Scenario field `Interfaces`.  Complements SWE1_Requirements_Analysis/tools/check_srs.py (which checks
headings and Scenario fields) -- run both.

Checks
  E-ENT      2.1 has a table `| Entity ID | Entity | Type | ... |`; IDs unique, shaped EXT-XXX
  E-IFT      2.1 has a table `| Interface ID | Direction | Data | Description |`; IDs unique, shaped IF-XXX
  E-SCOPE    2.2 has both `**In Scope**` and `**Out of Scope**` lists
  E-STM      every `#### State Machine: <ID> - <name>` block has `Initial:`/`Final:` and a T-STM table;
             Initial/Final states appear in the table; a non-Final state with no outgoing row is an error
             (policy T-STM); a state not reachable from Initial is an error
  E-IFREF    every IF-xxx used in a Scenario `Interfaces` row exists in the 2.1 interface table
  E-DIAGRAM  no ```plantuml/mermaid/dot/uml fence and no image link `![..](..)` anywhere (text-only policy)
  W-SCOPEID  an In/Out-of-scope bullet that cites no source ID (FR-/NFR-/BR-/AC-/C-/Snn) or Function name
  W-IFUNUSED an Interface ID defined in 2.1 but used by no Scenario
  W-STATE    a state name that is not one of the 10 session states of the source spec section 5.2

Usage (Windows):  py -3 -I tools/check_context_tables.py <srs.md>
Exit codes: 0 = no error (warnings allowed), 1 = at least one error, 2 = file error
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

SESSION_STATES = {"DRAFT", "READY", "PRECHECK", "LIVE", "PAUSED_MANUAL", "PAUSED_INTERRUPTED",
                  "FALLBACK", "ENDED", "REPORTED", "RECOVERABLE"}
RE_SRC = re.compile(r"\b(?:FR|NFR|BR|AC|C)-[A-Z0-9]+(?:-[A-Z0-9]+)*\b|\bS\d\d\b|\bLive[A-Z]\w+|\b[A-Z][a-z]+[A-Z]\w*")


def cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def is_sep(line: str) -> bool:
    return bool(re.match(r"^\s*\|[\s:|-]+\|\s*$", line))


def section(lines: list[str], start_pat: str) -> tuple[int, int]:
    """Return [start, end) line indexes of the `##` section whose heading matches start_pat."""
    s = next((i for i, l in enumerate(lines) if re.match(rf"^##\s+{start_pat}", l)), -1)
    if s < 0:
        return -1, -1
    e = next((i for i in range(s + 1, len(lines)) if re.match(r"^#{1,2}\s", lines[i])), len(lines))
    return s, e


def table_after(lines: list[str], lo: int, hi: int, first_hdr: str) -> list[list[str]] | None:
    for i in range(lo, hi):
        if lines[i].lstrip().startswith("|") and cells(lines[i])[0].lower() == first_hdr.lower():
            rows = [cells(lines[i])]  # rows[0] = header
            j = i + 1
            while j < hi and lines[j].lstrip().startswith("|"):
                if not is_sep(lines[j]):
                    rows.append(cells(lines[j]))
                j += 1
            return rows
    return None


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    try:
        text = Path(sys.argv[1]).read_text(encoding="utf-8")
    except OSError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    lines = text.splitlines()
    errors: list[str] = []
    warns: list[str] = []

    # E-DIAGRAM
    for n, l in enumerate(lines, 1):
        if re.match(r"^\s*```\s*(plantuml|mermaid|dot|uml)\b", l, re.I):
            errors.append(f"E-DIAGRAM line {n}: diagram fence is forbidden (text-only policy) -> use tables T-SEQ/T-CMP/T-CLS/T-STM/T-FLOW")
        if re.search(r"!\[[^\]]*\]\([^)]*\)", l):
            errors.append(f"E-DIAGRAM line {n}: image link is forbidden (text-only policy)")

    # 2.1 tables
    s21, e21 = section(lines, r"2\.1\b")
    ent_ids: list[str] = []
    if s21 < 0:
        errors.append("E-ENT no `## 2.1` section found")
    else:
        ent = table_after(lines, s21, e21, "Entity ID")
        ift = table_after(lines, s21, e21, "Interface ID")
        if not ent:
            errors.append("E-ENT 2.1 has no table with first header `Entity ID`")
        else:
            ent_ids = [r[0] for r in ent[1:]]
            for i in ent_ids:
                if not re.fullmatch(r"EXT-[A-Z0-9-]+", i):
                    errors.append(f"E-ENT entity id `{i}` must look like EXT-XXX")
            for i in {x for x in ent_ids if ent_ids.count(x) > 1}:
                errors.append(f"E-ENT duplicate entity id {i}")
        if_ids: list[str] = []
        if not ift:
            errors.append("E-IFT 2.1 has no table with first header `Interface ID`")
        else:
            if_ids = [r[0] for r in ift[1:]]
            for i in if_ids:
                if not re.fullmatch(r"IF-[A-Z0-9-]+", i):
                    errors.append(f"E-IFT interface id `{i}` must look like IF-XXX")
            for i in {x for x in if_ids if if_ids.count(x) > 1}:
                errors.append(f"E-IFT duplicate interface id {i}")
        # E-IFREF / W-IFUNUSED
        used: set[str] = set()
        cur = "(doc)"
        for l in lines:
            m = re.match(r"^\|\s*ID\s*\|\s*\|\s*(\S+)\s*\|", l)
            if m:
                cur = m.group(1)
            if re.match(r"^\|\s*Interfaces\s*\|", l):
                for i in re.findall(r"\bIF-[A-Z0-9-]+\b", l):
                    used.add(i)
                    if if_ids and i not in if_ids:
                        errors.append(f"E-IFREF {cur}: interface {i} is not defined in the 2.1 interface table")
        for i in if_ids:
            if i not in used:
                warns.append(f"W-IFUNUSED interface {i} is defined in 2.1 but used by no Scenario")

    # 2.2 scope
    s22, e22 = section(lines, r"2\.2\b")
    if s22 < 0:
        errors.append("E-SCOPE no `## 2.2` section found")
    else:
        body = lines[s22:e22]
        has_in = any(re.match(r"^\*\*In Scope\*\*", l) for l in body)
        has_out = any(re.match(r"^\*\*Out of Scope\*\*", l) for l in body)
        if not (has_in and has_out):
            errors.append("E-SCOPE 2.2 must contain both `**In Scope**` and `**Out of Scope**` lists")
        for l in body:
            if re.match(r"^\s*[-*]\s+", l) and not RE_SRC.search(l):
                warns.append(f"W-SCOPEID scope bullet cites no source ID/function name: {l.strip()[:80]}")

    # 2.3 state machines
    s23, e23 = section(lines, r"2\.3\b")
    if s23 >= 0:
        i = s23
        while i < e23:
            m = re.match(r"^####\s+State Machine:\s*(\S+)", lines[i])
            if not m:
                i += 1
                continue
            sm = m.group(1)
            j = i + 1
            ini = fin = None
            rows: list[list[str]] = []
            while j < e23 and not re.match(r"^#{1,4}\s", lines[j]):
                mi = re.match(r"^Initial:\s*(\S+)(?:\s*[·|]\s*Final:\s*(.+))?$", lines[j].strip())
                if mi:
                    ini, fin = mi.group(1), mi.group(2)
                if lines[j].lstrip().startswith("|") and not is_sep(lines[j]):
                    rows.append(cells(lines[j]))
                j += 1
            if ini is None or fin is None:
                errors.append(f"E-STM {sm}: needs a line `Initial: <State> · Final: <State, ...>`")
                i = j
                continue
            if not rows or [c.lower() for c in rows[0][:5]] != ["#", "from state", "event / trigger", "guard", "to state"]:
                errors.append(f"E-STM {sm}: table header must be `| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |`")
                i = j
                continue
            trans = [(r[1], r[4]) for r in rows[1:] if len(r) >= 5]
            finals = {x.strip() for x in fin.split(",")}
            states = {s for t in trans for s in t}
            for s in sorted(states):
                if s not in SESSION_STATES and not s.startswith("("):
                    warns.append(f"W-STATE {sm}: state `{s}` is not one of the source-spec session states")
            if ini not in states:
                errors.append(f"E-STM {sm}: Initial state {ini} does not appear in the table")
            for f_ in sorted(finals):
                if f_ not in states:
                    errors.append(f"E-STM {sm}: Final state {f_} does not appear in the table")
            for s in sorted(states):
                if s not in finals and not any(a == s for a, _ in trans):
                    errors.append(f"E-STM {sm}: state {s} has no outgoing transition and is not Final (dead end)")
            reach, todo = {ini}, [ini]
            while todo:
                cur_s = todo.pop()
                for a, b in trans:
                    if a == cur_s and b not in reach:
                        reach.add(b)
                        todo.append(b)
            for s in sorted(states - reach):
                errors.append(f"E-STM {sm}: state {s} is not reachable from Initial {ini}")
            i = j
    else:
        warns.append("W-STM no `## 2.3` section (Operating Modes)")

    for w in warns:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"check_context_tables: {len(errors)} error(s), {len(warns)} warning(s) in {sys.argv[1]}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
