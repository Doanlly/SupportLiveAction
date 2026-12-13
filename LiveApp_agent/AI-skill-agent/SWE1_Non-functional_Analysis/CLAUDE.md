# SWE.1 Non-functional Analysis — LiveApp (Trợ lý Đạo diễn Livestream)

> Skill này viết **mục 4** của `LD_SWE1_<Function>_SRS.md`; điều phối chính (intake, registry, review, truy vết) nằm ở `../SWE1_Requirements_Analysis/`, mục 1–3 ở skill Functional.
> Đọc ngay khi bắt đầu: `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`, `_COMMON/ADAPTATION_MAP.md`, rồi `SKILL.md`.

## Quy tắc cứng
- `DIAGRAM_MODE = text` (bắt buộc): không `.puml/.png/.svg/mermaid`/ảnh; mọi kết quả là Markdown văn bản/bảng.
- **Không có tài liệu đặc tả ngoài.** Nguồn duy nhất: SRS nguồn v1.0 (`C:\AZ_Project\LiveApp\Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md`, **chỉ đọc**) + registry + `LIVEAPP_PROFILE`. Thiếu dữ kiện → tự quyết, ghi `ASSUMPTION A-nnn` + `Qn` vào QA Log; `T.B.D` chỉ cho quyết định sản phẩm (`Q-prod`, Phụ lục D).
- Acceptance Criteria luôn đo được: `shall` + con số + đơn vị + điều kiện đo. Số nguồn giữ nguyên văn; số tự đặt phải có `⚠️ Not yet confirmed (Qn)` + `A-nnn`.
- Không ghi `A-nnn` vào hàng `Source reference` (công cụ truy vết của umbrella đọc nó là mã nguồn lạ); chỉ trích mã thật `NFR-/FR-/BR-/AC-/C-/BG-`.
- Chat với chủ dự án bằng tiếng Việt; câu chuẩn tắc tiếng Anh (`The SW shall …`); diễn giải/ghi chú/QA tiếng Việt.
- Không gửi gì cho ai, không mạng, không git commit/push. Không sửa SRS nguồn, template `input/`, hay file của agent khác.
- Python: `py -3 -I <script>` (stdlib; `python` có thể là shim Microsoft Store). Xoá `__pycache__` khi xong.

## Lệnh
| Lệnh | Việc |
|---|---|
| `/swe1-nfr <Function>` | Chạy 5 bước, dừng chờ duyệt sau mỗi bước (xem `SKILL.md`) |

## File
| File | Vai trò |
|---|---|
| `SKILL.md` | Điều phối 5 bước, nguyên tắc cốt lõi |
| `steps/step1..5-*.md` | Quy tắc quyết định, bảng tra (category, Verification, Priority), ví dụ, self-check 1–23 |
| `tools/write_nfr_entry.py` | Ghi/kiểm/chèn mục 4 (7 mode; từ chối ghi khi sai khuôn) |
| `input/non_functional_template.md` | Khung fragment 4.1–4.6 (không sửa) |
| `sample/` | Ví dụ LiveGuardian + `EVIDENCE.md` (lệnh và kết quả đã chạy thật) |
| `TEXT_PLAYBOOK.txt` | Bản văn bản thuần để dán vào MS Teams/Outlook cho agent nhỏ |

## Bố cục I/O
Đọc: `../../docs/SWE.1/_work/function_registry.md`, `../../docs/SWE.1/LD_SWE1_<Function>_SRS.md`, `../../docs/SWE.1/QA/LD_SWE1_QA_Log.md`. Ghi: `output/LD_SWE1_<Function>_NFR.md` (fragment), rồi chèn vào SRS Function (sau khi chủ dự án duyệt), thêm dòng QA Log. Đầu ra được `SWE2_Architecture_Design_Generator` đọc qua SRS: giữ nguyên heading `4.x`, khối 2 cột `| ID | LD_NFR_… |` và tên hàng.
