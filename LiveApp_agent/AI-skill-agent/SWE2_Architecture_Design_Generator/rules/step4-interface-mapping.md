# Step 4 — Map Steps to Interface Specification

## Objective

Xác định interface mà mỗi step dùng khi tương tác giữa các component. Mọi lời gọi cross-component phải có một interface contract được định danh. **LiveApp không có tài liệu interface từ khách hàng**: interface là do agent **thiết kế** (xem `guideline/LIVEAPP_MODULE_COMMUNICATION_POLICY.md`) hoặc là **Android framework API thật** (xem `rules/android-api-constraint.md`), và mỗi interface do agent thiết kế được ghi `A-nnn` trong QA Log.

---

## Core Principle

```
Caller ≠ Component Owner           → Interface REQUIRED (cross-component call)
Caller = Component Owner, no notify → Interface = N/A  (pure internal processing)
Caller = Component Owner, notifying → Interface REQUIRED (publish/subscribe — Rule R2b)
```

---

## Interface Resolution Hierarchy

Trước khi gán interface cho step, tra theo thứ tự ưu tiên:

| Priority | Nguồn | Khi khớp | Khi không khớp |
|---|---|---|---|
| 1 | `## 2.4 Interface Definition` trong SAD (nạp thành `IF_REGISTRY` đầu phiên) | Dùng interface sẵn có (`ClassName.methodName`). Status = `Mapped`. | Sang Priority 2 |
| 2 | Android framework / thư viện chuẩn (Play Billing, Room, Compose, Coroutines) — API **công khai thật** | Dùng đúng chữ ký thật. Thêm vào `IF_REGISTRY` với `Origin = ANDROID`. Status = `Mapped (Android API)`. | Sang Priority 3 |
| 3 | Chưa tồn tại | **Agent tự thiết kế** theo quy tắc thiết kế bên dưới. Thêm vào `IF_REGISTRY` với `Origin = DESIGNED A-nnn` (hoặc `EF-CONTRACT A-nnn` cho Edge Function), ghi `A-nnn` vào QA Log, ghi vào `## 2.4` ngay sau khi ma trận của scenario được ghi. Status = `Designed`. | — |

> **KHÔNG DỪNG ĐỂ HỎI file spec** — không có file spec. Quy tắc của bản gốc "không tự tạo IF-ID" **không còn hiệu lực**: agent được và phải thiết kế interface còn thiếu. Ràng buộc mới: (a) không đặt tên trùng với interface khác trong `IF_REGISTRY` mà khác chữ ký; (b) mỗi interface thiết kế mới = một dòng `A-nnn` trong QA Log; (c) chỉ dùng `T.B.D Q-if-nn` khi việc thiết kế phụ thuộc **quyết định sản phẩm của chủ sở hữu** (ví dụ giá gói, ngưỡng quota), không phải vì thiếu tài liệu.

### `## 2.4 Interface Definition` Table Format (in the SAD output file)

Cột `Interface Specification` là chữ ký đầy đủ: `[suspend ]ClassName.methodName(param: Type, ...): ReturnType`. Trong ô ma trận dùng dạng ngắn `ClassName.methodName`.

```markdown
| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
|---|---|---|---|---|---|---|
| 1 | app.livedirector.live.guardian | `GuardianEngine.arm(sessionId: String): Result<Unit>` | GuardianEngine | LiveEngine | LiveEngine bật Guardian khi phiên vào LIVE | DESIGNED A-001 |
| 2 | app.livedirector.asr | `AsrEngine.partials(): Flow<AsrPartial>` | AsrEngine | GuardianEngine | Luồng kết quả nhận dạng một phần để so khớp | DESIGNED A-002 |
| 3 | android.os | `Vibrator.vibrate(vibrationEffect: VibrationEffect): Unit` | Vibrator | AlertDispatcher | Rung thiết bị khi có cảnh báo | ANDROID |
| 4 | supabase.functions | `GenerateScriptFunction.invoke(request: GenerateScriptRequest): Result<GenerateScriptResponse>` | generate-script | ScriptRepository | Gọi Edge Function sinh kịch bản AI (REST ở 2.4.1) | EF-CONTRACT A-014 |
```

