# CHANGELOG — LD SRS Functional Analysis (LiveApp)

## v1.0.0 (LiveApp) — 2026-12-13
- Chuyển skill sang app cá nhân LD: nguồn fact = SRS nguồn v1.0 (FR-/NFR-/BR-/AC-/C-, S01-S14); thiếu dữ kiện -> `A-nnn` + QA Log; `T.B.D` chỉ cho Q-prod/Dependency.
- Đầu ra text-only (bảng Entity/Interface/T-STM); xóa mọi công cụ sinh sơ đồ/ảnh. Bỏ dữ liệu dự án gốc (input, extractor, tên file/dự án).
- Viết lại prompts 00-05, templates (+`qa_log_template.md`), tools (`check_requirement_coverage`, `write_scenario_field`, `generate_toc`, `check_context_tables`, `check_screen_coverage`).
- Thêm `sample/` (LiveGuardian + QA Log + EVIDENCE), `TEXT_PLAYBOOK.txt`, `ADAPTATION_REPORT.md`, `CLAUDE.md`.
