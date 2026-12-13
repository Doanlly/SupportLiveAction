#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
screen_spec.py — Parse + lint một Screen Spec LiveApp (Markdown thuần, định dạng: rules/00_pipeline_and_spec_format.md §4).

Dùng làm thư viện (gen_layout.py import `load_spec`) hoặc CLI. Chỉ dùng thư viện chuẩn (stdlib), không mạng.

  py -I tools/screen_spec.py --lint docs/SWE.3/ui/LD_SWE3_UI_S10_LiveMode.md [--qa docs/SWE.3/ui/QA/LD_SWE3_UI_S10_QA.md]
  py -I tools/screen_spec.py --json <spec.md>        # in cấu trúc đã parse (gỡ lỗi)

Mã lỗi lint (error làm exit code = 1; warn không):
  S01 thiếu mục/bảng hoặc header sai      S02 Metadata sai        S03 Component: ID/Parent/Kind/Name
  S04 Text key ↔ Strings                  S05 Event ↔ UiEvent     S06 Binds/Visible (`!!`, field lạ)
  S07 vùng chạm (Live ≥ 64dp)             S08 T-FLOW              S09 diagram/ảnh trong spec (cấm)
  S10 UI variants ↔ Preview matrix        S11 Style/Color/Size    S12 Traceability  S13 QA Log  S14 UiState
