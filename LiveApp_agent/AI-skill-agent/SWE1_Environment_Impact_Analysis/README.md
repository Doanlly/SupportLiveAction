# Environment Impact Analyzer (SWE.1 — LiveApp)

Skill của app cá nhân **Trợ lý Đạo diễn Livestream** (mã `LD`, Android/Kotlin/Compose). Đọc các scenario đã viết trong SRS của **một Function** và điền **Section 5 "Operating environment impact analysis"** (5.1 Hardware, 5.2 Operating System, 5.3 Communication, 5.4 Memory / Storage): mỗi scenario **dùng (Usage)** hay **đặt ràng buộc (Constraint)** lên thành phần nào của môi trường Android, mức **Severity** và **Risk**. Kết quả là đầu vào cho SWE.2.

Không có tài liệu khách hàng: bảng tra tài nguyên là `input/operating-environment-fields-reference.md` (dữ kiện Android thật cho LiveApp). Đầu ra TEXT-ONLY (chỉ bảng Markdown, không sơ đồ/ảnh).

## Nguyên tắc

Chỉ phân tích chiều **Scenario → Environment**. Không đánh giá "máy có đủ khả năng không", không ước lượng CPU/RAM/pin/băng thông, không đề xuất giải pháp thiết kế. Số liệu chỉ lấy nguyên từ scenario/AC/NFR của SRS.

## 5 bước, dừng xác nhận sau mỗi bước

1. `steps/step1-extract-behavior.md` — Behavior, Action, Data.
2. `steps/step2-identify-environment-impact.md` — Environment Group, Resource.
3. `steps/step3-analyze-impact.md` — Impact Type (Usage/Constraint), Impact Description, Severity (bảng cố định).
4. `steps/step4-analyze-risk.md` — Risk.
5. `steps/step5-mapping-output.md` — ghi vào **bản sao** trong `output/` bằng `tools/write_impact_table.py`, rồi `check` + `check_srs.py`.

Điều phối chi tiết: `SKILL.md`. Chạy lại ví dụ LiveGuardian: `powershell -ExecutionPolicy Bypass -File sample\run_sample.ps1` (không mạng, không git).

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `SKILL.md`, `CLAUDE.md` | điều phối 5 bước; quy tắc chung |
| `steps/` | 5 file bước |
| `input/operating-environment-fields-reference.md` | tra cứu Resource Android (Hardware / OS / Communication / Memory-Storage) |
| `tools/write_impact_table.py` | `scenarios`, `reset-section`, `append-table`, `patch-field`, `set-no-impact`, `check` (stdlib, chạy `py -3 -I`) |
| `sample/` | ví dụ LiveGuardian: `input/`, `output/`, `work/`, `QA/`, `WORKED_EXAMPLE_5_STEPS.md`, `EVIDENCE.md` |
| `output/` | bản sao SRS đã điền Section 5 (SRS gốc không bị sửa) |
| `_COMMON/` | bản sao hồ sơ dự án, chính sách text-only, ADAPTATION_MAP |
| `TEXT_PLAYBOOK.txt` | bản thuần văn bản để dán MS Teams/Outlook |
| `ADAPTATION_REPORT.md` | báo cáo chuyển thể: giữ gì, đổi gì, xoá gì, khác umbrella |

## Cách dùng

Đặt/chỉ đường dẫn SRS đã có scenario (mặc định `../../docs/SWE.1/LD_SWE1_<Function>_SRS.md`), gọi `/environment-impact-analyzer` hoặc nói "environment impact analysis cho <Function>". File gốc không bao giờ bị sửa; chủ dự án quyết định có chuyển bản đã điền vào `docs/SWE.1` hay không.
