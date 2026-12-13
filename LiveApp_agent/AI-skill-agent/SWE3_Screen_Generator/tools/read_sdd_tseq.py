#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
read_sdd_tseq.py — Trích bảng T-SEQ (TEXT_ONLY_OUTPUT_POLICY §3) trong SWE.3 SDD Markdown thành "logic digest" cho /generate-screen-logic.
stdlib only, không mạng, không đọc sơ đồ/ảnh.

Mỗi mục `#### Sequence: <SEQ_ID> — <tên>  (Scenario: <SC_ID>)` kèm bảng
`| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |`.
Với --screen <Composable> --viewmodel <ViewModel>, mỗi hàng From=screen,To=viewmodel là một OP (method của ViewModel); các hàng
sau đó cho tới OP kế tiếp, có From=viewmodel, là: lời gọi UseCase (To khác screen) hoặc phát UiState/UiEffect (To = screen).

  py -I tools/read_sdd_tseq.py docs/SWE.3/Live/LD_SWE3_SDD_Live.md --screen LiveScreen --viewmodel LiveViewModel [--out output/live.sdd.md] [--json]
Thoát 0 nếu tìm thấy ≥ 1 OP; 2 nếu không (SDD chưa có T-SEQ cho màn này → /generate-screen-logic phải DỪNG và báo SDD-GAP).
"""
import argparse
import io
import json
import re
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

HEAD = ["#", "From", "To", "Message", "Args", "Kind", "Fragment", "Note"]


def split_row(line):
    s = line.strip().strip("|")
    return [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", s)]


def parse_sequences(text):
    seqs, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        m = re.match(r"^#{3,5}\s+Sequence:\s*(\S+)\s*[—–-]\s*(.*?)\s*(?:\(Scenario:\s*([^)]*)\))?\s*$", lines[i])
        if not m:
            i += 1
            continue
        seq = {"id": m.group(1), "name": m.group(2), "scenario": (m.group(3) or "").strip(), "rows": []}
        i += 1
        while i < len(lines) and not lines[i].lstrip().startswith("|"):
            if re.match(r"^#{1,5}\s", lines[i]):
                break
            i += 1
        if i < len(lines) and lines[i].lstrip().startswith("|"):
            i += 2  # header + separator
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                cells = (split_row(lines[i]) + [""] * 8)[:8]
                seq["rows"].append(dict(zip(HEAD, cells)))
                i += 1
        seqs.append(seq)
    return seqs


def method_of(msg):
    """onEvent(PanicClicked) → 'PanicClicked' (op key = tên UiEvent); method khác → tên method."""
    e = re.match(r"\s*(?:[\w.]*\.)?onEvent\s*\(\s*(?:[\w.]*\.)?(\w+)", msg)
    if e:
        return e.group(1)
    m = re.match(r"\s*(?:[\w.]*\.)?(\w+)\s*\(", msg)
    return m.group(1) if m else msg.strip()


def digest(seqs, screen, vm):
    out = []
    for s in seqs:
        ops, cur = [], None
        for r in s["rows"]:
            if r["From"] == screen and r["To"] == vm:
                cur = {"op": method_of(r["Message"]), "seq_no": r["#"], "message": r["Message"], "calls": [], "emits": [],
                       "fragments": []}
                ops.append(cur)
            elif cur is not None and r["From"] == vm:
                if r["To"] == screen:
                    cur["emits"].append({"no": r["#"], "message": r["Message"], "kind": r["Kind"], "note": r["Note"]})
                elif r["To"] not in ("", "—", "-"):
                    cur["calls"].append({"no": r["#"], "to": r["To"], "message": r["Message"], "args_return": r["Args"],
                                         "kind": r["Kind"], "fragment": r["Fragment"]})
            if cur is not None and r["Fragment"] not in ("", "—", "-"):
                cur["fragments"].append(f"{r['#']}: {r['Fragment']}")
        if ops:
            out.append({"seq": s["id"], "name": s["name"], "scenario": s["scenario"], "ops": ops})
    return out


def to_markdown(d, screen, vm):
    L = [f"# SDD digest — {screen} ↔ {vm}", ""]
    for s in d:
        L += [f"## {s['seq']} — {s['name']} (Scenario: {s['scenario'] or '—'})", "",
              "| Op (method VM) | SEQ # | UseCase calls (To.message : Args → Return) | Phát UiState/UiEffect | Fragment |",
              "|---|---|---|---|---|"]
        for o in s["ops"]:
            calls = "; ".join(f"{c['to']}.{c['message']} : {c['args_return']}" for c in o["calls"]) or "—"
            emits = "; ".join(e["message"] for e in o["emits"]) or "—"
            L.append(f"| {o['op']} | {o['seq_no']} | {calls} | {emits} | {'; '.join(o['fragments']) or '—'} |")
        L.append("")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sdd")
    ap.add_argument("--screen", required=True)
    ap.add_argument("--viewmodel", required=True)
    ap.add_argument("--out")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    text = io.open(a.sdd, encoding="utf-8").read()
    seqs = parse_sequences(text)
    d = digest(seqs, a.screen, a.viewmodel)
    if not seqs:
        print("WARN: SDD không có mục `#### Sequence:` + bảng T-SEQ")
    n_ops = sum(len(s["ops"]) for s in d)
    body = json.dumps(d, ensure_ascii=False, indent=2) if a.json else to_markdown(d, a.screen, a.viewmodel)
    if a.out:
        with io.open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(body + "\n")
        print(f"WROTE {a.out} ({len(seqs)} SEQ, {n_ops} op)")
    else:
        print(body)
    return 0 if n_ops else 2


if __name__ == "__main__":
    sys.exit(main())
