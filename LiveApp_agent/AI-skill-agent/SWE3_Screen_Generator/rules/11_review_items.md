# 11 — Review `/review-screen`: 19 review item cho Compose

Read-only: review KHÔNG sửa source/spec; output duy nhất `docs/REVIEW/LD_UI_<ScreenID>_Review.md`. Chuẩn so sánh = **Screen Spec (APPROVED) + rules/01–10**. Source lệch rule = finding, không "thích nghi".
(17 item gốc được giữ số thứ tự R01–R17 nhưng nội dung chuyển sang Compose; R18–R19 bổ sung SRS conformance + a11y.)

## 1. Result
| Result | Khi nào |
|---|---|
| `OK` | mọi nhánh/yêu cầu của spec có xử lý đúng, không xử lý thừa |
| `NG` | thiếu/sai/thừa so với spec hoặc rule; ghi phía lỗi `(Screen)`/`(Route)`/`(VM)`/`(Theme)` + hậu quả + dòng spec |
| `Confirm` | spec mơ hồ, spec `Status = DRAFT`, hoặc ASSUMPTION chưa `approved` — chưa kết luận; gom vào "Danh sách Confirm" cuối report |
| `N/A` | item không áp dụng cho màn (vd R15 ở màn Pre-Live không có phím media) |

## 2. Danh mục item

| # | Item | Kiểm (nguồn so sánh) | Tự động |
|---|---|---|---|
| R01 | **Component conformance** — mỗi dòng bảng component: có trong code, đúng `Kind`, `Parent`, thứ tự, `Visible`, `Binds`, có `testTag("<ScreenID>_<Name>")` | spec §Component table ↔ `*Screen.kt` | C13 một phần |
| R02 | **Feedback (haptic/âm)** — haptic/âm chỉ qua `UiEffect`; rung 200 ms ở severity 3, "Ting" tùy chọn ở mốc; không là kênh duy nhất | spec §UiEffect, rules/08 §3 | C09 |
| R03 | **Live Mode rules** — L1–L11 (rules/03): vùng chạm ≥ 64 dp, blink ≤ 3 Hz, tương phản ≥ 7:1, Pure Black, panic bar đúng cạnh, vùng đọc ⅓ trên, keep-screen-on, offline, không popup nhỏ | rules/03 | C01 C03 C08 |
| R04 | **Theme token** — chỉ `LdTheme.colors/typography/dimens`; không màu/`sp` thô; không `FontFamily` ngoài Type.kt; không đổi `MaterialTheme` ngoài `LdTheme` | rules/01–02 | C01 C12 |
| R05 | **String resource** — mọi chữ qua `stringResource`; key trong spec `Strings` ⊆ `strings.xml`; không key thừa; format args/plurals đúng | rules/09 | C04 |
| R06 | **Font/icon/asset** — Be Vietnam Pro khai báo ở `Type.kt`; icon là `ImageVector`/vector drawable; icon có `contentDescription` hoặc `null` chủ ý | rules/02, 08 | C11 |
| R07 | **Event emission** — mỗi component có `Event` trong spec gọi đúng `onEvent(<Name>UiEvent.X)`; không xử lý logic tại chỗ (không `if` nghiệp vụ trong `onClick`) | spec §Component/UiEvent | — |
| R08 | **Lifecycle & effects** — `collectAsStateWithLifecycle`; `LaunchedEffect`/`DisposableEffect` có key đúng + dọn dẹp (keepScreenOn trả lại, brightness trả lại); không rò rỉ listener | rules/06 §1, rules/03 L7 | — |
| R09 | **Threading & coroutines** — không blocking/IO trong composition; không `GlobalScope`/`runBlocking`; `rememberCoroutineScope` chỉ cho việc UI thuần; VM dùng dispatcher inject, UseCase main-safe | rules/06 §4 | C09 |
| R10 | **Initial state & entry** — `UiState()` mặc định dựng được; Pre-Live có Loading/Empty/Error; vào màn từ nhiều đường (bình thường, khôi phục `RECOVERABLE`, xoay màn) cho kết quả đúng | spec §UiState, §UI variants | — |
| R11 | **UI variants coverage** — mỗi dòng `UI variants` được render đúng điều kiện + có `@Preview` tương ứng | spec §UI variants/Preview matrix | C05 một phần |
| R12 | **Navigation out & state retention** — mỗi dòng T-FLOW ↔ 1 điểm điều hướng (qua `UiEffect`/lambda ở Route); back stack đúng rules/05 §3; `BackHandler` ở Live; không `NavController` trong Screen/VM; trạng thái sống qua xoay/process death (`rememberSaveable`/`SavedStateHandle`/DB) | spec §T-FLOW, rules/05 | C07 |
| R13 | **One-shot effects** — `UiEffect` qua `Channel`/`receiveAsFlow`, thu 1 lần trong Route, không replay khi xoay; không cờ `consumed` | rules/06 §3 | — |
| R14 | **Alerts/banners/dialogs** — severity 2/3, nhắc câu bắt buộc, mốc timeline, panic popup, override dialog đúng thể hiện + thời lượng + màu theo rules/03 §3, rules/04 §1 | spec, rules/03–04 | — |
| R15 | **Hands-free input** — phím media/âm lượng xử lý ngoài Composable, đẩy vào VM; UI chỉ hiển thị kết quả (FR-LIVE-012) | rules/03 §5 | — |
| R16 | **Architecture compliance** — Screen stateless; Route stateful; VM giữ `StateFlow`+`Channel`; Composable không import `domain`/`data`/Room/Retrofit/Supabase/Billing/AudioRecord; Hilt; module `ui` không phụ thuộc ngược | rules/06 | C06 C07 C10 |
| R17 | **State & render** — UiState bất biến `@Immutable`, có default, không `Context`/entity; tần suất cao tách riêng; `ImmutableList`; key trong Lazy; đọc trì hoãn; recomposition không lan | rules/06, rules/10 | — |
| R18 | **SRS conformance** — mỗi `Source ID` trong bảng Traceability có ≥ 1 component thực hiện; AC tương ứng kiểm được từ UI variants; không component nào không có nguồn (trừ ASSUMPTION ghi QA Log) | SRS nguồn §4, SWE.1 SRS | — |
| R19 | **Accessibility** — rules/08: contentDescription, `semantics`, liveRegion, customActions, font scale, không chỉ màu, TalkBack ở Pre-Live | rules/08 | C11 |

