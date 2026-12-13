# 04 — Pre-Live: biên tập kịch bản (highlight severity) & mẫu cho các màn còn lại (S01–S09, S11–S14)

## 1. S07 — Biên tập kịch bản + tiền kiểm (FR-PRE-001..004, FR-TPL-001/002)

### 1.1 Highlight theo severity (FR-PRE-002)

| Severity | Kiểu đánh dấu trong văn bản | Token | Chữ |
|---|---|---|---|
| 1 | gạch chân (`TextDecoration.Underline`), không đổi nền | `severity1` (`#B39852`, A-UI-THEME-01) | `onBackground` |
| 2 | nền `accent` | `accent` | `onAccent` (đen) |
| 3 | nền `danger` | `danger` | `onDanger` (trắng; 4.83:1 — đạt AA cho Pre-Live) |

- Dựng bằng `AnnotatedString` với `SpanStyle` từ `uiState.highlights: List<HighlightUi(start, end, severity, id)>`. **Việc quét, debounce 300 ms (FR-PRE-001), tìm gợi ý thay thế đều ở ViewModel/domain** — Composable chỉ nhận danh sách đã tính.
- Ý nghĩa không chỉ bằng màu: mỗi đoạn severity ≥ 2 có icon cảnh báo ở lề + `semantics { contentDescription = "Mức 3: …" }` (rules/08).
- Chạm vào đoạn đánh dấu → `UiEvent.HighlightClicked(id)` → `uiState.popover` ≠ null → hiện popover: lý do, nguồn chính sách, gợi ý thay thế, nút **Thay 1 chạm** (`UiEvent.ReplaceHighlight(id)`) — nút ≥ 48 dp. Popover dùng `Popup`/`ModalBottomSheet` của Material 3; vị trí neo tính từ `TextLayoutResult.getBoundingBox(offset)` (UI thuần).
- Thiếu câu bắt buộc theo ngành (FR-PRE-003): banner trên editor + nút **Chèn vào Block** (`UiEvent.InsertMandatoryClicked`).
- "Bắt đầu Live" khi còn severity 3/thiếu câu bắt buộc (FR-PRE-004) → `UiEffect.ShowOverrideDialog` → `AlertDialog` xác nhận; override ghi log do ViewModel.
- Editor: `BasicTextField(value = TextFieldValue)` hoặc `TextField` + `visualTransformation` để vẽ span; mỗi block là một item `LazyColumn` (`key = blockId`).
- Kéo thả đổi thứ tự block sản phẩm (FR-TPL-002): dùng `detectDragGesturesAfterLongPress` hoặc thư viện reorder; **bắt buộc có thao tác thay thế cho TalkBack**: `semantics { customActions = [Lên, Xuống] }` (rules/08).

### 1.2 Pre-Live editor — quy tắc khác
Không lưu bản nháp trong Composable; mọi thay đổi văn bản → `UiEvent.TextChanged(blockId, text)` (VM debounce/lưu). Con trỏ/selection giữ bằng `rememberSaveable(stateSaver = TextFieldValue.Saver)`.

## 2. Mẫu khung cho các màn Pre-Live

| Thành phần | Chuẩn |
|---|---|
| Khung | `Scaffold(topBar = TopAppBar, snackbarHost, content)`; nền `background`; nội dung `LazyColumn` hoặc `Column` + `verticalScroll` |
| Biến thể bắt buộc | `Content`, `Loading` (`CircularProgressIndicator` + chữ), `Empty` (câu giải thích + 1 nút hành động), `Error` (thông điệp + nút Thử lại). Thiếu variant = `NG` ở review R10/R11 |
| Thông báo ngắn | `UiEffect.ShowMessage(UiText)` → `SnackbarHost` (chỉ Pre-Live) |
| Hộp thoại xác nhận | `AlertDialog`; nút phá hủy dùng `danger` làm viền/icon, không tô đặc đỏ + chữ nhỏ |
| Form | `OutlinedTextField` + `supportingText`; lỗi hiển thị bằng chữ + icon (không chỉ màu); `imeAction` đúng; validation ở VM (`UiState.fieldErrors`) |
| Danh sách | `key = id`, `contentType`; hành động xóa có xác nhận hoặc undo |
| Vùng chạm | ≥ 48 dp (`LdTheme.dimens.preLiveTouchMin`) |
| Cỡ chữ | token `LdTypography`; hỗ trợ font scale tới 2.0 mà không cắt chữ (`Modifier.heightIn(min)` thay vì `height` cố định) |

## 3. Gợi ý thiết kế từng màn (điểm khởi đầu cho `/design-screen-spec`; đều là ASSUMPTION khi dùng)

| Màn | Bố cục khuyến nghị | Ghi chú nguồn |
|---|---|---|
| S01 Onboarding | `HorizontalPager` 3 bước + bước chọn ngành (chip nhiều lựa chọn) + màn đồng ý riêng 3 mục (a)(b)(c) với `Switch` (b),(c) mặc định TẮT | FR-ACC-003; NFR-USE-001 (≤ 5 phút đến diễn tập) |
| S02 Login | Email OTP (2 bước) + nút Google; trạng thái gửi OTP/lỗi | FR-ACC-001 |
| S03 SessionList | Danh sách phiên + nút "Phiên mới" + nhân bản (FR-SES-003) + trạng thái rỗng | luồng chính S03→S04 |
| S04 SessionEditor | Form: tên, nền tảng (SegmentedButton), loại phiên, ngành (chip), thời lượng {30,60,90,120,tùy chỉnh 10–240} | FR-SES-001 |
| S05 Products | Danh sách sản phẩm + form; chặn lưu khi < 2 USP; cờ giấy xác nhận QC bắt buộc với TPBVSK | FR-PRD-001 |
| S06 ScriptGenerator | Chọn tone + nút "Tạo kịch bản AI" + tiến trình ≤ 30 s + lỗi `AI_SCHEMA_ERROR` + quota còn lại | FR-AI-001..005 |
| S07 ScriptEditor | §1 | |
| S08 Timeline | Danh sách mốc (mm:ss, loại, nội dung, âm báo on/off) + nút áp khung mẫu 30/60/90/120 | FR-TML-001..003 |
| S09 PreLiveChecklist | Danh sách kiểm: micro, test 5 s (thanh mức tín hiệu), pin ≥ 30%, DND, phiên bản từ điển, tối ưu pin OEM; nút "Bắt đầu" bị khóa tới khi OK/override | FR-LIVE-001, NFR-OEM-001 |
| S11 Report | Thẻ số liệu (thời lượng, vi phạm theo mức, Top 3 từ, Execution Rate, độ phủ) + lịch sử/xu hướng | FR-RPT-001/003 |
| S12 Settings | Cỡ chữ 24–64 (slider bước 4 + xem trước câu mẫu), hướng, mirror, độ sáng Live, 3 công tắc riêng tư, xóa tài khoản (xác nhận 2 lớp) | FR-SET-001/002, FR-ACC-002 |
| S13 UpgradePro | So sánh Free/Pro, nút mua Google Play Billing; KHÔNG VietQR/PayOS/SePay/QR | FR-PAY-001..003 |
| S14 Rehearsal | Dùng bố cục S10 + bảng điểm cuối buổi (rút gọn không chấm điểm ở MVP) | FR-LIVE-017 |