Bắt buộc theo format đầy đủ ở `rules/sad-text-format.md` (§2.4). Callback: Provider = bên **hiện thực** callback, Consumer = bên **gọi** nó.

| Loại interface | Dạng chữ ký | Ví dụ |
|---|---|---|
| Kotlin interface của dự án | `[suspend ]ClassName.methodName(param: Type): ReturnType` | `suspend DictionaryStore.snapshot(sessionType: SessionType): DictionarySnapshot` |
| Dòng dữ liệu (reactive) | `ClassName.name(): Flow<T>` / `StateFlow<T>` / `SharedFlow<T>` | `GuardianEngine.alerts(): SharedFlow<GuardianAlert>` |
| Android framework API | chữ ký thật | `AudioManager.requestAudioFocus(focusRequest: AudioFocusRequest): Int` |
| Hợp đồng Edge Function | `<Name>Function.invoke(request: Req): Result<Res>` (REST `POST /functions/v1/<name>` ở 2.4.1) | `VerifyPurchaseFunction.invoke(request: VerifyPurchaseRequest): Result<VerifyPurchaseResponse>` |
| Chưa quyết (chờ chủ sở hữu) | `T.B.D Q-if-nn` | `T.B.D Q-if-01` |

---

## Interface Mapping Rules

| Rule | Điều kiện | Hành động |
|---|---|---|
| R1 – Cross-component call | Caller ≠ Owner | Gán một interface |
| R2 – Internal processing | Caller = Owner và không thông báo ai | Interface = N/A (`Not needed`) |
| **R2b – Event publish** | Caller = Owner và step thông báo cho component khác | Bắt buộc interface kiểu Flow/callback; publisher và subscriber dùng cùng interface (R6b) |
| R3 – Interface trước, thao tác sau | — | Chọn contract trước rồi mới mô tả thao tác |
| R4 – Tra `IF_REGISTRY` trước | Tên interface đã có | Dùng nguyên, không đổi chữ ký |
| **R4b – Chưa có** | Không thấy trong `IF_REGISTRY` và không phải API Android | Thiết kế (Priority 3) + `A-nnn` |
| R6 – Phân loại | — | Command / Query / Event / Callback |
| **R6b – Cùng interface ở hai ô** | Event/Flow | Ô publisher và ô subscriber trong cùng hàng đều mang cùng interface — ĐÚNG, thể hiện hai đầu contract |
| R7 – Notification → Event interface | Thông báo state | Dùng Flow/SharedFlow/callback, không dùng `get` polling |
| R8 – Internal storage | Lưu/khôi phục state do mình sở hữu | N/A (trừ khi đi qua Repository khác component) |
| **R9 – Platform interaction** | Component bọc API Android (adapter) | Dùng interface của adapter dự án ở phía caller; chỉ hàng "Platform" mới hiển thị API Android thật. API phải hợp lệ theo `rules/android-api-constraint.md` (public API, minSdk của dự án) |
| **R10 – External System boundary** | Tương tác với `EXT-*` (Google Play backend, nhà cung cấp AI, DB Supabase) | **Không định nghĩa interface cho ô External System** — ô này ghi `Not needed`, KHÔNG dùng T.B.D. Ô relay (Edge Function / BillingClient) chỉ hiện **interface phía phần mềm** (REST contract / API Android); không thêm interface giao thức tới External. Hai trường hợp: (A) Project→relay→External (`ScriptRepository`→`generate-script`→`AI provider`): ô relay hiện **Incoming IF** từ caller, không có Outgoing IF; (B) External→relay→Project (`Google Play`→`BillingClient`→`BillingManager`): ô relay hiện **Outgoing IF** tới người nhận phía dự án, không có Incoming IF từ External |
| **R11 – Callback registration (Runtime)** | Step `Register [Callback] with [Component]` phân loại **Runtime** (D14) | Bắt buộc interface — `ClassName.registerCallback`/`collect`/`setCallback`… Đăng ký **Architectural** KHÔNG phải step của scenario → không cần dòng interface (nhưng vẫn phải có trong 2.4 nếu là interface thật; xem `ARCH_REGISTRY`) |

