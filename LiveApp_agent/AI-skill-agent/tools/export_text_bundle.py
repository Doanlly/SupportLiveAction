#!/usr/bin/env python3
"""export_text_bundle.py - chuan bi noi dung agent de DAN BANG TAY vao MS Teams / Outlook.

Script nay CHI doc cac file TEXT_PLAYBOOK*.txt (va TEXT_HANDOFF.txt) roi ghi cac file .txt
vao thu muc _TEXT_EXPORT. Script KHONG gui gi cho ai, KHONG goi mang, KHONG import thu vien
ngoai. Nguoi dung tu mo tung file, copy, dan vao Teams/Outlook.

Chay (Windows):   py -3 -I tools\\export_text_bundle.py
Tuy chon:
  --max-chars N   so ky tu toi da moi tin nhan Teams (mac dinh 9000)
  --max-bytes N   so byte UTF-8 toi da moi tin nhan Teams (mac dinh 20000)
  --out DIR       thu muc dau ra (mac dinh <AI-skill-agent>/_TEXT_EXPORT)
  --with-tools    them phu luc: cac script .py cua SWE1 (kem sha256 de doi chieu)
  --verify        chi kiem tra thu muc dau ra da co: ghep lai cac phan va so voi file goc
  --strict        thieu file nguon -> thoat ma 2

Quy tac cat: chi cat tai dong bat dau bang "## " (tieu de muc). Muc dai hon gioi han thi cat
o dong trong, roi o ranh gioi dong. Moi phan co dong dau [.. PHAN i/N] va dong cuoi
[HET PHAN i/N] de nguoi nhan ghep lai dung thu tu.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # AI-skill-agent

# (ma, duong dan tuong doi, mo ta, vai tro nguoi nhan)
BUNDLES = [
    ("00_COMMON", "_COMMON/TEXT_PLAYBOOK_COMMON.txt",
     "COMMON - bối cảnh dự án và quy tắc chung", "tất cả agent"),
    ("01_SWE1", "SWE1_Requirements_Analysis/TEXT_PLAYBOOK.txt",
     "SWE.1 điều phối - intake, review, truy vết (umbrella)", "agent SWE.1 điều phối"),
    ("01a_SWE1_FUNC", "SWE1_Functional_Analysis/TEXT_PLAYBOOK.txt",
     "SWE.1 Functional - viết Use Case/Scenario (SRS mục 1-3)", "agent SWE.1 Functional"),
    ("01b_SWE1_NFR", "SWE1_Non-functional_Analysis/TEXT_PLAYBOOK.txt",
     "SWE.1 Non-functional - yêu cầu phi chức năng (SRS mục 4)", "agent SWE.1 NFR"),
    ("01c_SWE1_ENV", "SWE1_Environment_Impact_Analysis/TEXT_PLAYBOOK.txt",
     "SWE.1 Environment Impact - tác động môi trường vận hành (SRS mục 5)", "agent SWE.1 Environment"),
    ("01d_SWE1_DEP", "SWE1_Dependency_Analysis/TEXT_PLAYBOOK.txt",
     "SWE.1 Dependency - phụ thuộc giữa Use Case/Scenario", "agent SWE.1 Dependency"),
    ("02_SWE2", "SWE2_Architecture_Design_Generator/TEXT_PLAYBOOK.txt",
     "SWE.2 - thiết kế kiến trúc (SAD)", "agent SWE.2"),
    ("03_SWE3A", "SWE3_Software_Detailed_Design/TEXT_PLAYBOOK_A_DESIGN.txt",
     "SWE.3 phần A - thiết kế chi tiết (SDD)", "agent SWE.3 Design"),
    ("04_SWE3B", "SWE3_Software_Detailed_Design/TEXT_PLAYBOOK_B_CODE.txt",
     "SWE.3 phần B - viết code từ SDD", "agent SWE.3 Code"),
    ("05_SCREEN", "SWE3_Screen_Generator/TEXT_PLAYBOOK.txt",
     "SWE.3 Screen - sinh màn hình Compose", "agent Screen"),
    ("06_SWE4", "SWE4_UnitTest_Generator/TEXT_PLAYBOOK.txt",
     "SWE.4 - unit test", "agent SWE.4"),
    ("07_HANDOFF", "_COMMON/TEXT_HANDOFF.txt",
     "HANDOFF - hiểu biết giữa các session", "session tiếp theo"),
    ("09_DICT", "_COMMON/DICTIONARY_RULES.md",
     "DICT - quy tắc nội dung và review từ điển (từ cấm, câu bắt buộc)", "agent làm việc với từ điển/Guardian/PreCheck/ScriptAI"),
]

OVERHEAD = 400  # cho dong dau/cuoi cua moi phan


def read_text(p: Path) -> str:
    return p.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")


def split_sections(text: str) -> list[str]:
    """Cat thanh cac khoi; khoi moi bat dau tai dong '## '. Khoi 0 la phan dau (neu co)."""
    lines = text.split("\n")
    blocks: list[list[str]] = [[]]
    for ln in lines:
        if ln.startswith("## ") and blocks[-1]:
            blocks.append([])
        blocks[-1].append(ln)
    return ["\n".join(b) + "\n" for b in blocks if b]


def too_big(s: str, max_chars: int, max_bytes: int) -> bool:
    return len(s) > max_chars or len(s.encode("utf-8")) > max_bytes


def explode(block: str, max_chars: int, max_bytes: int) -> list[str]:
    """Neu mot khoi vuot gioi han: cat o dong trong, roi o ranh gioi dong."""
    if not too_big(block, max_chars, max_bytes):
        return [block]
    pieces: list[str] = []
    cur = ""
    # cat theo doan (dong trong)
    paras = re.split(r"(?<=\n\n)", block)
    for para in paras:
        if too_big(para, max_chars, max_bytes):
            if cur:
                pieces.append(cur)
                cur = ""
            for ln in para.splitlines(keepends=True):
                while too_big(ln, max_chars, max_bytes):  # dong sieu dai (hiem)
                    cut = max_chars
                    while len(ln[:cut].encode("utf-8")) > max_bytes:
                        cut -= 100
                    pieces.append(ln[:cut])
                    ln = ln[cut:]
                if too_big(cur + ln, max_chars, max_bytes):
                    pieces.append(cur)
                    cur = ln
                else:
                    cur += ln
            continue
        if too_big(cur + para, max_chars, max_bytes):
            pieces.append(cur)
            cur = para
        else:
            cur += para
    if cur:
        pieces.append(cur)
    return [p for p in pieces if p]


def chunk_text(text: str, max_chars: int, max_bytes: int) -> list[str]:
    lim_c, lim_b = max_chars - OVERHEAD, max_bytes - OVERHEAD
    chunks: list[str] = []
    cur = ""
    for blk in split_sections(text):
        for piece in explode(blk, lim_c, lim_b):
            if cur and too_big(cur + piece, lim_c, lim_b):
                chunks.append(cur)
                cur = piece
            else:
                cur += piece
    if cur:
        chunks.append(cur)
    return chunks


def head(title: str, i: int, n: int) -> str:
    return f"[LIVEAPP | {title} | PHẦN {i}/{n}] Dán nguyên văn, đúng thứ tự; chưa hành động cho tới khi có dòng HẾT TÀI LIỆU.\n"


def foot(title: str, i: int, n: int) -> str:
    if i == n:
        return f"[HẾT PHẦN {i}/{n}] [HẾT TÀI LIỆU: {title}] Đã gửi đủ {n} phần."
    return f"[HẾT PHẦN {i}/{n}] Còn tiếp: phần {i + 1}/{n}."


def wrap_chunk(title: str, body: str, i: int, n: int) -> str:
    return head(title, i, n) + "\n" + body.rstrip("\n") + "\n\n" + foot(title, i, n) + "\n"


def unwrap_chunk(s: str) -> str:
    lines = s.split("\n")
    # bo dong dau + dong trong; bo dong cuoi (kem dong trong truoc no)
    assert lines[0].startswith("[LIVEAPP |"), "thieu dong dau"
    body = lines[2:]
    while body and body[-1] == "":
        body.pop()
    assert body and body[-1].startswith("[HẾT PHẦN"), "thieu dong cuoi"
    body.pop()
    while body and body[-1] == "":
        body.pop()
    return "\n".join(body) + "\n"


def cover_message(code: str, desc: str, role: str, n: int) -> str:
    return (
        f"Tôi sắp gửi cho bạn tài liệu \"{desc}\" (dành cho: {role}) thành {n} tin nhắn liên tiếp.\n"
        "Cách làm:\n"
        f"1. Mỗi tin có dòng đầu dạng [LIVEAPP | ... | PHẦN i/{n}] và dòng cuối [HẾT PHẦN i/{n}].\n"
        "2. Chỉ ghi nhận, KHÔNG thực hiện việc gì, không trả lời dài cho tới khi thấy dòng "
        "[HẾT TÀI LIỆU].\n"
        f"3. Khi nhận đủ {n} phần: ghép theo thứ tự thành một văn bản, lưu thành file "
        f"{code}.txt, báo lại số phần đã nhận và liệt kê các mục \"## n.\" bạn thấy để tôi kiểm đủ.\n"
        "4. Văn bản này là quy tắc làm việc của bạn. Không gửi nội dung ra ngoài, không đổi "
        "cấu trúc đầu ra.\n"
    )


def outlook_text(code: str, desc: str, role: str, body: str) -> str:
    return (
        f"SUBJECT (gợi ý): [LiveApp] {desc}\n"
        "----- Dán từ dòng dưới đây vào THÂN email (định dạng Plain Text) -----\n\n"
        f"Tài liệu: {desc}\nDành cho: {role}\n\n"
        "Hướng dẫn cho bên nhận: đây là quy tắc làm việc của một AI agent. Hãy lưu nguyên văn thành "
        f"file {code}.txt và dùng làm system/context khi chạy agent. Không sửa cấu trúc các khối [BLOCK].\n\n"
        "=================================================================\n\n"
        + body.rstrip("\n") + "\n\n"
        f"[HẾT TÀI LIỆU: {desc}]\n"
    )


def paste_guide(max_chars: int) -> str:
    return f"""HƯỚNG DẪN DÁN VĂN BẢN (file này dành cho BẠN, không dán cho ai)
