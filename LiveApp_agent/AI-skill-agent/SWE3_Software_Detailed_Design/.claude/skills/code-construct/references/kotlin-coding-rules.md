> **Tài liệu tự chứa** — bộ rule code Kotlin/Android của dự án LiveApp (`LD`), viết mới cho
> Kotlin/Android. Nguồn: Kotlin Coding Conventions (kotlinlang.org),
> Android Kotlin style guide, Android Architecture guide, Jetpack Compose API guidelines, Hilt/Room/
> Coroutines docs, và ràng buộc cứng của SRS (C-1..C-4, BR-004). Bản sao giống hệt nằm ở
> `code-construct/references/` và `design-code-review/references/` — sửa thì sửa cả hai.

# Kotlin coding rules (`KT-xx`)

Cột **Sev**: `M` = Mandatory (vi phạm = Major), `W` = Warning (Minor), `C` = Critical (an ninh/ràng buộc SRS).
Cột **Chk**: `V` = `validate_phase_d.py` kiểm tự động; `D` = detekt/ktlint/Android Lint bắt được (nếu chạy được);
`R` = review thủ công (`design-code-review`).
Review checklist (`design-code-review/references/review-checklist.md`) tham chiếu các ID này.

## A. Style, naming, cấu trúc file

| ID | Rule | Sev | Chk |
|---|---|---|---|
| KT-01 | Theo Kotlin official style: indent 4 space (KHÔNG tab), giới hạn 120 cột, 1 statement/dòng, trailing comma ở danh sách đa dòng. ktlint (`official` code style) là chuẩn format | M | V,D |
| KT-02 | KHÔNG wildcard import (`import x.*`); import sort ASCII, không import thừa | M | V,D |
| KT-03 | Package chữ thường, không underscore; gốc `app.livedirector.<module>.<layer>` (`<module>` = tên module bỏ `-`, vd `live-engine` → `liveengine`); path file khớp package; 1 class/interface/object chính mỗi file, tên file = tên type chính (`UpperCamelCase.kt`) | M | V |
| KT-04 | Naming: class/object `UpperCamelCase`; hàm/biến/tham số `lowerCamelCase`; hằng `const val`/top-level immutable `UPPER_SNAKE_CASE`; `@Composable` trả `Unit` đặt `UpperCamelCase` (danh từ); backing property `_state` + `val state` công khai; KHÔNG tiền tố `m`/`s` | M | D |
| KT-05 | Tên UseCase: `<Verb><Object>UseCase` (xem `unit-naming-rules.md`); Repository: `I<Feature>Repository` (interface, domain) + `<Feature>RepositoryImpl` (data); ViewModel `<Feature>ViewModel`; UiState `<Feature>UiState`; UiEvent (hành động người dùng) `<Feature>UiEvent`; UiEffect (một lần VM→UI) `<Feature>UiEffect`; Screen `<Feature>Screen`; DataSource `<Feature>LocalDataSource`/`RemoteDataSource` | M | R |
| KT-06 | Visibility tối thiểu: mặc định `private`/`internal`; chỉ `public` khi là API của layer; module API chỉ lộ interface + model, giữ `internal` cho Impl (explicit API mode cho module thư viện `matcher`, `asr`) | W | D,R |
| KT-07 | Không magic number/chuỗi nghiệp vụ trong code: giá trị miền (ngưỡng, cửa sổ thời gian, WPM...) lấy từ §5 Data Dictionary → `const val` có KDoc ghi Signal ID, hoặc `app_config`/DataStore; chuỗi hiển thị → `strings.xml` (tiếng Việt) | M | R |
| KT-08 | Không code chết, không `TODO` rỗng trong method có Method ID; TODO dạng `// TODO(<A-nnn|issue>): <mô tả>` | W | V |

## B. Null-safety, immutability, kiểu dữ liệu

