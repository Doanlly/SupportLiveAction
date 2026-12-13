#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dep_scan.py - SWE.1 dependency tooling for LiveApp (LD). Stdlib only, no network, no file is modified.

Usage (Windows):  py -3 -I tools/dep_scan.py <command> --files A.md B.md ... [options]

Commands
  extract     Step 0/1  parse the SRS files -> scenario table, counts, Given atoms (--atoms),
                        JSON store (--json F), known-ids file for check_srs.py (--ids-out F)
  candidates  Step 2    producer candidates (Output State / Then) for every Given atom (aid, NOT a decision)
  graph       Step 3    validate the Dependency fields and render the TEXT graph
                        (edge table, adjacency lists, UC/file level, layers, chains, checks, SWE.2 view)
  build-mapping Step 3  decisions.json -> mapping.json (Given quotes copied verbatim from the parsed atoms)
  compare     Step 3    pre-filled values before vs after: P, P1 (kept), P2 (changed) + kind of change
  selftest              synthetic regression tests (cycle, dangling, legacy, bad quote, ...)

Dependency field grammar (machine-readable; enforced by update_dependency_field.py):
  None
  <SC_ID> (<Type>) - <Given atom(s) verbatim, joined by " AND ">     Type = State | Data | Activation | Service
  <NFR_ID> (NFR-<Cat>) - <threshold + applicability>                  Cat  = Timing | Reliability | Security | Usability | Resource | Maintainability
  "<Given atom>" (Data|Service): GAP <Q-code>                         coverage gap, Q-code e.g. Q-spec-03
  items are joined by "; ". The first separator after the type is an em dash (U+2014).

