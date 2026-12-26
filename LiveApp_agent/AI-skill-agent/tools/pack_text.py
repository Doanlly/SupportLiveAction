#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pack_text.py - dong goi TOAN BO thu muc agent thanh cac tin nhan VAN BAN de chu du an tu copy-dan
vao MS Teams / Outlook. Ben nhan khoi phuc nguyen ven cay thu muc bang restore_text.ps1 / restore_text.py.

Moi goi = mot thu muc agent (+ cac tep dung chung) -> nen gzip lien khoi (dinh dang LPK2: manifest + du lieu
cac tep) -> base64 -> chia thanh cac "phan" co danh so, moi phan co sha256 rieng; ca goi co sha256 tong;
moi tep co sha256 trong manifest.

Script CHI ghi file .txt vao thu muc _PACK_EXPORT. Khong dung mang, khong gui gi cho ai.
Khong dong goi: git_sw12.txt (chua dia chi may chu noi bo), _TEXT_EXPORT, _PACK_EXPORT, __pycache__, *.pyc.

Dung (tu thu muc AI-skill-agent):
  py -3 -I tools\\pack_text.py                       dong goi moi goi
  py -3 -I tools\\pack_text.py --only PK02_SWE2      chi mot (hoac nhieu) goi: --only A --only B
  py -3 -I tools\\pack_text.py --verify              dong goi roi khoi phuc thu vao thu muc tam va doi chieu tung tep
  Tuy chon: --max-chars 9000 (moi tin Teams chat)  --outlook-chars 60000 (moi thu Outlook)  --out DIR  --no-source
  Kenh Teams (channel, ~80 KB/bai): --max-chars 50000
