#!/usr/bin/env python3
"""PHASE_D (code-construct) output validator - LiveApp SWE.3 (Kotlin).

Usage (from workspace root; Windows: py -3 ... or python ...):
    py -3 .claude/skills/code-construct/scripts/validate_phase_d.py <Component>
        [--root <workspace>] [--source <dir>] [--scope all|domain] [--baseline]
        [--compare-backup <dir>] [--diagram-mode text|puml]

Checks the Kotlin source in src/<Component>/src/main/kotlin against the SDD (docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md):
section 6.1 file list, section 6.2 strict two-way mapping (Unit ID / Method ID in KDoc, signature verbatim), package/path, and the
statically checkable rules of kotlin-coding-rules.md (KT-xx) and android-architecture-rules.md (AR-xx). It does NOT build.
Exit code 1 on any FAIL. WARN = needs a human look (PHASE_CODE_REVIEW).

--scope domain  : only files under domain/ (checkpoint of PHASE_D step 2).
--baseline      : files/methods listed in the SDD but not yet in source are reported as NEW (WARN), not FAIL.
--compare-backup: compare src with a backup of the baseline; modified/deleted baseline files are WARN.
--diagram-mode  : text (default) also cross-checks T-SEQ message names against the source; puml skips that cross-check.
Stdlib only.
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # python -I drops the script dir from sys.path
import sdd_text as T  # noqa: E402

R = T.Reporter()
FUN_RE = re.compile(r"\bfun\s+(?:<[^>]*>\s*)?(?:[\w.<>?,\s]+?\.)?(\w+)\s*\(")
TYPE_RE = re.compile(r"^(?:@\w+(?:\([^)]*\))?[ \t]*)*((?:(?:public|internal|private|protected|open|abstract|sealed|data|enum|annotation|"
                     r"value|inline|fun)[ \t]+)*)(class|interface|object)[ \t]+(\w+)", re.MULTILINE)
SECRET_RES = [
    (re.compile(r"AIza[0-9A-Za-z_\-]{35}"), "Google API key pattern"),
    (re.compile(r"\bsk-[A-Za-z0-9]{20,}"), "secret key pattern (sk-...)"),
    (re.compile(r"(?i)(api[_-]?key|secret|password|service[_-]?role)\w*\s*[:=]\s*\"[^\"$]{8,}\""), "hard-coded secret"),
    (re.compile(r"api\.openai\.com|generativelanguage\.googleapis\.com|api\.anthropic\.com"), "AI provider URL in client (C-1)"),
]
NONUNIT_ANNOT = ("@Composable", "@Preview", "@Provides", "@Binds", "@Query", "@Insert", "@Update", "@Delete", "@Upsert", "@Transaction")


def blank(code, keep_strings):
    """Blank comments (and optionally strings) while preserving positions/newlines."""
    out = []
    i, n = 0, len(code)
    while i < n:
        c = code[i]
        if code.startswith("//", i):
            j = code.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif code.startswith("/*", i):
            j = code.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append("".join(ch if ch == "\n" else " " for ch in code[i:j]))
            i = j
        elif code.startswith('"""', i):
            j = code.find('"""', i + 3)
            j = n if j < 0 else j + 3
            seg = code[i:j]
            out.append(seg if keep_strings else "".join(ch if ch == "\n" else " " for ch in seg))
            i = j
        elif c == '"':
            j = i + 1
            while j < n and code[j] != '"' and code[j] != "\n":
                j += 2 if code[j] == "\\" else 1
            j = min(j + 1, n)
            seg = code[i:j]
            out.append(seg if keep_strings else '"' + " " * max(0, len(seg) - 2) + '"')
            i = j
        elif c == "'" and i + 2 < n and (code[i + 2] == "'" or code[i + 1] == "\\"):
            j = code.find("'", i + 2)
            j = n if j < 0 else j + 1
            out.append("'" + " " * max(0, j - i - 2) + "'")
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


