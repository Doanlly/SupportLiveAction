---
name: ld-srs-functional-analysis
description: >
  Dùng skill này khi cần viết các mục 1-3 của SRS (SWE.1) cho MỘT Function của app "Trợ lý Đạo diễn Livestream" (mã LD):
  chuyển SRS nguồn v1.0 (FR-/NFR-/BR-/AC-/C-, màn hình S01-S14) thành Use Case -> Scenario (Main/Alternate/Edge/Exception)
  theo định dạng Given/When/Then. Trigger: "phân tích function", "viết SRS function", "tạo usecase", "tạo scenario",
  "viết scenario", "SWE.1 functional analysis".
---

# Skill: LD SRS Functional Analysis (SWE.1, mục 1-3)

## Mục đích
Viết phần **Introduction, System Context, Functional Requirements** (UC -> Scenario, Condition Definition) của file `docs/SWE.1/LD_SWE1_<Function>_SRS.md` cho 1 Function, theo quy trình 5 bước có chủ dự án confirm từng bước. Đầu ra được SWE.2/SWE.3 đọc nên format cố định.

## Phân vai (quan trọng)
| Thành phần | Vai trò |
|---|---|
| Umbrella `SWE1_Requirements_Analysis` | INTAKE (inventory ID nguồn, function registry), REVIEW, traceability toàn cục. Skill này **chỉ đọc** registry/guideline/template của umbrella |
| **Skill này** | Viết mục 1-3 cho 1 Function: Feature Grouping, phân tích, UC, Scenario, ghi file, coverage |
| Skill anh em | Mục 4 (NFR), mục 5 (ảnh hưởng môi trường vận hành), trường `Dependency`. Skill này để placeholder `Chưa phân tích — chờ skill ...` và `Dependency = T.B.D` |

## Nguyên tắc bắt buộc 1: Nguồn dữ kiện và ASSUMPTION (thay cho "No Fabrication")
Không có tài liệu khách hàng. Nguồn dữ kiện duy nhất: **SRS nguồn v1.0** của app (`C:\AZ_Project\LiveApp\Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md`, **read-only**) + `_COMMON/LIVEAPP_PROFILE.md` + câu trả lời của chủ dự án đã ghi trong QA Log.

1. **Fact** (giá trị, ngưỡng, chuỗi UI, màu, trạng thái, ràng buộc pháp lý) → chỉ lấy từ SRS nguồn; trích đúng ID (FR-/NFR-/BR-/AC-/C-/Snn). Không bịa số liệu pháp lý/chính sách.
2. Nguồn không nêu mà SRS cần (ngưỡng thời gian, tên trạng thái, nhánh lỗi, cách tách scenario) → agent **tự quyết**, viết **cụ thể** (không để trống) và ghi **ASSUMPTION `A-nnn`** vào `docs/SWE.1/QA/LD_SWE1_QA_Log.md` kèm mã câu hỏi `Q-spec-nn` / `Q-beh-nn`; trong SRS đánh dấu `⚠️ Not yet confirmed (Qn): ... ASSUMPTION A-nnn (Q-code)`.
3. **Không bao giờ** để `Then` / `Output Data` / `AC` là `T.B.D`. `T.B.D` chỉ dành cho **quyết định sản phẩm của chủ dự án** (`Q-prod-nn`, SRS nguồn Phụ lục D) và field `Dependency` (do skill anh em điền).
4. Không dừng cả luồng chỉ vì thiếu dữ kiện: tự quyết + ghi A-nnn, hỏi chủ dự án gộp ở cổng confirm của bước đó.

## Nguyên tắc bắt buộc 2: Trình bày cho chủ dự án bằng ngôn ngữ nghiệp vụ
Mọi nội dung hỏi/trình bày để review (bảng xác nhận, câu hỏi, cảnh báo, lý do đề xuất) phải hiểu được bởi người không biết cấu trúc nội bộ của skill. Luôn diễn giải *điều được kiểm tra* và *hệ quả* trước; tên rule/check/bước nội bộ (`CV5`, `CV5-Lite`, `CV6`, `TR3`, `tín hiệu E`, `Pattern 3`, `Split Check`, `User Goal Test`, `Bước 2b`...) đặt **trong ngoặc sau phần diễn giải**. Cấm để tên rule đứng một mình.
Áp dụng cho chat và các file phụ (`_analysis_log`, `_progress`, QA Log). File SRS output chặt hơn: **không được** chứa tên rule kể cả trong ngoặc (xem `prompts/04_mapping.md`).

