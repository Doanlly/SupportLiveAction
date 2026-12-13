#!/usr/bin/env python3
"""
tools/write_impact_table.py  (stdlib only; run as:  py -3 -I tools/write_impact_table.py ...)

Write, patch, reset and CHECK the SRS "# 5 Operating environment impact analysis" section of an
LD_SWE1_<Function>_SRS.md file (environment-impact-analyzer skill, LiveApp). It never decides content:
the caller authors the table body first and saves it to --content-file.

Modes
  scenarios       (read-only)  Print a compact digest of every scenario of the SRS (ID, Priority,
                               hard-rule flag, When, Then, Output Data, AC, Source reference) so the
                               agent does not have to read the whole file.   --file [--id SUBSTR]
  reset-section   Replace subsection 5.n (or "all") by the placeholder text; for a RE-RUN over a
                               Section 5 that already has tables.            --section --file --yes
  append-table    Insert "### 5.n.k <Resource> (<Impact Type>)" + a 6-row table into subsection 5.n
                               (replaces the placeholder / the previous text when it is the first table).
  patch-field     Replace ONE field value of an existing table (Requirement ID / Impact Description /
                               Severity / Risk), anchored by --resource + --impact-type.
  set-no-impact   Replace an EMPTY subsection by a "No impact identified. <reason>" sentence
                               (refuses when the subsection already has a table).
  check           Validate the whole Section 5: structure, 6-row order, column names, Impact Type,
                               Severity rule, Requirement IDs exist in the SRS, scenario coverage,
                               optional "only Section 5 changed" comparison (--against).

Table frame (exactly 6 rows, this order; column name depends on the subsection):
  | Field | Value |
  | --- | --- |
  | Requirement ID | <SC id>,<br><SC id>,<hr><SC id> |      (<hr> between Features, ,<br> inside a Feature)
  | HW Element  (5.1)  or  Resource Type (5.2 / 5.3 / 5.4) | <Resource> |
  | Impact Type | Usage | Constraint |
  | Impact Description | The SW shall use <Resource> to ... |
  | Severity | Low | Medium | High |
  | Risk | None identified. <reason>   or   <risk content> - <reason> |
Severity rule (checked): Usage -> Low; Constraint -> Medium, or High when a cited scenario has
Priority = Critical or its Source reference cites C-1..C-4 / BR-004.

Examples
  py -3 -I tools/write_impact_table.py --mode scenarios --file out.md
  py -3 -I tools/write_impact_table.py --mode reset-section --section all --file out.md --yes
  py -3 -I tools/write_impact_table.py --mode append-table --section 5.1 --resource "Vibration Motor" \
      --impact-type Usage --file out.md --content-file body.md
  py -3 -I tools/write_impact_table.py --mode patch-field --section 5.4 --resource "RAM" \
      --impact-type Usage --field "Requirement ID" --file out.md --content-file value.md
  py -3 -I tools/write_impact_table.py --mode set-no-impact --section 5.3 --file out.md --content-file why.md
  py -3 -I tools/write_impact_table.py --mode check --file out.md --against in.md [--exempt ID,ID]

Notes
  - append-table: --content-file holds ONLY the table (header row .. Risk row) plus optional trailing
    paragraphs that start with "Note:", "Business Rule:" or "⚠️ Not yet confirmed (Qn)". The heading line is
    generated from --resource / --impact-type; do not include it.
  - patch-field: --content-file holds ONLY the new cell value, on one line.
  - Line endings (LF or CRLF) of the target file are preserved.
Exit code: 0 = success, 1 = error (message on stderr).
"""
from __future__ import annotations

import argparse
import difflib
import os
import re
import sys

SECTION_COLUMN = {"5.1": "HW Element", "5.2": "Resource Type", "5.3": "Resource Type", "5.4": "Resource Type"}
IMPACT_TYPES = ["Usage", "Constraint"]
SEVERITIES = ["Low", "Medium", "High"]
VALID_PATCH_FIELDS = ["Requirement ID", "Impact Description", "Severity", "Risk"]
PLACEHOLDER = "Pending environment impact analysis."
TRAILING_OK = ("Note:", "Business Rule:", "⚠️ Not yet confirmed (Q")

