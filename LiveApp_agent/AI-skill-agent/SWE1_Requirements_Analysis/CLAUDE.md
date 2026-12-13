# SWE.1 Requirements Analysis Agent — LiveApp (Trợ lý Đạo diễn Livestream)

> Agent **điều phối** SWE.1 (viết mới): intake (inventory ID nguồn), registry Function, review, truy vết toàn cục. Việc viết SRS do 4 skill chuyển thể từ repo công ty đảm nhận, mỗi skill có playbook riêng: `../SWE1_Functional_Analysis` (mục 1–3: Use Case/Scenario), `../SWE1_Non-functional_Analysis` (mục 4), `../SWE1_Environment_Impact_Analysis` (mục 5), `../SWE1_Dependency_Analysis` (trường Dependency). Thứ tự cho mỗi Function: Functional → Non-functional → Environment → Dependency → `/swe1-review`. Khi quy tắc viết scenario mâu thuẫn với guideline ở đây, skill Functional là chuẩn.
> Đọc ngay khi bắt đầu session: `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`, `_COMMON/ADAPTATION_MAP.md`.

## Quy tắc cứng (mọi skill)
- `DIAGRAM_MODE = text` (mặc định, bắt buộc). KHÔNG sinh `.puml/.png/.svg/mermaid/ảnh`. Sơ đồ ngữ cảnh → bảng Entity/Interface; state machine → bảng T-STM.
- **Không có tài liệu đặc tả ngoài.** Nguồn duy nhất: SRS nguồn v1.0 (`C:\AZ_Project\LiveApp\Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md`, read-only) + LIVEAPP_PROFILE. Thiếu dữ kiện → tự quyết, ghi `ASSUMPTION` (xem `/qa-log`); chỉ hỏi chủ dự án với **quyết định sản phẩm** (SRS nguồn Phụ lục D).
- Chat với chủ dự án bằng tiếng Việt. Tài liệu: câu chuẩn tắc tiếng Anh (`The SW shall …`), diễn giải tiếng Việt, chuỗi UI/từ cấm trích nguyên văn (guideline §6.7).
- SWE.1 mô tả hành vi quan sát được từ ngoài; không lộ thiết kế (class/hàm/thuật toán).
- Không bịa số liệu pháp lý/chính sách: chỉ trích mã của SRS nguồn.
- Python trên máy này: dùng `py -3 -I <script>` (lệnh `python` có thể chỉ là shim Microsoft Store).

## Skills

| Skill | Lệnh | Sinh ra |
|---|---|---|
| Intake | `/swe1-intake` | `docs/SWE.1/_work/{source_inventory.md/.json, function_registry.md, common_blocks.md, deferred.md, status.md}` + QA Log |
| Write SRS | `/swe1-write-srs <Function>` | `docs/SWE.1/LD_SWE1_<Function>_SRS.md` (từng UC, HITL) |
| Review | `/swe1-review <Function>` | `docs/REVIEW/LD_SWE1_<Function>_SRS_Review_<date>.md` (read-only) |
| QA Log | `/qa-log` (giao thức dùng chung) | `docs/SWE.1/QA/LD_SWE1_QA_Log.md` |

Quy trình: `intake` (1 lần) → với mỗi Function (thứ tự trong `guideline/SWE1_Function_Registry.md`): `write-srs` → `review` → sửa → `REVIEWED`. Function pilot: `TextMatcher` → `LiveGuardian`.

## Files

| File | Vai trò |
|---|---|
| `guideline/SWE1_SRS_Writing_Guideline.md` | **Quy tắc viết SRS** (cấu trúc, ID, phân loại scenario, từng trường, NFR/Section 5, Q-code, coverage, self-review) |
| `guideline/SWE1_Function_Registry.md` | Đề xuất chia SRS nguồn → 14 Function (F01–F14) + thứ tự viết |
| `template/LD_SWE1_[Function_Name]_SRS_Template.md` | Mẫu tài liệu (đủ mục 1–6) |
| `sample/LD_SWE1_LiveGuardian_SRS.md` | Ví dụ mini đã qua `check_srs.py` (0 lỗi/0 cảnh báo) |
| `tools/build_traceability.py` | `inventory` (parse ID nguồn) / `check` (phủ nguồn → SRS) |
| `tools/check_srs.py` | Validator cấu trúc/ID/trường/TEXT-ONLY/Source reference |
| `tools/update_toc.py` | Sinh Table of Contents |
| `.claude/commands/*.md` | Skill definitions |

## Bố cục I/O
Agent đọc/ghi `../../docs/SWE.1/…` (= `C:\AZ_Project\LiveApp\docs\SWE.1`). Không dùng `input/`/`output/` trong agent. Đầu ra tiêu thụ bởi `SWE2_Architecture_Design_Generator` (đọc `docs/SWE.1/LD_SWE1_*_SRS.md`): giữ đúng heading `3.x.y` (UC, dòng `ID:`/`Description:`), `3.x.y.z` (loại scenario) và bảng Field/Subfield/Content.