## Nguyên tắc bắt buộc 3: TEXT-ONLY, ngôn ngữ
- `DIAGRAM_MODE = text`. Không sinh `.puml/.png/.svg/mermaid`/ảnh. Sơ đồ ngữ cảnh -> bảng Entity/Interface; state machine -> bảng T-STM (định nghĩa trong `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`). Phương pháp vẽ sơ đồ trong skill `system-context` được giữ nhưng đầu ra luôn là bảng.
- Câu chuẩn tắc (Given/When/Then, AC, `The SW shall ...`, ID) tiếng Anh; giải thích/ghi chú/QA tiếng Việt; chuỗi UI và từ cấm trích nguyên văn tiếng Việt.
- Python: chỉ `py -3 -I <script>` (stdlib). Không network, không git commit/push.

## Files

**templates/**
| File | Vai trò |
|---|---|
| `srs_template.md` | Khuôn SRS (mục 1-6; skill này điền 1-3, placeholder 4/5, bảng traceability mục 6) |
| `srs_id_rule.md` | Quy tắc ID UC/Scenario/NFR, tên file, bảng Function/Feature |
| `SWE.1_Guideline.md` | Guideline viết UC và Scenario (Step 1-4.6) |
| `scenario_format_rules.md` | Quy tắc format bảng Scenario (23 field, State vs Data, Then vs Output, AC, Source reference) + quy trình ghi file |
| `qa_log_template.md` | Mẫu QA Log (A-nnn / Q-spec / Q-beh / Q-prod) |

**Input (đọc, không sửa)**
| Nguồn | Vai trò |
|---|---|
| SRS nguồn v1.0 (đường dẫn ở trên) | Fact: ID FR/NFR/BR/AC/C, §5.2 trạng thái phiên, bảng màn hình S01-S14, Phụ lục A/B/D |
| `SWE1_Requirements_Analysis/guideline/SWE1_Function_Registry.md` | Function -> Feature gợi ý, ID, màn hình |
| `docs/SWE.1/_work/source_inventory.md` (nếu có) | Danh sách ID chuẩn của umbrella intake |
| `docs/SWE.1/LD_SWE1_*_SRS.md` của Function khác | Cross-Function check (chỉ đọc) |

**tools/** (chạy bằng `py -3 -I tools/<tên>.py`; mọi tool stdlib, UTF-8)
| Tool | Bước | Vai trò |
|---|---|---|
| `check_requirement_coverage.py` | 0 (`--list-ids`), 3/4 (coverage) | Liệt kê ID nguồn trong phạm vi (`--scope-ids`); đối chiếu ID đã cite trong cột `Source reference` của SRS. Hard gate (exit 1 = chặn) ở Feature cuối; Uncited hoặc ID chỉ có ở mục 6 là cảnh báo |
| `write_scenario_field.py` | 3/4/5 | Ghi/sửa 1 Scenario block (modes update/append/patch-field, `--dry-run`, chặn trùng ID) — không Read+Edit trực tiếp file SRS |
| `generate_toc.py` | 4 | Sinh/cập nhật Table of Contents (marker `TOC:BEGIN/END`, tương thích umbrella `update_toc.py`); `--check` |
| `check_context_tables.py` | 4 | Kiểm mục 2: bảng Entity/Interface/Scope/T-STM, tham chiếu IF, không có sơ đồ |
| `check_screen_coverage.py` | 4 (soft) | Đối chiếu Screen Snn dùng trong SRS với bảng S01-S14 của SRS nguồn (`--expect S10`) |

Kiểm cấu trúc cuối: `py -3 -I ..\SWE1_Requirements_Analysis\tools\check_srs.py docs\SWE.1\LD_SWE1_<Function>_SRS.md` -> 0 lỗi.

## Quy trình bắt buộc: 5 bước tuần tự (theo FEATURE)
```
[BƯỚC 0] Nhận Function -> đọc SRS nguồn -> Feature Grouping -> confirm input   (prompts/00_input.md)   -> chờ chủ dự án
[BƯỚC 1] Phân tích Feature đã chọn                                             (prompts/01_analyze.md) -> chờ
[BƯỚC 2] Tạo Use Case                                                          (prompts/02_usecase.md) -> chờ
[BƯỚC 3] Tạo Scenario Main/Alternate/Edge/Exception                            (prompts/03_scenario.md) -> chờ
[BƯỚC 4] Mapping vào SRS, kiểm tra, export, điền mục 1/2 ở Feature cuối         (prompts/04_mapping.md) -> chờ
OUTPUT: docs/SWE.1/LD_SWE1_<Function>_SRS.md (1 file riêng cho Function)
```
**KHÔNG BAO GIỜ** tự sang bước tiếp theo khi chưa có confirm. Mặc định confirm theo UC; confirm theo từng scenario là tùy chọn (chủ dự án yêu cầu).

**Bước 5 — Resolve (on-demand, ngoài luồng chính)** (`prompts/05_resolve.md`): gọi khi chủ dự án trả lời một `A-nnn`/`Q-` trong QA Log, hoặc trước review cần đóng các mục còn mở. Quét -> đánh giá tác động L1-L4 -> preview -> patch -> kiểm lan truyền -> ghi log -> nâng version.

## Quy tắc ánh xạ (rút gọn; chi tiết ở các file nêu)
- **Feature** = cụm UC candidate cùng bản chất hành vi (Step 0); tên Feature = tên đại diện, dạng `PascalCase` trong ID (`GuardianAlert`).
- **UC** = đúng 1 User Goal (User Goal Test, `01_analyze.md`); không mặc định 1 FR = 1 UC. Naming: `02_usecase.md`.
- **Scenario**: loại, đặc trưng Given/Then: `03_scenario.md`; format 23 field: `scenario_format_rules.md`; GIVEN/THEN tuyến tính, không IF/ELSE: `SWE.1_Guideline.md`.
- **Source reference** phải dẫn ID thật trong SRS nguồn; mỗi ID FR/NFR/BR/AC/C trong phạm vi phải được cite ít nhất 1 lần hoặc nằm trong danh sách loại trừ có lý do.
- **Giữ nguyên cấu trúc mục 3 để SWE.2 đọc được:**
```
3. Functional Requirements
  3.1 Condition Definition
  3.N [Feature Name]                    (N từ 2)
    ### [UC name]  + dòng  ID: LD_<Feature>_UC_nnn  + Description: The SW shall ...
    #### Main / Alternate / Edge / Exception Scenario   (heading luôn có; bảng nếu có, "None. <lý do>" nếu không)
    ##### [Scenario title]  -> bảng | Field | Subfield | Content |
```

## Template mapping (tóm tắt)
- Function mới: tạo `docs/SWE.1/LD_SWE1_<Function>_SRS.md` từ `templates/srs_template.md`; điền 3.1 Condition Definition, 3.2 trở đi cho Feature. Section 1 điền 1 lần ở Feature cuối; Section 2 (System Context, dạng bảng) theo skill `.claude/skills/system-context`; Section 4/5 giữ placeholder chờ skill anh em.
- Feature tiếp theo của cùng Function: append `3.N` vào file đã có, thêm hàng Record of Change; không tạo file mới.
- File làm việc (không phải sản phẩm giao): `docs/SWE.1/_work/<Function>_progress.md`, `<Function>_analysis_log.md`, `<Function>_multicase.txt`; QA: `docs/SWE.1/QA/LD_SWE1_QA_Log.md`.

## Quy trình cập nhật skill
Mỗi thay đổi file trong skill: (1) preview thay đổi (file nào, thêm/sửa/xóa gì) và chờ confirm; (2) ghi từng file, báo ngay file nào đã ghi; (3) cập nhật `CHANGELOG.md` (5 dòng gần nhất). Không tạo zip/release.

## Đọc thêm
`prompts/00_input.md` ... `05_resolve.md`; `.claude/skills/system-context/SKILL.md` (mục 2); `ADAPTATION_REPORT.md` (khác biệt với bản gốc và umbrella); `TEXT_PLAYBOOK.txt` (bản text để dán Teams/Outlook).
