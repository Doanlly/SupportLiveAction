#!/usr/bin/env python3
"""PHASE_C (finalize-design) output validator - LiveApp SWE.3.

Usage (from workspace root; Windows: py -3 ... or python ...):
    py -3 .claude/skills/finalize-design/scripts/validate_phase_c.py <Component>
        [--root <workspace>] [--diagram-mode text|puml]

Checks the finished SDD docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md: title header and section 1, section 2.1 (T-CLS),
section 5 Data Dictionary (two-way match with section 3), section 6.1 tree and section 6.2 mapping (contract for PHASE_D),
text-only policy and leftover template guidance. Superset of the PHASE_C -> PHASE_DD_REVIEW gate. Exit 1 on any FAIL.

--diagram-mode text (DEFAULT): section 2.1 is a T-CLS text block.
--diagram-mode puml (DORMANT): section 2.1 is <Component>_unit_decomposition.puml + PNG (only when diagram_mode: puml).
Stdlib only.
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # python -I drops the script dir from sys.path
import sdd_text as T  # noqa: E402

R = T.Reporter()
LAYERS = {"ui", "presentation", "domain", "data", "core", "—", "-"}
REL_LABELS = {"uses", "calls", "depends on", "reads/writes", "reads", "writes", "subscribes", "inherit", "implement", "compose", "aggregate"}
REL_KINDS = {"inherit", "implement", "compose", "aggregate", "depend"}
ALLOWED_LAYER_EDGE = {("ui", "presentation"), ("ui", "core"), ("presentation", "domain"), ("presentation", "core"),
                      ("domain", "core"), ("data", "domain"), ("data", "core"), ("ui", "ui"), ("presentation", "presentation"),
                      ("domain", "domain"), ("data", "data"), ("core", "core"), ("presentation", "ui")}
PLACEHOLDER_RE = re.compile(r"\[(?:module|pkg|feature|Feature|Component|Name of [^\]]*|ID of [^\]]*|Term / Acronym|ClassName|Unit Name|Use Case Name)\]")


def sec(sdd, pat, end=None):
    return T.section_slice(sdd, pat, end)


def check_header(sdd, comp, fm):
    head = sdd.split("<Content>")[0] if "<Content>" in sdd else T.strip_front_matter(sdd)[:1800]
    if "<Content>" in sdd:
        R.fail("`<Content>` placeholder still present (title header not finalized)")
    body = T.strip_front_matter(sdd)
    first = next((ln.strip() for ln in body.splitlines() if ln.strip()), "")
    if "<Component_Name>" in body or "<Component>" in first:
        R.fail("title header still contains <Component_Name>")
    if not re.search(r"Software Detailed Design\s*[—-]\s*\S", body[:800]):
        R.fail("title header must contain `Software Detailed Design — <Component>`")
    if "**Project Code: LD**" not in body[:1000]:
        R.fail("title header must contain `**Project Code: LD**`")
    if not re.search(r"\|\s*Version\s*\|\s*\d+\.\d+(\.\d+)?\s*\|", body[:1500]):
        R.fail("title header Version row missing or still `x.y`")
    if not re.search(r"\|\s*Effective date\s*\|\s*\d{4}-\d{2}-\d{2}\s*\|", body[:1500]):
        R.fail("title header Effective date missing or not yyyy-mm-dd")
    if not re.search(r"(?m)^# Record of Change\s*$", body):
        R.fail("heading `# Record of Change` missing")
    elif not re.search(r"\|\s*\d+\s*\|\s*\d{4}-\d{2}-\d{2}\s*\|", body):
        R.fail("Record of Change has no filled row (`| 1 | yyyy-mm-dd | ...`)")
    if len(re.findall(r"(?m)^# Record of Change\s*$", body)) > 1:
        R.fail("more than one `# Record of Change` (only one, at the top)")


def check_section1(sdd):
    s1 = sec(sdd, r"^# 1 ", r"^# 2 ")
    if not s1:
        R.fail("section `# 1 Introduction` missing")
        return
    for n, title in (("1.1", "Purpose"), ("1.2", "Scope"), ("1.3", "Definitions"), ("1.4", "References"), ("1.5", "Overview")):
        body = sec(s1, rf"^## {re.escape(n)} .*$", r"^## 1\.\d ")
        if not re.search(rf"(?m)^## {re.escape(n)} ", s1):
            R.fail(f"section {n} {title} missing")
            continue
        content = [ln for ln in body.splitlines() if ln.strip() and not ln.strip().startswith("|")]
        if not content and not any(ln.strip().startswith("|") for ln in body.splitlines()):
            R.fail(f"section {n} {title} is empty")
    t13 = [r for _, _, rows in T.iter_tables(sec(s1, r"^## 1\.3 .*$", r"^## 1\.4 ")) for r in rows]
    if not [r for r in t13 if len(r) >= 3 and T.clean(r[1]) and "Term / Acronym" not in r[1]]:
        R.fail("section 1.3 has no real term rows")
    t14 = [r for _, _, rows in T.iter_tables(sec(s1, r"^## 1\.4 .*$", r"^## 1\.5 ")) for r in rows]
    real14 = [r for r in t14 if len(r) >= 4 and "Name of document" not in r[1]]
    if not real14:
        R.fail("section 1.4 References has no real rows")
    for r in real14:
        ver = T.clean(r[2])
        if not re.fullmatch(r"v\d+(\.\d+)*|Rev\d+|-", ver):
            R.fail(f"section 1.4: Version `{ver}` of `{T.clean(r[1])}` must be vX.Y, Rev<number> or `-`")
        if re.search(r"\.(puml|png)\b|QA_Log", r[1]):
            R.fail(f"section 1.4: `{T.clean(r[1])}` is a diagram/QA file - not allowed in References")


def check_tcls(sdd, units, nonunits, specs, blocks):
    s21 = sec(sdd, r"^## 2\.1 .*$", r"^## 2\.2 ")
    cls = T.parse_tcls(s21)
    if not cls:
        R.fail("section 2.1: T-CLS block `#### Class Overview: CO_<Component> — ...` not found")
        return None
    if not cls["classes"]:
        R.fail("section 2.1: T-CLS has no Classes table (header must contain Class ... Stereotype ...)")
    if not cls["members"]:
        R.fail("section 2.1: T-CLS has no Members table")
    if not cls["rels"]:
        R.fail("section 2.1: T-CLS has no Relationships table (header starting `Quan hệ`)")
    if "*Description:*" not in s21 and "Description:" not in s21:
        R.warn("section 2.1: no `*Description:*` paragraph")
    by_name = {}
    for c in cls["classes"]:
        if c["name"] in by_name:
            R.fail(f"2.1 Classes: `{c['name']}` listed twice")
        by_name[c["name"]] = c
        if c["layer"] not in LAYERS:
            R.fail(f"2.1 Classes: `{c['name']}` layer `{c['layer']}` not in ui/presentation/domain/data/core/—")
        if c["stereotype"] == "External":
            if c["layer"] not in ("—", "-"):
                R.fail(f"2.1 Classes: external `{c['name']}` must have Layer `—`")
        elif c["layer"] in ("—", "-"):
            R.fail(f"2.1 Classes: `{c['name']}` has Layer `—` but is not External")
        elif not c["package"].startswith("app.livedirector."):
            R.warn(f"2.1 Classes: `{c['name']}` package `{c['package']}` should start with app.livedirector.<pkg>")
        elif c["layer"] not in ("core",) and f".{c['layer']}" not in c["package"] + ".":
            R.warn(f"2.1 Classes: `{c['name']}` package `{c['package']}` does not contain layer `{c['layer']}`")
    for u in units:
        c = by_name.get(u["name"])
        if not c:
            R.fail(f"2.1 Classes: unit `{u['name']}` (2.2) missing")
        elif c["stereotype"] != u["id"]:
            R.fail(f"2.1 Classes: unit `{u['name']}` stereotype must be its Unit ID `{u['id']}` (found `{c['stereotype']}`)")
    for n in nonunits:
        if n["name"] not in by_name:
            R.fail(f"2.1 Classes: non-unit `{n['name']}` (2.3) missing")
    # members
    mem = {}
    for m in cls["members"]:
        if m["cls"] not in by_name:
            R.fail(f"2.1 Members: class `{m['cls']}` is not in the Classes table")
        mem.setdefault(m["cls"], []).append(m)
        if m["kind"] not in ("field", "method"):
            R.fail(f"2.1 Members: `{m['cls']}.{m['member']}` kind `{m['kind']}` must be field/method")
    spec_by_id = {s["unit_id"]: s for s in specs}
    all_mids = {meth["id"] for s in specs for meth in s["methods"]}
    for m in cls["members"]:
        if T.METHOD_ID_RE.match(m["ref"]) and m["ref"] not in all_mids:
            R.fail(f"2.1 Members: `{m['cls']}.{m['member']}` Method ID `{m['ref']}` is not defined in any 3.x.6")
    for u in units:
        sp = spec_by_id.get(u["id"])
        have = {m["member"] for m in mem.get(u["name"], []) if m["kind"] == "method"}
        for meth in (sp["methods"] if sp else []):
            if meth["name"] and meth["name"] not in have:
                R.fail(f"2.1 Members: `{u['name']}` lacks method `{meth['name']}` ({meth['id']}) from 3.x.6")
    for name, c in by_name.items():
        if c["stereotype"] != "External" and c["stereotype"] not in ("Module", "Marker") and not mem.get(name):
            R.warn(f"2.1 Members: internal class `{name}` has no member rows")
    # relationships
    pairs = set()
    for r in cls["rels"]:
        loc = f"2.1 Relationships `{r['from']}` -> `{r['to']}`"
        if r["label"].lower() not in REL_LABELS:
            R.fail(f"{loc}: label `{r['label']}` not in {sorted(REL_LABELS)}")
        if r["kind"] not in REL_KINDS:
            R.fail(f"{loc}: kind `{r['kind']}` not in {sorted(REL_KINDS)}")
        if r["from"] not in by_name or r["to"] not in by_name:
            R.fail(f"{loc}: endpoint not in the Classes table")
            continue
        if not r["note"] or r["note"] in T.DASHES:
            R.fail(f"{loc}: evidence missing in Ghi chú (T-SEQ row or section 3 reference)")
        pairs.add((r["from"], r["to"]))
        fa, ta = by_name[r["from"]], by_name[r["to"]]
        fl, tl = fa["layer"], ta["layer"]
        if tl in ("—", "-") and fl == "domain" and ta["package"].startswith(("android", "androidx")):
            R.fail(f"{loc}: domain must not depend on Android framework (AR-01)")
        elif fl not in ("—", "-") and tl not in ("—", "-") and (fl, tl) not in ALLOWED_LAYER_EDGE:
            R.fail(f"{loc}: layer edge {fl} -> {tl} violates ui -> presentation -> domain <- data (AR-01)")
    # T-SEQ evidence (both ways)
    internal = {n for n, c in by_name.items() if c["stereotype"] != "External"}
    seen_msg = set()
    for b in blocks:
        for row in b["rows"]:
            if row["kind"] in ("return", "self") or row["from"] in T.DASHES or row["to"] in T.DASHES:
                continue
            if row["from"] in internal and row["to"] in internal and row["from"] != row["to"]:
                seen_msg.add((row["from"], row["to"], b["seq_id"]))
    for frm, to, sid in sorted(seen_msg):
        if (frm, to) not in pairs and (to, frm) not in pairs:
            R.fail(f"2.1 Relationships: T-SEQ {sid} has messages `{frm}` -> `{to}` but no relationship row (either direction)")
    R.ok(f"section 2.1: {len(cls['classes'])} class(es), {len(cls['members'])} member(s), {len(cls['rels'])} relationship(s)")
    return cls


def check_section5(sdd, specs):
    s5 = sec(sdd, r"^# 5 ", r"^# 6 ")
    if "(draft" in s5.lower():
        R.fail("section 5 still contains `(draft ...)` markers")
    ids, n = [], 0
    for _, head, rows in T.iter_tables(s5):
        for c in rows:
            if len(c) >= 8 and re.match(r"^\*?\d+\*?$", c[0].strip()):
                n += 1
                sid = T.clean(c[1])
                ids.append(sid)
                if not T.SIGNAL_ID_RE.match(sid):
                    R.fail(f"section 5: Signal ID `{sid}` must match SIG_<Component_Name>_<uid>")
                if not T.clean(c[3]) or not T.clean(c[4]):
                    R.fail(f"section 5: `{sid}` has empty Type/Range")
                if not T.clean(c[7]):
                    R.fail(f"section 5: `{sid}` has empty Description")
    dup = {i for i in ids if ids.count(i) > 1}
    # same Signal ID on several rows is legal only for different conditions
    for i in sorted(dup):
        conds = []
        for _, head, rows in T.iter_tables(s5):
            for c in rows:
                if len(c) >= 8 and T.clean(c[1]) == i:
                    conds.append(T.clean(c[6]))
        if len(set(conds)) != len(conds):
            R.fail(f"section 5: Signal ID `{i}` repeated with the same Condition (example rows left over?)")
    s3 = sec(sdd, r"^# 3 ", r"^# 4 ")
    ref = set(re.findall(r"\bSIG_[A-Za-z0-9]+_\d{3}\b", s3))
    have = set(ids)
    for s in sorted(ref - have):
        R.fail(f"section 5: Signal `{s}` referenced in section 3 has no entry")
    for s in sorted(have - ref):
        R.fail(f"section 5: Signal `{s}` is not referenced by any Input/Output in section 3 (remove or justify)")
    if not ids:
        R.warn("section 5 has no signal entries")
    R.ok(f"section 5: {n} entry row(s), {len(have)} distinct Signal ID(s)")


def parse_tree(sdd):
    s6 = sec(sdd, r"^# 6 ", None)
    m = re.search(r"```text\s*\n(.*?)```", s6, re.DOTALL)
    return m.group(1) if m else ""


def check_section6(sdd, comp, fm, units, nonunits, specs):
    tree = parse_tree(sdd)
    if not tree.strip():
        R.fail("section 6.1: fenced ```text source tree not found")
    else:
        if PLACEHOLDER_RE.search(tree) or "[module]" in tree:
            R.fail("section 6.1: tree still has template placeholders ([module]/[pkg]/[feature]/[Component])")
        pkg = comp.replace("-", "")
        if f"src/{comp}/" not in tree.replace("\\", "/"):
            R.fail(f"section 6.1: tree must start at `src/{comp}/`")
        if f"app/livedirector/{pkg}/" not in tree:
            R.fail(f"section 6.1: package root `app/livedirector/{pkg}/` not found (package = module name without `-`)")
        files = set(re.findall(r"([A-Za-z0-9_]+\.kt)\b", tree))
        lines = tree.splitlines()
        for i, ln in enumerate(lines):
            if re.search(r"[├└]── [\w\-]+/\s*(?:-.*)?$", ln):
                depth = ln.find("──")
                nxt = lines[i + 1] if i + 1 < len(lines) else ""
                if not nxt or nxt.find("──") <= depth:
                    R.warn(f"section 6.1: empty package `{ln.strip()}` (do not create empty packages)")
        for n in nonunits:
            st = n["stereotype"].lower()
            if st in ("screen", "viewmodel", "repository", "datasource", "mapper", "module") and f"{n['name']}.kt" not in files:
                R.fail(f"section 6.1: non-unit `{n['name']}` has no `{n['name']}.kt` in the tree")
            elif st not in ("screen", "viewmodel", "repository", "datasource", "mapper", "module") and f"{n['name']}.kt" not in files:
                R.warn(f"section 6.1: non-unit `{n['name']}` ({n['stereotype']}) has no own file (ok only if grouped in another file)")
        for u in units:
            if f"{u['name']}.kt" not in files:
                R.fail(f"section 6.1: unit `{u['name']}` has no `{u['name']}.kt` in the tree")
    rows = T.parse_mapping(sdd)
    if not rows:
        R.fail("section 6.2: heading `## 6.2 Software Unit to Source Code Mapping` or its table not found")
        return
    unit_by_id = {u["id"]: u for u in units}
    by_mid = {}
    for r in rows:
        by_mid.setdefault(r["method_id"], []).append(r)
        if PLACEHOLDER_RE.search(r["func"]) or "[ID of" in r["unit_id"]:
            R.fail("section 6.2: template example row left over")
            continue
        if r["unit_id"] not in unit_by_id:
            R.fail(f"6.2: Unit ID `{r['unit_id']}` is not in section 2.2")
        elif unit_by_id[r["unit_id"]]["name"] != r["unit"]:
            R.fail(f"6.2: Unit Name `{r['unit']}` must equal `{unit_by_id[r['unit_id']]['name']}` (2.2)")
        if not T.METHOD_ID_RE.match(r["method_id"]):
            R.fail(f"6.2: Method ID `{r['method_id']}` has invalid format")
        elif not r["method_id"].startswith(r["unit_id"] + "_MT_"):
            R.fail(f"6.2: Method ID `{r['method_id']}` does not belong to Unit ID `{r['unit_id']}`")
        if not r["path"].endswith(".kt") or r["path"].startswith(("src/", "app/", "/")):
            R.fail(f"6.2: path `{r['path']}` must be relative to the package root and end with .kt (e.g. domain/usecase/X.kt)")
        elif tree and r["path"].split("/")[-1] not in tree:
            R.fail(f"6.2: file `{r['path']}` is not in the 6.1 tree")
    spec_methods = {}
    for sp in specs:
        for m in sp["methods"]:
            spec_methods[m["id"]] = (sp["unit_id"], m)
    for mid, (uid, m) in spec_methods.items():
        rs = by_mid.get(mid, [])
        if not rs:
            R.fail(f"6.2: Method ID `{mid}` ({m['name']}) has no mapping row")
        elif len(rs) > 1:
            R.fail(f"6.2: Method ID `{mid}` appears {len(rs)} times (exactly one row required)")
        else:
            a = re.sub(r"[`\s]+", " ", rs[0]["func"]).strip()
            b = re.sub(r"[`\s]+", " ", m["sig"]).strip()
            if a != b:
                R.fail(f"6.2: Function for `{mid}` must be the 3.x.6 Signature verbatim: `{b}` (found `{a}`)")
    for mid in by_mid:
        if mid not in spec_methods and T.METHOD_ID_RE.match(mid):
            R.fail(f"6.2: Method ID `{mid}` is not defined in any 3.x.6")
    for u in units:
        if not any(r["unit_id"] == u["id"] for r in rows):
            R.fail(f"6.2: Unit ID `{u['id']}` has no row")
    if not re.search(r"\|\s*\**Layer\**\s*\|\s*\**Package", sec(sdd, r"^# 6 ", None)):
        R.warn("section 6.1: Layer <-> Software Unit table not found")
    R.ok(f"section 6.2: {len(rows)} mapping row(s) for {len(spec_methods)} Method ID(s)")


def check_section3(sdd, units, specs, comp_id):
    by_id = {s["unit_id"]: s for s in specs}
    for u in units:
        if not T.UNIT_ID_RE.match(u["id"]):
            R.fail(f"2.2: Unit ID `{u['id']}` has invalid format")
        if comp_id and not u["id"].startswith(comp_id.replace("-", "_") + "_UT_"):
            R.fail(f"2.2: Unit ID `{u['id']}` must start with `{comp_id.replace('-', '_')}_UT_` (component_id with - -> _)")
        sp = by_id.get(u["id"])
        if not sp:
            R.fail(f"section 3: no section for unit `{u['id']}` ({u['name']})")
            continue
        for k in range(1, 8):
            if not re.search(rf"(?m)^### {re.escape(sp['num'])}\.{k} ", sp["text"]):
                R.fail(f"{sp['num']} {u['name']}: sub-section {sp['num']}.{k} missing")
        if not sp["methods"]:
            R.fail(f"{sp['num']} {u['name']}: no method in 3.x.6")
        for m in sp["methods"]:
            if not T.METHOD_ID_RE.match(m["id"]) or not m["id"].startswith(u["id"] + "_MT_"):
                R.fail(f"{sp['num']}: Method ID `{m['id']}` invalid or not under `{u['id']}`")
            if "fun " not in m["sig"] and not re.search(r"\b(val|var)\b", m["sig"]):
                R.fail(f"{m['id']}: Signature must be Kotlin (`fun ...`)")
            if "LiveData" in m["sig"]:
                R.fail(f"{m['id']}: LiveData not allowed in domain signatures")
        sm = sp["sm_text"]
        has_stm = "State Machine: SM_" in sm
        if not has_stm and "Not applicable" not in sm:
            R.fail(f"{sp['num']}.7 {u['name']}: neither a T-STM block nor `Not applicable — ...`")
        if has_stm and f"SM_{u['id']}" not in sm:
            R.fail(f"{sp['num']}.7: T-STM id must be SM_{u['id']}")
    for sp in specs:
        if sp["unit_id"] not in {u["id"] for u in units}:
            R.fail(f"section 3: unit `{sp['unit_id']}` ({sp['heading']}) is not in 2.2")


def check_tstm(sdd):
    for b in T.parse_tstm_blocks(sdd):
        if not b["rows"]:
            R.fail(f"T-STM {b['id']}: no transitions")
            continue
        states = set()
        for r in b["rows"]:
            states.update([r["from"], r["to"]])
        finals = {s.strip() for s in re.split(r"[,;]", b["final"]) if s.strip() and s.strip() not in T.DASHES}
        if not b["initial"] or b["initial"] in T.DASHES:
            R.fail(f"T-STM {b['id']}: `Initial:` missing")
        elif b["initial"] not in states:
            R.fail(f"T-STM {b['id']}: initial state `{b['initial']}` has no transition")
        outgoing = {r["from"] for r in b["rows"]}
        for s in sorted(states):
            if s not in outgoing and s not in finals:
                R.fail(f"T-STM {b['id']}: state `{s}` has no outgoing transition and is not Final")
        for r in b["rows"]:
            if not r["event"] or r["event"] in T.DASHES:
                R.fail(f"T-STM {b['id']} row {r['n']}: trigger missing")


def run_text(sdd, fm, args, root):
    comp = args.component
    units = T.parse_units(sdd)
    nonunits = T.parse_non_units(sdd)
    specs = T.parse_unit_specs(sdd)
    if not units:
        R.fail("section 2.2: no unit rows")
    check_header(sdd, comp, fm)
    check_section1(sdd)
    check_section3(sdd, units, specs, fm.get("component_id", ""))
    blocks = T.parse_tseq_blocks(T.section_slice(sdd, r"^# 4 ", r"^# 5 "))
    check_tcls(sdd, units, nonunits, specs, blocks)
    check_section5(sdd, specs)
    check_section6(sdd, comp, fm, units, nonunits, specs)
    check_tstm(sdd)
    body = T.strip_front_matter(sdd)
    guide = T.template_guidance_lines(body)
    if guide:
        R.fail(f"{len(guide)} template guidance line(s) `*[...]*` remain (first at body line {guide[0]})")
    for n, what in T.forbidden_diagram_refs(body)[:10]:
        R.fail(f"line {n}: {what} - text-only policy forbids diagram images/files/fences in the SDD")
    if re.search(r"\[(?:Use Case Name|UC_ID|Unit Name|Responsibility)\]", body) or PLACEHOLDER_RE.search(sec(sdd, r"^# 2 ", r"^# 3 ")):
        R.fail("template placeholders remain in sections 2/4")


def run_puml(sdd, fm, args, root):
    d = T.sdd_path(root, args.component).parent
    puml = d / f"{args.component}_unit_decomposition.puml"
    png = d / f"{args.component}_unit_decomposition.png"
    if not puml.exists():
        R.fail(f"{puml.name} not found")
    else:
        txt = T.read_text(puml)
        if "@startuml" not in txt or "@enduml" not in txt:
            R.fail(f"{puml.name}: missing @startuml/@enduml")
        if not re.search(r"(-->|\.\.>|--\|>|\.\.\|>)", txt):
            R.fail(f"{puml.name}: no relationship edge")
        if "PHASE_A - partial" in txt:
            R.fail(f"{puml.name}: partial note not removed")
        if not png.exists():
            R.fail(f"{png.name}: PNG not rendered")
        elif png.stat().st_mtime < puml.stat().st_mtime:
            R.fail(f"{png.name}: older than its .puml")
    units = T.parse_units(sdd)
    nonunits = T.parse_non_units(sdd)
    specs = T.parse_unit_specs(sdd)
    check_header(sdd, args.component, fm)
    check_section1(sdd)
    check_section3(sdd, units, specs, fm.get("component_id", ""))
    check_section5(sdd, specs)
    check_section6(sdd, args.component, fm, units, nonunits, specs)
    check_tstm(sdd)
    if T.template_guidance_lines(T.strip_front_matter(sdd)):
        R.fail("template guidance lines remain")
    R.ok("[puml mode] decomposition file checks done (dormant mode)")


def main():
    T.setup_stdout()
    ap = argparse.ArgumentParser(description="PHASE_C validator (LiveApp SWE.3)")
    ap.add_argument("component")
    ap.add_argument("--root", default=None)
    ap.add_argument("--diagram-mode", choices=["text", "puml"], default=None)
    args = ap.parse_args()
    root = T.find_root(args.root, args.component)
    path = T.sdd_path(root, args.component)
    if not path.exists():
        print(f"[FAIL] SDD not found: {path}")
        sys.exit(1)
    sdd = T.read_text(path)
    fm = T.parse_front_matter(sdd)
    mode = args.diagram_mode or fm.get("diagram_mode") or "text"
    print(f"PHASE_C validation: {args.component}  (diagram-mode: {mode}, root: {root})")
    if mode == "puml":
        run_puml(sdd, fm, args, root)
    else:
        run_text(sdd, fm, args, root)
    sys.exit(R.finish("PHASE_C"))


if __name__ == "__main__":
    main()
