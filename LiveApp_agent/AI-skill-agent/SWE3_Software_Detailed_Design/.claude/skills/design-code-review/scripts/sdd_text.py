"""Shared text parser for the LiveApp SWE.3 SDD (stdlib only).

Identical copies live in dynamic-design/scripts, finalize-design/scripts,
code-construct/scripts and design-code-review/scripts - edit all four together.

Parses the Markdown SDD (docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md):
front-matter, section 2.2/2.3 tables, section 3 unit specs, section 4 T-SEQ blocks,
T-CLS / T-STM blocks and the section 6.2 mapping table.
"""

import re
import sys
from pathlib import Path

ENC = "utf-8"
DASHES = ("—", "-", "–", "")

TYPE_TOKEN_TO_SEQ = {"MAIN": "Main", "ALTERNATE": "Alt", "ALT": "Alt", "EDGE": "Edge", "EXCEPTION": "Exc"}
SUBSECTION_TO_SEQ = {"Main": "Main", "Alternate": "Alt", "Edge": "Edge", "Exception": "Exc"}
SCENARIO_RE = re.compile(r"[A-Za-z0-9_]+?_SC_(MAIN|ALTERNATE|ALT|EDGE|EXCEPTION)_\d{3}")
SEQ_ID_RE = re.compile(r"^SEQ_(?P<uc>.+)_(?P<type>Main|Alt|Edge|Exc)_(?P<flow>[A-Z][A-Za-z0-9]*)_DD$")
UNIT_ID_RE = re.compile(r"^[A-Z0-9]+(?:_[A-Z0-9]+)*_UT_\d{3}$")
METHOD_ID_RE = re.compile(r"^[A-Z0-9]+(?:_[A-Z0-9]+)*_UT_\d{3}_MT_\d{3}$")
SIGNAL_ID_RE = re.compile(r"^SIG_[A-Za-z0-9]+_\d{3}$")
TEMPLATE_GUIDE_RE = re.compile(r"^\s*\*\[.*", re.DOTALL)


def setup_stdout():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def read_text(path):
    return Path(path).read_text(encoding=ENC, errors="replace")


def line_no(text, pos):
    return text.count("\n", 0, pos) + 1


# ---------------------------------------------------------------- reporting
class Reporter:
    def __init__(self):
        self.items = []

    def add(self, level, msg):
        self.items.append((level, msg))

    def fail(self, msg):
        self.add("FAIL", msg)

    def warn(self, msg):
        self.add("WARN", msg)

    def ok(self, msg):
        self.add("OK", msg)

    def finish(self, title):
        fails = [m for lv, m in self.items if lv == "FAIL"]
        warns = [m for lv, m in self.items if lv == "WARN"]
        for lv, m in self.items:
            print(f"[{lv}] {m}")
        print(f"\n{title}: {len(fails)} FAIL, {len(warns)} WARN")
        return 1 if fails else 0


# ---------------------------------------------------------------- root / paths
def find_root(root_arg, component):
    if root_arg:
        return Path(root_arg).resolve()
    cur = Path.cwd().resolve()
    for _ in range(5):
        if (cur / "docs" / "SWE.3" / component).exists():
            return cur
        if cur.parent == cur:
            break
        cur = cur.parent
    return Path.cwd().resolve()


def sdd_path(root, component):
    return Path(root) / "docs" / "SWE.3" / component / f"LD_SWE3_SDD_{component}.md"


# ---------------------------------------------------------------- front-matter
def parse_front_matter(text):
    fm = {}
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.DOTALL)
    if not m:
        return fm
    cur_key = None
    for raw in m.group(1).splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        line = re.sub(r"\s+#.*$", "", raw.rstrip())
        indent = len(line) - len(line.lstrip())
        kv = re.match(r"^\s*(\"[^\"]+\"|'[^']+'|[A-Za-z0-9_.\- ]+?):\s*(.*)$", line)
        if not kv:
            continue
        key = kv.group(1).strip().strip("\"'")
        val = kv.group(2).strip().strip("\"'")
        if indent == 0:
            cur_key = key
            if val in ("", "{}"):
                fm[key] = {}
            elif val.lower() == "null":
                fm[key] = None
            else:
                fm[key] = val
        elif cur_key is not None:
            if not isinstance(fm.get(cur_key), dict):
                fm[cur_key] = {}
            fm[cur_key][key] = val
    return fm


# ---------------------------------------------------------------- slicing
def section_slice(text, start_pat, end_pat=None):
    s = re.search(start_pat, text, re.MULTILINE)
    if not s:
        return ""
    if end_pat is None:
        return text[s.end():]
    e = re.search(end_pat, text[s.end():], re.MULTILINE)
    return text[s.end(): s.end() + e.start()] if e else text[s.end():]


