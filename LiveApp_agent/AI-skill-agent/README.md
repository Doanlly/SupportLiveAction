# AI-skill-agent — bộ agent/skill cho LiveApp (Trợ lý Đạo diễn Livestream)

Bộ agent chạy trong Claude Code để đi từ **SRS nguồn → SWE.1 SRS → SWE.2 SAD → SWE.3 SDD + code → SWE.4 unit test** cho ứng dụng Android cá nhân (Kotlin + Jetpack Compose). Được tạo bằng cách kéo các agent nội bộ (chỉ đọc) về, **sửa lại theo hướng app cá nhân** và **xóa hết dữ liệu liên quan tới app gốc (ô tô)**. Mục đích chính: một **sườn agent** để huấn luyện/chỉ dẫn các agent nhỏ sinh code ứng dụng. Thư mục này **không chứa sản phẩm** (không SRS/code của app).

## Quy tắc áp dụng cho mọi agent
1. **Không có tài liệu đặc tả ngoài.** Agent tự thiết kế phần thiếu và ghi `ASSUMPTION` (A-nnn) vào QA Log; chỉ hỏi chủ dự án khi là quyết định sản phẩm (Q-prod).
2. **TEXT-ONLY**: tài liệu sinh ra là Markdown/bảng. Không `.puml/.png/.svg/mermaid`. Phương pháp sequence/class/component/state vẫn nằm trong skill nhưng kết xuất ra bảng T-SEQ/T-CLS/T-CMP/T-STM/T-FLOW (`_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`).
3. Chat với chủ dự án bằng tiếng Việt; câu chuẩn tắc trong tài liệu bằng tiếng Anh, diễn giải tiếng Việt.
4. Từ vựng UI: `UiState` (StateFlow) · `UiEvent` (người dùng → ViewModel qua `onEvent`) · `UiEffect` (ViewModel → UI một lần).

## Thư mục

| Thư mục | Bước | Nguồn gốc | Playbook văn bản |
|---|---|---|---|
| `_COMMON/` | — | viết mới | `TEXT_PLAYBOOK_COMMON.txt`, `TEXT_HANDOFF.txt` (+ 4 file quy tắc `.md`, mỗi agent có bản sao; trong đó `DICTIONARY_RULES.md` là quy tắc nội dung và review từ điển, có bộ dán riêng `09_DICT`) |
| `SWE1_Requirements_Analysis/` | SWE.1 điều phối | viết mới: intake (inventory ID nguồn), registry Function, review, truy vết toàn cục | `TEXT_PLAYBOOK.txt` |
| `SWE1_Functional_Analysis/` | SWE.1 mục 1–3 | chuyển thể từ repo `AI-Agents/SWE1_Functional_Analysis` | `TEXT_PLAYBOOK.txt` |
| `SWE1_Non-functional_Analysis/` | SWE.1 mục 4 | chuyển thể từ repo `SWE1_Non-functional_Analysis` | `TEXT_PLAYBOOK.txt` |
| `SWE1_Environment_Impact_Analysis/` | SWE.1 mục 5 | chuyển thể từ repo `SWE1_Environment_Impact_Analysis` | `TEXT_PLAYBOOK.txt` |
| `SWE1_Dependency_Analysis/` | SWE.1 Dependency | chuyển thể từ repo `SWE1_Dependency_Analysis` | `TEXT_PLAYBOOK.txt` |
| `SWE2_Architecture_Design_Generator/` | SWE.2 SAD | chuyển thể từ repo cùng tên | `TEXT_PLAYBOOK.txt` |
| `SWE3_Software_Detailed_Design/` | SWE.3 SDD + Code | chuyển thể từ repo cùng tên | `TEXT_PLAYBOOK_A_DESIGN.txt`, `TEXT_PLAYBOOK_B_CODE.txt` |
| `SWE3_Screen_Generator/` | SWE.3 UI | chuyển thể từ repo cùng tên | `TEXT_PLAYBOOK.txt` |
| `SWE4_UnitTest_Generator/` | SWE.4 | chuyển thể từ repo cùng tên | `TEXT_PLAYBOOK.txt` |
| `tools/export_text_bundle.py` | — | viết mới | lớp 1: tạo `_TEXT_EXPORT/` (playbook rút gọn đọc được; tin Teams ≤ 9.000 ký tự + email Outlook), **không gửi gì cả** |
| `tools/pack_text.py` | — | viết mới | lớp 2: tạo `_PACK_EXPORT/` (toàn bộ file mỗi agent mã hóa base64, kèm hash từng phần), **không gửi gì cả** |
| `tools/restore_text.ps1`, `tools/restore_text.py` | — | viết mới | bên nhận: ghép các tin đã lưu, kiểm hash, dựng lại đúng cây thư mục |

Mỗi thư mục agent có `ADAPTATION_REPORT.md` (Kept / Changed / Deleted / Evidence / Known gaps) hoặc `CLAUDE.md` + `README.md`.

## Gửi bằng văn bản (Outlook / MS Teams)
Chủ dự án chỉ gửi được văn bản. Có hai lớp (do chủ dự án tự làm bằng tay; không có gì được gửi tự động):

**Lớp 1 — bản đọc được** (dán làm system prompt cho một AI chat, kể cả trên điện thoại; không có script/template/mẫu của từng agent):
1. `py -3 -I tools\export_text_bundle.py --with-tools` (từ thư mục `AI-skill-agent`) → tạo `_TEXT_EXPORT\`.
2. Mở `_TEXT_EXPORT\00_HUONG_DAN_DAN_VAN_BAN.txt`; Teams: dán từng file trong `teams\` theo thứ tự tên; Outlook: mỗi file trong `outlook\` là một email (Plain Text).
3. Kiểm lại: `py -3 -I tools\export_text_bundle.py --verify --with-tools`.

**Lớp 2 — gói đầy đủ** (toàn bộ file của từng agent; bên nhận phải chạy được PowerShell hoặc Python):
1. `py -3 -I tools\pack_text.py --verify` → tạo `_PACK_EXPORT\` (mỗi agent một gói độc lập; `--verify` khôi phục thử và đối chiếu từng byte).
2. Mở `_PACK_EXPORT\00_HUONG_DAN_GUI_VA_NHAN.txt`. **Outlook là đường chính** (mỗi thư tới 60.000 ký tự, gửi cho chính mình, đọc/sao chép được trên điện thoại). Teams chat thực tế chỉ chứa được vài nghìn đến ~15 nghìn ký tự mỗi tin nên gói lớn cần rất nhiều tin; kênh Teams chứa được ~80 KB/bài (`--max-chars 50000`).
3. Bên nhận: gửi tin `BOOTSTRAP` trước (tạo script khôi phục), lưu nguyên văn các tin vào file `.txt`, rồi `restore_text.ps1` hoặc `restore_text.py` (báo phần nào thiếu/sai hash để xin gửi lại đúng phần đó).

## Lưu ý an toàn
- Các thư mục ở đây **không phải git repo** và không còn liên kết tới server nội bộ; bản clone tham chiếu đã bị xóa. Bản gốc của người dùng ở `C:\AProject\AI-Agents` không bị sửa. Không có gì được gửi cho ai từ bộ công cụ này.
- Python trên máy này: dùng `py -3 -I <script>` (lệnh `python` là shim Microsoft Store).
- Khi nối thêm agent mới từ server: clone shallow (chỉ đọc) vào một thư mục tạm, chuyển thể, rồi xóa bản clone — theo `_COMMON/ADAPTATION_MAP.md`.