"""
import argparse
import base64
import gzip
import hashlib
import importlib.util
import os
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # AI-skill-agent
LIVEAPP = ROOT.parent                                    # C:\AZ_Project\LiveApp
TOOLS = ROOT / "tools"
SRS_NAME = "Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md"
SKIP_DIRS = {"_TEXT_EXPORT", "_PACK_EXPORT", "_PACK_SWE1_EXPORT", "_PACK_SWE2_EXPORT", "__pycache__", ".git", "_parts", "_tmp", "build", ".gradle", ".kotlin", ".idea"}
SKIP_FILES = {"git_sw12.txt", "local.properties"}
LINE = 76

# (ma goi, mo ta, [duong dan tuong doi so voi AI-skill-agent], kem SESSION_HANDOFF.md, kem tai lieu nguon)
PACKS = [
    ("PK00_COMMON", "Chung: quy tắc dùng chung, README, công cụ, handoff", ["_COMMON", "README.md", "tools"], True, False),
    ("PK01_SWE1", "SWE.1 điều phối (intake, review, truy vết)", ["SWE1_Requirements_Analysis"], False, False),
    ("PK01a_FUNC", "SWE.1 Functional (SRS mục 1-3)", ["SWE1_Functional_Analysis"], False, False),
    ("PK01b_NFR", "SWE.1 Non-functional (SRS mục 4)", ["SWE1_Non-functional_Analysis"], False, False),
    ("PK01c_ENV", "SWE.1 Environment Impact (SRS mục 5)", ["SWE1_Environment_Impact_Analysis"], False, False),
    ("PK01d_DEP", "SWE.1 Dependency", ["SWE1_Dependency_Analysis"], False, False),
    ("PK02_SWE2", "SWE.2 thiết kế kiến trúc (SAD)", ["SWE2_Architecture_Design_Generator"], False, False),
    ("PK03_SWE3", "SWE.3 thiết kế chi tiết + code (SDD)", ["SWE3_Software_Detailed_Design"], False, False),
    ("PK05_SCREEN", "SWE.3 Screen (màn hình Compose)", ["SWE3_Screen_Generator"], False, False),
    ("PK06_SWE4", "SWE.4 unit test", ["SWE4_UnitTest_Generator"], False, False),
    ("PK10_SOURCE", "Tài liệu nguồn: Đặc tả yêu cầu phần mềm v1.0", [], False, True),
]

# Đầu ra SWE.1 do agent sinh (nằm ngoài AI-skill-agent: tiền tố "../" = tính từ C:\AZ_Project\LiveApp).
# Khôi phục vào --dest sẽ ra docs/... Tách NHỎ: mỗi Function một gói + một gói siêu dữ liệu (META).
FUNCS = [
    ("F01", "AccountPrivacy"), ("F02", "SessionSetup"), ("F03", "ScriptAI"), ("F04", "PreCheck"),
    ("F05", "TextMatcher"), ("F06", "TimelinePlanner"), ("F07", "LiveTeleprompter"), ("F08", "LiveGuardian"),
    ("F09", "LiveDirectorClock"), ("F10", "LiveSessionLifecycle"), ("F11", "PostLiveReport"),
    ("F12", "DictionarySync"), ("F13", "BillingEntitlement"), ("F14", "AppSettings"),
]


def swe1_packs():
    """Sinh danh sach goi cho dau ra SWE.1: PK20_SWE1_META + PK21..PK34_Fnn_<Function> (chi nhung goi co tep SRS)."""
    docs = LIVEAPP / "docs" / "SWE.1"
    packs = []
    if not docs.is_dir():
        return packs
    # META: _work, QA (khong gom _parts: tung phan QA nam trong goi cua Function tuong ung), cac tep .md/.txt/.json o goc SWE.1
    # (khong phai SRS cua Function), va moi tep o docs/REVIEW khong thuoc Function nao.
    meta = ["../docs/SWE.1/_work", "../docs/SWE.1/QA"]
    for f in sorted(docs.iterdir()):
        if f.is_file() and not f.name.endswith("_SRS.md"):
            meta.append("../docs/SWE.1/" + f.name)
    packs.append(("PK20_SWE1_META", "SWE.1 siêu dữ liệu: registry, QA Log, truy vết, trạng thái, báo cáo Dependency", meta, False, False))
    for i, (fid, name) in enumerate(FUNCS, 1):
        srs = docs / f"LD_SWE1_{name}_SRS.md"
        if not srs.exists():
            continue
        files = [f"../docs/SWE.1/{srs.name}"]
        qa = docs / "QA" / "_parts" / f"{name}_QA.md"
        if qa.exists():
            files.append(f"../docs/SWE.1/QA/_parts/{qa.name}")
        files.append(f"../docs/REVIEW/LD_SWE1_{name}_SRS_Review_*.md")   # glob: co the khong co tep nao
        packs.append((f"PK{20 + i}_{fid}_{name}", f"SWE.1 {fid} {name}: SRS + QA + review", files, False, False))
    return packs


def swe2_packs():
    """Sinh danh sach goi cho dau ra SWE.2: PK40_SWE2_META + PK41..PK54_Fnn_<Function> (chi nhung goi co tep SAD)."""
    docs = LIVEAPP / "docs" / "SWE.2"
    packs = []
    if not docs.is_dir():
        return packs
    # META: _work (registry, shared_ports, brief, ...), QA dung chung (SharedPorts + nhat ky gop neu co), cac tep .md o goc SWE.2
    # (khong phai SAD cua Function). QA cua tung Function nam trong goi cua Function do.
    meta = ["../docs/SWE.2/_work", "../docs/SWE.2/QA/SharedPorts_QA_Log.md", "../docs/SWE.2/QA/LD_SWE2_QA_Log.md"]
    for f in sorted(docs.iterdir()):
        if f.is_file() and not f.name.startswith("LD_SWE2_SAD_"):
            meta.append("../docs/SWE.2/" + f.name)
    packs.append(("PK40_SWE2_META", "SWE.2 siêu dữ liệu: registry, cổng chung, brief, QA Log gộp, trạng thái", meta, False, False))
    for i, (fid, name) in enumerate(FUNCS, 1):
        sad = docs / f"LD_SWE2_SAD_{name}.md"
        if not sad.exists():
            continue
        files = [f"../docs/SWE.2/{sad.name}", f"../docs/SWE.2/QA/{name}_QA_Log.md",
                 f"../docs/SWE.2/QA/fix_logs/{name}_FIX_LOG.md"]   # FIX_LOG: co the chua co
        packs.append((f"PK{40 + i}_{fid}_{name}", f"SWE.2 {fid} {name}: SAD + QA Log + FIX_LOG", files, False, False))
    # Bao cao review (tuy chon gui): chi bao cao cuoi, khong kem thu muc nhap cua review (rat lon).
    packs.append(("PK60_SWE2_REVIEW", "SWE.2 báo cáo review SAD (static + dynamic), tùy chọn",
                  ["../docs/REVIEW/LD_SWE2_SAD_*_review_*.md"], False, False))
    return packs


def swe3_packs():
    """Dau ra SWE.3: PK70 ma nguon (src/), PK71 thiet ke + review module + ban xem thu (chi khi da co src/)."""
    src = LIVEAPP / "src"
    if not src.is_dir():
        return []
    mods = sorted(p.name for p in src.iterdir() if p.is_dir() and p.name not in SKIP_DIRS)
    return [("PK70_SWE3_SRC", "SWE.3 mã nguồn Kotlin và test", ["../src"], False, False),
            ("PK71_SWE3_DOCS", "SWE.3 thiết kế chi tiết, review, bản xem thử",
             ["../docs/SWE.3", "../docs/ROADMAP.md", "../docs/REVIEW/code", "../docs/guides"] + [f"../docs/REVIEW/{m}_*.md" for m in mods], False, False)]


PACKS = PACKS + swe1_packs() + swe2_packs() + swe3_packs()


def sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def base_of(rel):
    """Tra ve (thu muc goc, duong dan con). Tien to '../' = tinh tu C:\\AZ_Project\\LiveApp thay vi AI-skill-agent."""
    return (LIVEAPP, rel[3:]) if rel.startswith("../") else (ROOT, rel)


def iter_files(rel):
    base, sub = base_of(rel)
    if "*" in sub:                      # glob (vd. ../docs/REVIEW/LD_SWE1_X_SRS_Review_*.md); khong khop = khong co tep
        for g in sorted(base.glob(sub)):
            if g.is_file() and g.name not in SKIP_FILES:
                yield g
        return
    p = base / sub
    if p.is_file():
        if p.name not in SKIP_FILES:
            yield p
        return
    for dp, dn, fn in os.walk(p):
        dn[:] = sorted(d for d in dn if d not in SKIP_DIRS)
        for f in sorted(fn):
            if f in SKIP_FILES or f.endswith(".pyc"):
                continue
            yield Path(dp) / f


def collect_entries(code, dirs, with_handoff, with_source, no_source):
    """Tra ve list (arcname, Path)."""
    out = []
    for rel in dirs:
        base, _ = base_of(rel)
        for f in iter_files(rel):
            arc = ("AI-skill-agent/" + f.relative_to(ROOT).as_posix()) if base is ROOT else f.relative_to(LIVEAPP).as_posix()
            out.append((arc, f))
    if with_handoff:
        h = LIVEAPP / "SESSION_HANDOFF.md"
        if h.exists():
            out.append(("SESSION_HANDOFF.md", h))
    if with_source and not no_source:
        s = LIVEAPP / SRS_NAME
        if s.exists():
            out.append((SRS_NAME, s))
        else:
            print(f"  [canh bao] khong thay tai lieu nguon: {s}")
    out.sort(key=lambda x: x[0])
    return out


def build_archive(code, entries):
    """Dinh dang LPK2 = gzip( manifest + du lieu cac tep noi tiep nhau ). Nen lien khoi nen nho hon zip tung tep."""
    items = [(name, path.read_bytes()) for name, path in entries]
    rest = (f"pack: {code}\ncreated: {date.today().isoformat()}\nfiles: {len(items)}\n"
            + "".join(f"{sha256_hex(d)} {len(d)} {n}\n" for n, d in items)).encode("utf-8")
    first = len("LPK2 manifest_bytes=0000000000\n")
    n = first + len(rest)
    manifest = f"LPK2 manifest_bytes={n:010d}\n".encode("ascii") + rest
    assert len(manifest) == n
    whole = manifest + b"".join(d for _, d in items)
    raw = sum(len(d) for _, d in items)
    return gzip.compress(whole, 9, mtime=0), raw, len(items)


def make_parts(code, zbytes, max_chars):
    b64 = base64.b64encode(zbytes).decode("ascii")
    lines = [b64[i:i + LINE] for i in range(0, len(b64), LINE)]
    groups, cur, n = [], [], 0
    for ln in lines:
        if cur and n + len(ln) + 1 > max_chars:
            groups.append(cur)
            cur, n = [], 0
        cur.append(ln)
        n += len(ln) + 1
    if cur:
        groups.append(cur)
    total = len(groups)
    w = max(2, len(str(total)))
    sha = sha256_hex(zbytes)
    parts = []
    for i, g in enumerate(groups, 1):
        payload = "".join(g)
        h = hashlib.sha256(payload.encode("ascii")).hexdigest()[:8]
        tag = f"{code} {i:0{w}d}/{total:0{w}d}"
        parts.append(f"[LIVEAPP-PACK {tag}]\nsz={len(zbytes)} h={h}\nsha={sha}\n" + "\n".join(g) + f"\n[END {tag}]\n")
    return parts


def cover_text(code, desc, nfiles, raw, zlen, nparts, sha):
    return (
        f"[LIVEAPP-PACK {code} INFO]\n"
        f"Gói: {desc}\n"
        f"Nội dung: {nfiles} tệp, {raw // 1024} KB gốc (nén còn {zlen // 1024} KB).\n"
        f"Gồm {nparts} tin nhắn đánh số 01/{nparts:02d} .. {nparts:02d}/{nparts:02d}. Mỗi tin là một khối base64 (dữ liệu nén, không đọc được bằng mắt).\n"
        f"sha256 cả gói (để đối chiếu): {sha}\n\n"
        "CÁCH KHÔI PHỤC (bên nhận):\n"
        "1. Lưu NGUYÊN VĂN tất cả tin của gói này vào một hoặc nhiều file .txt (thứ tự không quan trọng; dòng tên người gửi/giờ của Teams xen giữa cũng không sao).\n"
        "2. Chạy một trong hai lệnh (cần script khôi phục: xem tin BOOTSTRAP gửi kèm):\n"
        "   PowerShell: powershell -NoProfile -ExecutionPolicy Bypass -File .\\restore_text.ps1 pack.txt -Dest C:\\AZ_Project\\LiveApp\n"
        "   Python:     py -3 restore_text.py pack.txt --dest C:\\AZ_Project\\LiveApp\n"
        "3. Script báo phần nào thiếu hoặc sai hash; chỉ cần gửi lại đúng phần đó rồi chạy lại.\n"
        "Không sửa, không cắt, không xuống dòng lại nội dung các tin.\n"
        f"[HẾT INFO {code}]\n"
    )


def bootstrap_texts():
    """Hai tin rieng (moi tin < 9000 ky tu): CACH PowerShell va CACH Python. Nguoi nhan chi can mot."""
    ps = (TOOLS / "restore_text.ps1").read_bytes()
    py = (TOOLS / "restore_text.py").read_bytes()
    ps_b64 = base64.b64encode(gzip.compress(ps, 9, mtime=0)).decode("ascii")
    py_b64 = base64.b64encode(gzip.compress(py, 9, mtime=0)).decode("ascii")
    ps_line = ("$b=[Convert]::FromBase64String('" + ps_b64 + "');"
               "$m=New-Object IO.MemoryStream(,$b);"
               "$g=New-Object IO.Compression.GZipStream($m,[IO.Compression.CompressionMode]::Decompress);"
               "$o=New-Object IO.MemoryStream;$g.CopyTo($o);"
               "[IO.File]::WriteAllBytes(\"$PWD\\restore_text.ps1\",$o.ToArray())")
    py_line = ("py -3 -c \"import base64,gzip;open('restore_text.py','wb').write(gzip.decompress(base64.b64decode('"
               + py_b64 + "')))\"")
    warn = ("Nếu dòng lệnh bị ngắt/đổi dấu nháy khi dán (hay gặp ở Outlook): dùng Teams cho tin này, "
            "hoặc tắt Straight quotes -> smart quotes của Outlook (xem hướng dẫn).\n")
    ps_text = (
        "[LIVEAPP-PACK BOOTSTRAP-PS INFO]\n"
        "Tin này giúp bên nhận TẠO script khôi phục bằng PowerShell (Windows, không cần cài gì). Chỉ cần làm một lần. "
        "(Muốn dùng Python thay vì PowerShell thì bỏ qua tin này, dùng tin BOOTSTRAP-PY.)\n"
        "Mở PowerShell, cd tới thư mục muốn đặt script, dán NGUYÊN MỘT DÒNG dưới đây rồi Enter:\n\n"
        + ps_line + "\n\n"
        "Sau đó kiểm: (Get-FileHash .\\restore_text.ps1 -Algorithm SHA256).Hash.ToLower()  phải bằng:\n"
        + sha256_hex(ps) + "\n\n" + warn +
        "[HẾT INFO BOOTSTRAP-PS]\n"
    )
    py_text = (
        "[LIVEAPP-PACK BOOTSTRAP-PY INFO]\n"
        "Tin này giúp bên nhận TẠO script khôi phục bằng Python 3 (Windows/macOS/Linux). Chỉ cần làm một lần. "
        "(Đã dùng tin BOOTSTRAP-PS rồi thì bỏ qua tin này.)\n"
        "Mở terminal, cd tới thư mục muốn đặt script, dán NGUYÊN MỘT DÒNG dưới đây rồi Enter "
        "(trên macOS/Linux đổi 'py -3' thành 'python3'):\n\n"
        + py_line + "\n\n"
        "Sau đó kiểm: sha256 của restore_text.py phải bằng:\n"
        + sha256_hex(py) + "\n\n" + warn +
        "[HẾT INFO BOOTSTRAP-PY]\n"
    )
    return {"PS": ps_text, "PY": py_text}, ps, py


GUIDE = """HƯỚNG DẪN GỬI VÀ NHẬN GÓI VĂN BẢN (LIVEAPP-PACK)
Thư mục này do tools\\pack_text.py tạo. Script KHÔNG gửi gì cho ai: nó chỉ ghi file .txt; việc mở file, copy, dán, bấm Gửi là do bạn làm bằng tay.