Exit code: 0 = no error, 1 = at least one error (E-*), 2 = usage/IO problem. --strict: warnings count as errors.
"""
from __future__ import annotations

import argparse
import heapq
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import OrderedDict, defaultdict
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except Exception:
        pass

# ----------------------------------------------------------------------------- constants
SC_RE = re.compile(r"^LD_([A-Za-z0-9]+)_UC_(\d{3})_SC_(MAIN|ALTERNATE|EDGE|EXCEPTION)_(\d{3})$")
UC_RE = re.compile(r"^LD_([A-Za-z0-9]+)_UC_(\d{3})$")
NFR_RE = re.compile(r"^LD_NFR_([A-Z]+)_(\d{3})$")
ID_FIND = re.compile(r"LD_[A-Za-z0-9]+_UC_\d{3}(?:_SC_(?:MAIN|ALTERNATE|EDGE|EXCEPTION)_\d{3})?|LD_NFR_[A-Z]+_\d{3}")
HEAD = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
TYPE_ORDER = {"MAIN": 0, "ALTERNATE": 1, "EDGE": 2, "EXCEPTION": 3}
REF_TYPES = ("State", "Data", "Activation", "Service")
NFR_TYPES = ("NFR-Timing", "NFR-Reliability", "NFR-Security", "NFR-Usability", "NFR-Resource", "NFR-Maintainability")
EM = "—"
REF_ITEM = re.compile(r"^(LD_[A-Za-z0-9_]+?) \(([A-Za-z-]+)\) " + EM + r" (\S.*)$")
GAP_ITEM = re.compile(r'^"(\S[^"]*)" \((Data|Service)\): GAP (Q-(?:spec|beh|des|prod)-\d{2,3})$')
LEGACY = re.compile(r"^\s*(?:LD_[A-Za-z0-9_]+)(?:\s*(?:,|;|<br>|\s)\s*LD_[A-Za-z0-9_]+)*\s*$")
SWE2_SKIP = {"any", "unchanged", "-", "", "not applicable", "n/a"}
STOP = set("the a an of to in is are be shall sw system and or by for on at with from that this it as its into than then".split())


# ----------------------------------------------------------------------------- small helpers
def cells(line: str) -> list[str]:
    return [p.strip() for p in line.strip().strip("|").split("|")]


def iter_tables(lines: list[str]):
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            hdr, start, rows = cells(lines[i]), i + 1, []
            i += 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append((i + 1, cells(lines[i])))
                i += 1
            yield start, hdr, rows
        else:
            i += 1


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().strip("*").strip()).lower()


def md_cell(s: str, n: int = 0) -> str:
    s = str(s).replace("|", "¦").replace("\n", " ")
    s = re.sub(r"<br\s*/?>", " / ", s, flags=re.I)
    if n and len(s) > n:
        s = s[: n - 1].rstrip() + "…"
    return s


def md_table(headers: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for r in rows:
        out.append("| " + " | ".join(md_cell(c) for c in r) + " |")
    return "\n".join(out)


def tokens(s: str) -> set[str]:
    return {w for w in re.findall(r"\w+", s.lower()) if w not in STOP and len(w) > 1}


def state_kv(s: str) -> tuple[str, str]:
    """('key','value') from 'Key = Value' or 'The X is in Y state'; value '' when neither form fits."""
    s = s.strip().strip("*").strip()
    if "=" in s:
        k, _, v = s.partition("=")
        return norm(k), norm(v)
    m = re.match(r"^(?:the\s+)?(.+?)\s+is\s+in\s+(.+?)\s+state$", s, re.I)
    if m:
        return norm(m.group(1)) + " state", norm(m.group(2))
    return norm(s), ""


def split_states(cell: str, semicolon: bool = True) -> list[str]:
    parts = re.split(r"<br\s*/?>" + (r"|;" if semicolon else ""), cell, flags=re.I)
    out = []
    for p in parts:
        p = re.sub(r"^AND\s+", "", p.strip(), flags=re.I).strip().strip("*").strip()
        if p and p.lower() not in SWE2_SKIP:
            out.append(p)
    return out


# ----------------------------------------------------------------------------- parsing
class Problem:
    def __init__(self, level: str, code: str, where: str, msg: str):
        self.level, self.code, self.where, self.msg = level, code, where, msg

    def line(self) -> str:
        return f"[{self.level}] {self.code} {self.where}: {self.msg}"


def parse_file(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    fd: dict = {"path": str(path), "name": path.name, "scenarios": [], "ucs": OrderedDict(), "nfrs": OrderedDict(),
                "conditions": OrderedDict(), "entities": OrderedDict(), "n_id_rows": 0, "n_dep_rows": 0, "problems": []}
    ctx: dict[int, tuple] = {}
    feature = section = uc = None
    pending_title = None
    for n, l in enumerate(lines, 1):
        m = HEAD.match(l)
        if m:
            lvl, title = len(m.group(1)), m.group(2)
            mm = re.match(r"^(3\.\d+)\s+(.*)$", title)
            if lvl == 1:
                feature = section = uc = pending_title = None
            elif lvl == 2 and mm:
                uc = pending_title = None
                feature, section = (None, None) if mm.group(1) == "3.1" else (mm.group(2).strip(), mm.group(1))
            elif lvl == 3 and re.match(r"^3\.\d+\.\d+\s", title):
                pending_title, uc = re.sub(r"^3\.\d+\.\d+\s+", "", title), None
        else:
            idm = re.match(r"^ID:\s*(LD_[A-Za-z0-9]+_UC_\d{3})(?:<br\s*/?>)?\s*$", l.strip())
            if idm:
                uc = idm.group(1)
                fd["ucs"][uc] = {"id": uc, "title": pending_title or "", "feature": feature, "section": section, "line": n,
                                 "description": "", "file": path.name}
            dm = re.match(r"^Description:\s*(.+)$", l.strip())
            if dm and uc and not fd["ucs"][uc]["description"]:
                fd["ucs"][uc]["description"] = dm.group(1).strip()
        ctx[n] = (feature, section, uc)

    for start, hdr, rows in iter_tables(lines):
        h = [x.lower() for x in hdr]
        if h[:3] == ["field", "subfield", "content"]:
            fields: dict[tuple[str, str], str] = {}
            cur = ""
            id_line = dep_line = None
            for ln, c in rows:
                if len(c) < 3:
                    continue
                if c[0]:
                    cur = c[0]
                fields[(cur, c[1])] = c[2]
                if cur == "ID" and c[1] == "" and id_line is None:
                    id_line = ln
                    fd["n_id_rows"] += 1
                if cur == "Dependency" and dep_line is None:
                    dep_line = ln
                    fd["n_dep_rows"] += 1
            sid = fields.get(("ID", ""), "")
            m = SC_RE.match(sid)
            if not m:
                fd["problems"].append(Problem("E", "E-SC-ID", f"{path.name}:{id_line or start}", f"scenario ID '{sid}' malformed"))
                continue
            feat, sec, cuc = ctx.get(start, (None, None, None))
            uc_id = f"LD_{m.group(1)}_UC_{m.group(2)}"
            ucinfo = fd["ucs"].get(uc_id, {})
            fd["scenarios"].append({
                "id": sid, "uc": uc_id, "type": m.group(3), "file": path.name, "line": id_line, "dep_line": dep_line,
                "feature": ucinfo.get("feature") or feat or m.group(1), "section": ucinfo.get("section") or sec,
                "given": fields.get(("Description", "Given"), ""), "when": fields.get(("Description", "When"), ""),
                "then": fields.get(("Description", "Then"), ""),
                "in_state": fields.get(("Input Data", "State"), ""), "out_state": fields.get(("Output Data", "State"), ""),
                "out_data": " <br> ".join(fields.get(("Output Data", k), "") for k in ("Audio", "UI", "Data")),
                "ac": fields.get(("Acceptance Criteria", ""), ""), "dep": fields.get(("Dependency", ""), ""),
                "src": fields.get(("Source reference", ""), ""),
            })
        elif h[:3] == ["#", "condition", "description"]:
            for _, c in rows:
                if len(c) >= 3 and c[1]:
                    atoms = [a.strip().rstrip(".").strip() for a in re.split(r"(?:^|\s)\d+\.\s+", c[2]) if a.strip()]
                    fd["conditions"][norm(c[1]).rstrip(".")] = {"name": c[1], "no": c[0], "atoms": atoms or [c[2]]}
        elif h and h[0] == "entity id":
            for _, c in rows:
                if len(c) >= 3 and c[0].startswith("EXT-"):
                    fd["entities"][c[0]] = {"name": c[1], "type": c[2]}
        elif len(hdr) == 2 and h[0] == "id" and NFR_RE.match(hdr[1]):
            kv = {"ID": hdr[1]}
            for _, c in rows:
                if len(c) >= 2:
                    kv[c[0]] = c[1]
            fd["nfrs"][hdr[1]] = {"id": hdr[1], "cat": NFR_RE.match(hdr[1]).group(1), "file": path.name, "line": start,
                                  "description": kv.get("Description", ""), "ac": kv.get("Acceptance Criteria", ""),
                                  "src": kv.get("Source reference", "")}
    return fd


class Corpus:
    def __init__(self, paths: list[str]):
        self.files = [parse_file(Path(p)) for p in paths]
        self.sc: OrderedDict[str, dict] = OrderedDict()
        self.nfr: OrderedDict[str, dict] = OrderedDict()
        self.uc: OrderedDict[str, dict] = OrderedDict()
        self.problems: list[Problem] = []
        for fd in self.files:
            self.problems += fd["problems"]
            for s in fd["scenarios"]:
                if s["id"] in self.sc:
                    self.problems.append(Problem("E", "E-DUP", f"{s['file']}:{s['line']}",
                                                 f"duplicate scenario ID {s['id']} (first in {self.sc[s['id']]['file']})"))
                else:
                    self.sc[s["id"]] = s
            for k, v in fd["nfrs"].items():
                if k in self.nfr:
                    self.problems.append(Problem("E", "E-DUP", f"{v['file']}:{v['line']}", f"duplicate NFR ID {k}"))
                else:
                    self.nfr[k] = v
            for k, v in fd["ucs"].items():
                self.uc.setdefault(k, v)
            if fd["n_id_rows"] != fd["n_dep_rows"]:
                self.problems.append(Problem("E", "E-ROWS", fd["name"], f"{fd['n_id_rows']} ID rows but {fd['n_dep_rows']} Dependency rows"))
        self.all_ids = set(self.sc) | set(self.nfr) | set(self.uc)

    def conditions(self, file: str) -> dict:
        for fd in self.files:
            if fd["name"] == file:
                return fd["conditions"]
        return {}

    def entities(self, file: str) -> dict:
        for fd in self.files:
            if fd["name"] == file:
                return fd["entities"]
        return {}


# ----------------------------------------------------------------------------- Given atoms
def given_atoms(s: dict, corpus: Corpus) -> list[dict]:
    conds = corpus.conditions(s["file"])
    out = []
    for part in re.split(r"<br\s*/?>", s["given"], flags=re.I):
        for q in re.split(r"\s*\bAND\b\s+", part.strip()):
            q = re.sub(r"^AND\s+", "", q.strip()).strip().rstrip(".").strip()
            if not q:
                continue
            c = conds.get(norm(q).rstrip("."))
            if c:
                for i, a in enumerate(c["atoms"], 1):
                    out.append({"text": a, "source": f"Cond#{c['no']}.{i}", "cond": c["name"]})
            else:
                out.append({"text": q, "source": "Given", "cond": ""})
    return out


def find_candidates(atom: dict, s: dict, corpus: Corpus, limit: int = 4) -> list[dict]:
    kv = state_kv(atom["text"])
    toks = tokens(atom["text"])
    res = []
    for o in corpus.sc.values():
        if o["id"] == s["id"]:
            continue
        kind, line, score, keeps = None, "", 0.0, False
        if kv[1]:
            for st in split_states(o["out_state"]):
                if state_kv(st) == kv:
                    prev = [x for x in split_states(o["in_state"]) if state_kv(x)[0] == kv[0]]
                    if any(state_kv(x) == kv for x in prev):
                        keeps = True  # Input = Output for this key: the scenario only KEEPS the state, it does not produce it
                        break
                    kind, line, score = "state-eq", st + (f"  [producer's Input: {prev[0]}]" if prev else ""), 3.0
                    break
        if keeps:
            continue
        if not kind:
            blob = o["then"] + " <br> " + o["out_state"] + " <br> " + o["out_data"]
            if norm(atom["text"]) and norm(atom["text"]) in norm(blob):
                kind, line, score = "text-in", atom["text"], 2.0
            elif toks and not kv[1]:  # token overlap is too noisy for 'key = value' atoms
                best = 0.0
                for ln in re.split(r"<br\s*/?>|;", blob):
                    t2 = tokens(ln)
                    if t2:
                        j = len(toks & t2) / len(toks | t2)
                        if j > best:
                            best, line = j, ln.strip()
                if best >= 0.5:
                    kind, score = "token", best
        if kind:
            res.append({"id": o["id"], "kind": kind, "line": line, "score": score + (0.2 if o["type"] == "MAIN" else 0)
                        + (0.1 if o["file"] == s["file"] else 0)})
    res.sort(key=lambda r: -r["score"])
    return res[:limit]


# ----------------------------------------------------------------------------- Dependency field parsing
def parse_dep(cell: str) -> dict:
    """-> {cls, refs[(id,type,clause)], gaps[(text,type,q)], legacy[ids], problems[str]}; cls in A,B,C,D,L,X"""
    c = cell.strip()
    r = {"cls": "X", "refs": [], "gaps": [], "legacy": [], "problems": []}
    if c == "None":
        r["cls"] = "A"
        return r
    if re.fullmatch(r"T\.?B\.?D\.?", c, re.I) or not c:
        r["problems"].append("T.B.D/empty: not analysed yet")
        return r
    if LEGACY.match(c):
        r["legacy"] = ID_FIND.findall(c)
        r["cls"] = "L"
        return r
    bad = False
    for item in c.split("; "):
        m, g = REF_ITEM.match(item), GAP_ITEM.match(item)
        if m:
            r["refs"].append((m.group(1), m.group(2), m.group(3)))
        elif g:
            r["gaps"].append((g.group(1), g.group(2), g.group(3)))
        else:
            bad = True
            r["problems"].append(f"item not in grammar: '{item[:60]}'")
    if bad:
        return r
    r["cls"] = "B" if r["refs"] and not r["gaps"] else "C" if r["refs"] and r["gaps"] else "D"
    return r


def swe2_dep_ucs(cell: str) -> list[str]:
    """exact mirror of the consumer's Dependency parsing: every <..>_UC_nnn[_SC_..] token -> parent UC id."""
    if not cell or cell.strip().lower() in ("none", "", "-", "n/a"):
        return []
    pat = re.compile(r"\b([A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)*_UC_\d+(?:_SC_[A-Z]+_\d+)?)\b")
    seen, out = set(), []
    for m in pat.finditer(cell):
        um = re.match(r"(.+?_UC_\d+)(?:_SC_|$)", m.group(1))
        if um and um.group(1) not in seen:
            seen.add(um.group(1))
            out.append(um.group(1))
    return out


