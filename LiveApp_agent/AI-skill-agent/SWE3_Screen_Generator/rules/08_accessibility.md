# 08 — Accessibility

Nguồn: NFR-A11Y-001 (tương phản ≥ 7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤ 3 lần/giây), SRS §6 (vùng chạm), NFR-USE-001.

## 1. Live Mode

| Yêu cầu | Cách đạt | Kiểm |
|---|---|---|
| Tương phản ≥ 7:1 | Chỉ dùng cặp màu ✔ ở `rules/01 §1`; chữ `onBackground`/`accent`/`info` trên `background`; chữ `onAccent`/`onInfo` trên khối `accent`/`info` | review R03/R19 |
| Nhấp nháy ≤ 3 Hz | `BlinkBorder(hz ≤ 3)`; duration của `infiniteRepeatable` đủ lớn (Reverse: `durationMillis ≥ 167`; Restart: ≥ 334) | checker C08 |
| Vùng chạm ≥ 64 dp, cách nhau ≥ 8 dp | `min=64dp`/`liveTouchMin` | C03 |
| Không chỉ dùng màu | Banner luôn có icon + chữ ("Cảnh báo mức 3"); trạng thái PAUSED/FALLBACK có icon + nhãn | R19 |
| Banner đọc được bởi dịch vụ trợ năng | `Modifier.semantics { liveRegion = LiveRegionMode.Assertive }` cho severity 3; `Polite` cho severity 2/reminder | R19 |
| Không phụ thuộc cử chỉ độc quyền | Mọi cử chỉ fallback (chạm nửa trên/dưới, chạm giữ) có nút thay thế hoặc phím media (FR-LIVE-012) | R19 |

## 2. Pre-Live (TalkBack đầy đủ)
1. Mọi `Icon`/`Image` có `contentDescription` (chuỗi từ `strings.xml`) hoặc `null` có chủ ý (trang trí) — checker C11 cảnh báo khi thiếu tham số.
2. `IconButton`/vùng clickable tùy biến: `Role.Button`, `onClickLabel`; công tắc: `Role.Switch` + `stateDescription`.
3. Tiêu đề màn/mục: `Modifier.semantics { heading() }`.
4. Thứ tự focus = thứ tự đọc (khớp thứ tự dòng trong component table); dùng `traversalIndex` chỉ khi bắt buộc.
5. Thao tác kéo-thả (FR-TPL-002) có `customActions` "Chuyển lên"/"Chuyển xuống".
6. Trường nhập: nhãn + `supportingText` lỗi; lỗi công bố qua `liveRegion = Polite`.
7. Gộp nội dung thẻ (`Modifier.semantics(mergeDescendants = true)`) để TalkBack đọc 1 lần.
8. Vùng chạm ≥ 48 dp (`minimumInteractiveComponentSize()` mặc định của Material 3).
9. Font scale đến 2.0 không cắt chữ/che nút (dùng `heightIn(min)`, `wrapContentHeight`, cuộn).
10. Màu đỏ/vàng severity luôn đi kèm biểu tượng + chữ ("Mức 3").

## 3. Haptic / âm
Rung 200 ms (severity 3), âm "Ting" mốc timeline là **tùy chọn người dùng**; phát qua `UiEffect` (rules/06), không là kênh thông tin duy nhất (luôn có banner hiển thị).

## 4. Kiểm tra
Checker (C01, C03, C08, C11) + review R19 (đọc bảng component, kiểm `semantics`/`contentDescription` theo từng dòng). TalkBack thực tế = thử tay của chủ dự án ở Pre-Live (ghi vào QA Log nếu phát hiện).
