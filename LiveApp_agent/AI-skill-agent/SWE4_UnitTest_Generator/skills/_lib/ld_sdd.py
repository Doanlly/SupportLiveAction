"""Parser of the SWE.3 SDD (Markdown, text tables only - TEXT_ONLY_OUTPUT_POLICY).

parse_sdd(path) -> dict with
  cover        : {title, project_code, version}
  units        : [unit]            (§2.2 Unit Summary merged with the §3.x unit sections)
  non_units    : [{element, reason, notes}]           (§2.3)
  sequences    : [T-SEQ]           (§4  "#### Sequence: <ID> - <name>" + message table)
  scenarios    : [{scenario_id, type, sequences}]     (§4 scenario tables: Main/Alternate/Edge/Exception)
  signals      : [{signal_id, name, type, range, unit, condition, description, parsed}]  (§5)
  mapping      : [{unit_id, unit_name, file, function, method_id}]                       (§6.2)

unit   : {unit_id, name, section, responsibility, refs, req_refs, in_summary, has_section,
          internal_state, algorithms, state_machines, methods}
method : {name, section, method_id, signature, type, description, return_type, return_values,
          pre, post, errors, inputs, outputs, req_refs}

Tables are found by their HEADER cells, never by position, so a re-numbered or slightly re-worded
SDD still parses.  The Method ID bullet may be "- Method ID: X" or "- ID: X".
"""
import re

from ld_common import (REQ_FIND_RE, UNIT_ID_RE, VERIFIES_RE, clean_cell, parse_md_tables, read)

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
NUMBER_RE = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+(.*)$")
LABELS = [("input", r"input"), ("output", r"output"), ("return", r"return"), ("callbacks", r"callbacks?"),
          ("pre", r"pre-?conditions?"), ("post", r"post-?conditions?"), ("errors", r"error handling")]
LABEL_RE = re.compile(r"^\s*[-*]\s*\*{0,2}(%s)\b" % "|".join("(?P<%s>%s)" % (k, v) for k, v in LABELS),
                      re.IGNORECASE)
BULLET_KV_RE = re.compile(r"^\s*[-*]\s*\*{0,2}([A-Za-z.\s]+?)\*{0,2}\s*:\s*(.*)$")


def _clean_value(v):
    v = v.strip()
    v = re.sub(r"^\*+|\*+$", "", v).strip()
    v = re.sub(r"^\[|\]$", "", v).strip()
    return v.strip("`").strip()


def _col(headers, *names):
    """Index of the first header containing one of the names (case-insensitive), else -1."""
    for i, h in enumerate(headers):
        hl = h.lower()
        if any(n in hl for n in names):
            return i
    return -1


def _cells(row, headers, mapping):
    out = {}
    for key, names in mapping.items():
        i = _col(headers, *names)
        out[key] = row[i] if 0 <= i < len(row) else ""
    return out


def _heads(lines):
    heads = []
    for idx, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if not m:
            continue
        raw = m.group(2)
        n = NUMBER_RE.match(raw)
        number, title = (n.group(1), n.group(2)) if n else ("", raw)
        title = re.sub(r"^\*+|\*+$", "", title.strip()).strip()
        heads.append({"line": idx, "level": len(m.group(1)), "number": number, "title": title})
    for i, h in enumerate(heads):
        h["end"] = heads[i + 1]["line"] if i + 1 < len(heads) else len(lines)
    return heads


def parse_range(text):
    """'87.5 .. 108.0' -> numeric; 'UP / DOWN' -> enum; anything else -> raw."""
    t = text.strip()
    m = re.match(r"^(-?\d+(?:\.\d+)?)\s*(?:\.\.|…|to|-{1,2}|~)\s*(-?\d+(?:\.\d+)?)$", t)
    if m:
        a, b = m.group(1), m.group(2)
        num = (lambda x: float(x) if "." in x else int(x))
        return {"kind": "numeric", "min": num(a), "max": num(b)}
    if "/" in t or "," in t:
        vals = [v.strip() for v in re.split(r"[/,]", t) if v.strip()]
        if len(vals) > 1:
            return {"kind": "enum", "values": vals}
    return {"kind": "raw", "text": t}


def _tables_in(lines, lo, hi):
    """Tables fully inside lines[lo:hi] with absolute start line numbers."""
    for start, headers, rows in parse_md_tables(lines[lo:hi]):
        yield lo + start, headers, rows


def _kv_bullets(lines, lo, hi):
    out = {}
    for ln in lines[lo:hi]:
        m = BULLET_KV_RE.match(ln)
        if m:
            key = re.sub(r"\s+", " ", m.group(1).strip().lower())
            out.setdefault(key, _clean_value(m.group(2)))
    return out


