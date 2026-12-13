# Interface Design Rules — UseCase Interface & Repository Convention (Kotlin / Flow)

Áp dụng cho **3.x.6** (Interface Specification), **3.x.3** (Data Structures), **3.x.8** (Dependency Mapping) và §5 draft.
Các rule này **OVERRIDE** Step 3.4 / 3.7 của `guideline-steps-1-3.md` khi lệch. Không có tài liệu interface ngoài nào — nguồn interface là SAD §2.4 (Origin `DESIGNED A-nnn` hoặc `ANDROID`) và API Android thật;
phần SAD thiếu thì **agent tự thiết kế và ghi ASSUMPTION** (QA Log), không dừng.

# PHẦN A — UseCase Interface (áp dụng PHASE_A)

## A.1 Kiến trúc ngữ cảnh

```
ui            Screen (Composable) ◀── collect UiState (StateFlow) / UiEffect (Channel→Flow) ── ViewModel   (biên Compose duy nhất)
presentation  ViewModel  ── gọi ──▶ UseCase (suspend fun / Flow)                             ← 3.x.6 specify TẦNG NÀY
domain        UseCase    ── gọi ──▶ I<FeatureDomain>Repository (interface)                   ← 3.x.8 ghi bảng Dependency Mapping
data          RepositoryImpl ── gọi ──▶ DataSource / Room Dao / Edge Function client / API Android   ← phase coding, PHASE_A KHÔNG specify
              (callback Android → Flow bằng callbackFlow ở tầng data)
```

**3.x.6 CHỈ specify các method của UseCase** (ViewModel hoặc component khác gọi; các `Flow` UseCase phát ra). Method của repository (`suspend fun load()`, `fun observeX(): Flow<T>`...)
KHÔNG specify trong 3.x.6 — chúng xuất hiện ở bảng Dependency Mapping 3.x.8 (B.4) và được định nghĩa đầy đủ ở phase coding.

## A.2 Phân loại method — Return Type Rule

Mỗi method trong 3.x.6 thuộc đúng MỘT trong 4 kiểu; ghi kiểu vào dòng `- Type:`.

| Kiểu | Khi nào | Signature của method UseCase | Ghi chú |
|---|---|---|---|
| **Sync getter** | Dữ liệu đã có sẵn, đọc không chặn | `fun get<Noun>(): T` | Gọi là nhận ngay; thread-safety ghi ở pre-conditions |
| **Action** | Thực hiện lệnh / yêu cầu có thể thất bại hoặc cần I/O | `suspend fun <verb><Noun>(...): T` hoặc `...: <Sealed>Result` | Kiểu DUY NHẤT áp rule Error handling (A.3). `fun` không suspend chỉ khi CPU thuần, không chặn (vd matcher) |
| **Observe** | Phát **trạng thái / giá trị hiện tại** | `fun observe<Noun>(): Flow<T>` (hoặc `StateFlow<T>`) | Có **replay** giá trị mới nhất khi collect (StateFlow / `shareIn(replay = 1)`) |
| **Event** | Phát **sự kiện xảy ra một lần** | `fun <noun>Events(): Flow<T>` (SharedFlow/Channel, `replay = 0`) | **Không** cache, **không** replay |

Không method nào ở domain trả/nhận `LiveData` hoặc kiểu `android.*`/`androidx.*`; domain không import `androidx.lifecycle` (AR-01).

### A.2.1 Phân biệt Observe (trạng thái) vs Event (sự kiện)

Tiêu chí là **ngữ nghĩa thời gian**, không phải kiểu dữ liệu: ViewModel collect muộn (màn hình mở sau) có cần nhận giá trị đang đúng ngay lúc đó không?

- **Có → Observe**: mô tả trạng thái hiện tại (boolean on/off, `GuardianState`, vị trí teleprompter, số liệu đo liên tục). Ví dụ: `observeSessionState(): Flow<SessionState>`.
- **Không → Event**: việc đã xảy ra, chỉ có nghĩa với collector đang gắn lúc đó (cảnh báo severity 3, lỗi, toast một lần). Replay sẽ hiện lại thông báo cũ cho màn hình mới → sai.
  Ví dụ: `alertEvents(): Flow<GuardianAlert>`.

Không chắc → trình cả hai cách cho user ở HITL của unit (hoặc chọn phương án khuyến nghị + ASSUMPTION).