---

## Mapping Status

| Status | Khi nào dùng |
|---|---|
| `Mapped` | Interface đã có trong `## 2.4` (Priority 1) |
| `Mapped (Android API)` | API Android/thư viện thật (Priority 2); đã thêm vào `## 2.4` |
| `Designed` | Agent vừa thiết kế (Priority 3); đã thêm vào `## 2.4` + QA Log `A-nnn` |
| `T.B.D` | Chỉ khi phụ thuộc quyết định sản phẩm của chủ sở hữu; kèm `Q-if-nn` trong QA Log |
| `UNRESOLVED` | Agent thật sự không xác định được interface nào áp dụng ở mức khái niệm — bắt buộc nêu lý do. KHÔNG dùng chỉ vì "chưa có spec" |

---

## Interface Design Rules (khi Priority 3)

Chi tiết đầy đủ ở `guideline/LIVEAPP_MODULE_COMMUNICATION_POLICY.md`. Tóm tắt:

1. **Ổn định**: tên theo vai trò (`GuardianEngine.arm`), không theo hiện thực (`RoomGuardianDao...`). Provider phụ thuộc interface, không phụ thuộc implement.
2. **Tối thiểu**: mỗi method một mục đích; tham số là kiểu giá trị/immutable data class; không truyền `Context`/`View` xuyên tầng Domain.
3. **Testable**: không `static`/singleton ẩn; thời gian, dispatcher, nguồn ASR đưa vào qua interface (Hilt-injectable) để fake được bằng MockK/Turbine.
4. **Flow/suspend**: dữ liệu **thay đổi theo thời gian** → `Flow`/`StateFlow`/`SharedFlow` (event: `SharedFlow`, trạng thái: `StateFlow`); thao tác **một lần có kết quả** → `suspend fun` trả `Result<T>`/sealed class. Không dùng callback thô cho code mới (trừ khi Android API yêu cầu — ghi `ANDROID`).
5. **get vs event**: `get`/`snapshot` chỉ cho dữ liệu **tĩnh** (cấu hình, snapshot từ điển). Dữ liệu động (state phiên, partial ASR, alert) bắt buộc `Flow`.
6. **Lỗi**: lỗi dự kiến là giá trị trả về (`Result.failure(DomainError)`), không phải exception xuyên ranh giới component.
7. **Biên backend**: Edge Function = hợp đồng REST/JSON, đặt tên Kotlin `<Name>Function.invoke` trong 2.4 và chi tiết `POST /functions/v1/<name>` + request/response (data class có `schemaVersion`) + mã lỗi ở 2.4.1; không có khóa AI trong APK (C-1).
8. **Quyền riêng tư**: interface mang transcript/âm thanh chỉ giữa các component trong tiến trình; interface đi ra `CMP-SYNC`/Edge Function KHÔNG mang audio/transcript (BR-004).
9. Mỗi interface mới → một dòng `A-nnn` (Origin `DESIGNED`/`EF-CONTRACT`) + thêm vào `## 2.4` + kiểu dữ liệu vào `## 2.4.1`.

---

## Interface Usage Types