| ID | Rule | Sev | Chk |
|---|---|---|---|
| KT-09 | CẤM `!!`. Dùng `?.`, `?:`, `requireNotNull/checkNotNull` có thông điệp, hoặc thiết kế lại để kiểu không nullable | M | V,D |
| KT-10 | Ưu tiên bất biến: `val` > `var`; `data class` với `val`; collection công khai là `List/Set/Map` (read-only), giữ `Mutable*` private; không lộ `MutableStateFlow/MutableSharedFlow` ra ngoài class | M | R,D |
| KT-11 | Trạng thái/kết quả hữu hạn dùng `sealed interface`/`enum class` (+ `when` exhaustive, KHÔNG `else` nuốt case mới); không dùng `Boolean`/`Int` mã lỗi/`String` làm kết quả có thể thất bại | M | R |
| KT-12 | KHÔNG dùng `lateinit` cho state nghiệp vụ; chỉ cho thứ do framework/DI gán (và kiểm `isInitialized` nếu có thể chưa gán) | W | R,D |
| KT-13 | Model domain không chứa kiểu Android (`Context`, `Uri`, `Parcelable`, `Bitmap`...) — chuyển ở data/presentation mapper | M | V |
| KT-14 | Mapper tường minh giữa lớp: `Entity`/`Dto` (data) ↔ `domain model` ↔ `UiModel`; không để `Entity` Room hoặc `Dto` Supabase lọt vào domain/ui | M | R |

## C. Xử lý lỗi

| ID | Rule | Sev | Chk |
|---|---|---|---|
| KT-15 | Lỗi nghiệp vụ dự kiến trả bằng kết quả kiểu (`sealed` / `Result<T>` / `Either`-like của dự án), KHÔNG ném exception để điều khiển luồng; lỗi lập trình mới dùng `require/check` | M | R |
| KT-16 | CẤM `catch` rỗng; CẤM nuốt im lặng. Catch exception cụ thể (`IOException`, `SQLiteException`, `HttpException`...), log qua `AppLogger` hoặc chuyển thành kết quả lỗi. Không catch `Throwable` | M | V,D |
| KT-17 | Trong coroutine, `catch (e: Exception)` PHẢI rethrow `CancellationException` (`if (e is CancellationException) throw e`) hoặc dùng `runCatching` bọc có rethrow | M | V |
| KT-18 | Lỗi ra biên UI phải thành thông điệp tiếng Việt qua `UiState`/`UiEffect` (`ShowError(@StringRes)`), không để stack/log nội bộ lộ ra | M | R |

## D. Coroutines & Flow

| ID | Rule | Sev | Chk |
|---|---|---|---|
| KT-19 | CẤM `GlobalScope`. Scope theo vòng đời: `viewModelScope`, `lifecycleScope`/`repeatOnLifecycle`, hoặc `CoroutineScope` do DI cung cấp (FGS dùng scope gắn Service, hủy trong `onDestroy`) — structured concurrency | M | V,D |
| KT-20 | Inject dispatcher (`DispatcherProvider`/qualifier `@IoDispatcher`, `@DefaultDispatcher`, `@MatcherDispatcher`); KHÔNG hard-code `Dispatchers.IO/Default/Main` ngoài `di/` và `core` | M | V |
| KT-21 | `suspend fun` phải main-safe: tự `withContext(dispatcher)` khi làm việc nặng/blocking; caller không cần biết thread | M | R |
| KT-22 | CẤM `runBlocking` trong code production (chỉ test); CẤM `Thread.sleep` trong coroutine (dùng `delay`) | M | V |
| KT-23 | Expose `Flow<T>` (cold) từ Repository/UseCase; ViewModel chuyển thành `StateFlow` bằng `stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), initial)`; không collect trong `init` rồi quên hủy | M | R |
| KT-24 | `UiState` = 1 `StateFlow<UiState>` bất biến mỗi màn hình (single source of truth, replay giá trị mới nhất); `UiEvent` = hành động người dùng UI→ViewModel (sealed interface, vào qua một hàm `onEvent(event: UiEvent)`); `UiEffect` = sự kiện MỘT LẦN ViewModel→UI (điều hướng, toast, rung, dialog) = `Channel(BUFFERED).receiveAsFlow()` — KHÔNG dùng state để biểu diễn event | M | R |
| KT-25 | Callback API Android/thư viện (AudioRecord, SpeechRecognizer, BillingClient, `AudioManager.OnAudioFocusChangeListener`, `ConnectivityManager`) bọc bằng `callbackFlow { ... awaitClose { unregister } }` hoặc `suspendCancellableCoroutine`; luôn hủy đăng ký trong `awaitClose`; xử lý `trySend` kết quả; không để callback gọi thẳng ViewModel | M | R |
| KT-26 | Backpressure rõ ràng cho luồng thời gian thực (partial ASR → Matcher): `buffer(capacity, onBufferOverflow = DROP_OLDEST)` / `conflate()`, ghi trong §3.x.4; không để hàng đợi vô hạn | M | R |

## E. Jetpack Compose

