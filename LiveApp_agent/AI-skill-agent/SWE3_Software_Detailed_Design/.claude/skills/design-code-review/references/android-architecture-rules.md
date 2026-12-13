> **Tài liệu tự chứa** — quy tắc kiến trúc Android của LiveApp (`LD`): phân lớp, ranh giới module,
> luồng dữ liệu `UiState`/`UiEvent`/`UiEffect`, Foreground Service micro. Nguồn: Android "Guide to app architecture",
> SRS Phụ lục E.1/E.2 và ràng buộc C-1..C-4, BR-004, NFR-PERF-001. Bản sao nằm ở `code-construct/`,
> `design-code-review/`, `dynamic-design/` (đọc để vẽ T-SEQ đúng chiều) — sửa thì sửa tất cả.

# Android architecture rules (`AR-xx`)

## 1. Phân lớp (MVVM + Clean Architecture)

```
ui  ──▶  presentation  ──▶  domain  ◀──  data          core: dùng chung, không phụ thuộc lớp nào
(Compose  (ViewModel,        (UseCase,    (RepositoryImpl,
 Screen)   UiState,         model,       DataSource, Room,
           UiEvent,         Repository   Edge Function client,
           UiEffect)        interface)   Android adapter)
```

| ID | Rule | Sev |
|---|---|---|
| AR-01 | Chiều phụ thuộc: `ui → presentation → domain ← data`. `domain` KHÔNG import `android.*`/`androidx.*` (trừ annotation thuần `javax.inject`), không import `ui`/`presentation`/`data`. `data` hiện thực interface của `domain`. `presentation` KHÔNG import `data`. `ui` KHÔNG gọi UseCase/Repository | M |
| AR-02 | Mỗi use case SWE.1 = 1 UseCase = 1 Software Unit (đặt tên `<Verb><Object>UseCase`). UseCase là Kotlin thuần, không giữ tham chiếu `Context`/View, test được bằng JUnit5 không cần Robolectric | M |
| AR-03 | Repository interface (`I<Feature>Repository`) nằm ở `domain/repository`; Impl ở `data/repository`; Impl là nơi duy nhất chạm DataSource/Room/Supabase/API Android. UseCase → Repository interface (không Impl) | M |
| AR-04 | ViewModel chỉ: nhận hành động người dùng từ Screen qua `onEvent(event: UiEvent)` (hoặc `onXxx`), gọi UseCase, ánh xạ kết quả thành `UiState` (trạng thái) / `UiEffect` (sự kiện một lần). Logic nghiệp vụ lọt vào ViewModel = vi phạm (tách UseCase) | M |
| AR-05 | `ui` chỉ phụ thuộc `presentation` (UiState/UiEvent/UiEffect) và `core` (design system, theme, string). Điều hướng qua `UiEffect.Navigate(route)` + Navigation Compose ở `ui` | M |

## 2. Luồng dữ liệu & giao tiếp giữa các khối (nền của policy T-SEQ)

| Từ → Đến | Cơ chế DUY NHẤT được phép |
|---|---|
| User → Screen (Composable) | gesture/tap/giữ (Press/Hold/Release) trên phần tử Compose |
| Screen → ViewModel | gọi `onEvent(UiEvent)` hoặc `onXxx(...)` (chuyển tiếp hành động người dùng, không logic quyết định) |
| ViewModel → Screen | **CHỈ** `UiState` (StateFlow) hoặc `UiEffect` (Channel → Flow, một lần) |
| ViewModel → UseCase | gọi hàm theo Signature §3.x.6 (`suspend`/`Flow`) |
| UseCase → ViewModel | giá trị trả về / phần tử `Flow<T>` đã khai ở §3.x.6 |
| UseCase → Repository (interface) | gọi hàm theo §3.x.8 |
| Repository(Impl) → DataSource / API Android / Edge Function | gọi API thật (tên chính xác) |
| Android framework / thư viện → app (callback) | callback → adapter `callbackFlow` ở `data` → Repository → UseCase (`Flow`) — framework KHÔNG gọi thẳng ViewModel/Screen |
| Component khác (module khác) → UseCase của component này | gọi qua interface công khai của module (xem §3) |
| **CẤM** | Screen→UseCase; UseCase→Screen; Repository→ViewModel; ViewModel→Repository (bỏ qua UseCase); `domain`→Android/Compose; `ui`/`presentation`→`data`; module→module ngược chiều phụ thuộc |

