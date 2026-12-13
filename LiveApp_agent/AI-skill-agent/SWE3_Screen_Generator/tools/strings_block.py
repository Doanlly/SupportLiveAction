#!/usr/bin/env python3
"""strings_block.py — ghi resource vào MỘT file values (strings.xml) theo KHỐI của từng màn hình.

Quy ước Android: module `ui` có 1 file res/values/strings.xml (+ values-<locale>/strings.xml). Nhiều màn (S01..S14) cùng ghi vào
file đó → mỗi màn sở hữu 1 khối (block id = ScreenID):

    <!-- BEGIN generated: S10 -->
    <string name="live_panic_quiet">Phòng vắng</string>
    <!-- END generated: S10 -->

- Sinh lại 1 màn → CHỈ thay khối của màn đó (chưa có → thêm trước </resources>); khối rỗng → xoá khối.
- Phần NGOÀI khối (string viết tay, khối của màn khác) giữ nguyên; line ending của file CÓ SẴN giữ nguyên.
- An toàn (DỪNG, không ghi gì): marker hỏng (thiếu END / lồng / trùng BEGIN), thiếu </resources>,
  key của khối trùng tên resource đã có ở phần còn lại của file (vd `common_*` viết tay).
- NGUYÊN TỬ: ValuesFile giữ nội dung trong bộ nhớ — set_block() kiểm + áp thay đổi (chưa ghi đĩa), save() mới ghi.
- Mọi loại value resource (string/plurals/string-array): kinds = tag dùng để kiểm trùng tên.
  shared=True: tên đã ĐỊNH NGHĨA GIỐNG HỆT ở khối generated khác → không lặp (aapt2 cấm resource trùng),
  khối ghi `<!-- shared: a, b -->`; định nghĩa KHÁC → dừng.
Dùng bởi tools/gen_layout.py (rules/09_strings_i18n.md). stdlib only.
"""
import os
import re

_BEGIN = re.compile(r"<!-- BEGIN generated: (\S+) -->")
_END = re.compile(r"<!-- END generated: (\S+) -->")
_NAME = re.compile(r'<(?:string|plurals|string-array)\s+name="([^"]+)"')
_SHARED = re.compile(r"<!-- shared: ([^<>]*?) -->")
_COMMENT = re.compile(r"<!--(.*?)-->", re.S)

STRING_KINDS = ("string", "plurals", "string-array")

HEADER_COMMENT = (
    "<!-- String UI của module ui (tiếng Việt mặc định; mọi chuỗi hiển thị PHẢI nằm ở đây — NFR-MAINT-001).\n"
    "     Khối BEGIN/END generated do tools/gen_layout.py quản lý theo từng màn (block id = ScreenID):\n"
    "     KHÔNG sửa tay trong khối (sinh lại sẽ ghi đè) — sửa chữ ở bảng Strings của Screen Spec rồi chạy lại;\n"
    "     string viết tay (common_*) đặt NGOÀI các khối. -->\n")


def android_string_escape(s):
    """Nội dung <string> cho aapt2: XML (&, <, >) + \\, \\', \\" và @/? đầu chuỗi (không dùng &apos;)."""
    s = (s.replace("\\", "\\\\").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
          .replace("'", "\\'").replace('"', '\\"'))
    return "\\" + s if s[:1] in ("@", "?") else s


def string_element(key, value):
    return f'<string name="{key}">{android_string_escape(str(value))}</string>'


def _names_re(kinds):
    return re.compile(r'<(?:%s)\s+name="([^"]+)"' % "|".join(re.escape(k) for k in kinds))


def _elements_re(kinds):
    """Phần tử top-level (từ đầu dòng) thuộc kinds: <tag name="x" …>…</tag> | <tag name="x" … />."""
    tags = "|".join(re.escape(k) for k in kinds)
    return re.compile(r'(?ms)^[ \t]*<(?P<tag>%s)\s+name="(?P<name>[^"]+)"[^>]*?(?:/>|>.*?</(?P=tag)>)' % tags)


