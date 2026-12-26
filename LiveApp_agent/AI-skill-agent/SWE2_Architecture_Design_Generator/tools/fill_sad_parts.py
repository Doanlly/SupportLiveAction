#!/usr/bin/env python3
"""fill_sad_parts.py - write MANY scenario matrices / T-SEQ blocks into a SAD in one call (stdlib only).

It applies exactly the same insert/update logic as tools/write_matrix.py and tools/write_sequence.py (it imports
their functions), so a block written here is byte-identical to one written there. Purpose: a SAD has up to ~90
scenarios (matrix + T-SEQ each); one call per block is too many tool calls.

Parts file format (UTF-8). Each block starts with a marker line, content runs to the next marker or end of file:

  @@MATRIX LD_Feature_UC_001_SC_MAIN_001        (use  @@MATRIX INIT  for the Initialization matrix)
  **Scenario ID:** ...<br>
  **Sequence ID:** ...<br>
  **Description:** ...

  | Step | ... |
  ...
  @@SEQUENCE LD_Feature_UC_001_SQ_001
  #### Sequence: LD_Feature_UC_001_SQ_001 - <title>   (Scenario: LD_Feature_UC_001_SC_MAIN_001)
  Participants: P1=...
  Input States: ...
  | # | From | To | Message (Interface.method) | Args -> Return | Kind | Fragment | Note |
  ...

Usage:
  py -3 -I -X utf8 tools/fill_sad_parts.py --sad ../../docs/SWE.2/LD_SWE2_SAD_X.md --parts <file> [--check] [--dry-run]

  --check    after writing, run verify_sequence on every SEQUENCE written (errors make the exit code 1)
  --dry-run  parse and validate, write nothing
Blocks are applied in file order; a failing block is reported and the others still run. Exit 0 only if all
blocks were written (and, with --check, all sequences verified). Lines starting with "@@" inside a block are not allowed.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sad_text_lib as L  # noqa: E402
import write_matrix as WM  # noqa: E402
import write_sequence as WS  # noqa: E402

MARK = re.compile(r"^@@(MATRIX|SEQUENCE)[ \t]+(\S+)[ \t]*$")


def parse_parts(text):
    blocks = []
    cur = None
    for ln in L.to_lf(text).split("\n"):
        m = MARK.match(ln)
        if m:
            cur = {"kind": m.group(1), "id": m.group(2), "lines": []}
            blocks.append(cur)
        elif ln.startswith("@@"):
            raise ValueError("unknown marker line: %r (use @@MATRIX <id> or @@SEQUENCE <id>)" % ln[:60])
        elif cur is not None:
            cur["lines"].append(ln)
        elif ln.strip():
            raise ValueError("text before the first marker: %r" % ln[:60])
    for b in blocks:
        b["content"] = "\n".join(b["lines"]).strip("\n")
    return blocks


def main():
    L.force_utf8()
    ap = argparse.ArgumentParser(description="Write many matrix / T-SEQ blocks into a SAD.")
    ap.add_argument("--sad", required=True)
    ap.add_argument("--parts", required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    for p, f in ((a.sad, "--sad"), (a.parts, "--parts")):
        if not os.path.isfile(p):
            print("ERROR: %s not found: %s" % (f, p), file=sys.stderr)
            return 1
    with open(a.parts, "r", encoding="utf-8-sig") as fh:
        raw = fh.read()
    try:
        blocks = parse_parts(raw)
    except ValueError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 1
    if not blocks:
        print("ERROR: no @@MATRIX / @@SEQUENCE marker in %s" % a.parts, file=sys.stderr)
        return 1
    bad = 0
    written_seq = []
    for b in blocks:
        if not b["content"].strip():
            print("ERROR: empty block %s %s" % (b["kind"], b["id"]), file=sys.stderr)
            bad += 1
            continue
        # a block ends at a heading, a '---' line or an HTML comment in write_matrix/write_sequence: refuse such lines
        # inside the content (the block would be silently cut). The first line of a SEQUENCE block is its own '#### Sequence:' header.
        body = b["lines"] if b["kind"] == "MATRIX" else [l for l in b["lines"] if not l.startswith("#### Sequence:")]
        cut = [l for l in body if re.match(r"^\s*---+\s*$|^\s*<!--|^#{1,6}\s", l)]
        if cut:
            print("ERROR: %s %s contains a line that would end the block (heading, '---' or '<!--'): %r" % (b["kind"], b["id"], cut[0][:60]), file=sys.stderr)
            bad += 1
            continue
        try:
            if b["kind"] == "MATRIX":
                mode = WM.write_matrix(a.sad, b["id"], b["content"], None, a.dry_run)
            else:
                mode = WS.write_sequence(a.sad, b["id"], b["content"], a.dry_run)
                written_seq.append(b["id"])
            print("OK: %s %s %s%s" % (b["kind"], b["id"], mode, " (dry-run)" if a.dry_run else ""))
        except ValueError as e:
            print("ERROR: %s %s: %s" % (b["kind"], b["id"], e), file=sys.stderr)
            bad += 1
    if a.check and not a.dry_run and written_seq:
        import verify_sequence as V
        for sid in written_seq:
            res, err = V.verify_text(a.sad, sid)
            if err:
                print("ERROR: verify %s: %s" % (sid, err), file=sys.stderr)
                bad += 1
                continue
            s = res["summary"]
            if not s["ok"]:
                V.print_text(res)
                bad += 1
            else:
                print("VERIFIED: %s" % sid)
    print("fill_sad_parts: %d block(s), %d error(s)" % (len(blocks), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
