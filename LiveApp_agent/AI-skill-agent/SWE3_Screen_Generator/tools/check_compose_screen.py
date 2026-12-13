#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_compose_screen.py — Kiểm tĩnh (heuristic, stdlib only) file Compose của LiveApp theo rules/01–11. Read-only, không mạng.

  py -I tools/check_compose_screen.py <file.kt|thư mục> [...] [--mode auto|live|prelive] [--strict] [--ignore C10,C13] [--json]

Mã luật (error làm exit code = 1; --strict: warn cũng tính):
  C01 màu thô (Color(...), Color.<Tên>, "#RRGGBB") ngoài theme/        C02 toán tử !!
  C03 Live: vùng chạm tương tác phải có kích thước tối thiểu >= 64dp    C04 chuỗi hiển thị literal (không qua stringResource)
  C05 *Screen.kt thiếu @Preview                                          C06 import tầng cấm (domain/data/Room/Retrofit/Supabase/Billing/ASR)
  C07 *Screen.kt không stateless (ViewModel/NavController)               C08 nhấp nháy > 3 Hz
  C09 API cấm trong Composable (Vibrator/AudioManager/Toast/GlobalScope/runBlocking/viewModelScope; Live: Snackbar/Dialog)
  C10 (warn) package sai / composable công khai thiếu `modifier`          C11 (warn) Icon/Image thiếu contentDescription
  C12 sp/FontFamily thô ngoài theme/                                      C13 (warn) *Screen.kt thiếu testTag
  C15 (warn) @Preview không bọc LdTheme
  Với --spec <spec.md> [--strings <strings.xml>] (đối chiếu Screen Spec ↔ code, review item R01/R05/R07/R11):
  C20 component của spec thiếu testTag("<ScreenID>_<name>") trong *Screen.kt (error) / testTag thừa không có trong spec (warn)
  C21 key Text của spec thiếu trong strings.xml hoặc không được R.string.<key> tham chiếu (error)
  C22 UiEvent/UiEffect của spec thiếu khai báo trong *UiState.kt; component có Event nhưng *Screen.kt không gọi `.<Event>` (error)
  C23 UI variant của spec thiếu @Preview tương ứng (tên hàm trong Preview matrix) (error)
Mode: auto = Live nếu package kết thúc .live/.rehearsal, đường dẫn chứa /live/ hoặc /rehearsal/, hoặc KDoc có `Mode: live`.
Giới hạn: phân tích bằng regex + bộ tách token Kotlin tối giản (bỏ comment/chuỗi); không thay thế detekt/ktlint/Android Lint.
"""
import argparse
import bisect
import io
import json
import os
import re
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass


# ───────────────────────── tách token ─────────────────────────
def lex(src):
    """→ (code, literals). `code` cùng độ dài src: comment + nội dung chuỗi/char bị thay bằng khoảng trắng (giữ \\n);
    biểu thức trong `${…}` được GIỮ như code. literals = [(pos, static_text)] (phần tĩnh, không gồm template)."""
    n, out, lits, i = len(src), list(src), [], 0

    def blank(a, b):
        for k in range(a, min(b, n)):
            if out[k] != "\n":
                out[k] = " "

    def skip_string(k):                      # k tại dấu " mở; trả về index sau dấu " đóng
        k += 1
        while k < n and src[k] != '"':
            k += 2 if src[k] == "\\" else 1
        return k + 1

    char_re = re.compile(r"'(?:\\u[0-9A-Fa-f]{4}|\\.|[^'\\\n])'")
    while i < n:
        if src.startswith("//", i):
            j = src.find("\n", i)
            j = n if j < 0 else j
            blank(i, j)
            i = j
        elif src.startswith("/*", i):
            depth, j = 1, i + 2
            while j < n and depth:
                if src.startswith("/*", j):
                    depth, j = depth + 1, j + 2
                elif src.startswith("*/", j):
                    depth, j = depth - 1, j + 2
                else:
                    j += 1
            blank(i, j)
            i = j
        elif src.startswith('"""', i):
            j = src.find('"""', i + 3)
            j = n if j < 0 else j + 3
            while j < n and src[j] == '"':
                j += 1
            lits.append((i, src[i + 3:j - 3]))
            blank(i, j)
            i = j
        elif src[i] == '"':
            j, static, seg = i + 1, [], i
            while j < n and src[j] != '"':
                c = src[j]
                if c == "\\":
                    static.append(src[j:j + 2])
                    blank(j, j + 2)
                    j += 2
                elif src.startswith("${", j):
                    depth, k = 1, j + 2
                    while k < n and depth:
                        if src[k] == "{":
                            depth += 1
                        elif src[k] == "}":
                            depth -= 1
                        elif src[k] == '"':
                            k = skip_string(k)
                            continue
                        k += 1
                    blank(j, j + 2)          # `${` và `}` thành khoảng trắng; biểu thức giữ nguyên
                    out[k - 1] = " "
                    j = k
                elif c == "$":
                    m = re.compile(r"\$[A-Za-z_]\w*").match(src, j)
                    if m:
                        blank(j, m.end())
                        j = m.end()
                    else:
                        static.append(c)
                        out[j] = " "
                        j += 1
                else:
                    static.append(c)
                    out[j] = " " if c != "\n" else "\n"
                    j += 1
            blank(seg, seg + 1)
            if j < n:
                blank(j, j + 1)
            lits.append((seg, "".join(static)))
            i = j + 1
        elif src[i] == "'":
            m = char_re.match(src, i)
            if m:
                blank(i, m.end())
                i = m.end()
            else:
                i += 1
        else:
            i += 1
    return "".join(out), lits


