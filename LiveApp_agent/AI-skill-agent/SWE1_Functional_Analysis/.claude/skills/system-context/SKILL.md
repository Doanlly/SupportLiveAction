---
name: system-context
description: >
  Điền Section 2 (System Context: 2.1 SW Context, 2.2 SW Boundary, 2.3 Operating Modes) vào file SRS đã tồn tại của 1 Function
  của app LD, ở dạng BẢNG văn bản (Entity / Interface / In-Out of Scope / T-STM), dựa trên SRS nguồn v1.0 (§5.2 trạng thái phiên,
  bảng màn hình S01-S14, ràng buộc C-1..C-4). Gọi độc lập, bất kỳ lúc nào, không phụ thuộc tiến độ 5-bước của skill ld-srs-functional-analysis.
  Trigger: "điền system context", "system context <Function>", "cập nhật mục 2".
---

# Skill: System Context (Section 2 filler) — text-only

## Mục đích
Điền 3 mục con của **Section 2** trong `docs/SWE.1/LD_SWE1_<Function>_SRS.md` cho 1 Function bất kỳ. Skill on-demand, độc lập luồng 5 bước; **chỉ sửa Section 2** (không tạo file SRS mới, không đụng Section 1/3/4/5/6).

`DIAGRAM_MODE = text`: KHÔNG sinh `.puml/.png/.svg/mermaid`/ảnh, KHÔNG chèn liên kết ảnh Markdown. Phương pháp phân tích sơ đồ (liệt kê thực thể, khoanh ranh giới, rút trạng thái) được giữ nhưng kết xuất là **bảng** theo `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`.

## Nguyên tắc: nguồn fact và ASSUMPTION
Không có tài liệu thiết kế/hệ thống ngoài. Nguồn: (1) SRS nguồn v1.0 (read-only: §5.2 vòng đời phiên, bảng S01-S14, C-1..C-4, các FR/BR/NFR của Function), (2) `_COMMON/LIVEAPP_PROFILE.md` (kiến trúc Kotlin/Compose, package `app.livedirector`, SQLite cục bộ, ASR on-device), (3) registry của umbrella (`SWE1_Requirements_Analysis/guideline/SWE1_Function_Registry.md`).
- Thực thể/giao diện/trạng thái có trong nguồn -> dùng đúng tên và trích ID.
- Cần thực thể hoặc giao diện mà nguồn không nêu (vd tên interface nội bộ) -> tự đặt tên cụ thể và ghi `A-nnn` vào `docs/SWE.1/QA/LD_SWE1_QA_Log.md` (`Q-spec`/`Q-beh`), đánh dấu `⚠️ Not yet confirmed (Qn)` ở dòng đó. Không để trống, không `T.B.D` (chỉ `Q-prod` mới được `T.B.D`).
- Mô tả hành vi quan sát từ ngoài; không lộ class/hàm/thuật toán (đó là SWE.2/SWE.3).

## Điều kiện chạy
File SRS của Function đã tồn tại (tạo từ `templates/srs_template.md` ở Bước 4 của luồng chính, hoặc thủ công). Chưa có -> tạo từ template trước, rồi chỉ điền Section 2.

## Quy trình

### Bước 1 — Xác định Function và đọc nguồn
Lấy Function từ yêu cầu (phải có trong registry). Đọc các ID trong phạm vi Function, §5.2 trạng thái phiên, bảng màn hình, C-1..C-4 (offline-first, không lưu âm thanh, v.v.). Báo chủ dự án nếu phạm vi Function mơ hồ (`Q-spec`), nhưng không dừng.