def _blocks(text, path):
    """→ {block_id: (start, end)} (start = đầu dòng BEGIN, end = sau dòng END). Marker hỏng → dừng."""
    marks = sorted([(m.start(), "B", m.group(1)) for m in _BEGIN.finditer(text)]
                   + [(m.end(), "E", m.group(1)) for m in _END.finditer(text)])
    out, open_id, open_at = {}, None, None
    for pos, kind, bid in marks:
        if kind == "B":
            if open_id is not None:
                raise SystemExit(f"{path}: khối '{open_id}' chưa có END trước BEGIN '{bid}' — sửa marker rồi chạy lại")
            if bid in out:
                raise SystemExit(f"{path}: khối '{bid}' xuất hiện 2 lần — xoá bản thừa rồi chạy lại")
            open_id, open_at = bid, text.rfind("\n", 0, pos) + 1
        else:
            if open_id != bid:
                raise SystemExit(f"{path}: END '{bid}' không khớp BEGIN '{open_id}' — sửa marker rồi chạy lại")
            nl = text.find("\n", pos)
            out[bid] = (open_at, len(text) if nl < 0 else nl + 1)
            open_id = None
    if open_id is not None:
        raise SystemExit(f"{path}: khối '{open_id}' thiếu dòng END — sửa marker rồi chạy lại")
    return out


def _outside(text, blocks):
    """Phần text NGOÀI mọi khối generated."""
    out, at = [], 0
    for s, e in sorted(blocks.values()):
        out.append(text[at:s])
        at = e
    return "".join(out) + text[at:]


def _parse_block(body, kinds):
    """Thân khối → ({name: phần tử (bỏ indent dòng đầu; dòng sau giữ nguyên)}, [tên shared])."""
    entries = {m.group("name"): m.group(0).lstrip(" \t") for m in _elements_re(kinds).finditer(body)}
    refs = [n.strip() for m in _SHARED.finditer(body) for n in m.group(1).split(",") if n.strip()]
    return entries, refs


def _norm(elem):
    return re.sub(r"\s+", " ", elem).strip()


def _render_block(block_id, entries, refs, indent):
    lines = [f"{indent}<!-- BEGIN generated: {block_id} -->"]
    if refs:
        lines.append(f"{indent}<!-- shared: {', '.join(refs)} -->")
    lines += [indent + elem for elem in entries.values()]   # phần tử nhiều dòng: dòng sau đã indent sẵn trong elem
    lines.append(f"{indent}<!-- END generated: {block_id} -->")
    return "\n".join(lines) + "\n"


