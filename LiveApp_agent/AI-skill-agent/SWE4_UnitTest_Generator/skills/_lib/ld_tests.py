"""Scanner of Kotlin TEST sources (JUnit 5 / vintage): test functions, KDoc tags, markers.

scan_test_file(text) -> [ {name, line, kdoc, annotations, display_name, tags, disabled, body} ]
scan_markers(text)   -> [ {kind: SKIPPED|OBSOLETE, reason, row, line} ]
declared_classes(text) -> [class names]
"""
import re
from pathlib import Path

TEST_ANNOTATIONS = ("Test", "ParameterizedTest", "RepeatedTest", "TestFactory", "TestTemplate")
_ARGS = r'\((?:[^()"]|"(?:[^"\\]|\\.)*"|\([^()]*\))*\)'
TEST_FN_RE = re.compile(
    r"(?:(?P<kdoc>/\*\*(?:(?!\*/).)*?\*/)\s*)?"
    r"(?P<ann>(?:@[\w.:]+(?:%s)?\s*)+)"
    r"(?:(?:public|private|internal|protected|override|suspend|open)\s+)*"
    r"fun\s+(?P<name>`[^`]+`|\w+)\s*\(" % _ARGS, re.DOTALL)
ROW_ID_RE = re.compile(r"SWUT_(?:<init>|\w+)_\d{3}")


def _blank_line_comments(text):
    return re.sub(r"(?m)^[ \t]*//.*$", lambda m: " " * len(m.group(0)), text)


def _line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def _body(text, start):
    i = text.find("{", start)
    if i < 0:
        return ""
    depth = 0
    for k in range(i, len(text)):
        if text[k] == "{":
            depth += 1
        elif text[k] == "}":
            depth -= 1
            if depth == 0:
                return text[i:k + 1]
    return text[i:]


def scan_test_file(text):
    out = []
    clean = _blank_line_comments(text)
    for m in TEST_FN_RE.finditer(clean):
        ann = m.group("ann")
        names = re.findall(r"@([\w.]+)", ann)
        if not any(n.split(".")[-1] in TEST_ANNOTATIONS for n in names):
            continue
        dn = re.search(r'@DisplayName\(\s*"((?:[^"\\]|\\.)*)"', ann)
        pt = re.search(r'@(?:ParameterizedTest|RepeatedTest)\(\s*name\s*=\s*"((?:[^"\\]|\\.)*)"', ann)
        out.append({
            "name": m.group("name").strip("`"), "line": _line_of(clean, m.start("name")),
            "kdoc": m.group("kdoc") or "", "annotations": names,
            "display_name": (dn.group(1) if dn else "") or (pt.group(1) if pt else ""),
            "tags": re.findall(r'@Tag\(\s*"([^"]+)"', ann),
            "disabled": any(n.split(".")[-1] in ("Disabled", "Ignore") for n in names),
            "body": _body(clean, m.end()),
        })
    return out


def scan_markers(text):
    out = []
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        m = re.search(r"//\s*(SKIPPED|OBSOLETE)\s*:\s*(.*)$", ln)
        if not m:
            continue
        row = None
        for k in range(i, min(i + 11, len(lines))):
            r = ROW_ID_RE.search(lines[k])
            if r:
                row = r.group(0)
                break
        out.append({"kind": m.group(1), "reason": m.group(2).strip(), "row": row, "line": i + 1})
    return out


def declared_classes(text):
    clean = _blank_line_comments(text)
    return re.findall(r"(?m)^\s*(?:@\w+(?:\([^)]*\))?\s+)*(?:(?:public|internal|abstract|open|inner)\s+)*class\s+(\w+)", clean)


def kt_files(root):
    root = Path(root)
    if not root.is_dir():
        return []
    return sorted(p for p in root.rglob("*.kt") if "build" not in p.parts)