## 3. Checker (ánh xạ mã → luật)

| Mã | Luật | Mức |
|---|---|---|
| C01 | Màu thô (`Color(0x…)`, `Color.<Tên>`, `"#RRGGBB"`) ngoài `theme/` | error |
| C02 | Toán tử `!!` | error |
| C03 | Live: vùng chạm tương tác không có `min ≥ 64dp`/`liveTouchMin` (hoặc có số `< 64`) | error |
| C04 | Chuỗi hiển thị literal (không qua `stringResource`) | error |
| C05 | Thiếu `@Preview` trong file `*Screen.kt` | error |
| C06 | Import tầng cấm trong Composable (`domain`, `data`, Room, Retrofit/OkHttp, Supabase, Billing, `AudioRecord`, `SpeechRecognizer`) | error |
| C07 | `*Screen.kt` không stateless (tham số/biểu thức `ViewModel`, `hiltViewModel`, `viewModel()`, `NavController`) | error |
| C08 | Tốc độ nhấp nháy > 3 Hz (`hz`/`BLINK_HZ`, `infiniteRepeatable` + `tween`) | error |
| C09 | API cấm trong Composable: `Vibrator*`, `AudioManager`, `MediaPlayer`, `Toast`, `GlobalScope`, `runBlocking`, `Thread.sleep`, `viewModelScope`; Live thêm `Snackbar`, `AlertDialog`, `Dialog(` | error |
| C10 | Package không phải `app.livedirector.ui.<…>`; composable công khai thiếu tham số `modifier` | warn |
| C11 | `Icon`/`Image` thiếu `contentDescription` | warn |
| C12 | `sp` thô ngoài `theme/` | error |
| C13 | `*Screen.kt` không có `testTag(` | warn |
| C15 | `@Preview` không bọc `LdTheme` | warn |
| C20 | (cần `--spec`) component thiếu `testTag` / testTag thừa | error / warn |
| C21 | (cần `--spec`) key Text thiếu trong `strings.xml` hoặc không được tham chiếu | error |
| C22 | (cần `--spec`) UiEvent/UiEffect thiếu khai báo; component không phát đúng Event | error |
| C23 | (cần `--spec`) UI variant thiếu `@Preview` | error |

`py -I tools/check_compose_screen.py <file|dir>… [--mode live] [--spec <spec.md> --strings <strings.xml>] [--strict]`; `screen_spec.py --lint <spec>` kiểm spec (S-codes).

## 4. Khung report (`docs/REVIEW/LD_UI_<ScreenID>_Review.md`)

```
# <ScreenID> — <Tên màn> (<Name>Screen)
- Spec: <path> (Status …) · Source: <path> · Checker: <lệnh + kết quả> · Items: … · Ngày: YYYY-MM-DD

## R<nn> — <Tên item>
| Component ID | Spec requirement | Source (file:dòng) | Result | Description |
### Tổng kết R<nn>
| | OK | NG | Confirm | N/A |

## Danh sách Confirm (hỏi chủ dự án)
| # | Component/Mục | Câu hỏi |
```
- Trích dẫn: tên file đầy đủ + `L<dòng>` lấy từ **Grep có số dòng**, không ước lượng. Component nhiều nhánh (variant) liệt kê từng nhánh; nhánh không có code → "**không có xử lý**".
- Mỗi `NG` ghi phía lỗi, hậu quả, dòng spec; mỗi `Confirm` có trong danh sách cuối. Report KHÔNG có sơ đồ/ảnh.
