#!/usr/bin/env python3
"""Fingerprint the pipeline inputs per method/section and diff two fingerprints (incremental runs).

Part of the gen-test-case skill (see skills/gen-test-case/SKILL.md, step 1 / 3I / 6).

Usage (from the agent folder; default paths follow the workspace layout, see ld_common.Paths):
    py -I skills\\gen-test-case\\scripts\\fingerprint.py snapshot <Component> [--root <ws>] [--out <file>]
    py -I skills\\gen-test-case\\scripts\\fingerprint.py diff <baseline.json> <current.json>
    py -I skills\\gen-test-case\\scripts\\fingerprint.py refresh-tests <Component> [--root <ws>] [--baseline <file>]
        (gen-test-code, after its run: re-hash only the test:* keys so the tests it just wrote are
         not reported as changes by the next gen-test-case run; sdd:/src: keys stay untouched)

Keys (one short sha256 per key, computed on whitespace/comment-normalised text):

  sdd:<Unit>.<method>      SDD method subsection (#### 3.x.6.N <method>) under unit ## 3.x <Unit>
  sdd:<Unit>#<title>       any other subsection of a unit (Internal State, Algorithm Design, ...)
  sdd:#<title>             a section outside the unit chapter (e.g. 2.3, a "Sequence:" heading);
                           sdd:#cover = text before the first heading
  src:<Class>.<method>     production function (all overloads together; constructors/init blocks = <init>)
  src:<Class>#members      the rest of the top-level class: header, properties, constants, enum entries
  src:<File>Kt.<function>  top-level function of a file (the JVM facade name Kover reports)
  test:<Class>.<method>    test class function (@Test functions, setUp, helpers)
  test:<Class>#members     the rest of the test class (fields, extensions, annotations)

Nested classes and companion objects are flattened into their top-level class (conservative).
Section numbers are stripped from the keys, so renumbering an SDD does not show as a change.

`snapshot` also stores the same-class call graph ("calls": key -> the keys of the functions of the
same class it invokes), so a change in a private helper reaches the functions using it.

`diff` prints {"added", "removed", "modified", "propagated"} as JSON (keys sorted), exit 0.
"propagated" maps every function that is not itself changed but calls a changed function of its
class - directly or through other helpers - to those changed keys.  The rows JSON `trace` field of
gen-test-case refers to these keys.
"""
import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_lib"))
from ld_common import Paths, add_common_args, fail, read, write  # noqa: E402
from ld_kotlin import call_graph, norm, parse_kotlin, short_hash  # noqa: E402

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
SECTION_NO_RE = re.compile(r"^\d+(?:\.\d+)*\.?\s+")


# ---------------------------------------------------------------- SDD (markdown)

def sdd_fingerprints(path, unit_chapter):
    lines = read(path).splitlines()
    sections, key, buf = {}, "sdd:#cover", []
    unit, iface_level = None, None

    def flush():
        if key:
            sections[key] = sections.get(key, "") + "\n" + norm("\n".join(buf))

    for line in lines:
        m = HEADING_RE.match(line)
        if not m:
            buf.append(line)
            continue
        flush()
        buf = []
        level, raw = len(m.group(1)), m.group(2)
        title = SECTION_NO_RE.sub("", raw).strip()
        number = raw[:len(raw) - len(SECTION_NO_RE.sub("", raw))].strip().rstrip(".")
        if level == 2:
            if number.split(".")[0] == unit_chapter and number.count(".") == 1:
                unit = re.split(r"[\s(]", title.strip("[]"), maxsplit=1)[0] if title else number
            else:
                unit = None
            iface_level = None
            key = "sdd:%s#overview" % unit if unit else "sdd:#%s" % title
        elif unit and level == 3:
            iface_level = level if "interface specification" in title.lower() else None
            key = "sdd:%s#%s" % (unit, title)
        elif unit and iface_level and level == iface_level + 1:
            method = re.split(r"[\s(]", title, maxsplit=1)[0] if title else number
            key = "sdd:%s.%s" % (unit, method)
        elif unit:
            pass  # deeper heading (e.g. a state machine heading): stays part of the enclosing section
        else:
            key = "sdd:#%s" % title
        buf.append(raw)  # the heading text itself belongs to the section
    flush()
    return {k: short_hash(v) for k, v in sorted(sections.items())}


# ---------------------------------------------------------------- Kotlin

def kotlin_fingerprints(path, prefix):
    kf = parse_kotlin(Path(path).read_text(encoding="utf-8"), path)
    fp, calls = {}, {}
    for kc in kf.classes:
        base = "%s:%s" % (prefix, kc.name)
        for name, bodies in kc.methods.items():
            fp[base + "." + name] = short_hash("\n".join(sorted(b.text for b in bodies)))
        if kc.ctor_texts:
            fp[base + ".<init>"] = short_hash("\n".join(sorted(kc.ctor_texts)))
        fp[base + "#members"] = short_hash(norm(" ".join(kc.rest_texts)))
        for name, callees in call_graph(kc).items():
            calls["%s.%s" % (base, name)] = ["%s.%s" % (base, c) for c in callees]
    return fp, calls


