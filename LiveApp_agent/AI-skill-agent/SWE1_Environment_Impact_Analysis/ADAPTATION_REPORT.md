# ADAPTATION_REPORT — SWE.1 Environment Impact Analysis (LiveApp)

Ngày: 2026-12-13. Phạm vi: chuyển thể MỘT skill (phân tích tác động của scenario lên môi trường vận hành, điền SRS mục 5) sang app Android cá nhân "Trợ lý Đạo diễn Livestream" (mã LD). Thư mục: `AI-skill-agent\SWE1_Environment_Impact_Analysis\`. Không có tài liệu khách hàng; mọi quyết định tự nghĩ được ghi ở mục 6 dưới dạng `A-E..` kèm Q-code.

## 1. Kept (giữ nguyên phương pháp)

| Hạng mục | Ghi chú |
|---|---|
| Nguyên tắc cốt lõi chỉ chiều Scenario → Environment | Không đánh giá thiết bị đủ khả năng, không ước lượng tiêu thụ tài nguyên, không nêu giải pháp thiết kế; số liệu chỉ lấy nguyên từ scenario/AC/NFR |
| Quy trình 5 bước có cổng xác nhận | Trích hành vi, xác định tài nguyên, phân tích tác động, phân tích rủi ro, ghi ra; dừng chờ xác nhận sau mỗi bước |
| Trường trung gian Behavior/Action/Data | Không xuất hiện trong bảng cuối |
| Impact Record 6 trường | Environment Group, Resource, Impact Type, Impact Description, Severity, Risk |
| 4 Environment Group và 4 mục con 5.1–5.4 | Hardware, Operating System, Communication, Memory / Storage |
| Khung bảng 6 dòng cố định | Requirement ID, cột Resource (`HW Element` ở 5.1; `Resource Type` ở 5.2–5.4), Impact Type, Impact Description, Severity, Risk |
| Gộp bảng theo (Resource, Impact Type) | Thêm scenario cùng cặp thì nối vào bảng cũ; khác cặp thì bảng riêng |
| Dạng Risk | `[hậu quả] - [lý do]` hoặc `None identified. [lý do]`; không chép câu mẫu |
| Công cụ `write_impact_table.py` | Giữ các chế độ `append-table`, `patch-field`, `set-no-impact` và các guard (trùng bảng, nội dung xuống dòng thật); chạy `py -3 -I`, chỉ stdlib |
| Ghi ra bản sao, không sửa tệp nguồn | Bản sao nằm trong `output/` |
| Self-check theo từng bước, văn phong tiếng Anh cho trường chuẩn | Không "e.g.", không gạch chéo giữa hai động từ |

## 2. Changed (đổi để hợp app cá nhân Android)

| # | Đổi gì | Từ → Sang | Lý do |
|---|---|---|---|
| 1 | Bảng tra tài nguyên | Dữ liệu phần cứng/hệ điều hành/bus của hệ thống ô tô → 25 dòng dữ liệu Android thật cho LiveApp (7 phần cứng, 11 hệ điều hành, 3 truyền thông, 4 bộ nhớ/lưu trữ), thêm cột "Android gate" (luật nền tảng thật) | Ràng buộc 1 và 3 của chủ dự án |
| 2 | Loại tác động | Hai loại cũ → `Usage` / `Constraint` (khớp umbrella), kèm 3 phép thử có bằng chứng: C1 ngân sách đo được, C2 tính liên tục, C3 lệnh cấm cứng | Umbrella dùng Usage/Constraint nhưng không định nghĩa; cần quy tắc kiểm được |
| 3 | Severity | Bảng cố định hai dòng → Usage = Low; Constraint = Medium; Constraint = High khi scenario Critical hoặc trích C-1..C-4/BR-004; `check` kiểm lại | Giữ tinh thần "tra bảng, không cảm tính", thích ứng loại mới |
| 4 | Risk | Một lăng kính → Lens 1 (mặc định, hậu quả của việc thực thi lên tài nguyên) và Lens 2 (luật nền tảng Android: Doze, OEM kill, foreground service, audio focus, quyền bị thu hồi) với 3 điều kiện chặt | Android có luật nền tảng chủ động chặn/giết; cần chỗ ghi nhưng không trượt sang "máy không đủ khả năng" |
| 5 | Nhóm Communication | Khái niệm bus vật lý của xe → mạng IP (HTTPS tới Supabase Edge Function), Google Play Billing, trạng thái kết nối; IPC cục bộ và profile Bluetooth xếp vào OS | Android không có khái niệm bus xe; Live Mode offline nên 5.3 của Function Live thường "No impact identified." |
| 6 | Phím media Bluetooth | Không có → liên kết vô tuyến ở 5.1 (Speaker / Bluetooth headset output), xử lý phím ở 5.2 `MediaSession` | Yêu cầu của chủ dự án (MediaSession thuộc OS); khác guideline umbrella, xem mục 5 |
| 7 | Requirement ID | Gộp theo UC và ngoại lệ "(except ...)" → chỉ ID scenario đầy đủ; `,<br>` trong cùng Feature, `,<hr>` giữa Feature | Khớp `check_srs.py` của umbrella; SWE.2 truy vết scenario → tài nguyên |
| 8 | Loại trừ ở bước 2 | Thêm các luật 2c–2h: scenario không làm gì; chỉ vẽ UI của chính app (trừ giữ sáng màn hình/độ sáng/hướng); tài nguyên của Function khác; yêu cầu phủ định (chỉ luật cứng thành Constraint); RAM chỉ khi giữ tập dữ liệu; CPU chỉ khi SRS viết ngân sách thời gian thực | Giảm ghi thừa trong app một người dùng |
| 9 | Tool | Thêm chế độ `scenarios` (tóm tắt scenario, không đọc cả file), `reset-section` (ghi lại trên bản nháp mục 5 của umbrella), `check` (6 hàng, Severity, phủ scenario, `--exempt`, `--against` chỉ mục 5 và mục lục được đổi); giữ CRLF/LF và BOM; luật "trùng ID" nay theo cặp (Resource, Impact Type) thay vì Grep toàn file | Kiểm được tự động; luật cũ báo sai khi một scenario có nhiều bảng |
| 10 | Điều phối | Viết lại `SKILL.md`; 5 file bước viết lại tiếng Việt với ví dụ LiveApp; thêm `README.md` ngắn, `CLAUDE.md` (quy tắc, lệnh), `_COMMON/` (bản sao cục bộ 3 tệp dùng chung), `TEXT_PLAYBOOK.txt`, `sample/` | Ràng buộc 2, 5 và deliverables |
| 11 | Chính sách đầu ra | Thêm TEXT-ONLY (`DIAGRAM_MODE=text`): chỉ bảng chữ, không sơ đồ/ảnh | Ràng buộc 2 |

## 3. Deleted (chỉ ghi loại và số lượng; không archive)

Đếm bằng quét regex trên bản gốc (số xấp xỉ), sau đó quét lại thư mục mới: 0 kết quả cho cả bốn loại dưới đây (không tính `_COMMON/` và `sample/input/` vốn là tệp của chủ dự án).

| Loại dữ liệu bị xoá | Số lượng |
|---|---|
| Dòng tài nguyên trong bảng tra của hệ thống ô tô (phần cứng, lớp OS, bus, bộ nhớ) | 51 dòng trong 4 nhóm (21 + 12 + 10 + 8), kèm 4 định nghĩa nhóm và 1 mục ghi chú sử dụng |
| Định nghĩa "bus vật lý" và quy tắc ranh giới bus/IPC/profile | 1 định nghĩa, 1 cột đích (tên cột cũ), toàn bộ ví dụ minh hoạ đi kèm |
| Lịch sử thay đổi của dự án gốc | 12 mục phiên bản (≈190 dòng, ≈16 KB), thay bằng 4 dòng mới |
| Tên tính năng và tiền tố mã dự án gốc trong lịch sử/ví dụ | 4 tên tính năng khác nhau, 1 mẫu tiền tố mã dự án, ≈11 lần xuất hiện trong 4 tệp |
| Thuật ngữ phương tiện giao thông và thiết bị trên xe (các từ riêng của lĩnh vực ô tô) | ≈19 lần trong 3 tệp |
| Tên giao thức, bus và lớp trung gian đặc thù ô tô | ≈75 lần trong 7 tệp |
| Khối ví dụ và mẫu định dạng của bản gốc (khối trong rào mã) | 24 khối trong 7 tệp văn bản, cùng 10 dòng ví dụ tốt/xấu; đã viết lại bằng nội dung LiveApp (tính là xoá nội dung cũ) |
| Quy ước nén theo UC và ngoại lệ "(except ...)" của Requirement ID | 1 quy ước (xem mục 2, dòng 7) |
| Lịch sử Git của bản gốc | Không sao chép (thư mục `.git` không có trong thư mục làm việc; 27 tệp trong kho gốc) |

## 4. Dormant

Không có mục nào để ở trạng thái ngủ đông: skill gốc không sinh sơ đồ nên không có phần `DIAGRAM_MODE=puml` cần giữ; phần nén UC và loại "Change Behavior" đã xoá hẳn, không giữ lại.

## 5. Khác biệt với umbrella (`SWE1_Requirements_Analysis`; không sửa umbrella)

| # | Chủ đề | Umbrella (guideline §7, template, sample) | Skill này | Ghi chú |
|---|---|---|---|---|
| 1 | Severity | Chỉ nêu Low/Medium/High, không có quy tắc | Bảng cố định + `check` kiểm lại (Constraint = Medium hoặc High) | Mạnh hơn; đề nghị umbrella nhận quy tắc này nếu đồng ý |
| 2 | Định nghĩa Constraint | Chỉ nêu tên Usage/Constraint | Ba phép thử C1/C2/C3 có bằng chứng viết ra; thiếu bằng chứng thì Usage | Mạnh hơn |
| 3 | Dạng Impact Description | Bản nháp sample viết "The SW shall vibrate ..." (không có "use") | Bắt buộc "The SW shall use {Resource} to ..." | Theo đề bài của chủ dự án; `check_srs.py` không kiểm dạng này |
| 4 | Requirement ID | "ngăn nhóm MAIN/khác bằng `<hr>`" | `,<br>` trong cùng Feature, `,<hr>` giữa Feature; chỉ ID scenario | Cùng thẻ, khác tiêu chí chia nhóm |
| 5 | Phím media Bluetooth | Liệt kê dưới 5.3 Communication | 5.2 `MediaSession` (liên kết vô tuyến ở 5.1); 5.3 chỉ mạng IP, Play Billing | Theo yêu cầu của chủ dự án |
| 6 | Heading bảng | Sample dùng tiêu đề mô tả ("In-memory Term Index") | Tên tài nguyên chuẩn ("RAM") | Để gộp bảng và tra cứu ổn định |
| 7 | Phủ scenario | `check_srs.py` chỉ kiểm cấu trúc Section 5 | `check` kiểm mọi scenario được trích hoặc khai `--exempt`, Severity theo quy tắc, chỉ mục 5 và mục lục đổi | Mạnh hơn |
| 8 | Hàng CPU | Không có | `CPU (SoC compute)` chỉ khi SRS viết ngân sách thời gian thực; luôn Constraint | Cầu nối NFR hiệu năng với môi trường |
| 9 | Cách ghi | Skill SRS ghi trực tiếp vào `docs/SWE.1` | Ghi vào bản sao `output/`; chủ dự án quyết định chuyển lên | An toàn hơn, thêm một bước |
| 10 | Risk | Sample ghi "None identified. ..." | Hai lăng kính, dạng `[hậu quả] - [lý do]` | Tương thích |

`check_srs.py` của umbrella cho 0 lỗi, 0 cảnh báo trên bản sinh ra (xem mục 7), nên các khác biệt trên không phá vỡ tương thích.

## 6. Giả định của skill (ASSUMPTION; Open, chờ chủ dự án xét)

| ID | Quyết định | Phương án đã loại | Q-code |
|---|---|---|---|
| A-E01 | Impact Type chỉ Usage/Constraint với phép thử C1–C3 | Thêm loại thứ ba; để agent tự cảm | Q-des-E01 |
| A-E02 | Bảng Severity cố định (Low / Medium / High theo H-a, H-b) | Cho phép đổi tay; chỉ hai mức | Q-des-E02 |
| A-E03 | Risk có Lens 2 (luật nền tảng) với 3 điều kiện | Chỉ Lens 1 (bỏ sót Doze, OEM kill); Lens 2 không điều kiện | Q-des-E03 |
| A-E04 | Phím media Bluetooth ở 5.2 MediaSession | Ở 5.3 như guideline umbrella | Q-des-E04 |
| A-E05 | CPU là Resource chỉ khi có ngân sách thời gian thực viết ra, luôn Constraint C1 | Không có hàng CPU; CPU cho mọi scenario | Q-des-E05 |
| A-E06 | Vẽ UI của chính app không phải impact (trừ giữ sáng, độ sáng, hướng); RAM chỉ khi giữ tập dữ liệu | Ghi Screen/RAM cho mọi scenario | Q-des-E06 |
| A-E07 | Requirement ID chỉ ID scenario đầy đủ | Nén theo UC | Q-des-E07 |
| A-E08 | Ghi vào bản sao `output/`, chủ dự án quyết định chuyển | Ghi thẳng vào `docs/SWE.1` | Q-des-E08 |
| A-E09 | Dữ kiện Android trong bảng tra viết từ kiến thức nền (tới Android 14/15), chưa đối chiếu tài liệu chính thức; chỗ chưa chắc ghi `UNKNOWN` | Chờ có mạng mới viết | Q-des-E09 |

Q-des-E09 gợi ý: SWE.2 kiểm lại cột "Android gate" trước khi dựa vào.

## 7. Evidence (đã chạy thật; chi tiết trong `sample/EVIDENCE.md`)

| Lệnh | Kết quả |
|---|---|
| `powershell -NoProfile -ExecutionPolicy Bypass -File sample\run_sample.ps1` | exit 0: 6/6 scenario, 6 bảng dữ liệu + 2 câu "No impact identified.", `check` PASS (0 lỗi), `check_srs.py` của umbrella: 0 lỗi, 0 cảnh báo; chạy lại cho cùng SHA-256 |
| `powershell -NoProfile -ExecutionPolicy Bypass -File sample\negative_tests.ps1` | exit 0: 25 kiểm tra, mọi guard (Severity, Requirement ID cấp UC, bảng trùng, sai cột, Impact Type ngoài danh sách, phủ scenario, sửa ngoài mục 5, CRLF/BOM) và đường thành công cho 5.2/5.3 phản ứng đúng thiết kế |
| `check_srs.py` trên bản input (bản nháp mục 5 của umbrella) | 0 lỗi, 0 cảnh báo (đối chứng) |
| So sánh SHA-256 bản sao input và tệp umbrella | Giống hệt; tệp umbrella không bị sửa |
| `py -3 -I tools\export_text_bundle.py --out <thư mục tạm> [--verify]` | `TEXT_PLAYBOOK.txt` của skill này được cắt 2 phần Teams; ghép lại khớp 100% |
| Quét rò rỉ dữ liệu gốc | 0 kết quả (4 loại ở mục 3) |

## 8. Known gaps

- Dữ kiện Android (mức API, quy tắc foreground service/Doze/quyền) KHÔNG được đối chiếu với tài liệu chính thức (không có mạng); trạng thái thư viện `security-crypto` và cách phát hiện "tự khởi chạy" của hãng là `UNKNOWN`.
- Cổng xác nhận của chủ dự án chưa được chạy thật (không có người tương tác); các bước 1–4 của ví dụ do agent dựng và ghi ở `sample/WORKED_EXAMPLE_5_STEPS.md`.
- Mới thử trên MỘT Function (LiveGuardian); chưa thử Function có nhiều Feature và nhiều bảng 5.2/5.3 (LiveSessionLifecycle, Billing). Đường ghi bảng vào 5.2 và 5.3 chỉ được thử bằng dữ liệu giả lập trong `negative_tests.ps1`, không phải phân tích thật.
- `check_srs.py` của umbrella không đánh giá nội dung Impact Description/Risk; chất lượng nội dung chỉ do cổng xác nhận và self-check bảo vệ.
- `CPU (SoC compute)` làm tài nguyên và quy tắc Severity cần chủ dự án xét (A-E02, A-E05).
- `TEXT_PLAYBOOK.txt` ≈ 15,7 nghìn ký tự, trên mục tiêu 12 nghìn nhưng dưới trần 16 nghìn; phần lớn là bảng tra Android (lõi của skill). Chưa dán thử vào MS Teams/Outlook thật.
- Chỉ chạy trên Windows 11 + PowerShell 5.1; không có Kotlin/Gradle trong phạm vi skill.