SC = r"LD_[A-Za-z0-9]+_UC_\d{3}_SC_(?:MAIN|ALTERNATE|EDGE|EXCEPTION)_\d{3}"
SC_RE = re.compile(rf"^{SC}$")
REQ_ID_RE = re.compile(rf"^{SC}(?:,<(?:br|hr)>{SC})*$")
SC_ROW_RE = re.compile(rf"^\|\s*ID\s*\|\s*\|\s*({SC})\s*\|\s*$")
HARD_RULE_RE = re.compile(r"(?<![A-Za-z0-9_-])(C-[1-4]|BR-004)(?![A-Za-z0-9_-])")


# ------------------------------------------------------------------ file helpers
_BOM = {}  # abspath -> file started with a UTF-8 BOM (PowerShell 5.1 'Set-Content -Encoding utf8' adds one)


def _read(path):
    """Read UTF-8 (with or without BOM); return (text with LF endings, original newline). A BOM is remembered
    and written back by _write, so an SRS keeps its encoding; a BOM in a --content-file never leaks into cells."""
    with open(path, "rb") as f:
        data = f.read()
    _BOM[os.path.abspath(path)] = data.startswith(b"\xef\xbb\xbf")
    raw = data.decode("utf-8-sig")
    nl = "\r\n" if "\r\n" in raw else "\n"
    return raw.replace("\r\n", "\n"), nl


def _write(path, text, nl):
    data = text.replace("\n", nl).encode("utf-8")
    if _BOM.get(os.path.abspath(path), False):
        data = b"\xef\xbb\xbf" + data
    with open(path, "wb") as f:
        f.write(data)


def _read_content(path):
    text, _ = _read(path)
    return text.strip()


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


# ------------------------------------------------------------------ section helpers
def find_subsection_span(text, num):
    """(heading_start, heading_end, subsection_end) of '## 5.n ...'."""
    m = re.search(rf"^## {re.escape(num)} .*$", text, re.MULTILINE)
    if not m:
        raise ValueError(f'Subsection heading not found: "## {num} ..."')
    nxt = re.search(r"\n#{1,2} ", text[m.end():])
    return m.start(), m.end(), (m.end() + nxt.start() if nxt else len(text))


def find_any_table_headings(sub_text, num):
    return list(re.finditer(rf"^### {re.escape(num)}\.(\d+) .*$", sub_text, re.MULTILINE))


def find_table_by_resource(sub_text, num, resource, impact_type):
    pat = re.compile(rf"^### {re.escape(num)}\.\d+ {re.escape(resource)} \({re.escape(impact_type)}\)\s*$", re.MULTILINE)
    ms = list(pat.finditer(sub_text))
    if not ms:
        raise ValueError(f'Table not found for Resource="{resource}" Impact Type="{impact_type}" under section {num} '
                         f"- check exact spelling / parentheses.")
    if len(ms) > 1:
        raise ValueError(f"Found {len(ms)} tables for Resource=\"{resource}\" ({impact_type}) under section {num} - ambiguous; "
                         f"the file violates the merge rule, merge them manually first.")
    m = ms[0]
    nxt = re.search(r"\n#{1,3} ", sub_text[m.end():])
    return m.start(), (m.end() + nxt.start() if nxt else len(sub_text))


# ------------------------------------------------------------------ table validation
def split_body(body):
    """-> (table_lines, trailing_lines)."""
    lines = body.split("\n")
    i = 0
    while i < len(lines) and lines[i].lstrip().startswith("|"):
        i += 1
    return lines[:i], [l for l in lines[i:] if l.strip()]


