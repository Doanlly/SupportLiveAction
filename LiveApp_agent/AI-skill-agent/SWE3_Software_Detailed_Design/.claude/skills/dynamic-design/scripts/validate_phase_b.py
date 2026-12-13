#!/usr/bin/env python3
"""PHASE_B (dynamic-design) output validator - LiveApp SWE.3.

Usage (from workspace root; Windows: py -3 ... or python ...):
    py -3 .claude/skills/dynamic-design/scripts/validate_phase_b.py <Component>
        [--root <workspace>] [--diagram-mode text|puml] [--source <dir>] [--srs <file>] [--sad <file>]

Checks section 4 of docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md against SDD sections 2/3, the SWE.1 SRS,
the SWE.2 SAD and (optionally) the source in src/<Component>/. Superset of the orchestrator's
PHASE_B -> PHASE_C gate. Exit code 1 if any FAIL; code-mapping findings are WARN (a name may legitimately be NEW).

--diagram-mode text (DEFAULT): each sequence is a T-SEQ text block (text-sequence-format.md).
--diagram-mode puml (DORMANT): each sequence is a SEQ_*_DD.puml file + PNG (only when front-matter diagram_mode: puml).
Stdlib only.
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # python -I drops the script dir from sys.path
import sdd_text as T  # noqa: E402

R = T.Reporter()

CALL_PAIRS = {("actor", "ui"), ("actor", "ext"), ("ui", "vm"), ("vm", "usecase"), ("usecase", "usecase"),
              ("usecase", "repo"), ("repo", "ds"), ("repo", "ext"), ("ds", "ext"), ("ds", "ds"), ("usecase", "ext"),
              ("ext", "usecase"), ("ext", "ds"), ("ext", "repo"), ("ext", "ext")}
EMIT_PAIRS = {("ds", "repo"), ("repo", "usecase"), ("usecase", "vm"), ("vm", "ui"), ("usecase", "usecase"),
              ("ext", "ds"), ("ext", "repo"), ("ext", "usecase")}
STEREO_KIND = {"screen": "ui", "viewmodel": "vm", "repository": "repo", "datasource": "ds"}
PAIR_REASON = {
    ("ui", "usecase"): "Screen must not call UseCase (KT-29, AR-04)",
    ("ui", "repo"): "Screen must not call Repository (AR-01)",
    ("ui", "ds"): "Screen must not call DataSource (AR-01)",
    ("ui", "ext"): "Screen must not call data/Android components directly (AR-01)",
    ("usecase", "ui"): "UseCase must not know the UI (AR-01)",
    ("usecase", "ds"): "UseCase must go through the Repository interface (AR-03)",
    ("vm", "repo"): "ViewModel must call UseCase only (AR-04)",
    ("vm", "ds"): "ViewModel must call UseCase only (AR-04)",
    ("vm", "ext"): "ViewModel must call UseCase only (AR-04)",
    ("repo", "vm"): "Repository must not call ViewModel (AR-01)",
    ("repo", "ui"): "Repository must not call UI (AR-01)",
    ("ds", "vm"): "DataSource must not call ViewModel (AR-01)",
    ("ds", "ui"): "DataSource must not call UI (AR-01)",
    ("ds", "usecase"): "DataSource must not call UseCase (AR-01)",
}


def is_dash(v):
    return v.strip() in T.DASHES


# ------------------------------------------------------------------ SRS / SAD
def parse_srs(srs_text):
    """Return {uc_id: {scenario_id: type_token}} and set of scenario ids whose Then is T.B.D."""
    scen = {}
    tbd = set()
    for m in re.finditer(r"^\|\s*ID\s*\|[^|]*\|\s*(" + T.SCENARIO_RE.pattern + r")\s*\|", srs_text, re.MULTILINE):
        sc = m.group(1)
        tm = T.SCENARIO_RE.fullmatch(sc)
        uc = re.sub(r"_SC_(MAIN|ALTERNATE|ALT|EDGE|EXCEPTION)_\d{3}$", "", sc)
        scen.setdefault(uc, {})[sc] = tm.group(1)
        nxt = re.search(r"^\|\s*ID\s*\|", srs_text[m.end():], re.MULTILINE)
        block = srs_text[m.end(): m.end() + nxt.start()] if nxt else srs_text[m.end():]
        tm2 = re.search(r"^\|\s*Then\s*\|[^|]*\|\s*(.*?)\s*\|\s*$", block, re.MULTILINE)
        if tm2 and re.fullmatch(r"T\.?B\.?D\.?", tm2.group(1).strip(), re.IGNORECASE):
            tbd.add(sc)
    return scen, tbd


def parse_sad_sequences(sad_text):
    """Map scenario id -> SWE.2 sequence id from SAD markers/lines."""
    out = {}
    for m in re.finditer(r"\*\*Scenario ID:\*\*\s*(\S+?)\s*(?:<br>)?\s*\n\s*\*\*Sequence(?: Diagram)? ID:\*\*\s*(\S+?)\s*(?:<br>|\n)", sad_text):
        out[m.group(1)] = m.group(2)
    return out


# ------------------------------------------------------------------ source index
def build_source_index(src_dir):
    names = set()
    if not src_dir or not Path(src_dir).exists():
        return names
    for p in Path(src_dir).rglob("*.kt"):
        txt = T.read_text(p)
        names.update(re.findall(r"\b(?:class|object|interface)\s+(\w+)", txt))
        names.update(re.findall(r"\bfun\s+(?:<[^>]*>\s*)?(?:[\w.<>?,]+\.)?(\w+)\s*\(", txt))
        names.update(re.findall(r"\b(?:val|var)\s+(\w+)\s*[:=]", txt))
    return names


# ------------------------------------------------------------------ section 4 structure
def parse_section4(sdd):
    sec = T.section_slice(sdd, r"^# 4 ", r"^# 5 ")
    ucs = []
    for part in re.split(r"(?m)^(?=### 4\.1\.\d+ )", sec):
        h = re.match(r"### 4\.1\.(\d+)\s+(\S+?):\s*(.*)", part)
        if not h:
            continue
        uc = {"n": h.group(1), "uc_id": h.group(2), "name": h.group(3), "subs": {}, "text": part}
        for sp in re.split(r"(?m)^(?=#### 4\.1\.\d+\.\d+ )", part):
            sh = re.match(r"#### 4\.1\.\d+\.(\d+)\s+(Main|Alternate|Edge|Exception)\b", sp)
            if sh:
                uc["subs"][T.SUBSECTION_TO_SEQ[sh.group(2)]] = sp
        ucs.append(uc)
    return sec, ucs


def parse_scenario_rows(sub_text):
    rows = []
    for _, head, trs in T.iter_tables(sub_text):
        h = T.norm_header(head)
        if h and h[0] == "scenario id" and len(h) >= 3:
            for c in trs:
                if len(c) >= 3:
                    rows.append({"sc": T.clean(c[0]), "swe2": T.clean(c[1]), "swe3": T.clean(c[2])})
    return rows


# ------------------------------------------------------------------ main checks
def check_tseq_block(blk, ctx):
    sid = blk["seq_id"]
    where = f"T-SEQ {sid} (line {blk['line']})"
    for e in blk["errors"]:
        R.fail(f"{where}: {e}")
    if not blk["rows"]:
        R.fail(f"{where}: no message rows")
        return
    m = T.SEQ_ID_RE.match(sid)
    if not m:
        R.fail(f"{where}: SEQ ID does not match SEQ_<UC_ID>_(Main|Alt|Edge|Exc)_<FlowName>_DD")

    # participants
    names = {}
    for p in blk["participants"]:
        if p["name"] in names:
            R.fail(f"{where}: participant `{p['name']}` declared twice")
        names[p["name"]] = p
    unit_names = ctx["unit_names"]
    nonunit = ctx["nonunit"]
    for name, p in names.items():
        if name == "User":
            continue
        if p["ext"]:
            if name in unit_names or name in nonunit:
                R.fail(f"{where}: `{name}[ext]` is declared external but is a unit/non-unit of this component (sections 2.2/2.3)")
            elif ctx["sad_text"] and name not in ctx["sad_text"] and name.split(".")[-1] not in ctx["sad_text"]:
                R.warn(f"{where}: external `{name}` not found in the SAD (2.2.2/2.4) - confirm it is a real component/Android API")
        else:
            if name not in unit_names and name not in nonunit:
                R.fail(f"{where}: participant `{name}` is neither a unit (2.2) nor a non-unit (2.3); mark outside elements with `[ext]`")
    used = set()
    for r in blk["rows"]:
        for k in ("from", "to"):
            if not is_dash(r[k]):
                used.add(r[k])
    for name in names:
        if name not in used:
            R.warn(f"{where}: participant `{name}` declared but never used")

    def kind_of(name):
        if name == "User":
            return "actor"
        p = names.get(name)
        if p and p["ext"]:
            return "ext"
        if name in unit_names:
            return "usecase"
        st = nonunit.get(name, "").lower()
        return STEREO_KIND.get(st, "other")

    # rows
    prev = None
    stack = []
    seen_nums = set()
    unit_methods = ctx["unit_methods"]
    for r in blk["rows"]:
        loc = f"{where} row {r['n']}"
        if not re.fullmatch(r"\d+(\.\d+)*", r["n"]):
            R.fail(f"{loc}: `#` must be dotted numbering (1, 2, 2.1, ...)")
        else:
            tup = tuple(int(x) for x in r["n"].split("."))
            if r["n"] in seen_nums:
                R.fail(f"{loc}: duplicate row number")
            elif prev is not None and tup <= prev:
                R.fail(f"{loc}: row numbers must be strictly increasing (after {'.'.join(map(str, prev))})")
            seen_nums.add(r["n"])
            prev = tup
        frag = r["frag"].strip()
        if frag:
            fm = T.FRAG_RE.match(frag)
            if not fm:
                R.fail(f"{loc}: invalid Fragment `{frag}` (alt/else/opt/loop/par/break/end/ref [cond])")
                continue
            ftype = fm.group(1).lower()
            if not (is_dash(r["from"]) and is_dash(r["to"]) and is_dash(r["msg"].strip())):
                R.fail(f"{loc}: fragment rows must have `—` in From/To/Message")
            if ftype in ("alt", "opt", "loop", "par", "break"):
                stack.append(ftype)
            elif ftype == "else":
                if not stack or stack[-1] != "alt":
                    R.fail(f"{loc}: `else` outside an `alt`")
            elif ftype == "end":
                if not stack:
                    R.fail(f"{loc}: `end` without an open fragment")
                else:
                    stack.pop()
            if ftype in ("alt", "opt", "loop", "break", "else") and not fm.group(2):
                R.warn(f"{loc}: `{ftype}` without a [condition]")
            continue
        # message row
        if is_dash(r["from"]) or is_dash(r["to"]):
            R.fail(f"{loc}: message rows need From and To (use `—` only on fragment rows)")
            continue
        if r["kind"] not in T.VALID_KINDS:
            R.fail(f"{loc}: Kind `{r['kind']}` not in sync/async/return/self/create/destroy")
            continue
        for nm in (r["from"], r["to"]):
            if nm not in names:
                R.fail(f"{loc}: `{nm}` is not declared in Participants")
        if r["from"] not in names or r["to"] not in names:
            continue
        if r["kind"] == "self":
            if r["from"] != r["to"]:
                R.fail(f"{loc}: Kind `self` requires From = To")
            continue
        if r["from"] == r["to"] and r["kind"] != "return":
            R.warn(f"{loc}: From = To but Kind is `{r['kind']}` (use `self`)")
            continue
        if r["kind"] == "return":
            continue
        fk, tk = kind_of(r["from"]), kind_of(r["to"])
        meth = T.message_method(r["msg"])
        pair = (fk, tk)
        if "other" not in pair:
            allowed = pair in CALL_PAIRS or (r["kind"] == "async" and pair in EMIT_PAIRS)
            if not allowed:
                why = PAIR_REASON.get(pair, "not allowed by the communication policy (interaction-policy section 1, AR-01)")
                R.fail(f"{loc}: `{r['from']}` -> `{r['to']}` ({fk} -> {tk}, {r['kind']}) violates policy: {why}")
            if pair == ("vm", "ui") and not re.search(r"ui\s*(state|effect)", r["msg"], re.IGNORECASE):
                R.fail(f"{loc}: ViewModel -> Screen must carry UiState/UiEffect in Message")
            if pair == ("ui", "vm") and not (meth and re.match(r"on[A-Z]", meth)):
                R.fail(f"{loc}: Screen -> ViewModel message must be `onEvent(UiEvent)` or `onXxx(...)` (AR-04)")
        if fk == "actor" and tk == "ui" and not re.search(r"\bS\d{2}\b", r["note"] + r["msg"]) and ctx["has_screens"]:
            R.warn(f"{loc}: user action on a Screen should cite the SRS screen code (S01-S14) in Note")
        # method existence for calls into / emissions out of units
        if tk == "usecase" and meth and fk != "actor":
            ms = unit_methods.get(r["to"], set())
            if meth not in ms:
                R.fail(f"{loc}: `{r['to']}.{meth}` is not defined in section 3 (3.x.6) of that unit")
        if fk == "usecase" and tk in ("vm", "ui") and r["kind"] == "async" and meth:
            if meth not in unit_methods.get(r["from"], set()):
                R.warn(f"{loc}: emission `{meth}` is not an Observe/Event method of `{r['from']}` in 3.x.6")
        if fk == "usecase" and tk == "repo" and meth:
            repo_ms = ctx["repo_methods"].get(r["from"])
            if repo_ms is not None and meth not in repo_ms:
                R.warn(f"{loc}: `{r['to']}.{meth}` is not listed in 3.x.8 of `{r['from']}`")
        if meth and re.search(r"\b(lock|unlock|revert|rollback)\b", r["msg"], re.IGNORECASE):
            R.warn(f"{loc}: lock/revert step in Message - interaction-policy section 3 forbids simulated lock/timeout/revert")
        # source-name check
        if ctx["src_names"]:
            for nm in (r["to"],):
                if nm not in unit_names and nm != "User" and not names[nm]["ext"] and nm not in ctx["src_names"]:
                    R.warn(f"code mapping: `{nm}` not found in source (NEW?) [{sid} row {r['n']}]")
            if meth and tk not in ("usecase", "ext", "actor") and meth not in ctx["src_names"]:
                R.warn(f"code mapping: method `{meth}` not found in source (NEW?) [{sid} row {r['n']}]")
    if stack:
        R.fail(f"{where}: unbalanced fragments - {len(stack)} open (`{stack[-1]}` has no `end`)")

    # scenario-type specific
    if m:
        typ = m.group("type")
        text_all = blk["text"]
        if typ == "Exc":
            if not any(re.match(r"^(alt|else|opt|break)\b", r["frag"].strip(), re.IGNORECASE) for r in blk["rows"]) \
                    and "state unchanged" not in text_all.lower():
                R.warn(f"{where}: Exception sequence shows no error branch (`alt [<ERROR_CODE>]`) nor `state unchanged`")
            codes = set()
            for r in blk["rows"]:
                if r["kind"] in ("sync", "async") and kind_of(r["to"]) == "usecase":
                    mm = T.message_method(r["msg"])
                    for spec_m in ctx["method_codes"].get(r["to"], {}).get(mm, []):
                        codes.add(spec_m)
            if codes and not any(c.lower() in text_all.lower() for c in codes):
                R.warn(f"{where}: none of the Error Handling codes of the called methods ({', '.join(sorted(codes)[:6])}) appear in the Exception sequence")
    # OPTIMISTIC notes
    if "OPTIMISTIC" in blk["text"] and not ctx["optimistic_items"]:
        R.warn(f"{where}: Note mentions OPTIMISTIC but front-matter item_interaction has no OPTIMISTIC entry (interaction-policy section 3)")
    # state-machine cross-check (Note convention: `State: <From> -> <To>`)
    for r in blk["rows"]:
        sm = re.search(r"State:\s*([A-Za-z0-9_]+)\s*(?:→|->)\s*([A-Za-z0-9_]+)", r["note"])
        if sm:
            unit = r["to"] if r["to"] in unit_names else r["from"]
            pairs = ctx["sm_pairs"].get(unit)
            if pairs is None:
                R.warn(f"{where} row {r['n']}: Note declares a state change but `{unit}` has no T-STM in 3.x.7")
            elif (sm.group(1), sm.group(2)) not in pairs:
                R.warn(f"{where} row {r['n']}: state change {sm.group(1)} -> {sm.group(2)} is not a transition of SM_{ctx['unit_id'].get(unit, '?')}")


def run_text(sdd, fm, args, root):
    units = T.parse_units(sdd)
    if not units:
        R.fail("Could not parse any unit from section 2.2 - is PHASE_A output present?")
    unit_names = {u["name"] for u in units}
    unit_id = {u["name"]: u["id"] for u in units}
    nonunit_list = T.parse_non_units(sdd)
    nonunit = {n["name"]: n["stereotype"] for n in nonunit_list}
    specs = T.parse_unit_specs(sdd)
    spec_by_id = {s["unit_id"]: s for s in specs}
    unit_methods, repo_methods, method_codes = {}, {}, {}
    for u in units:
        sp = spec_by_id.get(u["id"])
        if not sp:
            continue
        unit_methods[u["name"]] = {m["name"] for m in sp["methods"] if m["name"]}
        if any("invoke" == m["name"] for m in sp["methods"]):
            unit_methods[u["name"]].add("invoke")
        if sp["repo_methods"]:
            repo_methods[u["name"]] = {m["name"] for m in sp["repo_methods"]}
        method_codes[u["name"]] = {m["name"]: m["codes"] for m in sp["methods"]}
    tstm = {b["id"]: b for b in T.parse_tstm_blocks(sdd)}
    sm_pairs = {}
    for u in units:
        b = tstm.get(f"SM_{u['id']}")
        if b:
            sm_pairs[u["name"]] = {(r["from"], r["to"]) for r in b["rows"]}

    # scope
    scope_excl = set(re.findall(r"[A-Za-z0-9_]+_UC_\d+", str(fm.get("scope_note", ""))))
    uc_scope = []
    for u in units:
        for uc in u["ucs"]:
            if uc not in uc_scope and uc not in scope_excl:
                uc_scope.append(uc)

    # inputs
    fm_inputs = fm.get("input_files", {}) if isinstance(fm.get("input_files"), dict) else {}
    srs_rel = args.srs or fm_inputs.get("swe1_srs")
    sad_rel = args.sad or fm_inputs.get("swe2_sad")
    srs_text = sad_text = ""
    if srs_rel and (root / srs_rel).exists():
        srs_text = T.read_text(root / srs_rel)
    else:
        R.warn(f"SWE.1 SRS not found ({srs_rel or 'front-matter input_files.swe1_srs missing'}) - scenario existence/coverage checks skipped")
    if sad_rel and (root / sad_rel).exists():
        sad_text = T.read_text(root / sad_rel)
    else:
        R.warn(f"SWE.2 SAD not found ({sad_rel or 'front-matter input_files.swe2_sad missing'}) - SWE2 column / external checks limited")
    srs_scen, tbd = parse_srs(srs_text) if srs_text else ({}, set())
    sad_seq = parse_sad_sequences(sad_text) if sad_text else {}
    src_dir = Path(args.source).resolve() if args.source else root / "src" / args.component
    src_names = build_source_index(src_dir)
    if not src_names:
        R.warn(f"No Kotlin source in {src_dir} - code mapping check skipped (all non-unit names are NEW)")

    inter = fm.get("item_interaction", {})
    inter = inter if isinstance(inter, dict) else {}
    optimistic_items = {k for k, v in inter.items() if str(v).upper() == "OPTIMISTIC"}
    for k, v in inter.items():
        if str(v).upper() not in ("OPTIMISTIC", "CONFIRMED"):
            R.fail(f"front-matter item_interaction `{k}: {v}` - allowed values OPTIMISTIC / CONFIRMED")

    sec4, ucs = parse_section4(sdd)
    if not sec4:
        R.fail("Section `# 4` not found")
        return
    has_screens = any(st.lower() == "screen" for st in nonunit.values())
    ctx = {"unit_names": unit_names, "nonunit": nonunit, "unit_methods": unit_methods, "repo_methods": repo_methods,
           "method_codes": method_codes, "sad_text": sad_text, "src_names": src_names, "has_screens": has_screens,
           "optimistic_items": optimistic_items, "sm_pairs": sm_pairs, "unit_id": unit_id}

    # text-only / template guidance
    for n, what in T.forbidden_diagram_refs(sec4):
        R.fail(f"section 4: {what} (line {n} of section) - text-only policy: sequences must be T-SEQ tables")
    guide = T.template_guidance_lines(sec4)
    if guide:
        R.fail(f"section 4 still contains {len(guide)} template guidance line(s) `*[...]*` (first at section line {guide[0]})")
    if re.search(r"\[Use Case Name\]|\[UC_ID\]", sec4):
        R.fail("section 4 still contains template placeholders ([Use Case Name]/[UC_ID])")

    # UC subsections
    uc_ids_found = [u["uc_id"] for u in ucs]
    for uc in uc_scope:
        n = uc_ids_found.count(uc)
        if n == 0:
            R.fail(f"{uc}: no subsection `### 4.1.<n> {uc}:` in section 4")
        elif n > 1:
            R.fail(f"{uc}: {n} subsections in section 4 (exactly one required)")
    for uc in uc_ids_found:
        if uc not in uc_scope:
            R.warn(f"{uc}: has a section 4 subsection but is outside the scope of section 2.2/scope_note")

    all_blocks = T.parse_tseq_blocks(sec4)
    blocks_by_id = {}
    for b in all_blocks:
        if b["seq_id"] in blocks_by_id:
            R.fail(f"T-SEQ {b['seq_id']}: defined more than once")
        blocks_by_id[b["seq_id"]] = b
    referenced = set()
    n_scen = 0
    type_count = {"Main": 0, "Alt": 0, "Edge": 0, "Exc": 0}
    flow_seen = {}

    for uc in ucs:
        if uc["uc_id"] not in uc_scope:
            continue
        srs_sc = srs_scen.get(uc["uc_id"], {})
        if srs_text and not srs_sc:
            R.fail(f"{uc['uc_id']}: use case/scenarios not found in the SWE.1 SRS")
        for typ in ("Main", "Alt", "Edge", "Exc"):
            sub_label = {"Main": "Main", "Alt": "Alternate", "Edge": "Edge", "Exc": "Exception"}[typ]
            sub = uc["subs"].get(typ)
            if sub is None:
                R.fail(f"{uc['uc_id']}: missing sub-subsection `#### 4.1.{uc['n']}.<k> {sub_label} Scenario`")
                continue
            rows = parse_scenario_rows(sub)
            na = re.search(r"Not applicable\s*[—-]\s*\S", sub)
            srs_of_type = [s for s, tok in srs_sc.items() if T.TYPE_TOKEN_TO_SEQ[tok] == typ]
            if not rows:
                if not na:
                    R.fail(f"{uc['uc_id']} {sub_label}: neither scenario rows nor `Not applicable - <justification>`")
                if srs_of_type:
                    R.fail(f"{uc['uc_id']} {sub_label}: marked not applicable/empty but SRS defines {', '.join(srs_of_type)}")
                continue
            if na:
                R.warn(f"{uc['uc_id']} {sub_label}: has both rows and a `Not applicable` line")
            for row in rows:
                n_scen += 1
                sc, swe2, swe3 = row["sc"], row["swe2"], row["swe3"]
                sm = T.SCENARIO_RE.fullmatch(sc)
                if not sm:
                    R.fail(f"{uc['uc_id']}: scenario id `{sc}` has no SC_MAIN/ALTERNATE/EDGE/EXCEPTION token")
                    continue
                tok_type = T.TYPE_TOKEN_TO_SEQ[sm.group(1)]
                if tok_type != typ:
                    R.fail(f"{sc}: ID token says {tok_type} but it is under the {sub_label} sub-subsection (classify by ID token)")
                if not sc.startswith(uc["uc_id"] + "_SC_"):
                    R.fail(f"{sc}: scenario does not belong to {uc['uc_id']}")
                if srs_text and sc not in srs_sc:
                    R.fail(f"{sc}: scenario id not found in the SWE.1 SRS")
                if sc in tbd:
                    R.fail(f"{sc}: SRS Then = T.B.D - scenario is blocked, cannot be designed")
                if not is_dash(swe2):
                    if sad_text and swe2 not in sad_text:
                        R.fail(f"{sc}: SWE2 sequence `{swe2}` not found in the SAD (use `—` when the SAD has no mapping)")
                    elif sad_seq.get(sc) and sad_seq[sc] != swe2:
                        R.warn(f"{sc}: SWE2 column `{swe2}` differs from the SAD sequence id `{sad_seq[sc]}`")
                elif sc in sad_seq:
                    R.warn(f"{sc}: SAD has sequence `{sad_seq[sc]}` for this scenario but the SWE2 column is `—`")
                sq = T.SEQ_ID_RE.match(swe3)
                if not sq:
                    R.fail(f"{sc}: SWE3 sequence id `{swe3}` does not match SEQ_<UC_ID>_(Main|Alt|Edge|Exc)_<FlowName>_DD")
                    continue
                if sq.group("uc") != uc["uc_id"]:
                    R.fail(f"{swe3}: UC part `{sq.group('uc')}` must equal the verbatim use case id `{uc['uc_id']}`")
                if sq.group("type") != typ:
                    R.fail(f"{swe3}: type part `{sq.group('type')}` must be `{typ}`")
                key = (uc["uc_id"], typ, sq.group("flow"))
                if key in flow_seen and flow_seen[key] != swe3:
                    R.fail(f"{swe3}: FlowName `{sq.group('flow')}` already used by {flow_seen[key]} for the same UC and type")
                flow_seen.setdefault(key, swe3)
                blk = blocks_by_id.get(swe3)
                if not blk:
                    R.fail(f"{sc}: no T-SEQ block `#### Sequence: {swe3} — ...` found")
                    continue
                if blk["scenario"] != sc and not any(r2["sc"] == blk["scenario"] for r2 in rows if r2["swe3"] == swe3):
                    R.fail(f"{swe3}: block says (Scenario: {blk['scenario']}) but the table row says {sc}")
                if blk["text"] and blk["text"] not in sub:
                    R.fail(f"{swe3}: T-SEQ block is not inside the {sub_label} sub-subsection of {uc['uc_id']}")
                if swe3 not in referenced:
                    type_count[typ] += 1
                referenced.add(swe3)
        # SRS scenarios missing from section 4
        present = {r["sc"] for typ in uc["subs"] for r in parse_scenario_rows(uc["subs"][typ])}
        for sc in srs_sc:
            if sc not in present:
                R.fail(f"{sc}: defined in the SWE.1 SRS but missing from section 4")
    for sid, blk in blocks_by_id.items():
        if sid not in referenced:
            R.fail(f"T-SEQ {sid} (line {blk['line']}): not referenced by any scenario table row (orphan block)")
    for sid in referenced:
        check_tseq_block(blocks_by_id[sid], ctx)
    if optimistic_items and not any("OPTIMISTIC" in b["text"] for b in blocks_by_id.values()):
        R.warn(f"item_interaction has OPTIMISTIC item(s) {sorted(optimistic_items)} but no T-SEQ Note says `Interaction=OPTIMISTIC`")

    # methods defined in 3.x.6 but never exercised
    used_methods = set()
    for b in blocks_by_id.values():
        for r in b["rows"]:
            mm = T.message_method(r["msg"])
            if mm:
                used_methods.add(mm)
    for u in units:
        for mname in sorted(unit_methods.get(u["name"], set()) - used_methods - {"invoke"}):
            R.warn(f"unit `{u['name']}`: method `{mname}` (3.x.6) is not used in any T-SEQ (design defect or missing scenario?)")
    R.ok(f"section 4 checked: {len(uc_scope)} use case(s), {n_scen} scenario row(s), T-SEQ blocks by type {type_count}")


# ------------------------------------------------------------------ puml mode (DORMANT)
def run_puml(sdd, fm, args, root):
    sec4, ucs = parse_section4(sdd)
    dd_dir = sdd_dir = T.sdd_path(root, args.component).parent
    units = T.parse_units(sdd)
    unit_names = {u["name"] for u in units}
    nonunit = {n["name"] for n in T.parse_non_units(sdd)}
    count = 0
    for uc in ucs:
        for typ, sub in uc["subs"].items():
            for row in parse_scenario_rows(sub):
                sq = T.SEQ_ID_RE.match(row["swe3"])
                if not sq:
                    R.fail(f"{row['sc']}: SWE3 sequence id `{row['swe3']}` invalid")
                    continue
                count += 1
                puml = dd_dir / f"{row['swe3']}.puml"
                png = dd_dir / f"{row['swe3']}.png"
                if not puml.exists():
                    R.fail(f"{row['swe3']}: {puml.name} not found")
                    continue
                txt = T.read_text(puml)
                if "@startuml" not in txt or "@enduml" not in txt:
                    R.fail(f"{puml.name}: missing @startuml/@enduml")
                if not png.exists():
                    R.fail(f"{puml.name}: PNG not rendered")
                elif png.stat().st_mtime < puml.stat().st_mtime:
                    R.fail(f"{png.name}: older than its .puml (re-render)")
                if f"![{row['swe3']}]({row['swe3']}.png)" not in sub:
                    R.fail(f"{row['swe3']}: image embed `![{row['swe3']}]({row['swe3']}.png)` missing below the table")
                for pm in re.finditer(r'^\s*(?:participant|actor|control|entity|database)\s+"?([A-Za-z_][\w ]*?)"?(?:\s+as\s+\w+)?\s*(?:<<.*>>)?\s*$', txt, re.MULTILINE):
                    nm = pm.group(1).strip()
                    if nm not in unit_names and nm not in nonunit and nm != "User":
                        R.warn(f"{puml.name}: participant `{nm}` not in sections 2.2/2.3")
    R.ok(f"[puml mode] {count} sequence file(s) checked (dormant mode: structural checks only)")


def main():
    T.setup_stdout()
    ap = argparse.ArgumentParser(description="PHASE_B validator (LiveApp SWE.3)")
    ap.add_argument("component", help="module/component name, e.g. matcher")
    ap.add_argument("--root", default=None, help="workspace root (default: auto-detect upward from cwd)")
    ap.add_argument("--diagram-mode", choices=["text", "puml"], default=None, help="default: front-matter diagram_mode, else text")
    ap.add_argument("--source", default=None, help="source dir (default src/<Component>)")
    ap.add_argument("--srs", default=None, help="SWE.1 SRS path relative to root (default front-matter input_files.swe1_srs)")
    ap.add_argument("--sad", default=None, help="SWE.2 SAD path relative to root (default front-matter input_files.swe2_sad)")
    args = ap.parse_args()
    root = T.find_root(args.root, args.component)
    path = T.sdd_path(root, args.component)
    if not path.exists():
        print(f"[FAIL] SDD not found: {path}")
        sys.exit(1)
    sdd = T.read_text(path)
    fm = T.parse_front_matter(sdd)
    mode = args.diagram_mode or fm.get("diagram_mode") or "text"
    print(f"PHASE_B validation: {args.component}  (diagram-mode: {mode}, root: {root})")
    if mode == "puml":
        run_puml(sdd, fm, args, root)
    else:
        run_text(sdd, fm, args, root)
    sys.exit(R.finish("PHASE_B"))


if __name__ == "__main__":
    main()