## A.3 Giới hạn rule Result / Error (override Step 3.7.4 / 3.7.5)

Rule "method có thể fail → kết quả sealed/`Result`; Error Handling đủ When/Behavior/Caller Action" **CHỈ áp cho method kiểu Action**.

- Kết quả lỗi mô hình bằng `sealed interface <X>Result` (hoặc `Result<T>` kèm `sealed class DomainError`) — **không** ném exception cho lỗi nghiệp vụ dự kiến; không silent failure; không `Boolean` mơ hồ (KT-15..17).
- **Observe / Event** — KHÔNG cần Error Handling table. Lỗi/unavailable mô hình hoá thành **phần tử của Flow** (vd `sealed interface AsrState`) hoặc một Event riêng, không qua mã trả về.
- **Sync getter** trả `T` trực tiếp; chỉ khi getter có thể fail thực sự mới dùng kết quả sealed.
- Post-condition "khi trả lỗi: trạng thái hệ thống không đổi" vẫn áp cho Action.
- `CancellationException` luôn được ném lại (KT-17); không biến thành lỗi nghiệp vụ.

## A.4 Data Dictionary §5 — Entity là MỘT entry

Kiểu cấu trúc (data class) xuất hiện trong signature/Flow được ghi vào §5 dưới dạng **một entry** kiểu structured — KHÔNG cấp Signal ID riêng cho từng field:

- Signal ID `SIG_<ComponentName>_<uid>`; cột Type ghi tên kiểu (vd `DetectionResult (structured)`); field bên trong liệt kê trong cột Description (kèm type + range + unit theo miền).
- Primitive đứng độc lập (tham số Action, giá trị Sync getter) = Signal ID riêng. Range theo miền nghiệp vụ (`0..100 %`, `10000 ms`), không theo kiểu kỹ thuật.
- Đuôi Description ghi `(draft PHASE_A)` đến khi PHASE_C hoàn thiện.

## A.5 Nguồn trace

Method trong 3.x.6 phải trace từ SAD §2.4 + step trong Scenario-Components mapping của unit. Method mà thiết kế cần nhưng **SAD không có** → agent thiết kế kèm `ASSUMPTION A-nnn`
(ghi Method đó vào danh sách ASSUMPTION của báo cáo Bước 11). Method ID `[Unit_ID]_MT_[###]`, tên = domain verb + noun (cấm `setX/doX/processX`).
Ngoại lệ duy nhất cho naming: `operator fun invoke` (entry-point duy nhất của UseCase) và `observe<Noun>` / `<noun>Events` theo A.2.

## A.6 Data Structures (3.x.3) — cột Origin & Source (override Step 3.4 Output)

Bảng 3.x.3 có cột thứ 6 **Origin & Source**: structure này *vì sao có* và *lấy từ đâu*, để reviewer/phase coding tra ngược mà không phải search lại.

### A.6.1 Nguồn để xác định Origin

SAD §2.4/§2.4.1 cho signature và field của kiểu giao diện. Field của entity lưu trữ lấy từ **SRS nguồn v1.0 §7.1** (bảng/cột). Field của kiểu Android lấy từ API framework thật.

### A.6.2 Bốn phân loại Origin (chọn đúng một)

| Origin | Khi nào | Source bắt buộc ghi |
|---|---|---|
| **Source-Entity** | Domain model ánh xạ 1:1 với **một** entity SRS §7.1 hoặc DTO Edge Function (được đổi tên, bỏ field không dùng, đổi sang đơn vị miền) | `SRS §7.1 <bảng>` hoặc `Edge Function <tên> response` |
| **Android-Wrapper** | Domain type bọc **một** kiểu framework/thư viện (`SpeechRecognizer` result, `PurchaseState`…) để domain không phụ thuộc Android | `<package.Class>` thật (vd `android.speech.SpeechRecognizer`) |
| **Aggregate** | Structure dữ liệu trạng thái có field từ **≥2** nguồn. Ngữ nghĩa *latest value*: mỗi nguồn chỉ cập nhật field của nó, giữ nguyên field khác — KHÔNG chờ các nguồn khác để "ghép" (A.7) | Liệt kê đủ từng nguồn, cách nhau `;` + lý do gộp (trace SRS UC / màn hình / Method ID) |
| **SWE.3-Defined** | Không có đối ứng ngoài; do SWE.3 định nghĩa cho nhu cầu thiết kế (sealed result, enum nội bộ, UiState liên quan) | Method ID hoặc SWE.1 ID phục vụ + Reason |