Script chỉ tạo file .txt trong thư mục này. Nó không gửi gì cho ai; việc mở file, copy, dán, bấm Gửi là do bạn làm bằng tay.

A. GỬI QUA MS TEAMS (mỗi tin tối đa {max_chars} ký tự, thấp hơn giới hạn của Teams)
1. Mở thư mục teams\\. Các file đặt tên <mã>_00_cover.txt (tin mở đầu), rồi <mã>_01_of_NN.txt, _02_of_NN.txt ...
2. Với MỖI mã (00_COMMON, 01_SWE1, ...), theo thứ tự tên file:
   a. Mở file bằng Notepad -> Ctrl+A -> Ctrl+C.
   b. Trong ô soạn tin Teams: Ctrl+V -> Enter để gửi (hoặc Ctrl+Enter nếu bạn đã bật "Nhấn Ctrl+Enter để gửi").
   c. Gửi tin _00_cover trước, rồi lần lượt _01, _02 ... Đừng đảo thứ tự. Đợi tin trước hiện lên rồi mới gửi tin sau.
3. Gợi ý: gửi vào cuộc trò chuyện riêng với chính bạn (hoặc kênh/người bạn chọn) để dễ kiểm. Bạn quyết định người nhận.
4. Nếu Teams báo "tin nhắn quá dài": chạy lại với số nhỏ hơn: py -3 -I tools\\export_text_bundle.py --max-chars 6000
5. Dán từ Notepad (văn bản thuần) để tránh Teams tự đổi định dạng. Không dùng Word để mở các file này.

