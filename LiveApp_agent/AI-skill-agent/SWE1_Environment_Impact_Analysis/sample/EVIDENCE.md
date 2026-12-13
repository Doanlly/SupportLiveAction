# EVIDENCE — kết quả chạy thật (SWE.1 Environment Impact Analysis, mẫu LiveGuardian)

Ngày chạy: 2026-12-13. Windows 11, PowerShell 5.1, `py -3 -I` (Python stdlib). Không dùng mạng, không git. Chạy từ thư mục skill `SWE1_Environment_Impact_Analysis`. Mọi dòng "kết quả" dưới đây được chép từ output thật của lần chạy cuối; mục "Chưa kiểm chứng" liệt kê phần KHÔNG được chứng minh.

## 1. Chạy ví dụ đầy đủ

Lệnh: `powershell -NoProfile -ExecutionPolicy Bypass -File sample\run_sample.ps1` → exit code 0.

| Bước | Lệnh (rút gọn) | Kết quả thực tế |
|---|---|---|
| Đọc scenario | `write_impact_table.py --mode scenarios` | `scenarios shown: 6 of 6` |
| Đặt lại Section 5 của bản sao | `--mode reset-section --section all --yes` | `OK reset-section 5.1,5.2,5.3,5.4` |
| 5.1.1 | `append-table --section 5.1` (Vibration Motor, Usage) | `OK append-table 5.1.1 :: Vibration Motor (Usage)` |
| 5.1.2 | `append-table --section 5.1` (CPU (SoC compute), Constraint) | `OK append-table 5.1.2 :: CPU (SoC compute) (Constraint)` |
| 5.2 | `set-no-impact --section 5.2` | `OK set-no-impact 5.2` |
| 5.3 | `set-no-impact --section 5.3` | `OK set-no-impact 5.3` |
| 5.4.1 | `append-table --section 5.4` (RAM, Usage) | `OK append-table 5.4.1 :: RAM (Usage)` |
| 5.4.2 | (Room / SQLite database, Usage) | `OK append-table 5.4.2 :: Room / SQLite database (Usage)` |
| 5.4.3 | (Room / SQLite database, Constraint) | `OK append-table 5.4.3 :: Room / SQLite database (Constraint)` |
| 5.4.4 | (Internal storage (app-private files), Usage) | `OK append-table 5.4.4 :: Internal storage (app-private files) (Usage)` |
| Mục lục | `..\SWE1_Requirements_Analysis\tools\update_toc.py` (chỉ trên bản sao) | `TOC updated: 36 entries` |
| Kiểm cấu trúc | `--mode check --file <bản sao> --against <input>` | `check: 6 table(s); scenarios 6: cited 6, exempt 0, uncovered 0` / `RESULT: PASS (0 error(s), 0 warning(s))` |
| Kiểm tương thích umbrella | `..\SWE1_Requirements_Analysis\tools\check_srs.py <bản sao>` | `== LD_SWE1_LiveGuardian_SRS.md: 0 error(s), 0 warning(s)` |

Kết quả `sample\output\LD_SWE1_LiveGuardian_SRS.md` (Section 5): 6 bảng dữ liệu (5.1.1, 5.1.2, 5.4.1, 5.4.2, 5.4.3, 5.4.4) + 2 câu "No impact identified." (5.2, 5.3). SHA-256 của bản sao sinh ra: `D5015FDC91AFA1D3D72CFA87E9482F64838677521D40D4A1DCD682B126E97E1F`; chạy lại `run_sample.ps1` cho đúng cùng giá trị này (có tính lặp lại).

## 2. SRS gốc không bị sửa

| Tệp | SHA-256 |
|---|---|
| `SWE1_Requirements_Analysis\sample\LD_SWE1_LiveGuardian_SRS.md` (umbrella) | `C20A102652BE3C9E3DD6FFCEF3A8F5AA6119CADE9007DD49FC5FD6981701E498` |
| `sample\input\LD_SWE1_LiveGuardian_SRS.md` (bản sao làm input) | `C20A102652BE3C9E3DD6FFCEF3A8F5AA6119CADE9007DD49FC5FD6981701E498` (giống hệt) |

Đối chứng: `check_srs.py` trên chính file input (Section 5 bản nháp của umbrella) cũng cho `0 error(s), 0 warning(s)` — tức bản của skill này không làm xấu đi kết quả kiểm của umbrella.

## 3. Thử nghiệm phủ định (guard của công cụ)

