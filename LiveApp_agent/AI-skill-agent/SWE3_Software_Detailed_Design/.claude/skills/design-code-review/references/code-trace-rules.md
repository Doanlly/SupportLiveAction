# Code Trace Rules — Source ↔ SDD (mode `code`, và phần logic của mode `baseline`)

> Quy tắc semantic trace: xác định "thừa"/"thiếu" ở mức logic, bổ sung cho tầng deterministic
> (`validate_phase_d.py` chỉ check mapping ID 2 chiều, package, rule dạng pattern — không đọc nghĩa của body).

## 1. Đơn vị review

Duyệt 100% — không sample:
- Mỗi **hàm có Method ID** (kể cả private — strict mapping).
- Mỗi **file non-unit** (Screen/ViewModel/UiState/Mapper/Module/Model/DataSource... theo §6.1).

## 2. Nguồn chân lý cho từng hàm (thứ tự ưu tiên)

1. §6.2 — signature nguyên văn (validator đã check; semantic: kiểu trả về/param dùng đúng nghĩa).
2. §3.x.5 Algorithm Design — các bước xử lý.
3. §4 T-SEQ — thứ tự gọi, participant, message.
4. §3.x.7 T-STM — transition, guard.
5. §5 Data Dictionary — range/enum/validation.
6. SAD §2.4 / SRS (cho API external, giá trị miền).

## 3. Định nghĩa THỪA (`Trace-Excess`)

Statement/branch/lời gọi không suy được từ nguồn mục 2 **và** không thuộc whitelist:

**Whitelist (không tính thừa — do KT/AR yêu cầu, KHÔNG báo finding):**
- KDoc, comment, `@Inject constructor`, boilerplate Hilt đúng file §6.1.
- Log qua `AppLogger` theo `logging-rules.md` (nhánh lỗi/hiếm, tần suất hợp lý, không log transcript — KT-38/39).
- Null-guard/`requireNotNull` có thông điệp tại biên external (KT-09), catch exception cụ thể quanh lời gọi external (KT-16) + rethrow `CancellationException` (KT-17).
- `withContext(dispatcher)` để main-safe (KT-21); `awaitClose { unregister }` (KT-25); `buffer(..., DROP_OLDEST)` do KT-26/AR-10 yêu cầu.
- Getter/property thuần của model, hàm `onEvent`/`onXxx` chuyển tiếp của ViewModel, mapper thuần `toXxx()`.

Ngoài whitelist → finding:
- Branch/feature không có trong DD → Critical (code làm việc DD không định nghĩa).
- Lời gọi external API/Flow không có trong T-SEQ/§3.x.6 → Critical.
- Xử lý phụ tự thêm (transform, cache, retry, timeout...) → Major.
- Dead code / branch không bao giờ chạy → Major.
- Gọi AI/mạng từ client ngoài Edge Function đã khai (C-1), hoặc ghi âm thanh ra đĩa (BR-004) → Critical.

## 4. Định nghĩa THIẾU (`Trace-Missing`)

- Bước §3.x.5 không có trong body → Critical.
- Message/lời gọi trong T-SEQ không được thực hiện, hoặc sai thứ tự làm đổi hành vi → Critical.
- Transition/guard T-STM không xử lý → Critical.
- Validation range/enum §5 mà §3 yêu cầu nhưng code không làm → Major.
- Alternative/error flow trong §4 (ALTERNATE/EDGE/EXCEPTION) không xử lý → Major.
- Body rỗng / `TODO()` / `throw NotImplementedError` cho hàm có Method ID → Critical.

## 5. DEVIATION (đúng chức năng, sai cách)

- Đổi luồng gọi giữa layer/participant (vd DD qua UseCase, code gọi thẳng Repository; ViewModel gọi DataSource) → Critical (phá AR-01 + T-SEQ).
- Đổi threading/dispatcher: đối chiếu từng call site với Pre-conditions §3.x.6 và T-SEQ. Method ghi "Dispatcher: Default/IO/Matcher" mà code chạy trên Main, hoặc `GlobalScope`/dispatcher hard-code (KT-19/20)
  → Critical; field chia sẻ giữa coroutine ghi ở §3.x.4 mà code không có cơ chế (Mutex/atomic/StateFlow) → Major.
- Flow request–confirm (`item_interaction`): item `CONFIRMED` mà ViewModel đổi UiState miền trước khi UseCase trả về; item `OPTIMISTIC` mà thiếu rollback; code có lock/timeout/revert tự chế
  ngoài DD → DEVIATION Major.
- Callback Android: DD ghi `Flow` mà code dùng listener thô không bọc `callbackFlow`/`awaitClose` (KT-25) → Major.
- Khác biệt thuần nội bộ không quan sát được từ ngoài unit → ghi `MATCH` kèm note (không finding).
Deviation là cải tiến hợp lý → vẫn finding: đề xuất là **cập nhật DD có kiểm soát** (Record of Change §1), không giữ nguyên lệch (checklist 2.2).

## 6. Non-unit files

Hàm không cần Method ID: `override`, hàm `@Composable`/`@Preview` cấp màn hình, hàm `@Provides/@Binds`, hàm Dao (`@Query/@Insert/...`), mapper thuần `toXxx()`, hàm `onXxx` của ViewModel/Screen
(chi tiết `kotlin-coding-rules.md` §I/KT-45). Ngoài diện đó mà có logic nghiệp vụ → finding Major (đáng lẽ phải là SDD defect raise từ trước).
ViewModel/Screen: luồng `UiState`/`UiEffect` + điều hướng phải khớp §2.3 + §4.

## 7. Convention spot-check (dùng bảng Rule coverage KT/AR của PHASE_D làm input)

- Với mỗi **nhóm rule đánh Applied** (A..I của KT, 1..6 của AR): chọn ≥2 rule, kiểm trực tiếp trên code (đọc rule tương ứng ở `kotlin-coding-rules.md`/`android-architecture-rules.md`).
- Với mỗi rule **N/A**: xác nhận lý do đúng sự thật (grep source: "không có Service" → không có `Service`).
- Sai lệch ở rule nào → mở rộng kiểm TOÀN BỘ nhóm + finding `Convention-<KT/AR-xx>`. Severity theo cột Sev của rule: `M` (Mandatory) → Major, `W` (Warning) → Minor, `C` (Critical) → Critical;
  an ninh/riêng tư/ràng buộc SRS (KT-39/40/41/42, AR-09, AR-14) → Critical dù cột Sev ghi gì.
- Bảng coverage PHASE_D thiếu/không có → finding Major + tự lập bảng KT-01..45 + AR-01..15 (60 dòng) trong report.
- Công cụ tĩnh (detekt/ktlint/Android Lint) nếu chạy được → đính kèm kết quả; không chạy được → mục MANUAL handover.

## 8. Format Trace Matrix trong report

```markdown
| Method ID | File:line | Kết quả | Evidence / Note |
```
Kết quả: `MATCH` / `EXCESS` / `MISSING` / `DEVIATION` (một hàm có thể vừa EXCESS vừa MISSING — ghi cả hai, mỗi cái một finding).
Sau bảng method: bảng file non-unit với kết quả tương tự.
