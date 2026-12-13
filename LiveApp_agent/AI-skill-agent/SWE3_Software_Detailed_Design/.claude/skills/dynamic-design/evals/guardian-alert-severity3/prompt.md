---
tags: [skill-creator]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Chạy PHASE_B (dynamic-design) cho component `live-engine` (module Gradle `live-engine`, dùng DIAGRAM_MODE mặc định = text) nhưng chỉ cho một sequence: viết lại `SEQ_LD_LiveGuardian_UC_001_Main_AlertSeverityThree_DD` (scenario `LD_LiveGuardian_UC_001_SC_MAIN_001` — người bán nói "trị dứt điểm" trong lúc đang Live, app báo severity 3; SWE.2 `LD_LiveGuardian_UC_001_SQ_001`; nguồn hành vi: SRS nguồn FR-LIVE-005/006, AC-LIVE-006, màn Live Mode S10). Sequence phải đi tới UiState/UiEffect của LiveScreen và mapping được với code (nếu `src/live-engine/` chưa có code thì đánh dấu NEW, không dừng). Tôi không có tài liệu đặc tả màn hình hay interface nào ngoài SRS/SAD: hãy tự thiết kế phần thiếu và ghi ASSUMPTION vào QA Log.
