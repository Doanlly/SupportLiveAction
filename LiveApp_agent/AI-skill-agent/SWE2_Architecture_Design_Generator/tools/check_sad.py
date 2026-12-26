#!/usr/bin/env python3
"""check_sad.py - cross-check one SWE.2 SAD against its SWE.1 SRS, the shared registry/ports and its QA Log (stdlib only).

  py -3 -I -X utf8 tools/check_sad.py --sad ../../docs/SWE.2/LD_SWE2_SAD_X.md --srs ../../docs/SWE.1/LD_SWE1_X_SRS.md \
        --qa ../../docs/SWE.2/QA/X_QA_Log.md --function X [--registry ...] [--ports ...] [--additions ...] [--shared-qa ...]

It complements verify_sequence.py (which checks each T-SEQ against 2.2/2.3/2.4). It checks:
  E1  placeholders left (`*To be completed.*`, `<!-- MATRIX/SEQUENCE -->`)
  E2  every SRS scenario has exactly one matrix (**Scenario ID:**) and one T-SEQ whose header names that scenario;
      INIT matrix and INIT T-SEQ exist; the matrix **Sequence ID:** equals a T-SEQ in the SAD
  E3  every CMP-/PLT-/EXT- id used in sections 2.1-2.3 is in the registry or in this function's registry_additions;
      a MAIN component (2.2.1.x) is not Platform/External/Backend
  E4  section 2.4: Origin is ANDROID | DESIGNED A-... | EF-CONTRACT A-... | T.B.D Q-if-...; each A- reference exists in
      this QA Log or in SharedPorts_QA_Log; no duplicated `Class.method` with different signatures
  E5  an interface that is a shared port (shared_ports.md) has the frozen signature and an A-SP-nn origin
  E6  leftover template text, template samples, placeholders in the header, empty TOC
  E7  forbidden content: diagram files/markers, personal paths, AskUserQuestion, legal-assurance wording
  W1  scenario ids in the SAD that are not in the SRS; 2.4.2 traceability missing an IF- id used by the SRS
  W2  a scenario whose matrix interfaces differ from the interfaces of its T-SEQ (verify_sequence does not check this)
Exit 1 when any E-class finding exists.
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_sad_skeleton as SK  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ID_RE = re.compile(r"\b(?:CMP|PLT|EXT)-[A-Z0-9]+(?:-[A-Z0-9]+)*\b")
ORIGIN_RE = re.compile(r"^(ANDROID|DESIGNED A-[A-Z0-9]+(?:-[A-Z0-9]+)*|EF-CONTRACT A-[A-Z0-9]+(?:-[A-Z0-9]+)*|T\.B\.D Q-if-[A-Za-z0-9-]+)$")
SIG_RE = re.compile(r"([A-Z][A-Za-z0-9]*)\.([a-z][A-Za-z0-9]*)\(")


def rd(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def table_rows(lines):
    rows = []
    for ln in lines:
        s = ln.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", s)[1:-1]]
            if cells and all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            rows.append(cells)
    return rows


def section(text, start_pat, end_pat):
    m = re.search(start_pat, text, re.M)
    if not m:
        return ""
    n = re.search(end_pat, text[m.end():], re.M)
    return text[m.start(): m.end() + (n.start() if n else len(text))]


def registry_ids(path):
    ids = {}
    if not os.path.isfile(path):
        return ids
    for ln in rd(path).split("\n"):
        m = re.match(r"^\|\s*((?:CMP|PLT|EXT)-[A-Z0-9-]+)\s*\|\s*([^|]*)\|", ln)
        if m:
            ids[m.group(1)] = m.group(2).strip()
    # screens of section 4 of the registry are listed in a "Pre-assigned IDs" column (Screen / ViewModel pairs)
    for ln in rd(path).split("\n"):
        if ln.startswith("| S") and "CMP-UI-" in ln:
            for cid in re.findall(r"\bCMP-UI-[A-Z0-9]+\b", ln):
                ids.setdefault(cid, "")
    return ids


def port_specs(path):
    """key (Class, method) -> normalized spec for rows of shared_ports.md section 1."""
    out = {}
    if not os.path.isfile(path):
        return out
    body = rd(path)
    s1 = section(body, r"^## 1\. Ports", r"^## 2\.")
    for ln in s1.split("\n"):
        if not ln.startswith("|"):
            continue
        first = re.split(r"(?<!\\)\|", ln)[1] if ln.count("|") > 2 else ""
        m = re.match(r"\s*`([^`]+)`", first)
        if not m:
            continue
        spec = m.group(1).strip()
        k = SIG_RE.search(spec)
        if k:
            out[(k.group(1), k.group(2))] = re.sub(r"\s+", " ", spec)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sad", required=True)
    ap.add_argument("--srs", required=True)
    ap.add_argument("--qa", required=True)
    ap.add_argument("--function", required=True)
    ap.add_argument("--registry", default=os.path.join(ROOT, "docs", "SWE.2", "_work", "component_registry.md"))
    ap.add_argument("--ports", default=os.path.join(ROOT, "docs", "SWE.2", "_work", "shared_ports.md"))
    ap.add_argument("--additions", default=None)
    ap.add_argument("--shared-qa", default=os.path.join(ROOT, "docs", "SWE.2", "QA", "SharedPorts_QA_Log.md"))
    a = ap.parse_args()
    add_path = a.additions or os.path.join(ROOT, "docs", "SWE.2", "_work", "registry_additions", a.function + ".md")

    E, W = [], []
    text = rd(a.sad)
    lines = text.split("\n")

    # ---- E1 placeholders
    for m in re.finditer(r"<!--\s*(MATRIX|SEQUENCE):\s*(\S+)\s*-->", text):
        E.append("E1 placeholder left: %s %s" % (m.group(1), m.group(2)))
    n_tbc = text.count("*To be completed.*")
    if n_tbc:
        E.append("E1 %d x '*To be completed.*' left" % n_tbc)

    # ---- E2 coverage
    ucs = SK.parse_srs(a.srs)
    srs_sc = [sc["id"] for uc in ucs for t in (1, 2, 3, 4) for sc in uc["types"][t]]
    srs_if = set(re.findall(r"\bIF-[A-Z0-9]+(?:-[A-Z0-9]+)*\b", rd(a.srs)))
    sad_sc = re.findall(r"^\*\*Scenario ID:\*\*\s*(\S+?)(?:<br>)?\s*$", text, re.M)
    seq_hdr = {}
    for m in re.finditer(r"^####\s+Sequence:\s*(\S+)\s.*?\(Scenario:\s*([^)\s]+)\)", text, re.M):
        seq_hdr[m.group(1)] = m.group(2)
    mat_seq = {}
    for m in re.finditer(r"^\*\*Scenario ID:\*\*\s*(\S+?)(?:<br>)?\s*\n\*\*Sequence ID:\*\*\s*(\S+?)(?:<br>)?\s*$", text, re.M):
        mat_seq[m.group(1)] = m.group(2)
    want = ["INIT"] + srs_sc
    for sid in want:
        c = sad_sc.count(sid)
        if c != 1:
            E.append("E2 scenario %s: %d matrix block(s) (expected 1)" % (sid, c))
            continue
        sq = mat_seq.get(sid)
        if not sq:
            E.append("E2 scenario %s: matrix lacks '**Sequence ID:**' directly after '**Scenario ID:**'" % sid)
            continue
        if sq not in seq_hdr:
            E.append("E2 scenario %s: T-SEQ %s not found" % (sid, sq))
        elif seq_hdr[sq] != sid:
            E.append("E2 T-SEQ %s names scenario %s but its matrix is %s" % (sq, seq_hdr[sq], sid))
    for sid in set(sad_sc):
        if sid not in want:
            W.append("W1 scenario id in SAD but not in SRS: %s" % sid)
    if "INIT" in mat_seq and mat_seq["INIT"] != "LD_%s_INIT_SQ_001" % a.function:
        W.append("W1 INIT sequence id is %s (expected LD_%s_INIT_SQ_001)" % (mat_seq["INIT"], a.function))

    # ---- W2 matrix interfaces vs T-SEQ messages (per scenario)
    blocks = re.split(r"(?m)^(?=\*\*Scenario ID:\*\*)", text)
    for blk in blocks[1:]:
        mm = re.match(r"\*\*Scenario ID:\*\*\s*(\S+?)(?:<br>)?\s*\n\*\*Sequence ID:\*\*\s*(\S+?)(?:<br>)?\s*\n", blk)
        if not mm:
            continue
        sc, sq = mm.group(1), mm.group(2)
        mat_part = blk.split("#### Sequence:")[0] if False else blk
        mat_end = re.search(r"^(?:#{5,6} |\*\*Sequence ID:\*\*\s*%s)" % re.escape(sq), blk[mm.end():], re.M)
        mat_txt = blk[: mm.end() + (mat_end.start() if mat_end else len(blk))]
        mat_if = set(re.findall(r"\*(?:Incoming |Outgoing )?Interface: ([A-Z][A-Za-z0-9]*\.[a-z][A-Za-z0-9]*)\*", mat_txt))
        sm = re.search(r"^#### Sequence:\s*%s\s.*?\n((?:.*\n)*?)(?=^#{1,6} |^\*\*|^---|^<!--|\Z)" % re.escape(sq), text, re.M)
        if not sm:
            continue
        seq_if = set(re.findall(r"\|\s*([A-Z][A-Za-z0-9]*\.[a-z][A-Za-z0-9]*)\(", sm.group(1)))
        only_m = sorted(mat_if - seq_if)
        only_s = sorted(seq_if - mat_if)
        if only_m or only_s:
            W.append("W2 %s: matrix/T-SEQ interfaces differ; only in matrix: %s; only in T-SEQ: %s" % (
                sc, ", ".join(only_m) or "-", ", ".join(only_s) or "-"))

    # ---- E3 components
    reg = registry_ids(a.registry)
    add = registry_ids(add_path)
    known = dict(reg)
    known.update(add)
    s2 = section(text, r"^## 2\.1 ", r"^## 2\.4 ")
    used = set(ID_RE.findall(s2))
    for cid in sorted(used):
        if cid not in known:
            E.append("E3 component id not in registry/additions: %s" % cid)
    for m in re.finditer(r"^#### 2\.2\.1\.\d+ (.+)$\n+((?:\|.*\n)+)", text, re.M):
        rows = {r[0]: r[1] for r in table_rows(m.group(2).split("\n")) if len(r) >= 2}
        layer = rows.get("Layer", "")
        if layer in ("Platform", "External", "Backend"):
            E.append("E3 MAIN component %s has layer %s (must be RELATED)" % (m.group(1), layer))
        cid = rows.get("Component ID", "")
        if cid in reg and reg[cid] and "(" not in reg[cid] and reg[cid] != m.group(1).strip():
            W.append("W1 component %s is named '%s' in the SAD but '%s' in the registry" % (cid, m.group(1).strip(), reg[cid]))

    # ---- E4/E5 interfaces
    qa_ids = set(re.findall(r"^\|\s*(A-[A-Z0-9]+(?:-[A-Z0-9]+)*)\s*\|", rd(a.qa), re.M)) if os.path.isfile(a.qa) else set()
    if not os.path.isfile(a.qa):
        E.append("E4 QA Log not found: %s" % a.qa)
    sh_ids = set(re.findall(r"^\|\s*(A-SP-\d+)\s*\|", rd(a.shared_qa) if os.path.isfile(a.shared_qa) else "", re.M)) \
        if hasattr(a, "shared_qa") else set()
    s24 = section(text, r"^## 2\.4 ", r"^### 2\.4\.1 ")
    ports = port_specs(a.ports)
    seen_sig = {}
    n_if = 0
    for r in table_rows(s24.split("\n")):
        if len(r) < 7 or r[0] in ("No.", ""):
            continue
        n_if += 1
        spec = r[2].strip().strip("`").strip()
        origin = r[6].strip()
        if not ORIGIN_RE.match(origin):
            E.append("E4 2.4 #%s bad Origin: %r" % (r[0], origin))
        else:
            for ref in re.findall(r"\bA-[A-Z0-9]+(?:-[A-Z0-9]+)*\b", origin):
                if ref not in qa_ids and ref not in sh_ids:
                    E.append("E4 2.4 #%s Origin cites %s which is in neither the QA Log nor SharedPorts_QA_Log" % (r[0], ref))
        k = SIG_RE.search(spec)
        if k:
            key = (k.group(1), k.group(2))
            norm = re.sub(r"\s+", " ", spec)
            if key in seen_sig and seen_sig[key] != norm:
                E.append("E4 2.4 #%s: %s.%s has two different signatures" % (r[0], key[0], key[1]))
            seen_sig[key] = norm
            if key in ports:
                if norm != ports[key]:
                    E.append("E5 2.4 #%s: shared port %s.%s differs.\n      SAD : %s\n      PORT: %s" % (r[0], key[0], key[1], norm, ports[key]))
                if "A-SP-" not in origin and not origin.startswith("ANDROID"):
                    E.append("E5 2.4 #%s: shared port %s.%s must have Origin 'DESIGNED A-SP-nn'" % (r[0], key[0], key[1]))
    if n_if == 0:
        E.append("E4 section 2.4 has no interface rows")
    for ref in set(re.findall(r"\bA-F\d\d-\d{3}\b", text)):
        if ref not in qa_ids:
            E.append("E4 %s is cited in the SAD but not defined in the QA Log" % ref)
    for ref in set(re.findall(r"\bA-SP-\d+\b", text)):
        if sh_ids and ref not in sh_ids:
            E.append("E4 %s is cited but not defined in SharedPorts_QA_Log" % ref)

    # ---- W1 traceability of SWE.1 interfaces
    s242 = section(text, r"^### 2\.4\.2 ", r"^# 3 ")
    if not s242:
        W.append("W1 section 2.4.2 'SWE.1 Interface Traceability' is missing")
    else:
        miss = sorted(i for i in srs_if if i not in s242 and not i.startswith("IF-DICT-RULES-"))
        if miss:
            W.append("W1 2.4.2 does not mention SWE.1 interface(s): %s" % ", ".join(miss))

    # ---- E6 template leftovers
    allowed_it = ("*[This subsection defines the architectural realization", "*[Initialization of the function")
    for i, ln in enumerate(lines, 1):
        s = ln.strip()
        if s.startswith("*[") and not s.startswith(allowed_it):
            E.append("E6 line %d: template italic text left: %s" % (i, s[:70]))
        if s.startswith("> **Sample") or s.startswith("*Filling rules"):
            E.append("E6 line %d: template sample / filling rules left" % i)
        if re.search(r"DD-Mon-YYYY|\[Component Name\]|\[Function\]|\[Usecase X\]|\[SCENARIO_ID\]|\[USECASE_ID\]", s):
            E.append("E6 line %d: template placeholder left: %s" % (i, s[:70]))
        if re.search(r"\[(H[1-6]|BR|CMT-[A-Z]+)\]", s):
            E.append("E6 line %d: playbook token left: %s" % (i, s[:70]))
    if re.search(r"^\|\s*Version\s*\|\s*x\.y\s*\|", text, re.M):
        E.append("E6 header Version is still x.y")
    if "[Generated by `/sad-toc`" in text:
        E.append("E6 Table of Contents not generated (run update_sad_toc.py)")
    rc = section(text, r"^Record of change", r"^# Table of Contents")
    if "| 1 |" not in rc:
        E.append("E6 Record of change has no row")

    # ---- E7 forbidden content
    low = text.lower()
    for tok in ("@startuml", "mermaid", ".puml", ".png", ".svg", "askuserquestion", "c:\\users\\"):
        if tok in low:
            E.append("E7 forbidden token in SAD: %s" % tok)
    for tok in ("\u0111\u00e3 \u0111\u01b0\u1ee3c r\u00e0 so\u00e1t ph\u00e1p l\u00fd", "\u0111\u1ea3m b\u1ea3o tu\u00e2n th\u1ee7"):
        if tok in low:
            E.append("E7 legal-assurance wording in SAD: %s" % tok)

    print("check_sad: %s" % os.path.basename(a.sad))
    print("  SRS scenarios: %d (+INIT); matrices found: %d; T-SEQ headers: %d; interfaces in 2.4: %d; component ids in 2.1-2.3: %d"
          % (len(srs_sc), len(sad_sc), len(seq_hdr), n_if, len(used)))
    for x in E:
        print("  ERROR  " + x)
    for x in W:
        print("  WARN   " + x)
    print("  RESULT: %d error(s), %d warning(s)" % (len(E), len(W)))
    return 1 if E else 0


if __name__ == "__main__":
    sys.exit(main())