# ----------------------------------------------------------------------------- graph model
class Model:
    def __init__(self, corpus: Corpus):
        self.c = corpus
        self.problems: list[Problem] = list(corpus.problems)
        self.dep: dict[str, dict] = {}
        self.sc_edges: list[tuple[str, str, str, str]] = []  # (dependent, source, type, clause) scenario -> scenario
        self.nfr_edges: list[tuple[str, str, str, str]] = []
        self.classes = {k: [] for k in "ABCDLX"}
        for sid, s in corpus.sc.items():
            d = parse_dep(s["dep"])
            self.dep[sid] = d
            self.classes[d["cls"]].append(sid)
            where = f"{s['file']}:{s['dep_line'] or s['line']} {sid}"
            for p in d["problems"]:
                self.problems.append(Problem("E", "E-FORMAT", where, p))
            if d["cls"] == "L":
                self.problems.append(Problem("W", "W-LEGACY", where, "ID-only Dependency: run Step 3 to add (Type) and the Given quote"))
            items = [(t, ty, cl) for (t, ty, cl) in d["refs"]] + [(t, "?", "") for t in d["legacy"]]
            seen_t = set()
            for tgt, ty, clause in items:
                if tgt in seen_t:
                    self.problems.append(Problem("E", "E-DUPREF", where, f"{tgt} cited twice: merge the atoms into one item"))
                seen_t.add(tgt)
                if tgt == sid:
                    self.problems.append(Problem("E", "E-SELF", where, "scenario depends on itself"))
                    continue
                if UC_RE.match(tgt):
                    self.problems.append(Problem("E", "E-UCREF", where, f"{tgt} is a UC id: cite a scenario id"))
                    continue
                if tgt in corpus.sc:
                    if ty not in REF_TYPES + ("?",):
                        self.problems.append(Problem("E", "E-TYPE", where, f"type '{ty}' not allowed for a scenario target ({'/'.join(REF_TYPES)})"))
                    self.sc_edges.append((sid, tgt, ty, clause))
                elif tgt in corpus.nfr:
                    if ty not in NFR_TYPES + ("?",):
                        self.problems.append(Problem("E", "E-TYPE", where, f"type '{ty}' not allowed for an NFR target ({'/'.join(NFR_TYPES)})"))
                    self.nfr_edges.append((sid, tgt, ty, clause))
                else:
                    self.problems.append(Problem("E", "E-DANGLING", where, f"{tgt} exists in none of the {len(corpus.files)} file(s)"))
                if clause and ID_FIND.search(clause):
                    self.problems.append(Problem("E", "E-IDINQUOTE", where, "an ID inside the quoted Given text would be read as a dependency"))
            for (txt, _ty, _q) in d["gaps"]:
                if ID_FIND.search(txt):
                    self.problems.append(Problem("E", "E-IDINQUOTE", where, "an ID inside a gap quote would be read as a dependency"))
        # scenario level
        self.deps_of: dict[str, list[str]] = defaultdict(list)
        for a, b, _t, _c in self.sc_edges:
            if b not in self.deps_of[a]:
                self.deps_of[a].append(b)
        self.cycles_sc = find_cycles(list(corpus.sc), self.deps_of)
        # UC level (explicit)
        self.uc_edges: OrderedDict[tuple[str, str], int] = OrderedDict()
        for a, b, _t, _c in self.sc_edges:
            ua, ub = corpus.sc[a]["uc"], corpus.sc[b]["uc"]
            if ua != ub:
                self.uc_edges[(ua, ub)] = self.uc_edges.get((ua, ub), 0) + 1
        self.uc_deps: dict[str, list[str]] = defaultdict(list)
        for (ua, ub) in self.uc_edges:
            self.uc_deps[ua].append(ub)
        self.uc_ids = list(corpus.uc) or sorted({s["uc"] for s in corpus.sc.values()})
        self.cycles_uc = find_cycles(self.uc_ids, self.uc_deps)
        # file level
        self.file_edges: OrderedDict[tuple[str, str], int] = OrderedDict()
        for (ua, ub), n in self.uc_edges.items():
            fa, fb = corpus.uc[ua]["file"] if ua in corpus.uc else "?", corpus.uc[ub]["file"] if ub in corpus.uc else "?"
            if fa != fb:
                self.file_edges[(fa, fb)] = self.file_edges.get((fa, fb), 0) + n
        self.file_deps: dict[str, list[str]] = defaultdict(list)
        for (fa, fb) in self.file_edges:
            self.file_deps[fa].append(fb)
        self.cycles_file = find_cycles([f["name"] for f in corpus.files], self.file_deps)
        for cyc in self.cycles_sc:
            self.problems.append(Problem("E", "E-CYCLE-SC", "scenario", " -> ".join(cyc)))
        for cyc in self.cycles_uc:
            self.problems.append(Problem("E", "E-CYCLE-UC", "UC", " -> ".join(cyc)))
        for cyc in self.cycles_file:
            self.problems.append(Problem("I", "I-CYCLE-FILE", "file", " -> ".join(cyc) + " (aggregated; fine while the UC graph is acyclic)"))
        for v in swe2_view(corpus):
            for cyc in v["cycles"]:
                self.problems.append(Problem("W", "W-SWE2-CYCLE", v["file"], " -> ".join(cyc) + " (SWE.2 would break it by document order; check state-match vs Dependency)"))
        if len(corpus.files) > 1:
            per_file = {frozenset(c[:-1]) for v in swe2_view(corpus) for c in v["cycles"]}
            for v in swe2_view(corpus, merged=True):
                for cyc in v["cycles"]:
                    if frozenset(cyc[:-1]) not in per_file:
                        self.problems.append(Problem("I", "I-SWE2-MERGED-CYCLE", "corpus", " -> ".join(cyc)
                                                     + " (only if the files were merged into one SRS: MAIN Output state of one UC equals MAIN Input state of another)"))
        used = {b for _a, b, _t, _c in self.nfr_edges}
        for k in corpus.nfr:
            if k not in used:
                self.problems.append(Problem("I", "I-NFR-UNUSED", k, "no scenario cites this NFR (goes to the 'NFR not applicable' table)"))


