# SESSION_HANDOFF — tri thức liên session (LiveApp / Trợ lý Đạo diễn Livestream)

> Cập nhật: 2026-12-13. Dành cho một session Claude Code mới chưa biết gì về dự án.
> **Bản văn bản thuần (dán được vào Outlook/Teams), đầy đủ chi tiết hơn: `C:\AZ_Project\LiveApp\AI-skill-agent\_COMMON\TEXT_HANDOFF.txt`** — nội dung gốc là file đó; file này là bản markdown rút gọn để mở nhanh trong máy.

## 0. Ràng buộc của chủ dự án (đọc trước)
1. **Không tự gửi gì cho ai** (Outlook/Teams/email/Slack…). Chủ dự án chỉ gửi được văn bản và tự copy–dán bằng tay. Chỉ tạo file cục bộ và hướng dẫn cách dán.
2. **Không sinh sản phẩm** (SRS/code của app) ở giai đoạn thiết lập này; chỉ làm bộ tool/agent để huấn luyện các agent nhỏ sinh code.
3. Output của agent **TEXT-ONLY** (không `.puml/.png/.svg/mermaid`); dữ liệu của app gốc (ô tô) **đã bị xóa**, không lưu trữ.
4. Không sửa `C:\AProject\AI-Agents`; không commit/push lên server nội bộ. Python: `py -3 -I script.py`.

## 1. Việc của session mới
- Nếu được giao **tạo SWE.1 hoàn chỉnh** từ `C:\AZ_Project\LiveApp\Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md`: mở Claude Code với thư mục làm việc `AI-skill-agent\SWE1_Requirements_Analysis`, đọc `CLAUDE.md`, rồi `/swe1-intake` → với từng Function: skill Functional (`..\SWE1_Functional_Analysis`) → Non-functional (`..\SWE1_Non-functional_Analysis`) → Environment Impact (`..\SWE1_Environment_Impact_Analysis`) → Dependency (`..\SWE1_Dependency_Analysis`) → `/swe1-review`. Pilot: `TextMatcher` → `LiveGuardian`, dừng cho chủ dự án duyệt định dạng.
- Nếu được giao huấn luyện agent nhỏ: dùng `_COMMON\TEXT_PLAYBOOK_COMMON.txt` + một playbook của đúng vai trò làm system prompt; chạy thử một Function nhỏ; sửa playbook theo kết quả.

