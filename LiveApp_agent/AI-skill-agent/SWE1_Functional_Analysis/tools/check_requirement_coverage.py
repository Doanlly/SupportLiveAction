#!/usr/bin/env python3
"""
tools/check_requirement_coverage.py  (LiveApp, stdlib only)

Coverage gate "CV5": does EVERY source requirement ID in scope actually appear in at least one
`Source reference` row of the SRS file (Scenario table or NFR block)?  It answers this mechanically,
so nobody has to re-read 50+ requirements by eye.

Source of IDs = the app's own source spec (read-only):
  "Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0 ... .md"
ID grammar understood (same as SWE1_Requirements_Analysis/tools/build_traceability.py):
  bullets : - **FR-LIVE-005** (PHẢI, MVP) text        - **AC-LIVE-006:** text
  tables  : | BR-007 | ... |   | NFR-PERF-001 | ... |   | C-3 | ... |   | S10 | ... |   | G3 | ... |
Kinds checked by default (required): FR, NFR, BR, AC, C.  BG/RK/A/G/S are informational.

What counts as a citation
  * a `| Source reference | ... |` row (3-column Scenario table or 2-column NFR block) -> "Cited"
  * a row of the `# 6 Traceability` table whose first cell is the ID -> "Cited (§6 only)" (passes with a
    warning, because §6 is derived from the Source reference rows; use --strict to make it fail)
Auto-deferred: FR whose release flag is P2/P3 (and not MVP).  Owner-confirmed exclusions: --exclude-ids.

Usage
  # Step 0 - list the IDs (optionally only a scope)
  py -3 -I tools/check_requirement_coverage.py --source-spec SPEC.md --list-ids
  py -3 -I tools/check_requirement_coverage.py --source-spec SPEC.md --list-ids --scope-ids "FR-LIVE-005..007,BR-007"

  # Step 3 per UC / Feature (CV5-Lite): grade only the IDs of this Function/Feature
  py -3 -I tools/check_requirement_coverage.py --source-spec SPEC.md --srs docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md \
      --scope-ids "FR-LIVE-005..007,AC-LIVE-006,BR-007,BR-008,NFR-PERF-001"

  # Step 4 (CV5 full): omit --scope-ids -> every FR/NFR/BR/AC/C of the whole source spec must be cited/deferred/excluded
  #   (normally run by the umbrella for the whole product; for one Function always pass --scope-ids)

--scope-ids syntax (comma separated): exact ID `FR-LIVE-005`; range on the last number `FR-LIVE-005..007`
  (or `FR-LIVE-005..FR-LIVE-007`); wildcard `NFR-PERF-*`; whole kind `BR`.
--multicase-file : lines `FR-LIVE-006:3` = ID split into 3 sub-cases at Step 1. Then each case must be cited as
  `FR-LIVE-006 (case N of 3): ...`; a bare citation is not enough.
--exclude-ids    : IDs the OWNER confirmed as out of this Function (reason goes in the work notes / QA Log).

Exit codes: 0 = pass, 1 = at least one in-scope ID NOT cited (table printed anyway), 2 = usage/file error.
"""
from __future__ import annotations

import argparse
import fnmatch
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    sys.stderr.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
except Exception:
    pass

ID_CORE = r"(?:FR|NFR|BR|AC|BG|RK|C|A)-[A-Z0-9]+(?:-[A-Z0-9]+)*"
RE_BULLET = re.compile(r"^\s*[-*]\s+\*\*(" + ID_CORE + r")[.:]?\*\*[.:]?\s*(.*)$")
RE_TABLE = re.compile(r"^\|\s*(" + ID_CORE + r"|G\d+|S\d\d)\s*\|(.*)$")
RE_HEAD = re.compile(r"^(#{1,6})\s+(.*)$")
RE_PAREN = re.compile(r"^\(([^)]*)\)\s*(.*)$")
RE_CITE = re.compile(r"(?<![A-Za-z0-9_-])(" + ID_CORE + r"|S\d\d)(?![A-Za-z0-9_-])")
RE_SCID = re.compile(r"\bLD_NFR_[A-Z]+_\d{3}\b|\bLD_[A-Za-z0-9]+_UC_\d{3}(?:_SC_(?:MAIN|ALTERNATE|EDGE|EXCEPTION)_\d{3})?\b")
RE_CASE = re.compile(r"\(\s*case\s*(\d+)\s*of\s*(\d+)\s*\)", re.IGNORECASE)
RE_BR = re.compile(r"<br\s*/?>", re.IGNORECASE)
DEFAULT_KINDS = ("FR", "NFR", "BR", "AC", "C")