def validate_table(table_lines, num, resource, impact_type):
    """-> (errors, warnings, rowdict)."""
    errs, warns, rows = [], [], {}
    col = SECTION_COLUMN.get(num)
    if col is None:
        return [f"section {num} is not one of 5.1-5.4"], warns, rows
    expected = ["Requirement ID", col, "Impact Type", "Impact Description", "Severity", "Risk"]
    if len(table_lines) < 2 or cells(table_lines[0]) != ["Field", "Value"] or not re.match(r"^\|\s*-+\s*\|\s*-+\s*\|\s*$", table_lines[1]):
        return ["table must start with '| Field | Value |' and a '| --- | --- |' separator row"], warns, rows
    data = table_lines[2:]
    names = []
    for l in data:
        c = cells(l)
        if len(c) != 2:
            errs.append(f"row must have exactly 2 cells (no '|' inside a cell): {l[:70]}")
            continue
        names.append(c[0])
        rows[c[0]] = c[1]
    if names != expected:
        errs.append(f"rows must be exactly {expected} in this order; found {names}")
        return errs, warns, rows
    if rows[col] != resource:
        errs.append(f"'{col}' value '{rows[col]}' must equal --resource / heading '{resource}'")
    if rows["Impact Type"] != impact_type:
        errs.append(f"'Impact Type' value '{rows['Impact Type']}' must equal '{impact_type}'")
    if impact_type not in IMPACT_TYPES:
        errs.append(f"Impact Type must be one of {IMPACT_TYPES}")
    sev = rows["Severity"]
    if sev not in SEVERITIES:
        errs.append(f"Severity must be one of {SEVERITIES}")
    elif impact_type == "Usage" and sev != "Low":
        errs.append("Usage must have Severity Low")
    elif impact_type == "Constraint" and sev == "Low":
        errs.append("Constraint must have Severity Medium or High")
    rid = rows["Requirement ID"]
    if not REQ_ID_RE.match(rid):
        errs.append("Requirement ID must be scenario IDs joined by ',<br>' (same Feature) or ',<hr>' (next Feature), e.g. "
                    "LD_X_UC_001_SC_MAIN_001,<br>LD_X_UC_001_SC_EDGE_001 (no UC-level IDs, no spaces)")
    else:
        ids = re.split(r",<(?:br|hr)>", rid)
        if len(ids) != len(set(ids)):
            errs.append("Requirement ID lists the same scenario twice")
    if not rows["Impact Description"].startswith("The SW shall use "):
        errs.append("Impact Description must start with 'The SW shall use '")
    risk = rows["Risk"]
    if risk.startswith("None identified."):
        if len(risk) < 30:
            errs.append("Risk 'None identified.' must be followed by a short reason")
    elif " - " not in risk:
        errs.append("Risk must be '<risk content> - <reason>' or 'None identified. <reason>'")
    for k in ("Impact Description", "Risk"):
        if re.search(r"[^\x00-\x7f]", rows[k]):
            warns.append(f"{k} contains non-ASCII characters (normative text is English; quoted UI strings are the only exception)")
    return errs, warns, rows


def validate_trailing(trailing):
    return [f"trailing line must start with one of {TRAILING_OK}: {l[:60]}" for l in trailing if not l.startswith(TRAILING_OK)]


# ------------------------------------------------------------------ scenario parsing (for scenarios / check)
def parse_scenarios(text):
    """-> (scenarios{id: dict}, uc_desc{uc_id: text}, order[list of ids])"""
    lines = text.split("\n")
    sc, order, uc_desc = {}, [], {}
    for i, l in enumerate(lines):
        m = re.match(r"^ID:\s*(LD_[A-Za-z0-9]+_UC_\d{3})(?:<br>)?\s*$", l.strip())
        if m and i + 1 < len(lines):
            d = re.match(r"^Description:\s*(.*)$", lines[i + 1].strip())
            if d:
                uc_desc[m.group(1)] = d.group(1)
        m = SC_ROW_RE.match(l.strip())
        if not m:
            continue
        sid = m.group(1)
        f, cur = {}, ""
        j = i
        while j < len(lines) and lines[j].lstrip().startswith("|"):
            c = cells(lines[j])
            if len(c) >= 3:
                if c[0]:
                    cur = c[0]
                f[(cur, c[1])] = c[2]
            j += 1
        sc[sid] = f
        order.append(sid)
    return sc, uc_desc, order


def sget(f, field, sub=""):
    return f.get((field, sub), "").replace("<br>", "; ").strip()


def cmd_scenarios(args):
    text, _ = _read(args.file)
    sc, uc_desc, order = parse_scenarios(text)
    if not order:
        raise ValueError("no scenario tables found (expected rows like '| ID | | LD_<Feature>_UC_nnn_SC_<TYPE>_nnn |')")
    shown_uc = set()
    n = 0
    for sid in order:
        if args.id and args.id not in sid:
            continue
        n += 1
        uc = sid.split("_SC_")[0]
        f = sc[sid]
        if uc not in shown_uc:
            shown_uc.add(uc)
            print(f"UC {uc}: {uc_desc.get(uc, '(no Description line found)')}")
        hard = sorted(set(HARD_RULE_RE.findall(sget(f, "Source reference"))))
        print(f"- {sid} | Priority={sget(f, 'Priority')} | Mode={sget(f, 'Operating mode')} | HardRule={','.join(hard) or '-'} | Dep={sget(f, 'Dependency')}")
        print(f"    Given: {sget(f, 'Description', 'Given')}")
        print(f"    When : {sget(f, 'Description', 'When')}")
        print(f"    Then : {sget(f, 'Description', 'Then')}")
        print("    Out  : " + " | ".join(f"{k}={sget(f, 'Output Data', k)}" for k in ("State", "Audio", "UI", "Data")))
        print(f"    AC   : {sget(f, 'Acceptance Criteria')}")
        print(f"    Src  : {sget(f, 'Source reference')}")
    print(f"scenarios shown: {n} of {len(order)}")


