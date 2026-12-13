#!/usr/bin/env python3
"""Generate the SWE.4 Unit Test Report (Markdown, text-only) of a component.

Part of the gen-test-report skill.  Pipeline: gen-test-case -> gen-test-code -> gen-test-report.

Usage (from the agent folder):
    py -I skills\\gen-test-report\\scripts\\build_report.py <Component> [--root <ws>] [--module <m>] [--out-dir <dir>]
        [--mode auto|run|static] [--results-dir <dir>] [--kover-xml <file>]
        [--line-target 90] [--branch-target 80] [--tester <name>] [--exec-date YYYY-MM-DD]
        [--defects total,closed,resolved,in-progress,new&reopen] [--defect-id <Unit>=<ID> ...]
        [--env-note "<text>"]

Modes
  run     JUnit XML (build/test-results/<task>/TEST-*.xml) and, when present, Kover XML
          (build/reports/kover/report.xml) are the evidence.  Every row evaluation is RE-DERIVED from the XML and
          must equal the rows JSON (run fill_testcase_results.py first) - a stale rows JSON is an error.
  static  No Gradle evidence (no wrapper / no JDK, or tests not run): the report lists the designed rows as
          Planned / Manual, coverage "n/a", verdict "NOT EXECUTED - MANUAL HAND-OVER" and the exact commands the
          owner must run.  Nothing is invented.
  auto    run when JUnit XML exists, else static (default).

Outputs
  <out-dir>/LD_SWE4_UnitTestReport_<C>.md                 the report (template: templates/LD_SWE4_Unit_Test_Report_Template.md)
  <out-dir>/_work/LD_SWE4_UnitTestReport_<C>_data.json    audit trail (also read by verify_report.py)

Numbers: a row is counted once (a parameterized test = one row).  Unit Result = Pass only when the unit has no
Fail, Blocked or Planned row (Manual rows are reported separately and do not flip the unit).  Coverage per unit =
Kover LINE (statement) and BRANCH counters of the class and its nested classes; nothing to cover = 100.
"""
import argparse
import datetime as dt
import json
import os
import platform
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_lib"))
from ld_common import (SKILLS_DIR, Paths, add_common_args, cell, fail, find_testcases, load_junit,  # noqa: E402
                       load_kover, load_rows, md_table, pct, read, row_status, test_of, unit_counters,
                       validate_rows, warn, write)
from ld_sdd import parse_sdd  # noqa: E402
from ld_tests import kt_files, scan_markers  # noqa: E402

TEMPLATE = SKILLS_DIR / "gen-test-report" / "templates" / "LD_SWE4_Unit_Test_Report_Template.md"
DETAIL_HEADERS = ["No", "Unit ID", "Unit name (SUT)", "Total TC", "Pass", "Fail", "Blocked", "Planned", "Manual",
                  "Statement Coverage (%)", "Branch Coverage (%)", "Coverage gate", "Coverage reference",
                  "Unit Result", "Defect ID", "Remark"]


def run(*cmd, cwd=None):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=30, cwd=cwd)
        return (out.stdout or out.stderr).strip() if out.returncode == 0 else ""
    except Exception:
        return ""


def parse_defects(spec):
    keys = ("total", "closed", "resolved", "in_progress", "new_reopen")
    if not spec:
        return {k: 0 for k in keys}
    values = [p.strip() for p in spec.split(",")]
    if len(values) != len(keys):
        fail("--defects expects %d comma separated numbers, got %r" % (len(keys), spec))
    d = dict(zip(keys, (int(v) for v in values)))
    if d["closed"] + d["resolved"] + d["in_progress"] + d["new_reopen"] != d["total"]:
        fail("--defects: the status columns must add up to the total")
    return d


def tool_versions(root):
    """Versions found in a Gradle version catalog (gradle/libs.versions.toml); nothing is assumed."""
    for cand in (root / "gradle" / "libs.versions.toml", root / "src" / "gradle" / "libs.versions.toml"):
        if cand.is_file():
            v = {}
            for line in read(cand).splitlines():
                m = re.match(r'^([\w-]+)\s*=\s*"([^"]+)"', line)
                if m:
                    v[m.group(1).lower()] = m.group(2)
            return v, cand
    return {}, None


