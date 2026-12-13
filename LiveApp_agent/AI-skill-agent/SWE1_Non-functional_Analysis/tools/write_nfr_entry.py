#!/usr/bin/env python3
"""tools/write_nfr_entry.py  (stdlib only, text-only, không mạng)

Ghi/kiểm/chèn MỤC 4 "Non-functional Requirements" của SRS LiveApp (LD) cho MỘT Function.
Tạo một FRAGMENT `output/LD_SWE1_<Function>_NFR.md` (6 mục 4.1-4.6), kiểm chặt từng entry,
rồi chèn fragment vào `docs/SWE.1/LD_SWE1_<Function>_SRS.md` (thay `# 4 ...` tới trước `# 5 ...`).
Khối NFR sinh ra khớp template/guideline của agent SWE1_Requirements_Analysis và qua check_srs.py.

Các mode (--mode):
  init-output         Tạo --file từ --template (--function <Tên> điền vào tiêu đề); cả 6 mục 4.1-4.6
                      về câu mặc định "No applicable requirement for this function was identified."
                      (không ghi đè nếu --file đã có; từ chối nếu --file nằm trong thư mục input/).
  append-entry        Thêm 1 entry "### 4.x.n <Title>" vào mục suy ra từ CATEGORY của ID:
                        PERFORMANCE->4.1  RELIABILITY->4.2  SECURITY,PRIVACY->4.3
                        USABILITY,ACCESSIBILITY->4.4  RESOURCE->4.5  MAINTAINABILITY->4.6
                      --content-file = bảng 2 cột (ID ... Priority, đúng 9 hàng, đúng thứ tự) +
                      (tùy chọn) các dòng ghi chú SAU bảng: "⚠️ Not yet confirmed (Qn): ... ASSUMPTION A-nnn"
                      hoặc "Business Rule: ...". KHÔNG kèm heading "###".
  set-no-requirement  Xác nhận mục --section 4.x KHÔNG có requirement, bắt buộc --note "<lý do VN>".
  add-note            Thêm dòng "Ghi chú phạm vi: ..." (vd NFR thuộc function khác) vào mục --section.
  check-fragment      Kiểm cả fragment (ID trùng, đánh số, Q/A, mục chưa xác nhận). Exit 1 nếu có lỗi.
  next-ids            In số kế tiếp: uid mỗi CATEGORY (toàn dự án), số Q (trong 1 SRS), số A (QA Log).
  merge-into-srs      Chèn fragment vào SRS (--out <file> hoặc --in-place); chặn khi: mất NFR cũ,
                      Dependency treo, Q trùng với phần Functional, mục 4.x chưa xác nhận.

Tuỳ chọn dùng chung: --spec <SRS nguồn .md> (mặc định tự tìm ở ../../), --srs-dir <docs/SWE.1>,
--srs <SRS của function>, --qa-log <LD_SWE1_QA_Log.md>.

Ví dụ:
  py -3 -I tools/write_nfr_entry.py --mode init-output --template input/non_functional_template.md --file output/LD_SWE1_LiveGuardian_NFR.md --function LiveGuardian
  py -3 -I tools/write_nfr_entry.py --mode append-entry --file output/LD_SWE1_LiveGuardian_NFR.md --title "Guardian Alert Latency" --content-file output/.tmp_entry.md --qa-log ../../docs/SWE.1/QA/LD_SWE1_QA_Log.md
  py -3 -I tools/write_nfr_entry.py --mode merge-into-srs --file output/LD_SWE1_LiveGuardian_NFR.md --srs ../../docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md --in-place

Exit code: 0 = OK, 1 = lỗi (in "ERROR: ..." ra stderr, KHÔNG ghi gì).
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8")

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SENTENCE = "No applicable requirement for this function was identified."
NONE_PREFIX = "Ghi chú phạm vi (không có requirement):"
SCOPE_PREFIX = "Ghi chú phạm vi:"
SECTIONS = {  # section -> (heading name, categories)
    "4.1": ("Performance Requirements", ("PERFORMANCE",)),
    "4.2": ("Reliability & Availability Requirements", ("RELIABILITY",)),
    "4.3": ("Security & Privacy Requirements", ("SECURITY", "PRIVACY")),
    "4.4": ("Usability & Accessibility Requirements", ("USABILITY", "ACCESSIBILITY")),
    "4.5": ("Resource Constraints Requirements", ("RESOURCE",)),
    "4.6": ("Maintainability & Portability Requirements", ("MAINTAINABILITY",)),
}
CAT2SEC = {c: s for s, (_n, cats) in SECTIONS.items() for c in cats}
FIELDS = ["Type", "Product Variant", "Status", "Description", "Acceptance Criteria", "Verification",
          "Source reference", "Priority"]
ENUMS = {
    "Type": {"Non-Functional"},
    "Product Variant": {"Common", "Free", "Pro"},
    "Status": {"Draft", "Reviewed", "Approved"},
    "Verification": {"Test", "Analysis", "Inspection", "Demonstration"},
    "Priority": {"Critical", "High", "Medium", "Low"},
}
ID_CORE = r"(?:FR|NFR|BR|AC|BG|RK|C|A)-[A-Z0-9]+(?:-[A-Z0-9]+)*"
SRC_LINE = re.compile(r"^((?:FR|NFR|BR|AC|BG|RK|C)-[A-Z0-9]+(?:-[A-Z0-9]+)*):\s*\S")
NFR_ID = re.compile(r"^LD_NFR_([A-Z]+)_(\d{3})$")
NFR_ANY = re.compile(r"\bLD_NFR_[A-Z]+_\d{3}\b")
NFR_DEF = re.compile(r"^\|\s*ID\s*\|\s*(LD_NFR_[A-Z]+_\d{3})\s*\|", re.M)
NOTE_Q = re.compile(r"^⚠️? Not yet confirmed \(Q(\d+)\):")
Q_ANY = re.compile(r"Not yet confirmed \(Q(\d+)\)")
A_ANY = re.compile(r"\bA-(\d{3})\b")
H4_RE = re.compile(r"^# 4 Non-functional Requirements[ \t]*$", re.M)
H1_RE = re.compile(r"^# ", re.M)
SEC_RE = re.compile(r"^## (4\.[1-6]) (.+?)[ \t]*$")
ENT_RE = re.compile(r"^### (4\.[1-6])\.(\d+) (.*?)[ \t]*$")
SRS_GLOB = "LD_SWE1_*_SRS.md"


class ToolError(ValueError):
    pass


# ----------------------------------------------------------------------------- io helpers
def read(path) -> str:
    with open(path, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(path, text: str) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def eol_of(text: str) -> str:
    return "\r\n" if "\r\n" in text else "\n"


def lf(text: str) -> str:
    return text.replace("\r\n", "\n")


def from_lf(text: str, eol: str) -> str:
    return text.replace("\n", eol) if eol != "\n" else text


def norm_warn(line: str) -> str:
    """Chuẩn hóa ký hiệu cảnh báo: luôn '⚠️' (kèm U+FE0F) như sample của agent SWE1."""
    return re.sub(r"^⚠️?", "⚠️", line)


# ----------------------------------------------------------------------------- source spec
def find_spec(explicit: str | None) -> Path | None:
    if explicit:
        p = Path(explicit)
        return p if p.exists() else None
    root = SKILL_DIR.parent.parent
    want = unicodedata.normalize("NFC", "Đặc tả yêu cầu phần mềm").casefold()
    for p in sorted(root.glob("*.md")):
        if unicodedata.normalize("NFC", p.name).casefold().startswith(want):
            return p
    return None


def spec_ids(path: Path | None) -> set[str]:
    if not path:
        return set()
    b = re.compile(r"^\s*[-*]\s+\*\*(" + ID_CORE + r")[.:]?\*\*")
    t = re.compile(r"^\|\s*(" + ID_CORE + r")\s*\|")
    ids: set[str] = set()
    for line in read(path).splitlines():
        m = b.match(line) or t.match(line)
        if m:
            ids.add(m.group(1))
    return ids


# ----------------------------------------------------------------------------- fragment model
class Entry:
    def __init__(self, n: int, title: str):
        self.n, self.title, self.table, self.notes = n, title, [], []

    @property
    def eid(self) -> str:
        for ln in self.table:
            c = cells(ln)
            if len(c) == 2 and c[0] == "ID":
                return c[1]
        return ""


class Sub:
    def __init__(self, sec: str, name: str):
        self.sec, self.name = sec, name
        self.entries: list[Entry] = []
        self.notes_none: list[str] = []
        self.notes_scope: list[str] = []


def cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse_fragment(text: str):
    text = lf(text)
    m = H4_RE.search(text)
    if not m:
        raise ToolError('heading "# 4 Non-functional Requirements" not found in fragment')
    pre, rest = text[: m.start()], text[m.end():]
    nxt = H1_RE.search(rest)
    body, post = (rest[: nxt.start()], rest[nxt.start():]) if nxt else (rest, "")
    subs = {s: Sub(s, n) for s, (n, _c) in SECTIONS.items()}
    cur_sub, cur_entry = None, None
    for line in body.split("\n"):
        ms = SEC_RE.match(line)
        if ms:
            if ms.group(1) not in subs:
                raise ToolError(f"unexpected section {ms.group(1)}")
            cur_sub, cur_entry = subs[ms.group(1)], None
            continue
        if cur_sub is None:
            continue
        me = ENT_RE.match(line)
        if me:
            if me.group(1) != cur_sub.sec:
                raise ToolError(f"entry heading {me.group(1)}.{me.group(2)} sits under section {cur_sub.sec}")
            cur_entry = Entry(int(me.group(2)), me.group(3))
            cur_entry.placeholder = me.group(3).startswith("[")  # type: ignore[attr-defined]
            cur_sub.entries.append(cur_entry)
            continue
        s = line.strip()
        if not s or s == DEFAULT_SENTENCE:
            continue
        if s.startswith("|"):
            if cur_entry is None:
                raise ToolError(f"table row outside an entry in section {cur_sub.sec}: {s[:50]}")
            cur_entry.table.append(s)
        elif s.startswith(NONE_PREFIX):
            cur_sub.notes_none.append(s)
        elif s.startswith(SCOPE_PREFIX):
            cur_sub.notes_scope.append(s)
        elif cur_entry is not None:
            cur_entry.notes.append(s)
        else:
            raise ToolError(f"unexpected text in section {cur_sub.sec}: {s[:60]}")
    for sub in subs.values():  # placeholder entries (template) are dropped
        sub.entries = [e for e in sub.entries if not getattr(e, "placeholder", False)]
    return pre, subs, post


def render_section4(subs: dict[str, Sub]) -> str:
    out = ["# 4 Non-functional Requirements\n"]
    for sec, (name, _c) in SECTIONS.items():
        sub = subs[sec]
        out.append(f"## {sec} {sub.name or name}\n")
        if sub.entries:
            for i, e in enumerate(sub.entries, 1):
                out.append(f"\n### {sec}.{i} {e.title}\n\n" + "\n".join(e.table) + "\n")
                if e.notes:
                    out.append("\n" + "\n\n".join(e.notes) + "\n")
            if sub.notes_scope:
                out.append("\n" + "\n\n".join(sub.notes_scope) + "\n")
            out.append("\n")
        else:
            out.append(DEFAULT_SENTENCE + "\n")
            for n in sub.notes_none + sub.notes_scope:
                out.append("\n" + n + "\n")
            out.append("\n")
    return "".join(out)


def render(pre: str, subs, post: str) -> str:
    return pre.rstrip("\n") + "\n\n" + render_section4(subs).rstrip("\n") + "\n" + ("\n" + post if post else "")


def load(path) -> tuple[str, dict, str, str]:
    raw = read(path)
    pre, subs, post = parse_fragment(raw)
    return pre, subs, post, eol_of(raw)


def save(path, pre, subs, post, eol) -> None:
    write(path, from_lf(render(pre, subs, post), eol))


# ----------------------------------------------------------------------------- scanning helpers
def srs_files(srs_dir: str | None, srs: str | None) -> list[Path]:
    files: dict[str, Path] = {}
    if srs_dir and Path(srs_dir).is_dir():
        for p in sorted(Path(srs_dir).glob(SRS_GLOB)):
            files[str(p.resolve())] = p
    if srs and Path(srs).exists():
        files[str(Path(srs).resolve())] = Path(srs)
    return list(files.values())


def split_srs(text: str):
    """(before, section4_text, after) of an SRS (LF-normalised); section4 may be '' if absent."""
    text = lf(text)
    m = H4_RE.search(text)
    if not m:
        return text, "", ""
    nxt = H1_RE.search(text, m.end())
    end = nxt.start() if nxt else len(text)
    return text[: m.start()], text[m.start(): end], text[end:]


# ----------------------------------------------------------------------------- validation
def validate_entry(table: list[str], notes: list[str], known_ids: set[str]) -> tuple[list[str], list[str]]:
    errs: list[str] = []
    warns: list[str] = []
    blob = "\n".join(table + notes)
    if "```" in blob or re.search(r"!\[[^\]]*\]\(", blob):
        errs.append("fenced code / image found (TEXT-ONLY policy)")
    if "\t" in blob:
        errs.append("tab character found")
    if len(table) != 10:
        errs.append(f"table must have exactly 10 lines (ID row, separator, 8 field rows) — found {len(table)}")
        return errs, warns
    rows = []
    for ln in table:
        c = cells(ln)
        if len(c) != 2:
            errs.append(f'row must have exactly 2 cells (use "¦" instead of "|" inside a cell): {ln[:60]}')
            return errs, warns
        rows.append(c)
    if rows[0][0] != "ID":
        errs.append('first line must be "| ID | LD_NFR_<CATEGORY>_<nnn> |"')
        return errs, warns
    if not re.fullmatch(r"\|\s*-{3,}\s*\|\s*-{3,}\s*\|", table[1].strip()):
        errs.append('second line must be the separator "| --- | --- |"')
    mid = NFR_ID.match(rows[0][1])
    if not mid or mid.group(1) not in CAT2SEC:
        errs.append(f"ID '{rows[0][1]}' malformed — LD_NFR_<{'|'.join(CAT2SEC)}>_<nnn>")
    for i, name in enumerate(FIELDS):
        got = rows[i + 2][0]
        if got != name:
            errs.append(f"row {i + 3} must be '{name}' (found '{got}') — keep the 9-row order")
    if errs:
        return errs, warns
    f = {r[0]: r[1] for r in rows[2:]}
    for k, allowed in ENUMS.items():
        if f[k] not in allowed:
            errs.append(f"{k} '{f[k]}' not in {sorted(allowed)}")
    for k in FIELDS:
        if not f[k].strip():
            errs.append(f"{k} is empty")
    d, ac = f["Description"], f["Acceptance Criteria"]
    if not d.startswith("The SW shall "):
        errs.append("Description must start with 'The SW shall '")
    if not re.search(r"\d", d):
        warns.append("Description has no number (threshold) — NFR should be measurable")
    if "measured by" not in d:
        warns.append("Description should contain 'measured by <method>' (guideline section 7)")
    ac_items = [x.strip() for x in ac.split("<br>") if x.strip()]
    for item in ac_items:
        body = re.sub(r"^\d+[.)]\s*", "", item)  # bỏ số thứ tự "1. " trước khi tìm chữ số
        if not re.search(r"\bshall\b", body, re.I) or not re.search(r"\d", body):
            errs.append(f"Acceptance Criteria item must contain 'shall' AND a number (+unit, measurement condition): '{item[:60]}'")
    src = f["Source reference"]
    lines = [x.strip() for x in src.split("<br>") if x.strip()]
    id_lines = 0
    for x in lines:
        m = SRC_LINE.match(x)
        if m:
            id_lines += 1
            if known_ids and m.group(1) not in known_ids:
                errs.append(f"source ID {m.group(1)} not defined in the source spec (do not invent IDs)")
        elif not x.startswith(("Android:", "Phụ lục", "§")):
            warns.append(f"Source reference line without ID prefix: '{x[:50]}'")
    if id_lines == 0:
        errs.append("Source reference must start a line with a real source ID, e.g. 'NFR-PERF-001: <trích>'")
    if re.search(r"\bA-\d{3}\b|ASSUMPTION", src):
        errs.append("Source reference must not contain 'A-nnn'/ASSUMPTION (the traceability tool reads A-nnn as a source ID) — put it in the note under the table")
    for n in notes:
        n2 = norm_warn(n)
        if n2.startswith("⚠️"):
            if not NOTE_Q.match(n2):
                errs.append(f"note must read '⚠️ Not yet confirmed (Q<n>): ...' — got '{n[:50]}'")
            elif not re.search(r"ASSUMPTION A-\d{3}", n2):
                errs.append("a 'Not yet confirmed' note must cite 'ASSUMPTION A-nnn' (log it in the QA Log first)")
        elif not n.startswith("Business Rule:"):
            errs.append(f"unknown note line (allowed: '⚠️ Not yet confirmed (Qn): ...' or 'Business Rule: ...'): '{n[:50]}'")
    return errs, warns


def entry_qs(e: Entry) -> list[int]:
    return [int(m.group(1)) for n in e.notes for m in [NOTE_Q.match(norm_warn(n))] if m]


def fragment_ids(subs) -> list[str]:
    return [e.eid for s in subs.values() for e in s.entries]


def fragment_qs(subs) -> list[int]:
    return [q for s in subs.values() for e in s.entries for q in entry_qs(e)]


def check_all(subs, known_ids, qa_text: str | None, other_files: list[Path], target: str | None):
    errs, warns, status = [], [], {}
    seen: dict[str, str] = {}
    for sec, sub in subs.items():
        for i, e in enumerate(sub.entries, 1):
            tag = f"{sec}.{i}"
            if e.n != i:
                errs.append(f"{tag}: heading number is {sec}.{e.n} — entries must be numbered 1..n without gaps")
            if not e.title or e.title.startswith("["):
                errs.append(f"{tag}: entry title missing")
            ee, ww = validate_entry(e.table, e.notes, known_ids)
            errs += [f"{tag} {e.eid}: {x}" for x in ee]
            warns += [f"{tag} {e.eid}: {x}" for x in ww]
            eid = e.eid
            m = NFR_ID.match(eid)
            if m and CAT2SEC.get(m.group(1)) != sec:
                errs.append(f"{tag} {eid}: category {m.group(1)} belongs in section {CAT2SEC.get(m.group(1))}, not {sec}")
            if eid in seen:
                errs.append(f"{tag}: duplicate ID {eid} (also at {seen[eid]})")
            seen[eid] = tag
        if sub.entries:
            status[sec] = f"{len(sub.entries)} entr{'y' if len(sub.entries) == 1 else 'ies'}: " + ", ".join(e.eid for e in sub.entries)
        elif sub.notes_none:
            status[sec] = "NONE-CONFIRMED"
        else:
            status[sec] = "NONE-DEFAULT (not confirmed)"
            warns.append(f"{sec}: no entry and not confirmed empty — run set-no-requirement with a reason, or append entries")
    qs = fragment_qs(subs)
    for q in set(qs):
        if qs.count(q) > 1:
            errs.append(f"Q{q} used by more than one entry in the fragment — Q numbers must be unique")
    if qa_text is not None:
        for s in subs.values():
            for e in s.entries:
                for n in e.notes:
                    for a in A_ANY.findall(n):
                        if f"A-{a}" not in qa_text:
                            errs.append(f"{e.eid}: A-{a} cited but not found in the QA Log — log the ASSUMPTION first")
    for p in other_files:
        if target and p.resolve() == Path(target).resolve():
            continue
        defined = set(NFR_DEF.findall(read(p)))
        for eid in seen:
            if eid in defined:
                errs.append(f"{eid} is already defined in another SRS file: {p.name} (NFR IDs are project-wide unique)")
    return errs, warns, status


def report(errs, warns, header: str) -> None:
    print(header, file=sys.stderr)  # all on stderr so the order is preserved when both streams are captured
    for w in warns:
        print(f"  [W] {w}", file=sys.stderr)
    for e in errs:
        print(f"  [E] {e}", file=sys.stderr)


# ----------------------------------------------------------------------------- modes
def refuse_input_dir(path: str) -> None:
    p = Path(path).resolve()
    if (SKILL_DIR / "input").resolve() in p.parents or p.name == "non_functional_template.md":
        raise ToolError(f"--file points into input/ or at the template ({path}); outputs go to output/ only")


def parse_content_file(path: str):
    lines = [ln.rstrip() for ln in lf(read(path)).split("\n")]
    table, notes = [], []
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if s.startswith("#"):
            raise ToolError("--content-file must NOT contain a heading line (the tool generates '### 4.x.n <Title>' from --title)")
        (table if s.startswith("|") else notes).append(s)
    return table, [norm_warn(n) for n in notes]


def common_inputs(a):
    spec = find_spec(a.spec)
    ids = spec_ids(spec)
    if not ids:
        print("NOTE: source spec not found or has no IDs — existence of cited source IDs was NOT checked", file=sys.stderr)
    qa = read(a.qa_log) if a.qa_log and Path(a.qa_log).exists() else None
    if a.qa_log and qa is None:
        raise ToolError(f"--qa-log not found: {a.qa_log}")
    return ids, qa, srs_files(a.srs_dir, a.srs)


def cmd_init(a):
    refuse_input_dir(a.file)
    if not a.template or not Path(a.template).exists():
        raise ToolError(f"--template not found: {a.template}")
    if Path(a.file).exists():
        print(f"OK init-output: {a.file} already exists, not overwritten")
        return
    text = read(a.template)
    if a.function:
        text = text.replace("<Function Name>", a.function)
    pre, subs, post = parse_fragment(text)
    for s in subs.values():
        s.entries, s.notes_none, s.notes_scope = [], [], []
    Path(a.file).parent.mkdir(parents=True, exist_ok=True)
    save(a.file, pre, subs, post, eol_of(text))
    print(f"OK init-output: {a.file} created; 6 sections set to the default sentence (confirm each: append-entry or set-no-requirement)")


def cmd_append(a):
    refuse_input_dir(a.file)
    if not Path(a.file).exists():
        raise ToolError(f"--file not found: {a.file} (run --mode init-output first)")
    if not a.title or not a.content_file:
        raise ToolError("--title and --content-file are required")
    if re.search(r"[|#]", a.title) or a.title.startswith("[") or len(a.title) > 80:
        raise ToolError("--title: English Title Case phrase, <= 80 chars, no '|' '#' and not starting with '['")
    ids, qa, others = common_inputs(a)
    table, notes = parse_content_file(a.content_file)
    errs, warns = validate_entry(table, notes, ids)
    pre, subs, post, eol = load(a.file)
    probe = Entry(0, a.title)
    probe.table, probe.notes = table, notes
    if not errs:
        sec = CAT2SEC[NFR_ID.match(probe.eid).group(1)]  # type: ignore[union-attr]
        sub = subs[sec]
        if probe.eid in fragment_ids(subs):
            errs.append(f"duplicate ID {probe.eid} already in {a.file} — ask the owner: overwrite or skip")
        for p in others:
            if a.srs and p.resolve() == Path(a.srs).resolve():
                continue
            if probe.eid in set(NFR_DEF.findall(read(p))):
                errs.append(f"{probe.eid} already defined in {p.name} (project-wide unique)")
        used = set(fragment_qs(subs))
        for q in entry_qs(probe):
            if q in used:
                errs.append(f"Q{q} already used in the fragment")
        if a.srs and Path(a.srs).exists():
            before, _s4, after = split_srs(read(a.srs))
            outside = {int(x) for x in Q_ANY.findall(before + after)}
            for q in entry_qs(probe):
                if q in outside:
                    errs.append(f"Q{q} already used in the Functional part of {Path(a.srs).name} — take the next number (run next-ids)")
        if qa is not None:
            for n in notes:
                for x in A_ANY.findall(n):
                    if f"A-{x}" not in qa:
                        errs.append(f"A-{x} cited but not found in the QA Log — log the ASSUMPTION first")
    if errs:
        report(errs, warns, "REFUSED append-entry (nothing written):")
        raise ToolError(f"{len(errs)} error(s) — fix the content file and retry")
    for w in warns:
        print(f"  [W] {w}")
    sub.entries.append(probe)
    probe.n = len(sub.entries)
    sub.notes_none = []
    save(a.file, pre, subs, post, eol)
    print(f'OK append-entry {sec}.{probe.n} :: "{a.title}" (ID: {probe.eid})')


def need_section(a) -> str:
    if a.section not in SECTIONS:
        raise ToolError(f"--section must be one of {', '.join(SECTIONS)}")
    return a.section


def one_line(text: str | None) -> str:
    if not text or not text.strip():
        raise ToolError("--note is required")
    t = text.strip()
    if "\n" in t or "|" in t or "```" in t:
        raise ToolError("--note must be one line without '|' or code fences")
    return t


def cmd_none(a):
    sec = need_section(a)
    note = one_line(a.note)
    pre, subs, post, eol = load(a.file)
    if subs[sec].entries:
        raise ToolError(f"section {sec} already has {len(subs[sec].entries)} entry(ies) — set-no-requirement only applies to an empty section")
    subs[sec].notes_none = [f"{NONE_PREFIX} {note}"]
    save(a.file, pre, subs, post, eol)
    print(f"OK set-no-requirement {sec} (confirmed empty)")


def cmd_note(a):
    sec = need_section(a)
    note = one_line(a.note)
    pre, subs, post, eol = load(a.file)
    subs[sec].notes_scope.append(f"{SCOPE_PREFIX} {note}")
    save(a.file, pre, subs, post, eol)
    print(f"OK add-note {sec}")


def cmd_check(a):
    ids, qa, others = common_inputs(a)
    pre, subs, post, _eol = load(a.file)
    errs, warns, status = check_all(subs, ids, qa, others, a.srs)
    print(f"== {Path(a.file).name}")
    for sec, st in status.items():
        print(f"  {sec} {SECTIONS[sec][0]}: {st}")
    print(f"  Result: {len(errs)} error(s), {len(warns)} warning(s)")
    for w in warns:
        print(f"  [W] {w}")
    for e in errs:
        print(f"  [E] {e}")
    if errs or (a.strict and warns):
        raise ToolError("check-fragment failed")


def cmd_next(a):
    files = srs_files(a.srs_dir, a.srs)
    frag = Path(a.file) if a.file and Path(a.file).exists() else None
    used: dict[str, dict[int, str]] = {c: {} for c in CAT2SEC}
    defined: dict[str, str] = {}
    refs: dict[str, str] = {}
    for p in files + ([frag] if frag else []):
        txt = read(p)
        for eid in NFR_DEF.findall(txt):
            m = NFR_ID.match(eid)
            if m and m.group(1) in used:
                used[m.group(1)][int(m.group(2))] = p.name
            defined[eid] = p.name
        for eid in NFR_ANY.findall(txt):
            refs.setdefault(eid, p.name)
    for c in CAT2SEC:
        mx = max(used[c]) if used[c] else 0
        where = f" (max used {mx:03d} in {used[c][mx]})" if mx else " (none used yet)"
        print(f"NEXT-UID {c} {mx + 1:03d}{where}")
    qmax, qwhere = 0, ""  # Q numbers are per SRS file: look at the target SRS (+ the fragment) only
    for p in ([Path(a.srs)] if a.srs and Path(a.srs).exists() else []) + ([frag] if frag else []):
        for q in Q_ANY.findall(read(p)):
            if int(q) > qmax:
                qmax, qwhere = int(q), p.name
    print(f"NEXT-Q Q{qmax + 1}" + (f" (max used Q{qmax} in {qwhere}; Q numbers are per SRS file)" if qmax else " (none used yet)"))
    if a.qa_log and Path(a.qa_log).exists():
        nums = [int(x) for x in A_ANY.findall(read(a.qa_log))]
        print(f"NEXT-A A-{(max(nums) if nums else 0) + 1:03d}" + (f" (max used A-{max(nums):03d} in {Path(a.qa_log).name})" if nums else ""))
    else:
        print("NEXT-A (no --qa-log given)")
    for eid, f in sorted(defined.items()):
        print(f"DEFINED {eid} in {f}")
    for eid, f in sorted(refs.items()):
        if eid not in defined:
            print(f"REFERENCED-UNDEFINED {eid} (cited in {f}) — define it in section 4 or fix the reference")


def cmd_merge(a):
    if not a.srs or not Path(a.srs).exists():
        raise ToolError(f"--srs not found: {a.srs}")
    if bool(a.out) == bool(a.in_place):
        raise ToolError("give exactly one of --out <file> or --in-place")
    if a.out and Path(a.out).resolve() == Path(a.srs).resolve():
        raise ToolError("--out equals --srs; use --in-place if you really mean to overwrite the SRS")
    ids, qa, others = common_inputs(a)
    pre, subs, post, _e = load(a.file)
    errs, warns, status = check_all(subs, ids, qa, others, a.srs)
    if not a.allow_unconfirmed:
        errs += [f"{s}: section not confirmed (no entry, no set-no-requirement)" for s, v in status.items() if v.startswith("NONE-DEFAULT")]
        warns = [w for w in warns if "not confirmed" not in w]
    raw = read(a.srs)
    eol = eol_of(raw)
    before, old4, after = split_srs(raw)
    if not old4:
        errs.append('SRS has no "# 4 Non-functional Requirements" heading')
    new_ids = set(fragment_ids(subs))
    if not a.force:
        lost = sorted(set(NFR_DEF.findall(old4)) - new_ids)
        if lost:
            errs.append("these NFR IDs exist in the SRS section 4 but not in the fragment (would be lost): " + ", ".join(lost))
        outside = set(NFR_ANY.findall(before + after))
        dangling = sorted(outside - new_ids - set(NFR_DEF.findall(before + after)))
        if dangling:
            errs.append("SRS cites NFR IDs that the fragment does not define (dangling Dependency): " + ", ".join(dangling))
    outside_q = {int(x) for x in Q_ANY.findall(before + after)}
    clash = sorted(set(fragment_qs(subs)) & outside_q)
    if clash:
        errs.append("Q numbers also used in the Functional part: " + ", ".join(f"Q{q}" for q in clash) + " (renumber the fragment notes)")
    if errs:
        report(errs, warns, "REFUSED merge-into-srs (nothing written):")
        raise ToolError(f"{len(errs)} error(s)")
    for w in warns:
        print(f"  [W] {w}")
    new4 = render_section4(subs).rstrip("\n") + "\n\n"
    result = before + new4 + after
    target = a.srs if a.in_place else a.out
    Path(target).parent.mkdir(parents=True, exist_ok=True)
    write(target, from_lf(result, eol))
    n = sum(len(s.entries) for s in subs.values())
    print(f"OK merge-into-srs: section 4 replaced ({len(old4.splitlines())} -> {len(new4.splitlines())} lines), {n} NFR entries -> {target}")
    print("NEXT: py -3 -I ../SWE1_Requirements_Analysis/tools/update_toc.py <srs>  then  py -3 -I ../SWE1_Requirements_Analysis/tools/check_srs.py <srs>")


MODES = {"init-output": cmd_init, "append-entry": cmd_append, "set-no-requirement": cmd_none, "add-note": cmd_note,
         "check-fragment": cmd_check, "next-ids": cmd_next, "merge-into-srs": cmd_merge}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", required=True, choices=list(MODES))
    ap.add_argument("--file", help="fragment output/LD_SWE1_<Function>_NFR.md")
    ap.add_argument("--template", help="init-output: input/non_functional_template.md")
    ap.add_argument("--function", help="init-output: Function name (e.g. LiveGuardian)")
    ap.add_argument("--title", help="append-entry: entry title (English, Title Case)")
    ap.add_argument("--content-file", help="append-entry: table + optional note lines")
    ap.add_argument("--section", help="set-no-requirement / add-note: 4.1 .. 4.6")
    ap.add_argument("--note", help="set-no-requirement / add-note: one Vietnamese line")
    ap.add_argument("--srs", help="LD_SWE1_<Function>_SRS.md of this function")
    ap.add_argument("--srs-dir", help="folder with all LD_SWE1_*_SRS.md (project-wide ID uniqueness)")
    ap.add_argument("--qa-log", help="LD_SWE1_QA_Log.md (A-nnn must exist before it is cited)")
    ap.add_argument("--spec", help="source spec .md (default: auto-find in ../../)")
    ap.add_argument("--out", help="merge-into-srs: output SRS path")
    ap.add_argument("--in-place", action="store_true", help="merge-into-srs: overwrite --srs")
    ap.add_argument("--force", action="store_true", help="merge-into-srs: allow dropping NFR IDs / dangling references")
    ap.add_argument("--allow-unconfirmed", action="store_true", help="merge-into-srs: allow sections never confirmed")
    ap.add_argument("--strict", action="store_true", help="check-fragment: warnings are errors")
    a = ap.parse_args()
    if a.mode != "next-ids" and not a.file:
        print("ERROR: --file is required", file=sys.stderr)
        return 1
    if a.mode in ("set-no-requirement", "add-note") and not Path(a.file).exists():
        print(f"ERROR: --file not found: {a.file}", file=sys.stderr)
        return 1
    try:
        MODES[a.mode](a)
    except ToolError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    except Exception as e:  # pragma: no cover
        print(f"ERROR (unexpected): {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