# ------------------------------------------------------------------ modes: write
def cmd_reset_section(args):
    if not args.yes:
        raise ValueError("reset-section replaces existing Section 5 content; pass --yes to confirm (work on the output copy only)")
    text, nl = _read(args.file)
    nums = list(SECTION_COLUMN) if args.section == "all" else [args.section]
    for num in nums:
        s, he, se = find_subsection_span(text, num)
        text = text[:he] + "\n" + PLACEHOLDER + "\n" + text[se:]
    _write(args.file, text, nl)
    print(f"OK reset-section {','.join(nums)}")


def cmd_append_table(args):
    text, nl = _read(args.file)
    _, he, se = find_subsection_span(text, args.section)
    sub = text[he:se]
    existing = find_any_table_headings(sub, args.section)
    body = _read_content(args.content_file)
    tl, trailing = split_body(body)
    errs, warns, _ = validate_table(tl, args.section, args.resource, args.impact_type)
    errs += validate_trailing(trailing)
    heading_re = re.compile(rf"^### {re.escape(args.section)}\.\d+ {re.escape(args.resource)} \({re.escape(args.impact_type)}\)\s*$", re.MULTILINE)
    if heading_re.search(sub):
        errs.append(f'a table for "{args.resource}" ({args.impact_type}) already exists in {args.section} - use patch-field to merge (one table per Resource + Impact Type)')
    if errs:
        raise ValueError("content-file rejected:\n  - " + "\n  - ".join(errs))
    for w in warns:
        print(f"WARN {w}", file=sys.stderr)
    n = (max(int(m.group(1)) for m in existing) + 1) if existing else 1
    block = f"### {args.section}.{n} {args.resource} ({args.impact_type})\n\n{body}\n"
    if not existing:
        result = text[:he] + "\n\n" + block + text[se:]
    else:
        result = text[:se].rstrip("\n") + "\n\n" + block + text[se:]
    _write(args.file, result, nl)
    print(f"OK append-table {args.section}.{n} :: {args.resource} ({args.impact_type})")


def cmd_patch_field(args):
    text, nl = _read(args.file)
    _, he, se = find_subsection_span(text, args.section)
    sub = text[he:se]
    ts, te = find_table_by_resource(sub, args.section, args.resource, args.impact_type)
    table = sub[ts:te]
    pat = re.compile(rf"^\| {re.escape(args.field)} \|.*$", re.MULTILINE)
    ms = list(pat.finditer(table))
    if not ms:
        raise ValueError(f'Field "{args.field}" not found in table "{args.resource}" ({args.impact_type})')
    if len(ms) > 1:
        raise ValueError(f'Field "{args.field}" matched {len(ms)} rows - ambiguous')
    val = _read_content(args.content_file)
    if "\n" in val:
        raise ValueError("content-file for patch-field must be ONE line (use <br> / <hr> inside the cell, never a real line break)")
    if "|" in val:
        raise ValueError("cell value must not contain '|'")
    if args.field == "Requirement ID" and not REQ_ID_RE.match(val):
        raise ValueError("Requirement ID must be scenario IDs joined by ',<br>' or ',<hr>' (see --help)")
    if args.field == "Severity" and val not in SEVERITIES:
        raise ValueError(f"Severity must be one of {SEVERITIES}")
    if args.field == "Impact Description" and not val.startswith("The SW shall use "):
        raise ValueError("Impact Description must start with 'The SW shall use '")
    if args.field == "Risk" and not (val.startswith("None identified.") or " - " in val):
        raise ValueError("Risk must be '<risk content> - <reason>' or 'None identified. <reason>'")
    abs0, abs1 = he + ts + ms[0].start(), he + ts + ms[0].end()
    _write(args.file, text[:abs0] + f"| {args.field} | {val} |" + text[abs1:], nl)
    print(f'OK patch-field "{args.field}" in {args.resource} ({args.impact_type})')