1. CHỌN LỚP GỬI
Lớp 1 - Bản đọc được (thư mục _TEXT_EXPORT, tool export_text_bundle.py): các PLAYBOOK rút gọn, đọc được bằng mắt; dán thẳng làm system prompt cho một AI chat (kể cả app AI trên điện thoại). KHÔNG có đủ file (không có script, template, mẫu của từng agent).
Lớp 2 - Gói đầy đủ (thư mục này): toàn bộ file của từng agent, mã hóa thành văn bản (base64). Bên nhận chạy script khôi phục để dựng lại ĐÚNG cây thư mục (từng byte, có kiểm tra sha256). Chỉ dùng được khi bên nhận chạy được PowerShell hoặc Python (máy tính, Claude Code). Chat AI thuần không chạy được lệnh nên không đọc được lớp 2: dùng lớp 1.

2. CHỌN KÊNH
- Outlook là đường chính cho gói đầy đủ. Giới hạn của Outlook tính theo dung lượng cả thư (mặc định vài chục MB) nên văn bản thuần gần như không chạm tới; mỗi thư chứa tới {mail_chars} ký tự nên chỉ cần ít thư. Cách đơn giản nhất: soạn thư mới, dán, gửi cho CHÍNH MÌNH. Thư nằm trên máy chủ nên mở Outlook trên điện thoại cũng thấy; nhấn giữ để chọn và sao chép. Đặt tiêu đề rõ (script đã gợi ý) hoặc tạo thư mục thư riêng (ví dụ "LiveApp"). Tài khoản POP không đồng bộ; tài khoản công ty/Outlook.com thì được.
- Teams chat: mỗi tin tối đa khoảng 28 KB, nhưng thực tế thấp hơn nhiều vì định dạng ẩn chiếm chỗ (có người chạm giới hạn ở khoảng 7.900 ký tự; sau khi xóa định dạng được khoảng 14.600 ký tự). Vì vậy mặc định mỗi tin chỉ {chat_chars} ký tự và gói lớn cần rất nhiều tin: dùng Teams cho tin ngắn (BOOTSTRAP, các gói nhỏ). Luôn dán từ Notepad (văn bản thuần) để ít định dạng ẩn nhất.
- Kênh Teams (channel): khoảng 100 KB mỗi bài (Microsoft khuyên dưới 80 KB). Nếu có một kênh riêng chỉ mình bạn: chạy py -3 -I tools\\pack_text.py --max-chars 50000 để ít bài hơn.
- Các giới hạn trên lấy từ tài liệu Microsoft do bạn cung cấp; script chưa tự thử với Teams/Outlook thật. Nếu bị báo quá dài: giảm --max-chars (Teams) hoặc --outlook-chars (Outlook) rồi tạo lại.

