# LIVEAPP_MODULE_COMMUNICATION_POLICY — Chính sách giao tiếp giữa module/component LiveApp

Thay cho chính sách giao tiếp của bản ô tô. Mục tiêu: mọi quan hệ ở `2.3` và mọi interface ở `2.4` tuân theo MỘT mô hình nhất quán, đủ ổn định để SWE.3 hiện thực mà không phải đoán.

---

## 1. Tầng và hướng phụ thuộc

```
UI ──▶ Presentation (ViewModel) ──▶ Domain (UseCase / Engine) ◀── Data (Repository / Adapter)
                                          │
                                          ▼
                               Platform (Android API)   Backend (Edge Function)   External (EXT-*)
```

| Quy tắc | Nội dung |
|---|---|
| CP-1 | `UI` chỉ phụ thuộc `Presentation`. UI KHÔNG gọi Domain/Data/Platform trực tiếp. |
| CP-2 | `Presentation` phụ thuộc `Domain`. Không phụ thuộc `Data` trực tiếp. |
| CP-3 | `Domain` định nghĩa interface (Repository, AlertSink, AsrEngine…); `Data` **hiện thực** (dependency inversion). Domain KHÔNG import Android framework. |
| CP-4 | Không component nào gọi ngược lên `UI`. Hướng ngược dùng `Flow`/callback (Flow Subscription / Callback Dependency). |
| CP-5 | Module `live-engine` ↔ `asr` ↔ `matcher` giao tiếp qua **interface + Flow**; `matcher` là Kotlin thuần, không biết `asr`/Android. |
| CP-6 | Platform (`PLT-*`) và External (`EXT-*`) luôn **RELATED**; chỉ Data/adapter chạm vào Platform; chỉ Data (Repository) chạm vào Backend/External. |
| CP-7 | Không vòng phụ thuộc giữa các component/module. Vòng → chèn interface hoặc tách. |

## 2. Từ vựng quan hệ (cho `2.3`)

| Relationship Type | Dùng khi |
|---|---|
| Presentation Dependency | UI → ViewModel (nhận `UiState`, gửi `UiEvent`, thu `UiEffect`) |
| UseCase Dependency | ViewModel → UseCase/Engine; UseCase → UseCase/Engine (Domain→Domain) |
| Repository Dependency | UseCase/Engine → Repository/Store (interface Domain, hiện thực Data) |
| Flow Subscription | Bên subscribe → bên publish một `Flow/StateFlow/SharedFlow` (Source = publisher) |
| Callback Dependency | Bên đăng ký → bên gọi lại (Android listener, hoặc callback nội bộ khi Flow không hợp) |
| Platform API Dependency | Data/adapter → Android framework API (`PLT-*`) |
| Backend API Dependency | Repository → Edge Function (REST/JSON) |
| Persistence Dependency | Repository → Room/DataStore |
| External Dependency | Edge Function/Backend → hệ thống ngoài (`EXT-*`) |

## 3. Hai loại thông điệp giữa component

| Loại | Cơ chế | Khi nào |
|---|---|---|
| **Command / Query một lần** | `suspend fun` trả `Result<T>`/sealed class | Có kết quả một lần, chờ được (`snapshot`, `generate`, `verify`) |
| **Dữ liệu động / sự kiện** | `StateFlow<T>` (trạng thái hiện tại), `SharedFlow<T>` (sự kiện), `Flow<T>` (luồng cold) | Dữ liệu thay đổi theo thời gian: state phiên, partial ASR, alert, tiến độ sync |
| **One-shot tới UI** | `UiEffect` qua `Channel(BUFFERED).receiveAsFlow()` | Điều hướng, rung, snackbar, dialog — không dùng `StateFlow` (tránh replay) |
| **Hành động người dùng** | `UiEvent` → `ViewModel.onEvent(event)` | Mọi tương tác UI→ViewModel đi một cổng `onEvent` |
| **Callback Android** | Listener theo API Android | Chỉ ở biên Platform; bọc ngay thành `Flow` trong adapter |

**get vs event**: `get`/`snapshot` chỉ cho dữ liệu **tĩnh** (cấu hình, snapshot từ điển lúc arm). Dữ liệu động PHẢI qua Flow — không polling.

## 4. Quy tắc thiết kế interface (agent tự thiết kế — mỗi interface = `A-nnn`)

