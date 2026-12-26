#!/usr/bin/env python3
"""build_sad_skeleton.py - create the SAD skeleton of one Function from its SWE.1 SRS (stdlib only, no network).

Why: with ~500 scenarios in the project, the numbering, headings and placeholders of SAD section 3.1 must be
mechanical, not hand-typed. This tool does exactly what `.claude/commands/scenario-components-mapping.md`
"Pre-populate khung 3.1" describes, plus fills the SAD header from the template.

  py -3 -I -X utf8 tools/build_sad_skeleton.py --srs ../../docs/SWE.1/LD_SWE1_TimelinePlanner_SRS.md \
        --function TimelinePlanner --out ../../docs/SWE.2/LD_SWE2_SAD_TimelinePlanner.md [--date 15-Dec-2026] [--force]

Output = the template (template/LD_SWE2_SAD_[Function_Name]_Template.md) with
  * the title line and "Effective date" filled,
  * section 3.1 rebuilt: 3.1.1 Initialization + one block per use case, four scenario-type headings each,
    one `<!-- MATRIX: <scenario id> -->` and one `<!-- SEQUENCE: <UC>_SQ_nnn -->` placeholder per scenario,
  * everything else left as the template text for the agent to fill.
It refuses to overwrite an existing SAD unless --force. Exit 1 on any parse problem (no scenario found, a
scenario without id, duplicate id).
"""
import argparse
import os
import re
import sys

TYPES = {"main": 1, "alternate": 2, "edge": 3, "exception": 4}
TYPE_NAME = {1: "Main", 2: "Alternate", 3: "Edge", 4: "Exception"}


def parse_srs(path):
    with open(path, encoding="utf-8", newline="") as f:
        lines = f.read().replace("\r\n", "\n").split("\n")
    ucs = []
    cur_uc = None
    cur_type = None
    i = 0
    n = len(lines)
    while i < n:
        ln = lines[i]
        m = re.match(r"^###\s+\d+(?:\.\d+)+\s+(.+?)\s*$", ln)
        if m:
            # use case heading: followed by "ID: LD_..._UC_nnn<br>" within 3 lines
            uc_id = None
            desc = ""
            for j in range(i + 1, min(i + 5, n)):
                mm = re.match(r"^ID:\s*(LD_[A-Za-z0-9]+_UC_\d{3})(?:<br>)?\s*$", lines[j])
                if mm:
                    uc_id = mm.group(1)
                    for k in range(j + 1, min(j + 4, n)):
                        md = re.match(r"^Description:\s*(.+?)\s*$", lines[k])
                        if md:
                            desc = md.group(1)
                            break
                    break
            if uc_id:
                cur_uc = {"id": uc_id, "title": m.group(1), "desc": desc, "types": {1: [], 2: [], 3: [], 4: []}}
                ucs.append(cur_uc)
                cur_type = None
                i += 1
                continue
        if cur_uc is not None:
            mt = re.match(r"^####\s+\d+(?:\.\d+)+\s+(Main|Alternate|Edge|Exception)\s+Scenario\s*$", ln, re.I)
            if mt:
                cur_type = TYPES[mt.group(1).lower()]
                i += 1
                continue
            ms = re.match(r"^#####\s+\d+(?:\.\d+)+\s+(.+?)\s*$", ln)
            if ms and cur_type:
                title = ms.group(1)
                sc_id = None
                for j in range(i + 1, min(i + 10, n)):
                    mi = re.match(r"^\|\s*ID\s*\|\s*\|\s*(LD_[A-Za-z0-9]+_UC_\d{3}_SC_[A-Z]+_\d{3})\s*\|\s*$", lines[j])
                    if mi:
                        sc_id = mi.group(1)
                        break
                    if lines[j].startswith("#####") or lines[j].startswith("####"):
                        break
                if not sc_id:
                    sys.exit("ERROR: scenario heading without ID row: %r (after line %d)" % (title, i + 1))
                cur_uc["types"][cur_type].append({"id": sc_id, "title": title})
                i += 1
                continue
            if re.match(r"^#{1,2}\s", ln) and not ln.startswith("###"):
                cur_uc = None
                cur_type = None
        i += 1
    return ucs


