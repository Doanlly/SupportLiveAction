# QA Log — S10 Live Mode (UI)

Giao thức: `rules/00_pipeline_and_spec_format.md` §6. `proposed` = agent đề xuất, chờ chủ dự án duyệt (HITL H1).

| ID | Loại | Component/Mục | Quyết định | Lý do | Phương án bị loại | Ảnh hưởng | Trạng thái |
|---|---|---|---|---|---|---|---|
| A-S10-01 | ASSUMPTION | C16 alertSev3 | Banner severity 3 = nền đen + viền đỏ 6 dp + chữ trắng (không tô đặc đỏ) | Chữ trắng trên `#DC2626` chỉ 4.83:1 < 7:1 (NFR-A11Y-001); viền đỏ vẫn đúng ý "viền đỏ" của FR-LIVE-006 | Banner đỏ đặc + chữ trắng | Thay đổi nhẹ so với mô tả "banner" của SRS; cần chủ dự án đồng ý | proposed |
| A-S10-02 | FINDING | Theme readLine | SRS §6 `#6B7280` cho dòng đã đọc chỉ 4.34:1 trên nền đen (< 7:1). Dùng đúng SRS cho dòng ĐÃ ĐỌC; câu hiện tại/sắp đọc luôn `onBackground` | Dòng đã đọc là chữ phụ, đã nói xong | Đổi sang `#9CA3AF` (8.27:1) — cần quyết định của chủ dự án (T.B.D) | Nếu chủ dự án muốn đạt 7:1 tuyệt đối → đổi 1 hằng ở Color.kt | proposed |
| A-S10-03 | ASSUMPTION | C10, C26–C29 | Kết thúc phiên: nút "Kết thúc" mở thẻ xác nhận ngay trong màn (không `AlertDialog`) | Rules/03 §6 cấm popup nhỏ khó chạm trong Live; hai nút ≥ 64 dp | `AlertDialog` Material | Thêm UiState `confirmingEnd` + 2 UiEvent | proposed |
| A-S10-04 | ASSUMPTION | C07, C09 | Thêm nhãn trạng thái (icon+chữ) và nút Tạm dừng/Tiếp tục 64 dp trên dải trạng thái | SRS chỉ có cử chỉ chạm giữ (FR-LIVE-004) và phím media; nhãn/nút giúp không chỉ dựa màu/cử chỉ (a11y) | Chỉ cử chỉ | Thêm UiEvent `PauseToggleClicked` | proposed |
| A-S10-05 | ASSUMPTION | C13 | Cử chỉ fallback là một component Custom tách riêng, chỉ bật khi `fallbackActive` | FR-LIVE-004; tránh nhầm cử chỉ khi cuộn theo giọng nói | Luôn bật cử chỉ | `/generate-screen-logic` cần xử lý 3 UiEvent | proposed |
| A-S10-06 | ASSUMPTION | C23–C25 | Popup panic hiển thị văn bản do domain cấp (`panicPopupText`), đóng bằng 1 nút ≥ 64 dp | FR-LIVE-010/011: nội dung đã qua tiền kiểm, không soạn trong UI | UI tự lấy từ danh sách panic | VM phải giữ `currentIndex` | proposed |
| A-S10-07 | ASSUMPTION | C30 | Nhấp nháy 2 Hz (chu kỳ 500 ms), `reduceEffects` → viền tĩnh | NFR-A11Y-001 ≤ 3 Hz; NFR-THERM-001 | 3 Hz (sát ngưỡng) | Tắt sau 3 s do VM (đặt `alert = null`) | proposed |
| A-S10-08 | ASSUMPTION | C31 | Panic bar dày 120 dp (cạnh phải landscape / dưới portrait) | Đủ 3 nút ≥ 64 dp + khoảng cách ≥ 8 dp ở máy 411×891 dp | 96 dp, 160 dp | Chỉnh được bằng `bar=` | proposed |
| A-S10-09 | ASSUMPTION | C09 | Dùng `Icons.Filled.Pause` (cần `material-icons-extended`) | Biểu tượng tạm dừng chuẩn | Vector drawable tự vẽ | Thêm 1 dependency hoặc đổi icon | proposed |
| A-S10-10 | ASSUMPTION | UiEffect | Rung và âm "Ting" phát qua `UiEffect` (Route thực hiện) | Composable không gọi `Vibrator`/`AudioManager` (checker C09) | Gọi trực tiếp trong Composable | Route cần quyền VIBRATE | proposed |
| A-S10-11 | T.B.D | T-FLOW #1 | Hết quota Free (30') → S11 hay S13 (Nâng cấp Pro)? Mặc định S11 | Quyết định sản phẩm (SRS §5.2 ghi ENDED → REPORTED) | S13 | Chỉ ảnh hưởng 1 dòng T-FLOW | proposed |