def cmd_set_no_impact(args):
    text, nl = _read(args.file)
    _, he, se = find_subsection_span(text, args.section)
    tables = find_any_table_headings(text[he:se], args.section)
    if tables:
        raise ValueError(f"Refusing to overwrite: section {args.section} already has {len(tables)} table(s).")
    msg = _read_content(args.content_file)
    if not msg.startswith("No impact identified."):
        raise ValueError("content must start with 'No impact identified.' followed by a concrete reason")
    if len(msg) < 40:
        raise ValueError("give a concrete reason after 'No impact identified.' (what this Function does instead)")
    _write(args.file, text[:he] + "\n\n" + msg + "\n" + text[se:], nl)
    print(f"OK set-no-impact {args.section}")


# ------------------------------------------------------------------ mode: check
def strip_scope(text):
    """Remove the TOC block and Section 5 so that the rest can be compared."""
    text = re.sub(r"<!-- TOC:BEGIN -->.*?<!-- TOC:END -->", "<!-- TOC -->", text, flags=re.S)
    m = re.search(r"^# 5 Operating environment impact analysis.*$", text, re.M)
    if m:
        nxt = re.search(r"\n# ", text[m.end():])
        end = m.end() + nxt.start() if nxt else len(text)
        text = text[:m.start()] + "# 5 (section replaced)\n" + text[end:]
    return text


def cmd_check(args):
    text, _ = _read(args.file)
    errs, warns = [], []
    sc, _uc, order = parse_scenarios(text)
    if not order:
        errs.append("no scenario tables found in the file - cannot check Requirement IDs / coverage")
    cited, n_tables = {}, 0
    for num in SECTION_COLUMN:
        try:
            _, he, se = find_subsection_span(text, num)
        except ValueError as e:
            errs.append(str(e))
            continue
        sub = text[he:se]
        if PLACEHOLDER in sub:
            errs.append(f"{num}: still the placeholder '{PLACEHOLDER}'")
        heads = find_any_table_headings(sub, num)
        has_no_impact = re.search(r"^No impact identified\.", sub, re.M) is not None
        if not heads and not has_no_impact and PLACEHOLDER not in sub:
            errs.append(f"{num}: neither a table nor a 'No impact identified. <reason>' sentence")
        if heads and has_no_impact:
            errs.append(f"{num}: has tables AND a 'No impact identified.' sentence (contradiction)")
        seen = set()
        for k, hm in enumerate(heads, 1):
            line = hm.group(0)
            hm2 = re.match(rf"^### {re.escape(num)}\.(\d+) (.*?) \((Usage|Constraint)\)\s*$", line)
            if not hm2:
                errs.append(f"{line[:70]}: heading must be '### {num}.n <Resource> (Usage|Constraint)'")
                continue
            if int(hm2.group(1)) != k:
                errs.append(f"{line[:70]}: table numbering must be consecutive ({num}.{k} expected)")
            res, typ = hm2.group(2), hm2.group(3)
            if (res, typ) in seen:
                errs.append(f"{num}: duplicate table for {res} ({typ})")
            seen.add((res, typ))
            rest = sub[hm.end():]
            nxt = re.search(r"\n#{1,3} ", rest)
            block = rest[:nxt.start()] if nxt else rest
            tl, trailing = split_body(block.strip("\n"))
            e, w, rows = validate_table(tl, num, res, typ)
            e += validate_trailing(trailing)
            errs += [f"{num}.{k} {res} ({typ}): {x}" for x in e]
            warns += [f"{num}.{k} {res} ({typ}): {x}" for x in w]
            n_tables += 1
            if rows.get("Requirement ID") and REQ_ID_RE.match(rows["Requirement ID"]):
                ids = re.split(r",<(?:br|hr)>", rows["Requirement ID"])
                for i in ids:
                    cited.setdefault(i, []).append(f"{num}.{k}")
                    if i not in sc:
                        errs.append(f"{num}.{k}: Requirement ID {i} does not exist in this SRS")
                if typ == "Constraint" and all(i in sc for i in ids):
                    crit = any(sget(sc[i], "Priority") == "Critical" for i in ids)
                    hard = any(HARD_RULE_RE.search(sget(sc[i], "Source reference")) for i in ids)
                    want = "High" if (crit or hard) else "Medium"
                    if rows.get("Severity") != want:
                        why = "a cited scenario is Critical or cites C-1..C-4/BR-004" if want == "High" else "no cited scenario is Critical and none cites C-1..C-4/BR-004"
                        errs.append(f"{num}.{k} {res} (Constraint): Severity must be {want} ({why}), found {rows.get('Severity')}")
    exempt = [x.strip() for x in (args.exempt or "").split(",") if x.strip()]
    for x in exempt:
        if x not in sc:
            errs.append(f"--exempt {x}: not a scenario of this SRS")
        elif x in cited:
            errs.append(f"--exempt {x}: is cited in {cited[x]} - it is not 'no impact'")
    missing = [s for s in order if s not in cited and s not in exempt]
    for s in missing:
        errs.append(f"coverage: scenario {s} is cited by no Section 5 table and is not listed in --exempt (no-impact scenarios must be declared)")
    if args.against:
        other, _ = _read(args.against)
        a, b = strip_scope(other).split("\n"), strip_scope(text).split("\n")
        if a != b:
            diff = [d for d in difflib.unified_diff(a, b, "input", "output", n=0, lineterm="") if not d.startswith(("---", "+++"))]
            errs.append("text outside Section 5 / TOC differs from --against (only Section 5 may change); first differences:\n      " + "\n      ".join(diff[:8]))
    print(f"check: {n_tables} table(s); scenarios {len(order)}: cited {len([s for s in order if s in cited])}, exempt {len(exempt)}, uncovered {len(missing)}")
    for w in warns:
        print(f"WARN  {w}")
    for e in errs:
        print(f"ERROR {e}")
    print(f"RESULT: {'FAIL' if errs else 'PASS'} ({len(errs)} error(s), {len(warns)} warning(s))")
    if errs:
        sys.exit(1)


