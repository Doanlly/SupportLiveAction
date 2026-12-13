#!/usr/bin/env python3
"""Parse a SWE.3 SDD (Markdown text tables) into the structured reference gen-test-case works from.

Part of the gen-test-case skill (step 2).  Prints a unit / method / signal summary and, with
--json, writes the full structure.  --check lists SDD problems that would weaken the tests
(missing Method ID, unit without SRS reference, method without Return/Post/Error rows, ...).

Usage (from the agent folder):
    py -I skills\\gen-test-case\\scripts\\sdd_parse.py Matcher [--root <workspace>] [--json <out.json>] [--check]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_lib"))
from ld_common import Paths, add_common_args, fail, write  # noqa: E402
from ld_sdd import check_sdd, parse_sdd  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(ap)
    ap.add_argument("--json", default="", help="write the full parsed structure to this file")
    ap.add_argument("--check", action="store_true", help="print SDD sanity findings (exit 1 when any)")
    ap.add_argument("--unit-chapter", default="3", help="SDD chapter holding the ## <n>.x <Unit> sections")
    args = ap.parse_args()
    paths = Paths(args)
    if not paths.sdd.is_file():
        fail("SDD not found: %s" % paths.sdd)
    doc = parse_sdd(paths.sdd, args.unit_chapter)
    print("SDD: %s  (project %s, version %s)" % (paths.sdd.as_posix(), doc["cover"]["project_code"] or "?",
                                                 doc["cover"]["version"] or "?"))
    print("units: %d  non-unit elements: %d  sequences: %d  scenarios: %d  signals: %d  mapping rows: %d"
          % (len(doc["units"]), len(doc["non_units"]), len(doc["sequences"]), len(doc["scenarios"]),
             len(doc["signals"]), len(doc["mapping"])))
    for u in doc["units"]:
        print("- %s  %s  (section %s, SRS: %s)" % (u["unit_id"] or "?", u["name"], u["section"] or "-",
                                                  ", ".join(u["req_refs"]) or "-"))
        print("    internal state: %d  algorithms: %d  state machines: %d"
              % (len(u["internal_state"]), len(u["algorithms"]), len(u["state_machines"])))
        for m in u["methods"]:
            print("    %s  %s  ret=%d post=%d err=%d" % (m["method_id"] or "?", m["signature"] or m["name"],
                                                         len(m["return_values"]), len(m["post"]), len(m["errors"])))
    for s in doc["signals"]:
        p = s["parsed"]
        rng = ("%s..%s" % (p["min"], p["max"])) if p["kind"] == "numeric" else (
            "/".join(p["values"]) if p["kind"] == "enum" else p["text"])
        print("  signal %s %s [%s]" % (s["signal_id"], s["name"], rng))
    if args.json:
        write(args.json, json.dumps(doc, ensure_ascii=False, indent=1))
        print("wrote", args.json)
    findings = check_sdd(doc)
    if args.check:
        print("check: %s" % ("OK" if not findings else "%d finding(s)" % len(findings)))
        for f in findings:
            print("  - " + f)
        sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