def tree_fingerprints(root, prefix, pattern):
    fp, calls = {}, {}
    for path in sorted(Path(root).rglob(pattern)):
        if "build" in path.parts:
            continue
        f, c = kotlin_fingerprints(path, prefix)
        for k, v in f.items():           # same simple class name in two packages: merge, never lose a change
            fp[k] = short_hash(fp[k] + v) if k in fp else v
        for k, v in c.items():
            calls[k] = sorted(set(calls.get(k, [])) | set(v))
    return fp, calls


def propagate(changed, calls):
    """Callers (transitively, same class) of the changed keys: {caller: [changed callee keys]}."""
    callers = {}
    for caller, callees in calls.items():
        for callee in callees:
            callers.setdefault(callee, set()).add(caller)
    result = {}
    for key in changed:
        seen, todo = set(), [key]
        while todo:
            for caller in callers.get(todo.pop(), ()):
                if caller not in seen:
                    seen.add(caller)
                    todo.append(caller)
        for caller in seen - set(changed):
            result.setdefault(caller, set()).add(key)
    return {k: sorted(v) for k, v in sorted(result.items())}


def git_head(path):
    try:
        out = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                             capture_output=True, text=True, check=True, timeout=15)
        return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


# ---------------------------------------------------------------- commands

def snapshot(args):
    paths = Paths(args)
    for p in (paths.sdd, paths.main_src):
        if not Path(p).exists():
            fail("not found: %s" % p)
    keys, calls = {}, {}
    keys.update(sdd_fingerprints(paths.sdd, args.unit_chapter))
    trees = [(paths.main_src, "src", "*.kt")]
    if paths.test_src.is_dir():
        trees.append((paths.test_src, "test", "*Test.kt"))
    for root, prefix, pattern in trees:
        f, c = tree_fingerprints(root, prefix, pattern)
        keys.update(f)
        calls.update(c)
    out = Path(args.out) if args.out else paths.fingerprint_json
    data = {"version": 2, "language": "kotlin",
            "created": datetime.datetime.now().isoformat(timespec="seconds"),
            "sdd": paths.sdd.as_posix(), "src": Path(paths.main_src).as_posix(),
            "test": paths.test_src.as_posix(), "git_head": git_head(paths.main_src),
            "keys": dict(sorted(keys.items())), "calls": dict(sorted(calls.items()))}
    write(out, json.dumps(data, indent=1))
    counts = {p: sum(1 for k in keys if k.startswith(p + ":")) for p in ("sdd", "src", "test")}
    print("fingerprint: %s %s" % (out, json.dumps(counts)))


def refresh_tests(args):
    """Replace only the test:* keys/calls of a baseline (after gen-test-code wrote the tests)."""
    paths = Paths(args)
    path = Path(args.baseline) if args.baseline else paths.fingerprint_json
    if not path.is_file():
        print("no baseline at %s - nothing to refresh (run gen-test-case step 6 first)" % path)
        return
    data = json.loads(read(path))
    test_keys, test_calls = tree_fingerprints(paths.test_src, "test", "*Test.kt")
    keys = {k: v for k, v in data["keys"].items() if not k.startswith("test:")}
    keys.update(test_keys)
    calls = {k: v for k, v in data.get("calls", {}).items() if not k.startswith("test:")}
    calls.update(test_calls)
    data.update(keys=dict(sorted(keys.items())), calls=dict(sorted(calls.items())),
                test=paths.test_src.as_posix(),
                tests_refreshed=datetime.datetime.now().isoformat(timespec="seconds"))
    write(path, json.dumps(data, indent=1))
    print("refreshed test keys: %d in %s" % (len(test_keys), path))


def diff(args):
    base = json.loads(read(args.baseline))
    cur = json.loads(read(args.current))
    old, new = base["keys"], cur["keys"]
    result = {
        "added": sorted(k for k in new if k not in old),
        "removed": sorted(k for k in old if k not in new),
        "modified": sorted(k for k in new if k in old and new[k] != old[k]),
    }
    # a changed function also impacts its same-class callers: union of both call graphs, so a helper
    # that was added, removed or re-wired is followed from either side
    calls = {}
    for graph in (base.get("calls", {}), cur.get("calls", {})):
        for caller, callees in graph.items():
            calls.setdefault(caller, set()).update(callees)
    changed = result["added"] + result["removed"] + result["modified"]
    result["propagated"] = propagate(changed, {k: sorted(v) for k, v in calls.items()})
    print(json.dumps(result, indent=1, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snapshot")
    add_common_args(s)
    s.add_argument("--unit-chapter", default="3", help="SDD chapter holding the ## <n>.x <Unit> sections")
    s.add_argument("--out", default="", help="fingerprint file (default: <out-dir>/_work/..._fingerprint.json)")
    d = sub.add_parser("diff")
    d.add_argument("baseline")
    d.add_argument("current")
    r = sub.add_parser("refresh-tests")
    add_common_args(r)
    r.add_argument("--baseline", default="", help="baseline file (default: <out-dir>/_work/..._fingerprint.json)")
    args = parser.parse_args()
    {"snapshot": snapshot, "diff": diff, "refresh-tests": refresh_tests}[args.cmd](args)


if __name__ == "__main__":
    main()