Lệnh: `powershell -NoProfile -ExecutionPolicy Bypass -File sample\negative_tests.ps1` → exit code 0, 25 dòng `OK`, 0 dòng `FAIL`, dòng cuối `ALL NEGATIVE TESTS BEHAVED AS DESIGNED`. Mỗi kiểm tra chạy trên bản sao trong thư mục tạm (đã xoá sau khi chạy); `sample\output\` không bị đụng tới (SHA-256 không đổi). Mỗi dòng: tình huống → phản ứng thực tế của công cụ.

| Mã | Tình huống | Phản ứng thực tế |
|---|---|---|
| N0 | bản sao hợp lệ | `check` exit 0, PASS |
| N1 | hạ Severity của bảng CPU (Constraint, scenario Critical) xuống Medium | `patch-field` chấp nhận như một chỉnh sửa; `check` exit 1: `Severity must be High (a cited scenario is Critical or cites C-1..C-4/BR-004), found Medium` |
| N2 | Requirement ID cấp UC thay vì ID scenario | exit 1: `Requirement ID must be scenario IDs joined by ',<br>' ... (no UC-level IDs, no spaces)` |
| N3 | thêm bảng thứ hai (RAM, Usage) | exit 1: `a table for "RAM" (Usage) already exists in 5.4 - use patch-field to merge` |
| N4 | cột `HW Element` dùng trong 5.4 | exit 1: `rows must be exactly [... 'Resource Type' ...] in this order` |
| N5 | `--impact-type "Change Behavior"` | exit 2 (argparse từ chối giá trị ngoài Usage/Constraint) |
| N6, N7 | Usage + Medium; Constraint + Low | exit 1: `Usage must have Severity Low`; `Constraint must have Severity Medium or High` |
| N8a, N8b | Impact Description không bắt đầu "The SW shall use "; Risk "None identified." không kèm lý do | exit 1 cả hai, đúng thông báo |
| N9a, N9b | `set-no-impact` lên 5.1 đã có bảng; `reset-section` không có `--yes` | exit 1: `Refusing to overwrite: section 5.1 already has 2 table(s).`; `pass --yes to confirm` |
| N10 | sửa một chữ ngoài Section 5 của bản sao | `check --against` exit 1: `text outside Section 5 / TOC differs from --against` |
| N11a–c | scenario EXCEPTION_001 không được bảng nào trích; khai `--exempt`; khai `--exempt` cho scenario đã được trích | exit 1 (`uncovered 1`); exit 0 (PASS, `exempt 1`); exit 1 (`is cited in [...] - it is not 'no impact'`) |
| N12 | để nguyên placeholder `Pending environment impact analysis.` ở 5.3 | exit 1: `still the placeholder` |
| N13a–c | tệp CRLF + BOM: `patch-field`, rồi kiểm BOM/LF, rồi `check` | exit 0; `BOM kept=True, bare LF count=0`; `check` PASS |
| N14a–d | đường thành công: thêm bảng vào 5.2 (Foreground Service (microphone), Constraint, High) và 5.3 (HTTPS network (Wi-Fi or cellular), Usage, Low) bằng dữ liệu giả lập, rồi `check`, rồi `check_srs.py` | `OK append-table 5.2.1`, `OK append-table 5.3.1`; `check: 8 table(s); scenarios 6: cited 6 ... PASS`; `check_srs.py`: `0 error(s), 0 warning(s)` |

## 4. TEXT_PLAYBOOK.txt, quét rò rỉ, dọn dẹp

| Việc | Kết quả thực tế |
|---|---|
| Đo kích thước và cấu trúc (script Python tạm ngoài thư mục skill) | 15.770 ký tự (18.258 byte UTF-8), 162 dòng, LF, không BOM; 10 mục `## n.` đúng thứ tự (1 ROLE & GOAL ... 10 HAND-OFF) cùng 3 mục con `## 5.n`; mục lớn nhất (2 CONTEXT) 3.909 ký tự, đều ≤ 6.000; tổng ≤ 16.000 (cách trần 230 ký tự; trên mục tiêu 12.000) |
| Kiểm quy tắc định dạng | 0 lỗi: không bảng Markdown, không rào mã, không thẻ HTML, không ký tự dấu nhỏ hơn/lớn hơn và không tab ngoài `[BLOCK]`; không dòng nào trong `[BLOCK]` bắt đầu bằng `##` (heading cấp 3 trong khối được thay bằng ký hiệu `[H3]`, có chú giải ở đầu mục 6); 3 khối `[BLOCK]` cân đối |
| `py -3 -I tools\export_text_bundle.py --out <thư mục tạm>` rồi `--verify` (công cụ chung của repo, chỉ đọc nguồn, ghi ra thư mục tạm ngoài repo) | `01c_SWE1_ENV: 15770 ký tự / 18258 byte -> 2 phần Teams (+1 tin mở đầu), lớn nhất 7920 ký tự`; `OK 01c_SWE1_ENV: 2 phần, ghép lại khớp 100%` |
| Quét rò rỉ dữ liệu của dự án gốc (4 nhóm mẫu: mã/tiền tố dự án, tên tính năng gốc, thuật ngữ xe, tên giao thức/bus ô tô) trên toàn thư mục skill, trừ `_COMMON/` và `sample/input/` (tệp của chủ dự án) | 0 kết quả; `_COMMON/` và `sample/input/` cũng 0 kết quả |
| Dọn dẹp | Không còn thư mục `__pycache__`; không có `.git` trong thư mục skill |

## 5. Phạm vi và những điều CHƯA kiểm chứng

- `check_srs.py` của umbrella chỉ kiểm cấu trúc Section 5 (6 hàng, Impact Type, Severity, Risk, tồn tại ID). Nó KHÔNG đánh giá nội dung Impact Description hay lập luận Risk; phần đó chỉ do các bước 1–4 có xác nhận của chủ dự án và `check` của skill (cấu trúc, Severity theo quy tắc, phủ scenario) bảo vệ.
- Các bước 1–4 do agent thực hiện khi dựng ví dụ (`WORKED_EXAMPLE_5_STEPS.md`); cổng xác nhận của chủ dự án KHÔNG được chạy thật trong phiên này (không có người dùng tương tác).
- Dữ kiện Android trong `input\operating-environment-fields-reference.md` (mức API, quy tắc foreground service/Doze/quyền...) viết từ kiến thức chung, KHÔNG đối chiếu với tài liệu developer.android.com (không dùng mạng). Mục nào không chắc đã ghi `UNKNOWN`/cần xác minh.
- Skill mới chạy trên MỘT Function (LiveGuardian). Chưa chạy trên Function có nhiều Feature với nhiều mục 5.2/5.3 (ví dụ LiveSessionLifecycle, Billing).
- Chỉ kiểm trên Windows 11 + PowerShell 5.1. Không có Kotlin/Gradle trong phạm vi skill này.
- `TEXT_PLAYBOOK.txt` chưa được dán thử vào MS Teams/Outlook thật và chưa được một agent nhỏ chạy thử theo playbook; mới kiểm bằng script định dạng và công cụ export.