def collect(args, paths=None):
    """Everything the report needs as a plain dict (the audit trail)."""
    paths = paths or Paths(args)
    data = load_rows(Path(args.rows) if getattr(args, "rows", "") else paths.rows_json)
    rows = validate_rows(data)
    if data.get("component") != paths.component:
        fail("rows JSON component %r != %r" % (data.get("component"), paths.component))

    results = paths.results_dir(args.results_dir) if args.mode != "static" else None
    have_xml = bool(results) and any(Path(results).glob("TEST-*.xml"))
    mode = args.mode if args.mode != "auto" else ("run" if have_xml else "static")
    if mode == "run" and not have_xml:
        fail("mode run needs JUnit XML under %s (run gradlew :%s:test, or use --mode static)"
             % (paths.module_dir / "build" / "test-results", paths.module))
    suites = load_junit(results) if mode == "run" else {}
    kover_path = paths.kover_xml(args.kover_xml) if mode == "run" else None
    kover = load_kover(kover_path) if kover_path and Path(kover_path).is_file() else None
    if mode == "run" and kover is None:
        warn("no Kover XML (run `gradlew :%s:koverXmlReport`) - coverage columns are n/a" % paths.module)

    if mode == "static":
        executed = [r["name"] for r in rows if r["test_method"] == "Auto" and r["evaluation"] in ("Pass", "Fail", "Blocked")]
        if executed:
            fail("static mode but the rows JSON already holds executed results (%d rows, e.g. %s) without JUnit XML "
                 "evidence - restore the JUnit XML or regenerate the rows with gen-test-case" % (len(executed), executed[0]))

    # ---- re-derive every row evaluation from the raw evidence (run mode) and compare with the rows JSON
    matched, stale = set(), []
    if mode == "run":
        for r in rows:
            if r["test_method"] != "Auto":
                continue
            hits = find_testcases(r, suites)
            derived = row_status(hits) or "Planned"
            for t in hits:
                matched.add((test_of(r)[0], t["name"]))
            if derived != r["evaluation"]:
                stale.append("%s: rows JSON says %s, JUnit XML says %s" % (r["name"], r["evaluation"], derived))
        if stale:
            fail("rows JSON is out of date w.r.t. the JUnit XML - run fill_testcase_results.py first:\n  - "
                 + "\n  - ".join(stale))
    designed = {test_of(r)[0] for r in rows if r["test_method"] == "Auto"}
    unmatched = sorted("%s.%s" % (c, t["name"]) for c, s in suites.items() if c in designed
                       for t in s["testcases"] if (c, t["name"]) not in matched)

    # ---- markers in the test sources (SKIPPED / OBSOLETE comments)
    markers = {}
    for f in kt_files(paths.test_src):
        for mk in scan_markers(read(f)):
            if mk["row"]:
                markers[mk["row"]] = mk

    # ---- SDD unit IDs / SRS refs (traceability gaps)
    sdd_units, sdd_refs = {}, set()
    if paths.sdd.is_file():
        doc = parse_sdd(paths.sdd)
        sdd_units = {u["name"]: u["unit_id"] for u in doc["units"]}
        for u in doc["units"]:
            sdd_refs |= set(u["req_refs"])
        sdd_version = doc["cover"].get("version", "")
    else:
        sdd_version = ""

    defect_ids = dict(d.split("=", 1) for d in (args.defect_id or []))
    units, order = [], list(dict.fromkeys(r["feature"] for r in rows))
    for idx, unit in enumerate(order, start=1):
        ur = [r for r in rows if r["feature"] == unit]
        c = {k: sum(1 for r in ur if r["evaluation"] == k) for k in ("Pass", "Fail", "Blocked", "Planned", "Manual")}
        cov = unit_counters(kover, unit) if kover else None
        stmt = pct(cov["line"]) if cov else None
        branch = pct(cov["branch"]) if cov else None
        if cov is None:
            gate = "N/A"
        else:
            gate = "MET" if stmt >= args.line_target and branch >= args.branch_target else "BELOW"
        remark = ""
        if cov is None and mode == "run" and kover is not None:
            remark = "class not in Kover report - check kover-exclude.txt scoping"
        if gate == "BELOW":
            remark = "below target (statement >= %g, branch >= %g)" % (args.line_target, args.branch_target)
        total = len(ur)
        if total != sum(c.values()):
            fail("%s: Total TC != Pass+Fail+Blocked+Planned+Manual" % unit)
        units.append({
            "no": idx, "unit_id": sdd_units.get(unit) or ur[0].get("unit_id", ""), "unit_name": unit,
            "total_tc": total, "pass": c["Pass"], "fail": c["Fail"], "blocked": c["Blocked"],
            "planned": c["Planned"], "manual": c["Manual"], "statement_cov": stmt, "branch_cov": branch,
            "coverage_gate": gate,
            "coverage_ref": (paths.rel(kover_path) + "#" + sorted(cov["fqcn"])[0]) if cov and kover_path else "n/a",
            "unit_result": "Fail" if (c["Fail"] or c["Blocked"] or c["Planned"]) else "Pass",
            "defect_id": defect_ids.get(unit, ""), "remark": remark,
            "line_counter": cov["line"] if cov else None, "branch_counter": cov["branch"] if cov else None,
        })

    # ---- requirement coverage
    reqs = {}
    for r in rows:
        for ref in r.get("requirement_refs", []):
            reqs.setdefault(ref, []).append(r)
    requirement_rows = []
    for ref in sorted(reqs):
        rr = reqs[ref]
        k = {e: sum(1 for r in rr if r["evaluation"] == e) for e in ("Pass", "Fail", "Blocked", "Planned", "Manual")}
        status = ("Has Fail" if k["Fail"] else "Verified" if k["Pass"] == len(rr) else
                  "Partially verified" if k["Pass"] else "Open")
        requirement_rows.append({"ref": ref, "rows": len(rr), **{e.lower(): n for e, n in k.items()},
                                 "status": status, "tests": [r["name"] for r in rr]})
    uncovered = sorted(sdd_refs - set(reqs))

    # ---- open items (anything that is not Pass and not Manual)
    open_items = []
    for r in rows:
        if r["evaluation"] in ("Pass", "Manual"):
            continue
        if r["evaluation"] == "Fail":
            reason = r["actual_result"].split("\n")[1] if "\n" in r["actual_result"] else "failed"
        elif r["evaluation"] == "Blocked":
            reason = "test is @Disabled / skipped"
        else:
            mk = markers.get(r["name"])
            reason = ("%s: %s" % (mk["kind"], mk["reason"])) if mk else (
                "no executed test" if mode == "run" else "not executed (static mode)")
        open_items.append({"name": r["name"], "unit": r["feature"], "evaluation": r["evaluation"], "reason": reason})
    manual_items = [{"name": r["name"], "unit": r["feature"], "evaluation": r["evaluation"],
                     "requirements": r.get("requirement_refs", []), "test_ref": r.get("test_ref", ""),
                     "how": r["action"].replace("\n", " ")} for r in rows if r["test_method"] != "Auto"]

    versions, catalog = tool_versions(paths.root)
    bg = paths.module_dir / "build.gradle.kts"
    vname = re.search(r'versionName\s*=\s*"([^"]+)"', read(bg)).group(1) if bg.is_file() and re.search(
        r'versionName\s*=\s*"([^"]+)"', read(bg)) else ""
    commit = run("git", "rev-parse", "--short", "HEAD", cwd=str(paths.root))
    tester = args.tester or run("git", "config", "user.name", cwd=str(paths.root)) or os.environ.get("USERNAME", "")
    if args.exec_date:
        exec_date = args.exec_date
    elif mode == "run":
        stamps = [s["timestamp"][:10] for s in suites.values() if s["timestamp"]]
        exec_date = max(stamps) if stamps else dt.date.today().isoformat()
    else:
        exec_date = "n/a (not executed)"
    jdk = run("java", "-version") if mode == "run" and not args.env_note else ""
    if args.env_note:
        env = args.env_note
    elif mode == "run":
        env = "%s; %s; JVM unit tests via Gradle (no device)" % (platform.platform(), jdk.splitlines()[0] if jdk else "JDK n/a")
    else:
        env = "not executed - no Gradle evidence at report time"
    keys = ("kotlin", "junit", "mockk", "turbine", "coroutines", "robolectric", "kover", "agp")
    found = ", ".join("%s %s" % (k, versions[k]) for k in keys if k in versions)
    tools = ("JUnit 5 + MockK + Turbine + kotlinx-coroutines-test + Robolectric (where needed) + Kover; "
             + ("versions: " + found if found else "versions: n/a (no version catalog found)"))

    def tot(key):
        return sum(u[key] for u in units)

    lc = [u["line_counter"] for u in units if u["line_counter"]]
    bc = [u["branch_counter"] for u in units if u["branch_counter"]]
    summary = {
        "total_tc": tot("total_tc"), "pass": tot("pass"), "fail": tot("fail"), "blocked": tot("blocked"),
        "planned": tot("planned"), "manual": tot("manual"),
        "statement_cov": pct([sum(p[0] for p in lc), sum(p[1] for p in lc)]) if lc else None,
        "branch_cov": pct([sum(p[0] for p in bc), sum(p[1] for p in bc)]) if bc else None,
        "units": len(units), "units_passed": sum(1 for u in units if u["unit_result"] == "Pass"),
        "units_failed": sum(1 for u in units if u["unit_result"] == "Fail"),
        "units_coverage_below": sum(1 for u in units if u["coverage_gate"] == "BELOW"),
        "executed_rows": tot("pass") + tot("fail") + tot("blocked"),
    }
    if mode == "static":
        verdict = "NOT EXECUTED - MANUAL HAND-OVER (no JUnit/Kover evidence; every Auto row is Planned)"
    elif summary["fail"] or summary["blocked"] or summary["planned"]:
        verdict = "FAIL - %d unit(s) not Pass" % summary["units_failed"]
    elif summary["units_coverage_below"]:
        verdict = "PASS WITH COVERAGE GAP - %d unit(s) below target" % summary["units_coverage_below"]
    else:
        verdict = "PASS"
    if mode == "run" and verdict.startswith("PASS") and summary["manual"]:
        verdict += " (%d manual/device row(s) pending)" % summary["manual"]
    summary["verdict"] = verdict

    return {
        "component": paths.component, "module": paths.module, "mode": mode,
        "generated_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "rows_json": paths.rel(paths.rows_json), "sdd": paths.rel(paths.sdd) if paths.sdd.is_file() else "n/a",
        "sdd_version": sdd_version or data.get("sdd_version", ""),
        "evidence": {"junit_dir": paths.rel(results) if mode == "run" else "", "kover_xml": paths.rel(kover_path)
                     if kover and kover_path else "", "version_catalog": paths.rel(catalog) if catalog else ""},
        "test_information": {
            "project": "LD (Trợ lý Đạo diễn Livestream) - %s (module :%s)" % (paths.component, paths.module),
            "environment": env,
            "tools": tools,
            "baseline": "%s%s, git %s" % (paths.component, " v" + vname if vname else "", commit or "n/a"),
            "sdd": "%s (version %s)" % (paths.rel(paths.sdd) if paths.sdd.is_file() else "n/a", sdd_version or "n/a"),
            "execution_mode": mode, "execution_date": exec_date, "tester": tester,
            "coverage_targets": "statement >= %g %%, branch >= %g %% (ASSUMPTION - see QA log)"
                                % (args.line_target, args.branch_target),
        },
        "units": units, "summary": summary, "requirements": requirement_rows, "requirements_without_tests": uncovered,
        "open_items": open_items, "manual_items": manual_items,
        "unmatched_tests": unmatched,
        "skipped_markers": [{"row": k, **v} for k, v in sorted(markers.items())],
        "defects": parse_defects(args.defects),
        "params": {"root": str(paths.root), "module": paths.module, "out_dir": str(paths.out_dir),
                   "mode": args.mode, "results_dir": args.results_dir, "kover_xml": args.kover_xml,
                   "line_target": args.line_target, "branch_target": args.branch_target, "tester": args.tester,
                   "exec_date": args.exec_date, "defects": args.defects, "defect_id": args.defect_id or [],
                   "env_note": args.env_note, "rows": getattr(args, "rows", "")},
    }