| ID | Rule | Sev | Chk |
|---|---|---|---|
| KT-27 | Screen stateless: nhận `uiState: <X>UiState` + lambda `onEvent`/`onXxx`, không giữ business state; state hoisting; `Modifier` là tham số tùy chọn đầu tiên không mặc định bắt buộc (`modifier: Modifier = Modifier`) | M | R,D |
| KT-28 | Thu thập state bằng `collectAsStateWithLifecycle()`; thu `UiEffect` trong `LaunchedEffect(Unit)`/`LaunchedEffect(key)` với `repeatOnLifecycle`; không `collect` trong thân composable | M | V,D |
| KT-29 | Composable không gọi UseCase/Repository, không truyền ViewModel xuống composable con (truyền state + lambda); chỉ composable cấp màn hình (route) mới `hiltViewModel()` | M | R |
| KT-30 | Side-effect chỉ trong `LaunchedEffect/DisposableEffect/SideEffect`; key đúng; `remember`/`rememberSaveable` đúng; không tạo object tốn kém trong recomposition. Màn hình Live: nền `#000000`, vùng chạm ≥64dp, chữ lớn (SRS §6) | M | R |
| KT-31 | Có `@Preview` cho composable cấp màn hình với dữ liệu giả; không dùng `@Preview` trong logic. `strings.xml`, `contentDescription`/semantics cho phần tử tương tác | W | R,D |

## F. DI (Hilt) & Android component

| ID | Rule | Sev | Chk |
|---|---|---|---|
| KT-32 | Constructor injection (`@Inject constructor`); không field injection trừ Android entry point (`@AndroidEntryPoint`); `@HiltViewModel` cho ViewModel; Binds interface→Impl trong `di/` (`@Binds`), `@Provides` cho thư viện ngoài | M | R |
| KT-33 | Scope đúng: `@Singleton` chỉ cho object thật sự dùng chung toàn app (Room DB, Supabase client, AppLogger); UseCase không scope (stateless) trừ khi §3.x.2 có state; state theo phiên live nằm ở `LiveSessionScope` do DI/`live-engine` quản | M | R |
| KT-34 | Foreground Service microphone (C-3): chỉ `startForegroundService` khi app ở tiền cảnh (từ nút Bắt đầu); khai báo `foregroundServiceType="microphone"` + quyền `FOREGROUND_SERVICE_MICROPHONE`; KHÔNG khởi động từ nền/BroadcastReceiver; `onDestroy` giải phóng AudioRecord/engine + khôi phục audio mode (FR-LIVE-014). Chi tiết: `android-architecture-rules.md` AR-09..AR-12 | C | R |

## G. Room & dữ liệu

| ID | Rule | Sev | Chk |
|---|---|---|---|
| KT-35 | Room: `@Entity`/`@Dao`/`@Database` chỉ ở `data/local`; Dao trả `Flow<T>`/`suspend`; schema theo SRS §7.1; có `exportSchema = true` + migration tường minh (không `fallbackToDestructiveMigration` ở release) | M | R |
| KT-36 | Mọi truy cập DB/mạng chạy ngoài main thread (qua dispatcher inject); gọi Edge Function qua client trong `data/remote`, có timeout + kết quả lỗi kiểu (KT-15). Live Mode KHÔNG phụ thuộc mạng (NFR) | M | R |
| KT-37 | Đồng bộ offline-first theo SRS §7.2: ghi local trước, đồng bộ nền; không chặn luồng Live chờ mạng | M | R |

## H. Logging & bảo mật

| ID | Rule | Sev | Chk |
|---|---|---|---|
| KT-38 | Log qua wrapper `AppLogger` (inject; hiện thực bằng Timber) — CẤM `android.util.Log`, `println`, `Timber.x` trực tiếp ngoài module `core`. Level đúng nghĩa; không log trong vòng lặp tần suất cao (partial ASR) trừ khi bật cờ debug | W | V |
| KT-39 | CẤM log transcript, văn bản người dùng nói, token/ID người dùng ở mọi level (BR-004). Log chỉ chứa mã/độ dài/số đếm/độ trễ | C | R |
| KT-40 | CẤM secret trong source/APK: không API key AI, không service-role key, không URL nhà cung cấp AI (C-1); chỉ `SUPABASE_URL` + `anon key` qua `BuildConfig`/local.properties (không commit). AI chỉ gọi qua Edge Function | C | V |
| KT-41 | CẤM lưu âm thanh dưới mọi hình thức (BR-004/C-1 SRS): không `MediaRecorder`, không ghi PCM/WAV/M4A/MP3 ra file/DB/mạng; `AudioRecord` đọc vào buffer bộ nhớ rồi hủy. Không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b) | C | V |
| KT-42 | Thanh toán số chỉ Play Billing (C-2); không đọc dữ liệu từ app TikTok/Shopee/Facebook (C-4); quyền Android khai báo tối thiểu, xin quyền `RECORD_AUDIO` đúng thời điểm có giải thích | C | R |

