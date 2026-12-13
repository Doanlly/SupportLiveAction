---
description: SWE.1 Phase 1 — đọc SRS nguồn, lập inventory ID, đề xuất/chốt Function Registry, khởi tạo truy vết. Usage: /swe1-intake [SOURCE_MD]
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, AskUserQuestion
---

# SWE.1 — Intake & Function Split (Phase 1)

Đọc `_COMMON/LIVEAPP_PROFILE.md` và `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` TRƯỚC. Chat với chủ dự án bằng tiếng Việt; tài liệu ghi ra theo quy ước song ngữ (guideline §6.7).

## Đầu vào
- `SOURCE_MD` mặc định: `C:\AZ_Project\LiveApp\Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md` (read-only — KHÔNG sửa).
- Không yêu cầu bất kỳ tài liệu nào khác (LIVEAPP_PROFILE §6).

## Các bước

### Bước 1 — Inventory (cơ giới)
```
py -3 -I tools/build_traceability.py inventory --source "<SOURCE_MD>" --out "../../docs/SWE.1/_work/source_inventory.md"
```
Kết quả kỳ vọng với SRS nguồn v1.0: **135 ID** — FR 55, NFR 17, BR 8, AC 8, C 4, A 6, RK 6, BG 5, G 12, S 14. Số khác đi → đọc lại nguồn xem có ID mới/đổi, cập nhật bảng ở bước 2.

### Bước 2 — Function Registry (HITL #1)
1. Đọc `guideline/SWE1_Function_Registry.md` (đề xuất F01–F14). Đối chiếu từng ID của inventory: mỗi FR/NFR/BR/AC/C phải thuộc ≥1 function hoặc được đánh dấu Deferred/Out-of-scope kèm lý do.
2. Trình bày bảng đề xuất (kèm số UC ước lượng/function, các ID chưa gán, các ID bị chia sẻ) cho chủ dự án bằng **một** `AskUserQuestion`: chọn *Chấp nhận đề xuất (Khuyến nghị)* / *Gộp-tách theo ý tôi*; ghi nhận phản hồi ở Other.
3. Ghi bản chốt vào `docs/SWE.1/_work/function_registry.md` (cùng cột với guideline + cột `Status: NOT_STARTED`).

### Bước 3 — Khối dùng chung & trạng thái
1. Tạo `docs/SWE.1/_work/common_blocks.md`: Section 2.1–2.3 chung (entity/interface của toàn app, T-STM trạng thái phiên từ SRS nguồn §5.2) + các Condition §3.1 dùng nhiều nơi (vd "Session is in LIVE state", "Microphone permission is granted", "The device is offline").
2. Tạo `docs/SWE.1/_work/deferred.md` — mỗi dòng `ID | lý do` cho FR P2/P3/Won't-không-viết-scenario (mặc định lấy từ cột Release của inventory; FR `Won't` xử lý theo guideline §9).
3. Tạo `docs/SWE.1/QA/LD_SWE1_QA_Log.md` theo `/qa-log` (nếu chưa có) và ghi các quyết định chia function thành `A-nnn`.
4. Tạo `docs/SWE.1/_work/status.md`: bảng Function → `NOT_STARTED | DRAFT | CHECKED | REVIEWED` + ngày + số UC/SC.

### Bước 4 — Bàn giao cho `/swe1-write-srs`
Báo cáo: số function, số ID chưa gán (phải = 0), function pilot đề xuất (mặc định `TextMatcher` → `LiveGuardian`), các câu hỏi sản phẩm còn mở (theo `_COMMON/LIVEAPP_PROFILE.md` §3A: hiện không còn câu nào chặn; số tiền thật của PRICE_X1/X2 điền sau, kênh bán web mặc định không có; Phụ lục D đã trả lời, không hỏi lại) — **không chặn** việc viết SRS.

## Quy tắc
- Không viết scenario ở phase này.
- Không tạo `.puml/.png/mermaid`.
- Không sửa SRS nguồn; mọi thay đổi chia/gộp ghi ở `function_registry.md` + QA Log.
