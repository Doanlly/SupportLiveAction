#!/usr/bin/env python3
"""Static verification of generated Kotlin tests against the rows JSON - NO Gradle, NO JDK needed.

Part of the gen-test-code skill (step 3, and the whole verification in STATIC / hand-over mode).

Usage (from the agent folder):
    py -I skills\\gen-test-code\\scripts\\verify_tests_static.py <Component> [--root <ws>] [--out-dir <dir>] [--json <file>]

Checks (FAIL = exit 1, WARN = printed only)
  FAIL  an Auto row without a test (and without a `// SKIPPED:` / `// OBSOLETE:` marker)
  FAIL  a test whose KDoc lacks `ID: <row name>`, `Unit ID: <id>` (unit rows), `Method ID: <id>` (rows with a
        Method ID) or one of the row's SRS IDs (traceability tags)
  FAIL  a test without any assertion / verification call (assert*, verify, coVerify, awaitItem, expect*, fail)
  FAIL  forbidden constructs in test sources: Mockito / PowerMock / org.mockito, JUnit4 imports in a plain
        (non-Robolectric / non-Compose) test class, Thread.sleep, runBlocking, GlobalScope
  FAIL  the same row implemented twice
  WARN  @Test functions that match no row (listed, never touched), @Disabled tests, Device/Manual rows whose
        androidTest function does not exist yet, rows implemented in a different class than <Feature>Test
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_lib"))
from ld_common import (Paths, VERIFIES_RE, add_common_args, fail, load_rows, norm_tc_name, read,  # noqa: E402
                       test_of, validate_rows, write)
from ld_tests import declared_classes, kt_files, scan_markers, scan_test_file  # noqa: E402

FORBIDDEN = [
    (re.compile(r"^\s*import\s+org\.mockito\b|\bMockito\.|\bPowerMockito\b|\bPowerMock\b", re.M), "Mockito/PowerMock (use MockK)"),
    (re.compile(r"\bThread\.sleep\s*\("), "Thread.sleep (use virtual time: runTest + advanceTimeBy)"),
    (re.compile(r"\brunBlocking\s*[({]"), "runBlocking (use runTest)"),
    (re.compile(r"\bGlobalScope\b"), "GlobalScope (inject a CoroutineScope / use backgroundScope)"),
]
JUNIT4_IMPORT = re.compile(r"^\s*import\s+org\.junit\.(?:Test|Assert|Before|After|Rule|runner\.RunWith)\b", re.M)
JUNIT4_OK = re.compile(r"@RunWith|createComposeRule|createAndroidComposeRule|// JUNIT4-ROBOLECTRIC")
ASSERTION = re.compile(r"\bassert\w*\s*[(<{]|\bverify\w*\s*[({]|\bcoVerify\b|\bconfirmVerified\b|\bawaitItem\b|"
                       r"\bawaitComplete\b|\bawaitError\b|\bexpectNoEvents\b|\bexpect\w+\s*\(|\bfail\s*\(|\bonNode\w*\(|"
                       r"\.assert\w+\(|\bcheck\s*\(|\brequire\s*\(")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(ap)
    ap.add_argument("--rows", default="")
    ap.add_argument("--json", default="", help="write the findings to this file")
    args = ap.parse_args()
    paths = Paths(args)
    data = load_rows(Path(args.rows) if args.rows else paths.rows_json)
    rows = validate_rows(data)
    android_src = paths.module_dir / "src" / "androidTest" / "kotlin"

    files = {}
    for f in kt_files(paths.test_src):
        txt = read(f)
        files[f] = {"text": txt, "classes": declared_classes(txt), "tests": scan_test_file(txt),
                    "markers": scan_markers(txt), "kind": "unit"}
    for f in kt_files(android_src):
        txt = read(f)
        files[f] = {"text": txt, "classes": declared_classes(txt), "tests": scan_test_file(txt),
                    "markers": scan_markers(txt), "kind": "device"}
    markers = {}
    for info in files.values():
        for mk in info["markers"]:
            if mk["row"]:
                markers[mk["row"]] = mk

    fails, warns = [], []
    matched_tests = set()       # (file, test name)
    implemented = {}            # row name -> (file, test)
    skipped_rows, obsolete_rows = [], []

    for row in rows:
        cls, method = test_of(row)
        want_kind = "unit" if row["test_method"] == "Auto" else "device"
        hit = None
        # 1. the declared test class, 2. any file of the right kind (row implemented elsewhere -> WARN)
        for f, info in files.items():
            if info["kind"] != want_kind:
                continue
            for t in info["tests"]:
                tok = re.search(r"(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])" % re.escape(row["name"]),
                                t["display_name"] + " " + t["kdoc"])
                same_name = norm_tc_name(t["name"]) == method
                if tok or (same_name and cls in info["classes"]):
                    if same_name and cls not in info["classes"] and not tok:
                        continue
                    if hit and (f, t["name"]) != (hit[0], hit[1]["name"]):
                        fails.append("%s: implemented twice (%s.%s and %s.%s)" %
                                     (row["name"], hit[0].name, hit[1]["name"], f.name, t["name"]))
                    hit = hit or (f, t, cls in info["classes"])
        if hit is None:
            mk = markers.get(row["name"])
            if mk and mk["kind"] == "SKIPPED":
                skipped_rows.append((row["name"], mk["reason"]))
            elif mk and mk["kind"] == "OBSOLETE":
                obsolete_rows.append((row["name"], mk["reason"]))
            elif want_kind == "device":
                warns.append("%s: Device/Manual row - androidTest function %s.%s not written yet (MANUAL hand-over)"
                             % (row["name"], cls, method))
            else:
                fails.append("%s: no test found (expected %s.%s or a DisplayName/KDoc carrying the row ID, "
                             "or a '// SKIPPED:' marker)" % (row["name"], cls, method))
            continue
        f, t, in_decl_class = hit
        matched_tests.add((f, t["name"]))
        implemented[row["name"]] = (f, t)
        if not in_decl_class:
            warns.append("%s: implemented in %s, not in class %s" % (row["name"], f.name, cls))
        kd = t["kdoc"]
        if not re.search(r"\bID:\s*%s\b" % re.escape(row["name"]), kd):
            fails.append("%s: KDoc of %s.%s lacks 'ID: %s'" % (row["name"], f.name, t["name"], row["name"]))
        if row.get("unit_id") and row["unit_id"] not in kd:
            fails.append("%s: KDoc lacks 'Unit ID: %s'" % (row["name"], row["unit_id"]))
        if VERIFIES_RE.match(row["verifies"]) and row["verifies"] not in kd:
            fails.append("%s: KDoc lacks 'Method ID: %s'" % (row["name"], row["verifies"]))
        for ref in row.get("requirement_refs", []):
            if ref not in kd:
                fails.append("%s: KDoc lacks SRS ID %s (Req: tag)" % (row["name"], ref))
        if want_kind == "unit" and not ASSERTION.search(t["body"]):
            fails.append("%s: %s.%s has no assertion / verification call" % (row["name"], f.name, t["name"]))
        if t["disabled"]:
            warns.append("%s: test is @Disabled (counts as Blocked)" % row["name"])

    # unmatched @Test functions (only in classes that belong to the rows' test classes)
    row_classes = {test_of(r)[0] for r in rows}
    unmatched = []
    for f, info in files.items():
        if info["kind"] != "unit" or not (set(info["classes"]) & row_classes):
            continue
        for t in info["tests"]:
            if (f, t["name"]) not in matched_tests:
                unmatched.append("%s.%s" % (f.name, t["name"]))
    for u in unmatched:
        warns.append("test matches no row (left untouched): %s" % u)

    # forbidden constructs
    for f, info in files.items():
        txt = info["text"]
        for rx, label in FORBIDDEN:
            for m in rx.finditer(txt):
                fails.append("%s:%d forbidden: %s" % (f.name, txt.count("\n", 0, m.start()) + 1, label))
        if info["kind"] == "unit" and JUNIT4_IMPORT.search(txt) and not JUNIT4_OK.search(txt):
            fails.append("%s: JUnit4 imports in a plain test (use org.junit.jupiter.api.*; JUnit4 only for "
                         "Robolectric/Compose classes, mark them '// JUNIT4-ROBOLECTRIC')" % f.name)

    active_auto = [r for r in rows if r["test_method"] == "Auto"]
    n_impl = sum(1 for r in active_auto if r["name"] in implemented)
    print("static verification: %s (%d rows: %d Auto, %d Device/Manual)"
          % (paths.component, len(rows), len(active_auto), len(rows) - len(active_auto)))
    print("test files: %d (unit %d, device %d)" % (len(files), sum(1 for i in files.values() if i["kind"] == "unit"),
                                                  sum(1 for i in files.values() if i["kind"] == "device")))
    print("Auto rows implemented: %d / %d; skipped (3-retry): %d; obsolete: %d; unmatched tests: %d"
          % (n_impl, len(active_auto), len(skipped_rows), len(obsolete_rows), len(unmatched)))
    for n, why in skipped_rows:
        print("  SKIPPED  %s - %s" % (n, why))
    for n, why in obsolete_rows:
        print("  OBSOLETE %s - %s" % (n, why))
    for w in warns:
        print("  WARN  " + w)
    for f_ in fails:
        print("  FAIL  " + f_)
    result = {"component": paths.component, "rows": len(rows), "auto_rows": len(active_auto),
              "implemented": n_impl, "skipped": skipped_rows, "obsolete": obsolete_rows,
              "unmatched_tests": unmatched, "warnings": warns, "failures": fails}
    if args.json:
        write(args.json, json.dumps(result, ensure_ascii=False, indent=1))
    print("RESULT: %s" % ("PASS" if not fails else "FAIL (%d)" % len(fails)))
    sys.exit(0 if not fails else 1)


if __name__ == "__main__":
    main()
