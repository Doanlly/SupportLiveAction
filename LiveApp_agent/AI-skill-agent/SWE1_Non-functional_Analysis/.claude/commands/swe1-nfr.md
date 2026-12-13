---
description: SWE.1 — soạn mục 4 (Non-functional Requirements) cho MỘT Function: 5 bước có duyệt, ghi bằng tools/write_nfr_entry.py. Usage: /swe1-nfr <FunctionName>
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, AskUserQuestion
---

# /swe1-nfr — Non-functional Analysis cho một Function

Đọc theo thứ tự: `_COMMON/LIVEAPP_PROFILE.md` → `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` → `SKILL.md` (BẮT BUỘC, đọc hết) → từng `steps/stepN-*.md` ngay trước khi làm bước N.
Function = `$ARGUMENTS` (tên trong registry, vd `LiveGuardian`). Chat tiếng Việt; **TEXT-ONLY**; chỉ dừng hỏi chủ dự án ở các điểm duyệt sau mỗi bước và với `Q-prod`.
Thiếu dữ kiện → tự quyết + ghi `ASSUMPTION A-nnn` vào `../../docs/SWE.1/QA/LD_SWE1_QA_Log.md`. Python: `py -3 -I`.
