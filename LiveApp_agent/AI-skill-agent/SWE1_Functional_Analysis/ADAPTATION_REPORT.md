# ADAPTATION_REPORT — SWE1_Functional_Analysis (LiveApp, mục 1–3 của SRS)

Ngày: 2026-12-13 · Thư mục làm việc: `C:\AZ_Project\LiveApp\AI-skill-agent\SWE1_Functional_Analysis\` · Bản gốc đã bị xóa sau khi chuyển thể.
Skill gốc chuyển "tài liệu yêu cầu hệ thống của khách hàng" thành SRS Use Case/Scenario. Bản này chuyển thành: "SRS nguồn v1.0 của chính app LD" → SRS mục 1–3 cho MỘT Function, giữ pipeline Bước 0–5 và các cổng xác nhận.

## 1. Kept (giữ nguyên bản chất)
- Pipeline Bước 0 → 4 (+ Bước 5 Resolve) và nguyên tắc "không tự sang bước sau khi chưa xác nhận".
- Bước 0: bảng UC candidate (kèm căn cứ gán từng ID) → đối chiếu ID hai chiều → kiểm tách (3 điều kiện) → gộp thành Feature theo tín hiệu A–D rồi tín hiệu E (kiểm mục tiêu riêng/trigger riêng) → Feature Overview, xác nhận.
- Bước 1: bảng sub-requirement, Edge/Exception (rà SW → State → External → HW), kiểm chéo Feature (2 chiều), Merge Pattern 1/2/3/3.1, User Goal Test, checklist 16 mục. Bước 2: UC (checklist 8 mục). Bước 3: Scenario (checklist 31 mục, ma trận Given ↔ Input, kiểm phủ từng Feature, kiểm phủ đầy đủ + quét ngược ở Feature cuối, kiểm cần thiết, kiểm gộp UC 5 pattern). Bước 4: xuất file (checklist 16 mục), Full Document Check, nhật ký phân tích. Bước 5: SCAN → đánh giá L1–L4 → xem trước → vá → kiểm lan truyền → ghi log → nâng version.
- `scenario_format_rules.md` (nay 17 mục), `srs_id_rule.md`, `SWE.1_Guideline.md` (Step 1–4.6): giữ phần ruột (State vs Data, Then vs Output, AC 1:1, giữ-nguyên Given, When gộp quá trình, kiểm IF ẩn, chủ thể When…), thay ví dụ bằng ví dụ LiveApp.
- Quy tắc "trình bày cho chủ dự án bằng ngôn ngữ nghiệp vụ, tên rule nội bộ đặt trong ngoặc" và "file SRS không lộ tên rule nội bộ".
- Công cụ: `write_scenario_field.py`, `generate_toc.py`, `check_requirement_coverage.py`, `check_screen_coverage.py` (dạng đã sửa, xem mục 2).
- Skill con `system-context` (điền mục 2) — giữ phương pháp, đổi đầu ra thành bảng.

## 2. Changed
| Hạng mục | Bản gốc | Bản LiveApp |
|---|---|---|
| Nguồn dữ kiện | Tài liệu khách hàng nhiều file (đặc tả thao tác, luồng màn hình, danh sách thông báo, mapping app) | SRS nguồn v1.0 của app (read-only): FR/NFR/BR/AC/C, §5.2 trạng thái phiên, bảng S01–S14, Phụ lục A/B/D |
| Quy tắc "không bịa" | Thiếu căn cứ → ghi `T.B.D` | Fact chỉ từ nguồn; điều phải tự suy → viết CỤ THỂ + `A-nnn` + Q-code (`Q-spec`/`Q-beh`) trong QA Log + `⚠️ Not yet confirmed (Qn)`; `T.B.D` chỉ cho `Q-prod` và field Dependency; không bao giờ T.B.D ở Then/Output/AC |
| Cột tham chiếu | "SYS.2 reference" | "Source reference" trích ID thật; test (a)/(b) hai chiều; marker multicase |
| UI/Screen | Tra Screen ID/message ID trong file khách hàng | `Screen = Snn (tên)` theo S01–S14 của nguồn; rung nằm ở Output UI; bỏ category Video |
| ID và tên file | Tiền tố mã dự án gốc | `LD_<Feature>_UC_nnn`, `..._SC_<MAIN/ALTERNATE/EDGE/EXCEPTION>_nnn`, file `LD_SWE1_<Function>_SRS.md` |
| Vị trí file | `output/<Function>/` + QA_log, progress, analysis_log, Uncited_IDs riêng | `docs/SWE.1/LD_SWE1_<Function>_SRS.md`; QA Log chung `docs/SWE.1/QA/LD_SWE1_QA_Log.md`; ghi chú làm việc `docs/SWE.1/_work/<Function>_*` (Uncited gộp vào bảng loại trừ trong progress + mục 6) |
| Sơ đồ | Ảnh ranh giới sinh từ SVG; mục 2 chèn ảnh | Bảng Entity/Interface, In/Out of Scope, T-STM; kiểm bằng `check_context_tables.py` |
| Mục 4/5, Dependency | Do skill này điền một phần (NFR copy từ file nguồn) | Để placeholder "Chưa phân tích — chờ skill ..."; Dependency = `T.B.D` (skill anh em điền; chưa có thì dùng quy tắc Given ↔ Then hoặc `None` + ghi chú) |
| `check_requirement_coverage.py` | ID số trong dấu sao đôi | Viết lại cho ID chữ-số (FR-LIVE-005…); `--scope-ids` (đơn/khoảng/wildcard/loại), `--exclude-ids`, `--multicase-file`, `--strict`; chỉ tính cột Source reference (ID chỉ ở mục 6 = cảnh báo, `--strict` = lỗi); tự hoãn FR P2/P3 |
| `write_scenario_field.py` | Chạy với tên file gốc | Docstring LiveApp; chặn ID trùng; `append` từ chối ID đã có và kiểm ID trong content-file; `append` nhận cả Feature/UC mới (chèn đúng cuối section cấp tương ứng); `--dry-run`; chịu BOM của PowerShell 5.1; giữ LF/CRLF |
| `generate_toc.py` | Sinh mục lục theo template gốc | Marker `TOC:BEGIN/END` khớp `update_toc.py` của umbrella; `--check`; giữ kiểu xuống dòng |
| `check_screen_coverage.py` | Đối chiếu file chuyển màn của khách | Soft check S01–S14 của nguồn (`--expect S10`, `--list-screens`); exit 0 |
| Công cụ mới | — | `check_context_tables.py` (E-ENT, E-IFT, E-SCOPE, E-STM, E-IFREF, E-DIAGRAM + 3 cảnh báo) |
| Cập nhật skill | Preview → ghi → hỏi tạo zip release | Preview → ghi → cập nhật CHANGELOG; không zip |
| Tài liệu mới | — | `CLAUDE.md`, `README.md` ngắn, `TEXT_PLAYBOOK.txt`, `templates/qa_log_template.md`, `sample/`, `_COMMON/` (bản sao chỉ đọc) |
| CHANGELOG, .gitignore | Lịch sử dài; ignore input/output/releases | Changelog LiveApp 1 mục; `.gitignore` chỉ còn `__pycache__/`, `*.pyc`, `.~lock.*` |

## 3. Deleted (loại + số lượng; không lưu trữ ở đâu)
| Loại | Số lượng |
|---|---|
| Tài liệu đầu vào của khách hàng (đặc tả hệ thống, danh sách màn hình, danh sách thông báo, mapping app) | 4 file (≈ 467 KB) |
| File giữ chỗ trong thư mục input và output của dự án gốc | 2 file; cả hai thư mục bị bỏ |
| Script PowerShell trích xuất/chuyển đổi tài liệu khách hàng | 3 file (≈ 18 KB) |
| Công cụ sinh/chuyển đổi ảnh sơ đồ (khoanh ranh giới, đổi SVG sang PNG) | 2 file Python |
| Bảng ID Function của dự án gốc trong luật đặt ID (dòng tham chiếu tên file khách hàng) | 65 dòng trong 88 dòng bảng; thay bằng bảng Function/Feature của registry LD |
| Lịch sử CHANGELOG của dự án gốc | 33 mục phiên bản (≈ 52,6 KB), thay bằng 1 mục |
| Quy trình phát hành zip và mục .gitignore liên quan | 1 quy trình + 4 dòng ignore |
| Ví dụ tính năng, tên khách hàng/dự án, tiền tố mã và tên file, tên gói vendor, hướng dẫn tra màn hình/thông báo/tham chiếu mặc định, quy tắc kiểm ngôn ngữ tài liệu nguồn | Rải khắp SKILL, README, prompts, templates, system-context: đã viết lại toàn bộ, không đếm theo dòng |
Kích thước thư mục trước khi chuyển đổi: 30 file / 965.693 byte (không tính .git); sau khi làm xong: 30 file / ≈ 346 KB (prompts 6, templates 5, tools 5, sample 3, _COMMON 3, skill con 1, tài liệu gốc thư mục 7 file).
Tự kiểm sau khi xóa: (1) tìm kiếm chuỗi không phân biệt hoa thường các nhóm từ khóa của dự án gốc (khách hàng, mã dự án, tiền tố file, vendor, ví dụ tính năng) = 0 kết quả; (2) so sánh tập "token giống tên riêng" của bản gốc với bản mới: 165 token trùng, toàn bộ là từ chung/kỹ thuật (ALTERNATE, CHECKLIST, ArgumentParser, ...) — đây là kiểm bằng heuristic, không phải bảo đảm tuyệt đối; (3) không còn file `.puml/.png/.svg`, không khối plantuml/mermaid (E8 trong `sample/EVIDENCE.md`).

## 4. Dormant (giữ nhưng không chạy ở chế độ mặc định)
- Mục `[DORMANT: DIAGRAM_MODE=puml]` trong `.claude/skills/system-context/SKILL.md`: chỉ là hướng dẫn, chỉ bật khi chủ dự án nói rõ "bật puml"; không kèm công cụ render nào.
- Cổng xác nhận theo từng scenario (tùy chọn [S] ở Bước 3) và chế độ ghi gộp [B]: có trong prompt, mặc định là xác nhận theo UC và ghi ngay.
- `check_requirement_coverage.py --multicase-file` và marker `(case N of M)`: có, chưa được chạy trên dữ liệu thật.
- Bước 5 Resolve: mô tả đầy đủ; mới chỉ có QA Log mẫu, chưa chạy một vòng trả lời A-nnn thật.

## 5. Khác biệt với umbrella (`SWE1_Requirements_Analysis`) — để chủ dự án đối chiếu, tôi KHÔNG sửa umbrella
Giữ quy tắc của bản gốc ở skill này khi nó chặt hơn hoặc tốt hơn guideline umbrella:
1. Không lộ tên rule/bước nội bộ trong file SRS (CV5, Pattern 3...); chat giải thích nghiệp vụ trước, tên rule trong ngoặc. Umbrella không có quy tắc này.
2. Bảng 23 field: quy ước State (trạng thái hữu hạn quan sát được) vs Data (giá trị xử lý), `Current/Target X` khi dễ lẫn; Output `Unchanged` luôn so với Input của CÙNG bảng; Input Data phải chứa mọi điều kiện Given khác baseline.
3. AC 1:1 với Output Data (mỗi Output item đúng một AC; Output giữ nguyên nhưng có giá trị thật vẫn cần AC bất biến). Umbrella chỉ yêu cầu AC có "shall" + số.
4. Then tuyến tính, cấm IF/ELSE; self-check IF ẩn (cụm "tùy theo", "ngược lại", test 2 kết quả), chủ thể bắt buộc của When (`The user` / `The system`), Then vs Output.
5. MAIN: chỉ >1 khi đủ 3 tiêu chí Multiple Peer Main hoặc Confirmation-Guarded Flow; toggle 2 chiều = 2 UC; quy tắc phần tử UI hiển thị có điều kiện.
6. Cross-UC Merge Check (5 pattern), Merge Pattern 1/2/3/3.1, Split Check, tín hiệu gộp A–E ở Bước 0.
7. Cổng kiểm phủ: CV5-Lite mỗi Feature, kiểm phủ đầy đủ + quét ngược ở Feature cuối, kiểm cần thiết (CV6), ma trận Given ↔ Input Data theo UC.
8. Checklist có verdict từng mục (16 / 8 / 31 / 16 mục) thay vì self-review tổng quát.
9. Source reference: test (a)/(b) hai chiều + marker multicase; ID chỉ có ở mục 6 là cảnh báo (strict = lỗi). Umbrella: mục 6 cũng được tính là phủ.
10. Scenario Separation Rule: không tự tạo Alternate/Edge khi nguồn không có tín hiệu rõ, trừ khi chủ dự án xác nhận ở cổng UC (kèm A-nnn).
11. Cơ chế kích hoạt: gộp một scenario khi cùng Then và không có điều kiện môi trường riêng (cho phép `OR` giữa các cơ chế tương đương của cùng một hành động); chỉ tách khi mỗi cơ chế có tiền điều kiện riêng (tai nghe/remote BT ghép đôi, phím âm lượng khi bật tùy chọn). Umbrella: "khác cơ chế trigger → bắt buộc tách".
12. Cảnh báo severity 2 là ALTERNATE (trigger là sự kiện hệ thống + điều kiện khác baseline); mẫu của umbrella xếp là MAIN_002 — nên đồng bộ một bên.
13. Dependency mặc định `T.B.D` (skill anh em điền; chưa có thì Given ↔ Then hoặc `None` + ghi chú). Umbrella: điền ID hoặc `None` ngay khi viết. Technical Feasibility ghi sơ bộ.
14. Hạt xác nhận: mặc định theo UC (giống umbrella) nhưng cho chọn theo từng scenario; scenario chỉ do suy luận luôn nêu riêng ở cổng.
15. Section 1 điền một lần ở Feature cuối (không bump version, không thêm hàng Record of change); có `_work/<Function>_progress` và `_analysis_log`.
16. Exception `None.` phải nêu đã rà đủ SW → State → External → HW; Alternate/Edge `None.` nêu lý do cụ thể. Umbrella chỉ cần "lý do ngắn".
17. `🔶 Assumption` của bản gốc gộp vào `⚠️ Not yet confirmed (Qn): ... ASSUMPTION A-nnn (Q-code)`; mỗi A-nnn gắn với một Q-spec/Q-beh trong QA Log.
18. Công cụ: coverage đọc cột Source reference (không phải mục 6); `write_scenario_field` có chặn trùng ID/`--dry-run`; `generate_toc --check` (umbrella `update_toc.py` không có `--check`, ghi CRLF trên Windows).

## 6. Evidence (đã chạy thật; chi tiết nguyên văn ở `sample/EVIDENCE.md`)
Mẫu: `sample/LD_SWE1_LiveGuardian_SRS.md` (2 Feature GuardianAlert/MandatoryPhrase, 2 UC, 10 scenario, 6 mục SRS) + `sample/LD_SWE1_QA_Log.md` (5 A-nnn, 2 Q-spec, 2 Q-beh, 2 Q-prod).
- `check_srs.py` của umbrella trên mẫu: 0 lỗi, 0 cảnh báo (cả bản LF và bản CRLF sau khi vá bằng write_scenario_field).
- `check_requirement_coverage.py --scope-ids "FR-LIVE-005..007,AC-LIVE-006,BR-007,BR-008,NFR-PERF-001"`: 7/7 đã cite, PASS. Kiểm âm tính: thêm FR-LIVE-008 → FAIL exit 1; loại trừ có xác nhận → PASS; ID chỉ ở mục 6 → PASS kèm cảnh báo, `--strict` → FAIL. `--list-ids` toàn nguồn: 135 ID (FR=55, NFR=17, BR=8, AC=8, C=4, S=14, G=12, A=6, BG=5, RK=6).
- `check_screen_coverage.py --expect S10`: S10 dùng ở 10/10 scenario; `--expect S10,S11` → S11 MISSING nhưng exit 0 (soft).
- `check_context_tables.py`: 0 lỗi 0 cảnh báo; âm tính (xóa IF-HAPTIC khỏi bảng 2.1) → E-IFREF, exit 1.
- `generate_toc.py`: `--check` bắt mục lục cũ (exit 1), ghi 29 mục, `--check` sau đó exit 0; mục lục khớp từng dòng với `update_toc.py` của umbrella (khác duy nhất: update_toc ghi CRLF).
- `write_scenario_field.py`: dry-run (file không đổi), patch-field (Dependency, Output Data/UI), append, update, và 4 trường hợp âm tính đều exit 1; thử trên file LF và CRLF (kiểu xuống dòng được giữ); append Feature/UC mới chèn đúng vị trí.
- Lỗi của chính tool đã tìm ra khi thử và đã sửa trước khi ghi evidence: BOM từ `Set-Content` của PowerShell 5.1 lọt vào ô bảng; `append` ID đã tồn tại tạo bản trùng; vá field trên file CRLF làm mất CR; update/append trộn LF vào file CRLF; append Feature/UC mới chèn vào giữa UC trước; `check_context_tables` bỏ hàng đầu của bảng (6 lỗi E-IFREF giả).
- `TEXT_PLAYBOOK.txt`: 10 mục theo thứ tự (5 có 5.1–5.5, 6 có 6.1–6.3); mục dài nhất ≈ 5.000 ký tự (≤ 6.000); tổng ≈ 23.850 ký tự (≤ 28.000); không tab, không khối mã, không bảng markdown/HTML ngoài [BLOCK], không dòng `## ` trong [BLOCK] — kiểm bằng script thu thập (không lưu trong skill).