1. **Ổn định**: tên theo vai trò (`GuardianEngine.arm`), không lộ hiện thực (Room, DAO, Retrofit). Đổi hiện thực không đổi chữ ký.
2. **Tối thiểu**: một method một mục đích; ít tham số; tham số/trả về là `data class` immutable hoặc kiểu giá trị. Không truyền `Context`, `View`, `Bundle` xuyên Domain.
3. **Testable**: không singleton ẩn; thời gian (`Clock`), dispatcher, nguồn ASR được tiêm qua interface (Hilt) để fake bằng MockK/Turbine.
4. **Flow/suspend**: xem §3. Không dùng callback thô trong code mới ngoài biên Android.
5. **Lỗi**: lỗi dự kiến = giá trị (`Result.failure(DomainError.X)`), exception chỉ cho lỗi lập trình.
6. **Huỷ & vòng đời**: `Flow` phải huỷ được theo scope (`viewModelScope`/service scope); T-SEQ có hàng cleanup khi component dừng (xem rule exit/unsubscribe).
7. **Luồng (thread)**: ghi dispatcher mong đợi trong Note (`thread=Dispatchers.Default|IO|Main`); đường nóng ASR→alert không chạm IO/Main ngoài bước cuối `uiState`.
8. **Quyền riêng tư**: interface ra khỏi tiến trình (sync/Edge Function) KHÔNG mang audio/transcript (BR-004); đường Live KHÔNG phụ thuộc mạng.
9. **Edge Function** = hợp đồng REST/JSON. Trong `2.4` đặt tên dạng Kotlin để công cụ kiểm được: `<Name>Function.invoke(request: <Name>Request): Result<<Name>Response>` (Provider = component backend `CMP-EF-*`, Consumer = Repository phía client, `Origin = EF-CONTRACT A-nnn`). Chi tiết REST đặt ở `### 2.4.1`: `Method/Path` (`POST /functions/v1/<name>`), header `Authorization: Bearer <JWT>`, field request/response (data class có `schemaVersion`), bảng mã lỗi (`401`, `402/429` quota, `5xx` retry).
10. **Đặt tên package** theo `app.livedirector.<module>.<layer>`; cột `Package Name` của `2.4` phải khớp registry.

## 5. Khi nào dùng `T.B.D`

Chỉ cho **quyết định sản phẩm của chủ sở hữu** (vd ngưỡng quota tuần, tính năng mới ngoài SRS — xem `_COMMON/LIVEAPP_PROFILE.md` §3A; giá/API sàn/kênh web đã chốt hoặc có mặc định). Thiếu tài liệu kỹ thuật KHÔNG phải lý do: agent thiết kế và ghi `A-nnn`.

## 6. Ví dụ đầy đủ (Guardian alert pipeline)

| Quan hệ (2.3) | Loại | Interface (2.4) |
|---|---|---|
| LiveScreen → LiveViewModel | Presentation Dependency | `LiveViewModel.onEvent(event: LiveUiEvent)` · `LiveViewModel.uiState(): StateFlow<LiveUiState>` · `LiveViewModel.effects(): Flow<LiveUiEffect>` |
| LiveViewModel → GuardianEngine | Flow Subscription | `GuardianEngine.alerts(): SharedFlow<GuardianAlert>` |
| GuardianEngine → AsrEngine | Flow Subscription | `AsrEngine.partials(): Flow<AsrPartial>` |
| GuardianEngine → Matcher | UseCase Dependency (Domain→Domain) | `Matcher.findForbidden(text: String, index: ForbiddenIndex): List<MatchHit>` |
| GuardianEngine → DictionaryStore | Repository Dependency | `suspend DictionaryStore.snapshot(sessionType: SessionType): DictionarySnapshot` |
| AlertDispatcher → Vibrator | Platform API Dependency | `Vibrator.vibrate(vibrationEffect: VibrationEffect): Unit` (`ANDROID`) |
| ScriptRepository → generate-script | Backend API Dependency | `GenerateScriptFunction.invoke(request: GenerateScriptRequest): Result<GenerateScriptResponse>` (`EF-CONTRACT`; REST `POST /functions/v1/generate-script` ở 2.4.1) |

Bất biến: đường nóng `SpeechRecognizer → AsrEngine → GuardianEngine → Matcher → AlertDispatcher/LiveViewModel` ≤ 300 ms p95 (NFR-PERF-001), không chạm mạng và không chạm Room trên luồng đồng bộ (ViolationLogger ghi bất đồng bộ `Dispatchers.IO`).
