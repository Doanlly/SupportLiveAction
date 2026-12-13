---
tags: [skill-creator]
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Chạy PHASE_B (dynamic-design) cho component `live-engine` (DIAGRAM_MODE mặc định = text) nhưng chỉ cho một sequence: `SEQ_LD_LiveTeleprompter_UC_001_Main_AdvanceOnMatch_DD` (scenario `LD_LiveTeleprompter_UC_001_SC_MAIN_001` — người bán đọc tuần tự kịch bản, khi con trỏ khớp vượt hết câu hiện tại thì câu kế tiếp cuộn lên vùng đọc; SWE.2 `LD_LiveTeleprompter_UC_001_SQ_001`; nguồn hành vi: SRS nguồn FR-LIVE-002, BR-006, AC-LIVE-002, màn Live Mode S10). Sequence phải đi từ giọng nói (partial của ASR) tới LiveScreen cuộn câu kế tiếp và mapping được với code (chưa có code thì đánh dấu NEW). Không có tài liệu spec nào khác ngoài SRS/SAD: tự thiết kế phần thiếu (tên UseCase căn chỉnh, UiState) và ghi ASSUMPTION vào QA Log.