## 7. Known gaps (chưa kiểm chứng hoặc còn hạn chế)
- Mẫu SRS do tôi viết theo prompt/guideline rồi chạy công cụ; KHÔNG có một phiên agent AI chạy tự động từ Bước 0 đến Bước 4 để đo chất lượng thực. Các cổng xác nhận, các bảng trình bày trong chat và các checklist 16/8/31/16 mục chỉ được rà bằng mắt, không có công cụ tự động.
- Các quy tắc ngữ nghĩa (AC 1:1, IF ẩn, kiểm gộp UC, State vs Data, Source reference test (a)/(b)) không có validator; `check_srs.py` chỉ kiểm cấu trúc.
- Kiểm thử công cụ chỉ trên 1 Function (LiveGuardian, 10 scenario); chưa chạy trên 14 Function, chưa thử file rất lớn. `--multicase-file` chưa chạy.
- Skill anh em (NFR, môi trường, Dependency) đang được người khác chuyển đổi song song; tôi không đọc đầu ra của họ. Chữ placeholder mục 4/5 ("Chưa phân tích — chờ skill ...") và giá trị `Dependency = T.B.D` là giả định về cách họ nhận việc; `check_srs.py` hiện chấp nhận.
- `TEXT_PLAYBOOK.txt` chưa được thử với một mô hình nhỏ thật; độ dài ~24 KB đã nằm trong giới hạn nhưng chưa đo khả năng làm theo.
- Số liệu mẫu có 5 A-nnn đều ở trạng thái Open (chưa có câu trả lời của chủ dự án); mọi giá trị thời gian 1 giây là giả định.
- Hai chế độ xuống dòng: công cụ tôi viết giữ nguyên kiểu của file; `update_toc.py` của umbrella ghi CRLF — file lẫn hai công cụ sẽ bị đổi kiểu xuống dòng (không ảnh hưởng nội dung).