def build_31(function, ucs):
    out = []
    out.append("### 3.1.1 Initialization")
    out.append("")
    out.append("*[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, "
               "listeners, receivers) required for operation.]*")
    out.append("")
    out.append("#### 3.1.1.1 Scenario-Components mapping")
    out.append("")
    out.append("<!-- MATRIX: INIT -->")
    out.append("*To be completed.*")
    out.append("")
    out.append("#### 3.1.1.2 Sequence (T-SEQ)")
    out.append("")
    out.append("<!-- SEQUENCE: LD_%s_INIT_SQ_001 -->" % function)
    out.append("*To be completed.*")
    out.append("")
    total = 0
    for idx, uc in enumerate(ucs, start=2):
        out.append("---")
        out.append("")
        out.append("### 3.1.%d %s" % (idx, uc["title"]))
        out.append("")
        out.append("*[This subsection defines the architectural realization of a specific usecase.]*")
        out.append("")
        out.append("**Usecase ID:** %s<br>" % uc["id"])
        out.append("**Description:** %s" % uc["desc"])
        out.append("")
        sq = 0
        for t in (1, 2, 3, 4):
            out.append("#### 3.1.%d.%d %s Scenario" % (idx, t, TYPE_NAME[t]))
            out.append("")
            scs = uc["types"][t]
            if not scs:
                out.append("*None defined.*")
                out.append("")
                continue
            for s, sc in enumerate(scs, start=1):
                sq += 1
                total += 1
                out.append("##### 3.1.%d.%d.%d %s" % (idx, t, s, sc["title"]))
                out.append("")
                out.append("###### 3.1.%d.%d.%d.1 Scenario-Components mapping" % (idx, t, s))
                out.append("")
                out.append("<!-- MATRIX: %s -->" % sc["id"])
                out.append("*To be completed.*")
                out.append("")
                out.append("###### 3.1.%d.%d.%d.2 Sequence (T-SEQ)" % (idx, t, s))
                out.append("")
                out.append("<!-- SEQUENCE: %s_SQ_%03d -->" % (uc["id"], sq))
                out.append("*To be completed.*")
                out.append("")
    return "\n".join(out), total


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--srs", required=True)
    ap.add_argument("--function", required=True, help="PascalCase function name, e.g. TimelinePlanner")
    ap.add_argument("--out", required=True)
    ap.add_argument("--template", default=None)
    ap.add_argument("--date", default="15-Dec-2026")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    tpl = a.template or os.path.join(here, "..", "template", "LD_SWE2_SAD_[Function_Name]_Template.md")
    if os.path.exists(a.out) and not a.force:
        sys.exit("ERROR: %s exists (use --force to overwrite)" % a.out)
    ucs = parse_srs(a.srs)
    if not ucs:
        sys.exit("ERROR: no use case found in %s" % a.srs)
    seen = set()
    for uc in ucs:
        for t in uc["types"].values():
            for sc in t:
                if sc["id"] in seen:
                    sys.exit("ERROR: duplicate scenario id %s" % sc["id"])
                seen.add(sc["id"])
    if not seen:
        sys.exit("ERROR: no scenario found")
    with open(tpl, encoding="utf-8", newline="") as f:
        text = f.read().replace("\r\n", "\n")
    # header
    text = text.replace("<Function name — PascalCase, đúng như trong docs/SWE.2/_work/function_ids.md, vd LiveGuardian>", a.function)
    if a.function not in text.split("\n")[2]:
        # fall back: replace the whole 3rd line
        parts = text.split("\n")
        parts[2] = a.function
        text = "\n".join(parts)
    text = text.replace("| Version | x.y |", "| Version | 0.1 |").replace("| Effective date | DD-Mon-YYYY |", "| Effective date | %s |" % a.date)
    block, total = build_31(a.function, ucs)
    start = text.index("### 3.1.1 Initialization")
    end = text.index("## 3.2 Software Modes")
    text = text[:start] + block + "\n\n" + text[end:]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print("OK %s: %d use cases, %d scenarios, %d placeholders (+INIT)" % (a.out, len(ucs), total, total * 2))
    for uc in ucs:
        print("  %s  %s  (M%d A%d E%d X%d)" % (uc["id"], uc["title"][:60], len(uc["types"][1]), len(uc["types"][2]), len(uc["types"][3]), len(uc["types"][4])))


if __name__ == "__main__":
    main()