class ValuesFile:
    """1 file values (strings.xml) trong bộ nhớ. set_block() kiểm + áp (dừng SystemExit nếu lỗi,
    CHƯA ghi đĩa); save() ghi. legacy = "strings" → in ⚠ MIGRATION nếu file CÓ SẴN có comment chứa '--'; None → bỏ qua."""

    def __init__(self, path, header=HEADER_COMMENT, legacy=None, kinds=STRING_KINDS):
        self.path, self.header = path, header
        self.text, self.crlf, self.exists = None, False, os.path.exists(path)
        self.migration = []
        if self.exists:
            raw = open(path, "rb").read()
            self.crlf = b"\r\n" in raw
            self.text = raw.decode("utf-8").replace("\r\n", "\n")
            self.migration = self._legacy(legacy, kinds)
            for m in self.migration:
                print(f"⚠ MIGRATION {path}: {m}")

    def _legacy(self, legacy, kinds):
        """Cảnh báo (không sửa): comment chứa '--' ngoài khối làm XML không hợp lệ (aapt2 lỗi)."""
        if not legacy:
            return []
        outside = _outside(self.text, _blocks(self.text, self.path))
        bad = [c.strip().split("\n")[0][:60] for c in _COMMENT.findall(outside) if "--" in c]
        return [f"{len(bad)} comment chứa '--' (XML KHÔNG hợp lệ): " + "; ".join(repr(b) for b in bad)] if bad else []

    def set_block(self, block_id, entries, kinds=STRING_KINDS, indent="    ", shared=False):
        """Thay khối `block_id` = {name: phần tử XML}; rỗng → xoá khối. Phần tử nhiều dòng (style): dòng đầu KHÔNG
        indent (set_block thêm `indent`), dòng sau indent tuyệt đối sẵn; giá trị string giữ nguyên.
        → số tên khối cần (định nghĩa + shared). Lỗi → SystemExit (nội dung KHÔNG đổi)."""
        if not re.fullmatch(r"\S+", block_id or ""):
            raise SystemExit(f"block id không hợp lệ: {block_id!r}")
        text = self.text
        if text is None:
            if not entries:
                return 0
            text = '<?xml version="1.0" encoding="utf-8"?>\n' + self.header + "<resources>\n</resources>\n"
        blocks = _blocks(text, self.path)
        old_entries = {}
        at = None
        if block_id in blocks:                   # bỏ khối cũ, thay ĐÚNG chỗ cũ (không đảo thứ tự → diff git gọn)
            s, e = blocks[block_id]
            old_entries = _parse_block(text[s:e], kinds)[0]
            text = text[:s] + text[e:]
            at = s
        refs, moves = [], {}
        if not shared:
            dup = sorted(set(entries) & set(_names_re(kinds).findall(text)))
            if dup:
                raise SystemExit(f"{self.path}: key {', '.join(dup)} đã có NGOÀI khối '{block_id}' (viết tay hoặc "
                                 "màn khác) — đổi tên / xoá bản trùng rồi chạy lại")
            own = dict(entries)
        else:
            blocks = _blocks(text, self.path)
            others = {bid: _parse_block(text[s:e], kinds) for bid, (s, e) in blocks.items()}
            dup = sorted(set(entries) & set(_names_re(kinds).findall(_outside(text, blocks))))
            if dup:
                raise SystemExit(f"{self.path}: tên {', '.join(dup)} đã có NGOÀI các khối generated (viết tay / bản "
                                 f"cũ) — xoá bản trùng rồi chạy lại khối '{block_id}'")
            own = {}
            for name, elem in entries.items():
                owner = next((bid for bid, (ent, _) in others.items() if name in ent), None)
                if owner is None:
                    own[name] = elem
                elif _norm(others[owner][0][name]) == _norm(elem):
                    refs.append(name)
                else:
                    raise SystemExit(f"{self.path}: '{name}' của khối '{block_id}' KHÁC định nghĩa ở khối '{owner}' "
                                     "— cùng tên phải cùng giá trị rồi chạy lại")
            for name in old_entries:              # tên bỏ khỏi khối này mà khối khác đang dùng chung → chuyển sang
                if name in own:
                    continue
                user = next((bid for bid, (_, r) in others.items() if name in r), None)
                if user:
                    moves.setdefault(user, {})[name] = old_entries[name]
            for bid, mv in moves.items():         # thay khối nhận (từ cuối file lên → vị trí khối trước không đổi)
                ent, r = others[bid]
                ent.update(mv)
                others[bid] = (ent, [n for n in r if n not in mv])
            for bid in sorted(moves, key=lambda b: -blocks[b][0]):
                s, e = blocks[bid]
                new = _render_block(bid, *others[bid], indent)
                text = text[:s] + new + text[e:]
                if at is not None and s < at:
                    at += len(new) - (e - s)
        if own or refs:
            block = _render_block(block_id, own, refs, indent)
            if at is None:                       # khối mới → thêm trước </resources>
                at = text.rfind("</resources>")
                if at < 0:
                    raise SystemExit(f"{self.path}: không có </resources> — file values không hợp lệ")
            text = text[:at] + block + text[at:]
        self.text = text
        self.moved = {n: bid for bid, mv in moves.items() for n in mv}
        self.shared = refs
        return len(entries)

    def save(self):
        """Ghi file (file mới chưa có khối nào → không tạo). File có sẵn giữ line ending; file mới → mặc định OS."""
        if self.text is None:
            return False
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        nl = ("\r\n" if self.crlf else "\n") if self.exists else None
        with open(self.path, "w", encoding="utf-8", newline=nl) as f:
            f.write(self.text)
        return True


def write_strings_block(path, block_id, strings, indent="    ", dry_run=False):
    """Ghi/ thay khối `block_id` = {key: value} trong `path` (tạo file nếu chưa có). strings rỗng → xoá khối.
    dry_run=True → chỉ kiểm (marker / key trùng), không ghi. → số string của khối."""
    vf = ValuesFile(path)
    n = vf.set_block(block_id, {k: string_element(k, v) for k, v in strings.items()}, indent=indent)
    if not dry_run:
        vf.save()
    return n
