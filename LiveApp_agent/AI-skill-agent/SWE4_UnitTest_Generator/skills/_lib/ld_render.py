"""Markdown rendering of the test-case specification (rows JSON -> LD_SWE4_UnitTestcase_<C>.md).

Shared by gen-test-case/scripts/build_testcases.py and gen-test-report/scripts/fill_testcase_results.py.
The template (skills/gen-test-case/templates/LD_SWE4_Unit_Testcase_Template.md) fixes the headings;
this module only fills the {{placeholders}}.
"""
import datetime
from collections import Counter

from ld_common import SKILLS_DIR, cell, md_table, read

TEMPLATE = SKILLS_DIR / "gen-test-case" / "templates" / "LD_SWE4_Unit_Testcase_Template.md"


def _dist(rows, key):
    c = Counter(r[key] for r in rows)
    return [(k, c[k]) for k in sorted(c)]


def _fence(text):
    return "```text\n%s\n```" % text.rstrip("\n")


def _short_flag(flag):
    return flag.split(":", 1)[0].split(" ", 1)[0].strip() or "HIGH"


def render_testcases(data, rows_json_rel="", template_text=None):
    rows = data["rows"]
    tpl = template_text if template_text is not None else read(TEMPLATE)

    info = md_table(["Field", "Value"], [
        ("Component", data["component"]),
        ("Module", data.get("module", "")),
        ("SDD", "%s (version %s)" % (data.get("sdd_id", "n/a"), data.get("sdd_version", "n/a"))),
        ("Run mode", data.get("run_mode", "n/a")),
        ("Rows (test cases)", len(rows)),
        ("Source of truth", rows_json_rel or "rows JSON in <out-dir>/_work/"),
        ("Generated", datetime.datetime.now().strftime("%Y-%m-%d %H:%M")),
    ])

    feats = []
    for f in dict.fromkeys(r["feature"] for r in rows):
        fr = [r for r in rows if r["feature"] == f]
        feats.append((f, fr[0].get("unit_id", "") or "(non-software-unit)", len(fr)))
    summary = "\n\n".join([
        "**By SUT class**\n\n" + md_table(["Feature (SUT)", "Unit ID", "Rows"], feats),
        "**By Test Design Method**\n\n" + md_table(["Test Design Method", "Rows"], _dist(rows, "test_design_method")),
        "**By Test Type**\n\n" + md_table(["Test Type", "Rows"], _dist(rows, "test_type")),
        "**By Test Method / Evaluation**\n\n" + md_table(["Test Method", "Rows"], _dist(rows, "test_method"))
        + "\n\n" + md_table(["Evaluation", "Rows"], _dist(rows, "evaluation")),
    ])

    index = md_table(
        ["No.", "Name", "Feature (SUT)", "Unit ID", "Verifies (Method ID)", "Req. refs", "TDM", "Test Type",
         "Test Method", "Evaluation", "Flag", "Change"],
        [(i, r["name"], r["feature"], r.get("unit_id", ""), r["verifies"] or "-",
          ", ".join(r.get("requirement_refs", [])) or "-", r["test_design_method"], r["test_type"],
          r["test_method"], r["evaluation"], _short_flag(r["confidence_flag"]), r.get("change_status", ""))
         for i, r in enumerate(rows, start=1)])

    blocks = []
    for i, r in enumerate(rows, start=1):
        head = md_table(["Field", "Value"], [
            ("No.", i), ("Feature (SUT)", r["feature"]), ("Unit ID", r.get("unit_id", "") or "-"),
            ("Verifies", r["verifies"] or "-"), ("Requirement refs", ", ".join(r.get("requirement_refs", [])) or "-"),
            ("Test Design Method", r["test_design_method"]), ("Test Type", r["test_type"]),
            ("Test Method", r["test_method"]), ("Test ref", r.get("test_ref", "") or "-"),
            ("Trace", ", ".join(r.get("trace", [])) or "-"), ("Tester / Reviewer", "(empty - human fills)"),
            ("Evaluation", r["evaluation"]), ("Tested On", r["tested_on"] or "-"),
            ("Confidence/Flag", r["confidence_flag"]), ("Change status", r.get("change_status", "") or "-"),
        ])
        parts = ["### %s\n\n%s" % (r["name"], head),
                 "**Description**\n\n" + _fence(r["description"]),
                 "**Pre-Action**\n\n" + _fence(r["pre_action"]),
                 "**Test Steps.Action**\n\n" + _fence(r["action"]),
                 "**Test Steps.Expected result**\n\n" + _fence(r["expected_result"])]
        if r["actual_result"].strip():
            parts.append("**Test Steps.Actual result**\n\n" + _fence(r["actual_result"]))
        blocks.append("\n\n".join(parts))

    flagged = [(r["name"], r["confidence_flag"]) for r in rows if not r["confidence_flag"].startswith("HIGH")]
    flags = (md_table(["Name", "Confidence/Flag"], flagged) if flagged else "Không có dòng nào cần review (mọi dòng `HIGH`).")

    out = tpl
    for key, val in (("component", data["component"]), ("document_information", info), ("summary", summary),
                     ("index", index), ("details", "\n\n".join(blocks)), ("review_flags", flags)):
        out = out.replace("{{%s}}" % key, val)
    return out.rstrip("\n") + "\n"
