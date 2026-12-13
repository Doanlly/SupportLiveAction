#!/usr/bin/env python3
"""Back-fill the execution results into the test case specification of a component.

Part of the gen-test-report skill (step 2).  Pipeline: gen-test-case -> gen-test-code -> gen-test-report.

Usage (from the agent folder):
    py -I skills\\gen-test-report\\scripts\\fill_testcase_results.py <Component> [--root <ws>] [--module <m>]
                                                                   [--out-dir <dir>] [--results-dir <dir>]

For every row of <out-dir>/_work/LD_SWE4_UnitTestcase_<C>_rows.json (evaluation = Planned / Manual as
written by gen-test-case) the executed JUnit testcase(s) are looked up (ld_common.find_testcases:
normalised method name, or the row ID token inside the reported name / @DisplayName / parameterized
name) and the row gets (mapping spec section 13):

  evaluation     Pass / Fail / Blocked from the JUnit XML; Planned when no test ran
                 (Device / Manual rows: from <out-dir>/_work/..._manual_results.json when the owner
                 recorded a result there, else Manual)
  tested_on      date of <testsuite timestamp> (ISO YYYY-MM-DD); "" for Planned / Manual
  actual_result  "Result:\\n<numbered lines>\\nEvidence: <xml path> (...)"; "" for Planned / Manual

The rows JSON is updated in place and the Markdown test case specification is regenerated.
manual_results.json format:  {"SWUT_x_001": {"evaluation": "Pass|Fail", "date": "YYYY-MM-DD",
                              "result": "p95 = 212 ms on 5 devices", "evidence": "docs/.../latency.csv"}}
"""
import argparse
import datetime
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_lib"))
from ld_common import (Paths, add_common_args, fail, find_testcases, load_junit, load_rows, read,  # noqa: E402
                       row_status, test_of, validate_rows, warn, write)
from ld_render import render_testcases  # noqa: E402

# trailing source notes belong to the expectation, not to the observed result
ANNOTATION = re.compile(r"\s*\((?:[^()]*\b(?:SDD|initial value|unchanged)\b[^()]*)\)\s*$")


def html_line(module_dir, results_dir, fqcn, tc_name):
    """1-based line of the testcase cell in Gradle's HTML class report, or None (best effort)."""
    page = module_dir / "build" / "reports" / "tests" / results_dir.name / "classes" / (fqcn + ".html")
    if not page.is_file():
        return None, None
    esc = html.escape(tc_name, quote=False)
    for i, line in enumerate(read(page).splitlines(), start=1):
        if esc in line and "<td" in line:
            return page, i
    return page, None


def result_lines(row, hits):
    bad = [t for t in hits if t["status"] == "fail"]
    if bad:
        t = bad[0]
        extra = " (%d of %d invocations failed)" % (len(bad), len(hits)) if len(hits) > 1 else ""
        return "Fail", "1. Test failed: %s%s" % (t["message"], extra)
    if any(t["status"] == "skipped" for t in hits):
        return "Blocked", "1. Test skipped (@Disabled) - not executed"
    lines = [ANNOTATION.sub("", ln) if re.match(r"^\d+\. ", ln) else ln for ln in row["expected_result"].split("\n")]
    return "Pass", "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(ap)
    ap.add_argument("--results-dir", default="", help="folder with TEST-*.xml (default: auto-detected under the module build/test-results)")
    ap.add_argument("--rows", default="")
    args = ap.parse_args()
    paths = Paths(args)
    data = load_rows(Path(args.rows) if args.rows else paths.rows_json)
    rows = data["rows"]
    results = paths.results_dir(args.results_dir)
    if results is None or not any(Path(results).glob("TEST-*.xml")):
        fail("no JUnit XML under %s - run `gradlew :%s:test` first (RUN mode) or skip this step in STATIC mode"
            % (paths.module_dir / "build" / "test-results", paths.module))
    results = Path(results)
    suites = load_junit(results)
    manual = json.loads(read(paths.manual_json)) if paths.manual_json.is_file() else {}

    counts = {"Pass": 0, "Fail": 0, "Blocked": 0, "Planned": 0, "Manual": 0}
    matched = set()
    for row in rows:
        if row["test_method"] != "Auto":
            rec = manual.get(row["name"])
            if rec and rec.get("evaluation") in ("Pass", "Fail") and rec.get("date") and rec.get("evidence"):
                lines = rec.get("result") or ("; ".join(row["expected_result"].split("\n")) if rec["evaluation"] == "Pass" else "see evidence")
                body = "1. %s" % lines if rec["evaluation"] == "Pass" else "1. Test failed: %s" % lines
                row.update(evaluation=rec["evaluation"], tested_on=rec["date"],
                           actual_result="Result:\n%s\nEvidence: %s" % (body, rec["evidence"]))
            else:
                row.update(evaluation="Manual", tested_on="", actual_result="")
            counts[row["evaluation"]] += 1
            continue
        hits = find_testcases(row, suites)
        status = row_status(hits)
        if status is None:
            row.update(evaluation="Planned", actual_result="", tested_on="")
            counts["Planned"] += 1
            continue
        cls, _ = test_of(row)
        suite = suites[cls]
        for t in hits:
            matched.add((cls, t["name"]))
        evaluation, result = result_lines(row, hits)
        ev = "%s (testcase %s%s)" % (paths.rel(suite["xml"][0]),
                                      "\"%s\"" % hits[0]["name"] if len(hits) == 1 else "%d invocations, first \"%s\"" % (len(hits), hits[0]["name"]),
                                      ", time %ss" % hits[0]["time"] if len(hits) == 1 and hits[0]["time"] else "")
        page, line_no = html_line(paths.module_dir, results, suite["fqcn"], hits[0]["name"])
        if page and line_no:
            ev += "; HTML %s line %d" % (paths.rel(page), line_no)
        date = (suite["timestamp"] or "")[:10] or datetime.date.today().isoformat()
        row.update(evaluation=evaluation, tested_on=date, actual_result="Result:\n%s\nEvidence: %s" % (result, ev))
        counts[evaluation] += 1

    designed = {test_of(r)[0] for r in rows if r["test_method"] == "Auto"}
    xml_total = sum(len(s["testcases"]) for c, s in suites.items() if c in designed)
    unmatched = sorted("%s.%s" % (c, t["name"]) for c, s in suites.items() if c in designed
                       for t in s["testcases"] if (c, t["name"]) not in matched)
    validate_rows(data)
    write(paths.rows_json, json.dumps(data, ensure_ascii=False, indent=1))
    write(paths.testcase_md, render_testcases(data, rows_json_rel=paths.rel(paths.rows_json)))
    print("results: %s" % results)
    print("evaluation: %s" % json.dumps(counts))
    print("JUnit XML testcases of the designed classes: %d; matched to rows: %d; unmatched: %d"
          % (xml_total, len(matched), len(unmatched)))
    if unmatched:
        warn("executed tests with no designed row: %s" % unmatched)
    print("updated %s and %s" % (paths.rows_json.as_posix(), paths.testcase_md.as_posix()))


if __name__ == "__main__":
    main()