3. CÁC GÓI (mỗi gói độc lập, tự chứa đủ cho một vai trò; bên nhận KHÔNG cần PK00 để làm việc với vai trò đó)
{table}

4. PHÍA GỬI
a. Gửi tin BOOTSTRAP trước nếu bên nhận chưa có script khôi phục: Teams có 2 tin riêng, chọn MỘT (teams\\BOOTSTRAP_00a_PowerShell.txt cho Windows không cần cài gì, hoặc teams\\BOOTSTRAP_00b_Python.txt); Outlook có một thư chứa cả hai (outlook\\BOOTSTRAP_00_restore_scripts.txt).
b. Outlook: với mỗi gói, mở thư mục outlook\\; mỗi file = một email. Email mới -> Format Text -> chọn "Plain Text" TRƯỚC khi dán. Dòng đầu file là tiêu đề gợi ý; phần từ dòng "-----" dán vào thân thư. Điền người nhận và bấm Gửi (do bạn).
   Nếu Outlook đổi dấu nháy thẳng thành nháy cong: Tệp -> Tùy chọn -> Thư -> Trình soạn thảo -> Kiểm lỗi -> Tùy chọn Tự sửa -> thẻ "AutoFormat As You Type" -> bỏ chọn "Straight quotes with smart quotes". (Dữ liệu base64 không bị ảnh hưởng; chỉ ảnh hưởng dòng lệnh trong tin BOOTSTRAP.)