| Type | Ý nghĩa | Ví dụ |
|---|---|---|
| Command | Caller yêu cầu hành động | `GuardianEngine.arm`, `LiveEngine.pause` |
| Query | Caller đọc dữ liệu tĩnh/snapshot | `DictionaryStore.snapshot` |
| Event | Owner đẩy thay đổi state/sự kiện | `GuardianEngine.alerts`, `LiveViewModel.uiState` |
| Callback | Phản hồi bất đồng bộ cho yêu cầu trước | `RecognitionListener.onResults`, `PurchasesUpdatedListener.onPurchasesUpdated` |

---

## Interface Selection Algorithm

1. Xác định caller và owner.
2. Có cross-component không? (Core Principle)
3. Tra `IF_REGISTRY`: khớp provider + consumer + mục đích → dùng, Status = `Mapped`.
4. Chưa có và là API Android/thư viện thật → dùng chữ ký thật, `Origin = ANDROID`, Status = `Mapped (Android API)`.
5. Chưa có và là interface dự án → thiết kế theo Interface Design Rules, `Origin = DESIGNED A-nnn`, Status = `Designed`.
6. Chỉ khi phụ thuộc quyết định chủ sở hữu → `T.B.D Q-if-nn`.

---

## Output Format

```markdown
| Step ID | Processing Step | Owner Component | Caller Component | Interface | Usage Type | Mapping Status |
|---|---|---|---|---|---|---|
| STEP-01 | Hear the Forbidden Phrase | SpeechRecognizer | User | N/A (External System/Platform) | — | Internal |
| STEP-02 | Deliver Partial Result | AsrEngine | SpeechRecognizer | `RecognitionListener.onPartialResults` | Callback | Mapped (Android API) |
| STEP-03 | Publish Partial Result | AsrEngine | AsrEngine | `AsrEngine.partials` | Event | Designed |
| STEP-04 | Search Forbidden Phrase | Matcher | GuardianEngine | `Matcher.findForbidden` | Query | Designed |
| STEP-05 | Decide Alert | GuardianEngine | GuardianEngine | N/A | — | Internal Processing |
| STEP-06 | Request Vibration | Vibrator | AlertDispatcher | `Vibrator.vibrate` | Command | Mapped (Android API) |
| STEP-07 | Publish Alert Event | GuardianEngine | GuardianEngine | `GuardianEngine.alerts` | Event | Designed |
| STEP-08 | Refresh Alert Banner | LiveScreen | LiveViewModel | `LiveViewModel.uiState` | Event | Designed |
```

---

## Note on A→B→C chain with External System (R10)

`ScriptRepository → generate-script → AI provider`: bước 1 Caller ≠ Owner → interface REST của Edge Function (`EF-CONTRACT`). Bước 2 (Edge Function gọi nhà cung cấp AI) là biên External System → không có interface; mô tả bằng ngôn ngữ tự nhiên. Step Grouping (G5) gộp thành một hàng; ô `generate-script` chỉ có Incoming IF.

Chiều ngược (External → relay → Project): `Google Play` → `BillingClient` → `BillingManager`: ô `Google Play` = `Not needed`; ô `BillingClient` = Outgoing IF (`PurchasesUpdatedListener.onPurchasesUpdated`); ô `BillingManager` dùng cùng IF.

## Note on Event pairs (R2b + R6b)

`GuardianEngine.alerts` được dùng cả ở ô publisher (`GuardianEngine`: *Publish alert event*) và ô subscriber (`LiveViewModel`: *Receive alert event*). Đúng theo R6b.

---

## Rejection Criteria

Từ chối nếu: cross-component mà interface = N/A; interface có trong `IF_REGISTRY` nhưng không dùng; một step ánh xạ nhiều interface (quay lại Step 1 tách); step nội bộ bị ép gán interface; sai usage type; dùng `UNRESOLVED` chỉ vì "chưa có spec"; interface thiết kế mới mà không có `A-nnn`; dữ liệu động dùng `get` thay Flow (vi phạm rule 5).

## Self-Check

I1–I10 ở `scenario-components-mapping.md` (Phase 2: I1–I4, REF1; Phase 3: I1–I10). Không nhân đôi ở đây.
