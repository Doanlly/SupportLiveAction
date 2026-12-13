#!/usr/bin/env python3
"""Inventory of the production Kotlin classes of a module (gen-test-case step 2, gen-test-code step 6).

For every class of src/<module>/src/main/kotlin: kind, unit / non-unit (against the SDD unit map),
trivial / generated exclusion, public functions with signature, decision points, suspend / Flow /
Android hints and a suggested test stack.  The result is the SCOPE of a run.

Usage (from the agent folder):
    py -I skills\\gen-test-case\\scripts\\scan_source.py Matcher [--root <ws>] [--json <out.json>]
    py -I skills\\gen-test-case\\scripts\\scan_source.py Matcher --write-kover-exclude
        -> writes src/<module>/kover-exclude.txt = every production class that is NOT a SUT class
           (SUT set = distinct `feature` values of the rows JSON), one Kover class pattern per line
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_lib"))
from ld_common import Paths, add_common_args, fail, load_rows, write  # noqa: E402
from ld_kotlin import parse_kotlin  # noqa: E402
from ld_sdd import parse_sdd  # noqa: E402

GENERATED_RE = re.compile(r"^(?:R|BuildConfig|Manifest|Hilt_.*|Dagger.*|.*_Factory|.*_MembersInjector|"
                          r".*_HiltModules.*|.*_Impl|.*Binding|.*Directions|ComposableSingletons.*)$")
CONST_RE = re.compile(r"^\s*(?:private\s+)?(?:const\s+)?va[lr]\b")


def classify_trivial(kc):
    """(trivial?, reason). Trivial = no testable logic of its own."""
    methods = [m for ms in kc.methods.values() for m in ms]
    logic = [m for m in methods if not m.is_abstract]
    has_init_logic = any(re.search(r"\b(?:init|require|check)\b", t) and "{" in t for t in kc.ctor_texts)
    if kc.kind == "interface" and not logic:
        return True, "pure interface"
    if kc.kind == "annotation":
        return True, "annotation"
    if kc.kind == "enum" and not logic:
        return True, "enum without logic"
    if kc.kind == "data" and not logic and not has_init_logic:
        return True, "data holder without logic"
    if kc.kind in ("object", "class") and not logic and not has_init_logic and "@Module" in kc.header:
        return True, "DI module (wiring only)"
    if kc.kind == "object" and not logic:
        return True, "constants holder"
    if kc.kind == "file" and not logic:
        return True, "top-level constants only"
    return False, ""


def stack_hint(kc, kf):
    hints = []
    text = " ".join(m.signature for ms in kc.methods.values() for m in ms) + " " + kc.header
    if any(m.is_suspend for ms in kc.methods.values() for m in ms) or "Flow<" in text:
        hints.append("coroutines/Flow: runTest + StandardTestDispatcher + Turbine")
    if "ViewModel" in kc.header:
        hints.append("ViewModel: MainDispatcherExtension; UiState (StateFlow) + UiEffect (one-shot) via Turbine; drive UiEvent through onEvent()")
    if "@Dao" in kc.header or "@Database" in kc.header or "@Entity" in kc.header:
        hints.append("Room: in-memory DB (Robolectric)")
    if kf.uses_compose or any("@Composable" in m.text for ms in kc.methods.values() for m in ms):
        hints.append("Compose UI Test (Robolectric, JUnit4 rule via vintage)")
    elif kf.needs_android:
        hints.append("Android framework: Robolectric, or wrap behind an interface and fake it")
    if re.search(r":\s*Service\b|: LifecycleService", kc.header):
        hints.append("Service: Robolectric ServiceController; business logic belongs in a plain class")
    return hints or ["plain JUnit5 + MockK"]


def scan(paths, unit_names):
    root = paths.main_src
    if not root.is_dir():
        fail("main source folder not found: %s (expected src/%s/src/main/kotlin)" % (root, paths.module))
    classes = []
    for f in sorted(root.rglob("*.kt")):
        if "build" in f.parts:
            continue
        kf = parse_kotlin(f.read_text(encoding="utf-8"), f)
        for kc in kf.classes:
            methods = [m for ms in kc.methods.values() for m in ms]
            public = [m for m in methods if m.visibility in ("public", "internal", "protected")]
            trivial, why = classify_trivial(kc)
            generated = bool(GENERATED_RE.match(kc.name))
            entry = {
                "class": kc.name, "fqcn": (kf.package + "." + kc.name) if kf.package else kc.name,
                "kind": kc.kind, "package": kf.package, "file": f.relative_to(paths.module_dir).as_posix(),
                "line": kc.line, "nested": [n for n, _ in kc.nested],
                "unit": kc.name in unit_names or (kc.name.endswith("Kt") and kc.name[:-2] in unit_names),
                "excluded": "generated" if generated else ("trivial: " + why if trivial else ""),
                "functions": [{"name": m.name, "signature": m.signature, "visibility": m.visibility,
                               "line": m.line, "suspend": m.is_suspend, "abstract": m.is_abstract,
                               "decisions": m.decisions, "throws": m.throws} for m in methods],
                "public_functions": len(public), "decisions": sum(m.decisions for m in methods),
                "needs_android": kf.needs_android, "stack": stack_hint(kc, kf),
            }
            classes.append(entry)
    return classes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(ap)
    ap.add_argument("--json", default="", help="write the inventory to this file")
    ap.add_argument("--write-kover-exclude", action="store_true",
                    help="write src/<module>/kover-exclude.txt from the rows JSON feature set")
    ap.add_argument("--rows", default="", help="rows JSON (default: <out-dir>/_work/..._rows.json)")
    ap.add_argument("--unit-chapter", default="3")
    args = ap.parse_args()
    paths = Paths(args)
    unit_names = set()
    if paths.sdd.is_file():
        unit_names = {u["name"] for u in parse_sdd(paths.sdd, args.unit_chapter)["units"]}
    else:
        print("note: SDD not found (%s) - every class is reported as non-unit" % paths.sdd)
    classes = scan(paths, unit_names)
    in_scope = [c for c in classes if not c["excluded"]]
    units = [c for c in in_scope if c["unit"]]
    print("module %s: %d classes, %d in scope (%d software units, %d non-software-units), %d excluded"
          % (paths.module, len(classes), len(in_scope), len(units), len(in_scope) - len(units),
             len(classes) - len(in_scope)))
    for c in classes:
        tag = ("EXCLUDED (%s)" % c["excluded"]) if c["excluded"] else ("unit" if c["unit"] else "non-unit")
        print("- %-28s %-10s %-22s %s:%d  fn=%d decisions=%d" % (c["class"], c["kind"], tag, c["file"], c["line"],
                                                              c["public_functions"], c["decisions"]))
        if not c["excluded"]:
            print("    stack: %s" % "; ".join(c["stack"]))
    unknown = sorted(unit_names - {c["class"] for c in classes})
    if unknown:
        print("WARNING: SDD units without a Kotlin class in %s: %s" % (paths.main_src, unknown))
    if args.json:
        write(args.json, json.dumps({"module": paths.module, "classes": classes}, ensure_ascii=False, indent=1))
        print("wrote", args.json)
    if args.write_kover_exclude:
        rows_path = Path(args.rows) if args.rows else paths.rows_json
        sut = {r["feature"] for r in load_rows(rows_path)["rows"]}
        lines = ["# Generated by gen-test-code - the Kover report contains only the classes under test.",
                 "# One Kover class pattern per line ('#' = comment); applied by the kover { } block of",
                 "# src/%s/build.gradle.kts (see skills/gen-test-code/guidelines/kover-config.gradle.kts)." % paths.module,
                 "# SUT set (rows JSON `feature`): " + ", ".join(sorted(sut))]
        for c in classes:
            if c["class"] in sut:
                continue
            lines.append(c["fqcn"])
            lines.append(c["fqcn"] + "$*")
        target = paths.module_dir / "kover-exclude.txt"
        write(target, "\n".join(lines) + "\n")
        print("wrote %s (%d excluded classes, %d SUT classes)"
              % (target, sum(1 for c in classes if c["class"] not in sut), len(sut)))


if __name__ == "__main__":
    main()
