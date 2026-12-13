---
description: SWE.1 Phase 2 — viết một file LD_SWE1_<Function>_SRS.md (UC/Scenario Given-When-Then) từ SRS nguồn, từng UC một, có HITL. Usage: /swe1-write-srs <FunctionName>
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, AskUserQuestion
---

# SWE.1 — Write SRS for one Function (Phase 2)

Đọc theo thứ tự: `_COMMON/LIVEAPP_PROFILE.md` → `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` → `guideline/SWE1_SRS_Writing_Guideline.md` (BẮT BUỘC, đọc hết) → `template/LD_SWE1_[Function_Name]_SRS_Template.md` → `sample/LD_SWE1_LiveGuardian_SRS.md` (ví dụ đã qua checker).
Chat tiếng Việt; tài liệu song ngữ theo quy ước (guideline §6.7). **TEXT-ONLY**: không sơ đồ/ảnh/mermaid.

## Điều kiện vào
- `docs/SWE.1/_work/function_registry.md` có dòng `<FunctionName>` (nếu chưa → chạy `/swe1-intake`).
- `docs/SWE.1/_work/source_inventory.json` tồn tại.
- Output: `docs/SWE.1/LD_SWE1_<FunctionName>_SRS.md`; nếu đã tồn tại → đọc và **tiếp tục** (không ghi đè), xác định UC nào đã xong từ `docs/SWE.1/_work/status.md`.

## Các bước

### Bước 1 — Thu thập nguồn của function
Từ registry lấy danh sách ID nguồn; đọc **nguyên văn** các mục tương ứng trong SRS nguồn (FR, AC, BR, NFR, C, màn hình S, phụ lục A/B/C nếu liên quan: từ điển mẫu, câu bắt buộc, schema). Lập bảng nháp `ID → ý chính → số liệu đo được → loại (MAIN/ALT/EDGE/EXC)` — trình bày ngắn cho chủ dự án.

### Bước 2 — Đề xuất cấu trúc Feature/UC (HITL #2)
Nhóm ID thành Feature → UC (1 UC = 1 goal, ≤13 scenario; guideline §3). Với mỗi UC liệt kê **tiêu đề scenario dự kiến theo 4 loại**. Hiển thị cây `Feature → UC → [MAIN…, ALT…, EDGE…, EXC…]` dạng danh sách văn bản, hỏi duyệt bằng một `AskUserQuestion` (*Đồng ý (Khuyến nghị)* / *Chỉnh sửa*). Dùng ID theo guideline §2.

### Bước 3 — Viết khung tài liệu
Sao template → điền Section 1, 2 (dùng `common_blocks.md`, cắt đúng phạm vi function), 3.1 Condition, danh sách heading Feature/UC/loại scenario (đã có `None. <lý do>` tạm cho loại trống). Chạy `py -3 -I tools/update_toc.py <file>`.

### Bước 4 — Viết từng UC (vòng lặp; mỗi UC xong dừng để duyệt — HITL #3)
Với mỗi UC:
1. Viết Description (`The SW shall …`), rồi **từng scenario theo bảng Field/Subfield/Content** (guideline §5, §6). Dùng Condition §3.1 nguyên văn trong Given. Số liệu/màu/thời lượng lấy **đúng** từ SRS nguồn; thiếu → giá trị giả định + `⚠️ Not yet confirmed (Qn)` + `ASSUMPTION A-nnn` ghi vào QA Log (`/qa-log`).
2. Điền `Source reference` (mã + trích ngắn). Không bịa mã.
3. Với loại scenario trống: viết `None. <lý do cụ thể>` (không để trống, không viết chung chung).
4. Tự kiểm UC: `py -3 -I tools/check_srs.py <file>` → sửa mọi `E-*`, giải trình mọi `W-*`.
5. Trình bày UC cho chủ dự án (tóm tắt tiếng Việt: n scenario, các giả định mới, các Q mở) → duyệt hoặc sửa → tiếp UC kế.
Không chờ trả lời cho giả định kỹ thuật thông thường: đề xuất phương án khuyến nghị rồi đi tiếp; chỉ dừng cho **quyết định sản phẩm**.

### Bước 5 — NFR, Section 5, Traceability
1. Mỗi NFR nguồn thuộc function → block `LD_NFR_<CAT>_nnn` (guideline §7); mục trống ghi `No applicable requirement …`.
2. Section 5: chỉ nêu tài nguyên thật sự dùng (Microphone, Vibration, Screen, Battery; FGS microphone, Audio Focus, Doze/OEM, Thermal; HTTPS Supabase, BT media keys; RAM/Room/model ASR). `Requirement ID` liệt kê scenario ID.
3. Section 6 Traceability: bảng `Source ID → Covered by`, gồm cả `Deferred (P2/P3)`, `Out of scope`, `Prohibition`.

### Bước 6 — Kiểm cuối & bàn giao
```
py -3 -I tools/update_toc.py docs/SWE.1/LD_SWE1_<Function>_SRS.md
py -3 -I tools/check_srs.py docs/SWE.1/LD_SWE1_<Function>_SRS.md --known-ids <các SRS khác nếu có dependency chéo>
py -3 -I tools/build_traceability.py check --inventory docs/SWE.1/_work/source_inventory.json --srs-dir docs/SWE.1 --deferred docs/SWE.1/_work/deferred.md --out docs/SWE.1/_work/coverage_report.md
```
- 0 lỗi checker; không UNCOVERED cho ID của function này (UNCOVERED của function chưa viết là bình thường).
- Cập nhật Record of change, `docs/SWE.1/_work/status.md` → `CHECKED`, QA Log.
- Báo chủ dự án: số UC/SC/NFR, số ASSUMPTION/Q mới, gợi ý chạy `/swe1-review <Function>`.

## Cấm
- Viết thiết kế (tên class/hàm/thuật toán nội bộ) vào SWE.1; thêm yêu cầu không có trong SRS nguồn mà không gắn `ASSUMPTION`; để `Then = T.B.D`; dùng `Unchanged` bừa; chèn ảnh/mermaid/plantuml; sửa SRS nguồn.