def strip_front_matter(text):
    return re.sub(r"^---\r?\n.*?\r?\n---\r?\n", "", text, count=1, flags=re.DOTALL)


# ---------------------------------------------------------------- tables
def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def is_separator(cells):
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells if c != "") and any(cells)


def clean(cell):
    return cell.strip().strip("*").strip("`").strip().strip("*").strip()


def iter_tables(text):
    """Yield (start_line_idx, header_cells, rows) for every pipe table in text (rows exclude separator)."""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and lines[i + 1].lstrip().startswith("|"):
            head = split_row(lines[i])
            sep = split_row(lines[i + 1])
            if is_separator(sep):
                rows = []
                j = i + 2
                while j < len(lines) and lines[j].lstrip().startswith("|"):
                    rows.append(split_row(lines[j]))
                    j += 1
                yield i, head, rows
                i = j
                continue
        i += 1


def norm_header(cells):
    return [re.sub(r"[\s*`]+", " ", c).strip().lower() for c in cells]


# ---------------------------------------------------------------- SDD sections
def parse_units(sdd):
    """Section 2.2 -> list of dict(id, name, resp, swe2, ucs)."""
    sec = section_slice(sdd, r"^## 2\.2 ", r"^## 2\.3 ")
    units = []
    for _, _, rows in iter_tables(sec):
        for cells in rows:
            if len(cells) >= 6 and re.match(r"^\*?\d+\*?$", cells[0].strip()):
                ucs = [clean(u) for u in re.split(r"[,;]", cells[5]) if clean(u)]
                units.append({"id": clean(cells[1]), "name": clean(cells[2]), "resp": clean(cells[3]),
                              "swe2": clean(cells[4]), "ucs": ucs})
    return units


def parse_non_units(sdd):
    """Section 2.3 -> list of dict(name, stereotype, reason, notes)."""
    sec = section_slice(sdd, r"^## 2\.3 ", r"^# 3 ")
    items = []
    for _, _, rows in iter_tables(sec):
        for cells in rows:
            if len(cells) >= 5 and re.match(r"^\*?\d+\*?$", cells[0].strip()):
                items.append({"name": clean(cells[1]), "stereotype": clean(cells[2]),
                              "reason": clean(cells[3]), "notes": clean(cells[4])})
    return items


_SIG_NAME_RE = re.compile(r"\bfun\s+(?:<[^>]*>\s*)?(?:[\w.<>?,\s]+\.)?(\w+)\s*\(")
_PROP_NAME_RE = re.compile(r"\b(?:val|var)\s+(\w+)\s*:")


def method_name_from_signature(sig):
    m = _SIG_NAME_RE.search(sig)
    if m:
        return m.group(1)
    m = _PROP_NAME_RE.search(sig)
    return m.group(1) if m else None


def _field(block, label):
    m = re.search(r"^[-*]\s*" + re.escape(label) + r"\s*:\s*(.+?)\s*$", block, re.MULTILINE)
    return clean(m.group(1)) if m else ""


def parse_unit_specs(sdd):
    """Section 3 -> list of dict(heading, unit_id, name, ucs, methods, repo_methods, sm_text, text)."""
    sec = section_slice(sdd, r"^# 3 ", r"^# 4 ")
    parts = re.split(r"(?m)^(?=## 3\.\d+ )", sec)
    specs = []
    for part in parts:
        h = re.match(r"## (3\.\d+) (.+)", part)
        if not h:
            continue
        unit_id = _field(part, "Unit ID")
        spec = {"num": h.group(1), "heading": clean(h.group(2)), "unit_id": unit_id, "text": part,
                "ucs": [clean(u) for u in re.split(r"[,;]", _field(part, "SWE.1 Reference")) if clean(u)],
                "methods": [], "repo_methods": [], "sm_text": "", "errors": {}}
        for mp in re.split(r"(?m)^(?=#### 3\.\d+\.6\.\d+ )", part):
            if not re.match(r"#### 3\.\d+\.6\.\d+ ", mp):
                continue
            mid = _field(mp, "Method ID")
            sig = _field(mp, "Signature")
            typ = _field(mp, "Type")
            name = method_name_from_signature(sig) or ""
            codes = []
            em = re.search(r"(?m)^- Error handling\s*$(.*?)(?=^- |\Z)", mp, re.DOTALL | re.IGNORECASE)
            if em:
                for _, _, rows in iter_tables(em.group(1)):
                    for cells in rows:
                        if cells and clean(cells[0]):
                            codes.append(clean(cells[0]))
            spec["methods"].append({"id": mid, "sig": sig, "name": name, "type": typ, "codes": codes})
        rm = re.search(r"(?m)^### 3\.\d+\.8 [^\n]*$(.*?)(?=^#{1,3} |\Z)", part, re.DOTALL)
        if rm:
            for _, _, rows in iter_tables(rm.group(1)):
                for cells in rows:
                    if len(cells) >= 3 and re.match(r"^\*?\d+\*?$", cells[0].strip()):
                        spec["repo_methods"].append({"repo": clean(cells[1]), "method": clean(cells[2]),
                                                     "name": method_name_from_signature(clean(cells[2])) or
                                                     (re.match(r"(\w+)", clean(cells[2])) or [None, ""])[1]})
        sm = re.search(r"(?m)^### 3\.\d+\.7 [^\n]*$(.*?)(?=^### 3\.\d+\.8 |^## 3\.|\Z)", part, re.DOTALL)
        if sm:
            spec["sm_text"] = sm.group(1)
        specs.append(spec)
    return specs


