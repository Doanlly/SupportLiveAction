# UI Behaviour Rules — suy hành vi màn hình từ SRS S01–S14 (thay cho screen-spec Excel)

LiveApp **không có** tài liệu thao tác màn hình của khách hàng (Excel/PDF). Hành vi UI được suy ra từ: SRS nguồn v1.0 §5.1 (danh sách màn hình S01–S14), §5.2 (máy trạng thái phiên),
các Use Case/Scenario SWE.1 và FR/AC liên quan. Agent tự thiết kế phần thiếu và ghi `ASSUMPTION` (QA Log); chủ dự án duyệt ở HITL.
Khi có file Screen Compose do `SWE3_Screen_Generator` tạo → dùng tên Composable/tham số làm nguồn tên (`EXISTS`).

## 1. Bảng item màn hình (trình hội thoại, mỗi UC)

`| Screen (S01–S14) | Item | Loại (button/toggle/list/text/banner/border/…) | Điều kiện Active/Inactive | Action người dùng | Request (ViewModel → UseCase) | Hiển thị kết quả (UiState/UiEffect) | Điều hướng | Nguồn (FR/AC/Scenario) | Ghi chú |`

Cách điền:
1. **Màn hình**: tra SRS §5.1 theo tên chức năng (vd Live Mode = S10). Không rõ → chọn màn hình gần nhất + ASSUMPTION.
2. **Item**: mỗi thao tác của Scenario (`When`) và mỗi hiển thị của `Then` ứng ≥1 item; nhãn tiếng Việt nguyên văn từ SRS ("Đã nói: … → Hãy nói: …").
3. **Điều kiện Active**: suy từ Given + trạng thái phiên (§5.2): vd nút "Bắt đầu" chỉ Active khi phiên `READY`/`PRECHECK` đã qua; ghi điều kiện bằng giá trị state thật, không văn xuôi.
4. **Request**: method ViewModel `onXxx()` + UseCase method 3.x.6 mà hành động gọi. Thao tác không có unit tương ứng → `UI-only behavior` (§3).
5. **Hiển thị**: UiState field / UiEffect tương ứng, kèm giá trị miền (màu, thời lượng, rung 200 ms) lấy từ SRS (không bịa số).
6. **Điều hướng**: màn hình đích + điều kiện (T-FLOW của policy nếu cần): `| # | From Screen | Trigger | Guard | To Screen | Ghi chú |`.

## 2. Từ bảng item sang T-SEQ

- Mỗi item có action → một chuỗi `User → Screen → ViewModel.onXxx → UseCase → … → UiState → Screen`.
- Mỗi dòng "Hiển thị" của Then → một dòng render (self) của Screen có Note giá trị miền.
- Điều kiện Inactive → nhánh `alt [<state>]` tại ViewModel (không gọi UseCase) hoặc `enabled=false` ở UiState; thể hiện đúng một nhánh theo scenario.
- Mỗi item gửi request có `item_interaction` (interaction-policy §3): chưa chọn → `CONFIRMED` + đề xuất ở Bước 0.

## 3. UI-only behavior và mâu thuẫn

- Hành vi chỉ có ở mô tả màn hình/SRS mà SAD/SDD §3 không có (vd chuyển tab, mở dialog xác nhận) → ghi `UI-only behavior`, trình user quyết: (a) đưa vào UseCase, (b) giữ ở ViewModel (chỉ khi
  không có quyết định nghiệp vụ), (c) bỏ. Không tự thêm unit.
- Mô tả màn hình ↔ SRS Scenario ↔ SAD mâu thuẫn → liệt kê, hỏi user (không tự chọn).
- Màn hình hoàn toàn chưa có SRS chi tiết → thiết kế tối thiểu từ FR, ASSUMPTION, đánh dấu `NEW`; đề nghị chạy `SWE3_Screen_Generator` cho phần Compose.

## 4. Cái KHÔNG làm

- Không đọc Excel/tài liệu thao tác màn hình của khách hàng, không yêu cầu file spec nào; không có script trích spec (đã loại bỏ).
- Không thiết kế layout/pixel — việc của `SWE3_Screen_Generator`. SDD chỉ cần: tên Screen, tham số, UiState/UiEvent/UiEffect, hành vi nghiệp vụ.