def kdoc_before(text, pos):
    """KDoc text immediately before declaration at pos (skipping annotation lines), or ''."""
    head = text[:pos]
    lines = head.split("\n")
    # drop the current line's prefix part (modifiers on same line are included in pos), walk back over annotations
    idx = len(lines) - 1
    cur = lines[idx]
    idx -= 1
    while idx >= 0 and (lines[idx].strip().startswith("@") or not lines[idx].strip()):
        if not lines[idx].strip() and idx < len(lines) - 2:
            break
        idx -= 1
    if idx < 0:
        return ""
    prev = "\n".join(lines[: idx + 1]).rstrip()
    if prev.endswith("*/"):
        s = prev.rfind("/**")
        if s >= 0:
            return prev[s:]
    return ""


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def parse_functions(orig, nocomment):
    """Yield dict(name, pos, line, header, has_body, doc, annots, mods)."""
    res = []
    for m in FUN_RE.finditer(nocomment):
        # start of declaration = start of line, include modifiers on the same line
        ls = nocomment.rfind("\n", 0, m.start()) + 1
        prefix = nocomment[ls:m.start()]
        if re.search(r"[=({]\s*$", prefix.strip()) and not re.match(r"^\s*((@\w+(\([^)]*\))?|\w+)\s+)*$", prefix):
            continue
        # params
        i = m.end()
        depth, n = 1, len(nocomment)
        while i < n and depth:
            if nocomment[i] == "(":
                depth += 1
            elif nocomment[i] == ")":
                depth -= 1
            i += 1
        rest_start = i
        j = rest_start
        while j < n and nocomment[j] not in "{=\n":
            j += 1
        ret = nocomment[rest_start:j]
        # continuation onto next line (return type on next line is rare) - ignore
        k = j
        while k < n and nocomment[k] in " \t\r\n":
            k += 1
        has_body = k < n and nocomment[k] in "{=" and (j >= n or nocomment[j] in "{=" or nocomment[k] in "{=")
        header = re.sub(r"\s+", " ", nocomment[ls:m.start()].strip() + " " + nocomment[m.start():rest_start].strip() + ret.rstrip()).strip()
        header = re.sub(r"^(?:@\w+(?:\([^)]*\))?\s+)+", "", header)
        mods = prefix
        res.append({"name": m.group(1), "pos": ls, "line": line_of(nocomment, m.start()), "header": header,
                    "has_body": has_body, "doc": kdoc_before(orig, ls + len(prefix) - len(prefix.lstrip())),
                    "mods": mods, "ctx_annots": nocomment[max(0, ls - 200):ls]})
    return res


def norm_sig(sig):
    s = re.sub(r"[`]", "", sig)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s*([(),:<>?])\s*", r"\1", s)
    s = re.sub(r"^(?:public\s+)", "", s)
    return s


def layer_of(rel):
    for lay in ("domain", "data", "presentation", "ui", "di"):
        if f"/{lay}/" in "/" + rel:
            return lay
    return "other"