# ------------------------------------------------------------------ main
def main():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mode", required=True, choices=["scenarios", "reset-section", "append-table", "patch-field", "set-no-impact", "check"])
    p.add_argument("--section", help='5.1 .. 5.4 (reset-section also accepts "all")')
    p.add_argument("--resource")
    p.add_argument("--impact-type", choices=IMPACT_TYPES)
    p.add_argument("--field", help=f"patch-field: one of {VALID_PATCH_FIELDS}")
    p.add_argument("--file", required=True, help="the OUTPUT copy of the SRS (never the original)")
    p.add_argument("--content-file")
    p.add_argument("--against", help="check: the original (input) SRS; text outside Section 5 and TOC must be identical")
    p.add_argument("--exempt", help="check: comma-separated scenario IDs that have no environment impact (declared)")
    p.add_argument("--id", help="scenarios: only IDs containing this substring")
    p.add_argument("--yes", action="store_true", help="reset-section: confirm")
    a = p.parse_args()

    def need(cond, msg):
        if not cond:
            print(f"ERROR: {msg}", file=sys.stderr)
            sys.exit(1)

    need(os.path.exists(a.file), f"--file not found: {a.file}")
    if a.mode in ("append-table", "patch-field", "set-no-impact"):
        need(a.content_file and os.path.exists(a.content_file), f"--content-file required and must exist for --mode {a.mode}")
    if a.mode in ("append-table", "patch-field", "set-no-impact", "reset-section"):
        need(a.section in (list(SECTION_COLUMN) + (["all"] if a.mode == "reset-section" else [])), "--section must be 5.1, 5.2, 5.3 or 5.4" + (' (or "all")' if a.mode == "reset-section" else ""))
    if a.mode in ("append-table", "patch-field"):
        need(a.resource and a.impact_type, f"--resource and --impact-type are required for --mode {a.mode}")
    if a.mode == "patch-field":
        need(a.field in VALID_PATCH_FIELDS, f"--field must be one of {VALID_PATCH_FIELDS}")
    if a.against:
        need(os.path.exists(a.against), f"--against not found: {a.against}")
    try:
        {"scenarios": cmd_scenarios, "reset-section": cmd_reset_section, "append-table": cmd_append_table,
         "patch-field": cmd_patch_field, "set-no-impact": cmd_set_no_impact, "check": cmd_check}[a.mode](a)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
