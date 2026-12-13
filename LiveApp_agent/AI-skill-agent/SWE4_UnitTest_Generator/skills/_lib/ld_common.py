"""Shared helpers of the SWE.4 scripts (stdlib only, Windows friendly).

Used by:
  skills/gen-test-case/scripts/*.py
  skills/gen-test-code/scripts/*.py
  skills/gen-test-report/scripts/*.py

Contents
  - Paths            : workspace layout (docs/SWE.3, src/<module>, docs/SWE.4/<Component>)
  - rows JSON schema : validate_rows(), test_of() (row -> test class / method join rule)
  - JUnit XML        : load_junit(), find_testcases()  (Gradle test-results, JUnit 5 / vintage)
  - Kover XML        : load_kover(), unit_counters()   (Kover XML = JaCoCo XML format)
  - Markdown helpers : md_table(), parse_md_tables()
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# Vietnamese text on a Windows console (cp1252/cp932): never crash on print()
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

AGENT_DIR = Path(__file__).resolve().parents[2]          # .../SWE4_UnitTest_Generator
SKILLS_DIR = AGENT_DIR / "skills"

# ---------------------------------------------------------------------------- constants

EVALUATIONS = ("Pass", "Fail", "Blocked", "Planned", "Manual")
TEST_METHODS = ("Auto", "Device", "Manual")
TDMS = ("Boundary Value Analysis", "Equivalence Class Analysis", "Error Guessing",
        "State Transition Analysis", "Requirements Analysis")
TEST_TYPES = ("Boundary Values Test", "Equivalence Test", "Fault Injection Test",
              "Functional Test", "Resource Usage Test", "State Transition Test",
              "Concurrency/Timing Test", "Accuracy Test")
# which Test Type a Test Design Method may produce (mapping spec section 5); the three
# "override" types may be combined with any method (decided by what the main assertion measures)
TDM_TYPES = {
    "Boundary Value Analysis": {"Boundary Values Test"},
    "Equivalence Class Analysis": {"Equivalence Test"},
    "Error Guessing": {"Fault Injection Test", "Concurrency/Timing Test"},
    "State Transition Analysis": {"State Transition Test"},
    "Requirements Analysis": {"Functional Test", "Fault Injection Test"},
}
OVERRIDE_TYPES = {"Resource Usage Test", "Accuracy Test", "Concurrency/Timing Test"}

NAME_RE = re.compile(r"^SWUT_(?:<init>|\w+)_\d{3}$")
TEST_REF_RE = re.compile(r"^[\w$]+\.\S.*$")
TRACE_RE = re.compile(r"^(?:sdd|src|test):\S")
CHANGE_STATUSES = ("new", "changed", "unchanged")
# Unit / Method ID of the SDD, e.g. LD_MATCH_UT_001 / LD_MATCH_UT_001_MT_002
UNIT_ID_RE = re.compile(r"^[A-Za-z0-9]+(?:[-_][A-Za-z0-9]+)*_UT_\d+$")
VERIFIES_RE = re.compile(r"^[A-Za-z0-9]+(?:[-_][A-Za-z0-9]+)*_UT_\d+_MT_\d+$")
VERIFIES_PLACEHOLDER = "[SDD-ID chưa cập nhật cho method này]"
# SRS IDs of the source requirement document (FR-LIVE-005, NFR-PERF-001, BR-006, AC-LIVE-006, ...)
REQ_RE = re.compile(r"^(?:(?:FR|NFR|AC)-[A-Z0-9]+-\d{3}|BR-\d{3}|(?:BG|RK|C|A)-\d+)$")
REQ_FIND_RE = re.compile(r"\b(?:(?:FR|NFR|AC)-[A-Z0-9]+-\d{3}|BR-\d{3})\b")
NUMBERED_RE = re.compile(r"^(\d+)\. \S")
DESCRIPTION_SECTIONS = ("● Test target:", "● Objective:")
FORBIDDEN_PRE_ACTION = re.compile(r"no state change before the call", re.IGNORECASE)
# text-only output policy (TEXT_ONLY_OUTPUT_POLICY.md): nothing of this may appear in a report
DIAGRAM_TOKENS = re.compile(r"```\s*(?:plantuml|mermaid|dot|uml)|!\[[^\]]*\]\([^)]*\)|@startuml|\.puml\b|\.mmd\b",
                            re.IGNORECASE)


def fail(msg):
    print("ERROR: " + msg)
    sys.exit(1)


def warn(msg):
    print("WARNING: " + msg)


def read(path):
    return Path(path).read_text(encoding="utf-8")


def write(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


# ---------------------------------------------------------------------------- workspace

def default_root():
    """LD_WORKSPACE env, else the workspace that contains AI-skill-agent (…/LiveApp)."""
    import os
    env = os.environ.get("LD_WORKSPACE")
    if env:
        return Path(env).resolve()
    guess = AGENT_DIR.parent.parent
    if (guess / "docs").is_dir() or (guess / "src").is_dir():
        return guess
    fail("workspace root not found: neither docs/ nor src/ exists next to AI-skill-agent (%s). "
         "Pass --root <dir> (a folder holding docs/SWE.3/<Component>/ and src/<module>/) "
         "or set LD_WORKSPACE." % guess)


def kebab(component):
    """LiveEngine -> live-engine, DictStore -> dict-store, ASR -> asr, Matcher -> matcher."""
    s = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "-", component)
    s = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", "-", s)
    return s.replace("_", "-").lower()


def add_common_args(parser):
    parser.add_argument("component", help="component name as in the SDD file name "
                                          "LD_SWE3_SDD_<Component>.md, e.g. Matcher, LiveEngine")
    parser.add_argument("--root", default="", help="workspace root holding docs/ and src/ "
                                                    "(default: LD_WORKSPACE or the folder above AI-skill-agent)")
    parser.add_argument("--module", default="", help="Gradle module dir under src/ "
                                                      "(default: kebab-case of the component)")
    parser.add_argument("--out-dir", default="", help="output folder (default: docs/SWE.4/<Component>)")
    parser.add_argument("--sdd", default="", help="SDD path (default: docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md)")


class Paths:
    """Resolved workspace layout of one component (nothing is created here)."""

    def __init__(self, args):
        self.component = args.component
        self.root = Path(args.root).resolve() if getattr(args, "root", "") else default_root()
        self.module = getattr(args, "module", "") or kebab(self.component)
        self.module_dir = self.root / "src" / self.module
        main_kt = self.module_dir / "src" / "main" / "kotlin"
        main_java = self.module_dir / "src" / "main" / "java"
        # Kotlin sources normally live in src/main/kotlin; src/main/java is accepted when it holds .kt files
        self.main_src = main_kt if main_kt.is_dir() or not any(main_java.rglob("*.kt")) else main_java
        self.test_src = self.module_dir / "src" / "test" / "kotlin"
        sdd = getattr(args, "sdd", "")
        self.sdd = Path(sdd) if sdd else (self.root / "docs" / "SWE.3" / self.component
                                          / ("LD_SWE3_SDD_%s.md" % self.component))
        out = getattr(args, "out_dir", "")
        self.out_dir = Path(out).resolve() if out else self.root / "docs" / "SWE.4" / self.component
        self.work_dir = self.out_dir / "_work"
        self.qa_dir = self.root / "docs" / "SWE.4" / "QA"
        c = self.component
        self.rows_json = self.work_dir / ("LD_SWE4_UnitTestcase_%s_rows.json" % c)
        self.obsolete_json = self.work_dir / ("LD_SWE4_UnitTestcase_%s_obsolete.json" % c)
        self.fingerprint_json = self.work_dir / ("LD_SWE4_UnitTestcase_%s_fingerprint.json" % c)
        self.manual_json = self.work_dir / ("LD_SWE4_UnitTestcase_%s_manual_results.json" % c)
        self.data_json = self.work_dir / ("LD_SWE4_UnitTestReport_%s_data.json" % c)
        self.testcase_md = self.out_dir / ("LD_SWE4_UnitTestcase_%s.md" % c)
        self.report_md = self.out_dir / ("LD_SWE4_UnitTestReport_%s.md" % c)

    def rel(self, path):
        """Workspace-relative POSIX path when possible (used in evidence strings)."""
        try:
            return Path(path).resolve().relative_to(self.root).as_posix()
        except ValueError:
            return Path(path).resolve().as_posix()

    def results_dir(self, explicit=""):
        """build/test-results/<task>/ holding TEST-*.xml (JVM: test, Android library: testDebugUnitTest)."""
        if explicit:
            return Path(explicit)
        base = self.module_dir / "build" / "test-results"
        cands = sorted(p.parent for p in base.glob("*/TEST-*.xml")) if base.is_dir() else []
        cands = sorted(set(cands))
        if not cands:
            return None
        if len(cands) > 1:
            fail("several test-result folders under %s: %s - pass --results-dir"
                 % (base, [c.name for c in cands]))
        return cands[0]

    def kover_xml(self, explicit=""):
        if explicit:
            return Path(explicit)
        base = self.module_dir / "build" / "reports" / "kover"
        cands = sorted(base.glob("*.xml")) if base.is_dir() else []
        if not cands:
            return None
        # prefer report.xml (koverXmlReport), then reportDebug.xml (Android variant)
        for pref in ("report.xml", "reportDebug.xml"):
            for c in cands:
                if c.name == pref:
                    return c
        return cands[0]


# ---------------------------------------------------------------------------- rows JSON

def check_numbered(text):
    """True if the top-level lines are numbered 1., 2., ... (indented lines are sub-items)."""
    expected = 1
    for line in text.split("\n"):
        if line.startswith(" ") or not line.strip():
            continue
        m = NUMBERED_RE.match(line)
        if not m or int(m.group(1)) != expected:
            return False
        expected += 1
    return expected > 1


def load_rows(path):
    path = Path(path)
    if not path.is_file():
        fail("rows JSON not found (run gen-test-case first): %s" % path)
    data = json.loads(read(path))
    if not isinstance(data, dict) or not isinstance(data.get("rows"), list):
        fail("%s: not a rows JSON (need an object with a 'rows' list)" % path)
    return data


STR_KEYS = ["name", "description", "feature", "test_design_method", "test_type", "verifies",
            "test_method", "pre_action", "action", "expected_result", "tester", "reviewer",
            "tested_on", "actual_result", "evaluation", "confidence_flag"]


def validate_rows(data):
    """Schema + mapping-spec validation of a rows JSON (fails with a precise message)."""
    if not isinstance(data, dict) or not data.get("component"):
        fail('missing "component"')
    rows = data.get("rows")
    if not isinstance(rows, list) or not rows:
        fail('"rows" must be a non-empty list')
    seen = set()
    for i, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            fail("row %d: not an object" % i)
        bad = [k for k in STR_KEYS if k not in row or not isinstance(row[k], str)]
        if bad:
            fail("row %d: missing/invalid string keys: %s" % (i, bad))
        where = "row %d (%s)" % (i, row["name"])
        if not NAME_RE.match(row["name"]):
            fail("%s: name must match SWUT_<method>_<NNN>" % where)
        if row["name"] in seen:
            fail("%s: duplicate name" % where)
        seen.add(row["name"])
        if row["test_design_method"] not in TDMS:
            fail("%s: test_design_method %r not in %s" % (where, row["test_design_method"], list(TDMS)))
        if row["test_type"] not in TEST_TYPES:
            fail("%s: test_type %r not in %s" % (where, row["test_type"], list(TEST_TYPES)))
        if (row["test_type"] not in TDM_TYPES[row["test_design_method"]]
                and row["test_type"] not in OVERRIDE_TYPES):
            fail("%s: test_type %r is not allowed for %r (mapping spec section 5)"
                 % (where, row["test_type"], row["test_design_method"]))
        if row["test_method"] not in TEST_METHODS:
            fail("%s: test_method %r not in %s" % (where, row["test_method"], list(TEST_METHODS)))
        if row.get("test_ref") and not TEST_REF_RE.match(row["test_ref"]):
            fail("%s: test_ref must be <TestClass>.<kotlinMethod>" % where)
        if "trace" in row and not (isinstance(row["trace"], list)
                                   and all(isinstance(t, str) and TRACE_RE.match(t) for t in row["trace"])):
            fail("%s: trace must be a list of fingerprint keys sdd:/src:/test:..." % where)
        if "requirement_refs" in row:
            refs = row["requirement_refs"]
            if not (isinstance(refs, list) and all(isinstance(r, str) and REQ_RE.match(r) for r in refs)):
                fail("%s: requirement_refs must be a list of SRS IDs (FR-/NFR-/BR-/AC-/BG-/RK-/C-/A-)" % where)
        if "unit_id" in row and row["unit_id"] and not UNIT_ID_RE.match(row["unit_id"]):
            fail("%s: unit_id %r is not an SDD Unit ID (…_UT_nnn)" % (where, row["unit_id"]))
        if "change_status" in row and row["change_status"] not in CHANGE_STATUSES:
            fail("%s: change_status %r not in %s" % (where, row["change_status"], list(CHANGE_STATUSES)))
        for k in ("tester", "reviewer"):
            if row[k].strip():
                fail("%s: %s must be empty (mapping spec section 11)" % (where, k))
        if not all(sec in row["description"] for sec in DESCRIPTION_SECTIONS):
            fail("%s: description must contain %s (mapping spec section 2)" % (where, list(DESCRIPTION_SECTIONS)))
        # empty = non-software-unit (class not in the SDD unit map, mapping spec section 7)
        if row["verifies"] not in ("", VERIFIES_PLACEHOLDER) and not VERIFIES_RE.match(row["verifies"]):
            fail("%s: verifies must be the SDD Method ID only (e.g. LD_MATCH_UT_001_MT_001) or empty "
                 "for a non-software-unit" % where)
        if row["pre_action"] != "No pre-condition required." and not check_numbered(row["pre_action"]):
            fail("%s: pre_action must be numbered 1., 2., ... (mapping spec section 8)" % where)
        if FORBIDDEN_PRE_ACTION.search(row["pre_action"]):
            fail("%s: pre_action must not contain 'no state change' notes (mapping spec section 8)" % where)
        if not check_numbered(row["expected_result"]):
            fail("%s: expected_result must be numbered 1., 2., ... (mapping spec section 10)" % where)
        ev = row["evaluation"]
        if ev not in EVALUATIONS:
            fail("%s: evaluation %r not in %s" % (where, ev, list(EVALUATIONS)))
        if row["test_method"] == "Auto" and ev == "Manual":
            fail("%s: an Auto row cannot be 'Manual'" % where)
        if row["test_method"] != "Auto" and ev in ("Planned", "Blocked"):
            fail("%s: a %s row is 'Manual' until the owner records a result" % (where, row["test_method"]))
        if ev in ("Planned", "Manual") and (row["actual_result"].strip() or row["tested_on"].strip()):
            fail("%s: %s rows must have empty actual_result and tested_on (mapping spec section 13)" % (where, ev))
        if ev in ("Pass", "Fail", "Blocked"):
            ar = row["actual_result"]
            if not ar.startswith("Result:\n") or "\nEvidence: " not in ar:
                fail("%s: actual_result must be 'Result:\\n...\\nEvidence: ...' (mapping spec section 13)" % where)
            try:
                import datetime
                datetime.date.fromisoformat(row["tested_on"])
            except ValueError:
                fail("%s: tested_on must be an ISO date YYYY-MM-DD for an executed row" % where)
    return rows


def test_of(row):
    """(test class, test method) a row is executed as: its test_ref (a mapped existing test) when
    set, else the gen-test-code naming rule  <feature>Test / name without SWUT_ (<init> -> init)."""
    if row.get("test_ref"):
        cls, method = row["test_ref"].split(".", 1)
        return cls, method
    return row["feature"] + "Test", row["name"][len("SWUT_"):].replace("<init>", "init")


# ---------------------------------------------------------------------------- JUnit XML

def norm_tc_name(name):
    """JUnit 5 reports 'match_001()' - strip the parameter list."""
    return re.sub(r"\(.*\)$", "", (name or "").strip())


def load_junit(results_dir):
    """TEST-*.xml -> {simple outer test class: {fqcn, timestamp, xml, testcases:[...]}}.

    Nested test classes (Outer$Inner) are merged into the outer class.
    A testcase dict: name, classname, status (pass|fail|skipped), message, time.
    """
    suites = {}
    for xml in sorted(Path(results_dir).glob("TEST-*.xml")):
        try:
            root = ET.parse(str(xml)).getroot()
        except ET.ParseError as exc:
            fail("%s is not well-formed XML: %s" % (xml, exc))
        roots = [root] if root.tag == "testsuite" else root.findall("testsuite")
        for suite in roots:
            fqcn = suite.get("name", xml.stem[5:])
            simple = fqcn.split(".")[-1].split("$")[0]
            entry = suites.setdefault(simple, {"fqcn": fqcn.split("$")[0], "timestamp": "",
                                               "xml": [], "testcases": []})
            entry["timestamp"] = entry["timestamp"] or (suite.get("timestamp") or "")
            entry["xml"].append(xml)
            for tc in suite.findall("testcase"):
                bad = tc.find("failure")
                if bad is None:
                    bad = tc.find("error")
                if bad is not None:
                    status = "fail"
                    msg = (bad.get("message") or bad.get("type") or "").strip().splitlines()
                    message = msg[0] if msg else "(no failure message)"
                elif tc.find("skipped") is not None:
                    status, message = "skipped", ""
                else:
                    status, message = "pass", ""
                entry["testcases"].append({"name": tc.get("name", ""), "classname": tc.get("classname", fqcn),
                                           "status": status, "message": message,
                                           "time": tc.get("time", "")})
    return suites


def find_testcases(row, suites):
    """Executed testcases belonging to a row: normalised method name equal to the row's test method
    (JUnit 5 reports 'name()'), or the row ID token SWUT_<m>_<NNN> inside the reported name
    (@DisplayName / @ParameterizedTest(name=...)). One row may own several invocations."""
    cls, method = test_of(row)
    suite = suites.get(cls)
    if not suite:
        return []
    token = re.compile(r"(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])" % re.escape(row["name"]))
    hits = []
    for tc in suite["testcases"]:
        n = norm_tc_name(tc["name"])
        if n == method or n.startswith(method + "[") or token.search(tc["name"]):
            hits.append(tc)
    return hits


def row_status(testcases):
    """Aggregate of the invocations of one row -> Pass / Fail / Blocked / None (no test ran)."""
    if not testcases:
        return None
    if any(t["status"] == "fail" for t in testcases):
        return "Fail"
    if any(t["status"] == "skipped" for t in testcases):
        return "Blocked"
    return "Pass"


# ---------------------------------------------------------------------------- Kover XML

def load_kover(xml_path):
    """Kover XML (JaCoCo report format) -> {outer simple class name: counters}.

    counters = {"line": [missed, covered], "branch": [...], "instr": [...], "fqcn": set(), "source": set()}
    Nested / anonymous / companion classes (Foo$Bar) are summed into Foo; <class> elements
    without counters are ignored.
    """
    root = ET.parse(str(xml_path)).getroot()
    out = {}
    for pkg in root.iter("package"):
        for cls in pkg.findall("class"):
            fq = cls.get("name", "")
            simple = fq.split("/")[-1].split("$")[0]
            for ctr in cls.findall("counter"):
                key = {"LINE": "line", "BRANCH": "branch", "INSTRUCTION": "instr"}.get(ctr.get("type"))
                if key is None:
                    continue
                entry = out.setdefault(simple, {"line": [0, 0], "branch": [0, 0], "instr": [0, 0],
                                                "fqcn": set(), "source": set()})
                entry[key][0] += int(ctr.get("missed", 0))
                entry[key][1] += int(ctr.get("covered", 0))
                entry["fqcn"].add(fq.split("$")[0].replace("/", "."))
                if cls.get("sourcefilename"):
                    entry["source"].add(cls.get("sourcefilename"))
    return out


def unit_counters(kover, unit):
    """Counters of a unit: the class itself, or its top-level-function facade <Unit>Kt."""
    for key in (unit, unit + "Kt"):
        if key in kover:
            return kover[key]
    return None


def pct(pair):
    """[missed, covered] -> percent with one decimal; nothing to cover -> 100.0."""
    total = pair[0] + pair[1]
    return 100.0 if total == 0 else round(100.0 * pair[1] / total, 1)


# ---------------------------------------------------------------------------- Markdown

def cell(value):
    """One table cell: single line, no pipe (policy: use the broken bar)."""
    s = "" if value is None else str(value)
    return s.replace("|", "¦").replace("\r", "").replace("\n", "; ").strip()


def md_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        lines.append("| " + " | ".join(cell(c) for c in r) + " |")
    return "\n".join(lines)


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def clean_cell(text):
    """Strip emphasis / code ticks / template brackets from an SDD cell."""
    t = text.strip()
    t = re.sub(r"^\*+|\*+$", "", t).strip()
    t = t.strip("`").strip()
    return t


def parse_md_tables(lines):
    """Yield (start_line_index, headers, rows) for every pipe table of a list of lines.
    Rows are lists of cleaned cells; the separator row is skipped."""
    i, n = 0, len(lines)
    while i < n:
        if lines[i].lstrip().startswith("|") and i + 1 < n and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
            headers = [clean_cell(c) for c in split_row(lines[i])]
            j, rows = i + 2, []
            while j < n and lines[j].lstrip().startswith("|"):
                rows.append([clean_cell(c) for c in split_row(lines[j])])
                j += 1
            yield i, headers, rows
            i = j
        else:
            i += 1