def main():
    T.setup_stdout()
    ap = argparse.ArgumentParser(description="PHASE_D validator (LiveApp SWE.3, Kotlin)")
    ap.add_argument("component")
    ap.add_argument("--root", default=None)
    ap.add_argument("--source", default=None, help="module dir (default src/<Component>)")
    ap.add_argument("--scope", choices=["all", "domain"], default="all")
    ap.add_argument("--baseline", action="store_true")
    ap.add_argument("--compare-backup", default=None)
    ap.add_argument("--diagram-mode", choices=["text", "puml"], default=None)
    args = ap.parse_args()
    comp = args.component
    root = T.find_root(args.root, comp)
    spath = T.sdd_path(root, comp)
    if not spath.exists():
        print(f"[FAIL] SDD not found: {spath}")
        sys.exit(1)
    sdd = T.read_text(spath)
    fm = T.parse_front_matter(sdd)
    mode = args.diagram_mode or fm.get("diagram_mode") or "text"
    pkg = comp.replace("-", "")
    print(f"PHASE_D validation: {comp}  (scope: {args.scope}, baseline: {args.baseline}, diagram-mode: {mode}, root: {root})")

    mod_dir = Path(args.source).resolve() if args.source else root / "src" / comp
    kroot = mod_dir / "src" / "main" / "kotlin"
    pkg_root = kroot / "app" / "livedirector" / pkg
    new_level = R.warn if args.baseline else R.fail
    new_tag = "NEW (PHASE_D scope)" if args.baseline else "missing"

    units = T.parse_units(sdd)
    unit_by_id = {u["id"]: u for u in units}
    nonunits = T.parse_non_units(sdd)
    specs = T.parse_unit_specs(sdd)
    rows = T.parse_mapping(sdd)
    tree_text = ""
    s6 = T.section_slice(sdd, r"^# 6 ", None)
    tm = re.search(r"```text\s*\n(.*?)```", s6, re.DOTALL)
    if tm:
        tree_text = tm.group(1)
    tree_files = []
    stack = []
    for ln in tree_text.splitlines():
        m = re.search(r"([├└])── ([\w.\-/]+)", ln)
        if not m:
            continue
        depth = m.start(1) // 4
        name = m.group(2)
        stack = stack[:depth]
        if name.endswith("/") or "." not in name:
            stack.append(name.rstrip("/"))
        else:
            tree_files.append("/".join(stack) + "/" + name if stack else name)
    # tree_files relative to tree root (src/<module>/ ...): keep only the path under app/livedirector/<pkg>/
    tree_rel = []
    marker = f"app/livedirector/{pkg}/"
    for f in tree_files:
        f2 = f.replace("\\", "/")
        if marker in f2:
            tree_rel.append(f2.split(marker, 1)[1])
        elif f2.endswith("build.gradle.kts"):
            continue
    if not tree_rel:
        R.warn("could not derive the file list from the 6.1 tree - tree conformance limited to 6.2")
    map_files = {}
    for r in rows:
        map_files.setdefault(r["path"], []).append(r)
    expected = set(tree_rel) | set(map_files)
    scoped = (lambda p: p.startswith("domain/")) if args.scope == "domain" else (lambda p: True)

    if not kroot.exists():
        (R.warn if args.baseline else R.fail)(f"source root not found: {kroot}")
        sys.exit(R.finish("PHASE_D"))
    src_files = {}
    for p in kroot.rglob("*.kt"):
        rel = p.relative_to(pkg_root).as_posix() if pkg_root in p.parents else None
        src_files[p] = rel
    # files outside package root
    for p, rel in src_files.items():
        if rel is None:
            R.fail(f"{p.relative_to(mod_dir).as_posix()}: not under app/livedirector/{pkg}/ (package root of the module)")
    present = {rel for rel in src_files.values() if rel}

    # --- 6.1 / 6.2 conformance
    for e in sorted(expected):
        if scoped(e) and e not in present:
            new_level(f"{e}: listed in SDD 6.1/6.2 but {new_tag}")
    for rel in sorted(present):
        if scoped(rel) and expected and rel not in expected:
            R.fail(f"{rel}: file is not listed in SDD 6.1/6.2")

    all_names = set()
    mid_seen = {}
    n_files = n_funs = 0
    for p, rel in sorted(src_files.items(), key=lambda kv: str(kv[0])):
        if rel is None or not scoped(rel):
            continue
        orig = T.read_text(p)
        n_files += 1
        nocomment = blank(orig, keep_strings=True)
        nostr = blank(orig, keep_strings=False)
        lay = layer_of(rel)
        loc = rel
        # package
        pm = re.search(r"(?m)^package\s+([\w.]+)", nocomment)
        exp_pkg = ".".join(["app", "livedirector", pkg] + rel.split("/")[:-1])
        if not pm:
            R.fail(f"{loc}: no package declaration")
        elif pm.group(1) != exp_pkg:
            R.fail(f"{loc}: package `{pm.group(1)}` must be `{exp_pkg}` (KT-03)")
        # style
        if "\t" in nocomment:
            R.fail(f"{loc}: tab character (KT-01)")
        for i, ln in enumerate(orig.splitlines(), 1):
            if len(ln) > 120:
                R.warn(f"{loc}:{i}: line longer than 120 columns (KT-01)")
        for m in re.finditer(r"(?m)^\s*import\s+[\w.]+\.\*\s*$", nocomment):
            R.fail(f"{loc}:{line_of(nocomment, m.start())}: wildcard import (KT-02)")
        # hard rules on code without comments/strings
        for pat, msg in ((r"!!", "`!!` not allowed (KT-09)"), (r"\bGlobalScope\b", "GlobalScope not allowed (KT-19)"),
                         (r"\brunBlocking\b", "runBlocking not allowed in production code (KT-22)"),
                         (r"\bThread\.sleep\b", "Thread.sleep not allowed (KT-22)"),
                         (r"catch\s*\([^)]*\)\s*\{\s*\}", "empty catch block (KT-16)"),
                         (r"\bMediaRecorder\b", "MediaRecorder is forbidden: no audio storage (KT-41, BR-004)")):
            for m in re.finditer(pat, nostr):
                R.fail(f"{loc}:{line_of(nostr, m.start())}: {msg}")
        if "!!" in nostr:
            pass
        in_core = comp == "core"
        if lay not in ("di",) and not in_core:
            for m in re.finditer(r"\bDispatchers\.(IO|Default|Main|Unconfined)\b", nostr):
                R.fail(f"{loc}:{line_of(nostr, m.start())}: hard-coded Dispatchers.{m.group(1)} - inject a dispatcher (KT-20)")
        if not in_core:
            for m in re.finditer(r"\bandroid\.util\.Log\b|\bLog\.[divwe]\(|\bprintln\(|\bTimber\.", nostr):
                R.fail(f"{loc}:{line_of(nostr, m.start())}: direct logging - use AppLogger (KT-38)")
        for rx, what in SECRET_RES:
            for m in rx.finditer(nocomment):
                R.fail(f"{loc}:{line_of(nocomment, m.start())}: {what} (KT-40)")
        if re.search(r"\bAudioRecord\b", nostr) and re.search(r"\b(FileOutputStream|openFileOutput|RandomAccessFile|File\()", nostr):
            R.warn(f"{loc}: AudioRecord together with file output - confirm no audio is persisted (KT-41, BR-004)")
        if re.search(r"\"[^\"]*\.(wav|pcm|m4a|mp3|aac|ogg)\"", nocomment):
            R.warn(f"{loc}: audio file extension literal - confirm no audio persistence (KT-41)")
        if "lateinit" in nostr:
            R.warn(f"{loc}: lateinit (KT-12) - only for framework/DI assigned fields")
        cf, aw = len(re.findall(r"\bcallbackFlow\b", nostr)), len(re.findall(r"\bawaitClose\b", nostr))
        if cf > aw:
            R.fail(f"{loc}: callbackFlow without awaitClose (KT-25)")
        for m in re.finditer(r"catch\s*\(\s*\w+\s*:\s*(Exception|Throwable)\s*\)", nostr):
            if re.search(r"\bsuspend\b|\blaunch\b|\bFlow\b|\bawait\b", nostr) and "CancellationException" not in nostr:
                R.warn(f"{loc}:{line_of(nostr, m.start())}: catches {m.group(1)} in coroutine code without CancellationException rethrow (KT-17)")
        for m in re.finditer(r"(?:for|while)\s*\([^)]*\)\s*\{[^{}]*\b(?:logger|log|AppLogger)\w*\.[diwe]\(", nostr):
            R.warn(f"{loc}:{line_of(nostr, m.start())}: log inside a loop (KT-38)")
        if re.search(r"(?:logger|log)\w*\.[diwe]\([^)]*\$\{?(?:transcript|partialText|text|phrase)\b", nocomment):
            R.warn(f"{loc}: log message references user text (KT-39, BR-004)")
        # imports / layering
        for m in re.finditer(r"(?m)^import\s+([\w.]+)", nocomment):
            imp = m.group(1)
            ln = line_of(nocomment, m.start())
            if lay == "domain":
                if (imp.startswith("android.") or imp.startswith("androidx.")) and not imp.startswith("androidx.annotation."):
                    R.fail(f"{loc}:{ln}: domain imports Android framework `{imp}` (AR-01)")
                if re.search(r"\.(data|presentation|ui)\.", imp) and imp.startswith("app.livedirector."):
                    R.fail(f"{loc}:{ln}: domain imports an outer layer `{imp}` (AR-01)")
            if lay == "presentation" and re.search(r"^app\.livedirector\.\w+\.data\.", imp):
                R.fail(f"{loc}:{ln}: presentation imports data layer `{imp}` (AR-01)")
            if lay == "ui" and re.search(r"^app\.livedirector\.\w+\.(data|domain\.usecase|domain\.repository)\b", imp):
                R.fail(f"{loc}:{ln}: ui imports `{imp}` - ui may depend on presentation/core only (AR-05)")
            if lay == "data" and re.search(r"^app\.livedirector\.\w+\.(presentation|ui)\.", imp):
                R.fail(f"{loc}:{ln}: data imports an outer layer `{imp}` (AR-01)")
        # top-level KDoc (KT-43)
        for m in TYPE_RE.finditer(nocomment):
            mods = m.group(1) or ""
            if "private" in mods:
                continue
            name = m.group(3)
            doc = kdoc_before(orig, m.start())
            if not doc:
                R.fail(f"{loc}:{line_of(nocomment, m.start())}: top-level `{name}` has no KDoc (KT-43)")
        # functions
        funs = parse_functions(orig, nocomment)
        n_funs += len(funs)
        for f in funs:
            all_names.add(f["name"])
        all_names.update(re.findall(r"\b(?:class|object|interface)\s+(\w+)", nostr))
        if rel in map_files:
            rowsf = map_files[rel]
            unit_ids = {r["unit_id"] for r in rowsf}
            for uid in unit_ids:
                u = unit_by_id.get(uid)
                if not u:
                    continue
                cm = re.search(rf"\bclass\s+{re.escape(u['name'])}\b", nostr)
                if not cm:
                    R.fail(f"{loc}: class `{u['name']}` for {uid} not found")
                else:
                    d = kdoc_before(orig, nocomment.rfind("\n", 0, cm.start()) + 1)
                    if f"Unit ID: `{uid}`" not in d:
                        R.fail(f"{loc}: class `{u['name']}` KDoc lacks ``Unit ID: `{uid}` ``(KT-44)")
            for f in funs:
                mm = re.search(r"Method ID:\s*`([^`]+)`", f["doc"])
                if not mm:
                    R.fail(f"{loc}:{f['line']}: function `{f['name']}` has no `Method ID:` KDoc line - every function of a unit file "
                           f"(incl. private/local) must be in 6.2 (strict mapping)")
                    continue
                mid = mm.group(1)
                if mid in mid_seen:
                    R.fail(f"{loc}:{f['line']}: Method ID `{mid}` used by more than one function (also {mid_seen[mid]})")
                mid_seen[mid] = f"{loc}:{f['line']}"
                row = next((r for r in rowsf if r["method_id"] == mid), None)
                if not row:
                    R.fail(f"{loc}:{f['line']}: Method ID `{mid}` is not mapped to this file in 6.2")
                    continue
                if norm_sig(row["func"]) != norm_sig(f["header"]):
                    R.fail(f"{loc}:{f['line']}: signature differs from 6.2 for `{mid}`:\n    SDD : {row['func']}\n    code: {f['header']}")
            have = {re.search(r"Method ID:\s*`([^`]+)`", f["doc"]).group(1) for f in funs if re.search(r"Method ID:\s*`([^`]+)`", f["doc"])}
            for r in rowsf:
                if r["method_id"] not in have:
                    new_level(f"{loc}: Method ID `{r['method_id']}` ({r['func']}) {new_tag} in the file")
        else:
            for f in funs:
                mm = re.search(r"Method ID:\s*`([^`]+)`", f["doc"])
                if mm:
                    R.fail(f"{loc}:{f['line']}: Method ID `{mm.group(1)}` used in a file that is not in 6.2")
                    continue
                ok = ("override" in f["mods"] or any(a in f["ctx_annots"] + f["mods"] for a in NONUNIT_ANNOT) or not f["has_body"]
                      or (lay in ("ui", "presentation") and (re.match(r"on[A-Z]", f["name"]) or "private" in f["mods"]))
                      or (re.match(r"to[A-Z]", f["name"]) and (rel.endswith("Mapper.kt") or "/mapper/" in "/" + rel)))
                if not ok:
                    R.warn(f"{loc}:{f['line']}: function `{f['name']}` in a non-unit file has no Method ID and matches no non-unit exception "
                           f"(kotlin-coding-rules section I) - PHASE_CODE_REVIEW semantic trace")
    for u in units:
        if scoped("domain/usecase/") and not any(r["unit_id"] == u["id"] for r in rows):
            R.fail(f"{u['id']}: no row in 6.2")
    R.ok(f"{n_files} Kotlin file(s), {n_funs} function(s) scanned; {len(mid_seen)} Method ID(s) found in code")

    # --- T-SEQ cross-check (text mode)
    if mode == "text" and args.scope == "all":
        sec4 = T.section_slice(sdd, r"^# 4 ", r"^# 5 ")
        nu = {n["name"]: n["stereotype"].lower() for n in nonunits}
        exts = set()
        miss = set()
        for b in T.parse_tseq_blocks(sec4):
            for p_ in b["participants"]:
                if p_["ext"]:
                    exts.add(p_["name"])
            for row in b["rows"]:
                if row["kind"] in ("return", "self") or row["to"] in T.DASHES:
                    continue
                if row["to"] in nu and nu[row["to"]] in ("screen", "viewmodel", "repository", "datasource", "mapper"):
                    mname = T.message_method(row["msg"])
                    if mname and all_names and mname not in all_names:
                        miss.add((b["seq_id"], row["to"], mname))
        for seq, to, mname in sorted(miss):
            R.warn(f"T-SEQ {seq}: `{to}.{mname}` not found in source (NEW? not generated yet?)")

    # --- baseline comparison
    if args.compare_backup:
        bdir = Path(args.compare_backup).resolve()
        if not bdir.exists():
            R.warn(f"--compare-backup dir not found: {bdir}")
        else:
            for bp in bdir.rglob("*"):
                if bp.is_file():
                    relb = bp.relative_to(bdir).as_posix()
                    cur = (root / "src" / comp / relb)
                    if not cur.exists():
                        R.warn(f"baseline file deleted: {relb}")
                    elif cur.read_bytes() != bp.read_bytes():
                        R.warn(f"baseline file modified: {relb}")

    sys.exit(R.finish("PHASE_D"))


if __name__ == "__main__":
    main()