"""
import argparse
import io
import json
import os
import re
import sys

# ép UTF-8 cho console Windows
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

SCREEN_IDS = {f"S{n:02d}" for n in range(1, 15)}
KINDS = ["Box", "Row", "Column", "AdaptiveRow", "AdaptiveBar", "Text", "Button", "IconButton", "Icon", "Banner",
         "BlinkBorder", "Divider", "Spacer", "Switch", "Checkbox", "TextField", "ProgressBar", "LazyColumn", "Custom"]
INTERACTIVE = {"Button", "IconButton", "Switch", "Checkbox"}
STYLES = {"title", "body", "label", "button", "banner", "caption", "clock", "teleprompter"}
COLORS = {"background", "onBackground", "accent", "onAccent", "danger", "onDanger", "info", "onInfo", "readLine",
          "severity1"}
SIZE_FLAGS = {"fill", "fillW", "fillH"}
SIZE_KV = {"weight", "min", "minH", "minW", "h", "w", "pad", "bar", "border", "hz"}

HEADERS = {
    "meta": ["Key", "Value"],
    "trace": ["Source ID", "Requirement", "Covered by"],
    "components": ["ID", "Parent", "Kind", "Name", "Text", "Binds", "Event", "Visible", "Style", "Color", "Size", "Note"],
    "uistate": ["Field", "Type", "Default", "Source", "Note"],
    "uievent": ["Event", "Payload", "Emitted by", "Handled by", "Note"],
    "uieffect": ["Effect", "Payload", "Produced when", "UI reaction", "Note"],
    "variants": ["Variant", "Condition", "Visible components", "Note"],
    "flow": ["#", "From Screen", "Trigger", "Guard", "To Screen", "Note"],
    "strings": ["Key", "vi", "Note"],
    "preview": ["Preview", "Variant", "Fixture", "Device/Orientation"],
    "models": ["Model", "Fields", "Note"],
}
REQUIRED = ["meta", "components", "uistate", "uievent", "variants", "flow", "strings", "preview"]
META_KEYS = ["Screen ID", "Name", "Feature", "Composable", "Mode", "Orientation", "Status", "Source"]


def _empty(v):
    return "" if v.strip() in ("-", "—", "–", "") else v.strip()


def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells = re.split(r"(?<!\\)\|", s)
    return [c.replace("\\|", "|").strip() for c in cells]


def classify(heading):
    h = heading.lower()
    for key, kw in (("uistate", "uistate"), ("uievent", "uievent"), ("uieffect", "uieffect"), ("variants", "variant"),
                    ("flow", "t-flow"), ("strings", "string"), ("preview", "preview"), ("components", "component"),
                    ("trace", "traceab"), ("meta", "metadata"), ("models", "model")):
        if kw in h:
            return key
    return None


class Spec:
    def __init__(self, path, text):
        self.path, self.text = path, text
        self.tables = {}      # key -> (header_cells, [dict rows], start_line)
        self.problems = []    # (code, level, msg)
        self._parse()

    def add(self, code, level, msg):
        self.problems.append((code, level, msg))

    def _parse(self):
        lines = self.text.splitlines()
        heading, i = "", 0
        while i < len(lines):
            ln = lines[i]
            if re.match(r"^#{2,4}\s+", ln):
                heading = re.sub(r"^#{2,4}\s+", "", ln).strip()
            if ln.lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:\-|]+\|?\s*$", lines[i + 1]) \
                    and "-" in lines[i + 1]:
                header = [re.sub(r"\s*\([^)]*\)\s*$", "", h) for h in split_row(ln)]   # bỏ chú thích "(…)" cuối tên cột
                rows, j = [], i + 2
                while j < len(lines) and lines[j].lstrip().startswith("|"):
                    rows.append((j + 1, split_row(lines[j])))
                    j += 1
                key = classify(heading)
                if key and key not in self.tables and [h.strip() for h in header] == HEADERS[key]:
                    recs = []
                    for lineno, cells in rows:
                        cells = (cells + [""] * len(header))[:len(header)]
                        rec = {header[k]: cells[k] for k in range(len(header))}
                        rec["_line"] = lineno
                        recs.append(rec)
                    self.tables[key] = (header, recs, i + 1)
                elif key and key not in self.tables:
                    self.add("S01", "error", f"bảng '{heading}' (dòng {i+1}) sai header: {header} — cần {HEADERS[key]}")
                i = j
                continue
            i += 1

    def rows(self, key):
        return self.tables.get(key, (None, [], 0))[1]

    @property
    def meta(self):
        return {r["Key"]: r["Value"] for r in self.rows("meta")}

    @property
    def components(self):
        out = []
        for r in self.rows("components"):
            c = {k.lower(): _empty(v) if k != "_line" else v for k, v in r.items()}
            c["visible"] = c.get("visible") or "always"
            out.append(c)
        return out

    @property
    def strings(self):
        return {r["Key"]: r["vi"] for r in self.rows("strings") if r["Key"]}

    @property
    def uistate(self):
        return self.rows("uistate")

    @property
    def uievents(self):
        return self.rows("uievent")

    @property
    def uieffects(self):
        return self.rows("uieffect")


def load_spec(path):
    with io.open(path, "r", encoding="utf-8") as f:
        return Spec(path, f.read())


def parse_size(cell):
    """'min=64dp; weight=1; fill' → {'min': 64.0, 'weight': 1.0, 'fill': True}. Sai cú pháp → ValueError."""
    out = {}
    for tok in [t.strip() for t in re.split(r"[;]", cell or "") if t.strip() and t.strip() not in ("-", "—")]:
        if tok in SIZE_FLAGS:
            out[tok] = True
            continue
        m = re.fullmatch(r"([A-Za-z]+)\s*=\s*([0-9]+(?:\.[0-9]+)?)(dp|f)?", tok)
        if not m or m.group(1) not in SIZE_KV:
            raise ValueError(f"Size không hợp lệ: '{tok}'")
        key, num, unit = m.group(1), float(m.group(2)), m.group(3)
        if key in ("weight", "hz") and unit not in (None, "f"):
            raise ValueError(f"'{key}' không có đơn vị dp: '{tok}'")
        if key not in ("weight", "hz") and unit != "dp":
            raise ValueError(f"'{key}' cần đơn vị dp: '{tok}'")
        out[key] = num
    return out


def event_name(cell):
    m = re.match(r"([A-Za-z][A-Za-z0-9]*)", cell or "")
    return m.group(1) if m else ""


def state_root(expr):
    """Tập field `uiState.<field>` trong biểu thức."""
    return set(re.findall(r"\buiState\.([A-Za-z_][A-Za-z0-9_]*)", expr or ""))


def lint(spec, qa_path=None):
    P = spec.add
    for key in REQUIRED:
        if key not in spec.tables:
            P("S01", "error", f"thiếu bảng '{key}' (heading chứa từ khóa tương ứng, header đúng {HEADERS[key]})")
    meta = spec.meta
    for k in META_KEYS:
        if not meta.get(k):
            P("S02", "error", f"Metadata thiếu '{k}'")
    mode, sid = meta.get("Mode", ""), meta.get("Screen ID", "")
    if sid and sid not in SCREEN_IDS:
        P("S02", "error", f"Screen ID '{sid}' ngoài S01..S14")
    if mode and mode not in ("live", "prelive"):
        P("S02", "error", f"Mode '{mode}' phải là live|prelive")
    if meta.get("Status") and meta["Status"] not in ("DRAFT", "APPROVED"):
        P("S02", "error", f"Status '{meta['Status']}' phải là DRAFT|APPROVED")
    if meta.get("Status") == "DRAFT":
        P("S02", "warn", "Status = DRAFT — review sẽ báo Confirm cho tới khi chủ dự án chuyển APPROVED")

    comps = spec.components
    ids = {}
    for c in comps:
        loc = f"dòng {c['_line']}"
        if not re.fullmatch(r"C\d{2,3}", c["id"] or ""):
            P("S03", "error", f"ID '{c['id']}' phải dạng C01.. ({loc})")
        if c["id"] in ids:
            P("S03", "error", f"ID trùng '{c['id']}' ({loc})")
        ids[c["id"]] = c
    names = {}
    for c in comps:
        loc = f"{c['id']} dòng {c['_line']}"
        if c["kind"] not in KINDS:
            P("S03", "error", f"Kind '{c['kind']}' không hợp lệ ({loc}); hợp lệ: {', '.join(KINDS)}")
        if not re.fullmatch(r"[a-z][A-Za-z0-9]*", c["name"] or ""):
            P("S03", "error", f"Name '{c['name']}' phải camelCase ({loc})")
        if c["name"] in names:
            P("S03", "error", f"Name trùng '{c['name']}' ({loc})")
        names[c["name"]] = c
        par = c["parent"] or ""
        if par != "root" and par not in ids:
            P("S03", "error", f"Parent '{par}' không tồn tại ({loc})")
        if c["kind"] in ("Text", "Button") and not (c["text"] or c["binds"]):
            P("S03", "warn", f"{c['kind']} không có Text/Binds ({loc})")
    # chu trình parent
    for c in comps:
        seen, cur = set(), c
        while cur and cur["parent"] not in ("root", ""):
            if cur["id"] in seen:
                P("S03", "error", f"vòng lặp Parent tại {c['id']}")
                break
            seen.add(cur["id"])
            cur = ids.get(cur["parent"])

    for r in spec.uistate:
        if not r["Field"] or not r["Type"] or not r["Default"].strip() or r["Default"].strip() in ("-", "—"):
            P("S14", "error", f"UiState '{r['Field']}' thiếu Type/Default (UiState() phải dựng được cho Preview) (dòng {r['_line']})")
    strings = spec.strings
    state_fields = {r["Field"] for r in spec.uistate}
    event_names = {r["Event"] for r in spec.uievents}
    used_keys, used_events = set(), set()
    for k in strings:
        if not re.fullmatch(r"[a-z][a-z0-9]*(?:_[a-z0-9]+)+", k):
            P("S04", "warn", f"key '{k}' nên dạng <feature>_<role>_<name> snake_case")
    for c in comps:
        loc = f"{c['id']} dòng {c['_line']}"
        if c["text"]:
            used_keys.add(c["text"])
            if c["text"] not in strings:
                P("S04", "error", f"Text key '{c['text']}' không có trong bảng Strings ({loc})")
        for ev in [e for e in c["event"].split("¦") if e.strip()]:
            en = event_name(ev.strip())
            used_events.add(en)
            if en not in event_names:
                P("S05", "error", f"Event '{en}' không có trong bảng UiEvent ({loc})")
        if c["event"]:
            if c["kind"] not in INTERACTIVE and c["kind"] not in ("Box", "Row", "Column", "Custom", "TextField", "Banner"):
                P("S05", "warn", f"Kind {c['kind']} thường không phát Event ({loc})")
        for col in ("binds", "visible"):
            expr = c[col]
            if "!!" in expr:
                P("S06", "error", f"{col} chứa '!!' ({loc})")
            if expr and expr != "always":
                for f in state_root(expr):
                    if f not in state_fields:
                        P("S06", "error", f"{col} dùng uiState.{f} không có trong bảng UiState ({loc})")
        if c["style"] and c["style"] not in STYLES:
            P("S11", "error", f"Style '{c['style']}' không thuộc {sorted(STYLES)} ({loc})")
        if c["color"] and c["color"] not in COLORS:
            P("S11", "error", f"Color '{c['color']}' không thuộc {sorted(COLORS)} ({loc})")
        try:
            size = parse_size(c["size"])
        except ValueError as e:
            P("S11", "error", f"{e} ({loc})")
            size = {}
        if c["kind"] in INTERACTIVE:
            need = 64 if mode == "live" else 48
            mh, mw = size.get("min", size.get("minH")), size.get("min", size.get("minW"))
            if mode == "live":
                if mh is None or mw is None or mh < need or mw < need:
                    P("S07", "error", f"Live: {c['kind']} '{c['name']}' cần Size min>=64dp ({loc})")
            else:
                for v in (mh, mw):
                    if v is not None and v < need:
                        P("S07", "error", f"Pre-Live: min={v:g}dp < {need}dp ({loc})")
        if c["kind"] in ("Box", "Row", "Column") and c["color"] == "onBackground":
            P("S11", "warn", f"Container nền onBackground (trắng) — SRS §6 cấm vùng trắng diện tích lớn ({loc})")
        if mode == "live" and c["kind"] == "Button" and c["color"] == "danger":
            P("S11", "warn", f"Live: Button nền danger → chữ onDanger chỉ 4.83:1 < 7:1 (A-UI-THEME-03) ({loc})")
        if "hz" in size and size["hz"] > 3:
            P("S11", "error", f"hz={size['hz']} > 3 (nhấp nháy ≤ 3 Hz) ({loc})")
    for k in strings:
        if k not in used_keys and not k.endswith("_cd"):
            P("S04", "warn", f"Strings key '{k}' không component nào dùng")
    for e in sorted(event_names - used_events):
        P("S05", "warn", f"UiEvent '{e}' không component nào phát (có thể phát từ nguồn ngoài UI — ghi Note)")

    variants = {r["Variant"] for r in spec.rows("variants")}
    for r in spec.rows("variants"):
        vis = r["Visible components"].strip()
        if vis not in ("*", "") :
            for cid in [x.strip() for x in vis.split(",") if x.strip()]:
                if cid not in ids:
                    P("S10", "error", f"UI variant '{r['Variant']}' tham chiếu component '{cid}' không tồn tại")
    prev_variants = set()
    for r in spec.rows("preview"):
        prev_variants.add(r["Variant"])
        if r["Variant"] not in variants:
            P("S10", "error", f"Preview '{r['Preview']}' tham chiếu variant '{r['Variant']}' không có trong UI variants")
    for v in sorted(variants - prev_variants):
        P("S10", "error", f"UI variant '{v}' chưa có @Preview trong Preview matrix")

    effect_names = {r["Effect"] for r in spec.uieffects}
    flow_from = False
    for r in spec.rows("flow"):
        loc = f"T-FLOW dòng {r['_line']}"
        fr, to = r["From Screen"].strip(), r["To Screen"].strip()
        for scr in (fr, to):
            if scr not in SCREEN_IDS and scr != "BACK" and not scr.startswith("EXTERNAL:"):
                P("S08", "error", f"màn '{scr}' không hợp lệ ({loc})")
        if fr == sid:
            flow_from = True
        trig = r["Trigger"].strip()
        m = re.match(r"(UiEvent|UiEffect)\.([A-Za-z0-9]+)", trig)
        if fr == sid:
            if not m:
                P("S08", "error", f"Trigger '{trig}' phải dạng UiEvent.X hoặc UiEffect.Y ({loc})")
            elif m.group(1) == "UiEvent" and m.group(2) not in event_names:
                P("S08", "error", f"Trigger UiEvent.{m.group(2)} không có trong bảng UiEvent ({loc})")
            elif m.group(1) == "UiEffect" and m.group(2) not in effect_names:
                P("S08", "error", f"Trigger UiEffect.{m.group(2)} không có trong bảng UiEffect ({loc})")
    if sid and not flow_from:
        P("S08", "warn", f"T-FLOW không có dòng nào xuất phát từ {sid}")

    for key, rec in ((r["Source ID"], r) for r in spec.rows("trace")):
        for cid in [x.strip() for x in rec["Covered by"].split(",") if x.strip() and x.strip() not in ("-", "—")]:
            if cid not in ids:
                P("S12", "error", f"Traceability '{key}' tham chiếu component '{cid}' không tồn tại")
        if not re.match(r"(FR|NFR|AC|BR)-", key):
            P("S12", "warn", f"Source ID '{key}' không theo mã SRS (FR-/NFR-/AC-/BR-)")
    if "trace" not in spec.tables:
        P("S12", "warn", "thiếu bảng Traceability")

    # cấm diagram/ảnh (TEXT_ONLY_OUTPUT_POLICY)
    banned = re.compile(r"```\s*(plantuml|mermaid|dot|uml)|!\[[^\]]*\]\([^)]*\)|\.(?:png|svg|jpe?g|puml|mmd)\b", re.I)
    for n, ln in enumerate(spec.text.splitlines(), 1):
        if banned.search(ln):
            P("S09", "error", f"dòng {n}: diagram/ảnh bị cấm (TEXT-ONLY): {ln.strip()[:80]}")

    if qa_path:
        if not os.path.exists(qa_path):
            P("S13", "error", f"không thấy QA Log: {qa_path}")
        else:
            qa = io.open(qa_path, encoding="utf-8").read()
            for a in sorted(set(re.findall(r"\bA-S\d{2}-\d{2}\b", spec.text))):
                if a not in qa:
                    P("S13", "error", f"{a} được nhắc trong spec nhưng không có trong QA Log")
    return spec.problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--lint", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--qa", help="đường dẫn QA Log để kiểm ASSUMPTION nhắc trong spec")
    a = ap.parse_args(argv)
    spec = load_spec(a.spec)
    if a.json:
        print(json.dumps({"meta": spec.meta, "components": spec.components, "strings": spec.strings,
                          "uistate": spec.uistate, "uievents": spec.uievents}, ensure_ascii=False, indent=2))
    if a.lint or not a.json:
        probs = lint(spec, a.qa)
        errs = [p for p in probs if p[1] == "error"]
        for code, lvl, msg in probs:
            print(f"{os.path.basename(a.spec)}: {code} {lvl}: {msg}")
        print(f"screen_spec lint: {len(errs)} error, {len(probs) - len(errs)} warn")
        return 1 if errs else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
