#!/usr/bin/env python3
"""check_srs.py — static checker for LD_SWE1_<Function>_SRS.md (stdlib only).

Usage:  py -3 -I tools/check_srs.py <srs.md> [more.md ...] [--known-ids ids.txt] [--strict]

Checks (E = error -> exit 1, W = warning):
  E-STRUCT   required headings missing (1.1-1.5, 2.1-2.3, 3, 3.1, 4, 5, 6)
  E-FENCE    forbidden diagram fence (plantuml/mermaid/dot/uml) or image link — TEXT-ONLY policy
  E-UC-ID    UC heading without `ID: LD_<Feature>_UC_nnn`
  E-SC-ID    scenario ID malformed / does not match UC / does not match the scenario-type heading
  E-DUP      duplicated scenario / NFR ID
  E-FIELD    required scenario field missing (see REQUIRED_SC)
  E-THEN     `Then` empty or T.B.D
  E-SRCREF   `Source reference` empty or cites no source ID (FR-/NFR-/BR-/AC-/C-/A-/RK-/BG-/Snn)
  E-NFR      NFR block missing a required row
  E-SEC5     Section 5 block missing a required row
  W-GWT-DUP  a Given line repeats the When trigger (similarity >= 0.8)
  W-AC       Acceptance Criteria without "shall" or without any number/unit
  W-MAIN-NOCHANGE  MAIN scenario whose Output Data are all "Unchanged"
  W-UC-SIZE  UC with more than 13 scenarios
  W-CATEGORY a scenario-type heading that is empty and has no "None." statement
  W-DEP      Dependency cites an ID that exists neither in this file nor in --known-ids
  W-FEAS     Technical Feasibility not FEASIBLE/UNKNOWN/INFEASIBLE
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SRC_ID = re.compile(r"(?<![A-Za-z0-9_-])((?:FR|NFR|BR|AC|BG|RK|C|A)-[A-Z0-9]+(?:-[A-Z0-9]+)*|S\d\d)(?![A-Za-z0-9_-])")
UC_ID = re.compile(r"^LD_([A-Za-z0-9]+)_UC_(\d{3})$")
SC_ID = re.compile(r"^LD_([A-Za-z0-9]+)_UC_(\d{3})_SC_(MAIN|ALTERNATE|EDGE|EXCEPTION)_(\d{3})$")
NFR_ID = re.compile(r"^LD_NFR_([A-Z]+)_(\d{3})$")
ANY_ID = re.compile(r"\bLD_[A-Za-z0-9]+(?:_UC_\d{3}(?:_SC_(?:MAIN|ALTERNATE|EDGE|EXCEPTION)_\d{3})?|_\d{3})\b|\bLD_NFR_[A-Z]+_\d{3}\b")
FENCE = re.compile(r"^\s*```\s*(plantuml|mermaid|dot|uml|puml)\b", re.I)
IMAGE = re.compile(r"!\[[^\]]*\]\([^)]+\)")
HEAD = re.compile(r"^(#{1,6})\s+(.*?)\s*$")

REQUIRED_HEADINGS = [
    r"^1 Introduction", r"^1\.1 Purpose", r"^1\.2 Scope", r"^1\.3 Definitions", r"^1\.4 References", r"^1\.5 Overview",
    r"^2 System Context", r"^2\.1 ", r"^2\.2 ", r"^2\.3 ", r"^3 Functional Requirements", r"^3\.1 Condition",
    r"^4 Non-functional Requirements", r"^5 Operating environment impact analysis", r"^6 Traceability",
]
# (field, subfield) pairs; subfield "" means the row's content itself
REQUIRED_SC = [
    ("ID", ""), ("Type", ""), ("Product Variant", ""), ("Status", ""),
    ("Description", "Given"), ("Description", "When"), ("Description", "Then"),
    ("Input Data", "State"), ("Input Data", "Audio"), ("Input Data", "UI"), ("Input Data", "Data"),
    ("Output Data", "State"), ("Output Data", "Audio"), ("Output Data", "UI"), ("Output Data", "Data"),
    ("Acceptance Criteria", ""), ("Verification", ""), ("Dependency", ""), ("Priority", ""),
    ("Operating mode", ""), ("Technical Feasibility", ""), ("Source reference", ""), ("Interfaces", ""),
]
REQUIRED_NFR = ["ID", "Type", "Product Variant", "Status", "Description", "Acceptance Criteria", "Verification",
                "Source reference", "Priority"]
REQUIRED_SEC5 = ["Requirement ID", "Impact Type", "Impact Description", "Severity", "Risk"]
TYPE_WORD = {"MAIN": "Main Scenario", "ALTERNATE": "Alternate Scenario", "EDGE": "Edge Scenario", "EXCEPTION": "Exception Scenario"}


class Report:
    def __init__(self, name: str):
        self.name, self.items = name, []

    def add(self, level: str, line: int, code: str, msg: str):
        self.items.append((level, line, code, msg))

    @property
    def errors(self):
        return [i for i in self.items if i[0] == "E"]


def cells(line: str) -> list[str]:
    parts = line.strip().strip("|").split("|")
    return [p.strip() for p in parts]


def tokens(s: str) -> set[str]:
    return set(re.findall(r"\w+", s.lower()))


def jacc(a: str, b: str) -> float:
    ta, tb = tokens(a), tokens(b)
    return len(ta & tb) / len(ta | tb) if ta and tb else 0.0


def parse_tables(lines: list[str]):
    """yield (start_line_no, header_cells, rows[(line_no, cells)]) for each pipe table."""
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            hdr, start, rows = cells(lines[i]), i + 1, []
            i += 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append((i + 1, cells(lines[i])))
                i += 1
            yield start, hdr, rows
        else:
            i += 1


def check_file(path: Path, known: set[str]) -> Report:
    r = Report(path.name)
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    # --- text-only policy
    for n, l in enumerate(lines, 1):
        if FENCE.match(l):
            r.add("E", n, "E-FENCE", "diagram fence is forbidden (TEXT-ONLY policy) — use a T-SEQ/T-CMP/T-CLS/T-STM table")
        if IMAGE.search(l):
            r.add("E", n, "E-FENCE", "image link is forbidden (TEXT-ONLY policy)")

    # --- headings
    heads = [(n, m.group(1), m.group(2)) for n, l in enumerate(lines, 1) if (m := HEAD.match(l))]
    titles = [t for _, _, t in heads]
    for pat in REQUIRED_HEADINGS:
        if not any(re.search(pat, t) for t in titles):
            r.add("E", 1, "E-STRUCT", f"missing heading matching /{pat}/")

    # --- walk headings to know UC / scenario-type context
    ctx_uc, ctx_type, uc_line = None, None, {}
    type_scn_count: dict[tuple[str, str], int] = {}
    cat_heading_line: dict[tuple[str, str], int] = {}
    uc_scn_count: dict[str, int] = {}
    uc_for_line: dict[int, tuple[str | None, str | None]] = {}
    cur_uc, cur_type = None, None
    for n, l in enumerate(lines, 1):
        m = HEAD.match(l)
        if m:
            lvl, title = len(m.group(1)), m.group(2)
            if lvl == 3 and re.match(r"^3\.\d+\.\d+\s", title):
                cur_uc, cur_type = None, None
                uc_line[n] = title
                # ID line must follow within 3 lines
                found = None
                for k in range(n, min(n + 4, len(lines))):
                    mm = re.match(r"^ID:\s*(\S+?)(?:<br>)?\s*$", lines[k].strip())
                    if mm:
                        found = mm.group(1)
                        break
                if not found or not UC_ID.match(found):
                    r.add("E", n, "E-UC-ID", f"UC heading '{title[:50]}' lacks a valid 'ID: LD_<Feature>_UC_nnn' line")
                else:
                    cur_uc = found
                    uc_scn_count[cur_uc] = 0
            elif lvl == 4:
                for t, w in TYPE_WORD.items():
                    if re.match(rf"^3\.\d+\.\d+\.\d+\s+{w}", title):
                        cur_type = t
                        if cur_uc:
                            cat_heading_line[(cur_uc, t)] = n
                            type_scn_count.setdefault((cur_uc, t), 0)
                        break
            elif lvl <= 3:  # a feature (3.x), other section, or non-UC level-3 heading ends the UC context
                cur_uc, cur_type = None, None
        uc_for_line[n] = (cur_uc, cur_type)

    all_ids: set[str] = set()
    seen: dict[str, int] = {}
    cited_deps: list[tuple[int, str]] = []
    sc_ids_in_file: set[str] = set()

    for start, hdr, rows in parse_tables(lines):
        h0 = hdr[0].lower() if hdr else ""
        first_cells = [c[0] if c else "" for _, c in rows]
        # ---------- scenario table
        if [x.lower() for x in hdr[:3]] == ["field", "subfield", "content"]:
            fields: dict[tuple[str, str], str] = {}
            cur_field = ""
            for _, c in rows:
                if len(c) < 3:
                    continue
                if c[0]:
                    cur_field = c[0]
                fields[(cur_field, c[1])] = c[2]
            sid = fields.get(("ID", ""), "")
            ln = rows[0][0] if rows else start
            m = SC_ID.match(sid)
            if not m:
                r.add("E", ln, "E-SC-ID", f"scenario ID '{sid}' malformed (LD_<Feature>_UC_nnn_SC_<TYPE>_nnn)")
                continue
            cuc, ctype = uc_for_line.get(start, (None, None))
            uc_part = f"LD_{m.group(1)}_UC_{m.group(2)}"
            if cuc and uc_part != cuc:
                r.add("E", ln, "E-SC-ID", f"{sid}: UC part '{uc_part}' != enclosing UC '{cuc}'")
            if ctype and m.group(3) != ctype:
                r.add("E", ln, "E-SC-ID", f"{sid}: type {m.group(3)} placed under '{TYPE_WORD[ctype]}' heading")
            if cuc and ctype:
                type_scn_count[(cuc, ctype)] = type_scn_count.get((cuc, ctype), 0) + 1
                uc_scn_count[cuc] = uc_scn_count.get(cuc, 0) + 1
            if sid in seen:
                r.add("E", ln, "E-DUP", f"duplicate scenario ID {sid} (first at line {seen[sid]})")
            seen[sid] = ln
            sc_ids_in_file.add(sid)
            all_ids.add(sid)
            for key in REQUIRED_SC:
                if not fields.get(key, "").strip():
                    r.add("E", ln, "E-FIELD", f"{sid}: missing/empty field {key[0]}{('/' + key[1]) if key[1] else ''}")
            then = fields.get(("Description", "Then"), "")
            if re.fullmatch(r"\s*(T\.?B\.?D\.?)?\s*", then):
                r.add("E", ln, "E-THEN", f"{sid}: 'Then' is empty or T.B.D")
            src = fields.get(("Source reference", ""), "")
            if not SRC_ID.search(src):
                r.add("E", ln, "E-SRCREF", f"{sid}: 'Source reference' cites no source ID (FR-/NFR-/BR-/AC-/C-/S..)")
            given, when = fields.get(("Description", "Given"), ""), fields.get(("Description", "When"), "")
            for g in re.split(r"<br>|\bAND\b", given):
                if g.strip() and when and jacc(g, when) >= 0.8:
                    r.add("W", ln, "W-GWT-DUP", f"{sid}: a Given clause repeats the When trigger — state the pre-condition only")
                    break
            ac = fields.get(("Acceptance Criteria", ""), "")
            if ac and (not re.search(r"\bshall\b", ac, re.I) or not re.search(r"\d", ac)):
                r.add("W", ln, "W-AC", f"{sid}: Acceptance Criteria should use 'shall' and a measurable number/unit (else flag a Q-code)")
            if m.group(3) == "MAIN":
                outs = [fields.get(("Output Data", s), "") for s in ("State", "Audio", "UI", "Data")]
                if all(re.fullmatch(r"\s*(unchanged|any|-|—)\s*", o, re.I) for o in outs):
                    r.add("W", ln, "W-MAIN-NOCHANGE", f"{sid}: MAIN scenario outputs nothing but 'Unchanged'")
            feas = fields.get(("Technical Feasibility", ""), "")
            if feas and not re.match(r"^(FEASIBLE|UNKNOWN|INFEASIBLE)\b", feas):
                r.add("W", ln, "W-FEAS", f"{sid}: Technical Feasibility should start with FEASIBLE/UNKNOWN/INFEASIBLE")
            for d in ANY_ID.findall(fields.get(("Dependency", ""), "")):
                cited_deps.append((ln, d))
        # ---------- NFR / section-5 two-column tables
        elif len(hdr) == 2 and (hdr[0].lower() in ("id", "field")):
            kv = {}
            if hdr[0].lower() == "id":
                kv["ID"] = hdr[1]
            for _, c in rows:
                if len(c) >= 2:
                    kv[c[0]] = c[1]
            if hdr[0].lower() == "id":
                nid = kv.get("ID", "")
                ln = start
                if NFR_ID.match(nid):
                    if nid in seen:
                        r.add("E", ln, "E-DUP", f"duplicate NFR ID {nid}")
                    seen[nid] = ln
                    all_ids.add(nid)
                    for k in REQUIRED_NFR:
                        if not kv.get(k, "").strip():
                            r.add("E", ln, "E-NFR", f"{nid}: missing row '{k}'")
                    if not SRC_ID.search(kv.get("Source reference", "")):
                        r.add("E", ln, "E-SRCREF", f"{nid}: 'Source reference' cites no source ID")
                else:
                    r.add("E", ln, "E-NFR", f"NFR ID '{nid}' malformed (LD_NFR_<CATEGORY>_nnn)")
            elif "Requirement ID" in kv:
                ln = start
                for k in REQUIRED_SEC5:
                    if not kv.get(k, "").strip():
                        r.add("E", ln, "E-SEC5", f"section-5 block missing row '{k}'")
                for d in ANY_ID.findall(kv.get("Requirement ID", "")):
                    cited_deps.append((ln, d))

    # ---------- categories
    for (uc, t), ln in cat_heading_line.items():
        if type_scn_count.get((uc, t), 0) == 0:
            seg_end = min([x for x in cat_heading_line.values() if x > ln] + [len(lines)])
            seg = "\n".join(lines[ln:seg_end])
            if not re.search(r"^\s*None\b", seg, re.M):
                r.add("W", ln, "W-CATEGORY", f"{uc}: '{TYPE_WORD[t]}' is empty and has no 'None. <reason>' statement")
    for uc, c in uc_scn_count.items():
        if c > 13:
            r.add("W", 1, "W-UC-SIZE", f"{uc}: {c} scenarios (> 13) — split the UC (1 UC per goal)")

    for ln, d in cited_deps:
        if d not in all_ids and d not in known and not UC_ID.match(d):
            r.add("W", ln, "W-DEP", f"cited ID {d} not found in this file or --known-ids")
    return r


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--known-ids", help="text file with extra valid IDs (one per line / any text)")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    a = ap.parse_args()
    known: set[str] = set()
    if a.known_ids and Path(a.known_ids).exists():
        known = set(ANY_ID.findall(Path(a.known_ids).read_text(encoding="utf-8")))
    bad = 0
    for f in a.files:
        rep = check_file(Path(f), known)
        e = len(rep.errors)
        w = len(rep.items) - e
        print(f"== {rep.name}: {e} error(s), {w} warning(s)")
        for lvl, ln, code, msg in sorted(rep.items, key=lambda x: (x[0] != "E", x[1])):
            print(f"  [{lvl}] L{ln} {code}: {msg}")
        if e or (a.strict and w):
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
