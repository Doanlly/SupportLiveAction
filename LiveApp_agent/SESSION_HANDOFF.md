# SESSION_HANDOFF — tri thức liên session (LiveApp / Trợ lý Đạo diễn Livestream)

> Cập nhật: 2026-12-15. Dành cho một session Claude Code mới chưa biết gì về dự án.
> **Bản văn bản thuần (dán được vào Outlook/Teams), đầy đủ chi tiết hơn: `C:\AZ_Project\LiveApp\AI-skill-agent\_COMMON\TEXT_HANDOFF.txt`** — nội dung gốc là file đó; file này là bản markdown rút gọn để mở nhanh trong máy.

## 0. Ràng buộc của chủ dự án (đọc trước)
1. **Không tự gửi gì cho ai** (Outlook/Teams/email/Slack…). Chủ dự án chỉ gửi được văn bản và tự copy–dán bằng tay. Chỉ tạo file cục bộ và hướng dẫn cách dán.
2. **Không sinh sản phẩm** (SRS/code của app) ở giai đoạn thiết lập này; chỉ làm bộ tool/agent để huấn luyện các agent nhỏ sinh code.
3. Output của agent **TEXT-ONLY** (không `.puml/.png/.svg/mermaid`); dữ liệu của app gốc (ô tô) **đã bị xóa**, không lưu trữ.
4. Không sửa `C:\AProject\AI-Agents`; không commit/push lên server nội bộ. Python: `py -3 -I script.py`.