### A.6.3 Format ô

`<Origin> — Source: <nguồn>. Reason: <vì sao cần>` (một dòng). Description cột 5 chỉ 1 câu ngắn — không liệt kê field, không ghi nguồn.

### A.6.4 Rule chống bịa nguồn

- Chỉ ghi Source khi đã **tìm thấy thật** (bảng/cột SRS §7.1, tên API Android). Không chắc → `SWE.3-Defined` và ghi vào danh sách ASSUMPTION.
- Không tạo domain type chỉ để đổi tên một kiểu đã đủ rõ (vd `String` id) — tránh wrapper vô nghĩa.
- Domain **không** dùng trực tiếp Room `@Entity`/DTO/`Bundle` (KT-13, AR-01): map ở data layer.

## A.7 Callback/nguồn độc lập là trigger độc lập — không tự correlate

Mỗi nguồn dữ liệu độc lập (callback ASR partial, Billing listener, kết quả Edge Function) là **một trigger riêng**. KHÔNG tự thiết kế cơ chế chờ-ghép/gộp/debounce/dedupe/retry giữa các nguồn
nếu **SRS/SAD không nêu** (kèm mã FR/BR nguồn). Ví dụ được phép: dedupe 10 s cùng entry (FR-LIVE-005), Smart Pause 3 s (FR-LIVE-003) — vì SRS định nghĩa. Mọi cơ chế còn lại phải có nguồn hoặc bị loại (AR-08).

## A.8 Thread/dispatcher gọi method UseCase — ghi trong Pre-conditions 3.x.6

Mỗi method nêu rõ trong Pre-conditions: (1) `suspend` → "main-safe: gọi từ bất kỳ coroutine" hoặc "chạy trên `<dispatcherName>` (inject qua `DispatcherProvider`, KT-20)" + lý do (CPU matcher / IO Room / network);
(2) hàm không suspend → thread được phép gọi + thread-safety của state (`Mutex`, `Atomic*`, confinement `limitedParallelism(1)`); (3) `Flow` → collector context và nơi emit (`flowOn`). Không hard-code `Dispatchers.*` trong UseCase (KT-20).

## A.9 Flow contract — ViewModel ↔ UseCase ↔ Repository

- **Tầng**: DataSource bọc callback Android bằng `callbackFlow { ... awaitClose { unregister } }` → RepositoryImpl map sang domain model → UseCase `combine/map/filter` nghiệp vụ → ViewModel `stateIn` thành `UiState` và `Channel.receiveAsFlow()` cho `UiEffect`.
- **Đăng ký/huỷ đăng ký** nằm trong vòng đời Flow (collect/cancel); KHÔNG có cặp `register/unregister` thủ công lộ ra ở domain.
- **Replay**: Observe có (`StateFlow` / `replay = 1`), Event không (`SharedFlow(replay = 0)` / `Channel.receiveAsFlow()`).
- **ViewModel**: collect trong `viewModelScope` (`repeatOnLifecycle` ở UI); biến đổi sang `UiState` bất biến; không giữ logic nghiệp vụ (tách thành UseCase).
- **Đặt tên**: `observe<Noun>()` (Observe), `<noun>Events()` (Event), `<verb><Noun>()` (Action); `UiState`/`UiEvent`/`UiEffect` thuộc presentation.
- Chuyển code/SDD cũ dùng `LiveData`/listener thủ công: xem skill `listener-flow-migration`.

# PHẦN B — Repository Convention (tham chiếu trong 3.x.8)

Repository là **non-unit element** (§2.3). PHASE_A không specify interface đầy đủ nhưng phải: (1) gom nhóm + naming theo convention, (2) ghi bảng mapping UseCase → Repository method vào 3.x.8 của mỗi unit có dùng.

## B.1 Naming Convention

| Thành phần | Pattern | Ví dụ |
|---|---|---|
| Interface (domain) | `I<FeatureDomain>Repository` | `IPhraseIndexRepository` |
| Implementation (phase coding) | `<FeatureDomain>RepositoryImpl` | `PhraseIndexRepositoryImpl` |
| Domain Model | Không suffix | `DetectionResult`, `GuardianAlert` |
| Data DTO / Room Entity | `<Name>Dto` / `<Name>Entity` | `PhraseEntryEntity` |
| Mapper (phase coding) | `to<Domain>()` / `<Name>Mapper.kt` | `PhraseEntryMapper` |

