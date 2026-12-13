# 07 — @Preview & khả năng kiểm thử

## 1. Preview (bắt buộc — checker C05)
- Mỗi file `<Name>Screen.kt` có ≥ 1 `@Preview`; **mỗi variant** trong bảng `UI variants` của spec có ≥ 1 preview (`Preview matrix`). Thiếu variant = `NG` (R11).
- Tên: `<Name>Preview_<Variant>`; `private fun`; body bọc `LdTheme { <Name>Screen(uiState = fixture, onEvent = {}) }` (C15: preview không bọc `LdTheme` bị cảnh báo).
- Tham số: Live → `@Preview(name = "…", device = "spec:width=891dp,height=411dp", backgroundColor = 0xFF000000, showBackground = true)` (landscape) và `device = "spec:width=411dp,height=891dp"` (portrait); Pre-Live thêm `fontScale = 1.5f`. Hằng `0xFF…` trong tham số `@Preview` là hợp lệ duy nhất ngoài `theme/` (checker bỏ qua literal ARGB thô).
- Dữ liệu mẫu: object `internal object <Name>PreviewData` (cùng file hoặc `<Name>PreviewData.kt`) trả `UiState` — **không** gọi domain/data/mạng; câu mẫu tiếng Việt có dấu, độ dài thực tế (đủ 20 câu cho Live; thêm 1 câu dài 120 ký tự để kiểm wrap).
- Live: preview ở `fontSizeSp` = 24, 48, 64 để kiểm bố cục không vỡ.
- Không dùng `@PreviewParameter` làm cho tên variant khó truy vết, trừ khi provider đặt tên rõ.

## 2. Kiểm thử (SWE.4 thực thi; SWE.3 chuẩn bị điểm bám)
- Mỗi component có `Modifier.testTag("<ScreenID>_<name>")` (sinh tự động); Compose UI Test chọn bằng tag.
- UI Test kiểm: sự kiện (click tag → `onEvent` nhận đúng `UiEvent`), hiển thị theo UiState (variant), `assertTouchHeightIsAtLeast(64.dp)` cho nút Live.
- ViewModel: JUnit5 + MockK + Turbine (UiState/UiEffect). Không test logic nghiệp vụ ở tầng UI.
- **Không** sinh/commit ảnh chụp màn hình (screenshot test, ảnh preview) — đầu ra TEXT-ONLY. Kiểm hình thức bằng `@Preview` trong IDE do chủ dự án mở.

## 3. Thiết kế để dễ test
Screen stateless + UiState có default ⇒ dựng bất kỳ variant bằng `copy`. Không phụ thuộc singleton/`CompositionLocal` ngoài `LdTheme`. Thời gian/ngẫu nhiên (đồng hồ, blink) nhận qua tham số/State, không đọc `System.currentTimeMillis()` trong Composable.
