"""Lightweight Kotlin source scanner (stdlib only) - no compiler, no PSI.

Good enough for what SWE.4 needs: a class inventory, per-method text for fingerprinting, a
same-class call graph, signatures and decision-point counts.  It is a heuristic: it works on
declaration starts at a given brace depth (comments removed, string literals neutralised), which
is robust for normally formatted code (ktlint style) and NOT a full parser.

Model
  parse_kotlin(text) -> KFile
    .package, .imports, .classes : [KClass]
  KClass : name, kind (class|object|interface|enum|data|sealed|annotation|file), visibility,
           line, header, ctor_texts, methods {name: [KMethod]}, rest_texts, nested [(name, kind)]
           Nested classes / companion objects are FLATTENED into their top-level class
           (conservative for fingerprinting).  Top-level functions of a file live in the pseudo
           class "<FileStem>Kt" (the JVM facade name Kover reports).
  KMethod: name, line, signature, visibility, is_suspend, is_abstract, text, decisions, throws
"""
import hashlib
import re

CLASS_KW = ("class", "interface", "object")
MODS = (r"(?:public|private|protected|internal|open|abstract|final|sealed|data|enum|annotation|inner|"
        r"value|inline|override|suspend|operator|infix|tailrec|const|lateinit|external|expect|actual|"
        r"companion|vararg|noinline|crossinline|reified|fun(?=\s+interface))")
DECL_RE = re.compile(r"^\s*(?:@[\w.:]+(?:\([^)]*\))?\s+)*(?P<mods>(?:%s\s+)*)"
                     r"(?P<kw>class|interface|object|fun|val|var|constructor|init|typealias)\b(?P<rest>.*)$" % MODS)
ANNOT_ONLY_RE = re.compile(r"^\s*(?:@[\w.:]+(?:\([^)]*\))?\s*)+$")
PREAMBLE_RE = re.compile(r"^\s*(?:package\s|import\s|@file:)")


def short_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def norm(text):
    return re.sub(r"\s+", " ", text).strip()


# ---------------------------------------------------------------------------- stripping

def _scan_string(src, i):
    """src[i] == '"' (single-line string, may hold ${...} templates). Returns the end index."""
    n, j = len(src), i + 1
    while j < n:
        ch = src[j]
        if ch == "\\":
            j += 2
        elif ch == '"':
            return j + 1
        elif ch == "\n":
            return j
        elif ch == "$" and j + 1 < n and src[j + 1] == "{":
            depth, j = 1, j + 2
            while j < n and depth:
                if src[j] == '"':
                    j = _scan_string(src, j)
                elif src[j] == "{":
                    depth, j = depth + 1, j + 1
                elif src[j] == "}":
                    depth, j = depth - 1, j + 1
                else:
                    j += 1
        else:
            j += 1
    return n


def strip_kotlin(src):
    """Remove comments (nested block comments included); replace every string / char literal by
    its hash ("<hash>") so structure scanning cannot be fooled by braces inside strings while a
    changed literal still changes the fingerprint.  Newlines are preserved (line numbers stay)."""
    out, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if src.startswith("//", i):
            j = src.find("\n", i)
            i = n if j < 0 else j
        elif src.startswith("/*", i):
            depth, j = 1, i + 2
            while j < n and depth:
                if src.startswith("/*", j):
                    depth, j = depth + 1, j + 2
                elif src.startswith("*/", j):
                    depth, j = depth - 1, j + 2
                else:
                    j += 1
            out.append(" " + "\n" * src[i:j].count("\n"))
            i = j
        elif src.startswith('"""', i):
            j = src.find('"""', i + 3)
            if j < 0:
                j = n
            else:
                j += 3
                while j < n and src[j] == '"':
                    j += 1
            lit = src[i:j]
            out.append('"%s"%s' % (short_hash(lit), "\n" * lit.count("\n")))
            i = j
        elif c == '"':
            j = _scan_string(src, i)
            out.append('"%s"' % short_hash(src[i:j]))
            i = j
        elif c == "'":
            j = i + 1
            while j < n and src[j] != "'" and src[j] != "\n":
                j += 2 if src[j] == "\\" else 1
            out.append("'%s'" % short_hash(src[i:j + 1]))
            i = j + 1
        else:
            out.append(c)
            i += 1
    return "".join(out)


# ---------------------------------------------------------------------------- model

class KMethod:
    def __init__(self, **kw):
        self.__dict__.update(kw)


class KClass:
    def __init__(self, name, kind, visibility, line, header):
        self.name, self.kind, self.visibility, self.line, self.header = name, kind, visibility, line, header
        self.ctor_texts, self.rest_texts, self.nested = [], [], []
        self.methods = {}


class KFile:
    def __init__(self):
        self.package, self.imports, self.classes, self.path = "", [], [], ""
        self.needs_android = False
        self.uses_compose = False


