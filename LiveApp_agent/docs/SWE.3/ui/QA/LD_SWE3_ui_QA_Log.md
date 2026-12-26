# QA Log — SWE.3 ui (pane Guardian của F08)

> Chạy không tương tác theo `docs/SWE.3/_work/SWE3_GUARDIAN_BRIEF.md`.

## 1. Câu hỏi cho chủ dự án (T.B.D)

| ID | Câu hỏi | Đang làm | Khuyến nghị | Ảnh hưởng | Nhãn |
|---|---|---|---|---|---|
| Q-001 | `AlertOverlay` (Composable) chưa viết: máy không có thư viện Compose và dự án chưa có module app Android | Chỉ viết presenter và UiState; hợp đồng hiển thị ghi ở SDD §1.2 | Viết khi dựng khung app Android; khi đó test được màu, vị trí dưới vùng đọc, giới hạn nháy 3 lần/giây | SRS UC_001 phần vẽ; PROP-03/U4, U6 | T.B.D |
| Q-002 | Cảnh báo mức 2 đến khi banner đỏ mức 3 đang hiện thì thay banner ngay (A-F08-132) | Đúng SAD | Không cho banner mức thấp thay banner mức cao đang hiện (cùng câu live-engine Q-001) | CMP_UI_UT_001_MT_006 | T.B.D |

## 2. Giả định và quyết định tự thiết kế

| ID | Phase | Quyết định | Lý do | Phương án bị loại | Ảnh hưởng (§SDD / Unit / Method) | Nhãn |
|---|---|---|---|---|---|---|
| A-001 | A | Không sinh `AlertOverlay.kt`; `validate_phase_d.py` báo thiếu file này | Không biên dịch được thì không viết | Viết mã Compose chưa kiểm | §6.1 | ASSUMPTION |
| A-002 | B | Cảnh báo mức 2 không tắt viền đỏ đang chạy của cảnh báo mức 3 trước đó | Viền có bộ đếm riêng 3 s (A-F08-132) | Tắt viền khi banner đổi | CMP_UI_UT_001_MT_006 | ASSUMPTION |
| A-003 | B | Câu của thẻ chuyển MISSED, về PENDING hoặc không còn trong danh sách: gỡ thẻ ngay | Phiên đã kết thúc hoặc đã arm phiên khác | Giữ 3 s | CMP_UI_UT_001_MT_008 | ASSUMPTION |
| A-004 | D | `PaneDetached` hủy bộ thu, bộ đếm, xóa viền và banner nhưng giữ thẻ nhắc chưa đánh dấu; lần gắn lại đối chiếu thẻ với `mandatoryStatus` | Tracker chỉ cho một thẻ mở: nếu pane gắn lại mà mất thẻ (ví dụ Composable dựng lại) thì người bán không còn thấy nhắc và không có nhắc mới | Trả `AlertUiState` rỗng (thiết kế ban đầu) | CMP_UI_UT_001_MT_004, MT_008 | ASSUMPTION |
| A-005 | B | Khi mở thẻ, đọc ngay `mandatoryStatus().value` | SAID có thể đã phát trước khi thẻ mở | Chỉ chờ phát mới | CMP_UI_UT_001_MT_007 | ASSUMPTION |
| A-006 | A | Không khai báo `LiveDisplayStandards` (F14); chỉ `AlertOverlay` dùng | Chưa có mã gọi | Khai báo sớm | §2.3 | ASSUMPTION |