c. Teams: với mỗi gói, mở thư mục teams\\, lần lượt (theo tên file): <mã>_00_cover.txt, rồi <mã>_01_of_NN.txt, _02_of_NN.txt ... Mở file bằng Notepad -> Ctrl+A -> Ctrl+C -> dán vào ô soạn tin -> Enter; đợi tin hiện lên rồi mới gửi tin sau. Mỗi file = đúng một tin.
d. Kiểm lại phía gửi bất cứ lúc nào: py -3 -I tools\\pack_text.py --verify   (khôi phục thử cả bản Teams lẫn bản Outlook vào thư mục tạm và đối chiếu từng tệp với file gốc; phải in "TẤT CẢ ĐẠT").

5. PHÍA NHẬN (cơ chế đọc lại)
a. Tạo script khôi phục: dán dòng lệnh trong tin BOOTSTRAP (PowerShell hoặc Python); kiểm sha256 theo tin đó.
b. Lấy văn bản về máy tính. Nếu đang đọc thư trên điện thoại: mở thư -> nhấn giữ để chọn -> sao chép (chọn tất cả nếu có) -> dán vào Notepad trên máy tính (qua một đường bạn chọn). Trên máy tính có Outlook thì mở thư và Ctrl+A, Ctrl+C là nhanh nhất.
c. Lưu NGUYÊN VĂN các tin của một gói vào file .txt (dán lần lượt nối tiếp nhau vào một file, ví dụ pack.txt; thứ tự không quan trọng; dòng tên người gửi/giờ/chữ ký xen giữa không sao; có thể để các tin ở nhiều file trong một thư mục).
d. Khôi phục:
   PowerShell: powershell -NoProfile -ExecutionPolicy Bypass -File .\\restore_text.ps1 pack.txt -Dest C:\\AZ_Project\\LiveApp
   Python:     py -3 restore_text.py pack.txt --dest C:\\AZ_Project\\LiveApp
   Tùy chọn: xem trước không ghi (-ListOnly / --list); ghi đè tệp đã có (-Force / --force). Mặc định script KHÔNG ghi đè tệp đã có nhưng khác nội dung, và bỏ qua tệp đã giống hệt.
