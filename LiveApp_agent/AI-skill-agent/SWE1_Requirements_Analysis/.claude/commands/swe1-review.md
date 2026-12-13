---
description: SWE.1 Phase 3 — review chỉ-đọc một SRS (phân loại scenario, Given/When, AC đo được, phủ nguồn, TEXT-ONLY). Usage: /swe1-review <FunctionName>
allowed-tools: Read, Glob, Grep, Bash, Write
---

# SWE.1 — SRS Review (Phase 3, read-only)

Review KHÔNG sửa SRS. Ghi báo cáo `docs/REVIEW/LD_SWE1_<Function>_SRS_Review_<YYYYMMDD>.md`. Đọc `guideline/SWE1_SRS_Writing_Guideline.md` trước.

## Bước 1 — Kiểm cơ giới
```
py -3 -I tools/check_srs.py docs/SWE.1/LD_SWE1_<Function>_SRS.md
py -3 -I tools/build_traceability.py check --inventory docs/SWE.1/_work/source_inventory.json --srs-dir docs/SWE.1 --deferred docs/SWE.1/_work/deferred.md --out docs/SWE.1/_work/coverage_report.md
```
Chép nguyên kết quả vào mục "Mechanical findings".

## Bước 2 — Review ngữ nghĩa (mỗi finding: ID scenario, mô tả, bằng chứng trích dòng, mức Major/Minor/Info, đề xuất sửa)

| Mã | Quan điểm | Cách kiểm |
|---|---|---|
| R-A | **Phân loại** MAIN/ALT/EDGE/EXC đúng tiêu chí §4 (thao tác hợp lệ không nằm trong EXCEPTION; biên hợp lệ ≠ lỗi) | Đọc từng When/Then |
| R-B | **Trigger**: cơ chế tương đương đã gộp bằng OR; chỉ tách khi có tiền điều kiện môi trường riêng; Given không lặp When | So Given vs When |
| R-C | **Output cụ thể**: không `Unchanged` sai; chuyển trạng thái (active→inactive) được nêu ở scenario gây ra | So Input vs Output |
| R-D | **AC đo được**: có `shall` + số + đơn vị; số liệu khớp nguồn; giả định có Q-code | Đối chiếu SRS nguồn |
| R-E | **Phủ nguồn**: mọi FR/AC/BR/NFR/C của function có scenario hoặc lý do; không có scenario "mồ côi" (không Source reference) | coverage_report + đọc §6 |
| R-F | **Ranh giới SWE.1**: không lộ thiết kế (tên class/hàm/thuật toán), không bịa yêu cầu | Grep tên kỹ thuật nội bộ |
| R-G | **Nhất quán liên file**: Condition §3.1 và Section 2 đồng bộ với SRS khác; Dependency trỏ ID tồn tại | Grep |
| R-H | **Ràng buộc cứng**: C-1..C-4, BR-004 (không lưu âm thanh), danh sách "không mặc định là đúng" (Profile §4) không bị vi phạm bởi scenario nào | Đọc |
| R-I | **TEXT-ONLY**: không ảnh/mermaid/plantuml; state machine là bảng T-STM hợp lệ (mọi state có đường ra trừ Final) | Grep + đọc |
| R-J | **Khả thi kỹ thuật**: Technical Feasibility hợp lý với Android (FGS, audio focus, ASR offline) | Đọc |

## Bước 3 — Báo cáo
Cấu trúc: Tóm tắt (số finding theo mức) → Mechanical findings → Semantic findings (R-A…R-J) → Việc cần chủ dự án quyết (Q mở) → Kết luận `PASS | PASS WITH FINDINGS | FAIL`. Cập nhật `status.md` → `REVIEWED` chỉ khi PASS.
Fix do `/swe1-write-srs` (chế độ chỉnh sửa) thực hiện sau khi chủ dự án duyệt finding; sửa **toàn cục** (mọi scenario cùng lỗi), không hạ mức finding để qua cổng.