## 1a. TRẠNG THÁI SWE.1 (cập nhật 2026-12-15) — đã có đầu ra, đã áp dụng PROP-01
- SWE.1 đã được tạo cho cả 14 Function: `C:\AZ_Project\LiveApp\docs\SWE.1\LD_SWE1_<Function>_SRS.md` (101 UC, 518 scenario, 31 khối NFR, khoảng 2,2 MB). QA Log: `docs\SWE.1\QA\LD_SWE1_QA_Log.md` (+ `QA\_parts\`). Siêu dữ liệu: `docs\SWE.1\_work\` (`status.md` là nguồn sự thật về trạng thái). Bảng chức năng dạng đơn giản: `docs\SWE.1\CHUC_NANG_TONG_QUAN.md`.
- Gói PROP-01 (15 mục: chế độ khách, đăng nhập khả thi, đăng xuất, trang xóa tài khoản, màu và chủ đề, ngôn ngữ, phản hồi cảnh báo, dữ liệu của tôi, về ứng dụng, nhập kịch bản, từ khóa riêng, nghe thử) **đã được chủ dự án duyệt cả gói ngày 2026-12-14 và đã áp dụng vào SRS** (80 → 101 UC, 388 → 518 scenario). Chi tiết: `docs\SWE.1\PROPOSALS.md` mục 9; QA Log A-020..A-028.
- Kiểm (2026-12-15): `check_srs` 0 lỗi/0 cảnh báo cả 14 tệp; kiểm phủ 117 COVERED, 0 UNCOVERED; Dependency 0 lỗi mức E; 0 ID cũ bị mất so với bản trước PROP-01.
- CHƯA làm (nói thẳng): (1) bước Dependency chuẩn cho 268/518 scenario (còn dạng ID trần, W-LEGACY); (2) `/swe1-review` cho từng Function (chưa có `docs\REVIEW\`); (3) mâu thuẫn mở A-018, A-019 và A-026 (NFR-SEC-003 so với đồng bộ từ điển cho khách), điểm lệch A-027 (telemetry của khách, KPI); (4) SRS vượt 70 KB mỗi tệp; (5) khẳng định Android/Supabase/Google Play của PROP-01 chưa đối chiếu tài liệu chính thức (A-028); (6) chờ chủ dự án: giá trị tham số cấu hình (Q-prod-03), nhà cung cấp SMTP (Q-prod-04), nơi đặt trang xóa tài khoản (Q-prod-05).
- Đóng gói gửi văn bản: `py -3 -I tools\pack_text.py --swe1 --no-source --verify --out _PACK_SWE1_V3` (từ `AI-skill-agent`) → `AI-skill-agent\_PACK_SWE1_V3\` (23 thư Outlook, 125 tin Teams; gói PK20 META + PK21..PK34 mỗi Function một gói; thư BOOTSTRAP không đổi so với bản cũ). Thư mục `_PACK_SWE1_EXPORT_STALE_pre-PROP01` và `_PACK_SWE1_UPDATE_STALE_pre-PROP01` là bản TRƯỚC PROP-01, đừng dùng. Khôi phục: `restore_text.py <thư_mục> --dest <gốc LiveApp> [--force]`; kết quả nằm ở `docs\SWE.1\` (41 tệp). Đã kiểm khôi phục độc lập từ cả hai đường Outlook và Teams: 41 tệp trùng từng byte, không lộ tên máy chủ hay người dùng.
- Bước tiếp theo gợi ý: giải A-018/A-019/A-026, chạy Dependency chuẩn + `/swe1-review`, rồi chuyển sang SWE.2 (đầu vào: các SRS này + QA Log mục "Quyết định cần chủ dự án").

## 1b. TRẠNG THÁI SWE.2 (cập nhật 2026-12-24) — 14 SAD đã tạo, review, sửa và đối chiếu liên-SAD
- 14 SAD ở `C:\AZ_Project\LiveApp\docs\SWE.2\LD_SWE2_SAD_<Function>.md` (bản 1.0.3 hoặc 1.0.4). QA Log: `docs\SWE.2\QA\`; quyết định điều phối: `QA\SharedPorts_QA_Log.md` (A-SP-01..71); nhật ký sửa: `QA\fix_logs\`. Nguồn sự thật về trạng thái: `docs\SWE.2\_work\status.md`; cổng chung: `_work\shared_ports.md` v1.3.
- Review: 28 báo cáo trong `docs\REVIEW\` (237 finding, không có Fatal). Đã gom lỗi chung thành PROP-02 (`_work\SHARED_PORT_FIX_PROPOSAL.md`) và sửa SAD.
- Kiểm (2026-12-24): `check_sad` 0 lỗi/0 cảnh báo và `verify_sequence --all --strict` PASS cả 14 SAD.
- CHƯA làm (nói thẳng): (1) chưa review lại các bản đã sửa; (2) API Android/Supabase/Play Billing/Room/WorkManager/Compose/Sherpa chưa đối chiếu tài liệu chính thức; (3) số RAM/CPU/thời gian là ước lượng chưa đo; (4) chưa có mã Kotlin; (5) chưa sửa SRS theo các đề nghị đổi SRS (danh sách trong `status.md`).
- Còn mở cần chủ dự án: số tiền `PRICE_X1`/`PRICE_X2`; nhà cung cấp AI (mặc định Gemini gói miễn phí, chữ sản phẩm sẽ rời máy); telemetry; ASR mặc định và nơi lưu model; chống lạm dụng tải từ điển; `FEEDBACK_EMAIL`, `PRIVACY_POLICY_URL`, `TERMS_URL`.
- Đóng gói gửi văn bản (từ `AI-skill-agent`): `py -3 -B -I -X utf8 tools\pack_text.py --swe2 --no-source --verify --out _PACK_SWE2_V3` (PK40 META, PK41..PK54 mỗi Function một gói, PK60 báo cáo review tùy chọn) và `... --only PK00_COMMON --only PK02_SWE2 --out _PACK_KIT_V3` (bộ agent cập nhật). Số thư xem `MANIFEST.txt` trong mỗi thư mục.
- Cách làm tiếp trên máy khác: khôi phục SWE.1 (`_PACK_SWE1_V3`) rồi SWE.2 (`_PACK_SWE2_V3`) vào cùng một gốc LiveApp, mỗi đợt thư để trong một thư mục riêng; mở Claude Code ở `AI-skill-agent\SWE2_Architecture_Design_Generator`. Kiểm bằng `tools\check_sad.py` và `tools\verify_sequence.py --all --strict`.
- Bước tiếp theo gợi ý: (tùy chọn) review lại SAD đã sửa, giải các mục cần chủ dự án, rồi SWE.3 (đầu vào: SAD + QA Log + `shared_ports.md`).

## 1c. TRẠNG THÁI SWE.3 (cập nhật 2026-12-25)
- PROP-03 (chủ dự án duyệt): giao diện Live và sáu sửa đổi so khớp, đã áp vào SRS (525 scenario), SAD, code `matcher`, bản xem thử `docs\SWE.3\ui_preview\`.
- Cả 14 Function đã có code trong `src\` (dự án Gradle). F05 và F08 có SDD; 12 Function còn lại có `docs\SWE.3\impl_notes\`, code đã review và sửa (`docs\REVIEW\code\`).
- Kiểm trên PC: build debug và release đạt, 787 test, lint 0 lỗi. Đã đi thử trên máy ảo (chế độ khách, cuộn đều). Chưa chạy trên điện thoại; nhận giọng và cảnh báo chưa chạy trên thiết bị nào.
- Đọc trước: `docs\ROADMAP.md`, `docs\SWE.3\_work\status.md`, `docs\guides\` (giao diện và phần còn phải làm).
- Đóng gói: `py -3 -B -I -X utf8 tools\pack_text.py --swe3 --verify --out _PACK_SWE3_V6` (PK70 code, PK71 thiết kế, review, hướng dẫn).

## 1. Việc của session mới
- (SWE.1 đã được tạo, xem mục 1a; chỉ làm lại khi chủ dự án yêu cầu.) Nếu được giao **tạo SWE.1 hoàn chỉnh** từ `C:\AZ_Project\LiveApp\Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md`: mở Claude Code với thư mục làm việc `AI-skill-agent\SWE1_Requirements_Analysis`, đọc `CLAUDE.md`, rồi `/swe1-intake` → với từng Function: skill Functional (`..\SWE1_Functional_Analysis`) → Non-functional (`..\SWE1_Non-functional_Analysis`) → Environment Impact (`..\SWE1_Environment_Impact_Analysis`) → Dependency (`..\SWE1_Dependency_Analysis`) → `/swe1-review`. Pilot: `TextMatcher` → `LiveGuardian`, dừng cho chủ dự án duyệt định dạng.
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
  - PD-09 vai trò: chủ dự án chỉ lên ý tưởng, agent quyết định phương án tốt nhất (tự nghiên cứu, không hỏi từng chi tiết); kết quả là MỘT gói đề xuất `docs\SWE.1\PROPOSALS.md` (`PROP-nn`, `Proposed`) để chủ dự án duyệt cả gói; chưa duyệt thì không sửa SRS/QA Log (PROP-01 đã duyệt và áp dụng ngày 2026-12-14/15); không tự quyết giá, ràng buộc cứng, chi phí cố định, đưa dữ liệu ra ngoài, hành động không đảo ngược (xem `_COMMON\LIVEAPP_PROFILE.md` P9a–P9f).
- Khi quy tắc viết scenario của skill con mâu thuẫn với điều phối: skill `SWE1_Functional_Analysis` là chuẩn (gộp cơ chế tương đương bằng OR; severity 2 là ALTERNATE; Then không IF/ELSE).
- NFR-PERF-003 (khởi động nguội ≤3 s; tải model ASR ≤5 s) và C-4 gán cho Function `LiveSessionLifecycle` (F10).

## 4. Dữ liệu nguồn cần nhớ (chi tiết: TEXT_HANDOFF.txt mục 3–4)
135 ID đã kiểm bằng công cụ: FR 55 (47 MVP, 5 P2, 1 P3, 1 hỗn hợp FR-LIVE-017, 1 Won't FR-PAY-003), NFR 17, BR 8, AC 8, C 4, A 6, RK 6, BG 5, G 12, S 14. Mâu thuẫn nguồn: NFR-A11Y-001 đòi tương phản ≥7:1 nhưng #DC2626 trên nền đen chỉ 4,35:1 và #6B7280 4,34:1. **Đã chốt theo PROP-01/B0 (chủ dự án duyệt 2026-12-14):** dòng đã đọc #9CA3AF (8,27:1), chữ cảnh báo #FF6B6B (7,57:1), #DC2626 chỉ cho viền/vạch/khối/icon (không phải chữ); tài liệu nguồn không bị sửa, SRS ghi "Đổi nguồn".

## 5. Đính chính so với ghi chú cũ
- Ghi chú trước đây nói "server không có repo SWE.1 nên viết mới" là **sai**: server có 4 repo `SWE1_Functional_Analysis`, `SWE1_Non-functional_Analysis`, `SWE1_Environment_Impact_Analysis`, `SWE1_Dependency_Analysis`. Cả 4 đã được kéo (chỉ đọc), chuyển thể và xóa bản clone. Agent điều phối `SWE1_Requirements_Analysis` vẫn được giữ (intake/review/truy vết).

## 6. Chưa kiểm chứng / còn mở
- Chưa có agent AI nhỏ nào chạy thử từ playbook; các tool chỉ chạy trên mẫu/fixture. Chưa chạy detekt/ktlint. (Code trong `src\` đã build bằng Gradle, xem mục 1c.)
- Sự kiện API Android trong skill Environment Impact chưa đối chiếu tài liệu chính thức; mọi ASSUMPTION mẫu còn Open.
- Cần chủ dự án: duyệt Function Registry F01–F14 và thứ tự viết; xác nhận package `app.livedirector` và mã `LD`; không còn câu hỏi sản phẩm nào chặn (số tiền thật của PRICE_X1/X2 điền sau; kênh web mặc định không có; màu/tương phản đã chốt ở PROP-01/B0); cung cấp giá trị tham số cấu hình (Q-prod-03), nhà cung cấp SMTP (Q-prod-04), nơi đặt trang xóa tài khoản (Q-prod-05), chốt A-026 và A-027; cung cấp font Be Vietnam Pro và corpus kiểm thử từ cấm.
- File `AI-skill-agent\git_sw12.txt` (danh sách lệnh clone SWE1/SWE2) không phải do bộ agent tạo; giữ nguyên, chủ dự án tự quyết định xóa.
