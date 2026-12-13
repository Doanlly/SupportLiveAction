# Baseline Alignment Rules — source có sẵn ↔ SDD (mode `baseline`)

> Mode `baseline` (PHASE_BASELINE_ALIGN) là **TUỲ CHỌN**: chỉ chạy khi `src/<module>/` đã có code Kotlin thuộc component
> (viết tay, hoặc Compose Screen do agent `SWE3_Screen_Generator` tạo, hoặc PHASE_D lượt trước). Baseline rỗng là trường hợp bình thường của LiveApp
> → orchestrator đặt `PHASE_BASELINE_ALIGN: SKIPPED` và đi thẳng PHASE_D. Mục tiêu khi chạy: **review source có sẵn, đưa về đúng SDD + rule Kotlin/AR,
> giữ lại (re-use) mọi phần dùng được**. Phần còn thiếu bàn giao cho PHASE_D sinh nốt.

## 1. Baseline Gate (không HITL)

Baseline nằm tại `src/<module>/src/main/kotlin/app/livedirector/<pkg>/` — sửa tại chỗ.

| Kết quả quét | Hành động |
|---|---|
| Không có file `.kt` nào của component | `SKIPPED` — báo orchestrator; PHASE_D sinh toàn bộ theo §6.1/§6.2 |
| Có file `.kt` | Chạy mode `baseline` (các bảng mục 3) |
| Chỉ có Compose Screen/UiState (từ `SWE3_Screen_Generator`) | Chạy mode, nhưng chỉ phần `ui/` + `presentation/`; UseCase/Repository đều `NEW` |

Không có yêu cầu layout/View XML bắt buộc (UI là Jetpack Compose). **UI là ground truth** chỉ khi file Screen tồn tại: tên Composable, tham số (`uiState`, `onEvent`/`onXxx`),
tên `UiState`/`UiEvent`/`UiEffect` do Screen đã dùng thì ViewModel/UseCase phải khớp theo (không ngược lại).

## 2. Mapping Screen ↔ SDD

- `<Feature>Screen.kt` ↔ Non-unit `Screen` §2.3 (Notes ghi mã S01–S14). Screen có trong source nhưng không có §2.3 → `EXTRA`; §2.3 có mà không có Screen → `NEW`.
- Tham số `onEvent`/`onXxx` của Screen ↔ hàm ViewModel trong §2.3/T-SEQ; tên `UiState` field ↔ message `ViewModel → Screen`.

## 3. Các bảng đối chiếu (đủ 100%, không sample)

1. **File mapping** — mỗi file `.kt` baseline ↔ §6.1: `KEEP` (khớp, không cần sửa), `ALIGN` (khớp file nhưng cần sửa), `EXTRA` (không có trong §6.1), `NEW` (§6.1 có, baseline chưa có).
2. **Method mapping** — mỗi Method ID §6.2 ↔ hàm baseline: `MATCH`, `MISSING`, `SIGNATURE-DIFF`; mỗi hàm baseline không thuộc §6.2 và không thuộc whitelist non-unit → `EXTRA-METHOD` (kể cả private helper).
3. **Logic trace** — theo `code-trace-rules.md` (MATCH/EXCESS/MISSING/DEVIATION), cho các hàm đã có.
4. **UI trigger mapping** — mục 4.
5. **Rule gap** — so với `kotlin-coding-rules.md` + `android-architecture-rules.md` (mục 6).

## 4. UI trigger mapping

Chuỗi cần truy vết mỗi tương tác:

```text
Composable item (testTag/tên) -> onEvent(UiEvent)/onXxx (Screen) -> ViewModel.onEvent/onXxx -> UseCase (§2.3/§3/T-SEQ)
chiều ra: UseCase/Repository Flow/Result -> UiState/UiEffect (ViewModel) -> collect (Screen) -> Composable item
```

Đối chiếu với T-SEQ §4 + §2.3:
- Trigger có trong T-SEQ/§2.3 mà Screen thiếu (thiếu tham số/handler/collect) → `TRIGGER-MISSING`.
- Control trong Screen mà SDD không mô tả → `TRIGGER-EXTRA` (UI-only thuần → ghi nhận; kích hoạt nghiệp vụ → finding).
- Gọi sai UseCase / đổi luồng giữa layer (Screen gọi thẳng UseCase, ViewModel gọi Repository) → `TRIGGER-DEVIATION`.
- Tên tham số/UiState field lệch T-SEQ → `ID-MISMATCH`.
- `validate_phase_b.py` nhóm WARN `code mapping (missing)` liệt kê tên trong T-SEQ chưa có trong source tại thời điểm align.
- Flow request–confirm (`item_interaction`): ViewModel khác lựa chọn (item `CONFIRMED` mà cập nhật UiState trước khi UseCase trả về; `OPTIMISTIC` mà thiếu rollback; lock/timeout/revert tự chế) →
  `TRIGGER-DEVIATION`, align theo T-SEQ (xem `code-construct/SKILL.md` khung ViewModel).

Bảng UI trigger là dữ liệu cho HITL, không phải gate máy; evidence bắt buộc là `file:line`.

## 5. Phân loại finding & ai quyết định

Mọi lệch giữa baseline và SDD đều **hỏi user từng trường hợp** (không mặc định tự sửa). Mỗi finding trình ≥2 phương án, mỗi phương án kèm đánh giá đúng/sai:

| Hướng | Nghĩa |
|---|---|
| `FIX-CODE` | Sửa baseline theo SDD |
| `FIX-SDD` | Sửa SDD (§3, §4, §5, §6.2) đồng bộ theo baseline — user approve, ghi vào danh sách SDD-change (staleness `dd_reviewed_hash`) |
| `ACCEPT` | Giữ nguyên lệch, kèm lý do user đưa (severity không đổi) |

Quy tắc riêng:
- **Helper/hàm thừa (`EXTRA-METHOD`)**: user tự quyết, trình đủ 3 lựa chọn: (a) inline vào hàm thuộc §6.2, (b) bổ sung helper vào SDD §3 + §6.2 (Method ID mới), (c) giữ + ACCEPT. KHÔNG đề xuất mặc định.
- **Screen có sẵn lệch chuẩn dự án** (Screen giữ state nghiệp vụ, gọi UseCase, truyền ViewModel xuống composable con — KT-27..KT-29): skill **đề xuất** phương án (mức tác động: số file, rủi ro hồi quy UI) và **chờ user chọn**. Mặc định không đụng Screen nếu user chưa duyệt;
  Screen do `SWE3_Screen_Generator` tạo thì ưu tiên chỉnh SDD/ViewModel cho khớp Screen.
- **Lệch logic UseCase/Repository** giữa baseline và SDD: hỏi `FIX-CODE` hay `FIX-SDD`, không tự suy "SDD luôn đúng".

## 6. Retrofit rule lên code có sẵn

Nguồn rule (single source of truth): `kotlin-coding-rules.md`, `android-architecture-rules.md`, `logging-rules.md`, `id-rules.md`, `source-structure-rules.md` (ở `code-construct/references/`;
bản sao KT/AR có ở `design-code-review/references/`). Đọc đủ trước khi lập Rule gap table.

| Loại | Ví dụ | Xử lý |
|---|---|---|
| **RETROFIT-SAFE** (không đổi hành vi) | KDoc, tag `Unit ID`/`Method ID`, đổi `Log.d`/`println` → `AppLogger`, import không wildcard, `val` thay `var`, `private` hóa, thứ tự import, naming | Gộp theo nhóm, user duyệt theo nhóm; sửa tại chỗ |
| **RETROFIT-BEHAVIOR** (có thể đổi hành vi) | thêm `awaitClose`/bọc `callbackFlow`, đổi dispatcher/scope, thêm catch/`CancellationException`, thêm range check, bỏ `!!`, tách/gộp helper, đổi `LiveData` → `StateFlow` | Hỏi từng trường hợp; chỉ làm khi SDD đã định nghĩa hành vi đó ("không bịa logic") — SDD chưa định nghĩa → under-specified, hỏi user |

Bất biến sau retrofit: **không đổi hành vi quan sát được** ngoài các thay đổi user đã duyệt. Mỗi file sửa: tự kiểm diff và ghi vào report.

## 7. Apply (chỉ sau approve)

1. Backup trước khi sửa: copy `src/<module>/` sang `docs/REVIEW/baseline_backup/<Component>_<yyyyMMdd-HHmmss>/` (ngoài cây source để validator không đếm).
2. Sửa **theo đơn vị file trọn vẹn** (đọc cả file, ghi lại cả file) — không vá lẻ; sau mỗi file rà hệ quả import/DI/mapping.
3. Đổi SDD (nếu có `FIX-SDD` đã duyệt): sửa ĐỒNG BỘ §3, §4, §5, §6.1, §6.2 trong cùng lượt; tính lại hash; ghi danh sách SDD-change vào report.
4. Chạy `py -3 .claude/skills/code-construct/scripts/validate_phase_d.py <Component> --baseline` (macOS/Linux: `python3`). Cờ `--baseline` đổi các mục "chưa có" (file §6.1/§6.2 thiếu, hàm chưa viết trong file có sẵn, unit chưa có file)
   từ FAIL sang `NEW`:
   - Dòng `NEW` = phạm vi PHASE_D — chép vào mục `NEW-for-PHASE_D` của report, không tự sinh file ở phase này.
   - Mọi `FAIL` còn lại là lỗi của code đã có (hàm có nhưng thiếu Method ID, package sai, wildcard import, `!!`, `Log.`, import sai layer...) → phải về 0 trước khi PASS.
   - `WARN` là dữ liệu cho Rule gap / UI trigger, xử lý theo mục 5.
   - Sau khi đã backup, thêm `--compare-backup docs/REVIEW/baseline_backup/<dir>` để liệt kê file baseline đã sửa/xoá và đối chiếu danh sách user duyệt.

## 8. Bàn giao cho PHASE_D (Handover list)

Report có mục **NEW-for-PHASE_D**: danh sách file/hàm §6.1/§6.2 còn thiếu, mỗi dòng kèm file baseline mà phần mới phải khớp (call-site, signature đã được ViewModel/Screen dùng).
PHASE_D chỉ sinh các mục này, không động vào file `KEEP`/đã align.

## 9. Verdict PASS

- Không finding Critical/Major OPEN (ACCEPTED giữ nguyên severity).
- Mọi `FIX-SDD` đã áp dụng đồng bộ và hash mới đã báo orchestrator.
- Handover list đầy đủ.