def match_close(code, i, open_c="(", close_c=")"):
    depth, n = 0, len(code)
    for j in range(i, n):
        if code[j] == open_c:
            depth += 1
        elif code[j] == close_c:
            depth -= 1
            if depth == 0:
                return j
    return -1


LAMBDA_MODS = {"graphicsLayer", "clickable", "combinedClickable", "drawBehind", "offset", "layout", "pointerInput",
               "semantics", "toggleable", "selectable", "drawWithContent", "onSizeChanged", "onGloballyPositioned",
               "absoluteOffset", "scale", "rotate"}


def chain_end(code, i):
    """i = sau `Modifier`/`modifier`/`itemModifier`; trả vị trí kết thúc chuỗi `.a(...).b { }` tiếp theo."""
    n, j = len(code), i
    seg = re.compile(r"\s*\.\s*([A-Za-z_]\w*)")
    while True:
        m = seg.match(code, j)
        if not m:
            return j
        k = m.end()
        if k < n and code[k] == "(":
            c = match_close(code, k)
            if c < 0:
                return k
            k = c + 1
        if m.group(1) in LAMBDA_MODS:
            mm = re.compile(r"\s*\{").match(code, k)
            if mm:
                c = match_close(code, mm.end() - 1, "{", "}")
                if c >= 0:
                    k = c + 1
        j = k


# ───────────────────────── kích thước vùng chạm ─────────────────────────
def dp_value(expr):
    expr = expr.strip()
    if re.search(r"\b(?:liveTouchMin|LiveTouchMin)\b", expr):
        return 64.0
    if re.search(r"\bpreLiveTouchMin\b", expr):
        return 48.0
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\.dp", expr)
    return float(m.group(1)) if m else None


def split_args(s):
    parts, depth, cur = [], 0, []
    for ch in s:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    if "".join(cur).strip():
        parts.append("".join(cur))
    return parts


