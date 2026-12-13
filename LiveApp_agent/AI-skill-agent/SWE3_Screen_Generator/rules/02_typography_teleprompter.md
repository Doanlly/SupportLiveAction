# 02 — Typography & cỡ chữ teleprompter (24–64 sp)

Nguồn: SRS §6 (font, "dòng tối đa ~32 ký tự ở 48 sp (màn ngang)"), FR-SET-001 (24–64 sp, bước 4; mirror), FR-LIVE-002, NFR-A11Y-001.

## 1. Font
- **Be Vietnam Pro** (đủ dấu tiếng Việt), sans-serif đậm: dùng `Regular 400`, `SemiBold 600`, `Bold 700`.
- Tệp `.ttf` đặt ở `src/ui/src/main/res/font/be_vietnam_pro_regular.ttf | be_vietnam_pro_semibold.ttf | be_vietnam_pro_bold.ttf` (OFL — chủ dự án tải; agent KHÔNG tải mạng). Thiếu tệp → build lỗi `R.font.*`: ghi nhắc trong báo cáo, KHÔNG thay bằng font khác trong code sinh.
- `FontFamily` khai **một chỗ** (`Type.kt`); cấm `FontFamily.*`/`fontFamily =` ở file khác.

## 2. Token `LdTypography`

| Token | Cỡ | Weight | Dùng cho |
|---|---|---|---|
| `title` | 28 sp | Bold | tiêu đề màn Pre-Live |
| `body` | 16 sp | Regular | nội dung Pre-Live |
| `label` | 14 sp | SemiBold | nhãn, chip |
| `button` | 20 sp (Pre-Live) | SemiBold | nút |
| `banner` | 32 sp | Bold | banner cảnh báo/mốc trong Live |
| `clock` | 36 sp | Bold, `tabular-nums` (`fontFeatureSettings = "tnum"`) | đồng hồ đạo diễn |
| `caption` | 12 sp | Regular | chú thích Pre-Live (không dùng trong Live) |
| `teleprompter(sizeSp)` | **24–64 sp, bước 4**, mặc định 48 | Bold | nội dung kịch bản trong Live |

Luôn đơn vị `sp` (theo font scale hệ thống ở Pre-Live). Hằng `sp` thô ngoài `ui/theme/` bị checker chặn (C12).

## 3. Teleprompter

1. `LiveUiState.fontSizeSp: Int` ∈ {24, 28, …, 64}; VM clamp/đảm bảo bội 4 (UI không tự làm tròn). Mặc định 48.
2. `lineHeight = fontSize × 1.35` (A-UI-TYPE-01), `letterSpacing = 0`.
3. **Độ rộng cột đọc**: ≈ 32 ký tự ở 48 sp ⇒ `charsPerLine ≈ 32 × 48 / sizeSp` (A-UI-TYPE-02; ký tự ≈ 0.55 em ở Be Vietnam Pro Bold). Cột đọc = `Modifier.widthIn(max = charsPerLine × 0.55 × sizeSp dp)` rồi canh giữa/trái (không giãn hết màn ngang rộng). Portrait: bề rộng = toàn bộ trừ padding.
4. **Phân màu dòng**: đã đọc = `readLine`; **câu hiện tại = `onBackground` + Bold + vạch nhấn trái 4 dp `accent`**; các câu tiếp theo = `onBackground`, Regular… (weight giảm, không giảm màu).
5. **Vùng đọc = 1/3 trên màn hình** (FR-LIVE-002): câu hiện tại neo tại tung độ ⅓ chiều cao vùng nội dung; cuộn là offset của danh sách, không tạo lại danh sách (rules/10).
6. **Mirror** (kính teleprompter, FR-SET-001): `Modifier.graphicsLayer { scaleX = if (uiState.mirror) -1f else 1f }` chỉ áp lên **vùng đọc**, KHÔNG áp lên nút panic/banner/đồng hồ (người nói phải đọc được điều khiển); gesture "chạm nửa trên/dưới" của fallback không bị đảo.
7. Không cắt chữ giữa từ: `softWrap = true`, `overflow = Clip` chỉ khi hết vùng, không `Ellipsis` cho teleprompter.
8. `Text` trong Live: không `fontSize =` riêng; không `alpha`; không `maxLines` làm mất chữ câu hiện tại.

## 4. Quy tắc chữ trong banner Live
Banner severity 3: "Đã nói: … → Hãy nói: …" dùng `banner` (32 sp Bold), chữ `onBackground`, tối đa 3 dòng, `maxLines=3` + co `autoSize` bị cấm (làm đổi cỡ gây khó đọc) → nội dung gợi ý do domain rút gọn ≤ 60 ký tự (A-UI-TYPE-03).