# --------------------------------------------------------------------------------- rendering

def fmt(v):
    return "n/a" if v is None else ("%g" % v)


def render(data, paths):
    info, s = data["test_information"], data["summary"]
    ti = md_table(["Item", "Value"], [
        ("Project (model)", info["project"]), ("Test environment", info["environment"]),
        ("Test tool / framework", info["tools"]), ("SW version / baseline", info["baseline"]),
        ("SDD", info["sdd"]), ("Execution mode", info["execution_mode"]),
        ("Execution date", info["execution_date"]), ("Tester / executed by", info["tester"]),
        ("Coverage targets", info["coverage_targets"]),
        ("Evidence", "; ".join(x for x in (data["evidence"]["junit_dir"], data["evidence"]["kover_xml"]) if x) or "none (static mode)"),
    ])
    ts = md_table(["Metric", "Value"], [
        ("Units (SUT classes)", s["units"]), ("Total TC", s["total_tc"]), ("Pass", s["pass"]), ("Fail", s["fail"]),
        ("Blocked", s["blocked"]), ("Planned", s["planned"]), ("Manual", s["manual"]),
        ("Statement coverage, weighted over SUT classes (%)", fmt(s["statement_cov"])),
        ("Branch coverage, weighted over SUT classes (%)", fmt(s["branch_cov"])),
        ("Units Passed", s["units_passed"]), ("Units Failed", s["units_failed"]),
        ("Units below coverage target", s["units_coverage_below"]),
        ("Verdict", s["verdict"]),
    ])
    di = md_table(DETAIL_HEADERS, [
        (u["no"], u["unit_id"] or "-", u["unit_name"], u["total_tc"], u["pass"], u["fail"], u["blocked"], u["planned"],
         u["manual"], fmt(u["statement_cov"]), fmt(u["branch_cov"]), u["coverage_gate"], u["coverage_ref"],
         u["unit_result"], u["defect_id"] or "-", u["remark"] or "-") for u in data["units"]])
    rc = md_table(["SRS ID", "Rows", "Pass", "Fail", "Blocked", "Planned", "Manual", "Status", "Tests"],
                  [(r["ref"], r["rows"], r["pass"], r["fail"], r["blocked"], r["planned"], r["manual"], r["status"],
                    ", ".join(r["tests"])) for r in data["requirements"]]) if data["requirements"] else "Không có dòng test nào mang SRS ID."
    if data["requirements_without_tests"]:
        rc += "\n\nSRS ID được SDD viện dẫn nhưng CHƯA có test case: %s." % ", ".join(data["requirements_without_tests"])
    oi = md_table(["Name", "Unit", "Evaluation", "Reason"], [(i["name"], i["unit"], i["evaluation"], i["reason"])
                                                           for i in data["open_items"]]) if data["open_items"] else "Không có (mọi dòng Auto đều Pass)."
    mi = md_table(["Name", "Unit", "Evaluation", "SRS", "Test ref", "How to run / record"],
                  [(m["name"], m["unit"], m["evaluation"], ", ".join(m["requirements"]) or "-", m["test_ref"] or "-", m["how"])
                   for m in data["manual_items"]]) if data["manual_items"] else "Không có test case Device/Manual."
    d = data["defects"]
    ds = md_table(["Total", "Closed", "Resolved", "In progress", "New & reopen"],
                  [(d["total"], d["closed"], d["resolved"], d["in_progress"], d["new_reopen"])])
    ds += "\n\n" + ("Chi tiết: xem cột Defect ID của §3." if d["total"] else "Không có defect ghi nhận.")

    dev = []
    if data["mode"] == "static":
        m = data["module"]
        dev += ["**STATIC / hand-over mode** - Gradle/JDK evidence is missing, so nothing was executed. The owner runs, from the workspace `src/` folder:",
                "```text", ".\\gradlew.bat :%s:test --continue" % m, ".\\gradlew.bat :%s:koverXmlReport" % m,
                "py -I skills\\gen-test-report\\scripts\\fill_testcase_results.py %s" % data["component"],
                "py -I skills\\gen-test-report\\scripts\\build_report.py %s" % data["component"],
                "py -I skills\\gen-test-report\\scripts\\verify_report.py %s" % data["component"], "```"]
    if data["unmatched_tests"]:
        dev.append("Test chạy nhưng không có row thiết kế (giữ nguyên, chỉ liệt kê): " + ", ".join(data["unmatched_tests"]) + ".")
    if data["skipped_markers"]:
        dev.append("**Markers trong code test**\n\n" + md_table(["Row", "Kind", "Reason", "Line"],
                   [(k["row"], k["kind"], k["reason"], k["line"]) for k in data["skipped_markers"]]))
    dev.append("Coverage = Kover LINE/BRANCH của lớp SUT (gồm lớp lồng/companion); ngưỡng là ASSUMPTION của dự án cá nhân (ghi ở QA log `docs/SWE.4/QA/`).")
    dev.append("Evaluation `Manual` = test Device/Manual chưa có kết quả do chủ dự án ghi vào `_work/..._manual_results.json`; không tính vào Unit Result nhưng được liệt kê ở §6.")
    dev.append("Ngày thực thi dùng định dạng ISO `YYYY-MM-DD` (mọi chỗ).")
    return {"component": data["component"], "test_information": ti, "test_summary": ts, "detailed_info": di,
            "requirement_coverage": rc, "open_items": oi, "manual_items": mi, "defect_summary": ds,
            "deviations": "\n\n".join(dev)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(ap)
    ap.add_argument("--mode", choices=("auto", "run", "static"), default="auto")
    ap.add_argument("--results-dir", default="")
    ap.add_argument("--kover-xml", default="")
    ap.add_argument("--rows", default="")
    ap.add_argument("--line-target", type=float, default=90.0)
    ap.add_argument("--branch-target", type=float, default=80.0)
    ap.add_argument("--tester", default="")
    ap.add_argument("--exec-date", default="")
    ap.add_argument("--defects", default="")
    ap.add_argument("--defect-id", action="append", default=[], help="<Unit>=<defect id>, repeatable")
    ap.add_argument("--env-note", default="", help="free text for 'Test environment' (e.g. 'synthetic fixture')")
    args = ap.parse_args(argv)
    paths = Paths(args)
    data = collect(args, paths)
    write(paths.data_json, json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    text = read(TEMPLATE)
    for key, val in render(data, paths).items():
        text = text.replace("{{%s}}" % key, val)
    write(paths.report_md, text.rstrip("\n") + "\n")
    s = data["summary"]
    print("%s unit test report -> %s" % (paths.component, paths.report_md.as_posix()))
    print("  mode      : %s" % data["mode"])
    print("  units     : %d (%d passed / %d failed)" % (s["units"], s["units_passed"], s["units_failed"]))
    print("  test cases: %d total, %d pass, %d fail, %d blocked, %d planned, %d manual"
          % (s["total_tc"], s["pass"], s["fail"], s["blocked"], s["planned"], s["manual"]))
    def with_unit(v):
        return "n/a" if v in (None, "n/a") else "%s %%" % fmt(v)
    print("  coverage  : statement %s, branch %s (weighted)" % (with_unit(s["statement_cov"]), with_unit(s["branch_cov"])))
    print("  verdict   : %s" % s["verdict"])
    print("  evidence  : %s" % paths.data_json.as_posix())
    if s["fail"] and not data["defects"]["total"]:
        warn("failed test cases but no defect recorded (--defects / --defect-id)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