def find_cycles(nodes: list[str], deps: dict[str, list[str]]) -> list[list[str]]:
    color = {n: 0 for n in nodes}
    cycles: list[list[str]] = []

    def dfs(u: str, path: list[str]):
        color[u] = 1
        path.append(u)
        for v in deps.get(u, []):
            if v not in color:
                continue
            if color[v] == 1:
                cycles.append(path[path.index(v):] + [v])
            elif color[v] == 0:
                dfs(v, path)
        path.pop()
        color[u] = 2

    sys.setrecursionlimit(10000)
    for n in nodes:
        if color[n] == 0:
            dfs(n, [])
    return cycles


def topo(nodes: list[str], deps: dict[str, list[str]]) -> tuple[list[str], dict[str, int]]:
    """Kahn + min-heap on document order (same tie-break as the consumer). Returns (order, level)."""
    pos = {n: i for i, n in enumerate(nodes)}
    indeg = {n: 0 for n in nodes}
    adj = defaultdict(list)
    for n, ds in deps.items():
        if n not in pos:
            continue
        for d in ds:
            if d in pos and d != n:
                adj[d].append(n)
                indeg[n] += 1
    heap = [(pos[n], n) for n in nodes if indeg[n] == 0]
    heapq.heapify(heap)
    order: list[str] = []
    while heap:
        _, u = heapq.heappop(heap)
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(heap, (pos[v], v))
    rest = [n for n in nodes if n not in set(order)]  # cyclic leftovers, document order
    order += rest
    level: dict[str, int] = {}
    for n in order:
        ds = [d for d in deps.get(n, []) if d in level]
        level[n] = 1 + max((level[d] for d in ds), default=-1)
    return order, level


def longest_chains(model: Model) -> tuple[list[tuple[str, int, list[str]]], int]:
    if model.cycles_sc:
        return [], 0
    sc = model.c.sc
    memo: dict[str, list[str]] = {}

    def best(n: str) -> list[str]:
        if n in memo:
            return memo[n]
        prev = [best(d) for d in model.deps_of.get(n, []) if d in sc]
        base = max(prev, key=len) if prev else []
        memo[n] = base + [n]
        return memo[n]

    dependents = defaultdict(int)
    for a, b, _t, _c in model.sc_edges:
        dependents[b] += 1
    sinks = [n for n in sc if model.deps_of.get(n) and dependents[n] == 0]
    cand = [(sc[n]["feature"], best(n)) for n in sinks]
    per_feat: dict[str, list[str]] = {}
    for feat, ch in cand:
        if len(ch) >= 2 and len(ch) > len(per_feat.get(feat, [])):
            per_feat[feat] = ch
    shown = list(per_feat.items())
    omitted = len([1 for _f, ch in cand if len(ch) >= 2]) - len(shown)
    return [(f, len(ch), ch) for f, ch in shown], max(omitted, 0)


# ----------------------------------------------------------------------------- SWE.2 view (mirror of the consumer, per file)
def swe2_view(corpus: Corpus, merged: bool = False) -> list[dict]:
    if merged:  # hypothetical: what the consumer would see if all files were one SRS
        groups = [{"name": "ALL FILES (hypothetical merge)", "ucs": [u for f in corpus.files for u in f["ucs"]],
                   "scenarios": [s for f in corpus.files for s in f["scenarios"]]}]
    else:
        groups = [{"name": f["name"], "ucs": list(f["ucs"]), "scenarios": f["scenarios"]} for f in corpus.files]
    res = []
    for fd in groups:
        ucs = fd["ucs"] or sorted({s["uc"] for s in fd["scenarios"]})
        valid = set(ucs)
        explicit: dict[str, list[str]] = {u: [] for u in ucs}
        req: dict[str, list[tuple]] = {u: [] for u in ucs}
        prod: dict[str, list[tuple]] = {u: [] for u in ucs}
        for s in fd["scenarios"]:
            u = s["uc"]
            if u not in valid:
                continue
            for d in swe2_dep_ucs(s["dep"]):
                if d != u and d not in explicit[u]:
                    explicit[u].append(d)
            if s["type"] == "MAIN":
                for st in split_states(s["in_state"], semicolon=False):
                    kv = state_kv(st) if "=" in st else (norm(st), "")
                    if kv[0] and kv not in req[u]:
                        req[u].append(kv)
                for st in split_states(s["out_state"], semicolon=False):
                    kv = state_kv(st) if "=" in st else (norm(st), "")
                    if kv[0] and kv not in prod[u]:
                        prod[u].append(kv)
        produced_by = defaultdict(list)
        for u in ucs:
            for kv in prod[u]:
                if kv[1]:
                    produced_by[kv].append(u)
        graph = {u: [] for u in ucs}
        reasons = []
        for u in ucs:
            for kv in req[u]:
                for p in produced_by.get(kv, []):
                    if p != u and p not in graph[u]:
                        graph[u].append(p)
                        reasons.append((u, p, f"state {kv[0]} = {kv[1]}"))
            for d in explicit[u]:
                if d in valid and d not in graph[u]:
                    graph[u].append(d)
                    reasons.append((u, d, "Dependency field"))
                elif d in valid:
                    reasons.append((u, d, "Dependency field"))
        order, _lv = topo(ucs, graph)
        res.append({"file": fd["name"], "uc_order": order, "edges": reasons,
                    "graph": {k: sorted(v) for k, v in graph.items() if v}, "cycles": find_cycles(ucs, graph)})
    return res