# ---------------------------------------------------------------- T-SEQ
TSEQ_HEAD_RE = re.compile(r"^####\s+Sequence:\s*(\S+)\s+—\s*(.*?)\s*\(Scenario:\s*([^)]+?)\s*\)\s*$")
TSEQ_COLS = ["#", "from", "to", "message (interface.method)", "args → return", "kind", "fragment", "note"]
VALID_KINDS = {"sync", "async", "return", "self", "create", "destroy"}
FRAG_RE = re.compile(r"^(alt|else|opt|loop|par|break|end|ref)\b\s*(?:\[(.*)\])?\s*$", re.IGNORECASE)


def parse_tseq_blocks(text):
    """Return list of dict(seq_id, title, scenario, line, participants, rows, errors)."""
    lines = text.splitlines()
    blocks = []
    i = 0
    while i < len(lines):
        m = TSEQ_HEAD_RE.match(lines[i].strip())
        if not m:
            if re.match(r"^####\s+Sequence:", lines[i].strip()):
                blocks.append({"seq_id": "?", "title": lines[i], "scenario": "", "line": i + 1, "participants": [],
                               "rows": [], "errors": ["malformed T-SEQ heading (expected: "
                                                      "`#### Sequence: <SEQ_ID> — <name>   (Scenario: <SC_ID>)`)"],
                               "text": lines[i]})
            i += 1
            continue
        blk = {"seq_id": m.group(1), "title": m.group(2), "scenario": m.group(3), "line": i + 1,
               "participants": [], "rows": [], "errors": [], "text": ""}
        j = i + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        if j < len(lines) and lines[j].strip().startswith("Participants:"):
            plist = lines[j].strip()[len("Participants:"):]
            for part in re.split(r"\s+·\s+|\s*·\s*", plist.strip()):
                part = part.strip()
                if not part:
                    continue
                pm = re.match(r"^P(\d+)\s*=\s*(.+?)(\[ext\])?\s*$", part)
                if pm:
                    blk["participants"].append({"pid": pm.group(1), "name": pm.group(2).strip(), "ext": bool(pm.group(3))})
                else:
                    blk["errors"].append(f"bad participant entry `{part}` (expected `P<n>=<Name>` or `P<n>=<Name>[ext]`)")
            j += 1
        else:
            blk["errors"].append("missing `Participants:` line directly under the heading")
        guard = 0
        while j < len(lines) and not lines[j].lstrip().startswith("|") and guard < 4:
            if lines[j].strip() and not lines[j].strip().startswith(("Input States:", "Output States:")):
                break
            j += 1
            guard += 1
        if j < len(lines) and lines[j].lstrip().startswith("|"):
            head = split_row(lines[j])
            if [re.sub(r"\s+", " ", h).strip().lower() for h in head] != TSEQ_COLS:
                blk["errors"].append("T-SEQ header must be exactly: | # | From | To | Message (Interface.method) | "
                                     "Args → Return | Kind | Fragment | Note |")
            k = j + 1
            if k < len(lines) and is_separator(split_row(lines[k])):
                k += 1
            while k < len(lines) and lines[k].lstrip().startswith("|"):
                cells = split_row(lines[k])
                if len(cells) != 8:
                    blk["errors"].append(f"line {k + 1}: expected 8 columns, found {len(cells)}")
                else:
                    blk["rows"].append({"n": cells[0].strip(), "from": clean(cells[1]), "to": clean(cells[2]),
                                        "msg": cells[3].strip(), "args": cells[4].strip(), "kind": clean(cells[5]).lower(),
                                        "frag": cells[6].strip(), "note": cells[7].strip(), "line": k + 1})
                k += 1
            blk["text"] = "\n".join(lines[i:k])
            i = k
        else:
            blk["errors"].append("missing T-SEQ table")
            blk["text"] = lines[i]
            i = j
        blocks.append(blk)
    return blocks


