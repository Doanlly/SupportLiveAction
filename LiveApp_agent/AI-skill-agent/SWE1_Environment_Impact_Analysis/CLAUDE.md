# Quy tắc chạy skill Environment Impact Analyzer (SWE.1 — LiveApp / `LD`)

**Đọc trước (binding):** `_COMMON/LIVEAPP_PROFILE.md` (hồ sơ dự án, ràng buộc cứng) · `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` (chính sách text-only) · `_COMMON/ADAPTATION_MAP.md`. Khi resume sau context compaction: đọc `SKILL.md` để biết đang ở bước nào TRƯỚC khi làm việc còn dở.

## Quy tắc nền

1. **TEXT-ONLY** (`DIAGRAM_MODE=text`): chỉ bảng Markdown; không sơ đồ/ảnh/mermaid.
2. **Không có tài liệu khách hàng.** Dữ kiện môi trường lấy từ `input/operating-environment-fields-reference.md` + SRS nguồn + API Android thật. Phần thiếu: chọn phương án khuyến nghị, ghi `ASSUMPTION A-nnn` + Q-code vào QA Log; `T.B.D` chỉ cho quyết định sản phẩm của chủ dự án.
3. **Chiều phân tích duy nhất: Scenario → Environment.** Không đánh giá năng lực thiết bị, không ước lượng tiêu thụ tài nguyên, không bịa giải pháp thiết kế.
4. **Confirm sau mỗi bước** (STEP 1–4) và xác nhận Impact Record trước khi ghi (STEP 5).
5. **Không sửa SRS gốc.** Ghi vào bản sao trong `output/` bằng `tools/write_impact_table.py`; không sửa file ngoài thư mục skill này (đặc biệt `SWE1_Requirements_Analysis/`, `_COMMON/` gốc).
6. Không dùng mạng; không `git commit/push`; không gửi gì cho ai.
7. Ngôn ngữ: chat/ghi chú/QA tiếng Việt; Impact Description, Risk, `No impact identified. ...` tiếng Anh; ID giữ nguyên.

## Lệnh (chạy trong thư mục skill, Windows)

| Việc | Lệnh |
|---|---|
| Tóm tắt scenario | `py -3 -I tools/write_impact_table.py --mode scenarios --file <srs>` |
| Ghi bảng | `py -3 -I tools/write_impact_table.py --mode append-table --section 5.n --resource "<Resource>" --impact-type Usage\|Constraint --file <bản sao> --content-file <6 hàng>` |
| Kiểm cấu trúc | `py -3 -I tools/write_impact_table.py --mode check --file <bản sao> --against <srs gốc>` |
| Kiểm tương thích umbrella | `py -3 -I ../SWE1_Requirements_Analysis/tools/check_srs.py <bản sao>` |
| Chạy ví dụ | `powershell -ExecutionPolicy Bypass -File sample\run_sample.ps1` |

`python` trên máy này là shim Store: luôn dùng `py -3 -I`. Xoá `__pycache__` sau khi chạy.

## Tệp

`SKILL.md` điều phối · `steps/step1..5` · `input/operating-environment-fields-reference.md` · `tools/write_impact_table.py` · `sample/` ví dụ LiveGuardian · `TEXT_PLAYBOOK.txt` bản dán Teams/Outlook · `ADAPTATION_REPORT.md`.