# ----------------------------------------------------------------------------- commands
def short(s: str, n: int = 70) -> str:
    return md_cell(s, n)


def cmd_extract(a) -> int:
    corpus = Corpus(a.files)
    out: list[str] = []
    scen = list(corpus.sc.values())
    out.append(f"## Summary ({len(corpus.files)} file(s))")
    rows = []
    for fd in corpus.files:
        n = len(fd["scenarios"])
        types = defaultdict(int)
        for s in fd["scenarios"]:
            types[s["type"]] += 1
        rows.append([fd["name"], len(fd["ucs"]), n, "/".join(str(types[t]) for t in TYPE_ORDER), len(fd["nfrs"]),
                     fd["n_id_rows"], fd["n_dep_rows"], len(fd["conditions"]), len(fd["entities"])])
    out.append(md_table(["File", "UC", "Scenario", "MAIN/ALT/EDGE/EXC", "NFR", "ID rows", "Dependency rows", "Conditions 3.1", "EXT 2.1"], rows))
    cls = defaultdict(int)
    for s in scen:
        cls[parse_dep(s["dep"])["cls"]] += 1
    out.append("")
    out.append("Current Dependency fields: " + ", ".join(f"{k}={cls[k]}" for k in "ABCDLX")
               + f"  (A none, B links, C links+GAP, D GAP only, L legacy ID-only, X T.B.D/invalid; total {len(scen)})")
    pre = sum(1 for s in scen if parse_dep(s["dep"])["cls"] != "X")
    out.append(f"Pre-filled (P, not T.B.D/empty): {pre}; to analyse from scratch: {len(scen) - pre}")
    probs = [p for p in corpus.problems if p.level in "EW"]
    out.append("")
    out.append("## Structure checks")
    out.append("\n".join("- " + p.line() for p in probs) if probs else "- none (ID rows = Dependency rows in every file, no duplicate IDs, all IDs well formed)")
    out.append("")
    out.append("## Scenarios (Step 0 table)")
    scope = set(a.scope or [])
    rows = []
    for i, s in enumerate(scen, 1):
        mark = "" if not scope or s["file"] in scope else " (out of scope)"
        rows.append([i, s["id"] + mark, s["type"], short(s["given"], 80), short(s["then"], 80)])
    out.append(md_table(["#", "SC ID", "Type", "Given (short)", "Then (short)"], rows))
    if corpus.nfr:
        out.append("")
        out.append("## NFR items")
        out.append(md_table(["NFR ID", "File", "Description (short)", "Acceptance Criteria (short)"],
                            [[k, v["file"], short(v["description"], 90), short(v["ac"], 70)] for k, v in corpus.nfr.items()]))
    ents = [(fd["name"], k, v["name"], v["type"]) for fd in corpus.files for k, v in fd["entities"].items()]
    if ents:
        out.append("")
        out.append("## Context entities (Section 2.1) - possible 'context-provided' sources")
        out.append(md_table(["File", "Entity ID", "Entity", "Type"], [list(e) for e in ents]))
    if a.atoms:
        out.append("")
        out.append("## Given atoms (Step 1 input; Condition names of 3.1 already expanded)")
        rows = []
        for s in scen:
            for i, at in enumerate(given_atoms(s, corpus), 1):
                rows.append([s["id"], i, short(at["text"], 110), at["source"]])
        out.append(md_table(["SC ID", "#", "Atom", "Source"], rows))
    print("\n".join(out))
    if a.json:
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        data = {"files": [{k: v for k, v in fd.items() if k != "problems"} for fd in corpus.files]}
        Path(a.json).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"\n[extract] JSON store -> {a.json}", file=sys.stderr)
    if a.ids_out:
        Path(a.ids_out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.ids_out).write_text("\n".join(sorted(corpus.all_ids)) + "\n", encoding="utf-8")
        print(f"[extract] {len(corpus.all_ids)} IDs -> {a.ids_out} (for: check_srs.py --known-ids)", file=sys.stderr)
    return 1 if any(p.level == "E" for p in corpus.problems) else 0


def cmd_candidates(a) -> int:
    corpus = Corpus(a.files)
    scope = set(a.scope or [])
    rows = []
    for s in corpus.sc.values():
        if scope and s["file"] not in scope:
            continue
        if a.sc and s["id"] not in a.sc:
            continue
        for i, at in enumerate(given_atoms(s, corpus), 1):
            cs = find_candidates(at, s, corpus)
            if not cs:
                rows.append([s["id"], f"{i}. {short(at['text'], 70)}", "-", "-", "no producer found in corpus", ""])
            for j, c in enumerate(cs):
                rows.append([s["id"] if j == 0 else "", f"{i}. {short(at['text'], 70)}" if j == 0 else "", c["id"], c["kind"],
                             short(c["line"], 70), corpus.sc[c["id"]]["file"] if c["id"] in corpus.sc else ""])
    print("## Producer candidates (an aid: classify and decide per prompts/02_match.md; state-eq > text-in > token)")
    print(md_table(["Dependent SC", "Given atom", "Candidate producer", "Match", "Matched line", "File"], rows))
    return 0


SECTION_KEYS = ["stats", "edges", "adj", "uc", "files", "chains", "same", "checks", "swe2"]