def touch_sizes(text):
    """Trích (min_w, min_h) tối thiểu có thể xác định từ chuỗi modifier. Giá trị None = không xác định."""
    w = h = None
    bad = []

    def upd(kind, val):
        nonlocal w, h
        if val is None:
            return
        if kind in ("w", "wh"):
            w = max(w or 0, val)
        if kind in ("h", "wh"):
            h = max(h or 0, val)
        if val < 64:
            bad.append(val)

    for name, kind in (("sizeIn", None), ("defaultMinSize", None), ("requiredSizeIn", None)):
        for m in re.finditer(r"\b%s\s*\(" % name, text):
            c = match_close(text, m.end() - 1)
            for a in split_args(text[m.end():c]):
                mm = re.match(r"\s*(?:(minWidth|minHeight)\s*=\s*)?(.+)$", a, re.S)
                if mm and mm.group(1):
                    upd("w" if mm.group(1) == "minWidth" else "h", dp_value(mm.group(2)))
    for name, kind in (("heightIn", "h"), ("widthIn", "w")):
        for m in re.finditer(r"\b%s\s*\(" % name, text):
            c = match_close(text, m.end() - 1)
            for a in split_args(text[m.end():c]):
                mm = re.match(r"\s*(?:min\s*=\s*)?(.+)$", a, re.S)
                if mm and not re.match(r"\s*max\s*=", a):
                    upd(kind, dp_value(mm.group(1)))
                    break
    for name, kind in (("height", "h"), ("width", "w"), ("requiredHeight", "h"), ("requiredWidth", "w"), ("size", "wh"),
                       ("requiredSize", "wh")):
        for m in re.finditer(r"\.\s*%s\s*\(" % name, text):
            c = match_close(text, m.end() - 1)
            args = split_args(text[m.end():c])
            if name in ("size", "requiredSize") and len(args) == 2:
                upd("w", dp_value(args[0]))
                upd("h", dp_value(args[1]))
            elif args:
                upd(kind, dp_value(args[0]))
    return w, h, bad


INTERACTIVE_CALLS = ["Button", "OutlinedButton", "FilledTonalButton", "ElevatedButton", "TextButton", "IconButton",
                     "FilledIconButton", "FilledTonalIconButton", "OutlinedIconButton", "IconToggleButton", "Switch",
                     "Checkbox", "RadioButton", "FloatingActionButton", "ExtendedFloatingActionButton", "AssistChip",
                     "FilterChip", "SuggestionChip", "Slider"]
CLICK_MODS = ("clickable", "combinedClickable", "toggleable", "selectable")