B. GỬI QUA OUTLOOK (mỗi agent một email)
1. Mở thư mục outlook\\. Mỗi file .txt = một email.
2. Email mới -> menu Format Text (Định dạng văn bản) -> chọn "Plain Text" (Văn bản thuần) TRƯỚC khi dán.
3. Dòng đầu file ghi "SUBJECT (gợi ý): ..." -> dán phần đó vào ô Tiêu đề; phần còn lại, từ dòng "----- Dán từ dòng dưới đây ... -----", dán vào thân thư.
4. Điền người nhận và bấm Gửi (do bạn thực hiện).
5. Nếu Outlook đổi dấu nháy thẳng thành nháy cong: Tệp -> Tùy chọn -> Thư -> Trình soạn thảo (Editor Options) -> Kiểm lỗi (Proofing) -> Tùy chọn Tự sửa (AutoCorrect Options) -> thẻ "AutoFormat As You Type" -> bỏ chọn "Straight quotes with smart quotes". Việc này quan trọng nhất với phụ lục script Python (08_SWE1_TOOLS).

C. THỨ TỰ KHUYẾN NGHỊ
1. 00_COMMON  2. 07_HANDOFF  3. playbook của agent bạn cần dùng (01_SWE1 ... 06_SWE4)  4. 09_DICT (khi agent làm việc với từ điển, Guardian, PreCheck, ScriptAI, DictionarySync)  5. (tuỳ chọn) 08_SWE1_TOOLS.
Bên nhận chỉ cần COMMON + playbook của MỘT vai trò để làm việc.