def render_graph(model: Model, a) -> str:
    c = model.c
    S: dict[str, list[str]] = {}
    n = len(c.sc)
    # --- stats
    o = S.setdefault("stats", ["### Statistics (every number in the report comes from this block)"])
    rows = []
    for fd in c.files:
        cnt = defaultdict(int)
        for s in fd["scenarios"]:
            cnt[model.dep[s["id"]]["cls"]] += 1
        rows.append([fd["name"], len(fd["scenarios"])] + [cnt[k] for k in "ABCDLX"])
    tot = [len(model.classes[k]) for k in "ABCDLX"]
    rows.append(["TOTAL", n] + tot)
    o.append(md_table(["File", "N", "A none", "B full", "C partial", "D gap only", "L legacy", "X unprocessed/invalid"], rows))
    o.append("")
    o.append(f"A+B+C+D+L+X = {sum(tot)} (N = {n}); scenario links = {len(model.sc_edges)}; NFR links = {len(model.nfr_edges)}; "
             f"gap items = {sum(len(model.dep[s]['gaps']) for s in c.sc)}; UC-level edges = {len(model.uc_edges)}; file-level edges = {len(model.file_edges)}")
    # --- edges
    o = S.setdefault("edges", ["### Edge table (scenario level; read: Dependent needs Source to have run first)"])
    rows = []
    for i, (a_, b_, t, cl) in enumerate(model.sc_edges, 1):
        cross = "cross-file" if c.sc[a_]["file"] != c.sc[b_]["file"] else ("same-UC" if c.sc[a_]["uc"] == c.sc[b_]["uc"] else "cross-UC")
        rows.append([i, a_, b_, t, cross, short(cl, 70)])
    o.append(md_table(["#", "Dependent", "Source", "Type", "Scope", "Condition (Given atom)"], rows) if rows else "(no scenario-to-scenario link)")
    if model.nfr_edges:
        o.append("")
        o.append(md_table(["#", "Scenario", "NFR", "Type", "Threshold / applicability"],
                          [[i, a_, b_, t, short(cl, 80)] for i, (a_, b_, t, cl) in enumerate(model.nfr_edges, 1)]))
    # --- adjacency
    o = S.setdefault("adj", ["### Adjacency lists"])
    linked = {a_ for a_, *_ in model.sc_edges} | {b_ for _a, b_, *_ in model.sc_edges}
    split = a.split == "feature" or (a.split == "auto" and len(linked) > 30)
    o.append(f"Mode: {'per Feature (large set: more than 30 linked scenarios)' if split else 'single list (30 linked scenarios or fewer)'}")
    o.append("")
    o.append("Depends-on (scenario -> sources it needs; Type in brackets):")
    by_feat: dict[str, list[str]] = defaultdict(list)
    for sid, s in c.sc.items():
        srcs = [f"{b_} [{t}]" for a_, b_, t, _c in model.sc_edges if a_ == sid] + [f"{b_} [{t}]" for a_, b_, t, _c in model.nfr_edges if a_ == sid]
        if srcs:
            by_feat[f"{s['file']} / {s['feature']}"].append(f"- {sid} -> " + "; ".join(srcs))
    for feat, ls in by_feat.items():
        if split:
            o.append(f"  Feature {feat}:")
        o += ls
    if not by_feat:
        o.append("- (none)")
    o.append("")
    o.append("Used-by (source <- dependents, with counts):")
    used: dict[str, list[str]] = defaultdict(list)
    for a_, b_, _t, _c in model.sc_edges + model.nfr_edges:
        used[b_].append(a_)
    for b_, ds in sorted(used.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        o.append(f"- {b_} <- ({len(ds)}) " + ", ".join(ds))
    if not used:
        o.append("- (none)")
    # --- UC level
    o = S.setdefault("uc", ["### UC-level edges and layers (what SWE.2 aggregates; same-UC links are ignored there)"])
    rows = [[i, ua, ub, nn, (c.uc[ua]["file"] if ua in c.uc else "?"), (c.uc[ub]["file"] if ub in c.uc else "?")]
            for i, ((ua, ub), nn) in enumerate(model.uc_edges.items(), 1)]
    o.append(md_table(["#", "UC (dependent)", "UC (source)", "Scenario links", "File (dep.)", "File (src.)"], rows) if rows else "(no cross-UC edge)")
    order, level = topo(model.uc_ids, model.uc_deps)
    o.append("")
    o.append("Layers (level 0 = no dependency; process lower levels first; ties keep document order):")
    layers: dict[int, list[str]] = defaultdict(list)
    for u in order:
        layers[level[u]].append(u)
    o.append(md_table(["Level", "UC ids"], [[k, ", ".join(v)] for k, v in sorted(layers.items())]))
    o.append("")

    def fn(u: str) -> str:
        m = re.match(r"^LD_SWE1_(.+)_SRS\.md$", c.uc[u]["file"]) if u in c.uc else None
        return f"{u} [{m.group(1) if m else (c.uc[u]['file'] if u in c.uc else '?')}]"
    o.append("Recommended UC processing order: " + " > ".join(fn(u) for u in order))
    # --- file level
    if len(c.files) > 1:
        o = S.setdefault("files", ["### File (Function) level edges and order"])
        rows = [[i, fa, fb, nn] for i, ((fa, fb), nn) in enumerate(model.file_edges.items(), 1)]
        o.append(md_table(["#", "File (dependent)", "File (source)", "UC-level links"], rows) if rows else "(no cross-file edge)")
        o.append("")
        forder, _fl = topo([f["name"] for f in c.files], model.file_deps)
        if model.cycles_file:
            o.append("File order: none. The aggregated file graph has a cycle, so neither Function can be finished as a whole before the other; "
                     "follow the UC order above (the Function of each UC is shown in brackets).")
        else:
            o.append("File (Function) order, process first to last: " + " > ".join(forder))
    # --- chains
    o = S.setdefault("chains", ["### Chain mapping (longest chain per Feature; read left to right: the left side runs first)"])
    chains, omitted = longest_chains(model)
    if model.cycles_sc:
        o.append("(skipped: scenario-level cycle detected, fix it first)")
    elif chains:
        o.append(md_table(["#", "Feature of last scenario", "Length", "Chain"], [[i, f, ln, " -> ".join(ch)] for i, (f, ln, ch) in enumerate(chains, 1)]))
        o.append("")
        o.append(f"{omitted} shorter chain(s) not shown (they end at other sinks of the same Feature).")
    else:
        o.append("(no chain of length >= 2)")
    # --- same UC
    o = S.setdefault("same", ["### Same-UC links to re-verify (sibling over-link test, V3)"])
    same = [(a_, b_, t, cl) for a_, b_, t, cl in model.sc_edges if c.sc[a_]["uc"] == c.sc[b_]["uc"]]
    o.append(md_table(["Dependent", "Source", "Type", "Condition"], [[a_, b_, t, short(cl, 80)] for a_, b_, t, cl in same]) if same else "(none)")
    # --- checks
    o = S.setdefault("checks", ["### Checks"])
    probs = [p for p in model.problems if p.level in ("E", "W", "I")]
    probs.sort(key=lambda p: ("EWI".index(p.level), p.code))
    o.append("\n".join("- " + p.line() for p in probs) if probs else "- none")
    o.append("")
    ne = sum(1 for p in probs if p.level == "E")
    nw = sum(1 for p in probs if p.level == "W")
    o.append(f"Result: {ne} error(s), {nw} warning(s), {sum(1 for p in probs if p.level == 'I')} info")
    # --- swe2
    if a.swe2_view or "swe2" in str(a.sections).split(","):
        o = S.setdefault("swe2", ["### SWE.2 view (mirror of get_dependency_graph.py: per file; Dependency field + MAIN state match)"])
        for v in swe2_view(c) + (swe2_view(c, merged=True) if len(c.files) > 1 else []):
            o.append(f"- {v['file']}: UC order = {' > '.join(v['uc_order'])}; edges = "
                     + ("; ".join(f"{x} -> {y} [{r}]" for x, y, r in v["edges"]) or "none")
                     + f"; cycles = {len(v['cycles'])}")
    want = SECTION_KEYS if a.sections == "all" else [k.strip() for k in a.sections.split(",")]
    bad = [k for k in want if k not in SECTION_KEYS]
    if bad:
        raise SystemExit(f"unknown --sections key(s): {bad}; valid: {SECTION_KEYS} or 'all'")
    return "\n\n".join("\n".join(S[k]) for k in want if k in S)


def cmd_graph(a) -> int:
    corpus = Corpus(a.files)
    model = Model(corpus)
    if a.format == "json":
        data = {
            "classes": {k: v for k, v in model.classes.items()},
            "scenario_edges": [list(e) for e in model.sc_edges], "nfr_edges": [list(e) for e in model.nfr_edges],
            "uc_edges": [[x, y, n] for (x, y), n in model.uc_edges.items()],
            "file_edges": [[x, y, n] for (x, y), n in model.file_edges.items()],
            "cycles": {"scenario": model.cycles_sc, "uc": model.cycles_uc, "file": model.cycles_file},
            "problems": [p.line() for p in model.problems],
            "swe2_view": swe2_view(corpus), "swe2_view_merged": swe2_view(corpus, merged=True),
        }
        text = json.dumps(data, ensure_ascii=False, indent=1)
    else:
        text = render_graph(model, a)
    print(text)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text + "\n", encoding="utf-8")
        print(f"[graph] written -> {a.out}", file=sys.stderr)
    errs = sum(1 for p in model.problems if p.level == "E")
    warns = sum(1 for p in model.problems if p.level == "W")
    return 1 if errs or (a.strict and warns) else 0