# ---------------------------------------------------------------------------- helpers

def _balanced(text, open_ch, close_ch, start):
    """Index of the char closing text[start] (== open_ch), or -1."""
    depth = 0
    for k in range(start, len(text)):
        if text[k] == open_ch:
            depth += 1
        elif text[k] == close_ch:
            depth -= 1
            if depth == 0:
                return k
    return -1


def _drop_generics(s):
    """Remove balanced <...> groups (type parameters / arguments) from a string."""
    out, depth = [], 0
    for ch in s:
        if ch == "<":
            depth += 1
        elif ch == ">" and depth:
            depth -= 1
        elif not depth:
            out.append(ch)
    return "".join(out)


def _header_end(text):
    """Index where the declaration header ends: first '{' at paren/bracket depth 0, or a lone '='
    (expression body) at depth 0; len(text) when neither exists (abstract / property)."""
    depth = 0
    for k, ch in enumerate(text):
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        elif depth == 0:
            if ch == "{":
                return k
            if (ch == "=" and text[k - 1:k] not in ("=", "!", "<", ">")
                    and text[k + 1:k + 2] not in ("=", ">")):
                return k
    return len(text)


def _decl_name(kw, rest):
    if kw in ("init", "constructor"):
        return "<init>"
    rest = _drop_generics(rest)
    if kw == "fun":
        head = rest.split("(", 1)[0]
    else:
        head = re.split(r"[:=({]", rest, maxsplit=1)[0]
    head = head.strip()
    token = re.split(r"[.\s]+(?![^`]*`)", head)[-1] if head else ""
    token = token.strip("`")
    return token or "<anonymous>"


def _visibility(mods):
    for v in ("private", "protected", "internal"):
        if re.search(r"\b%s\b" % v, mods):
            return v
    return "public"


def _count(pattern, text):
    return len(re.findall(pattern, text))


DECISION_RE = r"\bif\b|\bwhen\b|\bcatch\b|\bfor\b|\bwhile\b|&&|\|\||\?:"
THROW_RE = r"\bthrow\b|\brequire(?:NotNull)?\s*\(|\bcheck(?:NotNull)?\s*\(|\berror\s*\("


# ---------------------------------------------------------------------------- parsing

def _depths(lines):
    depth, d = [], 0
    for ln in lines:
        depth.append(d)
        for ch in ln:
            if ch in "{([":
                d += 1
            elif ch in "})]":
                d -= 1
    return depth


def _members(lines, depth, lo, hi, d):
    """Member starts of lines[lo:hi] at brace depth d -> (preamble_lines, [(start, end, match)])."""
    starts, pending = [], None
    for k in range(lo, hi):
        if depth[k] != d:
            continue
        ln = lines[k]
        if not ln.strip():
            continue
        if PREAMBLE_RE.match(ln):
            pending = None
            continue
        if ANNOT_ONLY_RE.match(ln):
            pending = k if pending is None else pending
            continue
        m = DECL_RE.match(ln)
        if m and not (m.group("kw") == "init" and not re.match(r"^\s*init\s*\{", ln)):
            starts.append((pending if pending is not None else k, m))
            pending = None
        else:
            pending = None
    out = []
    for idx, (s, m) in enumerate(starts):
        e = starts[idx + 1][0] if idx + 1 < len(starts) else hi
        while e - 1 > s and not lines[e - 1].strip():      # trailing blank lines are not part of the member
            e -= 1
        out.append((s, e, m))
    return out


def _method(kw, mods, rest, text, start_line, in_interface):
    he = _header_end(text)
    signature = norm(text[:he])
    has_body = he < len(text)
    name = _decl_name(kw, rest)
    return KMethod(name=name, line=start_line + 1, signature=signature, visibility=_visibility(mods),
                   is_suspend=bool(re.search(r"\bsuspend\b", mods)),
                   is_abstract=(not has_body) and (in_interface or "abstract" in mods),
                   text=norm(text), decisions=_count(DECISION_RE, text), throws=_count(THROW_RE, text),
                   is_ctor=(kw in ("init", "constructor")))