| ID | Rule | Sev |
|---|---|---|
| AR-06 | `UiState` = 1 `StateFlow` bất biến/màn hình, nguồn sự thật duy nhất; `UiEvent` = hành động người dùng UI→ViewModel (sealed interface, vào qua `onEvent`); `UiEffect` = sự kiện MỘT LẦN ViewModel→UI (điều hướng/rung/snackbar), `Channel(BUFFERED).receiveAsFlow()`, không replay. Không dùng `LiveData` | M |
| AR-07 | Trạng thái miền của unit CHỈ đổi theo kết quả/`Flow` do tầng dưới báo (không "đoán trước" sau khi gửi lệnh) — trừ item `OPTIMISTIC` đã chọn ở HITL (interaction-policy §2) | M |
| AR-08 | Callback độc lập: mỗi callback/phần tử `Flow` là một trigger riêng; KHÔNG tự thêm cơ chế chờ/gộp/dedupe/debounce nếu SRS/SAD không nêu; nếu có (vd không báo lặp 10 giây — FR-LIVE-005) thì phải là algorithm trong §3.x.5 | M |

## 3. Ranh giới module Gradle (SRS Phụ lục E.1)

| Module | Vai trò | Phụ thuộc được phép |
|---|---|---|
| `core` | tiện ích dùng chung: `AppLogger`, `DispatcherProvider`, theme/design token, kiểu kết quả | — |
| `matcher` | BR-006/007, **Kotlin thuần** (không `android.*`), tái dùng KMP | `core` (chỉ phần JVM thuần) |
| `dict-store` | từ điển + chỉ mục trie, Room/SQLite, phiên bản | `core`, `matcher` (interface) |
| `asr` | interface `AsrEngine` + `SpeechRecognizerAdapter`, `SherpaOnnxAdapter` | `core` |
| `live-engine` | state machine §5.2, điều phối pipeline trong FGS | `core`, `asr`, `matcher`, `dict-store` |
| `sync` | đồng bộ offline-first với Supabase | `core`, `dict-store` |
| `billing` | Google Play Billing + `verify-purchase` | `core` |
| `ui` (app) | Compose screens S01–S14, Navigation, DI root | tất cả (qua interface công khai) |

Không module nào gọi ngược lên `ui`. Chu trình phụ thuộc giữa module = lỗi thiết kế (SDD defect).

## 4. Foreground Service micro & vòng đời (C-3, FR-LIVE-014/016)

| ID | Rule | Sev |
|---|---|---|
| AR-09 | FGS `foregroundServiceType="microphone"`; quyền `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_MICROPHONE`, `RECORD_AUDIO`; chỉ start khi app ở tiền cảnh (nút "Bắt đầu" S09/S10). Không start từ BroadcastReceiver/WorkManager/nền (C-3) | C |
| AR-10 | Pipeline thời gian thực chạy trong scope gắn FGS: `AudioRecord → AsrEngine → hàng đợi partial (buffer/DROP_OLDEST) → Matcher (dispatcher riêng limitedParallelism(1))` → `UiState`/`UiEffect`. Ngân sách 300 ms tính từ khi nhận partial (NFR-PERF-001): không IO/mạng/log nặng trên đường này | M |
| AR-11 | Gián đoạn (cuộc gọi, mất audio focus, rút/cắm tai nghe, micro bị chiếm): quan sát bằng `callbackFlow` bọc `AudioManager`/`TelephonyCallback`; chuyển `PAUSED_INTERRUPTED`; đồng hồ vẫn chạy; tự khởi động lại ASR ≤2 s khi tài nguyên về | M |
| AR-12 | Khi rời phiên PHẢI khôi phục mọi âm lượng/audio mode đã đổi; giải phóng `AudioRecord`, hủy scope; checkpoint 5 s vào SQLite (FR-LIVE-015). KHÔNG tắt beep bằng `STREAM_SYSTEM` (SRS Phụ lục E.4 — đã bác bỏ) | M |
| AR-13 | Không phụ thuộc "tiếng Việt on-device có sẵn trên mọi máy": truy cập ASR qua `AsrEngine.isAvailable()`/fallback; không dùng API comment của TikTok; không VietQR trong app (SRS E.4) | M |

## 5. Backend & AI (C-1)

| ID | Rule | Sev |
|---|---|---|
| AR-14 | Client chỉ gọi Edge Functions `generate-script`, `verify-purchase`, `dict-delta` (và `rtdn-webhook` là server-to-server); KHÔNG gọi nhà cung cấp AI trực tiếp; tên model đọc từ `app_config.ai_model` phía server | C |
| AR-15 | Mọi DTO Edge Function có schema JSON tường minh ở §3.x.3 (Origin `Source-Entity`/DTO); client kiểm tra schema trước khi dùng kết quả AI (SRS Phụ lục C) | M |

## 6. Quy tắc áp dụng cho SDD

- Mỗi component (module) có SDD riêng; unit thuộc `domain/usecase` hoặc `data/repository`; non-unit ở `ui`, `presentation`, `di`, `domain/model`, `domain/repository`.
- T-CLS (§2.1) cột Layer ∈ `ui | presentation | domain | data | core`; validator kiểm AR-01 trên bảng Relationships.
- Thiết kế vi phạm bảng §2 → finding Critical ở DD review.