def cmd_compare(a) -> int:
    before, after = Corpus(a.before), Corpus(a.after)
    rows, p1, p2, pre = [], 0, 0, 0
    for sid, s in after.sc.items():
        b = before.sc.get(sid)
        if not b:
            continue
        db, da = parse_dep(b["dep"]), parse_dep(s["dep"])
        if db["cls"] == "X":
            continue  # T.B.D / empty before: not pre-filled
        pre += 1
        ib = {x[0] for x in db["refs"]} | set(db["legacy"])
        ia = {x[0] for x in da["refs"]} | set(da["legacy"])
        if ib == ia:
            p1 += 1
        else:
            p2 += 1
            rem, add = sorted(ib - ia), sorted(ia - ib)
            kind = "retargeted" if rem and add else "over-link removed" if rem else "missing link added"
            rows.append([sid, "; ".join(sorted(ib)) or "None", "; ".join(sorted(ia)) or "None", kind])
    print(f"P (pre-filled, not T.B.D) = {pre}; P1 (same target set, kept) = {p1}; P2 (target set changed) = {p2}; check P = P1 + P2: {pre == p1 + p2}")
    print("")
    print(md_table(["Scenario", "Before (IDs)", "After (IDs)", "Kind"], rows) if rows else "(no P2)")
    return 0


def clean_quote(s: str) -> str:
    s = re.sub(r"<br\s*/?>", " ", s)
    s = s.replace(";", ",").replace('"', "'").replace("|", "/")
    return re.sub(r"\s+", " ", s).strip()


