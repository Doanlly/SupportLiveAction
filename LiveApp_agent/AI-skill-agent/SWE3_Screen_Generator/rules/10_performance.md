# 10 — Hiệu năng Compose (vòng lặp Live, NFR-PERF/THERM/BAT)

Ràng buộc: partial ASR → cảnh báo ≤ 300 ms (NFR-PERF-001; phần UI ≤ 1 frame sau khi UiState đổi), cuộn xong ≤ 500 ms (NFR-PERF-002), pin ≤ 20%/60 phút (NFR-BAT-001), nhiệt (NFR-THERM-001), phiên 120 phút không crash (NFR-REL-001).

## 1. Tham số ổn định (stable params)
- `UiState` và kiểu trong đó: `@Immutable`/`@Stable`; không `List<T>` thô trong tham số Composable nóng → `ImmutableList<T>` (kotlinx-collections-immutable) hoặc `@Immutable` wrapper. Bật **strong skipping** (Kotlin 2.0.20+) nhưng vẫn không dựa vào nó cho kiểu không ổn định ở vòng Live.
- Lambda: truyền `onEvent` ổn định (`viewModel::onEvent`); lambda tạo trong vòng lặp/Lazy item bọc `remember(key)`; không tạo `Modifier`/`TextStyle` mới mỗi lần recompose (`remember` hoặc hằng toàn cục trong theme).
- Composable con nhận **đúng thứ nó cần** (giá trị nguyên thủy/nhỏ), không truyền cả `UiState` xuống lá.

## 2. Vòng lặp Live (không recompose cả màn mỗi partial)
1. **Tách tần suất**: dữ liệu đổi nhanh (vị trí con trỏ câu, mức tín hiệu micro) ở `StateFlow` riêng; phần chậm (alert, trạng thái phiên, đồng hồ giây) ở UiState chính. Đồng hồ đổi mỗi giây ⇒ composable `ClockStrip` đọc riêng, không kéo theo teleprompter.
2. **Đọc trì hoãn**: dùng lambda-modifier `Modifier.graphicsLayer { … }`, `offset { … }`, `drawBehind { … }` để đọc State ở pha draw/layout thay vì composition (hiệu ứng blink, vị trí cuộn).
3. Teleprompter: `LazyColumn`/`LazyListState` + `animateScrollToItem`/`scrollBy` có `Animatable`; `key = sentenceId`; `contentType`; **không** tạo lại danh sách khi câu hiện tại đổi — chỉ đổi style của 2 item (cũ/mới) bằng `derivedStateOf { index == current }`.
4. `derivedStateOf` cho giá trị suy diễn đổi ít hơn nguồn (vd `isCurrent`, `showReminder`); `remember(key)` cho tính toán tốn kém (vd `AnnotatedString`, độ rộng cột đọc).
5. Không đọc `LocalConfiguration`/`WindowInfo` trong nhánh nóng — đọc một lần ở gốc (`isLandscape`).
6. `collectAsStateWithLifecycle()` (dừng khi nền); không `collectAsState()` ở Live.
7. Không IO/parse/regex/sort/format ngày trong Composable; làm ở VM/mapper.

## 3. Hiệu ứng & nhiệt/pin
- Chỉ 2 animation cho phép ở Live: cuộn teleprompter, blink viền (rules/03 L10). Blink dùng `rememberInfiniteTransition` + `graphicsLayer`/`drawBehind` (không recompose).
- `uiState.reduceEffects == true` (THERMAL_STATUS_SEVERE+, VM đặt): tắt blink (viền tĩnh `danger` + banner), bỏ mọi chuyển cảnh, giữ cuộn tức thời (`scrollToItem`).
- Giữ sáng (`keepScreenOn`) nhưng cho phép `brightness` riêng của Live (FR-SET-001) qua `Window` ở `Route`.

## 4. Danh sách & ảnh
`LazyColumn` luôn `key` + `contentType`; item không lồng `LazyColumn`; không `Modifier.composed`; icon dùng `ImageVector` (Material Icons core) hoặc vector drawable, không bitmap lớn.

## 5. Đo & kiểm
- Compiler reports (`-P…composeCompiler.reportsDestination`) để thấy kiểu unstable/không skippable; mục tiêu: không có composable `restartable but not skippable` ở `ui/live`.
- Layout Inspector "recomposition counts" khi diễn tập; macrobenchmark/baseline profile (SWE.4/Phase sau).
- Review R17 kiểm các điểm trên theo code (không đo thời gian trong agent).