e. Script tự kiểm: đủ phần chưa; sha256 từng phần; sha256 cả gói; sha256 từng tệp; tên tệp an toàn (không thoát ra ngoài thư mục đích). Báo "THIẾU phần 7, 19 / 22" hoặc "phần 5 SAI hash": chỉ cần xin gửi lại đúng phần đó, dán thêm vào file rồi chạy lại.
f. Tài liệu nguồn nằm ở gói PK10_SOURCE; khôi phục vào đúng C:\\AZ_Project\\LiveApp để các agent tìm thấy theo đường dẫn họ ghi.
g. Nếu PowerShell chặn script: dùng đúng lệnh có -ExecutionPolicy Bypass như trên (chỉ áp cho lần chạy đó).

6. LƯU Ý
- Không sửa, không cắt, không xuống dòng lại nội dung các tin. Mất một ký tự là phần đó bị báo sai hash.
- Dữ liệu base64 là ASCII nên không tốn thêm byte vì tiếng Việt có dấu, nhưng KHÔNG đọc được bằng mắt.
- Dữ liệu mã hóa dạng base64 có thể bị bộ lọc email/DLP của công ty đánh dấu là đáng ngờ. Nếu gặp, dùng lớp 1 (đọc được) hoặc hỏi quản trị.
- Gói KHÔNG chứa git_sw12.txt (địa chỉ máy chủ nội bộ) và không chứa dữ liệu của app gốc.
"""


GUIDE_SWE1 = """
7. RIÊNG GÓI ĐẦU RA SWE.1 (thư mục _PACK_SWE1_EXPORT) - dành cho máy nhận là MacBook
- Mỗi gói PK21..PK34 = MỘT Function (SRS + phần QA + bản review nếu có). Gói PK20_SWE1_META = siêu dữ liệu (registry, QA Log đã gộp, truy vết, trạng thái, Dependency). Các gói độc lập: gửi/nhận/khôi phục gói nào tùy ý, không cần theo thứ tự.
- Gửi tin hoặc thư BOOTSTRAP chỉ khi máy nhận CHƯA có restore_text.py (máy đã dán BOOTSTRAP trước đó thì bỏ qua).
- Tên file .txt tùy ý; script chỉ đọc nội dung giữa [LIVEAPP-PACK ...] và [END ...], gom theo mã gói. Có thể để mọi file .txt vào MỘT thư mục rồi khôi phục một lần.
- Trên macOS (Terminal), thay đường dẫn Windows và "py -3" như sau:
    python3 ~/LiveApp_tools/restore_text.py <THU_MUC_CHUA_FILE_TXT> --dest ~/LiveApp --list    (xem trước, chưa ghi)
    python3 ~/LiveApp_tools/restore_text.py <THU_MUC_CHUA_FILE_TXT> --dest ~/LiveApp           (ghi thật)
  Kết quả nằm ở ~/LiveApp/docs/SWE.1/ (SRS từng Function, QA, _work) và ~/LiveApp/docs/REVIEW/ (nếu có).