def _parse_method(lines, head):
    lo, hi = head["line"] + 1, head["end"]
    kv = _kv_bullets(lines, lo, hi)
    mid = kv.get("method id") or kv.get("id") or ""
    method = {"name": re.split(r"[\s(]", head["title"], maxsplit=1)[0], "section": head["number"],
              "method_id": mid, "signature": kv.get("signature", ""), "type": kv.get("type", ""),
              "description": kv.get("description", ""), "return_type": "", "return_values": [],
              "pre": [], "post": [], "errors": [], "inputs": [], "outputs": [], "callbacks": [],
              "req_refs": sorted(set(REQ_FIND_RE.findall("\n".join(lines[lo:hi]))))}
    labels = []
    for k in range(lo, hi):
        m = LABEL_RE.match(lines[k])
        if m:
            labels.append((k, next(name for name, _ in LABELS if m.group(name))))
    for start, headers, rows in _tables_in(lines, lo, hi):
        label = ""
        for k, name in labels:
            if k < start:
                label = name
        hl = [h.lower() for h in headers]
        if label == "return" or ("value" in hl and "description" in hl and "type" not in hl):
            if "value" in hl:
                for r in rows:
                    d = _cells(r, headers, {"value": ("value",), "description": ("description",)})
                    method["return_values"].append(d)
            elif "type" in hl:
                for r in rows:
                    method["return_type"] = _cells(r, headers, {"t": ("type",)})["t"]
        elif label == "pre":
            method["pre"] += [r[-1] for r in rows if r]
        elif label == "post":
            method["post"] += [r[-1] for r in rows if r]
        elif label == "errors" or "error code" in hl:
            for r in rows:
                method["errors"].append(_cells(r, headers, {
                    "code": ("error code", "code"), "when": ("when",), "behavior": ("system behavior", "behavior"),
                    "caller": ("caller",)}))
        elif label == "input":
            method["inputs"] += [_cells(r, headers, {"name": ("input",), "signal_id": ("signal",),
                                                     "description": ("description",)}) for r in rows]
        elif label == "output":
            method["outputs"] += [_cells(r, headers, {"name": ("output",), "signal_id": ("signal",),
                                                      "description": ("description",)}) for r in rows]
        elif label == "callbacks":
            method["callbacks"] += [_cells(r, headers, {"name": ("callback",), "inputs": ("inputs",),
                                                        "description": ("description",),
                                                        "condition": ("invocation", "condition")}) for r in rows]
    return method


def _nearest(heads, line, pattern):
    """Nearest preceding heading whose title matches pattern, else None."""
    best = None
    for h in heads:
        if h["line"] < line and re.search(pattern, h["title"], re.IGNORECASE):
            best = h
    return best


def _initial_final(lines, start):
    """'Initial: X · Final: A, B' line just above a table (within 6 lines)."""
    for k in range(start - 1, max(start - 7, -1), -1):
        m = re.match(r"^\s*\**Initial\**\s*:\s*(.*)$", lines[k], re.IGNORECASE)
        if m:
            txt = m.group(1)
            fin = re.search(r"Final\**\s*:\s*(.*)$", txt, re.IGNORECASE)
            ini = re.split(r"[·|]|Final", txt)[0]
            return _clean_value(ini), [_clean_value(x) for x in (fin.group(1).split(",") if fin else []) if x.strip()]
    return "", []