def read(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def kind_of(i: str) -> str:
    if re.fullmatch(r"G\d+", i):
        return "G"
    if re.fullmatch(r"S\d\d", i):
        return "S"
    return i.split("-")[0]


def release_of(flags: str) -> str:
    return "/".join(t for t in ("MVP", "P2", "P3") if re.search(rf"\b{t}\b", flags))


def parse_source(text: str) -> dict[str, dict]:
    items: dict[str, dict] = {}
    for n, line in enumerate(text.splitlines(), 1):
        m1 = RE_BULLET.match(line)
        m2 = RE_TABLE.match(line) if not m1 else None
        mm = m1 or m2
        if not mm or mm.group(1) in items:
            continue
        mid, body = mm.group(1), mm.group(2).strip()
        release = ""
        if kind_of(mid) == "FR":
            mp = RE_PAREN.match(body)
            if mp:
                release, body = release_of(mp.group(1)), mp.group(2).strip()
        body = re.sub(r"\s*\|\s*", " · ", body).strip(" ·|").replace("|", "/")
        items[mid] = {"id": mid, "kind": kind_of(mid), "release": release, "line": n,
                      "label": (body[:87] + "...") if len(body) > 90 else (body or "(no text)")}
    return items


def referenced_only(text: str, defined: set[str]) -> list[str]:
    # group prefixes such as "FR-LIVE" (no trailing number) are not IDs -> ignore them
    return sorted({m.group(1) for m in RE_CITE.finditer(text)
                   if m.group(1) not in defined and kind_of(m.group(1)) in DEFAULT_KINDS and re.search(r"\d$", m.group(1))})


def expand_token(tok: str, universe: list[str]) -> set[str]:
    tok = tok.strip()
    if not tok:
        return set()
    m = re.fullmatch(rf"({ID_CORE}|S\d\d|G\d+)\.\.(?:({ID_CORE}|S\d\d|G\d+)|(\d+))", tok)
    if m:
        lo = m.group(1)
        hi = m.group(2) or re.sub(r"\d+$", m.group(3).zfill(len(re.search(r"\d+$", lo).group(0))), lo)  # type: ignore[union-attr]
        pl, ph = re.match(r"^(.*?)(\d+)$", lo), re.match(r"^(.*?)(\d+)$", hi)
        if not pl or not ph or pl.group(1) != ph.group(1):
            raise ValueError(f"range ends must share the same prefix: {tok!r}")
        a, b = int(pl.group(2)), int(ph.group(2))
        if a > b:
            raise ValueError(f"reversed range: {tok!r}")
        width = len(pl.group(2))
        return {f"{pl.group(1)}{str(k).zfill(width)}" for k in range(a, b + 1)}
    if "*" in tok:
        return {i for i in universe if fnmatch.fnmatchcase(i, tok)}
    if re.fullmatch(r"FR|NFR|BR|AC|BG|RK|C|A|G|S", tok):
        return {i for i in universe if kind_of(i) == tok}
    if re.fullmatch(rf"{ID_CORE}|S\d\d|G\d+", tok):
        return {tok}
    raise ValueError(f"malformed ID/range/wildcard: {tok!r}")


def parse_idlist(raw: str | None, universe: list[str], opt: str) -> set[str] | None:
    if raw is None:
        return None
    out: set[str] = set()
    for chunk in raw.split(","):
        try:
            out |= expand_token(chunk, universe)
        except ValueError as e:
            print(f"ERROR parsing {opt}: {e}", file=sys.stderr)
            sys.exit(2)
    return out


def parse_multicase(path: str) -> dict[str, int]:
    res: dict[str, int] = {}
    for ln, raw in enumerate(read(path).splitlines(), 1):
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        m = re.fullmatch(rf"({ID_CORE})\s*:\s*(\d+)", s)
        if not m or int(m.group(2)) < 2:
            raise ValueError(f"{path}:{ln}: expected 'FR-LIVE-006:3' (M >= 2), got {raw!r}")
        res[m.group(1)] = int(m.group(2))
    return res


def collect(srs_texts: list[tuple[str, str]], multicase: dict[str, int]):
    """Return (cites, cases, section6, anomalies).
    cites    : id -> [scenario/NFR id ...]   from 'Source reference' rows
    cases    : id -> {case_no: [scenario ...]}  (multicase ids only)
    section6 : id -> [file::§6]            from '# 6 Traceability' rows
    """
    cites: dict[str, list[str]] = {}
    cases: dict[str, dict[int, list[str]]] = {}
    section6: dict[str, list[str]] = {}
    anomalies: list[str] = []
    for fname, text in srs_texts:
        cur = f"{fname}::(doc)"
        in_trace = False
        in_fence = False
        for line in text.splitlines():
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            h = RE_HEAD.match(line)
            if h and h.group(1) == "#":
                in_trace = bool(re.match(r"6\b|Traceability", h.group(2).strip(), re.I))
            if in_trace:
                if line.lstrip().startswith("|") and not re.match(r"^\s*\|[\s:|-]+\|\s*$", line):
                    cells = [c.strip() for c in line.strip().strip("|").split("|")]
                    if len(cells) >= 2 and not cells[0].lower().startswith("source id"):
                        for sid in RE_CITE.findall(cells[0]):
                            section6.setdefault(sid, []).append(", ".join(RE_SCID.findall(cells[1])) or "§6")
                continue
            m = re.match(r"^\|\s*(?:\*\*)?ID(?:\*\*)?\s*\|(?:\s*\|)?\s*(\S+?)\s*\|", line)
            if m and RE_SCID.search(m.group(1)):
                cur = m.group(1)
                continue
            m = re.match(r"^\|\s*(?:\*\*)?Source reference(?:\*\*)?\s*\|(.*)$", line, re.I)
            if not m:
                continue
            body = m.group(1)
            hits = list(RE_CITE.finditer(body))
            for idx, mt in enumerate(hits):
                sid = mt.group(1)
                if cur not in cites.setdefault(sid, []):
                    cites[sid].append(cur)
                if sid in multicase:
                    end = hits[idx + 1].start() if idx + 1 < len(hits) else len(body)
                    br = RE_BR.search(body, mt.end(), end)
                    if br:
                        end = br.start()
                    cm = RE_CASE.search(body, mt.end(), end)
                    if cm:
                        n, tot = int(cm.group(1)), int(cm.group(2))
                        if tot != multicase[sid]:
                            anomalies.append(f"{sid} in {cur}: marker says 'of {tot}' but manifest declares {multicase[sid]}")
                        if not 1 <= n <= multicase[sid]:
                            anomalies.append(f"{sid} in {cur}: case number {n} outside 1..{multicase[sid]} - not counted")
                            continue
                        lst = cases.setdefault(sid, {}).setdefault(n, [])
                        if cur not in lst:
                            lst.append(cur)
    return cites, cases, section6, anomalies


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source-spec", required=True, help="the app's source spec (.md), read-only")
    ap.add_argument("--srs", nargs="+", help="SRS file(s) LD_SWE1_<Function>_SRS.md (not needed with --list-ids)")
    ap.add_argument("--list-ids", action="store_true", help="Step 0: list the IDs (of --scope-ids if given) and exit")
    ap.add_argument("--scope-ids", help="grade only these IDs (exact / range FR-LIVE-005..007 / wildcard NFR-PERF-* / kind BR)")
    ap.add_argument("--kinds", default=",".join(DEFAULT_KINDS), help="kinds that must be cited (default FR,NFR,BR,AC,C)")
    ap.add_argument("--exclude-ids", help="IDs excluded WITH OWNER CONFIRMATION (listed, not failing)")
    ap.add_argument("--multicase-file", help="manifest 'FR-LIVE-006:3' per line")
    ap.add_argument("--strict", action="store_true", help="IDs cited only in the §6 table count as NOT CITED")
    a = ap.parse_args()

    try:
        spec_text = read(a.source_spec)
    except OSError as e:
        print(f"ERROR reading --source-spec: {e}", file=sys.stderr)
        return 2
    src = parse_source(spec_text)
    if not src:
        print(f"ERROR: no source IDs found in {a.source_spec} (expected '- **FR-LIVE-005** ...' bullets or '| BR-007 |' table rows)", file=sys.stderr)
        return 2
    universe = list(src)
    kinds = {k.strip() for k in a.kinds.split(",") if k.strip()}
    scope = parse_idlist(a.scope_ids, universe, "--scope-ids")
    excluded = parse_idlist(a.exclude_ids, universe, "--exclude-ids") or set()

    dangling = referenced_only(spec_text, set(src))
    if dangling:
        print(f"NOTE: {len(dangling)} ID(s) are mentioned in the source spec but never defined as a bullet/table row: {', '.join(dangling[:12])}", file=sys.stderr)
    if scope is not None:
        unknown = sorted(scope - set(src))
        if unknown:
            print(f"WARNING: --scope-ids has {len(unknown)} ID(s) not defined in the source spec: {', '.join(unknown[:15])}", file=sys.stderr)
        if not scope & set(src):
            print("ERROR: --scope-ids matches no ID of the source spec - nothing would be graded", file=sys.stderr)
            return 2
    unknown_ex = sorted(excluded - set(src))
    if unknown_ex:
        print(f"WARNING: --exclude-ids has ID(s) not in the source spec (typo?): {', '.join(unknown_ex)}", file=sys.stderr)

    if a.list_ids:
        ids = [i for i in universe if scope is None or i in scope]
        print(f"# Source IDs in {Path(a.source_spec).name}" + (f" (scope: {a.scope_ids})" if scope is not None else ""))
        print("\n| # | ID | Kind | Release | Text (from source spec) |\n|---|---|---|---|---|")
        for k, i in enumerate(ids, 1):
            it = src[i]
            print(f"| {k} | {i} | {it['kind']} | {it['release'] or '-'} | {it['label']} |")
        by: dict[str, int] = {}
        for i in ids:
            by[src[i]["kind"]] = by.get(src[i]["kind"], 0) + 1
        print(f"\nTotal: {len(ids)} ID(s) - " + ", ".join(f"{k}={v}" for k, v in sorted(by.items())))
        print("Step 0: map every ID above to a Feature/UC candidate (or to 'out of this Function' with the owner's OK).")
        return 0

    if not a.srs:
        print("ERROR: --srs is required unless --list-ids is used", file=sys.stderr)
        return 2
    texts = []
    for p in a.srs:
        try:
            texts.append((Path(p).name, read(p)))
        except OSError as e:
            print(f"ERROR reading --srs: {e}", file=sys.stderr)
            return 2
    multicase: dict[str, int] = {}
    if a.multicase_file:
        try:
            multicase = parse_multicase(a.multicase_file)
        except (OSError, ValueError) as e:
            print(f"ERROR reading --multicase-file: {e}", file=sys.stderr)
            return 2
        bad = sorted(set(multicase) - set(src))
        if bad:
            print(f"WARNING: --multicase-file lists ID(s) not in the source spec: {', '.join(bad)}", file=sys.stderr)

    cites, cases, section6, anomalies = collect(texts, multicase)
    for x in anomalies:
        print(f"WARNING: malformed '(case N of M)': {x}", file=sys.stderr)

    rows, fail, warn = [], 0, 0
    counts = {"cited": 0, "s6": 0, "deferred": 0, "excluded": 0, "out": 0, "info": 0}
    for i in universe:
        it = src[i]
        c = cites.get(i, [])
        if scope is not None and i not in scope:
            st, mk = "Out of scope", "·"
            counts["out"] += 1
        elif i in excluded:
            st, mk = "Excluded (owner-confirmed)", "⏭"
            counts["excluded"] += 1
        elif it["kind"] not in kinds and i not in (scope or set()):
            st, mk = "Informational", "·"
            counts["info"] += 1
        elif it["kind"] == "FR" and "MVP" not in it["release"] and re.search(r"P[23]", it["release"]):
            st, mk = f"Deferred ({it['release']})", "⏭"
            counts["deferred"] += 1
        elif i in multicase:
            tot, found = multicase[i], cases.get(i, {})
            miss = [n for n in range(1, tot + 1) if n not in found]
            if not found:
                st, mk, fail = "NOT CITED", "❌", fail + 1
            elif miss:
                st, mk, fail = f"PARTIAL ({len(found)}/{tot} cases, missing {', '.join(map(str, miss))})", "❌", fail + 1
            else:
                st, mk = f"Cited ({tot}/{tot} cases)", "✅"
                counts["cited"] += 1
            c = [f"case {n}: {', '.join(v)}" for n, v in sorted(found.items())]
        elif c:
            st, mk = "Cited", "✅"
            counts["cited"] += 1
        elif i in section6 and not a.strict:
            st, mk = "Cited (§6 only)", "⚠️"
            counts["s6"] += 1
            warn += 1
            c = ["§6: " + "; ".join(sorted(set(section6[i])))[:80]]
        else:
            st, mk, fail = "NOT CITED", "❌", fail + 1
        rows.append((i, it["label"], mk, st, ", ".join(c) if c else "-"))

    graded = f" - scope: {a.scope_ids}" if scope is not None else " - scope: whole source spec"
    print(f"# Coverage report (CV5) - {Path(a.source_spec).name} vs {', '.join(n for n, _ in texts)}{graded}\n")
    print("| # | ID | Text | Status | Cited in |\n|---|---|---|---|---|")
    k = 0
    for i, label, mk, st, where in rows:
        if scope is not None and st == "Out of scope":
            continue  # keep the table focused; the count is in the summary
        k += 1
        print(f"| {k} | {i} | {label} | {mk} {st} | {where} |")
    print(f"\nSummary: ✅ Cited: {counts['cited']}  ⚠️ §6 only: {counts['s6']}  ❌ NOT CITED: {fail}  "
          f"⏭ Deferred: {counts['deferred']}  ⏭ Excluded: {counts['excluded']}  · Out of scope: {counts['out']}  · Informational: {counts['info']}")
    unknown_cited = sorted(s for s in set(cites) | set(section6) if s not in src and kind_of(s) in DEFAULT_KINDS)
    if unknown_cited:
        print(f"WARNING: SRS cites ID(s) that do not exist in the source spec (typo?): {', '.join(unknown_cited)}", file=sys.stderr)
    name = "CV5-Lite" if scope is not None else "CV5"
    if fail:
        print(f"\nFAIL ({name}) - {fail} ID(s) not fully accounted for. Resolve each: add a Scenario / add the ID to the "
              f"Source reference of an existing Scenario (multicase: 'ID (case N of M): ...') / defer or exclude WITH the owner's confirmation.", file=sys.stderr)
        return 1
    print(f"\nPASS ({name}) - every in-scope ID is cited, deferred or excluded." + (f" {warn} ID(s) only in §6: add them to a Source reference row." if warn else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