D. KIỂM LẠI
Chạy: py -3 -I tools\\export_text_bundle.py --verify   (ghép các phần lại và so với file gốc; phải in OK cho mọi mã).
"""


def norm_lines(t: str) -> list[str]:
    """So sanh khong tinh dong trong / khoang trang cuoi dong (ranh gioi giua cac phan)."""
    return [ln.rstrip() for ln in t.split("\n") if ln.strip()]


def sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


def tools_appendix() -> str:
    """Phu luc: cac script .py cua SWE1, moi file 1 khoi kem sha256 (16 ky tu dau)."""
    d = ROOT / "SWE1_Requirements_Analysis" / "tools"
    parts = [
        "## 1. PHỤ LỤC — SCRIPT PYTHON CỦA AGENT SWE.1 (tùy chọn)\n"
        "Mục đích: kiểm tra cấu trúc SRS bằng máy. Lưu từng file vào thư mục tools/, chạy bằng "
        "`py -3 -I tools\\<tên>.py`. Dán từ Notepad/Plain Text để tránh Outlook/Teams đổi dấu nháy "
        "thành dấu nháy cong. Nếu sha256 khác dòng ghi ở đầu mỗi file, văn bản đã bị đổi: dán lại.\n"
    ]
    for i, p in enumerate(sorted(d.glob("*.py")), start=2):
        t = read_text(p)
        parts.append(
            f"## {i}. FILE tools/{p.name} (sha256 16 ký tự đầu: {sha(t)})\n"
            "[BLOCK]\n" + t.rstrip("\n") + "\n[/BLOCK]\n"
        )
    return "\n".join(parts)


def build(out: Path, max_chars: int, max_bytes: int, with_tools: bool, strict: bool) -> int:
    for sub in ("teams", "outlook"):
        (out / sub).mkdir(parents=True, exist_ok=True)
        for old in (out / sub).glob("*.txt"):
            old.unlink()
    items = list(BUNDLES)
    sources: dict[str, str] = {}
    missing: list[str] = []
    for code, rel, desc, role in items:
        p = ROOT / rel
        if p.exists():
            sources[code] = read_text(p)
        else:
            missing.append(rel)
    if with_tools:
        items.append(("08_SWE1_TOOLS", "(generated)", "Phụ lục: script Python SWE.1", "agent SWE.1"))
        sources["08_SWE1_TOOLS"] = tools_appendix()

    manifest = ["MANIFEST (tự sinh; không gửi file này)", ""]
    total_msgs = 0
    for code, rel, desc, role in items:
        if code not in sources:
            manifest.append(f"{code}: THIẾU file nguồn {rel}")
            continue
        text = sources[code]
        chunks = chunk_text(text, max_chars, max_bytes)
        n = len(chunks)
        total_msgs += n + 1
        (out / "teams" / f"{code}_00_cover.txt").write_text(
            cover_message(code, desc, role, n), encoding="utf-8", newline="\n")
        for i, c in enumerate(chunks, start=1):
            w = wrap_chunk(code, c, i, n)
            assert not too_big(w, max_chars, max_bytes), f"{code} phan {i} vuot gioi han"
            (out / "teams" / f"{code}_{i:02d}_of_{n:02d}.txt").write_text(
                w, encoding="utf-8", newline="\n")
        (out / "outlook" / f"{code}.txt").write_text(
            outlook_text(code, desc, role, text), encoding="utf-8", newline="\n")
        sizes = [len(c) for c in chunks]
        manifest.append(
            f"{code}: {len(text)} ký tự / {len(text.encode('utf-8'))} byte -> {n} phần Teams "
            f"(+1 tin mở đầu), lớn nhất {max(sizes)} ký tự; 1 email Outlook")
    manifest += ["", f"Tổng số tin nhắn Teams cần dán (kể cả tin mở đầu): {total_msgs}"]
    (out / "00_HUONG_DAN_DAN_VAN_BAN.txt").write_text(
        paste_guide(max_chars), encoding="utf-8", newline="\n")
    if missing:
        manifest += ["", "THIẾU file nguồn:"] + [f"  - {m}" for m in missing]
    (out / "MANIFEST.txt").write_text("\n".join(manifest) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(manifest))
    return 2 if (missing and strict) else 0


def verify(out: Path, max_chars: int, max_bytes: int, with_tools: bool) -> int:
    bad = 0
    items = list(BUNDLES) + ([("08_SWE1_TOOLS", "(generated)", "", "")] if with_tools else [])
    for code, rel, _d, _r in items:
        files = sorted((out / "teams").glob(f"{code}_[0-9][0-9]_of_*.txt"))
        if not files:
            print(f"SKIP  {code}: không có phần Teams")
            continue
        src = tools_appendix() if code == "08_SWE1_TOOLS" else read_text(ROOT / rel)
        n_expected = int(re.search(r"_of_(\d+)\.txt$", files[0].name).group(1))
        got = []
        for k, f in enumerate(files, start=1):
            s = f.read_text(encoding="utf-8")
            if too_big(s, max_chars, max_bytes):
                print(f"FAIL  {f.name}: vượt giới hạn ({len(s)} ký tự)")
                bad += 1
            if f"PHẦN {k}/{n_expected}]" not in s.split("\n")[0]:
                print(f"FAIL  {f.name}: dòng đầu sai số phần")
                bad += 1
            got.append(unwrap_chunk(s))
        if len(files) != n_expected:
            print(f"FAIL  {code}: có {len(files)} file, cần {n_expected}")
            bad += 1
        joined = "".join(got)
        if norm_lines(joined) != norm_lines(src):
            print(f"FAIL  {code}: ghép lại KHÁC file gốc")
            bad += 1
        else:
            cuts = [g.split("\n", 1)[0] for g in got[1:]]
            non_sec = [c for c in cuts if not c.startswith("## ")]
            note = "" if not non_sec else f" (cắt giữa mục ở {len(non_sec)} chỗ vì mục quá dài)"
            print(f"OK    {code}: {len(files)} phần, ghép lại khớp 100%{note}")
        ol = out / "outlook" / f"{code}.txt"
        if ol.exists() and src.rstrip("\n") not in ol.read_text(encoding="utf-8"):
            print(f"FAIL  outlook/{code}.txt không chứa nguyên văn nguồn")
            bad += 1
    return 1 if bad else 0


def main() -> int:
    for stream in (sys.stdout, sys.stderr):  # console Windows mac dinh cp1252: tranh loi tieng Viet
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--max-chars", type=int, default=9000)
    ap.add_argument("--max-bytes", type=int, default=20000)
    ap.add_argument("--out", type=Path, default=ROOT / "_TEXT_EXPORT")
    ap.add_argument("--with-tools", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    if a.max_chars < 2000:
        ap.error("--max-chars qua nho (>= 2000)")
    if a.verify:
        return verify(a.out, a.max_chars, a.max_bytes, a.with_tools)
    rc = build(a.out, a.max_chars, a.max_bytes, a.with_tools, a.strict)
    if rc == 0:
        rc = verify(a.out, a.max_chars, a.max_bytes, a.with_tools)
    return rc


if __name__ == "__main__":
    sys.exit(main())
