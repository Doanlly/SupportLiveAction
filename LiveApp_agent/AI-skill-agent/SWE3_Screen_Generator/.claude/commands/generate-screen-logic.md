# /generate-screen-logic

Nối **logic trình bày** vào màn Compose đã sinh theo **SWE.3 SDD** (bảng T-SEQ): sinh `<Base>Route.kt` (stateful: thu `UiState`, gửi `UiEvent`, xử lý `UiEffect`) và `<Base>ViewModel.kt` (ánh xạ `UiEvent` → UseCase → `UiState`/`UiEffect`). **Không có nghiệp vụ trong Composable**; ViewModel chỉ ánh xạ, nghiệp vụ nằm ở UseCase (domain).
Chạy SAU `/generate-screen-from-specs`. Có 2 cổng HITL: STOP-1 (mapping) và STOP-2 (diff).

## ⚙ Cấu hình

| Vai trò | Nơi |
|---|---|
| Hồ sơ | `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` |
| Rule | `rules/06_state_and_viewmodel.md` (**chính**: khung ViewModel §4, mẫu P1–P8 §5, cấm §6), `rules/05` (T-FLOW → UiEffect), `rules/03 §5` (hands-free), `rules/10`, `rules/00` |
| Tool | `tools/read_sdd_tseq.py` (digest T-SEQ), `tools/check_compose_screen.py`, `tools/screen_spec.py` |
| Input | Screen Spec (`docs/SWE.3/ui/…`), SDD `docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md`, source `src/ui/…/<feature>/` |
| Output phụ | `output/<ScreenID>_logic_digest.md`, `output/<ScreenID>_logic_decisions.md` (vùng đệm) |

## Input (`$ARGUMENTS`)
```
<ScreenID> "<sdd_md_path>" [src=../../src/ui] [viewmodel=<TênViewModel>]
```
- Thiếu SDD → **DỪNG** và báo "SDD-GAP: chưa có SWE.3 SDD (T-SEQ) cho màn này" — không suy diễn hành vi. (Có thể chỉ sinh khung `Route` + ViewModel rỗng có `TODO(SDD-GAP)` nếu chủ dự án yêu cầu rõ.)

## ⚡ EXECUTION DISCIPLINE
1. Đọc rule 1 lần. Đọc **digest** do tool sinh, không đọc SDD thô trừ khi digest thiếu (khi đó Grep đúng đoạn).
2. **Read-only cho tới khi chủ dự án duyệt STOP-1 và STOP-2.**
3. **Không suy diễn hành vi ngoài SDD** → `TODO(SDD-GAP)` + hỏi. Không thêm điều kiện nghiệp vụ vào ViewModel/Composable.
4. Không đổi tên class/UiEvent/UiEffect đã có trong spec; sai khác SDD ↔ spec → STOP-1 (sửa spec bằng `/design-screen-spec --revise` hoặc ghi SDD-GAP).

## BƯỚC 1 — Digest SDD
```
py -I tools/read_sdd_tseq.py "<sdd.md>" --screen <Composable> --viewmodel <ViewModel> --out output/<ScreenID>_logic_digest.md
```
Đọc digest: mỗi **op** (tên UiEvent) → UseCase call (`To.message : Args → Return`) → UiState/UiEffect phát ra, kèm fragment `alt/opt/loop`. Exit 2 / không có op → báo SDD-GAP và dừng. Ghi `WARN` của tool nguyên văn.

## BƯỚC 2 — Nạp source
Đọc `<Base>Screen.kt`, `<Base>UiState.kt`, (nếu có) `<Base>Route.kt`, `<Base>ViewModel.kt`, spec (bảng UiEvent/UiEffect/T-FLOW/UiState). Lập inventory nội bộ: UiEvent đã/chưa có handler; UiEffect đã/chưa phát; field UiState chưa có nơi ghi; điểm điều hướng.

## BƯỚC 3 — Mapping → **STOP-1**
Dựng bảng (nội bộ, in 1 lần):

| # | UiEvent / Observer | VM handler | UseCase.method (SDD) | Dispatcher/thread | Kết quả → UiState / UiEffect | Nhánh lỗi | Ghi chú SDD |
|---|---|---|---|---|---|---|---|

