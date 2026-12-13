# Code Mapping Rules — mỗi bước T-SEQ phải trỏ tới code (Kotlin)

Mục tiêu: T-SEQ là **thiết kế có thể hiện thực**, không phải minh hoạ. Mỗi message mang tên class/method/Flow thật (hoặc dự kiến, nếu chưa có code) để PHASE_D sinh code đúng 1-1 và
`design-code-review` truy vết hai chiều. Bảng code mapping **chỉ trình trong hội thoại** (HITL), không ghi vào SDD.

## 1. Khi nào có code để đối chiếu

- `src/<module>/` có code → **đọc file thật** trước khi viết khối Presentation/Data; trạng thái mỗi tên: `EXISTS` / `RENAMED` (§3.x ≠ source, ghi `[source name: …]`) / `NEW`.
- `src/<module>/` rỗng hoặc chưa có (trường hợp thường gặp của LiveApp) → **mọi tên của non-unit đều `NEW`**: agent tự đặt tên theo `unit-naming-rules.md`, `source-structure-rules.md` và AR-xx,
  ghi ASSUMPTION cho các tên/giao diện tự thiết kế (UI-event interface của Screen↔ViewModel, Flow của DataSource…). Không dừng.
- Compose UI có thể do agent `SWE3_Screen_Generator` tạo: có file Screen → coi như `EXISTS` cho tên Composable + tham số `onEvent`/`onXxx` + tên UiState/UiEvent/UiEffect; không có → `NEW`.

## 2. Chuỗi tra code theo chiều đi và chiều về

Chiều đi (request): `Screen` Composable (`onClick`/`onValueChange` lambda) → `ViewModel.onXxx()` → `UseCase.method()` (3.x.6) → `I<Feature>Repository.method()` (3.x.8) →
`RepositoryImpl` → `DataSource`/`Dao`/Edge Function client/API Android.
Chiều về (kết quả): API/callback Android → `callbackFlow` ở DataSource → `Flow` ở Repository → `Flow`/`Result` ở UseCase → `StateFlow<UiState>`/`Flow<UiEffect>` ở ViewModel → `collectAsStateWithLifecycle` ở Screen → Composable render.

Khối **unit** lấy tên method từ 3.x.6 (không tự đặt). Khối **non-unit** lấy tên từ source thật hoặc bảng NEW đã được user duyệt.

## 3. Nhánh (branch) — chỉ vẽ phần thuộc scenario

- `when (result)` / `if`: chỉ vẽ nhánh mà scenario này đi qua + nhánh `else` còn lại gom một dòng (Note nêu "no state change" hoặc hành vi mặc định). Không vẽ nhánh thuộc scenario khác.
- `alt [cond]` dùng tên sealed/enum thật (`[DetectionResult.Hit]`, `[Failure(INDEX_NOT_READY)]`); `else` có đủ nhánh `if` hai chiều.
- `return` chỉ ghi **kiểu** ở cột Args → Return; giá trị cụ thể của scenario đi vào điều kiện `alt`.

## 4. Khối Presentation — dịch từng dòng code UI

1. `User → <X>Screen`: `tap "<nhãn SRS>"` (Note: mã màn hình S01–S14, mã FR).
2. `<X>Screen → <X>ViewModel`: `onXxx(args)` (đúng tên lambda Screen truyền xuống).
3. `<X>ViewModel → UseCase`: method 3.x.6 (suspend → Kind `sync`, chạy trong `viewModelScope.launch`, Note `thread=Main → dispatcher của UseCase`).
4. `<X>ViewModel → <X>ViewModel` (self): `reduce(result) → <X>UiState.copy(...)` (một self-message; Note nêu field UiState đổi, Signal ID §5 nếu có).
5. `<X>ViewModel → <X>Screen`: `uiState: <X>UiState` (StateFlow) hoặc `send(UiEffect.…)`.
6. `<X>Screen → <X>Screen` (self): render theo UiState (Note nêu Composable/phần hiển thị chính + giá trị miền, vd border `#DC2626` 3 s) — mỗi hành vi hiển thị là SRS Then nên có dòng riêng; không liệt kê từng `Modifier`.
- Không vẽ constructor / `init` / DI của ViewModel; không vẽ `collectAsStateWithLifecycle` như message riêng (nằm trong dòng 5).
- Thời gian hiển thị (banner 5 s, viền 3 s) = side-effect của ViewModel (`delay` + reset UiState) hoặc `LaunchedEffect`: vẽ dưới dạng một dòng `self` Note `after 3000 ms`.

## 5. Bảng code mapping (trình HITL)

`| Step (# T-SEQ) | Message | File : method (đường dẫn tương đối package root) | Trạng thái EXISTS/NEW/RENAMED | Ghi chú |`
- `File` theo `source-structure-rules.md` (vd `presentation/live/LiveViewModel.kt : onStartClicked`).
- Mọi dòng `NEW` gom vào danh sách đầu vào cho PHASE_BASELINE_ALIGN (nếu chạy) / PHASE_D (tạo mới).
- Method của unit phải khớp §6.2 nếu §6 đã có (PHASE_C trước đó) — nếu §6 chưa có, PHASE_C sẽ sinh từ 3.x.6.

## 6. RENAMED và mismatch

- Tên unit method ở §3 ≠ source (`RENAMED`) → xử lý theo "Xử lý mismatch" của SKILL (user quyết đổi §3 hay đổi source). Không âm thầm dùng tên khác.
- Thiếu method/Flow ở §3 mà scenario cần → design defect (SKILL), không bịa trong T-SEQ.

## 7. Tên thật trong mọi message

Mọi message gọi/notify và mọi Note xử lý có đánh số phải chứa **tên code** (method/Flow/UiState/UiEffect). Chỉ hành động người dùng, `return`, `ref` và Note giải thích miền được là văn xuôi.
Mỗi `UiState`/`UiEffect` tới Screen phải có **phản ứng hiển thị** ngay sau (dòng self của Screen) hoặc dòng gọi kế tiếp — không để UiState "treo".