def parse_sdd(path, unit_chapter="3"):
    text = read(path)
    lines = text.splitlines()
    heads = _heads(lines)
    doc = {"path": str(path), "cover": {}, "units": [], "non_units": [], "sequences": [], "scenarios": [],
           "signals": [], "mapping": []}

    # ---- cover (text before the first heading)
    first = heads[0]["line"] if heads else len(lines)
    cover = "\n".join(lines[:first])
    pc = re.search(r"Project Code\s*:?\s*\**\s*([A-Za-z0-9_]+)", cover)
    ver = re.search(r"\|\s*Version\s*\|\s*([^|]+?)\s*\|", cover)
    doc["cover"] = {"title": next((l.strip() for l in lines[:first] if l.strip()), ""),
                    "project_code": pc.group(1) if pc else "", "version": ver.group(1).strip() if ver else ""}

    # ---- §2.2 unit summary / §2.3 non-unit elements: by table header
    summary = {}
    for start, headers, rows in _tables_in(lines, 0, len(lines)):
        hl = [h.lower() for h in headers]
        if any("unit id" in h for h in hl) and any(h in ("unit name", "unit") or h.startswith("unit name") for h in hl) \
                and not any("source file" in h for h in hl):
            idc = _col(headers, "unit id")
            nmc = _col(headers, "unit name")
            for r in rows:
                if len(r) <= max(idc, nmc) or not r[idc]:
                    continue
                refs = {headers[i]: r[i] for i in range(min(len(r), len(headers))) if "reference" in headers[i].lower()}
                summary[r[nmc]] = {"unit_id": r[idc], "responsibility": r[_col(headers, "responsib")]
                                   if _col(headers, "responsib") >= 0 else "", "refs": refs}
        elif any("element name" in h for h in hl):
            doc["non_units"] += [_cells(r, headers, {"element": ("element name",), "reason": ("reason",),
                                                     "notes": ("notes",)}) for r in rows]

    # ---- §3.x unit sections
    unit_heads = [h for h in heads if h["level"] == 2 and re.fullmatch(r"%s\.\d+" % re.escape(unit_chapter), h["number"])]
    sections = {}
    for uh in unit_heads:
        name = re.split(r"[\s(]", uh["title"].strip("[]"), maxsplit=1)[0]
        lo = uh["line"] + 1
        hi = next((h["line"] for h in heads if h["line"] > uh["line"] and h["level"] <= 2), len(lines))
        kv = _kv_bullets(lines, lo, min(hi, lo + 12))
        unit = {"unit_id": kv.get("unit id", ""), "name": name, "section": uh["number"], "responsibility": "",
                "refs": {}, "req_refs": [], "in_summary": name in summary, "has_section": True,
                "internal_state": [], "algorithms": [], "state_machines": [], "methods": [], "kv": kv}
        sub = [h for h in heads if uh["line"] < h["line"] < hi]
        for h in sub:
            t = h["title"].lower()
            if h["level"] == 3 and "internal state" in t:
                for _, headers, rows in _tables_in(lines, h["line"] + 1, h["end"]):
                    unit["internal_state"] += [_cells(r, headers, {"attribute": ("attribute",), "type": ("type",),
                                                                   "initial": ("initial",), "description": ("description",)})
                                               for r in rows]
            elif h["level"] == 3 and "algorithm" in t:
                for _, headers, rows in _tables_in(lines, h["line"] + 1, h["end"]):
                    if _col(headers, "algorithm name") >= 0:
                        unit["algorithms"] += [_cells(r, headers, {"name": ("algorithm name",), "purpose": ("purpose",),
                                                                   "steps": ("description", "key steps"),
                                                                   "methods": ("used by",)}) for r in rows]
            elif h["level"] == 3 and "interface specification" in t:
                stop = next((x["line"] for x in sub if x["line"] > h["line"] and x["level"] <= 3), hi)
                unit["methods"] = [_parse_method(lines, m) for m in sub
                                   if m["level"] == 4 and h["line"] < m["line"] < stop]
        # T-STM tables anywhere in the unit section
        for start, headers, rows in _tables_in(lines, lo, hi):
            hl = [x.lower() for x in headers]
            if any("from state" in x for x in hl) and any("to state" in x for x in hl):
                sm = _nearest(heads, start, r"state machine")
                ini, fin = _initial_final(lines, start)
                unit["state_machines"].append({
                    "id": re.sub(r"^.*?State Machine\s*:\s*", "", sm["title"]).split("—")[0].split(" - ")[0].strip() if sm else "",
                    "initial": ini, "final": fin,
                    "transitions": [_cells(r, headers, {"no": ("#",), "from": ("from state",), "event": ("event", "trigger"),
                                                        "guard": ("guard",), "to": ("to state",),
                                                        "action": ("action", "output"), "note": ("ghi chú", "note")})
                                    for r in rows]})
        blob = "\n".join(lines[lo:hi])
        unit["req_refs"] = sorted(set(REQ_FIND_RE.findall(blob)))
        sections[name] = unit

    # ---- merge §2.2 summary with §3.x sections
    for name, s in summary.items():
        u = sections.get(name)
        if u is None:
            u = {"unit_id": s["unit_id"], "name": name, "section": "", "responsibility": s["responsibility"],
                 "refs": s["refs"], "req_refs": sorted(set(REQ_FIND_RE.findall(" ".join(s["refs"].values())))),
                 "in_summary": True, "has_section": False, "internal_state": [], "algorithms": [],
                 "state_machines": [], "methods": [], "kv": {}}
            doc["units"].append(u)
            continue
        u["unit_id"] = u["unit_id"] or s["unit_id"]
        u["responsibility"], u["refs"] = s["responsibility"], s["refs"]
        u["req_refs"] = sorted(set(u["req_refs"]) | set(REQ_FIND_RE.findall(" ".join(s["refs"].values()))))
    for name, u in sections.items():
        doc["units"].append(u)
    doc["units"].sort(key=lambda u: (u["section"] == "", [int(x) for x in re.findall(r"\d+", u["section"])] or [999]))

    # ---- §4 sequences + scenarios, §5 signals, §6.2 mapping
    for start, headers, rows in _tables_in(lines, 0, len(lines)):
        hl = [h.lower() for h in headers]
        if any(h == "from" for h in hl) and any(h == "to" for h in hl) and any("message" in h for h in hl):
            h = _nearest(heads, start, r"Sequence\s*:")
            m = re.match(r"Sequence\s*:\s*([\w.\-]+)\s*[—\-–]*\s*(.*?)\s*(?:\(Scenario\s*:\s*([\w.\-]+)\))?\s*$",
                         h["title"], re.IGNORECASE) if h else None
            parts = ""
            for k in range(start - 1, max(start - 6, -1), -1):
                if lines[k].lstrip().lower().startswith("participants"):
                    parts = lines[k].split(":", 1)[1].strip()
                    break
            msgs = [_cells(r, headers, {"no": ("#",), "from": ("from",), "to": ("to",), "message": ("message",),
                                        "args": ("args",), "kind": ("kind",), "fragment": ("fragment",),
                                        "note": ("note",)}) for r in rows]
            doc["sequences"].append({"id": m.group(1) if m else "", "name": (m.group(2) if m else "").strip(),
                                     "scenario": (m.group(3) or "") if m else "", "participants": parts,
                                     "messages": msgs})
        elif any("scenario id" in x for x in hl):
            h = _nearest(heads, start, r"Main|Alternate|Edge|Exception")
            typ = next((t for t in ("Main", "Alternate", "Edge", "Exception")
                        if h and t.lower() in h["title"].lower()), "")
            for r in rows:
                d = _cells(r, headers, {"scenario_id": ("scenario id",), "seq2": ("swe2", "sad"), "seq3": ("swe3", "sdd")})
                doc["scenarios"].append({"scenario_id": d["scenario_id"], "type": typ,
                                         "sequences": [x for x in (d["seq2"], d["seq3"]) if x]})
        elif any("signal id" in x for x in hl) and any(x == "range" for x in hl) and any(x == "name" for x in hl):
            for r in rows:
                d = _cells(r, headers, {"signal_id": ("signal id",), "name": ("name",), "type": ("type",),
                                        "range": ("range",), "unit": ("unit",), "condition": ("condition",),
                                        "description": ("description",)})
                d["parsed"] = parse_range(d["range"])
                doc["signals"].append(d)
        elif any("source file" in x for x in hl) and any("method id" in x for x in hl):
            doc["mapping"] += [_cells(r, headers, {"unit_id": ("unit id",), "unit_name": ("unit name",),
                                                   "file": ("source file",), "function": ("function", "method name"),
                                                   "method_id": ("method id",)}) for r in rows]
    return doc