def _fill_class(kc, lines, depth, start, end, m):
    """Fill kc from the class member lines[start:end] (m = its DECL_RE match)."""
    text = "\n".join(lines[start:end])
    he = _header_end(text)
    # primary constructor: first '(' of the header after the class name (before any ':' / '{')
    header = text[:he]
    mname = re.search(r"\b(?:class|interface|object)\s+(%s)" % r"[\w`]+", header)
    ctor = ""
    if mname and m.group("kw") == "class":
        after = header[mname.end():]
        after_ng = after.lstrip()
        if after_ng.startswith("<"):
            g = _balanced(after_ng, "<", ">", 0)
            after_ng = after_ng[g + 1:].lstrip() if g >= 0 else after_ng
        k = after_ng.find("(")
        if after_ng.startswith("(") or (after_ng.startswith("constructor") and k >= 0):
            close = _balanced(after_ng, "(", ")", k)
            if close > 0:
                ctor = after_ng[k:close + 1]
                header = header.replace(ctor, "", 1)
    if ctor:
        kc.ctor_texts.append(norm(ctor))
    kc.rest_texts.append(norm(header))
    if he >= len(text):                       # no body
        return
    # body = lines after the line holding the opening brace, up to the closing brace line
    open_idx = text[:he].count("\n")
    body_lo = start + open_idx + 1
    body_hi = end - 1 if lines[end - 1].strip().startswith("}") else end
    if text[he:].count("\n") == 0:            # single-line body: everything is the "rest"
        kc.rest_texts.append(norm(text[he:]))
        return
    body_d = depth[start] + 1
    for s, e, bm in _members(lines, depth, body_lo, body_hi, body_d):
        kw, mods, rest = bm.group("kw"), bm.group("mods"), bm.group("rest")
        mtext = "\n".join(lines[s:e])
        if kw in CLASS_KW:
            nk = _class_kind(kw, mods)
            nname = _decl_name(kw, rest) if not (kw == "object" and "companion" in mods and
                                                  not re.match(r"\s*[\w`]", rest)) else "Companion"
            kc.nested.append((nname, "companion" if "companion" in mods else nk))
            _fill_class(kc, lines, depth, s, e, bm)
        elif kw in ("fun", "constructor", "init"):
            meth = _method(kw, mods, rest, mtext, s, kc.kind == "interface")
            if meth.is_ctor:
                kc.ctor_texts.append(meth.text)
            else:
                kc.methods.setdefault(meth.name, []).append(meth)
        else:                                  # val / var / typealias
            kc.rest_texts.append(norm(mtext))
    # lines of the body before the first member (enum entries, ...) belong to the rest
    first = min([s for s, _, _ in _members(lines, depth, body_lo, body_hi, body_d)] or [body_hi])
    pre = "\n".join(lines[body_lo:first]).strip()
    if pre:
        kc.rest_texts.append(norm(pre))


def _class_kind(kw, mods):
    if kw == "interface":
        return "interface"
    if kw == "object":
        return "object"
    for k in ("enum", "annotation", "sealed", "data"):
        if re.search(r"\b%s\b" % k, mods):
            return k
    return "class"


def parse_kotlin(text, path=""):
    from pathlib import PurePath
    stripped = strip_kotlin(text)
    lines = stripped.split("\n")
    depth = _depths(lines)
    kf = KFile()
    kf.path = str(path)
    for ln in lines:
        m = re.match(r"^\s*package\s+([\w.]+)", ln)
        if m:
            kf.package = m.group(1)
        m = re.match(r"^\s*import\s+([\w.*]+)", ln)
        if m:
            kf.imports.append(m.group(1))
    kf.needs_android = any(i.startswith("android.") or (i.startswith("androidx.") and
                                                         not i.startswith("androidx.annotation"))
                           for i in kf.imports)
    kf.uses_compose = any(i.startswith("androidx.compose") for i in kf.imports)
    stem = PurePath(str(path)).stem if path else "File"
    facade = KClass(stem + "Kt", "file", "public", 1, "")
    for s, e, m in _members(lines, depth, 0, len(lines), 0):
        kw, mods, rest = m.group("kw"), m.group("mods"), m.group("rest")
        if kw in CLASS_KW:
            name = _decl_name(kw, rest)
            kc = KClass(name, _class_kind(kw, mods), _visibility(mods), s + 1, "")
            _fill_class(kc, lines, depth, s, e, m)
            kc.header = kc.rest_texts[0] if kc.rest_texts else ""
            kf.classes.append(kc)
        elif kw == "fun":
            meth = _method(kw, mods, rest, "\n".join(lines[s:e]), s, False)
            facade.methods.setdefault(meth.name, []).append(meth)
        elif kw in ("val", "var", "typealias"):
            facade.rest_texts.append(norm("\n".join(lines[s:e])))
    if facade.methods or facade.rest_texts:
        kf.classes.append(facade)
    return kf


def call_graph(kc):
    """Same-class call graph: method name -> sorted names of OTHER methods of the class that its
    bodies invoke (unqualified, this.m(...), or a ::m reference); calls on other objects are not
    followed (conservative-enough for propagation of a changed private helper)."""
    graph = {}
    for name, bodies in kc.methods.items():
        body = " ".join(b.text[b.text.find("{"):] if "{" in b.text else b.text for b in bodies)
        callees = sorted(
            other for other in kc.methods
            if other != name and re.search(
                r"(?:(?<![\w$.])|\bthis\.)%s\s*\(|::%s\b" % (re.escape(other), re.escape(other)), body))
        if callees:
            graph[name] = callees
    return graph