def message_method(msg):
    """Method/Flow name from a T-SEQ message cell, or None for prose (tap "...", speak "...")."""
    m = re.match(r"^\s*(?:[A-Za-z_][\w]*\.)*(\w+)\s*\(", msg)
    return m.group(1) if m else None


# ---------------------------------------------------------------- T-CLS / T-STM
def parse_tcls(text):
    """Return dict(id, line, classes, members, rels, errors) for the first T-CLS block, or None."""
    m = re.search(r"(?m)^####\s+Class Overview:\s*(CO_\S+)\s*(.*)$", text)
    if not m:
        return None
    res = {"id": m.group(1), "line": line_no(text, m.start()), "classes": [], "members": [], "rels": [], "errors": []}
    tail = text[m.end():]
    nxt = re.search(r"(?m)^#{1,4}\s", tail)
    tail = tail[: nxt.start()] if nxt else tail
    for _, head, rows in iter_tables(tail):
        h = norm_header(head)
        if h[:1] == ["class"] and "stereotype" in h:
            for c in rows:
                if len(c) >= 7:
                    res["classes"].append({"name": clean(c[0]), "package": clean(c[1]), "layer": clean(c[2]).lower(),
                                           "stereotype": clean(c[3]), "resp": clean(c[4]), "ext": clean(c[5]),
                                           "uses": clean(c[6])})
        elif h[:1] == ["class"] and "member" in h:
            for c in rows:
                if len(c) >= 6:
                    res["members"].append({"cls": clean(c[0]), "member": clean(c[1]), "kind": clean(c[2]).lower(),
                                           "sig": clean(c[3]), "vis": clean(c[4]), "ref": clean(c[5])})
        elif h and h[0].startswith("quan"):
            for c in rows:
                if len(c) >= 6:
                    res["rels"].append({"label": clean(c[0]), "from": clean(c[1]), "to": clean(c[2]),
                                        "kind": clean(c[3]).lower(), "mult": clean(c[4]), "note": clean(c[5])})
    return res


def parse_tstm_blocks(text):
    blocks = []
    for m in re.finditer(r"(?m)^####\s+State Machine:\s*(SM_\S+)\s*(?:—\s*(.*))?$", text):
        tail = text[m.end():]
        nxt = re.search(r"(?m)^#{1,4}\s", tail)
        tail = tail[: nxt.start()] if nxt else tail
        blk = {"id": m.group(1), "line": line_no(text, m.start()), "initial": "", "final": "", "rows": []}
        im = re.search(r"Initial:\s*(.*?)\s*·\s*Final:\s*(.*)", tail)
        if im:
            blk["initial"], blk["final"] = im.group(1).strip(), im.group(2).strip()
        for _, head, rows in iter_tables(tail):
            if len(head) >= 7:
                for c in rows:
                    if len(c) >= 7:
                        blk["rows"].append({"n": c[0].strip(), "from": clean(c[1]), "event": clean(c[2]), "guard": clean(c[3]),
                                            "to": clean(c[4]), "action": clean(c[5]), "note": clean(c[6])})
            break
        blocks.append(blk)
    return blocks


# ---------------------------------------------------------------- section 6.2
def parse_mapping(sdd):
    sec = section_slice(sdd, r"^## 6\.2 ", None)
    rows = []
    for _, head, trs in iter_tables(sec):
        if len(head) >= 5 and "unit id" in " ".join(norm_header(head)):
            for c in trs:
                if len(c) >= 5:
                    rows.append({"unit_id": clean(c[0]), "unit": clean(c[1]), "path": clean(c[2]).replace("\\", "/"),
                                 "func": clean(c[3]), "method_id": clean(c[4])})
    return rows


def template_guidance_lines(text):
    """Line numbers (1-based) of remaining template guidance lines `*[...]*`."""
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if s.startswith("*[") or re.match(r"^\[This section", s):
            out.append(n)
    return out


def forbidden_diagram_refs(text):
    """Return list of (line, what) for diagram artefacts that violate TEXT_ONLY_OUTPUT_POLICY."""
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        if re.search(r"!\[[^\]]*\]\([^)]*\)", line):
            out.append((n, "embedded image"))
        if re.search(r"```\s*(plantuml|mermaid|dot|uml)\b", line, re.IGNORECASE):
            out.append((n, "diagram code fence"))
        if re.search(r"\.(puml|png|svg|mmd|drawio)\b", line, re.IGNORECASE):
            out.append((n, "diagram file reference"))
    return out
