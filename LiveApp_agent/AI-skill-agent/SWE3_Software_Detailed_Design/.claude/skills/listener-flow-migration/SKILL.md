---
name: listener-flow-migration
description: >
  Hướng dẫn + quy trình chuyển code/SDD của một component LiveApp từ kiểu callback/listener/LiveData sang Kotlin Flow:
  (1) callback Android (AudioRecord, SpeechRecognizer RecognitionListener, BillingClient PurchasesUpdatedListener,
  AudioManager.OnAudioFocusChangeListener, TelephonyCallback) và LiveData/postValue ở tầng data/domain -> callbackFlow (DataSource)
  -> Flow (Repository/UseCase) -> StateFlow (ViewModel); (2) flow request->update UI theo item: CONFIRMED / OPTIMISTIC, bỏ
  lock/timeout/revert tự chế. Dùng khi user muốn migrate/refactor component sang Flow, hỏi cách bọc callback Android, sửa flow
  request-confirm, hoặc khi SDD/source còn `LiveData`, `postValue`, `Handler.postDelayed`, listener thô không có awaitClose,
  `GlobalScope` — kể cả khi user không nói chữ "migration".
---

# Callback / Listener / LiveData -> Flow Migration (LiveApp, Kotlin)

Dùng skill này để **chuyển component đã làm theo kiểu cũ** (baseline viết tay, code import từ dự án khác, hoặc SDD cũ) sang rule hiện hành.
Component mới do pipeline sinh đã theo rule này sẵn. Không có tài liệu spec ngoài: mọi quyết định thiết kế thêm ghi `A-nnn`/`ASSUMPTION` vào QA Log
(`docs/SWE.3/<Component>/QA/LD_SWE3_<Component>_QA_Log.md`). Kiểu sơ đồ: T-SEQ/T-CLS/T-STM text (DIAGRAM_MODE=text) — sửa bảng trong SDD, không vẽ hình.

| # | Cũ | Mới |
|---|---|---|
| 1 | Repository/UseCase phơi `LiveData<T>` hoặc listener interface; callback Android gắn thẳng vào ViewModel/Repository; `postValue` ở data/domain | DataSource bọc callback bằng `callbackFlow { ... awaitClose { unregister } }` -> Repository `Flow<DomainModel>` -> UseCase `Flow`/`Result` -> ViewModel `StateFlow<UiState>` (`stateIn`) + `UiEffect` (Channel); UI `collectAsStateWithLifecycle()` |
| 2 | Bấm item -> khoá item -> request -> timeout/`postDelayed` revert | Request -> UseCase `suspend` trả `sealed` kết quả -> (OPTIMISTIC: cập nhật UiState tức thì + rollback khi Failure) / (CONFIRMED: UiState chỉ đổi sau kết quả) -> luồng `Flow` từ nguồn thật cập nhật UiState. Không lock/timeout/revert |

**Vì sao:** `LiveData` ở tầng data/domain không có lifecycle owner, `postValue` gộp giá trị chưa kịp giao (mất partial ASR), thứ tự `set/postValue` đảo, giá trị sticky phát lại event cũ.
Listener thô dễ rò rỉ khi không unregister. `Flow` có huỷ theo scope (structured concurrency), backpressure rõ ràng, và test được bằng JUnit5 + Turbine không cần Robolectric.

---

## 1. Migration 1 — callback/LiveData -> Flow

### 1.1 Quy tắc

- **Tầng**: chỉ `data/` chạm API callback Android (AR-03). `callbackFlow` nằm ở DataSource; Repository `map` sang domain model (KT-13/14); UseCase `combine/map/filter` nghiệp vụ; ViewModel `stateIn(viewModelScope, WhileSubscribed(5_000), initial)` (KT-23).
- **callbackFlow**: luôn có `awaitClose { unregister/release }` (KT-25); trong callback dùng `trySend` (không `send`); lỗi callback -> `close(cause)` hoặc phần tử `Result.Failure` theo §3.x.6 (KT-15).
- **Backpressure** cho luồng thời gian thực (partial ASR -> Matcher): `buffer(capacity, onBufferOverflow = DROP_OLDEST)` hoặc `conflate()` theo SDD (KT-26, AR-10) — KHÔNG để callback Binder/audio thread bị chặn.
- **Replay**: Observe (trạng thái mới nhất) = `StateFlow` / `shareIn(replay = 1)`; Event (xảy ra một lần: kết quả mua, phát hiện cụm từ) = không replay. Không `null` làm phần tử.
- **Dispatcher**: inject (KT-20); `flowOn(ioDispatcher)` ở nguồn I/O; không `Thread`/`Handler.post` thủ công, không `GlobalScope` (KT-19), không `runBlocking` (KT-22).
- **One-shot callback** (kết nối `BillingClient`, truy vấn sản phẩm): `suspendCancellableCoroutine` + `invokeOnCancellation`; luôn resume đúng một lần.
- **Huỷ**: bắt `Exception` trong coroutine phải rethrow `CancellationException` (KT-17).
- **Đăng ký/huỷ đăng ký (FGS micro)**: start/stop ghi âm do scope gắn FGS sở hữu (AR-09..AR-12); `awaitClose` phải release `AudioRecord`/unregister callback, KHÔNG lưu âm thanh (KT-41, BR-004).
- **Log**: qua `AppLogger`, không log nội dung transcript (KT-38/39).