- Script KHÔNG ghi đè tệp đã có nếu khác nội dung (trừ khi thêm --force); tệp giống hệt thì bỏ qua.
"""


def write(p: Path, text: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")


def load_restore():
    spec = importlib.util.spec_from_file_location("restore_text", TOOLS / "restore_text.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def verify(out: Path, built, no_source):
    """Doc lai CAC FILE DA GHI (teams/) bang restore_text, khoi phuc vao thu muc tam, doi chieu tung tep."""
    mod = load_restore()
    ok_all = True
    for code, entries in built:
        parts = sorted((out / "teams").glob(f"{code}_[0-9]*_of_*.txt"))
        with tempfile.TemporaryDirectory() as td:
            logs = []
            rc = mod.restore([str(p) for p in parts], dest=td, out=logs.append)
            bad = []
            for name, path in entries:
                t = Path(td) / Path(*name.split("/"))
                if not t.exists() or t.read_bytes() != path.read_bytes():
                    bad.append(name)
            # Outlook: cung phai khoi phuc duoc
            mails = sorted((out / "outlook").glob(f"{code}_mail_*.txt"))
            with tempfile.TemporaryDirectory() as td2:
                rc2 = mod.restore([str(p) for p in mails], dest=td2, out=lambda s: None)
                bad2 = [name for name, path in entries
                        if not (Path(td2) / Path(*name.split("/"))).exists()
                        or (Path(td2) / Path(*name.split("/"))).read_bytes() != path.read_bytes()]
        status = "OK" if rc == 0 and rc2 == 0 and not bad and not bad2 else "LOI"
        ok_all &= status == "OK"
        print(f"  {status:4s} {code}: {len(entries)} tep; Teams rc={rc}, Outlook rc={rc2}"
              + (f"; khac/thieu: {bad[:3]}" if bad else "") + (f"; Outlook khac/thieu: {bad2[:3]}" if bad2 else ""))
    # bootstrap
    texts, ps, py = bootstrap_texts()
    import re
    m = re.search(r"FromBase64String\('([A-Za-z0-9+/=]+)'\)", texts["PS"])
    m2 = re.search(r"b64decode\('([A-Za-z0-9+/=]+)'\)", texts["PY"])
    b_ok = bool(m and m2 and gzip.decompress(base64.b64decode(m.group(1))) == ps
                and gzip.decompress(base64.b64decode(m2.group(1))) == py)
    print(f"  {'OK' if b_ok else 'LOI':4s} BOOTSTRAP: giai ma ra dung restore_text.ps1 va restore_text.py")
    ok_all &= b_ok
    print("\nKET QUA: " + ("TẤT CẢ ĐẠT" if ok_all else "CÓ LỖI"))
    return 0 if ok_all else 1


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:  # noqa: BLE001
            pass
    ap = argparse.ArgumentParser(description="Dong goi thu muc agent thanh tin nhan van ban (khong gui gi)")
    ap.add_argument("--only", action="append", help="chi dong goi ma nay (lap lai duoc)")
    ap.add_argument("--max-chars", type=int, default=9000,
                    help="so ky tu toi da moi tin Teams chat (mac dinh 9000; kenh Teams ~80 KB/bai: dung 50000)")
    ap.add_argument("--outlook-chars", type=int, default=60000, help="so ky tu toi da moi thu Outlook (mac dinh 60000)")
    ap.add_argument("--out", default=None, help="thu muc ra (mac dinh _PACK_EXPORT; voi --swe1 la _PACK_SWE1_EXPORT)")
    ap.add_argument("--no-source", action="store_true", help="khong kem tai lieu nguon SRS")
    ap.add_argument("--swe1", action="store_true",
                    help="chi dong goi DAU RA SWE.1 (PK20_SWE1_META + mot goi cho moi Function) vao _PACK_SWE1_EXPORT")
    ap.add_argument("--swe2", action="store_true",
                    help="chi dong goi DAU RA SWE.2 (PK40_SWE2_META + mot goi cho moi Function) vao _PACK_SWE2_EXPORT")
    ap.add_argument("--swe3", action="store_true",
                    help="chi dong goi DAU RA SWE.3 (PK70 ma nguon, PK71 thiet ke va review) vao _PACK_SWE3_EXPORT")
    ap.add_argument("--verify", action="store_true", help="khoi phuc thu va doi chieu")
    a = ap.parse_args()
    if a.swe1 and not a.only:
        a.only = [p[0] for p in swe1_packs()]   # PK20 + PK21..PK34 (khong dung tien to "PK2": se bo sot PK30..PK34)
    if a.swe2 and not a.only:
        a.only = [p[0] for p in swe2_packs()]   # PK40 + PK41..PK54
    if a.swe3 and not a.only:
        a.only = [p[0] for p in swe3_packs()]   # PK70 + PK71
    out = Path(a.out) if a.out else (ROOT / ("_PACK_SWE1_EXPORT" if a.swe1 else "_PACK_SWE2_EXPORT" if a.swe2 else "_PACK_SWE3_EXPORT" if a.swe3 else "_PACK_EXPORT"))
    for sub in ("teams", "outlook"):
        (out / sub).mkdir(parents=True, exist_ok=True)
        for old in (out / sub).glob("*.txt"):
            old.unlink()
    todo = [p for p in PACKS if not a.only or p[0] in a.only]
    if not todo:
        print("Khong co goi nao khop --only. Ma hop le: " + ", ".join(p[0] for p in PACKS))
        return 2
    built = []
    rows = []
    total_teams = 0
    total_mail = 0
    for code, desc, dirs, hand, src in todo:
        entries = collect_entries(code, dirs, hand, src, a.no_source)
        if not entries:
            print(f"  [bo qua] {code}: khong co tep")
            continue
        zbytes, raw, n = build_archive(code, entries)
        parts = make_parts(code, zbytes, a.max_chars)
        sha = sha256_hex(zbytes)
        cover = cover_text(code, desc, n, raw, len(zbytes), len(parts), sha)
        write(out / "teams" / f"{code}_00_cover.txt", cover)
        w = max(2, len(str(len(parts))))
        for i, ptxt in enumerate(parts, 1):
            write(out / "teams" / f"{code}_{i:0{w}d}_of_{len(parts):0{w}d}.txt", ptxt)
        # Outlook: gom cac phan lien tiep
        groups, cur, size = [], [], 0
        for ptxt in parts:
            if cur and size + len(ptxt) + 1 > a.outlook_chars:
                groups.append(cur)
                cur, size = [], 0
            cur.append(ptxt)
            size += len(ptxt) + 1
        if cur:
            groups.append(cur)
        for gi, g in enumerate(groups, 1):
            head = (f"SUBJECT (gợi ý): [LIVEAPP] {code} - thư {gi}/{len(groups)}\n"
                    "(Dán dòng trên vào ô Tiêu đề. Chọn Format Text -> Plain Text TRƯỚC khi dán phần dưới.)\n"
                    "----- Dán từ dòng dưới đây đến hết file -----\n")
            body = (cover + "\n" if gi == 1 else "") + "\n".join(g)
            write(out / "outlook" / f"{code}_mail_{gi:02d}_of_{len(groups):02d}.txt", head + body)
        total_teams += len(parts) + 1
        total_mail += len(groups)
        rows.append((code, desc, n, raw, len(zbytes), len(parts), len(groups), sha))
        built.append((code, entries))
        print(f"  {code}: {n} tep, {raw // 1024} KB -> zip {len(zbytes) // 1024} KB -> {len(parts)} tin Teams (+1 mo dau), {len(groups)} thu Outlook")
    # bootstrap
    btexts, _, _ = bootstrap_texts()
    write(out / "teams" / "BOOTSTRAP_00a_PowerShell.txt", btexts["PS"])
    write(out / "teams" / "BOOTSTRAP_00b_Python.txt", btexts["PY"])
    write(out / "outlook" / "BOOTSTRAP_00_restore_scripts.txt",
          "SUBJECT (gợi ý): [LIVEAPP] BOOTSTRAP - script khôi phục\n"
          "(Dán dòng trên vào ô Tiêu đề. Chọn Format Text -> Plain Text TRƯỚC khi dán phần dưới.)\n"
          "----- Dán từ dòng dưới đây đến hết file -----\n" + btexts["PS"] + "\n" + btexts["PY"])
    # manifest + guide
    table = "\n".join(
        f"   {c:12s} {d}: {n} tệp, {raw // 1024} KB gốc -> {pl} tin Teams (+1 tin mở đầu) hoặc {ml} thư Outlook"
        for c, d, n, raw, zl, pl, ml, _ in rows)
    guide = GUIDE.format(table=table, mail_chars=f"{a.outlook_chars:,}".replace(",", "."), chat_chars=f"{a.max_chars:,}".replace(",", "."))
    if a.swe1:
        guide += GUIDE_SWE1
    write(out / "00_HUONG_DAN_GUI_VA_NHAN.txt", guide)
    mf = ["MANIFEST (tự sinh; không gửi file này)", ""]
    for c, d, n, raw, zl, pl, ml, sha in rows:
        mf.append(f"{c}: {n} tệp, {raw} byte gốc, zip {zl} byte, {pl} phần, {ml} thư; sha256 {sha}")
    mf += ["", f"Tổng số tin Teams cần dán (kể cả tin mở đầu, chưa tính BOOTSTRAP): {total_teams}",
           f"Tổng số thư Outlook: {total_mail}", "BOOTSTRAP: 1 tin Teams (PowerShell hoặc Python) hoặc 1 thư Outlook; gửi một lần"]
    write(out / "MANIFEST.txt", "\n".join(mf) + "\n")
    print(f"\nTong: {total_teams} tin Teams (+1 BOOTSTRAP: PowerShell hoặc Python), {total_mail} thu Outlook -> {out}")
    print("Script nay khong gui gi. Xem huong dan: " + str(out / "00_HUONG_DAN_GUI_VA_NHAN.txt"))
    if a.verify:
        print("\n== VERIFY ==")
        return verify(out, built, a.no_source)
    return 0


if __name__ == "__main__":
    sys.exit(main())