## 2. Bộ agent (đường dẫn dưới `C:\AZ_Project\LiveApp\AI-skill-agent\`)
| Thư mục | Vai trò | Playbook văn bản |
|---|---|---|
| `_COMMON\` | hồ sơ app, chính sách text-only, bản đồ chuyển thể, playbook chung, handoff | `TEXT_PLAYBOOK_COMMON.txt`, `TEXT_HANDOFF.txt` |
| `SWE1_Requirements_Analysis` | SWE.1 điều phối: intake, registry 14 Function, review, truy vết (viết mới) | `TEXT_PLAYBOOK.txt` |
| `SWE1_Functional_Analysis` | SRS mục 1–3 (Use Case/Scenario) | `TEXT_PLAYBOOK.txt` |
| `SWE1_Non-functional_Analysis` | SRS mục 4 (NFR) | `TEXT_PLAYBOOK.txt` |
| `SWE1_Environment_Impact_Analysis` | SRS mục 5 (tác động môi trường Android) | `TEXT_PLAYBOOK.txt` |
| `SWE1_Dependency_Analysis` | trường Dependency + đồ thị dạng bảng | `TEXT_PLAYBOOK.txt` |
| `SWE2_Architecture_Design_Generator` | SAD | `TEXT_PLAYBOOK.txt` |
| `SWE3_Software_Detailed_Design` | SDD + code Kotlin | `TEXT_PLAYBOOK_A_DESIGN.txt`, `TEXT_PLAYBOOK_B_CODE.txt` |
| `SWE3_Screen_Generator` | màn hình Compose | `TEXT_PLAYBOOK.txt` |
| `SWE4_UnitTest_Generator` | unit test Kotlin | `TEXT_PLAYBOOK.txt` |
| `_COMMON\DICTIONARY_RULES.md` | quy tắc nội dung và review từ điển (PD-04, PD-05); bộ dán `09_DICT` | `DICTIONARY_RULES.md` |
| `tools\export_text_bundle.py` | lớp 1: tạo `_TEXT_EXPORT\` (playbook đọc được; tin Teams ≤ 9.000 ký tự, email Outlook); không gửi gì | — |
| `tools\pack_text.py` + `restore_text.ps1/.py` | lớp 2: gói đầy đủ từng agent mã hóa base64 (`_PACK_EXPORT\`) và script khôi phục phía nhận (kiểm hash từng phần/tệp); Outlook là đường chính; không gửi gì | `_PACK_EXPORT\00_HUONG_DAN_GUI_VA_NHAN.txt` |

Mỗi agent có `ADAPTATION_REPORT.md` (đã/kém gì, evidence, known gaps) hoặc `CLAUDE.md`+`README.md`.

## 3. Quyết định đã chốt (đừng đảo ngược)
- Từ vựng UI: `UiState` (StateFlow) · `UiEvent` (người dùng→ViewModel qua `onEvent`) · `UiEffect` (ViewModel→UI một lần).
- ID: `LD_SWE1_<Function>_SRS.md`, UC `LD_<Feature>_UC_nnn`, scenario `…_SC_<MAIN|ALTERNATE|EDGE|EXCEPTION>_nnn`, NFR `LD_NFR_<CAT>_nnn`, `LD_SWE2_SAD_…`, `LD_SWE3_SDD_…`.
- Ngôn ngữ: câu chuẩn tắc tiếng Anh, diễn giải tiếng Việt, chuỗi UI trích nguyên văn tiếng Việt.
- Thiếu dữ kiện → tự quyết + `ASSUMPTION A-nnn` trong QA Log; chỉ hỏi chủ dự án các quyết định sản phẩm mới (Q-prod, không chặn).
- **Quyết định sản phẩm của chủ dự án (2026-12-13)** — chi tiết ở `_COMMON\LIVEAPP_PROFILE.md` mục 3A:
  - PD-01 giá tạm là tham số: `PRICE_X1` = Pro tháng, `PRICE_X2` = Pro năm; số tiền thật điền sau, không hard-code, giá lấy từ Play Billing; PD-02 Kotlin native; PD-03 kênh web chưa trả lời → mặc định không có, không hỏi lại.
  - PD-04 từ điển do AI tìm kiếm/phân tích, không biên tập viên người; bước reviewed = checklist trong `_COMMON\DICTIONARY_RULES.md`; không nguồn → không publish; PD-05 bỏ luật sư, chuẩn pháp lý do agent tự tìm trên mạng từ nguồn chính thống rồi thêm vào kèm trích dẫn, không được viết "đã rà soát pháp lý"; PD-06 API sàn tự tìm khi cần, chỉ chính thức + miễn phí, chưa xác minh → UNKNOWN.
  - PD-07 miễn phí trước, chạy trên máy trước, dùng RAM để mượt (từ điển trong RAM, cache LRU); ngân sách RAM chưa có số → đề xuất ASSUMPTION "đo lại khi có người dùng thật".
  - PD-08 rủi ro tạm bỏ qua, có người dùng thật mới tính: RK-1..RK-6 chỉ ghi nhãn `Deferred-Risk (PD-08)` trong Traceability; C-1..C-4, BR-004, BR-005 và mọi FR/NFR/AC/BR của nguồn KHÔNG thuộc diện hoãn.
- Khi quy tắc viết scenario của skill con mâu thuẫn với điều phối: skill `SWE1_Functional_Analysis` là chuẩn (gộp cơ chế tương đương bằng OR; severity 2 là ALTERNATE; Then không IF/ELSE).
- NFR-PERF-003 (khởi động nguội ≤3 s; tải model ASR ≤5 s) và C-4 gán cho Function `LiveSessionLifecycle` (F10).

## 4. Dữ liệu nguồn cần nhớ (chi tiết: TEXT_HANDOFF.txt mục 3–4)
135 ID đã kiểm bằng công cụ: FR 55 (47 MVP, 5 P2, 1 P3, 1 hỗn hợp FR-LIVE-017, 1 Won't FR-PAY-003), NFR 17, BR 8, AC 8, C 4, A 6, RK 6, BG 5, G 12, S 14. Mâu thuẫn nguồn: NFR-A11Y-001 đòi tương phản ≥7:1 nhưng #DC2626 trên nền đen chỉ 4,35:1 và #6B7280 4,34:1 → ghi Q-spec, không tự đổi màu (đề xuất #9CA3AF = 8,27:1 cho dòng đã đọc; #DC2626 chỉ cho viền/khối/icon).

## 5. Đính chính so với ghi chú cũ
- Ghi chú trước đây nói "server không có repo SWE.1 nên viết mới" là **sai**: server có 4 repo `SWE1_Functional_Analysis`, `SWE1_Non-functional_Analysis`, `SWE1_Environment_Impact_Analysis`, `SWE1_Dependency_Analysis`. Cả 4 đã được kéo (chỉ đọc), chuyển thể và xóa bản clone. Agent điều phối `SWE1_Requirements_Analysis` vẫn được giữ (intake/review/truy vết).

## 6. Chưa kiểm chứng / còn mở
- Chưa có agent AI nhỏ nào chạy thử từ playbook; các tool chỉ chạy trên mẫu/fixture. Chưa chạy Gradle/detekt/ktlint; Kotlin mẫu chưa biên dịch.
- Sự kiện API Android trong skill Environment Impact chưa đối chiếu tài liệu chính thức; mọi ASSUMPTION mẫu còn Open.
- Cần chủ dự án: duyệt Function Registry F01–F14 và thứ tự viết; xác nhận package `app.livedirector` và mã `LD`; không còn câu hỏi sản phẩm nào chặn (số tiền thật của PRICE_X1/X2 điền sau; kênh web mặc định không có); quyết định màu/tương phản; cung cấp font Be Vietnam Pro và corpus kiểm thử từ cấm.
- File `AI-skill-agent\git_sw12.txt` (danh sách lệnh clone SWE1/SWE2) không phải do bộ agent tạo; giữ nguyên, chủ dự án tự quyết định xóa.