def check_sdd(doc):
    """Sanity findings (list of strings) - used by sdd_parse.py --check."""
    out = []
    ids = {}
    for u in doc["units"]:
        if not UNIT_ID_RE.match(u["unit_id"] or ""):
            out.append("unit %s: Unit ID %r is not <PREFIX>_UT_nnn" % (u["name"], u["unit_id"]))
        if u["unit_id"] in ids:
            out.append("duplicate Unit ID %s (%s, %s)" % (u["unit_id"], ids[u["unit_id"]], u["name"]))
        ids[u["unit_id"]] = u["name"]
        if not u["has_section"]:
            out.append("unit %s is in the §2.2 summary but has no §3.x section" % u["name"])
        if not u["in_summary"]:
            out.append("unit %s has a §3.x section but is missing from the §2.2 summary" % u["name"])
        if not u["req_refs"]:
            out.append("unit %s cites no SRS ID (FR-/BR-/AC-/NFR-) - traceability tags will be empty" % u["name"])
        for m in u["methods"]:
            if not VERIFIES_RE.match(m["method_id"] or ""):
                out.append("method %s.%s: Method ID %r missing/invalid" % (u["name"], m["name"], m["method_id"]))
            elif not m["method_id"].startswith(u["unit_id"] + "_MT_"):
                out.append("method %s.%s: Method ID %s does not extend Unit ID %s"
                           % (u["name"], m["name"], m["method_id"], u["unit_id"]))
            if not (m["return_values"] or m["post"] or m["errors"]):
                out.append("method %s.%s: no Return value / Post-conditions / Error handling rows - "
                           "no Requirements-Analysis rows can be derived" % (u["name"], m["name"]))
    return out
