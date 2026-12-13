#!/usr/bin/env python3
"""build_traceability.py — SWE.1 source inventory + coverage check (stdlib only).

Sub-commands
------------
inventory : parse the SOURCE SRS (ISO 29148 style, FR-/NFR-/BR-/AC-/C-/A-/RK-/BG- IDs)
            -> docs/SWE.1/_work/source_inventory.md  (+ .json next to it)
check     : read the inventory JSON + every LD_SWE1_*_SRS.md in a folder and report which
            source IDs are cited by "Source reference" rows (coverage), which are deferred,
            and which cited IDs do not exist (typos).

Examples
--------
python -I tools/build_traceability.py inventory --source "../../Đặc tả ... .md" --out ../../docs/SWE.1/_work/source_inventory.md
python -I tools/build_traceability.py check --inventory ../../docs/SWE.1/_work/source_inventory.json \
       --srs-dir ../../docs/SWE.1 --out ../../docs/SWE.1/_work/coverage_report.md

Coverage policy
---------------
Required kinds : FR, NFR, BR, AC, C        (must be cited by >=1 scenario/NFR/section-2 statement, or deferred)
Informational  : BG, RK, A, S (screens), G
Deferred       : release P2/P3 (auto) or listed in --deferred file ("ID | reason" per line)
Prohibitions   : "Won't" FRs (e.g. FR-PAY-003) are NOT auto-deferred: cite them in §2.2 Out-of-Scope / §6 traceability
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ID_CORE = r"(?:FR|NFR|BR|AC|BG|RK|C|A)-[A-Z0-9]+(?:-[A-Z0-9]+)*"
RE_BULLET = re.compile(r"^\s*[-*]\s+\*\*(" + ID_CORE + r")[.:]?\*\*[.:]?\s*(.*)$")
RE_TABLE = re.compile(r"^\|\s*(" + ID_CORE + r"|G\d+|S\d\d)\s*\|(.*)$")
RE_HEAD = re.compile(r"^(#{1,6})\s+(.*)$")
RE_PAREN = re.compile(r"^\(([^)]*)\)\s*(.*)$")
RE_CITE = re.compile(r"(?<![A-Za-z0-9_-])(" + ID_CORE + r"|S\d\d)(?![A-Za-z0-9_-])")
RE_SC = re.compile(r"\bLD_NFR_[A-Z]+_\d{3}\b|\bLD_[A-Za-z0-9]+_UC_\d{3}(?:_SC_(?:MAIN|ALTERNATE|EDGE|EXCEPTION)_\d{3})?\b")

REQUIRED = {"FR", "NFR", "BR", "AC", "C"}


def kind_of(i: str) -> str:
    if re.fullmatch(r"G\d+", i):
        return "G"
    if re.fullmatch(r"S\d\d", i):
        return "S"
    return i.split("-")[0]


def release_of(flags: str) -> tuple[str, str]:
    """Return (moscow, release) from the parenthesised flags after an FR id."""
    moscow = ""
    for key in ("PHẢI", "NÊN", "CÓ THỂ"):
        if key in flags:
            moscow = key
            break
    if not moscow and re.search(r"Won'?t", flags, re.I):
        moscow = "Won't"
    tokens = [t for t in ("MVP", "P2", "P3") if re.search(rf"\b{t}\b", flags)]
    if not tokens and moscow == "Won't":
        tokens = ["OUT"]
    return moscow, "/".join(tokens)


def cmd_inventory(a: argparse.Namespace) -> int:
    src = Path(a.source)
    lines = src.read_text(encoding="utf-8").splitlines()
    items: dict[str, dict] = {}
    heading = ""
    for n, line in enumerate(lines, 1):
        m = RE_HEAD.match(line)
        if m:
            heading = m.group(2).strip()
            continue
        mid = text = None
        m1 = RE_BULLET.match(line)
        m2 = RE_TABLE.match(line) if not m1 else None
        if m1:
            mid, text = m1.group(1), m1.group(2)
        elif m2:
            mid, text = m2.group(1), m2.group(2)
        if not mid or mid in items:
            continue
        k = kind_of(mid)
        moscow = release = ""
        body = text.strip()
        if k == "FR":
            mp = RE_PAREN.match(body)
            if mp:
                moscow, release = release_of(mp.group(1))
                body = mp.group(2).strip()
        body = re.sub(r"\s*\|\s*", " · ", body).strip(" ·|")
        items[mid] = {
            "id": mid,
            "kind": k,
            "moscow": moscow,
            "release": release,
            "section": heading,
            "line": n,
            "text": body[:220],
        }
    out_md = Path(a.out)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json = out_md.with_suffix(".json")
    out_json.write_text(json.dumps(list(items.values()), ensure_ascii=False, indent=1), encoding="utf-8")
    by_kind: dict[str, int] = {}
    for it in items.values():
        by_kind[it["kind"]] = by_kind.get(it["kind"], 0) + 1
    md = ["# Source Inventory", "", f"Source: `{src.name}`  ", f"Total IDs: **{len(items)}** — " +
          ", ".join(f"{k}: {v}" for k, v in sorted(by_kind.items())), "",
          "| ID | Kind | MoSCoW | Release | Source section | Line | Text (first 220 chars) |",
          "|---|---|---|---|---|---|---|"]
    for it in items.values():
        t = it["text"].replace("|", "¦")
        md.append(f"| {it['id']} | {it['kind']} | {it['moscow']} | {it['release']} | {it['section'][:60]} | {it['line']} | {t} |")
    out_md.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"inventory: {len(items)} IDs -> {out_md} (+ {out_json.name})")
    print("  " + ", ".join(f"{k}={v}" for k, v in sorted(by_kind.items())))
    return 0


def load_deferred(path: str | None) -> dict[str, str]:
    d: dict[str, str] = {}
    if not path or not Path(path).exists():
        return d
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*[-*|]?\s*(" + ID_CORE + r"|S\d\d)\s*[|:–-]\s*(.*)$", line)
        if m:
            d[m.group(1)] = m.group(2).strip(" |")
    return d


def collect_citations(srs_files: list[Path]) -> dict[str, list[str]]:
    """source ID -> list of 'file::scenarioOrNFR' that cite it in a Source-reference row."""
    cites: dict[str, list[str]] = {}
    for f in srs_files:
        cur = f"{f.name}::(doc)"
        in_trace = False
        for line in f.read_text(encoding="utf-8").splitlines():
            h = RE_HEAD.match(line)
            if h and h.group(1) == "#":
                in_trace = bool(re.match(r"6\b|Traceability", h.group(2).strip(), re.I))
            nid = RE_SC.findall(line)
            if re.match(r"^\|\s*(ID)\s*\|", line) and nid:
                cur = f"{f.name}::{nid[0]}"
            if in_trace:
                # §6 Traceability row: `| Source ID | Covered by |` — attribute to the cell content itself
                if line.lstrip().startswith("|") and not re.match(r"^\s*\|[\s:|-]+\|\s*$", line):
                    cl = [c.strip() for c in line.strip().strip("|").split("|")]
                    if len(cl) >= 2 and not cl[0].lower().startswith("source id"):
                        label = ", ".join(nid) if nid else cl[1][:60]
                        for sid in RE_CITE.findall(cl[0]):
                            cites.setdefault(sid, []).append(f"{f.name}::§6 {label}")
                continue
            ls = line.lower().lstrip("| ").strip()
            if ls.startswith("source reference") or ls.startswith("source ref"):
                for sid in RE_CITE.findall(line):
                    cites.setdefault(sid, []).append(cur)
    return cites


def cmd_check(a: argparse.Namespace) -> int:
    inv = {i["id"]: i for i in json.loads(Path(a.inventory).read_text(encoding="utf-8"))}
    files = sorted(Path(a.srs_dir).glob("LD_SWE1_*_SRS.md"))
    if not files:
        print(f"no LD_SWE1_*_SRS.md in {a.srs_dir}")
        return 2
    cites = collect_citations(files)
    deferred = load_deferred(a.deferred)
    rows, uncovered, deferred_n, covered_n = [], [], 0, 0
    for i, it in inv.items():
        k = it["kind"]
        c = cites.get(i, [])
        if c:
            status = "COVERED"; covered_n += 1
        elif i in deferred:
            status = "DEFERRED(list)"; deferred_n += 1
        elif it["release"] in ("P2", "P3") and k == "FR":  # "Won't"/OUT prohibitions must still be cited (see guideline §9)
            status = f"DEFERRED({it['release']})"; deferred_n += 1
        elif k in REQUIRED:
            status = "UNCOVERED"; uncovered.append(i)
        else:
            status = "info"
        rows.append((i, k, it["release"], status, ", ".join(sorted(set(c)))[:200]))
    unknown = sorted(s for s in cites if s not in inv)
    md = ["# SWE.1 Coverage Report", "",
          f"SRS files: {', '.join(f.name for f in files)}", "",
          f"- COVERED: **{covered_n}**  - DEFERRED: **{deferred_n}**  - UNCOVERED (required): **{len(uncovered)}**  - cited-but-unknown IDs: **{len(unknown)}**", ""]
    if uncovered:
        md += ["## UNCOVERED (must fix or defer with reason)", ""] + [f"- {u} — {inv[u]['text'][:100]}" for u in uncovered] + [""]
    if unknown:
        md += ["## Cited but not in inventory (typo?)", ""] + [f"- {u}  ← {', '.join(cites[u][:3])}" for u in unknown] + [""]
    md += ["## Full matrix", "", "| ID | Kind | Release | Status | Cited by |", "|---|---|---|---|---|"]
    md += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} |" for r in rows]
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"coverage: covered={covered_n} deferred={deferred_n} uncovered={len(uncovered)} unknown={len(unknown)} -> {a.out}")
    for u in uncovered[:15]:
        print("  UNCOVERED", u)
    return 1 if uncovered or unknown else 0


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("inventory")
    p1.add_argument("--source", required=True)
    p1.add_argument("--out", required=True)
    p1.set_defaults(fn=cmd_inventory)
    p2 = sub.add_parser("check")
    p2.add_argument("--inventory", required=True)
    p2.add_argument("--srs-dir", required=True)
    p2.add_argument("--deferred")
    p2.add_argument("--out", required=True)
    p2.set_defaults(fn=cmd_check)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