Tên repository theo **feature domain** (nhóm chức năng nghiệp vụ), không theo từng nguồn dữ liệu hay từng Flow.

## B.2 Gom nhóm Repository — BẮT BUỘC user confirm

**Rule:** các nguồn dữ liệu/action thuộc cùng một feature domain gom vào 1 Repository (theo aggregate SRS §7.1 hoặc concept màn hình).

- Agent **ĐỀ XUẤT** cách gom + naming → user **CONFIRM** → mới ghi vào SDD (§2.3 và 3.x.8). Lượt confirm ở **Bước 5 (class overview)**; Bước 8 dùng lại kết quả.

Ví dụ minh hoạ (cách gom thật phụ thuộc UseCase, phải được user confirm):

| Nguồn dữ liệu / action | Feature Domain | Repository Interface |
|---|---|---|
| Room `phrase_entry` + bản delta từ Edge Function `dict-delta` | Phrase Dictionary | `IPhraseDictionaryRepository` |
| Room `session` + `session_event` | Live Session | `ILiveSessionRepository` |
| `SpeechRecognizer` / Sherpa partial results | ASR Stream | `IAsrStreamRepository` |
| Google Play Billing + `verify-purchase` | Purchase | `IPurchaseRepository` |

Getter/Action không thuộc nguồn cụ thể → gom vào repository của feature domain liên quan, hoặc repository chung nếu là thông tin chung (vd `IAppConfigRepository`).

## B.3 Method draft của Repository

`suspend fun load<Noun>(...): T` / `fun observe<Noun>(): Flow<T>` / `suspend fun save<Noun>(...): Result` — theo A.2. Mỗi method trace về step MATRIX hoặc SAD §2.4. Không method "tiện tay" không có nguồn.

## B.4 Bảng mapping UseCase → Repository method (mục riêng 3.x.8)

`### 3.x.8 Dependency Mapping (UseCase → Repository)` của unit — KHÔNG nằm trong 3.x.3. Chỉ tạo khi unit gọi repository; không dùng → bỏ hẳn heading.

- 1 UseCase có thể cần nhiều method từ 1+ repository → mỗi method 1 row.
- 1 Repository method phục vụ nhiều UseCase → cột *Shared With* ghi Unit ID các unit còn lại; không dùng chung → `—`.
- Cột *Return Type (Kind)* theo A.2 (`T (Sync getter)` / `Result<T> (Action)` / `Flow<T> (Observe)` / `Flow<T> (Event)`).

Ví dụ — 3.x.8 của `DetectForbiddenPhraseUseCase` (`CMP_MATCH_UT_001`):

| No. | Repository Interface | Method | Return Type (Kind) | Shared With (Unit ID) |
| --- | --- | --- | --- | --- |
| 1 | IPhraseIndexRepository | `fun currentIndex(): PhraseIndex?` | `PhraseIndex?` (Sync getter) | — |
| 2 | IPhraseIndexRepository | `fun observeIndexReady(): Flow<Boolean>` | `Flow<Boolean>` (Observe) | — |

# PHẦN C — Coding-phase Reference (PHASE_A KHÔNG thực hiện)

Tóm tắt để PHASE_A/C không mâu thuẫn với code-construct (chi tiết: `code-construct/references/android-architecture-rules.md`, `kotlin-coding-rules.md`):

- **Package**: `app.livedirector.<module-không-gạch>.<layer>`; interface repository ở `domain/repository`, Impl ở `data/repository`.
- **Mapping Entity → Domain**: extension `fun <X>Entity.toDomain(): <X>` trong `data/mapper` (không method nào của domain gọi ngược Entity).
- **Hilt**: `@Binds` Impl → interface trong `di/<Component>Module.kt` (`@InstallIn(SingletonComponent::class)`); `DispatcherProvider` inject, không hard-code (KT-20, KT-32, KT-33).
- **Checklist phase coding**: mọi method repository ở 3.x.8 có thật trong `domain/repository/I*Repository.kt`; mọi `callbackFlow` có `awaitClose`; không giữ `Context` Activity trong singleton.