### 1.2 Code mẫu (minh hoạ ngắn — không phải sản phẩm)

```kotlin
// data/source/AudioFocusDataSource.kt — Non-Unit DataSource
fun focusChanges(): Flow<AudioFocusChange> = callbackFlow {
    val listener = AudioManager.OnAudioFocusChangeListener { code ->
        trySend(code.toAudioFocusChange())          // mapper thuần
    }
    audioManager.requestAudioFocus(listener, STREAM, GAIN)
    awaitClose { audioManager.abandonAudioFocus(listener) }   // KT-25, AR-12
}

// presentation/LiveViewModel.kt
val uiState: StateFlow<LiveUiState> = observeSessionUseCase()
    .map { it.toUiState() }
    .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), LiveUiState.Initial)
```

### 1.3 Quy trình (HITL)

1. **Inventory**: grep nguồn `LiveData|MutableLiveData|postValue|observeForever|Handler|postDelayed|GlobalScope|Listener|Callback` (chỉ trong phạm vi component; kể cả SDD §3.x.6 còn kiểu trả `LiveData`/listener). Lập bảng `| Vị trí | Kiểu cũ | Loại Flow mới (Observe/Event/Action) | Rủi ro |`. Trình user duyệt trước khi sửa. ⏸
2. **Sửa SDD trước** (nguồn gốc): §3.x.6 đổi Return Type theo Return Type Rule (Observe -> `Flow` có replay; Event -> `Flow` không replay; Action -> `suspend` + sealed result); §3.x.4 ghi dispatcher/scope/replay; §2.3 thêm DataSource (non-unit);
   T-SEQ §4 đổi dòng `register/subscribe` thành `observeXxx()`/`xxxEvents()` + dòng emit async `ds -> repo -> usecase -> vm -> ui` theo policy (interaction-policy §1, §7); §6.1/§6.2 cập nhật (Method ID giữ nguyên nếu hàm giữ vai trò). Ghi `A-nnn` cho mọi quyết định tự đặt.
3. **Validate SDD**: `py -3 .claude/skills/dynamic-design/scripts/validate_phase_b.py <Component>` và `py -3 .claude/skills/finalize-design/scripts/validate_phase_c.py <Component>` -> 0 FAIL.
4. **Sửa code** theo đơn vị file trọn vẹn (backup trước vào `docs/REVIEW/baseline_backup/`): DataSource (`callbackFlow`) -> Repository -> UseCase -> ViewModel -> Screen. Giữ nguyên Unit ID/Method ID tag.
5. **Validate code**: `py -3 .claude/skills/code-construct/scripts/validate_phase_d.py <Component> --compare-backup <backup_dir>` -> 0 FAIL; grep xác nhận không còn `LiveData|postValue|Handler|GlobalScope`; WARN `callbackFlow`/log trong loop đã giải trình.
6. **Review**: chạy `design-code-review` mode=code cho phần đã đổi (checklist 3.9, 3.13, 3.18).
7. Nếu có bước build tuỳ chọn: `./gradlew :<module>:compileDebugKotlin`; không có -> ghi MANUAL handover.

## 2. Migration 2 — flow request -> update UI

```text
user thao tác -> ViewModel.onEvent/onXxx -> UseCase (suspend, sealed result)
   CONFIRMED  (mặc định): UiState chỉ đổi khi UseCase trả Success / khi Flow nguồn báo giá trị mới
   OPTIMISTIC (user chọn)  : UiState đổi tức thì theo giá trị yêu cầu; Failure -> rollback UiState + UiEffect.ShowError
```

Lựa chọn lưu ở front-matter SDD `item_interaction: {"<Screen> <Item>": OPTIMISTIC}`; không có trong map = `CONFIRMED`. Giá trị cũ `LOCK`/`UPDATE_UI`/`UPDATE_UI_LOCK` (nếu gặp trong SDD đời cũ) -> chuyển sang `CONFIRMED`/`OPTIMISTIC` theo ý nghĩa
(khoá+timeout -> bỏ; "đổi hiển thị ngay khi bấm" -> `OPTIMISTIC`), ghi `A-nnn`.

Bỏ hẳn: cờ `isLocked`, `postDelayed` timeout, biến `...BeforeRequest` để revert thủ công. Rollback của OPTIMISTIC là một nhánh T-SEQ (`alt [Failure]`) có Note, không phải cơ chế timeout.
Nhánh `Failure` ở CONFIRMED không đổi `UiState` miền, chỉ phát `UiEffect` báo lỗi (AR-07). Mọi T-SEQ có item gửi request phải khớp lựa chọn của item (finding Major nếu lệch).

Quy trình: như 1.3 nhưng bước 2 sửa các T-SEQ chứa item (đủ 4 loại scenario nếu bị ảnh hưởng) và `item_interaction`; bước 4 sửa ViewModel/UiState; bước 6 review DEVIATION theo `design-code-review/references/code-trace-rules.md` §5.

## 3. Báo cáo khi xong

Liệt kê: số vị trí đã chuyển (bảng inventory), SDD section đã đổi, danh sách `A-nnn` mới, kết quả validator B/C/D (lệnh + dòng tổng), item MANUAL (build/detekt/ktlint/Lint nếu không chạy được).
KHÔNG tự cập nhật `pipeline_status`/`dd_reviewed_hash`: đổi SDD -> tính lại `sdd_hash.py` và báo orchestrator.