Quy tắc điền:
- UseCase **main-safe** (suspend; tự `withContext` bằng dispatcher inject) ⇒ VM gọi trong `viewModelScope.launch`; **khác** (UseCase blocking, cần `Dispatchers.Default/IO` ở VM, hoặc gọi từ callback) → đánh dấu `⚠ DISPATCHER` + đề xuất, chủ dự án quyết ở STOP-1. Mặc định không tự chọn dispatcher ngoài quy tắc này.
- Flow nguồn → `stateIn(WhileSubscribed(5_000))`; tần suất cao (partial ASR, vị trí cuộn) → `StateFlow` riêng (`rules/06 §2`, `rules/10 §2`; hành vi theo mẫu P1–P8 `rules/06 §5`).
- Điều hướng: mỗi `UiEffect.Navigate*` ↔ 1 dòng T-FLOW của spec; điều hướng thiếu T-FLOW → mâu thuẫn, nêu ra.
- Rung/âm: `UiEffect.Vibrate/PlayCue` → Route/service thực hiện.
- Live: không phụ thuộc mạng (`sync`/`billing`) trong VM màn Live (`rules/03 L8`).
- Kết quả về sau khi rời màn (coroutine bị hủy theo `viewModelScope`): nêu rủi ro mất event; mặc định để hủy theo vòng đời, chỉ giữ nếu SDD yêu cầu.
- Op SDD không khớp UiEvent nào / UiEvent không có op → liệt kê cho chủ dự án.

➡ **STOP-1** — chờ chủ dự án duyệt/chỉnh. Ghi quyết định vào `output/<ScreenID>_logic_decisions.md` và, nếu là quyết định thiết kế, vào QA Log (`ASSUMPTION A-<ScreenID>-nn`).

## BƯỚC 4 — Dựng contract từng ViewModel (nội bộ)
Theo `rules/06 §4–5` (khung ViewModel + mẫu P1–P8): constructor (UseCase do Hilt inject), `uiState`, `effects` (`Channel(BUFFERED).receiveAsFlow()`), `onEvent` `when` đầy đủ, reducer `update { it.copy(...) }`. Không `Context`, `NavController`, `GlobalScope`, `runBlocking`, `LiveData`.
`<Base>Route.kt`: `hiltViewModel()` + `collectAsStateWithLifecycle()` + `LaunchedEffect` thu `effects` + lambda điều hướng + `BackHandler` (Live: → `EndRequested`) + `DisposableEffect` cho thứ gắn vòng đời Activity (brightness…).

## BƯỚC 5 — Diff → **STOP-2**
Bảng `# | file | [THÊM/SỬA/XÓA] | vị trí | rule/pattern | mô tả | đề xuất`; tổng số điểm; danh sách `TODO(SDD-GAP)`; bảng dispatcher đã duyệt (lời gọi chưa duyệt → "NOT CONFIRMED", sinh `TODO(dispatcher)` thay vì thân hàm). ➡ **STOP-2** — không sửa file cho tới khi được duyệt.

## BƯỚC 6 — Áp dụng (phần đã duyệt)
Thứ tự: `UiState`/`UiEvent`/`UiEffect` (nếu cần field mới — đồng bộ spec) → `ViewModel` → `Route` → (nếu cần) `Screen` chỉ để nhận đúng tham số. Edit nhỏ; Write lại `ViewModel` được khi phần lớn đổi. Giữ code hợp lệ. KDoc tiếng Việt/Anh ngắn cho class/hàm công khai.

## BƯỚC 7 — Verify + Report
1. `py -I tools/check_compose_screen.py <feature dir> --spec <spec.md> --strings <strings.xml>` → PASS (Route được phép `hiltViewModel`, `Vibrator`…; Screen thì không).
2. Đối chiếu digest: mỗi op có nhánh `when` trong ViewModel (Grep tên UiEvent); mỗi UseCase trong digest có lời gọi; mỗi `UiEffect` được phát ít nhất 1 chỗ; mỗi `UiEffect.Navigate*` được Route xử lý.
3. Report: file đổi; bảng op SDD → handler; bảng dispatcher đã duyệt; GAP còn lại (`SDD-GAP`, `dispatcher`); điểm chưa duyệt; đường dẫn digest/decisions.

## Quy tắc then chốt
1. SDD (T-SEQ) là chân lý cho hành vi ViewModel; spec UI là chân lý cho hiển thị.
2. Chỉ tầng trình bày: gọi UseCase theo chữ ký SDD; không sinh domain/data/DI module.
3. Review-first, confirm-then-edit (STOP-1, STOP-2).
4. Composable/Screen không đổi vì logic: nếu cần thêm field/event → sửa spec + sinh lại, rồi mới nối.

## `[DORMANT: DIAGRAM_MODE=puml]`
Nếu chủ dự án bật puml và SDD kèm sơ đồ sequence thay vì bảng T-SEQ: đọc sơ đồ làm nguồn, nhưng vẫn chuyển thành bảng digest như BƯỚC 1 (`rules/00 §9`). Mặc định bỏ qua.
