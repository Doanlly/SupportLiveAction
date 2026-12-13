# 01 — Theme tokens (Pure Black) — Color.kt / Type.kt / Theme.kt

Nguồn: SRS §6 (bảng màu), NFR-A11Y-001. Scaffold: `py -I tools/gen_theme.py --out src/ui` (sinh `ui/theme/{Color,Type,Theme}.kt`).
**Chỉ** `ui/theme/*` được phép chứa giá trị màu/`sp` thô. Mọi file khác dùng `LdTheme.colors.*`, `LdTheme.typography.*`, `LdTheme.dimens.*` (checker C01/C12).

## 1. Palette (SRS §6) + độ tương phản đo được

| Token `LdColors` | Hex | Vai trò (SRS) | Tương phản trên `#000000` | Dùng cho chữ trong Live (≥ 7:1)? |
|---|---|---|---|---|
| `background` | `#000000` | Nền | — | — |
| `onBackground` | `#FFFFFF` | Chữ | 21.00 | ✔ |
| `accent` | `#FBBF24` | Nhấn (severity 2, nút chính) | 12.58 | ✔ |
| `onAccent` | `#000000` | Chữ trên nền `accent` | 12.58 | ✔ |
| `info` | `#60A5FA` | Thông tin (thẻ nhắc câu bắt buộc) | 8.26 | ✔ |
| `onInfo` | `#000000` | Chữ trên nền `info` | 8.26 | ✔ |
| `danger` | `#DC2626` | Nguy hiểm (severity 3) | **4.35** | ✘ — chỉ dùng cho **viền/khối/icon**, không dùng cho chữ |
| `onDanger` | `#FFFFFF` | Chữ trên nền `danger` | **4.83** | ✘ (đạt AA 4.5, không đạt 7:1) → Live: KHÔNG đặt chữ lên nền `danger` |
| `readLine` | `#6B7280` | Dòng đã đọc | **4.34** | ✘ — xem A-UI-THEME-02 |
| `severity1` | `#B39852` | Gạch chân severity 1 (xám-vàng) | 7.5 | ✔ (A-UI-THEME-01: trung bình `readLine`/`accent`, SRS chỉ ghi "xám-vàng") |

`py -I tools/gen_theme.py --contrast` in lại bảng này (WCAG 2.x relative luminance).

### Phát hiện (FINDING) cần chủ dự án biết — ghi vào QA Log mọi màn Live
- **A-UI-THEME-02 (FINDING)** `#6B7280` trên `#000000` = 4.34:1 < 7:1 (NFR-A11Y-001). Mặc định agent: dòng đã đọc dùng `readLine` đúng SRS §6 nhưng **câu hiện tại và các câu sắp đọc luôn dùng `onBackground`** (đạt 21:1); dòng đã đọc coi là chữ phụ không còn cần đọc. Đề xuất `readLineAccessible = #9CA3AF` (8.27:1) → `T.B.D` chủ dự án chọn. Checker không chặn `readLine`.
- **A-UI-THEME-03 (FINDING)** Chữ trắng trên `#DC2626` chỉ 4.83:1. Banner severity 3 trong Live = **nền `background`, viền `danger` dày, chữ `onBackground`** (không tô đặc đỏ), nên vẫn "viền đỏ nhấp nháy" đúng FR-LIVE-006 mà đạt ≥ 7:1 cho chữ. Pre-Live (nền đỏ + chữ trắng, S07) chỉ cần AA 4.5 → cho phép.

## 2. Quy tắc dùng màu

1. Nền Live luôn `background` (Pure Black). **Không có thành phần nền trắng diện tích lớn** (SRS §6): `onBackground` chỉ là chữ/icon/đường viền mảnh, không `background(onBackground)` cho vùng > ~10% màn.
2. Không dùng `alpha` làm giảm tương phản chữ trong Live (không `.alpha(0.6f)` lên Text). Muốn làm mờ → dùng token (`readLine`) hoặc ẩn.
3. Ý nghĩa không chỉ truyền bằng màu (a11y): severity luôn kèm icon + chữ (`rules/08`).
4. Tắt dynamic color (Material You) — luôn dùng `LdColors` cố định; `LdTheme` ép dark, **không** đọc `isSystemInDarkTheme()`.
5. Pre-Live dùng cùng palette (A-UI-THEME-04: cả app tối để đồng nhất, tiết kiệm pin, không nháy sáng khi vào Live). Nền phụ (card/surface Pre-Live) = `background` + viền `readLine` 1 dp, không thêm màu xám mới ngoài bảng §1.
6. Mapping Material 3: `darkColorScheme(background, surface = background, onSurface = onBackground, primary = accent, onPrimary = onAccent, error = danger, onError = onDanger, tertiary = info, outline = readLine)`; component Material 3 lấy màu từ đó nên không cần ép từng nơi.

## 3. Dimens (`LdDimens`)

| Token | Giá trị | Nguồn |
|---|---|---|
| `liveTouchMin` | 64 dp | SRS §6 (vùng chạm tối thiểu trong Live) |
| `preLiveTouchMin` | 48 dp | Material a11y |
| `liveSpacing` | 8 dp (khoảng cách tối thiểu giữa 2 vùng chạm Live — A-UI-THEME-05) | — |
| `panicBarThickness` | 120 dp (A-UI-THEME-06, tùy chỉnh) | FR-LIVE-010 |
| `alertBorder` | 6 dp | FR-LIVE-006 |
| `screenPadding` | 16 dp | — |

Spacing/size khác dùng bội 4 dp. `dp` literal cho spacing được phép; **vùng chạm Live < 64 dp là lỗi** (C03).

## 4. Hình dạng & elevation
Bo góc 12 dp cho nút/card; Live: nút panic bo 16 dp. Không đổ bóng (elevation 0) trên nền đen — tách vùng bằng viền 1–2 dp `readLine`/`accent`.

## 5. Cấu trúc file sinh (`gen_theme.py`)
- `Color.kt`: `internal object LdPalette` (giá trị thô, duy nhất nơi có `Color(0x…)`), `@Immutable class LdColors`, `LocalLdColors`.
- `Type.kt`: `BeVietnamPro` (xem `rules/02`), `@Immutable class LdTypography` + `teleprompter(sizeSp)`.
- `Theme.kt`: `object LdTheme { colors; typography; dimens }` + `@Composable fun LdTheme(content)`; bọc `MaterialTheme(colorScheme = …)`.
