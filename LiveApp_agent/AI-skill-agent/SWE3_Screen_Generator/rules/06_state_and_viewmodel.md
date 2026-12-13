# 06 — State hoisting, UiState/UiEvent/UiEffect, ViewModel binding

Kiến trúc: MVVM + Clean (`ui → presentation(ViewModel) → domain(UseCase) ← data`), Coroutines + Flow, Hilt. `domain` không phụ thuộc Android. Composable **không** có nghiệp vụ.

## 1. Ba lớp của một màn

| Lớp | File | Có state/VM? | Trách nhiệm |
|---|---|---|---|
| `<Name>Screen` | `<Name>Screen.kt` | **Không** (stateless) | `(uiState, onEvent, modifier)` → vẽ UI. Không `hiltViewModel()`, không `NavController`, không tham số kiểu `ViewModel` (C07) |
| `<Name>Route` | `<Name>Route.kt` | Có | `hiltViewModel()` + `collectAsStateWithLifecycle()` + thu `effects` (navigation, haptic, snackbar) + gọi `Screen` |
| `<Name>ViewModel` | `<Name>ViewModel.kt` | — | giữ `StateFlow<UiState>`, nhận `onEvent`, gọi UseCase, phát `UiEffect` |

```kotlin
@Composable
fun LiveRoute(onSessionEnded: (String) -> Unit, viewModel: LiveViewModel = hiltViewModel()) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    LaunchedEffect(viewModel) {
        viewModel.effects.collect { effect ->
            when (effect) {
                is LiveUiEffect.NavigateToReport -> onSessionEnded(effect.sessionId)
                is LiveUiEffect.Vibrate -> /* Route/Activity thực hiện haptic */ Unit
            }
        }
    }
    LiveScreen(uiState = uiState, onEvent = viewModel::onEvent)
}
```

## 2. UiState
- `data class <Name>UiState(...)` **bất biến**, mọi field có giá trị mặc định (UI dựng được `<Name>UiState()` cho Preview), gắn `@Immutable` (hoặc `@Stable` nếu có kiểu không ổn định); danh sách dùng `ImmutableList`/`@Immutable` wrapper (rules/10).
- Chỉ chứa dữ liệu **đã sẵn sàng để vẽ**: chuỗi đã định dạng hoặc `UiText`, enum hiển thị, boolean cờ hiển thị. Không `Context`, không `@StringRes Int` rải rác, không entity Room/DTO.
- Biến thể màn = sealed hoặc cờ rõ ràng; mỗi variant của spec (`UI variants`) suy ra được từ UiState (`Condition` cột).
- Tần suất cao (partial ASR, vị trí cuộn) → **không** gộp vào UiState lớn; tách `StateFlow` riêng hoặc `State<Int>` đọc trì hoãn (rules/10).

## 3. UiEvent (UI → VM) & UiEffect (VM → UI)
- `sealed interface <Name>UiEvent`: mỗi hành động người dùng = 1 case, payload tối thiểu (id/vị trí). `Screen` chỉ gọi `onEvent(<Name>UiEvent.X)`. Tên đúng bảng `UiEvent` của spec.
- `sealed interface <Name>UiEffect`: sự kiện **một lần** (điều hướng, rung, snackbar, mở cài đặt). Phát bằng `Channel<UiEffect>(Channel.BUFFERED)` + `receiveAsFlow()` (không replay khi xoay màn). Không dùng `SharedFlow(replay>0)` hay cờ `consumed` trong UiState.
- Haptic/âm báo/`Vibrator`/`AudioManager` thực hiện ở `Route`/service qua `UiEffect`, không trong Screen.

## 4. ViewModel (khung — `/generate-screen-logic`)
```kotlin
@HiltViewModel
class LiveViewModel @Inject constructor(
    private val observeLiveSession: ObserveLiveSessionUseCase,   // tên UseCase lấy từ SDD
    savedStateHandle: SavedStateHandle,
) : ViewModel() {
    val uiState: StateFlow<LiveUiState> = observeLiveSession(sessionId)
        .map(::toUiState)
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), LiveUiState())
    private val _effects = Channel<LiveUiEffect>(Channel.BUFFERED)
    val effects = _effects.receiveAsFlow()
    fun onEvent(event: LiveUiEvent) { /* when (event) → UseCase */ }
}
```
Quy tắc: không giữ `Context`/`View`/`NavController`; mọi hàm suspend của UseCase **main-safe** (UseCase tự `withContext(dispatcher)`; dispatcher inject, không hard-code `Dispatchers.IO` trong VM); `viewModelScope.launch` cho lệnh; kết quả → `copy` UiState bằng reducer thuần (`update { it.copy(...) }`); không `GlobalScope`; không `runBlocking`.

## 5. Mẫu logic P1–P8 — dùng ở `/generate-screen-logic`

| # | Mẫu | Quy tắc |
|---|---|---|
| P1 | Màn bắt đầu | Quan sát Flow nguồn bằng `stateIn(WhileSubscribed)`; lệnh khởi động một lần ở `init {}` hoặc `UiEvent.ScreenStarted` (idempotent) |
| P2 | Quan sát dữ liệu | UseCase trả `Flow<Domain>`; VM `map` → UiState; không `collect` tay rồi gán `MutableStateFlow` nếu `stateIn` đủ |
| P3 | Event → UseCase | `onEvent` dispatch `when`; mỗi nhánh gọi đúng 1 UseCase theo SDD; không thêm điều kiện nghiệp vụ ngoài SDD → `TODO(SDD-GAP)` + hỏi |
| P4 | Kết quả có thể lỗi | UseCase trả `Result`/sealed; VM ánh xạ → UiState (`error: UiText?`) hoặc `UiEffect.ShowMessage` |
| P5 | Hiệu ứng một lần | `_effects.trySend(...)`; điều hướng chỉ theo T-FLOW |
| P6 | Bộ đếm/timer | Do engine/UseCase (Live engine) sở hữu; VM chỉ phản ánh `Flow` (không `delay` vòng lặp nghiệp vụ trong VM) |
| P7 | Gián đoạn/khôi phục | Trạng thái `PAUSED_INTERRUPTED`/`RECOVERABLE` đến từ domain; VM chỉ ánh xạ UiState |
| P8 | Dọn dẹp | Không callback Android trong VM; nếu bắt buộc → đăng ký/hủy trong `Route` bằng `DisposableEffect` |

## 6. Cấm (checker + review R16/R17)
Composable chứa: truy cập Room/Retrofit/Supabase/AudioRecord/Billing; `viewModelScope`; `delay`-loop nghiệp vụ; `remember { mutableStateOf }` giữ dữ liệu nghiệp vụ; `!!`; `android:configChanges` để né recreate; `LiveData`/`navigationEvent` kiểu cũ.
UI-local state hợp lệ: scroll, focus, trạng thái mở/đóng popover thuần hiển thị (`rememberSaveable`), `TextFieldValue` đang gõ (đồng bộ lên VM bằng `onEvent`).