# ───────────────────────── checker ─────────────────────────
class Checker:
    def __init__(self, path, mode, ignore):
        self.path, self.ignore = path, set(ignore)
        self.src = io.open(path, "r", encoding="utf-8").read()
        self.code, self.lits = lex(self.src)
        self.nl = [m.start() for m in re.finditer("\n", self.src)]
        self.findings = []
        norm = path.replace("\\", "/")
        base = os.path.basename(norm)
        self.is_theme = "/theme/" in norm or norm.startswith("theme/")
        self.is_screen = base.endswith("Screen.kt")
        self.is_route = base.endswith("Route.kt")
        pk = re.search(r"^\s*package\s+([\w.]+)", self.code, re.M)
        self.pkg = pk.group(1) if pk else ""
        if mode == "auto":
            live = bool(re.search(r"\.(live|rehearsal)$", self.pkg)) or "/live/" in norm or "/rehearsal/" in norm \
                or bool(re.search(r"Mode:\s*live\b", self.src))
            self.mode = "live" if live else "prelive"
        else:
            self.mode = mode

    def line(self, pos):
        return bisect.bisect_left(self.nl, pos) + 1

    def add(self, code, level, pos, msg):
        if code not in self.ignore:
            self.findings.append({"file": self.path, "line": self.line(pos), "code": code, "level": level, "msg": msg})

    def run(self):
        body = "\n".join(" " * len(l) if re.match(r"\s*(import|package)\b", l) else l for l in self.code.split("\n"))
        self.body = body
        self.c01_c12(body)
        self.c02(body)
        self.c03(body)
        self.c04(body)
        self.c05_c13(body)
        self.c06()
        self.c07(body)
        self.c08(body)
        self.c09(body)
        self.c10(body)
        self.c11(body)
        self.c15(body)
        return sorted(self.findings, key=lambda f: (f["line"], f["code"]))

    # --- C01 / C12 ---
    def c01_c12(self, body):
        if self.is_theme:
            return
        for m in re.finditer(r"\bColor\s*\(", body):
            self.add("C01", "error", m.start(), "màu thô `Color(…)` ngoài theme/ — dùng LdTheme.colors.<token>")
        for m in re.finditer(r"\bColor\.(?!Transparent\b|Unspecified\b)[A-Za-z]\w*", body):
            self.add("C01", "error", m.start(), f"màu thô `{m.group(0)}` — dùng LdTheme.colors.<token>")
        for pos, text in self.lits:
            if re.search(r"#[0-9A-Fa-f]{6,8}\b", text):
                self.add("C01", "error", pos, "chuỗi màu hex `#RRGGBB` — dùng LdTheme.colors.<token>")
        for m in re.finditer(r"(?<![\w.])\d+(?:\.\d+)?\.sp\b", body):
            self.add("C12", "error", m.start(), f"cỡ chữ thô `{m.group(0)}` ngoài theme/ — dùng LdTheme.typography.*")
        for m in re.finditer(r"\bFontFamily\b|\bfontFamily\s*=", body):
            self.add("C12", "error", m.start(), "FontFamily khai ngoài theme/ — chỉ Type.kt (Be Vietnam Pro)")

    # --- C02 ---
    def c02(self, body):
        for m in re.finditer(r"!!", body):
            self.add("C02", "error", m.start(), "toán tử `!!` bị cấm — dùng `?.`/`?:`/smart-cast/requireNotNull có lý do")

    # --- C03 ---
    def c03(self, body):
        if self.mode != "live":
            return

        def need(text, pos, what):
            w, h, bad = touch_sizes(text)
            fill = bool(re.search(r"fillMax(?:Size|Width)|\.weight\(|itemModifier", text))
            fillh = bool(re.search(r"fillMax(?:Size|Height)|\.weight\(|itemModifier", text))
            if bad:
                self.add("C03", "error", pos, f"{what}: kích thước {min(bad):g}dp < 64dp (Live)")
                return
            ok_w = (w or 0) >= 64
            ok_h = (h or 0) >= 64
            if ok_w and ok_h:
                return
            if (ok_h and fill and w is None) or (ok_w and fillh and h is None):
                return
            self.add("C03", "error", pos, f"{what}: thiếu kích thước tối thiểu ≥ 64dp (sizeIn/heightIn/defaultMinSize "
                                          "hoặc LdTheme.dimens.liveTouchMin)")

        for name in INTERACTIVE_CALLS:
            for m in re.finditer(r"(?<![\w.])%s\s*\(" % name, body):
                c = match_close(body, m.end() - 1)
                if c > 0:
                    need(body[m.end():c], m.start(), f"`{name}`")
        for m in re.finditer(r"\b(?:Modifier|modifier|itemModifier)\b", body):
            e = chain_end(body, m.end())
            chain = body[m.start():e]
            for cm in CLICK_MODS:
                if re.search(r"\.\s*%s\s*[({]" % cm, chain):
                    need(chain, m.start(), f"`.{cm}`")
                    break

    # --- C04 ---
    def c04(self, body):
        ctx = re.compile(r"(?:\b(?:text|contentDescription|placeholder|title|supportingText|hint|onClickLabel|"
                         r"stateDescription|message|headline)\s*=\s*|\b(?:Text|append|AnnotatedString)\s*\(\s*)$", re.S)
        skip = re.compile(r"\b(?:testTag|tag|key|label|name|contentType|route|device|backgroundColor|group)\s*[(=]\s*$", re.S)
        for pos, text in self.lits:
            if not re.search(r"[^\W\d_]", text):
                continue
            tail = body[max(0, pos - 160):pos]
            if skip.search(tail):
                continue
            hit = bool(ctx.search(tail))
            if not hit:  # literal nằm trong đối số của Text(...)
                for m in re.finditer(r"(?<![\w.])Text\s*\(", body):
                    c = match_close(body, m.end() - 1)
                    if m.end() <= pos < c:
                        hit = True
                        break
            if hit:
                self.add("C04", "error", pos, f'chuỗi hiển thị literal "{text[:30]}" — dùng stringResource(R.string.<key>)')

    # --- C05 / C13 ---
    def c05_c13(self, body):
        if not self.is_screen:
            return
        if not re.search(r"@\w*Preview\w*", body):
            self.add("C05", "error", 0, "thiếu @Preview (mỗi UI variant ≥ 1 preview — rules/07)")
        if "testTag(" not in body:
            self.add("C13", "warn", 0, "thiếu Modifier.testTag(\"<ScreenID>_<name>\") (rules/00 §3)")

    # --- C06 ---
    def c06(self):
        bad_first = r"(?:domain|data|asr|matcher|dictstore|dict_store|sync|billing|liveengine|live_engine)"
        pats = [r"^app\.livedirector\.%s\b" % bad_first, r"^app\.livedirector\.\w+\.(?:domain|data)\b",
                r"^androidx\.room\b", r"^retrofit2\b", r"^okhttp3\b", r"^io\.github\.jan\.supabase\b", r"^io\.ktor\b",
                r"^com\.android\.billingclient\b", r"^com\.google\.android\.play\b", r"^android\.speech\b",
                r"^android\.media\.(?:AudioRecord|MediaRecorder)\b"]
        for m in re.finditer(r"^\s*import\s+([\w.]+)", self.code, re.M):
            if any(re.search(p, m.group(1)) for p in pats):
                self.add("C06", "error", m.start(), f"import tầng cấm `{m.group(1)}` — Composable chỉ nhận UiState/UiEvent")

    # --- C07 ---
    def c07(self, body):
        if not self.is_screen:
            return
        for m in re.finditer(r"\b(?:hiltViewModel|viewModel|rememberNavController|NavController|NavHostController)\b|"
                             r"\b\w+ViewModel\b", body):
            self.add("C07", "error", m.start(), f"`{m.group(0)}` trong *Screen.kt — Screen phải stateless (Route giữ ViewModel/NavController)")

    # --- C08 ---
    def c08(self, body):
        for m in re.finditer(r"(?i)\b(?:blink|flash)\w*hz\w*\s*(?::\s*\w+\s*)?=\s*(\d+(?:\.\d+)?)f?", body):
            if float(m.group(1)) > 3:
                self.add("C08", "error", m.start(), f"tốc độ nhấp nháy {m.group(1)} Hz > 3 Hz (NFR-A11Y-001)")
        for m in re.finditer(r"\bhz\s*=\s*(\d+(?:\.\d+)?)f?", body):
            if float(m.group(1)) > 3:
                self.add("C08", "error", m.start(), f"hz = {m.group(1)} > 3 (NFR-A11Y-001)")
        for m in re.finditer(r"\binfiniteRepeatable\s*(?:<[^>(]*>)?\s*\(", body):
            c = match_close(body, m.end() - 1)
            args = body[m.end():c]
            d = re.search(r"durationMillis\s*=\s*(\d+)\b", args) or re.search(r"\btween\s*\(\s*(\d+)\b", args)
            if not d:
                continue
            ms = int(d.group(1))
            cycle = ms * 2 if "RepeatMode.Reverse" in args else ms
            hz = 1000.0 / max(cycle, 1)
            if hz > 3.0001:
                self.add("C08", "error", m.start(), f"infiniteRepeatable chu kỳ {cycle} ms = {hz:.1f} Hz > 3 Hz "
                                                    "(Reverse: durationMillis >= 167; Restart: >= 334)")

    # --- C09 ---
    def c09(self, body):
        always = [(r"\bGlobalScope\b", "GlobalScope"), (r"\brunBlocking\b", "runBlocking"),
                  (r"Thread\s*\.\s*sleep", "Thread.sleep")]
        ui_only = [(r"\bVibrator(?:Manager)?\b", "Vibrator"), (r"\bAudioManager\b", "AudioManager"),
                   (r"\bMediaPlayer\b", "MediaPlayer"), (r"\bToast\b", "Toast")]
        for pat, name in always:
            for m in re.finditer(pat, body):
                self.add("C09", "error", m.start(), f"`{name}` bị cấm trong lớp UI")
        if not self.is_route:
            for pat, name in ui_only:
                for m in re.finditer(pat, body):
                    self.add("C09", "error", m.start(), f"`{name}` trong Composable — phát qua UiEffect, Route/service thực hiện (rules/06)")
        if self.is_screen or self.is_route:
            for m in re.finditer(r"\bviewModelScope\b", body):
                self.add("C09", "error", m.start(), "`viewModelScope` chỉ dùng trong ViewModel")
        if self.mode == "live":
            for m in re.finditer(r"\bSnackbar(?:Host)?\b|\bAlertDialog\s*\(|(?<![\w.])Dialog\s*\(|\bModalBottomSheet\b", body):
                self.add("C09", "error", m.start(), f"`{m.group(0).strip('( ')}` không dùng trong Live (rules/03 §6)")

    # --- C10 ---
    def c10(self, body):
        if self.pkg and not self.pkg.startswith("app.livedirector.ui"):
            self.add("C10", "warn", 0, f"package `{self.pkg}` nên bắt đầu bằng app.livedirector.ui.")
        if self.is_theme:
            return
        for m in re.finditer(r"@Composable\s+(?:(private|internal|public)\s+)?fun\s+([A-Z]\w*)\s*\(", body):
            if m.group(1) in ("private", "internal"):
                continue
            if "@Preview" in body[max(0, m.start() - 300):m.start()] or m.group(2).endswith("Route"):
                continue
            c = match_close(body, m.end() - 1)
            if c > 0 and not re.search(r"\bmodifier\s*:\s*Modifier", body[m.end():c]):
                self.add("C10", "warn", m.start(), f"composable công khai `{m.group(2)}` thiếu tham số `modifier: Modifier = Modifier`")

    # --- C11 ---
    def c11(self, body):
        for name in ("Icon", "Image"):
            for m in re.finditer(r"(?<![\w.])%s\s*\(" % name, body):
                c = match_close(body, m.end() - 1)
                if c > 0 and "contentDescription" not in body[m.end():c]:
                    self.add("C11", "warn", m.start(), f"`{name}` thiếu tham số contentDescription (dùng null nếu trang trí)")

    # --- C15 ---
    def c15(self, body):
        for m in re.finditer(r"@Preview\b", body):
            f = re.compile(r"fun\s+(\w+)\s*\(").search(body, m.end())
            if not f:
                continue
            pc = match_close(body, f.end() - 1)
            b = body.find("{", pc)
            if pc < 0 or b < 0:
                continue
            e = match_close(body, b, "{", "}")
            if "LdTheme" not in body[b:e]:
                self.add("C15", "warn", m.start(), f"@Preview `{f.group(1)}` không bọc LdTheme")


