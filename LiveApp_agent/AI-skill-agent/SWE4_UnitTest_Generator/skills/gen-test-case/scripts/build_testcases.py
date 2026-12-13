#!/usr/bin/env python3
"""Validate a rows JSON and render the Markdown test case specification.

Part of the gen-test-case skill (step 6).  The output is TEXT-ONLY Markdown
(docs/SWE.4/<Component>/LD_SWE4_UnitTestcase_<Component>.md), rendered from the rows JSON.

Usage (from the agent folder):
    py -I skills\\gen-test-case\\scripts\\build_testcases.py <Component> [--root <ws>] [--out-dir <dir>]
                                                           [--rows <rows.json>] [--check-only]

  --rows      read the rows JSON from this path (default <out-dir>/_work/LD_SWE4_UnitTestcase_<C>_rows.json);
              when it lives elsewhere a validated copy is written to the default location.
  --check-only  validate only, write nothing.

Validation (fails with a precise message, never hand-edit the Markdown):
  name pattern SWUT_<method>_<NNN>, unique names, Test Design Method / Test Type vocab and pairing,
  test_method Auto|Device|Manual, Tester/Reviewer empty, Description has "● Test target"/"● Objective",
  Verifies = SDD Method ID | placeholder | empty (non-software-unit), Pre-Action / Expected result
  numbered, Evaluation vocab, Planned/Manual rows without Actual result / Tested On, executed rows
  with "Result:" + "Evidence:" and an ISO date, requirement_refs = SRS IDs.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_lib"))
from ld_common import Paths, add_common_args, fail, load_rows, read, validate_rows, write  # noqa: E402
from ld_render import render_testcases  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(ap)
    ap.add_argument("--rows", default="")
    ap.add_argument("--check-only", action="store_true")
    args = ap.parse_args()
    paths = Paths(args)
    src = Path(args.rows) if args.rows else paths.rows_json
    data = load_rows(src)
    if data.get("component") != paths.component:
        fail('rows JSON component %r != %r' % (data.get("component"), paths.component))
    rows = validate_rows(data)
    print("rows JSON OK: %d rows (%s)" % (len(rows), src))
    if args.check_only:
        return
    if src.resolve() != paths.rows_json.resolve():
        write(paths.rows_json, json.dumps(data, ensure_ascii=False, indent=1))
        print("copied to", paths.rows_json)
    text = render_testcases(data, rows_json_rel=paths.rel(paths.rows_json))
    write(paths.testcase_md, text)
    print("OK: wrote " + paths.testcase_md.as_posix())
    for label, key in (("test design method", "test_design_method"), ("test type", "test_type"),
                       ("test method", "test_method"), ("evaluation", "evaluation")):
        print("%s: %s" % (label, json.dumps(dict(Counter(r[key] for r in rows)), ensure_ascii=False)))
    flagged = [(r["name"], r["confidence_flag"]) for r in rows if not r["confidence_flag"].startswith("HIGH")]
    if flagged:
        print("non-HIGH flags:")
        for name, flag in flagged:
            print("  - %s: %s" % (name, flag))
    else:
        print("non-HIGH flags: none")


if __name__ == "__main__":
    main()
