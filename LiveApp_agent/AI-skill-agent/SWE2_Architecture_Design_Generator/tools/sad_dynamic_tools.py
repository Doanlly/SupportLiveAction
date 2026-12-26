#!/usr/bin/env python3
"""sad_dynamic_tools.py — mechanical part of /sad-dynamic-review (no LLM tokens, stdlib only, no network).

DIAGRAM_MODE=text (default, the only mode implemented): sequences are the T-SEQ tables of the SAD
(`#### Sequence: <SEQ_ID> — <name>   (Scenario: <SC_ID>)`, format: rules/sad-text-format.md §5) and the
scenario matrices are the tables under `Scenario-Components mapping`. `.puml` sequences (the dormant
`DIAGRAM_MODE=puml`) are NOT parsed: `--mode puml` stops with an explicit message (TODO if ever re-enabled).

Subcommands
-----------
build       Build DD-01 … DD-04 (fact columns filled by script) and the compact per-UC packs.
              py -3 tools/sad_dynamic_tools.py build --sad <SAD> [--srs <SRS>] [--review <dir>] [--max-pack-kb 70]
            Defaults (layout of _COMMON/LIVEAPP_PROFILE.md §5): SRS = <SAD dir>/../SWE.1/LD_SWE1_<Function>_SRS.md,
            review = <SAD dir>/../REVIEW/<SAD_stem>.
            Reads  <review>/static/ DT-03 (03_mapping_extract.md), DT-08 (08_blocks.md), DT-12 (12_relations.md),
                   DT-13 (13_interface_check.md) and the latest <review>_static_review_*.md ("Dữ liệu:" lines).
            Static data is OPTIONAL. A missing table is derived from the SAD itself and the header of every DD file
            says so: DT-03 <- matrices of 3.1 (MAP-nnnn, one row per step x component cell); DT-08 <- Component ID of
            2.2; DT-12 <- rows of 2.3 (id `2.3#n`); DT-13 <- row n of 2.4 (id `IFC-nn`). Without a static report there
            are no "Finding static liên quan".
            Writes <review>/dynamic/01_scenario_coverage.md, 02_step_check.md, 03_state_chain.md,
                   04_sequence_check.md, _packs/pack_<n>.md, _packs/index.md
            DD-04 automatic checks (ARW-): matrix interface without a T-SEQ message (or the reverse; a message
            drawn only in a sequence reached through `ref` is not reported, the SEQ- ref cell lists it), `Args → Return`
            of a sync row vs the return type of 2.4, message interface missing in 2.4, From/To not in Participants,
            unbalanced / forbidden fragments (`opt`), Output State / Input States components of the matrix vs
            `Output:` notes / `Input States:` line of the T-SEQ.

extract-dt03
            Write DT-03 (static review table `03_mapping_extract.md`, one `MAP-nnnn` row per matrix step x component
            cell) mechanically from the matrices of 3.1, so that the static review does not need an LLM for it.
              py -3 tools/sad_dynamic_tools.py extract-dt03 --sad <SAD> [--review <dir>] [--out <file>]

merge-llm   Merge the LLM outputs (_parts/llm_<n>.md) into DD-01 (4 compare columns) and collect every
            anomaly line `- [SD-xx] …` into _parts/anomalies.md.
              py -3 tools/sad_dynamic_tools.py merge-llm --review <review>

conclude    Fill the conclusion columns of DD-01 … DD-04 from a rules JSON written by the main agent, then print
            the "Đã báo ở static review" lines.
              py -3 tools/sad_dynamic_tools.py conclude --review <review> --rules <review>/dynamic/_parts/conclusions.json

check-ids   Report abbreviated or unknown Scenario / Sequence / UC IDs in output files.
              py -3 tools/sad_dynamic_tools.py check-ids --sad <SAD> [--srs <SRS>] <files…>

Rules JSON for `conclude` (all keys optional):
{
  "dd02": [ {"finding": "F01", "text": "…", "h5": "Giống ở 4 scenario",
             "stp": ["STP-0016"], "map": ["MAP-0016"], "scenario": "<regex>",
             "component": "<regex>", "step": "<regex>", "interface": "<regex>", "action": "<regex>"} ],
  "dd01": [ {"scenario": "<regex>", "text": "…"} ],
  "dd03": [ {"scenario": "<regex>", "component": "<regex>", "state": "<regex>", "text": "…"} ],
  "seq":  { "SEQ-02": "…" },
  "arw":  { "ARW-001": "…" },
  "dd01_default": "Đủ (matrix + sequence)"
}
A dd02 rule matches a row when every given key matches (lists = exact IDs, others = regex search).
Matching rows get "<finding> (<text>)"; rows with static findings get "Đã báo static Fxx"; others get "Đúng".

Known gaps (documented, not silent): puml mode; `ref [SEQ_ID]` with step restriction is read from the Note
column ("Step 4", "Steps 3 to 6") of the ref row; sub-sequences of a `ref` are followed 2 levels deep.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from collections import OrderedDict, defaultdict

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:  # pragma: no cover - old / redirected streams
        pass

ID_TOKEN = re.compile(r"\b([A-Z][A-Za-z0-9]+)\.([a-z][A-Za-z0-9]*)\b")
ACTORS = {"user", "system", "admin"}
SEQ_HEAD = re.compile(r"^#{3,6}\s+Sequence:\s*(\S+)\s*(?:[—–]|-{1,2})?\s*(.*?)\s*(?:\(Scenario:\s*([^)]+?)\))?\s*$")
MATRIX_HEAD = re.compile(r"^#{3,7}\s+.*Scenario-Components mapping")
ANY_HEAD = re.compile(r"^#{1,7}\s")
TABLE_SEP = re.compile(r"^\|[-\s|:]+\|$")
REF_FRAG = re.compile(r"^ref\s*\[([^\]]*)\]")
FRAG_KW = re.compile(r"^(\w+)")
IF_LINE = re.compile(r"\*((?:Incoming |Outgoing )?Interface):\s*([^*]+?)\*", re.I)
STEP_RANGE = re.compile(r"\bSteps?\s+(\d+)(?:\s*(?:to|-|–|…|and)\s*(\d+))?", re.I)
INIT_RE = re.compile(r"(^INIT$|^EXIT$|_INIT_|_EXIT_)")


# ───────────────────────────────────────────────────────────── generic helpers
def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


CELL_SEP = re.compile(r"(?<!\\)\|")


def cells(line):
    """Cells of a markdown table row. An escaped pipe (\\|) belongs to the cell text and is returned as "|"."""
    s = line.rstrip("\n").strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return [c.strip().replace("\\|", "|") for c in CELL_SEP.split(s)]


def row(cs):
    return "| " + " | ".join(c.replace("|", "&#124;") if c else "—" for c in cs) + " |"


def table_rows(text, prefix):
    """Rows of a markdown table whose first cell starts with prefix (e.g. 'MAP-')."""
    return [cells(line) for line in text.split("\n") if line.startswith("| " + prefix)]


def clean(s, n=None):
    s = re.sub(r"\s*(<br\s*/?>|\\n)\s*", " / ", s or "")
    s = re.sub(r"\*", "", s).strip()
    if n and len(s) > n:
        s = s[:n].rsplit(" ", 1)[0] + " …"
    return s or "—"


def nz(x):
    return None if x is None or x.strip() in ("", "—", "-") else x.strip()


def is_actor(name):
    return (name or "").strip().lower() in ACTORS


def is_init(sid):
    return bool(sid) and bool(INIT_RE.search(sid))


def latest(pattern):
    files = sorted(glob.glob(pattern))
    return files[-1] if files else None


def sep(h):
    return "|" + "---|" * (h.count("|") - 1)


def rel_path(p):
    if not p:
        return "—"
    try:
        return os.path.relpath(p).replace("\\", "/")
    except ValueError:
        return p.replace("\\", "/")


# Full token `Class.method`, or a bare `method` right after a list separator (`/`, `;`, `,`),
# optionally prefixed by `In:` / `Out:` — the abbreviated form `A.x / y; Out: z` of a matrix cell.
LIST_TOKEN = re.compile(r"\b([A-Z][A-Za-z0-9]+)\.([a-z][A-Za-z0-9]*)\b"
                        r"|(?:(?<=/)|(?<=;)|(?<=,))\s*(?:(?:In|Out)\s*:\s*)?([a-z][A-Za-z0-9]*)\b(?![.:]|\s+:)")


def tokens(s, known=None):
    """`Class.method` tokens of a cell / message. With `known` (the keys of SAD 2.4) an abbreviated list item
    `A.x / y` also yields `A.y` when that key exists in 2.4, so free text never produces a fake interface."""
    if not s:
        return []
    if known is None:
        return ["%s.%s" % m for m in ID_TOKEN.findall(s)]
    out, last_cls = [], None
    for m in LIST_TOKEN.finditer(s):
        if m.group(1):
            last_cls = m.group(1)
            out.append("%s.%s" % (m.group(1), m.group(2)))
        elif last_cls:
            key = "%s.%s" % (last_cls, m.group(3))
            if key in known:
                out.append(key)
    return out


# ───────────────────────────────────────────────────────────── SRS parsing
def parse_srs(path):
    """{scenario_id: {line, uc, type, Status, Given, When, Then, 'Input Data.State', …, Dependency}}"""
    lines = read(path).split("\n")
    out = OrderedDict()
    cur = None
    sec = None
    kind = None
    for i, l in enumerate(lines, 1):
        h = re.match(r"^#{3,6}\s+[\d.]+\s+(Main|Alternate|Edge|Exception) Scenario", l)
        if h:
            kind = h.group(1)
        if not l.startswith("|"):
            continue
        c = cells(l)
        if len(c) < 3:
            continue
        f, sf, v = c[0], c[1], "|".join(c[2:])
        if f == "ID" and re.match(r"[A-Z][A-Za-z0-9_]*_SC_[A-Z]+_\d{3}$", v):
            t = re.search(r"_SC_([A-Z]+)_\d{3}$", v).group(1).capitalize()
            cur = {"line": i, "uc": re.sub(r"_SC_.*", "", v), "type": kind or t}
            out[v] = cur
            sec = None
            continue
        if cur is None or TABLE_SEP.match(l):
            continue
        if f:
            sec = f
        key = (sec or "") + ("." + sf if sf else "")
        cur[key] = clean(v)
    return out


# ───────────────────────────────────────────────────────────── SAD parsing (text mode)
def parse_participants(txt):
    out = OrderedDict()
    for k, part in enumerate(re.split(r"\s*[·•]\s*", txt), 1):
        part = part.strip()
        if not part:
            continue
        m = re.match(r"P(\d+)\s*=\s*(.+)$", part)
        out["P%s" % (m.group(1) if m else k)] = (m.group(2) if m else part).strip()
    return out


def split_states(txt):
    """`A = x; B = y` -> [(A, x), (B, y)] (a piece without "=" or `thread=` is not a state)."""
    out = []
    for piece in txt.split(";"):
        piece = piece.strip()
        if "=" not in piece or piece.lower().startswith("thread="):
            if out:
                break
            continue
        k, v = piece.split("=", 1)
        out.append((k.strip(), v.strip()))
    return out


def row_outputs(r):
    """[(component, state)] of the `Output:` marker in the Note of a T-SEQ row."""
    m = re.search(r"Output:\s*(.+)$", r["note"])
    return split_states(m.group(1)) if m else []


def top_of(r):
    m = re.match(r"\d+", r["no"] or "")
    return int(m.group(0)) if m else -1


def parse_tseq_block(lines, i, m):
    s = {"id": m.group(1), "name": (m.group(2) or "").strip(), "scenario": (m.group(3) or "").strip(),
         "line": i + 1, "parts": OrderedDict(), "rows": [], "input_states": "", "system_state": "", "bad": []}
    n = len(lines)
    j = i + 1
    while j < n and not ANY_HEAD.match(lines[j]) and not lines[j].startswith("---"):
        l = lines[j]
        if l.startswith("Participants:"):
            s["parts"] = parse_participants(l[len("Participants:"):])
        elif l.startswith("Input States:"):
            s["input_states"] = l[len("Input States:"):].strip()
        elif l.startswith("System State:"):
            s["system_state"] = l[len("System State:"):].strip()
        elif l.startswith("|") and not TABLE_SEP.match(l):
            c = cells(l)
            if c and c[0] == "#":
                pass
            elif len(c) == 8:
                s["rows"].append({"no": c[0], "line": j + 1, "frm": nz(c[1]), "to": nz(c[2]), "msg": nz(c[3]),
                                  "args": c[4], "kind": (nz(c[5]) or "").lower(), "frag": nz(c[6]),
                                  "note": nz(c[7]) or ""})
            else:
                s["bad"].append((j + 1, l.strip()[:60]))
        j += 1
    return s, j


def parse_sad(path):
    """-> (mats, seqs). mats: list of dict(id, seq, line, header, rows=[(line_no, cells)], placeholder).
    seqs: OrderedDict id -> T-SEQ dict (parts, rows, input_states, …)."""
    lines = read(path).split("\n")
    n = len(lines)
    seqs = OrderedDict()
    i = 0
    while i < n:
        m = SEQ_HEAD.match(lines[i])
        if m:
            s, i = parse_tseq_block(lines, i, m)
            seqs.setdefault(s["id"], s)
            continue
        i += 1
    mats = []
    heads = [k for k, l in enumerate(lines) if MATRIX_HEAD.match(l)]
    for h, i in enumerate(heads):
        j = i + 1
        while j < n and not ANY_HEAD.match(lines[j]):
            j += 1
        block = lines[i:j]
        sid = seq = None
        header = None
        trows = []
        for off, bl in enumerate(block):
            m = re.search(r"\*\*Scenario ID:\*\*\s*([A-Za-z][A-Za-z0-9_]*)", bl)
            if m and not sid:
                sid = m.group(1)
            m = re.search(r"\*\*Sequence (?:Diagram )?ID:\*\*\s*([A-Za-z][A-Za-z0-9_]*)", bl)
            if m and not seq:
                seq = m.group(1)
            m = re.search(r"<!--\s*MATRIX:\s*(\S+)\s*-->", bl)
            if m and not sid:
                sid = m.group(1)
            if bl.startswith("| Step |"):
                header = cells(bl)
            elif header and bl.startswith("|") and not TABLE_SEP.match(bl):
                trows.append((i + off + 1, cells(bl)))
        stop = heads[h + 1] if h + 1 < len(heads) else n
        if not seq:
            for k in range(j, stop):
                m = re.search(r"<!--\s*SEQUENCE:\s*(\S+)\s*-->", lines[k]) or \
                    re.search(r"\*\*Sequence (?:Diagram )?ID:\*\*\s*([A-Za-z][A-Za-z0-9_]*)", lines[k])
                if m:
                    seq = m.group(1)
                    break
        if not seq and sid:
            seq = next((s["id"] for s in seqs.values() if s["scenario"] == sid), None)
        if header:
            mats.append({"id": sid or seq, "seq": seq, "line": i + 1, "header": header, "rows": trows,
                         "placeholder": False})
        elif sid:
            mats.append({"id": sid, "seq": seq, "line": i + 1, "header": None, "rows": [], "placeholder": True})
    return mats, seqs


def parse_22(path):
    """SAD 2.2: OrderedDict name -> {id, layer, role}."""
    out = OrderedDict()
    cur = None
    in22 = in_rel = False
    for l in read(path).split("\n"):
        if re.match(r"^##\s+2\.2\b", l):
            in22 = True
            continue
        if in22 and re.match(r"^##\s+2\.3\b", l):
            break
        if not in22:
            continue
        m = re.match(r"^#{3,5}\s+2\.2\.1\.\d+\s+(.+?)\s*$", l)
        if m:
            cur = m.group(1)
            out[cur] = {"id": "—", "layer": "—", "role": "MAIN"}
            in_rel = False
            continue
        if re.match(r"^#{2,4}\s+2\.2\.2\b", l):
            in_rel, cur = True, None
            continue
        if cur and l.startswith("|"):
            c = cells(l)
            if len(c) >= 2 and c[0] == "Component ID":
                out[cur]["id"] = c[1]
            elif len(c) >= 2 and c[0] == "Layer":
                out[cur]["layer"] = c[1]
        elif in_rel and re.match(r"^\|\s*\d+\s*\|", l):
            c = cells(l)
            if len(c) >= 4:
                out[c[1]] = {"id": c[2], "layer": c[3], "role": "RELATED"}
    return out


def parse_23(path):
    """SAD 2.3: list of dict(no, line, src, dst, type)."""
    out, in23 = [], False
    for i, l in enumerate(read(path).split("\n"), 1):
        if re.match(r"^##\s+2\.3\b", l):
            in23 = True
            continue
        if in23 and re.match(r"^#{1,2}\s", l):
            break
        if in23 and re.match(r"^\|\s*\d+\s*\|", l):
            c = cells(l)
            if len(c) >= 4:
                out.append({"no": c[0], "line": i, "src": c[1], "dst": c[2], "type": c[3]})
    return out


def parse_24(path):
    """SAD 2.4: list of dict(no, line, spec, provider, consumer, origin, key, ret, suspend, callback)."""
    out, in24 = [], False
    for i, l in enumerate(read(path).split("\n"), 1):
        if re.match(r"^##\s+2\.4\b", l):
            in24 = True
            continue
        if in24 and re.match(r"^#{1,2}\s", l):
            break
        if in24 and re.match(r"^\|\s*\d+\s*\|", l):
            c = cells(l)
            if len(c) < 5:
                continue
            spec = c[2].strip("`")
            toks = tokens(spec)
            key = toks[0] if toks else None
            rets = re.findall(r"\)\s*:\s*(.+?)\s*$", spec)
            ret = rets[-1] if rets else None
            cls, meth = (key.split(".") if key else ("", ""))
            out.append({"no": c[0], "line": i, "spec": spec, "provider": c[3], "consumer": c[4],
                        "origin": c[6] if len(c) > 6 else "", "key": key, "ret": ret,
                        "suspend": spec.lstrip().startswith("suspend"),
                        "callback": meth.startswith("on") or "Listener" in cls or "Callback" in cls})
    return out


# ───────────────────────────────────────────────────────────── T-SEQ helpers
def norm_ret(r):
    r = re.sub(r"\s+", "", r or "")
    return "Unit" if r in ("", "—", "void", "Unit") else r


def row_return(r):
    """Return type written in `Args → Return` of a T-SEQ row (None when the cell has no arrow)."""
    a = r["args"]
    for arrow in ("→", "->"):
        if arrow in a:
            return a.split(arrow, 1)[1].strip()
    return None


def arrow_rows(s):
    """Message rows of a T-SEQ (From and To present), fragment-only rows excluded."""
    return [r for r in s["rows"] if r["frm"] and r["to"]]


def seq_refs(s):
    """[(row, [target ids])] of the `ref [ID]` fragments of a sequence."""
    out = []
    for r in s["rows"]:
        m = REF_FRAG.match(r["frag"] or "")
        if m:
            out.append((r, [x for x in re.split(r"[\s,;]+", m.group(1).strip()) if x]))
    return out


def ref_steps(r):
    m = STEP_RANGE.search(r["note"] or "")
    if not m:
        return None
    a = int(m.group(1))
    return set(range(a, int(m.group(2) or a) + 1))


def ref_summary(tp, steps=None):
    """What a `ref` target provides (DD1 / SD-G3): (end-state text, input-states text).
    End state = per component, the last `Output: <Component> = <state>` of the target. A ref that names steps
    (Note: "Step 4", "Steps 3 to 6") gets a summary of those top-level steps instead."""
    inp = tp["input_states"]
    if steps:
        sel = [r for r in tp["rows"] if top_of(r) in steps]
        body = [r["msg"] for r in sel if r["msg"] and r["kind"] != "return"][:4]
        body += ["%s = %s" % kv for r in sel for kv in row_outputs(r)][-2:]
        a, b = min(steps), max(steps)
        rng = "%d" % a if a == b else "%d–%d" % (a, b)
        return "chỉ tham chiếu Step %s: %s" % (rng, clean(" / ".join(body), 220) if body else "—"), inp
    last = OrderedDict()
    for r in tp["rows"]:
        for comp, val in row_outputs(r):
            last.pop(comp, None)
            last[comp] = val
    ends = ["%s = %s" % kv for kv in list(last.items())[-4:]]
    if not ends:
        return "không ghi trạng thái cuối (không có `Output:` trong Note)", inp
    return "kết thúc với: " + clean(" / ".join(ends), 220), inp


def ref_tokens(s, seqs, known, depth=2, steps=None, seen=None):
    """Interface tokens drawn in the sequences that the `ref`s of s point to (nested up to `depth`)."""
    seen = set() if seen is None else seen
    out = set()
    if depth <= 0:
        return out
    for r, ids in seq_refs(s):
        rs = ref_steps(r)
        if steps and rs and not (rs & steps):
            continue
        for tg in ids:
            tp = seqs.get(tg)
            key = (tg, frozenset(rs or ()))
            if not tp or key in seen:
                continue
            seen.add(key)
            for a in arrow_rows(tp):
                if a["kind"] in ("return", "self"):
                    continue
                if rs and top_of(a) not in rs:
                    continue
                out.update(tokens(a["msg"], known))
            out |= ref_tokens(tp, seqs, known, depth - 1, rs, seen)
    return out


def frag_summary(s):
    return "; ".join("%s (#%s)" % (r["frag"][:60], r["no"]) for r in s["rows"] if r["frag"] and not REF_FRAG.match(r["frag"]))


def frag_problems(s):
    """Fragment balance per rules/sad-text-format.md §5 rule 6."""
    stack, probs = [], []
    for r in s["rows"]:
        if not r["frag"]:
            continue
        m = FRAG_KW.match(r["frag"])
        kw = m.group(1) if m else ""
        if kw in ("alt", "loop", "par"):
            stack.append((kw, r))
        elif kw == "else":
            if not stack or stack[-1][0] not in ("alt", "par"):
                probs.append((r, "else ngoài alt/par"))
        elif kw == "end":
            if stack:
                stack.pop()
            else:
                probs.append((r, "end thừa"))
        elif kw == "opt":
            probs.append((r, "dùng opt (cấm, dùng alt)"))
        elif kw not in ("break", "ref"):
            probs.append((r, "fragment không hợp lệ: %s" % r["frag"][:30]))
    for kw, r in stack:
        probs.append((r, "%s không có end" % kw))
    return probs


# ───────────────────────────────────────────────────────────── static data (optional)
def load_static(review, static_dir):
    """Tables DT-03 / DT-08 / DT-12 / DT-13 of the static review (None when missing) + finding map."""
    notes = []

    def get(fn, prefix, label):
        p = os.path.join(static_dir, fn)
        if os.path.exists(p):
            rows = table_rows(read(p), prefix)
            notes.append("%s: %s (%d dòng)" % (label, rel_path(p), len(rows)))
            return rows
        return None

    dt03 = get("03_mapping_extract.md", "MAP-", "DT-03")
    blk = get("08_blocks.md", "BLK-", "DT-08")
    rel = get("12_relations.md", "REL-", "DT-12")
    ifc = get("13_interface_check.md", "IFC-", "DT-13")
    rep = latest(review + "_static_review_*.md")
    fmap = defaultdict(set)   # MAP-/IFC- id -> static findings
    if rep:
        cur = None
        for l in read(rep).split("\n"):
            m = re.match(r"^### (F\d\d)\b", l)
            if m:
                cur = m.group(1)
            if cur and l.startswith("Dữ liệu:"):
                for a, b in re.findall(r"MAP-(\d{4})\s*…\s*MAP-(\d{4})", l):
                    for k in range(int(a), int(b) + 1):
                        fmap["MAP-%04d" % k].add(cur)
                for x in re.findall(r"\b(?:MAP|IFC)-\d+\b", l):
                    fmap[x].add(cur)
    return {"dt03": dt03, "blk": blk, "rel": rel, "ifc": ifc, "fmap": fmap, "rep": rep, "notes": notes}


def split_cell(cell):
    """Matrix cell -> (action text, interface text)."""
    ifs = []
    for m in IF_LINE.finditer(cell):
        lab = m.group(1).lower()
        pre = "In: " if lab.startswith("incoming") else ("Out: " if lab.startswith("outgoing") else "")
        ifs.append(pre + m.group(2).strip())
    act = IF_LINE.sub("", cell)
    act = re.sub(r"^(?:\s*<br\s*/?>)+|(?:<br\s*/?>\s*)+$", "", act.strip())
    return clean(act), "; ".join(ifs) or "—"


def matrix_steps(m):
    """Yield (line, step_no, kind, cells) for the rows of a matrix; kind in step|cont|input|output."""
    step = None
    for ln, cs in m["rows"]:
        first = cs[0] if cs else ""
        mm = re.match(r"(\d+)\.", first)
        if mm:
            step = mm.group(1)
            yield ln, step, "step", cs
        elif "Input State" in first:
            yield ln, step, "input", cs
        elif "Output State" in first:
            yield ln, step, "output", cs
        else:
            yield ln, step, "cont", cs


def extract_map(mats, c22):
    """Derived DT-03: one MAP- row per matrix cell (step x component) that is not "—"."""
    out, k = [], 0
    for m in mats:
        if m["placeholder"]:
            continue
        comps = m["header"][1:]
        for ln, step, kind, cs in matrix_steps(m):
            if kind in ("input", "output") or step is None:
                continue
            for idx, comp in enumerate(comps, 1):
                cell = cs[idx] if idx < len(cs) else "—"
                if cell in ("—", ""):
                    continue
                act, itf = split_cell(cell)
                k += 1
                out.append(["MAP-%04d" % k, m["id"], step if kind == "step" else step + " ↳", comp,
                            (c22.get(comp) or {}).get("layer", "—"), itf, act, "—", "L%d" % ln])
    return out


def classify(comp, t, r):
    """(kind text, cause text, relation pair) of component `comp` using interface t (a 2.4 row r).
    Convention of 2.4: for an Android callback Provider = app component implementing the listener,
    Consumer = framework caller; for Flow / event interfaces the Provider publishes, the Consumer subscribes."""
    prov, cons, ret = r["provider"], r["consumer"], r["ret"] or ""
    flow = bool(re.match(r"(Mutable)?(Shared|State)?Flow\b|Channel\b", ret))
    if r["callback"]:
        if comp == cons:
            return "gọi callback %s → %s" % (t, prov), None, (cons, prov)
        if comp == prov:
            return "nhận callback từ %s" % cons, "callback %s từ %s" % (t, cons), (cons, prov)
    elif flow:
        if comp == prov:
            return "phát Flow/event → %s" % cons, None, (prov, cons)
        if comp == cons:
            return "thu Flow/event từ %s" % prov, "event %s từ %s" % (t, prov), (prov, cons)
    else:
        mode = "suspend" if r["suspend"] else "sync"
        if comp == cons:
            return "gọi → %s (%s)" % (prov, mode), None, (cons, prov)
        if comp == prov:
            return "nhận lời gọi từ %s" % cons, "lời gọi %s của %s" % (t, cons), (cons, prov)
    return "dùng %s" % t, None, None


# ───────────────────────────────────────────────────────────── build
def split_items(txt):
    parts = re.split(r"\s*<br\s*/?>\s*", txt)
    return [re.sub(r"^\d+\.\s*", "", x).strip() for x in parts if x.strip()]


def kv(item):
    if " = " in item:
        k, v = item.split(" = ", 1)
        return clean(k, 80), clean(v, 120)
    return clean(item, 80), "—"


def header_block(a, review, st, derived):
    return ("| Item | Value |\n|---|---|\n| SAD | %s |\n| SRS | %s |\n| Mode | DIAGRAM_MODE=text (T-SEQ trong SAD) |\n"
            "| Dữ liệu static | %s/static/ (report: %s) |\n| Bảng static có sẵn | %s |\n| Suy ra từ SAD (không có bảng static) | %s |\n"
            % (rel_path(a.sad), rel_path(a.srs), rel_path(review), rel_path(st["rep"]) if st["rep"] else "—",
               "; ".join(st["notes"]) or "—", "; ".join(derived) or "—"))


def build(a):
    review = a.review.rstrip("/\\")
    dyn = os.path.join(review, "dynamic")
    srs = parse_srs(a.srs)
    mats, seqs = parse_sad(a.sad)
    c22, r23, t24 = parse_22(a.sad), parse_23(a.sad), parse_24(a.sad)
    st = load_static(review, a.static or os.path.join(review, "static"))
    derived = []

    by_key = defaultdict(list)
    for r in t24:
        if r["key"]:
            by_key[r["key"]].append(r)

    # DT-03 / DT-08 / DT-12 / DT-13 (static tables, or derived from the SAD)
    dt03 = st["dt03"]
    if dt03 is None:
        dt03 = extract_map(mats, c22)
        derived.append("DT-03 ← ma trận 3.1 (%d dòng MAP-)" % len(dt03))
    blk = st["blk"]
    if blk is None:
        derived.append("DT-08 ← Component ID của 2.2")
    rels = ([(c[0], c[1], c[2], c[7] if len(c) > 7 else "") for c in st["rel"]] if st["rel"] is not None
            else [("2.3#%s" % r["no"], r["src"], r["dst"], r["type"]) for r in r23])
    if st["rel"] is None:
        derived.append("DT-12 ← 2.3 (id `2.3#n`, cột ST-B4 = Relationship Type)")
    ifc_by_no = {}
    if st["ifc"] is not None:
        for c in st["ifc"]:
            # Cell may read "13", "#13", "2.4 #13" or "2.4 #13 (L123)": take the number after "#", else a bare leading number
            m = re.search(r"#\s*(\d+)", c[1]) or re.match(r"\s*(\d+)\b(?!\.)", c[1])
            if m:
                ifc_by_no[m.group(1)] = c[0]
    else:
        derived.append("DT-13 ← dòng n của 2.4 (id `IFC-nn`)")

    def ifc_id(no):
        return ifc_by_no.get(no) or ("IFC-%02d" % int(no) if no.isdigit() and st["ifc"] is None else None)

    def blk_of(name):
        if blk is not None:
            for c in blk:
                if c[1] == name or c[1].startswith(name + " "):
                    return c[0]
            for c in blk:
                if name and name in c[1]:
                    return c[0]
            return None
        return (c22.get(name) or {}).get("id")

    def rel_of(x, y):
        for rid, f, t, cell in rels:
            if (f == x and t == y) or (f == y and t == x):
                return "%s / %s" % (rid, cell) if cell else rid
        return None

    fmap = st["fmap"]
    mat_by_id = OrderedDict((m["id"], m) for m in mats)
    rows_by_scn = OrderedDict()
    for c in dt03:
        rows_by_scn.setdefault(c[1], []).append(c)

    # output / input state lookup per matrix
    outstate, instate = {}, {}
    for m in mats:
        if m["placeholder"]:
            continue
        comps = m["header"][1:]
        for ln, step, kind, cs in matrix_steps(m):
            if kind not in ("input", "output"):
                continue
            for k, comp in enumerate(comps, 1):
                if k < len(cs) and cs[k] not in ("—", ""):
                    if kind == "input":
                        instate[(m["id"], comp)] = (ln, cs[k])
                    else:
                        outstate[(m["id"], comp, step)] = (ln, cs[k])

    hdr = header_block(a, review, st, derived)

    # ---- DD-02
    dd02 = []
    for c in dt03:
        mid, scn, step, comp, itf, act = c[0], c[1], c[2], c[3], c[5], c[6]
        stp = "STP-" + mid[4:]
        toks = tokens(itf, by_key)
        ifcs, ifc_lab, kinds, rl, cause = [], [], [], [], []
        for t in OrderedDict.fromkeys(toks):
            rs = by_key.get(t)
            if not rs:
                continue
            for r in rs:
                i = ifc_id(r["no"])
                if i and i not in ifcs:
                    ifcs.append(i)
                    ifc_lab.append("%s %s" % (i, t))
            kind, why, pair = classify(comp, t, rs[0])
            kinds.append(kind)
            if why:
                cause.append(why)
            rr = rel_of(*pair) if pair else None
            if rr and rr not in rl:
                rl.append(rr)
        if not toks:
            kinds.append("T.B.D" if "t.b.d" in itf.lower() else "nội bộ")
        if step == "1" and not cause:
            cause.append("trigger của scenario (step 1)")
        so = outstate.get((scn, comp, step.split(" ")[0]))
        sf = set(fmap.get(mid, set()))
        for i in ifcs:
            sf |= fmap.get(i, set())
        dd02.append([stp, scn, step, mid, comp, clean(act, 110), blk_of(comp) or "—", ", ".join(ifc_lab) or clean(itf, 50),
                     "; ".join(kinds) or "—", "; ".join(cause) or "—", "; ".join(rl) or "—",
                     clean(so[1], 90) if so else "—", "—", ", ".join(sorted(sf)) or "—", "—"])
    h02 = ("| ID | Scenario ID | Step (như SAD) | `MAP-` (DT-03) | Component | Việc | Owner kỳ vọng (`RSP-` / `BLK-` / Component ID) | "
           "Interface (`IFC-`) | Chiều / loại | Nhân quả (nhận gì từ step nào) | Quan hệ (`REL-` / `2.3#n`) / ô ST-B4 | "
           "State đổi (`STA-`) | Nhất quán với scenario khác (SD-H5) | Finding static liên quan | Kết luận F1 … F7 |")
    write(os.path.join(dyn, "02_step_check.md"),
          "# DD-02 — Kiểm tra step\n\n" + hdr + "\nSinh bởi tools/sad_dynamic_tools.py build: STP-nnnn = MAP-nnnn (DT-03); "
          "Owner = BLK- (DT-08) hoặc Component ID của 2.2; Interface = IFC- (dòng 2.4); Chiều / REL theo Provider / Consumer của 2.4 "
          "(callback Android: Provider = bên cài listener, Consumer = bên gọi) và DT-12 / 2.3; State đổi = ô Output State ngay sau step; "
          "Finding static = finding có MAP- / IFC- trong dòng \"Dữ liệu:\" của report static. Bất thường do LLM ghi ở _parts/anomalies.md.\n\n"
          + h02 + "\n" + sep(h02) + "\n" + "\n".join(row(r) for r in dd02) + "\n")

    # ---- DD-01
    srs_ids = list(srs.keys())
    init_ids = [m["id"] for m in mats if is_init(m["id"]) and m["id"] not in srs]
    other = [m["id"] for m in mats if m["id"] not in srs and not is_init(m["id"])]
    all_ids = init_ids + srs_ids + other
    dd01 = []
    for k, sid in enumerate(all_ids, 1):
        s, m = srs.get(sid), mat_by_id.get(sid)
        label = "INIT" if sid and re.search(r"(^INIT$|_INIT_)", sid) else ("EXIT" if is_init(sid) else sid)
        uc = s["uc"] if s else "—"
        typ = (s["type"] + (" — " + s["Status"] if s.get("Status") not in (None, "Draft") else "")) if s else \
              ("Initialization / Exit" if is_init(sid) else "Không có trong SRS")
        if not m:
            matrix = "Không có"
        elif m["placeholder"]:
            matrix = "Placeholder (L%d)" % m["line"]
        else:
            matrix = "%s (L%d)" % (m["id"], m["line"])
        sq = seqs.get(m["seq"]) if m and m["seq"] else None
        seq_id = m["seq"] if m and m["seq"] else "Không có"
        if m and m["seq"] and not sq:
            pos = "Placeholder / chưa có khối T-SEQ"
        elif sq:
            pos = "SAD L%d — %d message" % (sq["line"], len(arrow_rows(sq)))
        else:
            pos = "Không có"
        dd01.append(["SCN-%03d" % k, label, uc, typ, matrix, seq_id, pos, "—", "—", "—", "—", "—"])
    h01 = ("| ID | Scenario ID (SRS) | UC | Loại | Matrix 3.1 (Scenario ID + dòng SAD) | Sequence ID | T-SEQ (dòng SAD, số message) | "
           "Given ↔ Input State | When ↔ step 1 (component) | Then ↔ Output State cuối | Điều kiện được kiểm tra ở step | Kết luận |")
    write(os.path.join(dyn, "01_scenario_coverage.md"),
          "# DD-01 — Scenario coverage\n\n" + hdr + "\nSinh bởi tools/sad_dynamic_tools.py build; 4 cột so sánh do LLM ghi (merge-llm).\n\n" +
          h01 + "\n" + sep(h01) + "\n" + "\n".join(row(r) for r in dd01) + "\n")

    # ---- DD-03
    dd03 = []
    for m in mats:
        if m["placeholder"]:
            continue
        for comp in m["header"][1:]:
            items = OrderedDict()
            inp = instate.get((m["id"], comp))
            if inp:
                for it in split_items(inp[1]):
                    k, v = kv(it)
                    items.setdefault(k, ["—", "—", "—"])[0] = v
            for (sid, cp, stp), (ln, txt) in outstate.items():
                if sid == m["id"] and cp == comp:
                    for it in split_items(txt):
                        k, v = kv(it)
                        e = items.setdefault(k, ["—", "—", "—"])
                        e[1] = (e[1] + ", " if e[1] != "—" else "") + (stp or "—")
                        e[2] = v
            for k, (vi, stp, vo) in items.items():
                dd03.append([None, "INIT" if re.search(r"(^INIT$|_INIT_)", m["id"]) else m["id"], comp, k, vi, stp, vo, "—", "—", "—"])
    for k, r in enumerate(dd03, 1):
        r[0] = "STC-%03d" % k
    h03 = "| ID | Scenario ID | Component | State | Giá trị vào (Input State) | Step đổi | Giá trị ra (Output State) | Owner (`STA-`) | Lưu bền? | Kết luận |"
    write(os.path.join(dyn, "03_state_chain.md"),
          "# DD-03 — Chuỗi state\n\n" + hdr + "\nSinh bởi tools/sad_dynamic_tools.py build từ hàng Input State / Output State của các matrix.\n\n" +
          h03 + "\n" + sep(h03) + "\n" + "\n".join(row(r) for r in dd03) + "\n")

    # ---- DD-04
    seq_rows, auto = [], defaultdict(list)
    known_ids = set(seqs)

    def stp_of(scn, token):
        for c in rows_by_scn.get(scn, []):
            if token in tokens(c[5], by_key):
                return "STP-" + c[0][4:]
        return "—"

    for k, m in enumerate(mats, 1):
        sqid = "SEQ-%02d" % k
        s = seqs.get(m["seq"]) if m["seq"] else None
        if not s:
            seq_rows.append([sqid, m["seq"] or "—", "Placeholder / chưa có khối T-SEQ" if m["seq"] else "Không có", m["id"], "—", "—", "—", "—"])
            continue
        comps = m["header"][1:] if m["header"] else []
        names = [v for v in s["parts"].values()]
        real = [n for n in names if not is_actor(n)]
        extra = [n for n in real if n not in comps]
        miss = [c for c in comps if c not in names]
        no22 = [n for n in real if n not in c22]
        bits = []
        if comps:
            bits += ["thừa: " + ", ".join(extra)] if extra else []
            bits += ["thiếu: " + ", ".join(miss)] if miss else []
        bits += ["không có trong 2.2: " + ", ".join(no22)] if no22 else []
        part = "khớp" if not bits else "; ".join(bits)
        refs = []
        for r, ids in seq_refs(s):
            for t in ids:
                refs.append("%s (%s, #%s)" % (t, "tồn tại" if t in known_ids else "KHÔNG tồn tại", r["no"]))
            if not ids:
                refs.append("ref không có ID (#%s)" % r["no"])
        arrows = arrow_rows(s)
        seq_rows.append([sqid, s["id"], "SAD L%d — %d message" % (s["line"], len(arrows)), m["id"], part,
                         frag_summary(s) or "—", "; ".join(refs) or "—", "—"])
        if m["placeholder"]:
            continue
        # ---- automatic checks (ARW-)
        def add(r, ft, label, kind, token=None):
            auto[sqid].append({"row": r, "ft": ft, "label": label, "kind": kind,
                               "stp": stp_of(m["id"], token) if token else "—",
                               "rel": (rel_of(*ft.split(" → ")) or "—") if " → " in ft else "—"})
        for r in s["rows"]:
            for x in (r["frm"], r["to"]):
                if x and x not in names:
                    add(r, "%s → %s" % (r["frm"], r["to"]), (r["msg"] or "")[:90], "%s chưa khai báo ở Participants" % x)
        for r, why in frag_problems(s):
            add(r, "—", r["frag"], "fragment: " + why)
        mtoks = []
        for c in rows_by_scn.get(m["id"], []):
            for t in tokens(c[5], by_key):
                if t not in mtoks:
                    mtoks.append(t)
        ptoks = []
        for r in arrows:
            if r["kind"] not in ("return", "self"):
                for t in tokens(r["msg"], by_key):
                    if t not in ptoks:
                        ptoks.append(t)
        rtoks = ref_tokens(s, seqs, by_key) if seq_refs(s) else set()
        via_ref = []
        for t in mtoks:
            if t in ptoks:
                continue
            if t in rtoks:
                via_ref.append(t)
            else:
                auto[sqid].append({"row": None, "ft": "—", "label": "interface %s" % t,
                                   "kind": "có ở matrix, không có message trong T-SEQ", "stp": stp_of(m["id"], t), "rel": "—"})
        if via_ref:
            seq_rows[-1][6] += "; %d interface của matrix chỉ thể hiện qua ref: %s" % (len(via_ref), ", ".join(via_ref))
        for r in arrows:
            if r["kind"] in ("return", "self"):
                continue
            ft = "%s → %s" % (r["frm"], r["to"])
            tk = tokens(r["msg"], by_key)
            for t in tk:
                if t not in by_key:
                    add(r, ft, r["msg"][:90], "interface %s không có trong 2.4" % t)
                elif t not in mtoks:
                    add(r, ft, r["msg"][:90], "interface %s không có ở matrix" % t, t)
            if not tk and not (is_actor(r["frm"]) or is_actor(r["to"])) and r["kind"] in ("sync", "async", "create"):
                add(r, ft, r["msg"][:90], "message không có dạng Class.method (2.4)")
            tk = [t for t in tk if t in by_key]
            if r["kind"] == "sync" and tk:
                rec = by_key.get(tk[0])
                got = row_return(r)
                if rec and rec[0]["ret"] and got is not None and norm_ret(got) != norm_ret(rec[0]["ret"]):
                    add(r, ft, r["msg"][:60], "Args → Return `%s` ≠ 2.4 #%s `%s`" % (got, rec[0]["no"], rec[0]["ret"]), tk[0])
                elif rec and rec[0]["ret"] and norm_ret(rec[0]["ret"]) != "Unit" and got is None:
                    add(r, ft, r["msg"][:60], "sync thiếu kiểu trả về (2.4 #%s `%s`)" % (rec[0]["no"], rec[0]["ret"]), tk[0])
        # Output State / Input States consistency matrix <-> T-SEQ (components only)
        m_out = {cp for (sid, cp, _s) in outstate if sid == m["id"]}
        s_out = {comp for r in s["rows"] for comp, _v in row_outputs(r)}
        for cp in sorted(m_out - s_out):
            auto[sqid].append({"row": None, "ft": "—", "label": "Output State của %s" % cp,
                               "kind": "có ở matrix, không có `Output:` trong T-SEQ", "stp": "—", "rel": "—"})
        for cp in sorted(s_out - m_out):
            auto[sqid].append({"row": None, "ft": "—", "label": "Output: %s" % cp,
                               "kind": "có `Output:` ở T-SEQ, không có Output State ở matrix", "stp": "—", "rel": "—"})
        m_in = {cp for (sid, cp) in instate if sid == m["id"]}
        if m_in:
            s_in = {comp for comp, _v in split_states(s["input_states"])}
            for cp in sorted(m_in - s_in):
                auto[sqid].append({"row": None, "ft": "—", "label": "Input State của %s" % cp,
                                   "kind": "có ở matrix, không có trong `Input States:` của T-SEQ", "stp": "—", "rel": "—"})
            for cp in sorted(s_in - m_in):
                auto[sqid].append({"row": None, "ft": "—", "label": "Input States: %s" % cp,
                                   "kind": "có ở T-SEQ, không có Input State ở matrix", "stp": "—", "rel": "—"})
        for ln, txt in s["bad"]:
            auto[sqid].append({"row": None, "ft": "—", "label": "L%d %s" % (ln, txt), "kind": "dòng bảng không có đúng 8 cột",
                               "stp": "—", "rel": "—"})
    arw_rows, k = [], 0
    for sqid, lst in auto.items():
        for d in lst:
            k += 1
            no = "#%s (L%d)" % (d["row"]["no"], d["row"]["line"]) if d["row"] else "—"
            arw_rows.append(["ARW-%03d" % k, sqid, no, d["ft"], clean(d["label"], 110), d["kind"], d["stp"], d["rel"], "—"])
    h04s = "| ID | Sequence ID | Vị trí T-SEQ | Matrix | Participant (khớp / thừa / thiếu) | Fragment | `ref` (tồn tại / tạo đúng điều kiện) | Kết luận |"
    h04a = "| ID | `SEQ-` | # (dòng SAD) | Từ → Đến | Label | Loại lệch | Step tương ứng (`STP-`) | `REL-` | Kết luận |"
    write(os.path.join(dyn, "04_sequence_check.md"),
          "# DD-04 — Kiểm tra sequence\n\n" + hdr + "\nSinh bởi tools/sad_dynamic_tools.py build. `ARW-` = lệch phát hiện tự động giữa matrix và T-SEQ "
          "(interface có ở matrix mà không có message / ngược lại, `Args → Return` ≠ 2.4, participant / fragment sai, Output / Input State lệch); "
          "lệch thứ tự / nhân quả / điều kiện của `ref` do LLM ghi ở _parts/anomalies.md.\n\n## Diagram (`SEQ-`)\n\n" + h04s + "\n" + sep(h04s) + "\n" +
          "\n".join(row(r) for r in seq_rows) + "\n\n## Message (`ARW-`)\n\n" + h04a + "\n" + sep(h04a) + "\n" +
          "\n".join(row(r) for r in arw_rows) + "\n")

    # ---- packs
    groups = OrderedDict()
    for sid in all_ids:
        uc = srs[sid]["uc"] if sid in srs else ("INIT_EXIT" if is_init(sid) else re.sub(r"_SC_.*", "", sid or "—"))
        groups.setdefault(uc, []).append(sid)
    seq_of = {r[3]: r[0] for r in seq_rows}
    texts = OrderedDict()
    for uc, sids in groups.items():
        texts[uc] = "\n".join(pack_scenario(sid, srs.get(sid), mat_by_id.get(sid), rows_by_scn.get(sid, []), seqs, seq_of.get(sid),
                                            dd01, auto.get(seq_of.get(sid), []), instate, outstate, by_key) for sid in sids)
    packs, cur, size, limit = [], [], 0, a.max_pack_kb * 1024
    for uc, t in texts.items():
        b = len(t.encode("utf-8"))
        if cur and size + b > limit:
            packs.append(cur)
            cur, size = [], 0
        cur.append(uc)
        size += b
    if cur:
        packs.append(cur)
    idx = ["# Packs", "", "| Pack | UC | Scenario | MAP- | KB |", "|---|---|---|---|---|"]
    for n, ucs in enumerate(packs, 1):
        body = "\n".join(texts[u] for u in ucs)
        write(os.path.join(dyn, "_packs", "pack_%d.md" % n),
              "# Pack %d — %s\n\nDữ liệu nén cho phân tích dynamic (SD-E / SD-F / SD-G). ID: STP-nnnn = MAP-nnnn của DT-03; "
              "SCN- / SEQ- / ARW- như DD-01 / DD-04.\n\n" % (n, ", ".join(ucs)) + body)
        nsc = sum(len(groups[u]) for u in ucs)
        nmap = sum(len(rows_by_scn.get(s, [])) for u in ucs for s in groups[u])
        idx.append("| pack_%d | %s | %d | %d | %d |" % (n, ", ".join(ucs), nsc, nmap, len(body.encode("utf-8")) // 1024))
    write(os.path.join(dyn, "_packs", "index.md"), "\n".join(idx) + "\n")
    print("DD-01 %d rows, DD-02 %d rows, DD-03 %d rows, DD-04 %d SEQ / %d ARW; packs: %d" %
          (len(dd01), len(dd02), len(dd03), len(seq_rows), len(arw_rows), len(packs)))
    print("static: " + ("; ".join(st["notes"]) or "không có bảng static") + (" | derived: " + "; ".join(derived) if derived else ""))
    print("\n".join(idx[4:]))


def pack_scenario(sid, s, m, mrows, seqs, seqid, dd01, autos, instate, outstate, by_key):
    label = "INIT" if sid and re.search(r"(^INIT$|_INIT_)", sid) else ("EXIT" if is_init(sid) else sid)
    scn = next((r[0] for r in dd01 if r[1] == label), "—")
    out = ["## %s — %s" % (scn, sid)]
    if s:
        out.append("SRS (L%d, %s, %s, Status %s)" % (s["line"], s["uc"], s["type"], s.get("Status", "—")))
        for k, lab in (("Description.Given", "Given"), ("Given", "Given"), ("Description.When", "When"), ("When", "When"),
                       ("Description.Then", "Then"), ("Then", "Then"),
                       ("Input Data.State", "In.State"), ("Input Data.UI", "In.UI"), ("Input Data.Data", "In.Data"),
                       ("Output Data.State", "Out.State"), ("Output Data.UI", "Out.UI"), ("Output Data.Data", "Out.Data"),
                       ("Dependency", "Dependency")):
            if s.get(k) and s[k] not in ("—", "Any", "Unchanged"):
                out.append("- %s: %s" % (lab, clean(s[k], 400)))
    else:
        out.append("SRS: không có scenario")
    if m and not m["placeholder"]:
        out.append("Matrix (SAD L%d), Sequence %s %s" % (m["line"], m["seq"] or "—", seqid or ""))
        comps = m["header"][1:]
        for comp in comps:
            v = instate.get((m["id"], comp))
            if v:
                out.append("- Input State [%s]: %s" % (comp, clean(v[1], 300)))
        for i, c in enumerate(mrows):
            t = tokens(c[5], by_key)
            it = ", ".join(t) if t else clean(c[5], 40)
            out.append("- STP-%s s%s %s: %s [%s]" % (c[0][4:], c[2], c[3], clean(c[6], 130), it))
            st = c[2].split(" ")[0]
            nxt = mrows[i + 1][2].split(" ")[0] if i + 1 < len(mrows) else None
            for comp in comps:
                o = outstate.get((m["id"], comp, st))
                if o and st != nxt:
                    out.append("  → Output State [%s] sau s%s: %s" % (comp, st, clean(o[1], 200)))
    elif m:
        out.append("Matrix: placeholder (chưa hoàn thành), Sequence %s" % (m["seq"] or "—"))
    else:
        out.append("Matrix: không có")
    sq = seqs.get(m["seq"]) if m and m["seq"] else None
    if sq:
        out.append("Sequence %s (SAD L%d): participants %s" % (sq["id"], sq["line"], ", ".join(sq["parts"].values())))
        if sq["input_states"]:
            out.append("- Input States: %s" % clean(sq["input_states"], 200))
        fs = frag_summary(sq)
        if fs:
            out.append("- fragments: " + fs)
        for r, ids in seq_refs(sq):
            out.append("- ref (#%s): %s — %s" % (r["no"], ", ".join(ids), clean(r["note"], 120)))
            for tg in ids:
                tp = seqs.get(tg)
                if tp:
                    summ, inp = ref_summary(tp, ref_steps(r))
                    out.append("  ↳ %s %s" % (tg, summ))
                    if inp:
                        out.append("    Input States của %s: %s" % (tg, clean(inp, 160)))
                else:
                    out.append("  ↳ %s: KHÔNG tồn tại" % tg)
        for r in sq["rows"]:
            if r["frm"] and r["to"]:
                tail = (" {%s}" % r["frag"] if r["frag"] else "") + (" [%s]" % clean(r["note"], 70) if r["note"] else "")
                out.append("  %s. %s→%s %s: %s%s" % (r["no"], r["frm"], r["to"], r["kind"], clean(r["msg"], 110), tail))
    for d in autos:
        out.append("- auto-check: %s — %s — %s" % (d["ft"], d["label"], d["kind"]))
    return "\n".join(out) + "\n"


# ───────────────────────────────────────────────────────────── extract-dt03
def extract_dt03(a):
    import datetime
    mats, _seqs = parse_sad(a.sad)
    rows = extract_map(mats, parse_22(a.sad))
    out = a.out or os.path.join(a.review, "static", "03_mapping_extract.md")
    skipped = [m["id"] for m in mats if m["placeholder"]]
    h = "| ID | Scenario ID | Step | Component | Layer | Interface | Hành động / mục đích | Screen liên quan | Dòng SAD |"
    write(out, "# DT-03 — Trích xuất mapping 3.1\n\n| Item | Value |\n|---|---|\n| SAD | %s |\n| Ngày | %s |\n"
               "| Ma trận placeholder (bỏ qua) | %s |\n\nSinh bởi tools/sad_dynamic_tools.py extract-dt03: một dòng / ô (step x component) "
               "không rỗng; Step = số step như SAD (`n ↳` = dòng tiếp nối); Interface = dòng `*Interface: …*` của ô (`In:` / `Out:` nếu có hai chiều); "
               "Screen liên quan do reviewer bổ sung (ST-A1).\n\n"
               % (rel_path(a.sad), datetime.date.today().isoformat(), ", ".join(skipped) or "—")
          + h + "\n" + sep(h) + "\n" + "\n".join(row(r) for r in rows) + "\n")
    print("DT-03: %d MAP- rows, %d matrices, %d placeholders skipped -> %s" %
          (len(rows), len([m for m in mats if not m["placeholder"]]), len(skipped), rel_path(out)))


# ───────────────────────────────────────────────────────────── merge-llm
def merge_llm(args):
    dyn = os.path.join(args.review.rstrip("/\\"), "dynamic")
    cellsmap, anomalies = {}, []
    for f in sorted(glob.glob(os.path.join(dyn, "_parts", "llm_*.md"))):
        for line in read(f).split("\n"):
            if line.startswith("| SCN-"):
                c = cells(line)
                if len(c) >= 6:
                    cellsmap[c[0]] = c[2:6]
            elif re.match(r"^- \[SD-", line):
                anomalies.append(line)
    p = os.path.join(dyn, "01_scenario_coverage.md")
    lines = read(p).split("\n")
    out, n = [], 0
    for l in lines:
        if l.startswith("| SCN-"):
            c = cells(l)
            if c[0] in cellsmap:
                c[7:11] = cellsmap[c[0]]
                n += 1
            out.append(row(c))
        else:
            out.append(l)
    write(p, "\n".join(out))
    write(os.path.join(dyn, "_parts", "anomalies.md"), "# Bất thường (LLM)\n\n" + "\n".join(anomalies) + "\n")
    missing = [l for l in lines if l.startswith("| SCN-") and cells(l)[0] not in cellsmap]
    print("DD-01 rows filled: %d, missing: %d; anomalies: %d" % (n, len(missing), len(anomalies)))
    for l in missing:
        print("  missing", cells(l)[0], cells(l)[1])


# ───────────────────────────────────────────────────────────── conclude
def conclude(args):
    review = args.review.rstrip("/\\")
    dyn = os.path.join(review, "dynamic")
    rules = json.loads(read(args.rules)) if args.rules else {}

    def match(rule, d):
        for key in ("stp", "map"):
            if key in rule and d[key] not in rule[key]:
                return False
        for key in ("scenario", "component", "step", "interface", "action", "state"):
            if key in rule and not re.search(rule[key], d.get(key, "")):
                return False
        return True

    # DD-02
    p = os.path.join(dyn, "02_step_check.md")
    out, used, static_rows = [], defaultdict(list), defaultdict(list)
    for l in read(p).split("\n"):
        if not l.startswith("| STP-"):
            out.append(l)
            continue
        c = cells(l)
        d = {"stp": c[0], "scenario": c[1], "step": c[2], "map": c[3], "component": c[4], "action": c[5], "interface": c[7]}
        parts, h5 = [], "Nhất quán"
        for r in rules.get("dd02", []):
            if match(r, d):
                parts.append("%s (%s)" % (r["finding"], r["text"]) if r.get("text") else r["finding"])
                h5 = r.get("h5", h5)
                used[r["finding"]].append(c[0])
        sf = re.findall(r"F\d\d", c[13])
        if sf:
            parts.append("Đã báo static " + ", ".join(sorted(set(sf))))
            for f in set(sf):
                static_rows[f].append((c[0], c[1]))
        c[12] = h5
        c[14] = "; ".join(parts) or "Đúng"
        out.append(row(c))
    write(p, "\n".join(out))

    # DD-01
    p = os.path.join(dyn, "01_scenario_coverage.md")
    out, seq_of_scn = [], {}
    for l in read(p).split("\n"):
        if not l.startswith("| SCN-"):
            out.append(l)
            continue
        c = cells(l)
        seq_of_scn[c[4].split(" ")[0]] = c[5]
        seq_of_scn[c[1]] = c[5]
        todo = any(x.startswith(("Không có", "Placeholder")) for x in (c[4], c[5], c[6]))
        parts = ["Thiếu / chưa hoàn thành (matrix hoặc T-SEQ)"] if todo else [rules.get("dd01_default", "Đủ (matrix + sequence)")]
        for r in rules.get("dd01", []):
            if re.search(r["scenario"], c[1]) or re.search(r["scenario"], c[4]):
                parts.append(r["text"])
        c[11] = "; ".join(parts) or "—"
        out.append(row(c))
    write(p, "\n".join(out))

    # DD-03
    p = os.path.join(dyn, "03_state_chain.md")
    out = []
    for l in read(p).split("\n"):
        if not l.startswith("| STC-"):
            out.append(l)
            continue
        c = cells(l)
        d = {"scenario": c[1], "component": c[2], "state": c[3]}
        txt = [r["text"] for r in rules.get("dd03", []) if match(r, d)]
        c[9] = "; ".join(txt) or "Đúng"
        out.append(row(c))
    write(p, "\n".join(out))

    # DD-04
    p = os.path.join(dyn, "04_sequence_check.md")
    out, seqid_of = [], {}
    arw_by_seq = defaultdict(list)
    text = read(p)
    for l in text.split("\n"):
        if l.startswith("| ARW-"):
            c = cells(l)
            arw_by_seq[c[1]].append(c[0])
    for l in text.split("\n"):
        if l.startswith("| SEQ-"):
            c = cells(l)
            seqid_of[c[1]] = c[0]
            n = re.search(r"— (\d+) message", c[2])
            if c[2].startswith(("Placeholder", "Không có")):
                dflt = "Thiếu / chưa hoàn thành"
            else:
                dflt = "Khớp matrix" + (" (%s message đối chiếu)" % n.group(1) if n else "")
            if arw_by_seq.get(c[0]):
                dflt += "; xem " + ", ".join(arw_by_seq[c[0]])
            c[7] = rules.get("seq", {}).get(c[0], dflt)
            out.append(row(c))
        elif l.startswith("| ARW-"):
            c = cells(l)
            c[8] = rules.get("arw", {}).get(c[0], "Không báo")
            out.append(row(c))
        else:
            out.append(l)
    write(p, "\n".join(out))

    print("## Đã báo ở static review (tính từ DD-02)\n")
    for f in sorted(static_rows):
        ids = [int(x[0][4:]) for x in static_rows[f]]
        seqs = sorted({seqid_of.get(seq_of_scn.get(sc, ""), "") for _, sc in static_rows[f]} - {""})
        print("- %s (static) — ảnh hưởng %d step / %d sequence (%s; %s)" % (f, len(ids), len(seqs), ranges(ids), ", ".join(seqs)))
    print("\n## Dòng DD-02 theo finding dynamic\n")
    for f in sorted(used):
        print("- %s: %d step (%s)" % (f, len(used[f]), ranges([int(x[4:]) for x in used[f]])))


def ranges(v):
    v = sorted(set(v))
    if not v:
        return "—"
    out, a, b = [], v[0], v[0]
    for x in v[1:]:
        if x == b + 1:
            b = x
        else:
            out.append((a, b))
            a = b = x
    out.append((a, b))
    return ", ".join("STP-%04d" % a if a == b else "STP-%04d … STP-%04d" % (a, b) for a, b in out)


# ───────────────────────────────────────────────────────────── check-ids
def check_ids(args):
    valid = set()
    pat = re.compile(r"\b[A-Z][A-Z0-9]*(?:_[A-Za-z0-9]+)*?_(?:UC_\d{3}(?:_SC_[A-Z]+_\d{3}|_SQ_\d{3})?|SQ_\d{3})\b")
    for f in (args.srs, args.sad):
        for m in pat.finditer(read(f)):
            valid.add(m.group(0))
    bad = 0
    abbr = re.compile(r"(?<![A-Za-z0-9_/])(?:UC_\d{3}|SC_[A-Z]+_\d{3}|SQ_\d{3}|_SC_[A-Z]+_\d{3}|_SQ_\d{3})(?![A-Za-z0-9])")
    for fn in args.files:
        for i, l in enumerate(read(fn).split("\n"), 1):
            for m in pat.finditer(l):
                if m.group(0) not in valid:
                    print("UNKNOWN %s:%d %s" % (fn, i, m.group(0)))
                    bad += 1
            for m in abbr.finditer(l):
                s = l[:m.start()]
                if re.search(r"[A-Z][A-Za-z0-9]*_$", s) or re.search(r"_UC_\d{3}$", s):
                    continue
                print("ABBR %s:%d %s | %s" % (fn, i, m.group(0), l[max(0, m.start() - 40):m.end() + 10].strip()))
                bad += 1
    print("bad", bad)
    return 1 if bad else 0


# ───────────────────────────────────────────────────────────── CLI
def default_paths(a):
    """Fill --srs / --review from the workspace layout (docs/SWE.2/LD_SWE2_SAD_<Function>.md)."""
    sad = os.path.abspath(a.sad)
    stem = os.path.splitext(os.path.basename(sad))[0]
    base = os.path.dirname(sad)
    if not getattr(a, "srs", None):
        a.srs = os.path.join(base, "..", "SWE.1", "LD_SWE1_%s_SRS.md" % re.sub(r"^LD_SWE2_SAD_", "", stem))
    if getattr(a, "review", None) is None:
        a.review = os.path.join(base, "..", "REVIEW", stem)
    a.sad = sad
    a.srs = os.path.abspath(a.srs)
    a.review = os.path.abspath(a.review)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--sad", required=True)
    b.add_argument("--srs")
    b.add_argument("--review")
    b.add_argument("--static", help="dir of the static review tables (default <review>/static)")
    b.add_argument("--max-pack-kb", type=int, default=70)
    b.add_argument("--mode", choices=["text", "puml"], default="text")
    x = sub.add_parser("extract-dt03")
    x.add_argument("--sad", required=True)
    x.add_argument("--review")
    x.add_argument("--out")
    m = sub.add_parser("merge-llm")
    m.add_argument("--review", required=True)
    c = sub.add_parser("conclude")
    c.add_argument("--review", required=True)
    c.add_argument("--rules")
    k = sub.add_parser("check-ids")
    k.add_argument("--sad", required=True)
    k.add_argument("--srs")
    k.add_argument("--mode", choices=["text", "puml"], default="text")
    k.add_argument("files", nargs="+")
    a = ap.parse_args()
    if getattr(a, "mode", "text") == "puml":
        sys.exit("DIAGRAM_MODE=puml is dormant: .puml parsing is not implemented in this tool (use --mode text).")
    if a.cmd == "build":
        default_paths(a)
        build(a)
    elif a.cmd == "extract-dt03":
        default_paths(a)
        extract_dt03(a)
    elif a.cmd == "merge-llm":
        merge_llm(a)
    elif a.cmd == "conclude":
        conclude(a)
    else:
        default_paths(a)
        sys.exit(check_ids(a))


if __name__ == "__main__":
    main()