## I. Tài liệu & truy vết

| ID | Rule | Sev | Chk |
|---|---|---|---|
| KT-43 | KDoc (tiếng Anh, 1 câu mở đầu súc tích) cho mọi class/interface/object top-level và mọi hàm public/internal + mọi hàm có Method ID. Tag `@param`, `@return`, `@throws` khi không hiển nhiên. Comment giải thích *vì sao*, không nhắc lại code | M | V (class), R |
| KT-44 | Traceability (máy kiểm chứng): class là Software Unit có dòng `Unit ID: \`<ID>\`` trong KDoc; mỗi hàm §6.2 có dòng `Method ID: \`<ID>\``. Format mục "Traceability" bên dưới. 1 Method ID ↔ đúng 1 hàm | M | V |
| KT-45 | Non-unit: KDoc mở đầu `Non-Unit <stereotype>` (vd `Non-Unit Screen.`, `Non-Unit ViewModel.`); hàm của non-unit KHÔNG có Method ID chỉ hợp lệ trong ngoại lệ ở mục "Ngoại lệ non-unit" | M | V |

## Traceability — format KDoc (validator parse các dòng này)

```kotlin
/**
 * Detects forbidden phrases in an ASR partial transcript within the NFR-PERF-001 budget.
 *
 * Unit ID: `CMP_MATCH_UT_001`
 * SWE.1: LD_LiveGuardian_UC_001
 * SWE.2: CMP-MATCH
 */
class DetectForbiddenPhraseUseCase @Inject constructor() {

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_001`
     * Trace: LD_LiveGuardian_UC_001 (LD_LiveGuardian_UC_001_SC_MAIN_001).
     *
     * Looks the normalized syllables up in the phrase index and applies BR-007 false-alarm control.
     */
    fun findForbidden(partialText: String, index: PhraseIndex): MatchResult
}
```

- `Unit ID` / `Method ID` luôn trong backtick, khớp NGUYÊN VĂN §2.2 / §6.2.
- Hàm KHÔNG có Method ID chỉ hợp lệ khi thuộc **ngoại lệ non-unit** (mọi ngoại lệ chỉ áp cho file KHÔNG nằm trong §6.2):
  `override fun` (hợp đồng khai báo nơi khác: §3.x.8, Android/Compose callback), hàm `@Composable`/`@Preview`,
  `@Provides/@Binds` trong `di/`, hàm Room (`@Query/@Insert/@Update/@Delete/@Upsert/@Transaction`),
  hàm abstract của interface (hợp đồng repository/model), handler `on<Event>` và helper private trong `ui/`+`presentation/`
  (không chứa logic nghiệp vụ — PHASE_CODE_REVIEW kiểm bằng semantic trace), hàm `to<X>()` trong file mapper,
  getter/`copy` tự sinh của `data class`, constructor/`init`.
- Trong file của Unit (có trong §6.2): MỌI hàm (kể cả private, local `fun`) phải có Method ID — strict mapping.
  Cần helper = SDD defect → raise (xem `code-construct/SKILL.md`). Lambda không phải hàm.

## Mapping rule → công cụ tĩnh

| Công cụ | Dùng cho | Gợi ý cấu hình |
|---|---|---|
| ktlint | KT-01, KT-02, KT-04 | plugin Gradle `org.jlleitschuh.gradle.ktlint`, code style `official`, `max_line_length=120` |
| detekt | KT-09, KT-10, KT-12, KT-16, KT-19, KT-22, KT-28 | `detekt.yml` bật `UnsafeCallOnNullableType`, `GlobalCoroutineUsage`, `SwallowedException`, `RunBlocking`/`SleepInsteadOfDelay`; plugin `io.nlopez.compose.rules` cho Compose |
| Android Lint | KT-31, KT-34, KT-40, KT-42 | `lint { warningsAsErrors = true }`, `MissingPermission`, `ForegroundServiceType`, `HardcodedText` |

Tool không chạy được trong môi trường agent (không có Gradle wrapper/mạng) → ghi **MANUAL handover**
trong báo cáo (không tự đánh OK).
