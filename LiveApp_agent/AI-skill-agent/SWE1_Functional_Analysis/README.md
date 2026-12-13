# LD SRS Functional Analysis (SWE.1, mục 1-3) — LiveApp

Skill AI viết phần **Introduction / System Context / Functional Requirements** của SRS cho app "Trợ lý Đạo diễn Livestream" (mã `LD`): từ SRS nguồn v1.0 (FR-/NFR-/BR-/AC-/C-, màn hình S01-S14) sinh Use Case -> Scenario (Main/Alternate/Edge/Exception, Given/When/Then, 23 field). Quy trình 5 bước, chủ dự án confirm từng bước. Đầu ra chỉ là text/Markdown (không sơ đồ/ảnh).

## Dùng nhanh
1. Mở Claude Code tại thư mục này; nói: "Viết SRS Function LiveGuardian" (Function phải có trong `SWE1_Requirements_Analysis/guideline/SWE1_Function_Registry.md`).
2. Agent chạy Bước 0 -> 4 theo `SKILL.md` + `prompts/`; mỗi cổng dừng chờ bạn confirm. Giá trị nguồn không nêu -> agent tự quyết và ghi `A-nnn` vào `docs/SWE.1/QA/LD_SWE1_QA_Log.md`; chỉ hỏi bạn các quyết định sản phẩm (`Q-prod`).
3. Kiểm tra: `py -3 -I tools/check_requirement_coverage.py --source-spec "<SRS nguồn>" --srs docs/SWE.1/LD_SWE1_<Function>_SRS.md --scope-ids "<ID>"`, rồi `py -3 -I ..\SWE1_Requirements_Analysis\tools\check_srs.py <srs.md>` (0 lỗi).
4. Dán vào Teams/Outlook (không có file): dùng `TEXT_PLAYBOOK.txt`.

## Cấu trúc
```
SKILL.md  CLAUDE.md  README.md  CHANGELOG.md  ADAPTATION_REPORT.md  TEXT_PLAYBOOK.txt
.claude/skills/system-context/SKILL.md   mục 2 System Context (bảng Entity/Interface/T-STM)
prompts/    00_input 01_analyze 02_usecase 03_scenario 04_mapping 05_resolve
templates/  srs_template srs_id_rule SWE.1_Guideline scenario_format_rules qa_log_template
tools/      check_requirement_coverage write_scenario_field generate_toc check_context_tables check_screen_coverage
sample/     LD_SWE1_LiveGuardian_SRS.md  LD_SWE1_QA_Log.md  EVIDENCE.md
_COMMON/    LIVEAPP_PROFILE  TEXT_ONLY_OUTPUT_POLICY  ADAPTATION_MAP (bản sao, chỉ đọc)
```

## Ràng buộc
- Nguồn fact duy nhất: SRS nguồn v1.0 (read-only) + `_COMMON/LIVEAPP_PROFILE.md`. Không network, không git commit/push.
- Umbrella `SWE1_Requirements_Analysis` giữ intake/review/traceability; skill anh em giữ mục 4, mục 5, `Dependency`.
- Python: `py -3 -I` (stdlib). Chi tiết thay đổi so với bản gốc/umbrella: `ADAPTATION_REPORT.md`.