def spec_conformance(spec_path, files, strings_xml):
    """C20–C23: đối chiếu Screen Spec ↔ code. files = các file .kt đã quét."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import screen_spec as ss
    spec = ss.load_spec(spec_path)
    out = []
    sid = spec.meta.get("Screen ID", "")
    screen = [f for f in files if f.endswith("Screen.kt")]
    state = [f for f in files if f.endswith("UiState.kt")]
    scr_src = "\n".join(io.open(f, encoding="utf-8").read() for f in screen)
    scr_code = "\n".join(lex(io.open(f, encoding="utf-8").read())[0] for f in screen)
    st_code = "\n".join(lex(io.open(f, encoding="utf-8").read())[0] for f in state)

    def add(code, level, msg):
        out.append({"file": spec_path, "line": 0, "code": code, "level": level, "msg": msg})

    if not screen:
        add("C20", "error", "không có *Screen.kt trong các đường dẫn đã quét")
        return out
    tags = set(re.findall(r'testTag\(\s*"(%s_\w+)"' % re.escape(sid), scr_src))
    names = {f"{sid}_{c['name']}" for c in spec.components}
    for c in spec.components:
        if f"{sid}_{c['name']}" not in tags:
            add("C20", "error", f"component {c['id']} {c['name']} thiếu testTag(\"{sid}_{c['name']}\") trong code")
    for t in sorted(tags - names):
        add("C20", "warn", f"testTag \"{t}\" không có trong Component table của spec")
    keys = {c["text"] for c in spec.components if c["text"]}
    have = set()
    if strings_xml and os.path.exists(strings_xml):
        have = set(re.findall(r'<string\s+name="([^"]+)"', io.open(strings_xml, encoding="utf-8").read()))
    for k in sorted(keys):
        if strings_xml and k not in have:
            add("C21", "error", f"key `{k}` của spec thiếu trong {strings_xml}")
        if f"R.string.{k}" not in scr_code:
            add("C21", "error", f"key `{k}` không được tham chiếu bằng R.string.{k} trong *Screen.kt")
    if state:
        for r in spec.uievents:
            if not re.search(r"\b(?:object|class)\s+%s\b" % re.escape(r["Event"]), st_code):
                add("C22", "error", f"UiEvent `{r['Event']}` thiếu khai báo trong *UiState.kt")
        for r in spec.uieffects:
            if not re.search(r"\b(?:object|class)\s+%s\b" % re.escape(r["Effect"]), st_code):
                add("C22", "error", f"UiEffect `{r['Effect']}` thiếu khai báo trong *UiState.kt")
    for c in spec.components:
        for ev in [e.strip() for e in c["event"].split("¦") if e.strip()]:
            en = ss.event_name(ev)
            if en and not re.search(r"\.%s\b" % re.escape(en), scr_code):
                add("C22", "error", f"component {c['id']} phát `{en}` nhưng *Screen.kt không gọi .{en}")
    for r in spec.rows("preview"):
        if not re.search(r"\bfun\s+%s\s*\(" % re.escape(r["Preview"]), scr_code):
            add("C23", "error", f"Preview `{r['Preview']}` (variant {r['Variant']}) thiếu trong *Screen.kt")
    return out


def collect(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d not in ("build", ".git", ".gradle", "node_modules")]
                out += [os.path.join(root, f) for f in sorted(files) if f.endswith(".kt")]
        elif p.endswith(".kt"):
            out.append(p)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--mode", choices=["auto", "live", "prelive"], default="auto")
    ap.add_argument("--live", action="store_true", help="viết tắt của --mode live")
    ap.add_argument("--strict", action="store_true", help="warn cũng làm exit code ≠ 0")
    ap.add_argument("--ignore", default="", help="danh sách mã bỏ qua, vd C10,C13")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--spec", help="Screen Spec .md để đối chiếu spec ↔ code (C20–C23)")
    ap.add_argument("--strings", help="strings.xml để đối chiếu key (C21)")
    a = ap.parse_args(argv)
    mode = "live" if a.live else a.mode
    files = collect(a.paths)
    if not files:
        print("không tìm thấy file .kt")
        return 2
    allf = []
    for f in files:
        ck = Checker(f, mode, [x.strip() for x in a.ignore.split(",") if x.strip()])
        res = ck.run()
        allf += res
        if not a.json:
            for r in res:
                print(f"{r['file']}:{r['line']}: [{r['code']}] {r['level']}: {r['msg']}")
            print(f"== {f} (mode={ck.mode}): " + (f"{sum(1 for r in res if r['level']=='error')} error, "
                                                   f"{sum(1 for r in res if r['level']=='warn')} warn" if res else "PASS"))
    if a.spec:
        extra = [r for r in spec_conformance(a.spec, files, a.strings) if r["code"] not in
                 [x.strip() for x in a.ignore.split(",")]]
        allf += extra
        if not a.json:
            for r in extra:
                print(f"{os.path.basename(r['file'])}: [{r['code']}] {r['level']}: {r['msg']}")
            print(f"== spec conformance ({os.path.basename(a.spec)}): "
                  + (f"{sum(1 for r in extra if r['level']=='error')} error, {sum(1 for r in extra if r['level']=='warn')} warn" if extra else "PASS"))
    errs = sum(1 for r in allf if r["level"] == "error")
    warns = len(allf) - errs
    if a.json:
        print(json.dumps(allf, ensure_ascii=False, indent=2))
    else:
        print(f"check_compose_screen: {len(files)} file, {errs} error, {warns} warn -> {'FAIL' if errs or (a.strict and warns) else 'PASS'}")
    return 1 if errs or (a.strict and warns) else 0


if __name__ == "__main__":
    sys.exit(main())