### Bước 2 — 2.1 SW Context (bảng, thay sơ đồ ngữ cảnh)
Phương pháp: liệt kê MỌI thực thể giao tiếp trực tiếp với Function (người dùng, phần cứng, dịch vụ nội bộ, dịch vụ ngoài, kho dữ liệu), rồi mọi luồng thông tin giữa Function và từng thực thể. Ghi 2 bảng liên tiếp, đúng header:
```
| Entity ID | Entity | Type | Interaction with <Function> |
| EXT-<NAME> | <thực thể> | Actor / Hardware / Internal service / External service / Data store | <tương tác> |

| Interface ID | Direction | Data | Description |
| IF-<NAME> | <A → B> | <dữ liệu> | <mô tả> |
```
Quy tắc: ID dạng `EXT-<NAME>` / `IF-<NAME>` (chữ HOA, gạch ngang); mỗi Interface có đúng 1 hướng và nêu dữ liệu mang theo; mỗi Entity xuất hiện ít nhất 1 lần trong Interface hoặc trong Interaction; mỗi `IF-` phải được ít nhất 1 Scenario dùng ở trường `Interfaces` (nếu chưa dùng -> cảnh báo); câu mở đầu 1-2 câu tiếng Việt, không sơ đồ.

### Bước 3 — 2.2 SW Boundary (In / Out of Scope)
Phương pháp: ranh giới = những trách nhiệm do SW của Function này chịu trách nhiệm (In) so với phần ở ngoài (Out: phần cứng, Function khác, dịch vụ ngoài, ràng buộc chỉ tham chiếu).
```
**In Scope**
- <trách nhiệm> (<ID nguồn>)
**Out of Scope**
- <phần tử> — <Function/module sở hữu hoặc lý do> (<ID nguồn>)
```
Mỗi dòng trích ít nhất 1 ID nguồn (FR-/BR-/NFR-/C-); Out of Scope nêu tên Function sở hữu theo registry (vd TextMatcher cho thuật toán so khớp). Không đưa vào In Scope một việc mà registry giao cho Function khác.

### Bước 4 — 2.3 Operating Modes (T-STM)
Phương pháp: từ vòng đời phiên §5.2 của SRS nguồn (`DRAFT, READY, PRECHECK, LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK, ENDED, REPORTED, RECOVERABLE`), CHỈ lấy các trạng thái và chuyển trạng thái mà Function phụ thuộc; không sao chép khối mermaid của nguồn.
```
#### State Machine: SM_<FUNCTION>_MODES — <tên>
Initial: <State> · Final: <State, ...>
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
```
Quy tắc: mỗi state xuất hiện ít nhất 1 lần ở From hoặc To; state không có đường ra (ngoài Final) là lỗi; guard trong ô `Guard` (không dùng ký tự `|` trong ô); tên state đúng nguyên văn nguồn; trigger có ngưỡng thì giữ số nguồn (vd ASR lỗi >=3 lần/60 s -> FALLBACK, FR-LIVE-004). Dòng `Action / Output` mô tả điều Function làm (tiếng Anh chuẩn tắc hoặc tiếng Việt ngắn), `Ghi chú` ghi ID nguồn.
Câu dẫn mục 2.3: nêu Function chỉ hoạt động ở state nào (vd Guardian chỉ ở `LIVE`, `FALLBACK`).

### Bước 5 — Kiểm tra và báo cáo
1. `py -3 -I tools/check_context_tables.py docs/SWE.1/LD_SWE1_<Function>_SRS.md` -> 0 lỗi (E-ENT, E-IFT, E-SCOPE, E-STM, E-IFREF, E-DIAGRAM).
2. Thêm 1 dòng Record of Change ("Added/Updated Section 2 System Context", version bump nhỏ).
3. Báo chủ dự án bằng tiếng Việt: đã điền mục nào, A-nnn nào mới ghi, entity/interface nào do agent tự đặt tên (cần xác nhận).

## [DORMANT: DIAGRAM_MODE=puml] — chỉ khi chủ dự án nói rõ "bật puml"
Nếu bật: sinh thêm sơ đồ ngữ cảnh/ranh giới dạng PlantUML (khối Component, khoanh ranh giới SW) từ chính 2 bảng Entity/Interface ở Bước 2-3, đặt cạnh bảng chứ KHÔNG thay bảng. Ở chế độ `text` (mặc định) bỏ qua toàn bộ mục này; skill không kèm công cụ render nào.

## Tools liên quan
`tools/check_context_tables.py` (kiểm bảng Mục 2); `tools/check_screen_coverage.py` (soft: màn hình Snn dùng trong SRS có thuộc S01-S14 không).
