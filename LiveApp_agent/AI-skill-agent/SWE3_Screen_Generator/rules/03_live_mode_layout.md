# 03 — Live Mode layout (S10, và S14 Rehearsal dùng chung)

Nguồn: SRS §4.8 (FR-LIVE-002..016), §5.2 (trạng thái), §6 (bố cục), NFR-A11Y-001, NFR-THERM-001. Mode `live` ⇒ file này BẮT BUỘC.

## 1. Luật cứng (checker + review R03)

| # | Luật | Nguồn | Kiểm |
|---|---|---|---|
| L1 | Mọi vùng chạm (Button, IconButton, Switch, Checkbox, `.clickable`) ≥ **64 dp** cả 2 chiều (`min=64dp` hoặc `LdTheme.dimens.liveTouchMin`); khoảng cách giữa 2 vùng chạm kề nhau ≥ 8 dp | SRS §6 | C03 |
| L2 | Nhấp nháy ≤ **3 Hz** (chu kỳ đầy đủ ≥ 333 ms); mặc định 2 Hz | FR-LIVE-006, NFR-A11Y-001 | C08 |
| L3 | Chữ trong Live tương phản ≥ **7:1** (chỉ cặp màu ✔ ở `rules/01 §1`); không chữ `danger`, không chữ trên nền `danger` | NFR-A11Y-001 | R03 |
| L4 | Nền `background` Pure Black; không vùng trắng lớn | SRS §6 | C01 |
| L5 | Panic buttons **cố định cạnh phải (landscape)** hoặc **cạnh dưới (portrait)**, không cuộn theo nội dung | SRS §6, FR-LIVE-010 | `AdaptiveBar` |
| L6 | Vùng đọc = **⅓ trên** của vùng nội dung; câu hiện tại neo tại đó | FR-LIVE-002 | R01 |
| L7 | Giữ màn hình sáng (`View.keepScreenOn = true`, trả lại khi rời) | FR-LIVE-016 | `KeepScreenOnEffect` |
| L8 | Live chạy **offline**: Composable/ViewModel màn Live không gọi mạng, không phụ thuộc `sync`/`billing` | SRS §6, FR-ACC-001 | C06 |
| L9 | Không popup nhỏ khó chạm; xác nhận (Kết thúc, đóng panic) dùng nút ≥ 64 dp, chữ `banner`/`button` | SRS §6 | L1 |
| L10 | Không animation trang trí (chỉ: cuộn teleprompter, blink viền ≤ 3 Hz). `reduceEffects` (NFR-THERM-001) ⇒ tắt mọi hiệu ứng ngoài hai thứ trên | NFR-THERM-001 | R03 |
| L11 | Back hệ thống **không** thoát Live: `BackHandler` → phát `UiEvent.EndRequested` → hộp xác nhận | FR-LIVE-014/015 | R12 |

## 2. Bố cục (mô tả bằng bảng component — không sơ đồ)

Khối gốc = `AdaptiveRow` (landscape: Row [nội dung ¦ panic bar phải]; portrait: Column [nội dung ¦ panic bar dưới]).

| Lớp (z từ dưới lên) | Component | Vị trí | Ghi chú |
|---|---|---|---|
| 0 | Nền `background` | toàn màn | |
| 1 | Vùng đọc `readingZone` (teleprompter) | nội dung, câu hiện tại ở ⅓ trên | gesture fallback: chạm nửa trên = lùi 1 câu, nửa dưới = tiến 1 câu, chạm giữ = tạm dừng (FR-LIVE-004; chỉ bật khi `uiState.fallbackActive`) |
| 2 | Dải trạng thái `statusStrip` | trên cùng nội dung | đồng hồ: đã trôi / còn lại / mốc kế tiếp (FR-LIVE-008) + chỉ báo trạng thái (LIVE/PAUSED/FALLBACK) bằng icon+chữ |
| 3 | `reminderCard` (thẻ `info` "Nhắc: hãy nói …") | dưới `statusStrip` | FR-LIVE-007; nền `info`, chữ `onInfo` (8.26:1); nút "Đã nói" ≥ 64 dp tùy chọn |
| 4 | `milestoneBanner` (mốc timeline, nút **Xong** / **Bỏ qua**) | overlay trên vùng đọc | FR-LIVE-009; 2 nút ≥ 64 dp |
| 5 | `alertBanner` (severity 2/3) | overlay, sát đỉnh | FR-LIVE-006 (§3) |
| 6 | `alertBorder` (`BlinkBorder`, `danger`) | viền toàn màn | chỉ severity 3 |
| 7 | `interruptBanner` "Mất micro" | overlay | FR-LIVE-014, trạng thái `PAUSED_INTERRUPTED` |
| 8 | `panicBar` (`AdaptiveBar`, 3 nút) | cạnh phải/dưới, thickness `panicBarThickness` | FR-LIVE-010; nội dung nhãn theo loại phiên, đã qua tiền kiểm (do domain cấp) |
| 9 | `panicPopup` (nội dung gợi ý lời thoại) | overlay giữa | đóng ⇒ UiEvent `PanicDismissed`; **không thay đổi vị trí câu** (FR-LIVE-011 — VM giữ `currentSentenceIndex`) |

## 3. Cảnh báo (FR-LIVE-006) — mẫu thể hiện

| Severity | Thể hiện UI | Thời lượng | Haptic | Chữ |
|---|---|---|---|---|
| 1 | không hiển thị (chỉ báo cáo) | — | — | — |
| 2 | `alertBanner` viền + khối `accent`, chữ `onAccent` | 3 s | không rung | `banner` |
| 3 | `alertBorder` `danger` nhấp nháy (`hz ≤ 3`) **+** `alertBanner` nền `background`, viền `danger` 6 dp, chữ `onBackground`: "Đã nói: … → Hãy nói: …" | viền 3 s; banner 5 s | rung 200 ms (do `UiEffect.Vibrate(200)`, **không** gọi trong Composable) | `banner` |

Thời lượng/đếm ngược do **ViewModel/engine** điều khiển (`uiState.alert` đổi về `null`); Composable chỉ vẽ theo `uiState.alert`. Cùng 1 mục không báo lặp 10 s (FR-LIVE-005) — logic ở domain.

## 4. UI variants chuẩn của S10 (mỗi variant ≥ 1 `@Preview`)

`NORMAL` · `PAUSED_MANUAL` · `PAUSED_INTERRUPTED` · `FALLBACK` · `ALERT_SEV2` · `ALERT_SEV3` · `REMINDER` · `MILESTONE` · `PANIC_POPUP` — ánh xạ trạng thái SRS §5.2 (`LIVE`, `PAUSED_MANUAL`, `PAUSED_INTERRUPTED`, `FALLBACK`). Preview matrix tối thiểu: NORMAL × {landscape, portrait} × fontSize {24, 48, 64}; ALERT_SEV3 × landscape; PANIC_POPUP × portrait.

## 5. Hands-free (FR-LIVE-012)
Phím media/âm lượng được xử lý ở `Activity`/`MediaSession` (ngoài Composable) và đẩy vào ViewModel; UI không bắt `KeyEvent` ngoại trừ `BackHandler`. Màn Live chỉ cần hiển thị kết quả (cuộn, trạng thái).

## 6. Điều cấm trong màn Live
`Dialog` mặc định Material (nút nhỏ), `Snackbar` (tự biến mất khó đọc), `Toast`, hộp nhập văn bản, danh sách cuộn thứ hai cạnh teleprompter, animation `AnimatedContent` lớn, `Modifier.alpha` lên chữ, màu thô, gọi `Vibrator`/`AudioManager` trong Composable.
