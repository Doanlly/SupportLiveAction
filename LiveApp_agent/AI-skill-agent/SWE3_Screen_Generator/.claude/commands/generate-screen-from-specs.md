# /generate-screen-from-specs

Sinh **màn hình Compose hoàn chỉnh** (stateless Screen + UiState/UiEvent/UiEffect + `@Preview` đủ variant + `strings.xml`) từ **Screen Spec** ("specs" = SRS + spec do agent tự thiết kế, đã/đang chờ duyệt). Chạy `gen_layout.py` rồi **hoàn thiện** các phần tool chưa làm được. Không ViewModel/nghiệp vụ (→ `/generate-screen-logic`).

## ⚙ Cấu hình

| Vai trò | Nơi |
|---|---|
| Hồ sơ | `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` |
| Rule | `rules/00`, `01`, `02`, `03` hoặc `04`, `06 §1–3`, `07`, `08`, `09`, `10` |
| Tool | `gen_layout.py`, `gen_theme.py`, `screen_spec.py`, `check_compose_screen.py` |
| Spec / Output | `../../docs/SWE.3/ui/LD_SWE3_UI_<ScreenID>_<Name>.md` → `../../src/ui/src/main/java/app/livedirector/ui/<feature>/` + `res/values/strings.xml` |

## 🧭 MODE
| Mode | Khi nào |
|---|---|
| **Mode 1 — tạo mới** (mặc định) | Chưa có `<Composable>.kt` cho màn này |
| **Mode 2 — cập nhật source có sẵn** | Đã có source; cần đưa về đúng spec/rule (token `mode2` hoặc phát hiện file đã tồn tại → hỏi 1 câu xác nhận) |

## Input (`$ARGUMENTS`)
```
[mode1|mode2] <ScreenID | spec_path> [out=../../src/ui]
```
Không có spec → chạy `/design-screen-spec <ScreenID>` trước (không xin tài liệu ngoài).

## ⚡ EXECUTION DISCIPLINE
1. Đọc rule 1 lần; spec đọc 1 lần (qua `screen_spec.py --json` nếu cần cấu trúc).
2. Phân tích trong đầu; chat chỉ in câu hỏi xác nhận (Mode 2) và báo cáo cuối.
3. Mỗi file = 1 lần Write/Edit; không đọc lại để verify — dùng checker.
4. **Không nghiệp vụ** trong Composable; không ViewModel/Hilt/NavController trong `*Screen.kt`.
5. Mơ hồ nhỏ → `ASSUMPTION` (thêm dòng vào QA Log); chỉ hỏi chủ dự án khi là quyết định sản phẩm.

# MODE 1 — Tạo mới

## BƯỚC 1 — Spec + theme
Lint spec (`screen_spec.py --lint`). Thiếu theme → `gen_theme.py`. Spec `DRAFT` → tiếp tục nhưng ghi nhận trong báo cáo.

## BƯỚC 2 — Skeleton
`py -I tools/gen_layout.py --spec <spec.md> --out ../../src/ui` → Screen + UiState + kit + strings (như `/generate-layout` BƯỚC 3).

## BƯỚC 3 — Hoàn thiện (làm tay, theo rule)
| Việc | Chuẩn |
|---|---|
| `LazyColumn` item (`TODO(layout)`) | `key`, `contentType`; Live teleprompter: câu hiện tại `onBackground` + vạch nhấn, đã đọc `readLine` (`rules/02 §3`); không logic nghiệp vụ |
| `Custom` stub | Hiện thực bằng `pointerInput`/layout; **chỉ phát `UiEvent`** đúng bảng spec; Live: vùng chạm ≥ 64 dp |
| PreviewData | Câu thoại tiếng Việt thực tế (Live ≥ 20 câu); fixture cho **mỗi** variant trong `Preview matrix` |
| a11y | `contentDescription`, `semantics { heading() / liveRegion / customActions }` (`rules/08`); không chỉ màu |
| Hiệu năng | `key`, `remember`, `derivedStateOf`, đọc trì hoãn (`rules/10`); Live: không recompose toàn màn theo partial |
| UiState | Kiểu/mặc định đúng bảng; `ImmutableList`; `@Immutable`; không `Context`/entity |
| Strings | Key đúng spec; thêm key mới → thêm vào bảng Strings của spec + sinh lại khối (không sửa tay trong khối) |
| Pre-Live | Có `Loading/Empty/Error`; `Scaffold` + `TopAppBar`; hộp thoại xác nhận qua `UiEffect` |

## BƯỚC 4 — Kiểm (lặp ≤ 3 vòng)
```
py -I tools/check_compose_screen.py <thư mục feature> --spec <spec.md> --strings <strings.xml>
```
Sửa tới `PASS`. Lỗi `C20–C23` (spec ↔ code) → bổ sung code (hoặc sửa spec nếu spec sai, ghi QA). Còn `warn` → xử lý hoặc ghi lý do.

## BƯỚC 5 — Báo cáo
File ghi; bảng spec↔code: số component/UiEvent/UiEffect/Preview đã phủ; ASSUMPTION mới (đã thêm QA Log); checker; TODO còn lại. **STOP** — không tự chạy review/logic trừ khi được yêu cầu.

# MODE 2 — Cập nhật source có sẵn

1. **Nạp**: đọc `*Screen.kt`, `*UiState.kt`, `strings.xml` hiện có + spec.
2. **Chuẩn kỳ vọng**: chạy `gen_layout.py --dry-run` (in ra stdout, không ghi) để có bản tham chiếu.
3. **Diff & phân loại**: `[THÊM]`, `[SỬA]`, `[XÓA]` theo từng component/Event/Preview/string; kèm nguồn (dòng spec / rule). Không đụng code viết tay hợp lệ.
4. **Báo & CHỜ CONFIRM (STOP)**: bảng `# | file | loại | vị trí | rule/spec | mô tả | đề xuất`.
5. **Áp dụng** phần đã duyệt (Edit) → chạy checker → báo cáo.

## Quy tắc then chốt
1. Spec là nguồn sự thật; đổi bố cục → đổi spec trước.
2. Token only: `LdTheme.colors/typography/dimens`; không `Color(…)`, `.sp` thô, `FontFamily` ngoài theme (C01/C12).
3. Live: `min ≥ 64dp`, blink ≤ 3 Hz, tương phản ≥ 7:1, không Dialog/Snackbar/Toast, panic bar đúng cạnh (`rules/03`).
4. Mọi chuỗi hiển thị qua `stringResource` (C04); `!!` cấm (C02).
5. Hành động = `onEvent(<Base>UiEvent.X)`; điều hướng/rung/âm = `UiEffect` do Route xử lý — **không** trong Screen.
6. Mỗi variant ≥ 1 `@Preview` bọc `LdTheme` (C05/C15/C23).
