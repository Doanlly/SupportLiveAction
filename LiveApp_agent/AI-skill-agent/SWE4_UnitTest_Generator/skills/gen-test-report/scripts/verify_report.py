#!/usr/bin/env python3
"""Verify a generated SWE.4 Unit Test Report (Markdown) - re-reads everything from disk.

Part of the gen-test-report skill.

Usage (from the agent folder):
    py -I skills\\gen-test-report\\scripts\\verify_report.py <Component> [--root <ws>] [--out-dir <dir>]
                                                            [--no-recompute] [--strict]

Check groups (the report is delivered only when the script prints `RESULT: PASS`)
  1. template fidelity  : headings equal the template's, no {{placeholder}} / [placeholder] text left,
                          the report equals a fresh render of its data JSON (= no hand edits)
  2. text-only policy   : no ```plantuml/mermaid/dot/uml block, no image link, no .puml/.png/.svg/.mmd next to the report
  3. row arithmetic     : per unit Total TC = Pass+Fail+Blocked+Planned+Manual; Unit Result rule
                          (Pass only without Fail/Blocked/Planned); coverage in 0..100 or n/a; gate consistent
  4. summary            : every §2 number recomputed from the §3 table; verdict recomputed
  5. rows JSON          : rows JSON validates and its evaluation counts equal the report
  6. reproducibility    : the data JSON is re-collected from the RAW evidence (rows JSON + JUnit XML + Kover XML,
                          same parameters) and must be identical (skipped in static mode / with --no-recompute)
  WARN (never fails unless --strict): Fail without defect ID, coverage below target, tests without a row,
  SRS IDs without a test, Manual rows pending, static mode.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_lib"))
import build_report as br  # noqa: E402
from ld_common import DIAGRAM_TOKENS, Paths, add_common_args, fail, load_rows, parse_md_tables, pct, read, validate_rows  # noqa: E402


def num(v):
    return None if v in ("n/a", "", None) else float(v)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(ap)
    ap.add_argument("--no-recompute", action="store_true", help="skip the raw-evidence reproducibility check")
    ap.add_argument("--strict", action="store_true", help="treat warnings as failures")
    args = ap.parse_args(argv)
    paths = Paths(args)
    for f in (paths.report_md, paths.data_json):
        if not f.is_file():
            fail("not found: %s (run build_report.py first)" % f)
    text, data = read(paths.report_md), json.loads(read(paths.data_json))
    problems, warns = [], []

    print("1) template fidelity")
    tpl = read(br.TEMPLATE).replace("{{component}}", paths.component)
    want = [l for l in tpl.splitlines() if re.match(r"^#{1,2} ", l)]
    got = [l for l in text.splitlines() if re.match(r"^#{1,2} ", l)]
    if want != got:
        problems.append("headings differ from the template:\n      want %s\n      got  %s" % (want, got))
    if "{{" in text or re.search(r"\[(?:Unit ID|Unit name|Component[^\]]*|placeholder|TBD)\]|<NEED MANUAL", text):
        problems.append("placeholder text left in the report")
    rendered = {k: v for k, v in br.render(data, paths).items()}
    fresh = read(br.TEMPLATE)
    for k, v in rendered.items():
        fresh = fresh.replace("{{%s}}" % k, v)
    if fresh.rstrip("\n") + "\n" != text:
        problems.append("report differs from a fresh render of %s (hand edit or stale data JSON) - re-run build_report.py"
                        % paths.data_json.name)
    print("   headings: %d, render identical: %s" % (len(got), fresh.rstrip("\n") + "\n" == text))

    print("2) text-only policy")
    for m in DIAGRAM_TOKENS.finditer(text):
        problems.append("diagram/image token in the report: %r" % m.group(0))
    stray = [p.name for p in paths.out_dir.rglob("*") if p.suffix.lower() in (".puml", ".png", ".svg", ".mmd", ".jpg", ".drawio")]
    if stray:
        problems.append("image/diagram files in %s: %s" % (paths.out_dir, stray))
    print("   diagram tokens: 0, stray files: %d" % len(stray))

    print("3) detailed info rows")
    tables = list(parse_md_tables(text.splitlines()))
    detail = next(((h, r) for _, h, r in tables if h == br.DETAIL_HEADERS), None)
    if detail is None:
        problems.append("Detailed info table with the standard header not found")
        detail = (br.DETAIL_HEADERS, [])
    rows = [dict(zip(detail[0], r)) for r in detail[1]]
    if len(rows) != len(data["units"]):
        problems.append("detail table has %d rows, data JSON %d units" % (len(rows), len(data["units"])))
    for r, u in zip(rows, data["units"]):
        tag = r["Unit name (SUT)"]
        t = [int(r[k]) for k in ("Total TC", "Pass", "Fail", "Blocked", "Planned", "Manual")]
        if t[0] != sum(t[1:]):
            problems.append("%s: Total TC %d != Pass+Fail+Blocked+Planned+Manual %d" % (tag, t[0], sum(t[1:])))
        rule = "Fail" if (t[2] or t[3] or t[4]) else "Pass"
        if r["Unit Result"] != rule:
            problems.append("%s: Unit Result %r, rule says %r" % (tag, r["Unit Result"], rule))
        for k in ("Statement Coverage (%)", "Branch Coverage (%)"):
            v = num(r[k])
            if v is not None and not 0.0 <= v <= 100.0:
                problems.append("%s: %s %s out of range" % (tag, k, v))
        s, b = num(r["Statement Coverage (%)"]), num(r["Branch Coverage (%)"])
        gate = "N/A" if s is None else ("MET" if s >= data["params"]["line_target"] and b >= data["params"]["branch_target"] else "BELOW")
        if r["Coverage gate"] != gate:
            problems.append("%s: Coverage gate %s, recomputed %s" % (tag, r["Coverage gate"], gate))
        if tag != u["unit_name"] or t != [u["total_tc"], u["pass"], u["fail"], u["blocked"], u["planned"], u["manual"]]:
            problems.append("%s: row differs from the data JSON" % tag)
    print("   unit rows: %d" % len(rows))

    print("4) summary recomputed from the detail table")
    summ = {}
    for _, h, r in tables:
        if h == ["Metric", "Value"]:
            summ = {a: b for a, b in r}
    tot = lambda k: sum(int(r[k]) for r in rows)  # noqa: E731
    expect = {"Total TC": tot("Total TC"), "Pass": tot("Pass"), "Fail": tot("Fail"), "Blocked": tot("Blocked"),
              "Planned": tot("Planned"), "Manual": tot("Manual"), "Units (SUT classes)": len(rows),
              "Units Passed": sum(1 for r in rows if r["Unit Result"] == "Pass"),
              "Units Failed": sum(1 for r in rows if r["Unit Result"] == "Fail")}
    for k, v in expect.items():
        if str(summ.get(k)) != str(v):
            problems.append("summary %r = %s, recomputed %s" % (k, summ.get(k), v))
    lc = [u["line_counter"] for u in data["units"] if u["line_counter"]]
    bc = [u["branch_counter"] for u in data["units"] if u["branch_counter"]]
    for label, pairs in (("Statement coverage, weighted over SUT classes (%)", lc), ("Branch coverage, weighted over SUT classes (%)", bc)):
        want_v = "%g" % pct([sum(p[0] for p in pairs), sum(p[1] for p in pairs)]) if pairs else "n/a"
        if summ.get(label) != want_v:
            problems.append("summary %r = %s, recomputed %s" % (label, summ.get(label), want_v))
    verdict = summ.get("Verdict", "")
    if data["mode"] == "static":
        ok = verdict.startswith("NOT EXECUTED")
    elif expect["Fail"] or expect["Blocked"] or expect["Planned"]:
        ok = verdict.startswith("FAIL")
    else:
        ok = verdict.startswith("PASS")
    if not ok:
        problems.append("verdict %r inconsistent with the counts" % verdict)
    print("   %s" % ", ".join("%s=%s" % (k, v) for k, v in expect.items()))

    print("5) rows JSON")
    rj = load_rows(paths.rows_json)
    validate_rows(rj)
    for ev, key in (("Pass", "Pass"), ("Fail", "Fail"), ("Blocked", "Blocked"), ("Planned", "Planned"), ("Manual", "Manual")):
        n = sum(1 for r in rj["rows"] if r["evaluation"] == ev)
        if n != expect[key]:
            problems.append("rows JSON has %d %s rows, report %d" % (n, ev, expect[key]))
    print("   %d rows, evaluation counts equal the report" % len(rj["rows"]))

    print("6) reproducibility from raw evidence")
    if data["mode"] == "static" or args.no_recompute:
        print("   SKIPPED (%s)" % ("static mode" if data["mode"] == "static" else "--no-recompute"))
    else:
        ns = argparse.Namespace(component=paths.component, sdd="", **{k: v for k, v in data["params"].items()})
        ns.mode = "run"
        ns.root, ns.out_dir = str(paths.root), str(paths.out_dir)      # the folders given on THIS command line
        try:
            again = br.collect(ns)
        except SystemExit:
            again = None
            problems.append("could not re-collect the report data from the raw evidence (see message above)")
        if again is not None:
            for key in ("units", "summary", "requirements", "open_items", "manual_items", "unmatched_tests"):
                if again[key] != data[key]:
                    problems.append("data JSON %r is not reproducible from the current evidence" % key)
            print("   units/summary/requirements/open items re-collected: %s"
                  % ("identical" if not any(again[k] != data[k] for k in ("units", "summary", "requirements")) else "DIFFERENT"))
        for label, p in (("junit", data["evidence"]["junit_dir"]), ("kover", data["evidence"]["kover_xml"])):
            if p and not (paths.root / p).exists():
                problems.append("evidence path missing: %s" % p)

    s = data["summary"]
    if s["fail"] and not data["defects"]["total"]:
        warns.append("Fail rows without a defect recorded (--defects / --defect-id)")
    if s["units_coverage_below"]:
        warns.append("%d unit(s) below the coverage target" % s["units_coverage_below"])
    if data["unmatched_tests"]:
        warns.append("%d executed test(s) without a designed row" % len(data["unmatched_tests"]))
    if data["requirements_without_tests"]:
        warns.append("SRS IDs without any test case: %s" % ", ".join(data["requirements_without_tests"]))
    if s["manual"]:
        warns.append("%d Manual/Device row(s) pending" % s["manual"])
    if data["mode"] == "static":
        warns.append("STATIC mode - nothing was executed (MANUAL hand-over)")
    for w in warns:
        print("WARN: " + w)
    if args.strict and warns:
        problems.append("--strict: %d warning(s)" % len(warns))
    suffix = " (STATIC/HAND-OVER - no execution evidence)" if data["mode"] == "static" and not problems else ""
    print("\nRESULT: %s" % (("PASS" + suffix) if not problems else "FAIL\n  - " + "\n  - ".join(problems)))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