def cmd_build_mapping(a) -> int:
    """decisions.json -> mapping.json. The Given quotes are copied verbatim from the parsed atoms (never retyped)."""
    corpus = Corpus(a.files)
    dec = json.loads(Path(a.decisions).read_text(encoding="utf-8"))
    mapping, errs = OrderedDict(), []
    for sid in corpus.sc:
        if sid not in dec:
            continue
        d, s = dec[sid], corpus.sc[sid]
        atoms = given_atoms(s, corpus)
        if d.get("none"):
            if d.get("links") or d.get("nfr") or d.get("gaps"):
                errs.append(f"{sid}: 'none' cannot be combined with links/nfr/gaps")
            mapping[sid] = "None"
            continue
        refs, seen = [], set()
        for ln in d.get("links", []):
            try:
                txt = " AND ".join(clean_quote(atoms[i - 1]["text"]) for i in ln["atoms"])
            except (IndexError, KeyError, TypeError):
                errs.append(f"{sid}: bad atom index in link to {ln.get('to')} (this scenario has {len(atoms)} atoms)")
                continue
            if ln["to"] in seen:
                errs.append(f"{sid}: {ln['to']} listed twice: merge the atoms in one link")
            seen.add(ln["to"])
            refs.append((ln["to"], f"{ln['to']} ({ln['type']}) {EM} {txt}"))
        for nf in d.get("nfr", []):
            if nf["to"] in seen:
                errs.append(f"{sid}: {nf['to']} listed twice")
            seen.add(nf["to"])
            refs.append((nf["to"], f"{nf['to']} ({nf['type']}) {EM} {clean_quote(nf['note'])}"))
        refs.sort(key=lambda r: (r[0].startswith("LD_NFR_"), r[0]))
        gaps = []
        for g in d.get("gaps", []):
            try:
                gaps.append(f'"{clean_quote(atoms[g["atom"] - 1]["text"])}" ({g["type"]}): GAP {g["q"]}')
            except (IndexError, KeyError, TypeError):
                errs.append(f"{sid}: bad gap atom index {g.get('atom')}")
        if not refs and not gaps:
            errs.append(f"{sid}: decision has no links/nfr/gaps and no 'none': true")
        mapping[sid] = "; ".join([r[1] for r in refs] + gaps)
    for sid in dec:
        if sid not in corpus.sc:
            errs.append(f"{sid}: not a scenario of the given files")
    for e in errs:
        print("ERROR " + e, file=sys.stderr)
    if errs:
        return 1
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(mapping, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[build-mapping] {len(mapping)} entr(y/ies) -> {a.out}; next: update_dependency_field.py --mapping {a.out}")
    return 0


# ----------------------------------------------------------------------------- selftest
SYN = """# LD
Software Requirement Specification - Syn

# 3 Functional Requirements
## 3.1 Condition definition

| # | Condition | Description |
| --- | --- | --- |
| 1 | The session is in LIVE state | 1. Session state = LIVE. 2. ASR is running. |

## 3.2 FeatA
### 3.2.1 FeatA - one
ID: LD_FeatA_UC_001<br>
Description: The SW shall one.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 a

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_FeatA_UC_001_SC_MAIN_001 |
| Description | Given | The session is in LIVE state |
| | When | x |
| | Then | The SW shall set the cart to Ready |
| Input Data | State | Session state = LIVE |
| Output Data | State | Cart state = Ready |
| Dependency | | {dep_a} |

### 3.2.2 FeatA - two
ID: LD_FeatA_UC_002<br>
Description: The SW shall two.

#### 3.2.2.1 Main Scenario
##### 3.2.2.1.1 b

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_FeatA_UC_002_SC_MAIN_001 |
| Description | Given | Cart state = Ready |
| | When | y |
| | Then | The SW shall set Session state = LIVE |
| Input Data | State | Cart state = Ready |
| Output Data | State | Session state = LIVE |
| Dependency | | {dep_b} |

# 4 Non-functional Requirements
"""


def cmd_selftest(a) -> int:
    ok = fail = 0

    def check(name: str, cond: bool):
        nonlocal ok, fail
        if cond:
            ok += 1
            print(f"PASS {name}")
        else:
            fail += 1
            print(f"FAIL {name}")

    with tempfile.TemporaryDirectory() as td:
        def build(dep_a: str, dep_b: str, name="syn.md") -> Model:
            p = Path(td) / name
            p.write_text(SYN.format(dep_a=dep_a, dep_b=dep_b), encoding="utf-8")
            return Model(Corpus([str(p)]))

        A = "LD_FeatA_UC_001_SC_MAIN_001"
        B = "LD_FeatA_UC_002_SC_MAIN_001"
        m = build("None", "None")
        check("parse: 2 scenarios, 2 UCs, 1 condition", len(m.c.sc) == 2 and len(m.c.uc) == 2 and len(m.c.files[0]["conditions"]) == 1)
        check("class A for None/None", len(m.classes["A"]) == 2)
        at = given_atoms(m.c.sc[A], m.c)
        check("condition expanded into 2 atoms", [x["text"] for x in at] == ["Session state = LIVE", "ASR is running"])
        cand = find_candidates(at[0], m.c.sc[A], m.c)
        check("candidate: state-eq producer found", bool(cand) and cand[0]["id"] == B and cand[0]["kind"] == "state-eq")
        m = build(f"{B} (State) {EM} Session state = LIVE", f"{A} (State) {EM} Cart state = Ready")
        check("cycle A<->B detected (scenario + UC level)", len(m.cycles_sc) >= 1 and len(m.cycles_uc) >= 1)
        check("cycle is an error", any(p.code == "E-CYCLE-UC" for p in m.problems))
        m = build("None", f"{A} (State) {EM} Cart state = Ready")
        check("acyclic: no cycle, class B for B-scenario", not m.cycles_sc and m.classes["B"] == [B])
        _o, lv = topo(m.uc_ids, m.uc_deps)
        check("UC levels 0 and 1", lv["LD_FeatA_UC_001"] == 0 and lv["LD_FeatA_UC_002"] == 1)
        check("swe2 view mirrors the explicit edge", swe2_view(m.c)[0]["uc_order"] == ["LD_FeatA_UC_001", "LD_FeatA_UC_002"])
        m = build("T.B.D", "None")
        check("T.B.D -> class X + E-FORMAT", m.classes["X"] == [A] and any(p.code == "E-FORMAT" for p in m.problems))
        m = build("LD_FeatA_UC_002_SC_MAIN_001", "None")
        check("legacy ID-only -> class L + W-LEGACY", m.classes["L"] == [A] and any(p.code == "W-LEGACY" for p in m.problems))
        class _Fake:
            sc = {"K": {"id": "K", "type": "ALTERNATE", "file": "f", "in_state": "Session state = PRECHECK", "out_state": "Session state = PRECHECK",
                        "then": "", "out_data": ""},
                  "P": {"id": "P", "type": "MAIN", "file": "f", "in_state": "Session state = DRAFT", "out_state": "Session state = PRECHECK",
                        "then": "", "out_data": ""}}
        got = find_candidates({"text": "Session state = PRECHECK"}, {"id": "Z", "file": "f"}, _Fake())
        check("candidates: a scenario that only KEEPS a state is not a producer", [g["id"] for g in got] == ["P"])
        m = build(f"LD_FeatA_UC_009_SC_MAIN_001 (State) {EM} x", "None")
        check("dangling target -> E-DANGLING", any(p.code == "E-DANGLING" for p in m.problems))
        m = build(f'"Last saved script exists" (Data): GAP Q-spec-01', "None")
        check("gap-only -> class D", m.classes["D"] == [A])
        m = build(f'{B} (State) {EM} Session state = LIVE; "Last saved script exists" (Data): GAP Q-spec-01', "None")
        check("link+gap -> class C", m.classes["C"] == [A])
        m = build(f"{B} (State) {EM} needs {A} done", "None")
        check("ID inside quote -> E-IDINQUOTE", any(p.code == "E-IDINQUOTE" for p in m.problems))
        m = build(f"{A} (State) {EM} self", "None")
        check("self reference -> E-SELF", any(p.code == "E-SELF" for p in m.problems))
        m = build(f"{B} (Weird) {EM} x", "None")
        check("unknown Type -> E-TYPE", any(p.code == "E-TYPE" for p in m.problems))
        check("swe2_dep_ucs: SC id -> parent UC, NFR ignored", swe2_dep_ucs(f"{B} (State) {EM} x; LD_NFR_PERFORMANCE_001 (NFR-Timing) {EM} y") == ["LD_FeatA_UC_002"])
        # update tool: grammar validation through the real CLI
        upd = Path(__file__).with_name("update_dependency_field.py")
        p = Path(td) / "syn.md"
        p.write_text(SYN.format(dep_a="T.B.D", dep_b="T.B.D"), encoding="utf-8")
        mp = Path(td) / "map.json"
        mp.write_text(json.dumps({A: f"{B} (State) {EM} Session state = LIVE", B: "None"}, ensure_ascii=False), encoding="utf-8")
        outdir = Path(td) / "out"
        r = subprocess.run([sys.executable, "-I", str(upd), "--files", str(p), "--mapping", str(mp), "--outdir", str(outdir)],
                           capture_output=True, text=True, encoding="utf-8")
        check("update tool: valid mapping -> exit 0, source untouched",
              r.returncode == 0 and "T.B.D" in p.read_text(encoding="utf-8") and (outdir / "syn.md").exists())
        mp.write_text(json.dumps({A: "T.B.D", B: "None"}), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(upd), "--files", str(p), "--mapping", str(mp), "--outdir", str(outdir / "x")],
                           capture_output=True, text=True, encoding="utf-8")
        check("update tool: T.B.D value rejected, nothing written", r.returncode == 1 and not (outdir / "x" / "syn.md").exists())
    print(f"\nselftest: {ok} passed, {fail} failed")
    return 1 if fail else 0


# ----------------------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("extract", "candidates", "graph"):
        sp = sub.add_parser(name)
        sp.add_argument("--files", nargs="+", required=True, help="every SRS file of the corpus (cross-file IDs are resolved among them)")
        if name != "graph":
            sp.add_argument("--scope", nargs="*", help="file NAMES to update (others are read-only 'Then store')")
        if name == "extract":
            sp.add_argument("--atoms", action="store_true", help="also print the Given atoms (Step 1)")
            sp.add_argument("--json", help="write the parsed store as JSON")
            sp.add_argument("--ids-out", help="write all IDs (for check_srs.py --known-ids)")
        if name == "candidates":
            sp.add_argument("--sc", nargs="*", help="only these scenario IDs")
        if name == "graph":
            sp.add_argument("--format", choices=["text", "json"], default="text")
            sp.add_argument("--out", help="also write the result to this file")
            sp.add_argument("--split", choices=["auto", "none", "feature"], default="auto")
            sp.add_argument("--sections", default="all", help="comma list of: " + ",".join(SECTION_KEYS) + " (default all)")
            sp.add_argument("--swe2-view", action="store_true", help="append the per-file view of the SWE.2 consumer")
            sp.add_argument("--strict", action="store_true", help="warnings count as errors")
    sp = sub.add_parser("build-mapping")
    sp.add_argument("--files", nargs="+", required=True)
    sp.add_argument("--decisions", required=True, help="decisions.json (see prompts/03_output.md)")
    sp.add_argument("--out", required=True, help="mapping.json for update_dependency_field.py")
    sp = sub.add_parser("compare")
    sp.add_argument("--before", nargs="+", required=True, help="source SRS files (before Step 3)")
    sp.add_argument("--after", nargs="+", required=True, help="updated copies (after Step 3)")
    sub.add_parser("selftest")
    a = ap.parse_args()
    try:
        return {"extract": cmd_extract, "candidates": cmd_candidates, "graph": cmd_graph, "compare": cmd_compare, "build-mapping": cmd_build_mapping, "selftest": cmd_selftest}[a.cmd](a)
    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
