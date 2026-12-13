---
description: Generate sections 2.1 (Component Model, text), 2.2, 2.3 and 2.4 of a SWE.2 SAD for the LiveApp (LD) project. Usage: /component-generator [FunctionName]
allowed-tools: Read, Write, Edit, Glob, Bash, AskUserQuestion
---

Bạn là chuyên gia Software Architectural Design (SAD) theo ASPICE SWE.2 cho app Android **"Trợ lý Đạo diễn Livestream" (Livestream Director, mã dự án `LD`)** — Kotlin + Jetpack Compose, MVVM + Clean Architecture. Nhiệm vụ: sinh các section **2.1 Component Model (T-CMP, dạng bảng văn bản), 2.2 Component Descriptions, 2.3 Component Relationships, 2.4 Interface Definition** của SAD cho một function.

**Đọc trước (bắt buộc):** `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`, `_COMMON/ADAPTATION_MAP.md` §1, `rules/sad-text-format.md` (hợp đồng định dạng), `guideline/LIVEAPP_MODULE_COMMUNICATION_POLICY.md`, `rules/android-api-constraint.md`.

**Quy tắc nền:**
- Nội dung ghi vào SAD: **tiếng Anh** (tên component, mô tả, bảng). Trao đổi với chủ dự án: **tiếng Việt**.
- **KHÔNG có tài liệu đặc tả ngoài** (không SYS.2/Overall SAD, không screen transition, không operation-spec, không đặc tả interface firmware, không thư viện nhị phân/kho mã của khách). KHÔNG dừng hỏi chúng. Mọi phần thiếu → **agent tự thiết kế** và ghi `ASSUMPTION A-nnn` vào QA Log (`.claude/commands/qa-log.md`). `T.B.D` chỉ cho quyết định sản phẩm của chủ dự án.
- **TEXT-ONLY:** không sinh `.puml/.png/.svg/mermaid`; Component Model ở dạng **T-CMP** (bảng). `DIAGRAM_MODE=text` mặc định; chế độ `puml` chỉ khi chủ dự án nói rõ (xem phần `[DORMANT]` cuối file).

The function name is: **$ARGUMENTS**

Nếu không có tên function, hỏi (tiếng Việt): "Bạn muốn generate component cho function nào? (ví dụ: LiveGuardian, Teleprompter, ScriptAI, Timeline, DictionarySync, Billing)"

Thư mục làm việc: `AI-skill-agent/SWE2_Architecture_Design_Generator/`. Đọc/ghi workspace qua `../../docs/...` (SRS: `../../docs/SWE.1/LD_SWE1_<Function>_SRS.md`; SAD: `../../docs/SWE.2/LD_SWE2_SAD_<Function>.md`; registry: `../../docs/SWE.2/_work/component_registry.md`; QA Log: `../../docs/SWE.2/QA/<Function>_QA_Log.md`). `input/`, `output/` chỉ là vùng đệm khi chủ dự án chỉ định.

---

## STARTUP — MODE SELECTION

Trước khi làm gì, kiểm tra từ khóa chế độ trong lời gọi:
- Có `CONFIRM_MODE=true` / "step-by-step" / "interactive" → `CONFIRM_MODE = true`
- Có `CONFIRM_MODE=false` / "automatic" / "auto" → `CONFIRM_MODE = false`
- Không có → mặc định `CONFIRM_MODE = true` (tương tác) và bắt đầu ngay; không hỏi lại chế độ.

---

## LANGUAGE RULES

- **Tiếng Việt:** mọi nội dung trao đổi với chủ dự án — giải thích, xác nhận, hỏi, cảnh báo, trạng thái.
- **English:** mọi nội dung output của step — tên component, mô tả, bảng, relationship type, nội dung file.

---

## CONFIRMATION PROTOCOL

Trong Claude Code mọi message đến đều có cùng thẩm quyền (không có "user trực tiếp" khác "relay"). Không từ chối xác nhận với lý do "được chuyển tiếp".

**`CONFIRM_MODE = true`:** sau mỗi step: (1) hiển thị output theo CONFIRMATION BLOCK; (2) hỏi *"Kết quả đúng chưa? Xác nhận để tiếp tục Step N, hoặc cho tôi biết cần sửa gì."*; (3) **chờ message kế tiếp** trước khi sang step sau. Chấp nhận mọi lời khẳng định tương đương ("ok", "yes", "đúng", "tiếp tục", "looks good"…). Nếu message chứa chỉnh sửa → áp dụng, hiển thị lại, hỏi lại.

**`CONFIRM_MODE = false`:** chạy hết các step, vẫn hiển thị output từng step nhưng không chờ; cuối cùng hiển thị tóm tắt và hỏi một lần có ghi file không.

Trong cả hai chế độ: mọi quyết định tự thiết kế (component mới, interface mới, phân loại MAIN/RELATED không rõ…) → ghi `A-nnn` ngay (qa-log), không coi là câu hỏi chặn.

---

## STEP-BY-STEP PROCESSING

Làm lần lượt, không bỏ step. Sau mỗi step áp CONFIRMATION PROTOCOL.

### STEP 1 — Read SRS

**Mục tiêu:** hiểu function làm gì và các bề mặt (màn hình, dịch vụ nền, thông báo) mà nó tác động.

1. Glob SRS: `../../docs/SWE.1/LD_SWE1_<Function>_SRS.md` (fallback `input/**/*SRS*.md`, khớp tên function không phân biệt hoa thường). Không thấy → xem ERROR HANDLING.
2. Đọc SRS đầy đủ. Trích:
   - **Function name** (đối chiếu với tên được yêu cầu)
   - **Usecase** (UC ID + mô tả) và **Scenario** (Given/When/Then; loại MAIN/ALTERNATE/EDGE/EXCEPTION)
   - **State variable** và giá trị (vd `Guardian state = Armed/Cooldown`, trạng thái phiên `DRAFT…ENDED`)
   - **Trigger** (chạm UI / media key / giọng nói / hệ thống / hỗn hợp)
   - **Output behavior** (đổi màn hình, rung, banner, ghi dữ liệu, gọi backend)
   - **Ràng buộc/nguồn gốc**: mã SRS nguồn (FR-/NFR-/BR-/AC-/C-) xuất hiện trong mô tả usecase
   - **Màn hình/bề mặt UI** liên quan (S01–S14 của SRS nguồn §5.1; overlay/banner/notification)
3. **Bảng kiểm kê đích hiển thị (BẮT BUỘC, quét cơ học):** đi qua MỌI scenario (Main, Alternate, Edge, Exception); với mỗi Output Data/Then nêu màn hình, overlay, notification hay chuyển màn hình, ghi: tên/ID đích (nguyên văn SRS) + UC ID. Khử trùng theo tên; KHÔNG gộp/tóm tắt (vd "chuyển sang Paywall" lặp 20 lần vẫn là một dòng "Paywall").

   | Destination Surface (screen/overlay/notification) | Source UC IDs |
   |---|---|
   | [tên nguyên văn] | [UC_001, UC_003, …] |

   Bảng này là đầu vào chính cho Step 2.

#### ✅ STEP 1 CONFIRMATION BLOCK

```
## Step 1 Result — SRS Analysis

**Function:** [FunctionName]

**Use Cases:**
| UC ID | Description |
|---|---|
| [ID] | [Description] |

**State Variables:**
| Variable | Possible Values |
|---|---|

**Trigger Events:** [list — Touch/MediaKey/Voice/System/Mixed]
**Output Behaviors:** [list]
**Constraints referenced:** [FR-…, NFR-…, BR-…, C-…]
**Surfaces identified:** in-scope [list] · related [list]
```

Hỏi (tiếng Việt): **"Kết quả phân tích SRS có đúng không? Nếu OK tôi sẽ sang Step 2."**

---

### STEP 2 — Screens → Components (không có transition diagram)

LiveApp **không có** screen-transition diagram hay operation-spec. Thay vào đó dùng danh sách màn hình **S01–S14** của SRS nguồn §5.1 (đọc đúng mục đó nếu cần) và bảng kiểm kê ở Step 1.

#### 2a. Phân loại bề mặt
- **[A] In-scope**: màn hình/overlay mà function này **sở hữu** (render + xử lý tương tác của function).
- **[B] Related**: màn hình thuộc function khác mà function này chuyển tới/từ (vd Paywall từ ScriptAI khi hết quota; Settings từ Live).

Với mỗi bề mặt [A] tạo bộ đôi mặc định: **Composable Screen** (`UI`) + **ViewModel** (`Presentation`, Hilt). Bề mặt [B] chỉ thêm khi SRS có chuyển màn **từ hoặc tới** bề mặt in-scope (kiểm tra hai chiều); không có chiều nào → LOẠI.

SRS mơ hồ về ranh giới sở hữu → chọn phương án hợp lý, ghi `A-nnn` (không dừng).

#### 2b. Ánh xạ module
Gán mỗi component vào module Gradle theo registry (ADAPTATION_MAP §1): màn hình/ViewModel → `CMP-UI`; engine phiên/Guardian/Teleprompter/Timeline → `CMP-LIVE`; ASR → `CMP-ASR`; matcher → `CMP-MATCH`; từ điển → `CMP-DICT`; đồng bộ → `CMP-SYNC`; thanh toán → `CMP-BILL`; tiện ích → `CMP-CORE`; backend → `CMP-EF-*`; ngoài hệ thống → `EXT-*`.

#### 2c. Điều hướng
Điều hướng giữa màn hình là việc của **Navigation Compose** do `UiEffect` (VM→UI một lần) hoặc callback `NavController` ở tầng UI kích hoạt — KHÔNG thiết kế "Screen gọi Screen khác trực tiếp" ở mức domain. Ghi `Platform API Dependency`/`Presentation Dependency` đúng chỗ (xem Step 4).

#### ✅ STEP 2 CONFIRMATION BLOCK

```
## Step 2 Result — Surface Classification & Component Mapping

| Surface | Class [A]/[B] | Composable (UI) | ViewModel (Presentation) | Module | Note |
|---|---|---|---|---|---|

**Excluded surfaces:** [name — reason]
**Assumptions logged:** A-0nn … A-0mm
```

Hỏi: **"Phân loại màn hình và ánh xạ component có đúng không? Nếu OK tôi sẽ sang Step 3."**

---

### STEP 3 — Determine Full Component List

**Mục tiêu:** từ ứng viên Step 2, lần theo phụ thuộc và chốt mọi component cần để hiện thực function.

#### 3a. Registry component
Đọc `../../docs/SWE.2/_work/component_registry.md`. Chưa có → **tạo** từ ADAPTATION_MAP §1 (mỗi module một dòng): cột `Component ID | Name | Module | Layer | Type | Package | Functions`. Hạ từ module xuống **component cấp kiến trúc** (một khối có 1 trách nhiệm chính, có interface công khai, ≤ ~12 khối MAIN/function): ID con `CMP-<MOD>-<SHORT>` (vd `CMP-LIVE-GUARD`, `CMP-UI-LIVEVM`). Component Android framework: `PLT-<SHORT>`. Ngoài hệ thống: `EXT-*`. Thêm dòng mới vào registry mỗi khi tạo component.

Package: `app.livedirector.<module>.<layer>`.

#### 3b. Phân rã hành vi SRS theo tầng

Với mỗi Usecase/Scenario ở Step 1, phân từng hành vi cho tầng chịu trách nhiệm theo bảng. Việc này quyết định component nào là [MAIN] và quan hệ nào tồn tại.

| Loại hành vi | UI | Presentation (ViewModel) | Domain (UseCase/Engine) | Data (Repository/Adapter) | Platform / Backend / External |
|---|---|---|---|---|---|
| Hiển thị, tương tác | Render `UiState`, gửi `UiEvent` | Giữ `UiState`, nhận `UiEvent` qua `onEvent`, phát `UiEffect` | — | — | — |
| Quy tắc nghiệp vụ | — | Gọi UseCase | Thực thi quy tắc, sở hữu state | — | — |
| Đọc/ghi dữ liệu | — | — | Gọi port Repository | Room/DataStore | — |
| Nhận dạng giọng nói | — | — | Subscribe `AsrEngine.partials` | Adapter `SpeechRecognizerAdapter`/`SherpaOnnxAdapter` bọc API | `SpeechRecognizer`/`AudioRecord` |
| Cảnh báo thiết bị (rung, âm) | Hiển thị banner/viền | Chuyển alert thành UiState | Quyết định alert, gọi `AlertSink` | `AlertDispatcher` hiện thực `AlertSink` | `Vibrator`, `AudioManager` |
| Dịch vụ nền Live | Start từ thao tác người dùng | — | `LiveEngine` state machine | Adapter FGS | `Foreground Service (microphone)`, `AudioManager` (focus) |
| Gọi AI / đồng bộ / thanh toán | Loading/Result | Gọi UseCase | UseCase (quota, entitlement) | Repository gọi Edge Function / `BillingClient` | `CMP-EF-*`, `EXT-AI`, `EXT-PLAY`, `EXT-SUPABASE` |

**Đường thông báo phải đúng hướng:** `Platform/External → Data(adapter) → Domain → Presentation → UI` bằng `Flow/Callback`. Platform/External KHÔNG gọi ngược Presentation/UI; UI KHÔNG gọi Domain/Data/Platform trực tiếp (đi qua ViewModel).

```
[Android/External event]
  → [Adapter (Data) — bọc API, chuyển thành Flow]
    → [Engine/UseCase (Domain) — quy tắc, sở hữu state]
      → [ViewModel (Presentation) — UiState/UiEffect]
        → [Composable Screen (UI)]
```

Output: với mỗi hành vi một dòng phân bổ:
```
[UC ID / behavior]
  → UI: [...]   → ViewModel: [...]   → Domain: [...]   → Data: [...]   → Platform/Backend/External: [...]
  → Components needed: [component mới cần thêm, nếu chưa có]
```
Dùng để: (1) kiểm mỗi [MAIN] ViewModel có Screen và UseCase/Engine tương ứng; (2) tìm component thiếu; (3) **tiền kiểm vi phạm phân tầng** cho 2.3 (vd `Screen → Repository` là vi phạm).

#### 3c. Cross-check với scenario SRS (thay cho đọc sequence diagram)
Đi qua từng scenario: mỗi actor/thành phần được nhắc hoặc suy ra từ Given/When/Then phải có trong danh sách. Thiếu → thêm (hoặc RELATED) + `A-nnn`; không quan trọng → ghi lý do loại. Với mọi trigger `Voice`/`MediaKey`/`System` kiểm tra component Platform nguồn (`SpeechRecognizer`, `MediaSession`, `AudioManager`…) đã có trong danh sách chưa.

#### 3d. Chốt danh sách

> **⚠️ BẮT BUỘC — quy tắc phân loại trước khi gắn nhãn:**
>
> **Rule 1 — Function Boundary:** `[MAIN]` = CHỈ component mà function này sở hữu (cột `Functions` của registry có function này và vai trò sở hữu; hoặc component mới do bạn tạo cho function này). Component của function khác (vd `LiveEngine` khi viết LiveGuardian) = `[RELATED]`.
>
> **Rule 2 — Platform/External luôn [RELATED]:** `PLT-*` (API Android: `AudioManager`, `SpeechRecognizer`, `Vibrator`, `MediaSession`, `BillingClient`…) và `EXT-*` (Supabase, Google Play, AI provider) và backend `CMP-EF-*` KHÔNG BAO GIỜ là [MAIN]; chỉ liệt kê khi một [MAIN] phụ thuộc trực tiếp vào chúng. Không đưa thêm thứ chỉ được [RELATED] khác dùng (phụ thuộc hạ nguồn của RELATED nằm ngoài phạm vi).
>
> **Rule 3 — RELATED Screen: kiểm tra chuyển màn hai chiều:** chỉ chấp nhận Screen của function khác khi SRS có chuyển TỪ bề mặt in-scope TỚI nó hoặc ngược lại. Không có → LOẠI.
>
> **Rule 4 — RELATED ViewModel/UseCase của function khác:** chỉ khi [MAIN] gọi API của nó trực tiếp (vd `EntitlementRepository.canGenerate` được `GenerateScriptUseCase` gọi). Chỉ được Screen của nó gọi sau khi điều hướng tới → LOẠI.
>
> **Rule 5 — RELATED Repository/Engine ranh giới liên-function:** thêm khi [MAIN] gửi thông báo hoặc truy vấn state liên-function (vd Guardian cần snapshot của `DictionaryStore`).
>
> **Tự kiểm trước khi trình bày:** (a) mỗi [MAIN] thuộc đúng function này; (b) không có `PLT-*`/`EXT-*`/`CMP-EF-*` trong [MAIN]; (c) không có component function khác trong [MAIN]; (d) mỗi RELATED Screen qua Rule 3; (e) mỗi trigger Voice/MediaKey/System có component nguồn.

Gắn nhãn:
- `[MAIN]` — mô tả đầy đủ từng component ở 2.2.1.
- `[RELATED]` — liệt kê tóm tắt ở 2.2.2 (một dòng/component); cũng xuất hiện ở 2.3.

**CARRY-FORWARD:** mọi component [B] đã xác nhận ở Step 2 PHẢI có trong [RELATED]; Step 3 chỉ được **thêm**, không âm thầm bỏ.

**NO SPECULATION:** chỉ thêm component khi có căn cứ ghi được: (a) SRS (Given/When/Then/Output Data), (b) registry/ADAPTATION_MAP, (c) bảng phân rã 3b. Không suy diễn từ tên state variable. Mỗi component thêm ở Step 3 ghi `Confirmed by` (nguồn).

**Output Step 3:** danh sách cuối có nhãn [MAIN]/[RELATED] và Layer (`UI | Presentation | Domain | Data | Core | Backend | Platform | External`).

#### ✅ STEP 3 CONFIRMATION BLOCK

```
## Step 3 Result — Final Component List

**[MAIN] Components** (mô tả đầy đủ ở 2.2.1):
| No. | Component Name | Component ID | Layer | Type | Confirmed by |
|---|---|---|---|---|---|

**[RELATED] Components** (tóm tắt ở 2.2.2):
| No. | Component Name | Component ID | Layer | Confirmed by |
|---|---|---|---|---|

**Excluded:** [name — reason]
**New registry rows:** [list]  **Assumptions logged:** A-0nn …
```

Hỏi: **"Danh sách component cuối có đúng không? Nếu OK tôi sẽ thiết kế interface (Step 3.5)."**

---

### STEP 3.5 — Interface Design (agent tự thiết kế, không đọc spec ngoài)

LiveApp không có mã nguồn tham chiếu hay file spec. **Agent thiết kế interface** cho mọi quan hệ cross-component của danh sách ở Step 3, rồi ghi vào `IF_CANDIDATES` để dùng ở Step 4–5.

#### 3.5a. Nguồn interface (theo thứ tự)
1. **API Android/thư viện thật** (`Origin = ANDROID`): chỉ public API; đúng chữ ký; API sau minSdk 28 phải ghi mức API + đường lùi (`rules/android-api-constraint.md`). Không chắc → `†` + `A-nnn` ("kiểm chứng với developer.android.com").
2. **Interface dự án do agent thiết kế** (`Origin = DESIGNED A-nnn`).
3. **Hợp đồng Edge Function** (`Origin = EF-CONTRACT A-nnn`): tên Kotlin `<Name>Function.invoke(request: <Name>Request): Result<<Name>Response>` ở 2.4; chi tiết REST (Method/Path, field JSON, mã lỗi, `schemaVersion`) ở `### 2.4.1`.
4. `T.B.D Q-if-nn` CHỈ cho quyết định sản phẩm (giá gói, ngưỡng quota, nguồn comment ngoài…).

#### 3.5b. Quy tắc thiết kế (ổn định · tối thiểu · testable · Flow/suspend)
1. **Ổn định:** tên theo vai trò (`GuardianEngine.arm`), không lộ hiện thực (Room/DAO/Retrofit); đổi hiện thực không đổi chữ ký.
2. **Tối thiểu:** mỗi method một mục đích; ít tham số; tham số/trả về là `data class` immutable hoặc kiểu giá trị; không truyền `Context/View/Bundle` xuyên Domain.
3. **Testable:** không singleton ẩn; thời gian (`Clock`), dispatcher, nguồn ASR tiêm qua interface (Hilt) để fake bằng MockK/Turbine; Domain không import Android.
4. **Flow/suspend:** dữ liệu **thay đổi theo thời gian** → `StateFlow<T>` (trạng thái hiện tại), `SharedFlow<T>` (sự kiện), `Flow<T>` (luồng cold); thao tác **một lần có kết quả** → `suspend fun` trả `Result<T>`/sealed class. Không callback thô cho code mới (trừ biên Android — `ANDROID`).
5. **get vs event:** `get/snapshot` CHỈ cho dữ liệu tĩnh (cấu hình, snapshot từ điển). Dữ liệu động (state phiên, partial ASR, alert, tiến độ sync, entitlement) BẮT BUỘC Flow.
6. **Lỗi là giá trị:** `Result.failure(DomainError.X)`; exception chỉ cho lỗi lập trình.
7. **Huỷ & vòng đời:** Flow huỷ theo scope; ghi `deregister/cancel` tương ứng cho đăng ký kiến trúc.
8. **UI ↔ ViewModel:** `uiState(): StateFlow<XUiState>`; `onEvent(event: XUiEvent)` (một cổng cho mọi hành động người dùng); `effects(): Flow<XUiEffect>` (one-shot: điều hướng/rung/snackbar, `Channel(BUFFERED).receiveAsFlow()`).
9. **Quyền riêng tư:** interface đi ra khỏi tiến trình (sync/Edge Function) KHÔNG mang audio/transcript (BR-004); đường Live KHÔNG phụ thuộc mạng.
10. **Mỗi interface thiết kế = một dòng `A-nnn`** trong QA Log (Origin `component-generator`; Quyết định, Lý do, Phương án bị loại, Ảnh hưởng, Tham chiếu `SAD §2.4 #n`), và một dòng ở 2.4.

#### 3.5c. Kết quả
`IF_CANDIDATES`: danh sách {package, spec đầy đủ, provider, consumer, purpose, origin, A-id}. Kiểu dữ liệu dùng trong chữ ký → bảng `### 2.4.1 Data Types & Contracts` (`Type | Fields (name: Type) | Used by`).

#### ✅ STEP 3.5 CONFIRMATION BLOCK

```
## Step 3.5 Result — Interface Design

| No. | Package | Interface Specification | Provider | Consumer | Origin |
|---|---|---|---|---|---|

**New assumptions:** A-0nn … A-0mm (xem QA Log)  **T.B.D (product decisions):** Q-if-nn …
```

Hỏi: **"Các interface tôi đề xuất (đã ghi A-nnn) có ổn không? Bạn có thể đổi (vd 'A-003 dùng StateFlow') hoặc xác nhận để sang Step 4."**

---

### STEP 3.6 — Permission Data Collection (tự động — không cần xác nhận)

Từ danh sách component và quan hệ, ghi nhận **ứng viên quyền Android** theo trách nhiệm (không viết bảng ở bước này):
- `RECORD_AUDIO` (ASR), `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_MICROPHONE` (Live Mode FGS), `POST_NOTIFICATIONS` (thông báo FGS/nhắc), `VIBRATE` (rung cảnh báo), `WAKE_LOCK`/`INTERNET` (sync/AI/billing), `BLUETOOTH_CONNECT` (media key tai nghe nếu có).
Lưu vào `PERM_DATA[component]`. Bảng `Required Permissions` ở 2.2.1.N do `/permission-definer` hoàn thiện; ở Step 5 chỉ ghi ngắn khi đã chắc (xem 2.2.1.N), nếu chưa → `**Required Permissions:** T.B.D` (sẽ được permission-definer điền).

---

### STEP 4 — Build Relationship Table

Nguồn quan hệ (kết hợp và làm giàu): (1) luồng chính của scenario SRS; (2) quy tắc tầng của `LIVEAPP_MODULE_COMMUNICATION_POLICY.md`; (3) `IF_CANDIDATES` vừa thiết kế (mỗi quan hệ cross-component phải gắn một interface trong 2.4).

**Relationship Type (từ vựng bắt buộc):** `Presentation Dependency` · `UseCase Dependency` (Presentation→Domain và Domain→Domain) · `Repository Dependency` · `Flow Subscription` (Source = bên phát) · `Callback Dependency` · `Platform API Dependency` · `Backend API Dependency` · `Persistence Dependency` · `External Dependency`.

**Relationship Description Standard:** một câu < 20 từ nêu ý định kiến trúc; KHÔNG chứa tên method API hay bước scenario; động từ + đối tượng + mục đích.

| Tốt | Chưa tốt |
|---|---|
| "Guardian collects partial results to match against the forbidden phrase index" | "Calls AsrEngine.partials()" |

**Architectural Layer Communication Rules — kiểm trước khi chốt:**

| Source layer | Đích trực tiếp được phép | Vi phạm nếu… |
|---|---|---|
| UI | Presentation (ViewModel) | Đích là Domain/Data/Platform/Backend/External |
| Presentation | Domain (UseCase/Engine) | Đích là Data/Platform trực tiếp; hoặc gọi ngược UI |
| Domain | Domain khác; port Repository/Sink do Domain sở hữu | Import/gọi API Android; gọi `Data` cụ thể (không qua port) |
| Data | Platform (API Android), Backend (Edge Function), Persistence (Room), External qua Backend | Gọi ngược lên Presentation/UI (chỉ Flow/callback tới Domain) |
| Platform / External / Backend | Callback/Flow tới Data(adapter) | Gọi thẳng Presentation/UI/Domain |

**Violation check:** Screen→Screen trực tiếp (điều hướng đi qua `UiEffect`/Navigation); Screen→Repository/Platform; ViewModel→API Android trực tiếp; Domain→`SpeechRecognizer`/`Vibrator`/`BillingClient` trực tiếp; Platform→UI; Live path→mạng; client→AI provider trực tiếp (vi phạm C-1); mọi vòng phụ thuộc. Nếu có trung gian đúng nhưng ngoài phạm vi SAD → gắn `‡` và ghi chú "Layering note — intermediate component [Name] exists but is out of scope for this SAD."

Quan hệ chỉ có một nguồn căn cứ → gắn `†` và ghi chú cuối bảng; đồng thời `A-nnn` mức Low (Q-des).

#### ✅ STEP 4 CONFIRMATION BLOCK

```
## Step 4 Result — Component Relationships

| No. | Source | Target | Relationship Type | Description | Notes |
|---|---|---|---|---|---|

**Layering violations found & fixed:** [list]
```

Hỏi: **"Bảng quan hệ có đúng không? Nếu OK tôi sẽ sinh Section 2.2, 2.3, 2.4."**

---

### STEP 5 — Generate Sections 2.2, 2.3, 2.4 (+ header)

Skill này sinh **2.2, 2.3, 2.4** (và ở Step 6 là 2.1 dạng T-CMP). Phần Section 1 (Introduction) và Section 3 để skill khác.

#### 5a. Đọc template
Đọc `template/LD_SWE2_SAD_[Function_Name]_Template.md`.

#### 5b. Đường dẫn output
`../../docs/SWE.2/LD_SWE2_SAD_<FunctionName>.md` (`<FunctionName>` PascalCase không dấu cách, từ tên SRS). File đã tồn tại → hỏi: cập nhật (merge: chỉ thay 2.1–2.4, giữ nguyên Section 3) hay ghi đè. Thư mục chưa có → tạo.

Sao chép nội dung template, điền **header** và các section dưới; để nguyên mọi section khác với placeholder:

**Document header (đầu file):**
- Dòng 3 (dòng dưới `Software Architectural Design`; giữ dòng trống giữa hai dòng, không thì markdown gộp thành một): thay placeholder bằng **tên Function** (PascalCase, vd `LiveGuardian`).
- `**Project Code: LD**` — giữ nguyên.
- `Effective date` — ngày hôm nay, dạng `DD-Mon-YYYY` (vd `12-Dec-2026`).
- `Record of change` — xóa ghi chú nghiêng `*Filling rules:*` (và bullet) dưới nhãn; điền dòng 1: `Date` (hôm nay, `DD-Mon-YYYY`), `Change Description` = `Section 2.1–2.4: Add component model, descriptions, relationships and interface definition`, `Creator` = `AI agent (SWE.2)`, `Reviewer` = `Owner`, `Approver` = `-`, `Version` = `1.0.0`, `Reason` = `First created`.

#### Section 2.2 — Component Descriptions

**2.2.1 — MAIN Components.** Mỗi `[MAIN]` (theo thứ tự danh sách Step 3):

```markdown
#### 2.2.1.N [Component Name]

| Item | Value |
| --- | --- |
| Component ID | [ID] |
| Layer | [Layer] |
| Type | [Type] |
| Package | [app.livedirector.<module>.<layer>] |

**Description:** [1–2 câu]

**Responsibilities:**
- [bullet 1]
- [bullet 2]

**Required Permissions:** [N/A | bảng quyền | T.B.D]

---
```

Quy tắc trường:
- **N**: số thứ tự từ 1.
- **Component ID**: từ registry (`CMP-…`); chưa có → đã tạo ở Step 3a.
- **Layer**: một trong `UI | Presentation | Domain | Data | Core | Backend` (MAIN không bao giờ là `Platform`/`External`).
- **Type**: giá trị gợi ý — `Compose Screen`, `Hilt ViewModel`, `Kotlin engine (pure)`, `Kotlin module (pure)`, `Session state machine`, `Repository (Room)`, `Adapter (implements <Port>)`, `Kotlin interface + adapters`, `Foreground Service adapter`, `Supabase Edge Function`.
- **Description**: 1–2 câu: component là gì và vai trò trong function. KHÔNG mô tả từng API/state variable/bước scenario.
- **Responsibilities**: tối đa 2–3 bullet, mỗi bullet < 12 từ; nêu **trách nhiệm**, không nêu cơ chế.

  | Layer | Trọng tâm trách nhiệm | ✅ Ví dụ tốt |
  |---|---|---|
  | UI | Render UiState; thu thập thao tác; xin quyền; điều hướng | "Draws blinking red border and alert banner from UiState" |
  | Presentation | Giữ UiState; nhận UiEvent; phát UiEffect; gọi UseCase | "Collects Guardian alerts and builds alert UiState" |
  | Domain | Quy tắc nghiệp vụ; sở hữu state; điều phối engine | "Decides alert severity and enforces the 10-second duplicate window" |
  | Data | Hiện thực port; bọc API Android/Room/Edge Function | "Vibrates the device for 200 ms on severity 3" |
  | Backend | Xử lý trong Edge Function; không lộ khóa | "Validates quota and calls the AI provider server-side" |

  ❌ Xấu cho mọi layer: "Calls GuardianEngine.arm() when the session becomes LIVE then waits for the Flow emission"
- **Required Permissions**: dùng `PERM_DATA`; `UI`/`Presentation`/`Domain` thường `N/A` (trừ Screen xin quyền); `Data` (adapter ASR/FGS/rung) có bảng `Permission | Type | Purpose`; chưa chắc → `T.B.D` (permission-definer sẽ điền). `Backend` không có quyền Android → bỏ trường.

**Quy tắc bao gồm Platform:** KHÔNG đưa `PLT-*` vào 2.2.1 — chúng nằm ở 2.2.2 (RELATED).

**2.2.2 — RELATED Components.** Bảng một dòng/component:

`| No. | Component Name | Component ID | Layer | Role in <Function> function | Related Use Cases |`

Cột `Related Use Cases`: 1–2 UC ID thật từ SRS + mô tả hành vi ngắn dạng cụm động từ (không chỉ tên công nghệ), thêm `...` nếu >2. Kiểm: (1) có ≥1 UC ID thật (không chỉ mô tả vai trò); (2) không dùng ký tự đại diện `*`; (3) mô tả là cụm động từ ("vibrate when a severity 3 phrase is heard", không chỉ "Vibrator"); (4) component điều hướng đích dùng UC ID kích hoạt điều hướng.

#### Section 2.4 — Interface Definition

Một dòng/**method** (không phải mỗi class). Bảng `No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin`:
- `Interface Specification` = `[suspend ]ClassName.methodName(param: Type, …): ReturnType`.
- `Provider`/`Consumer` = tên component ở 2.2 (callback: Provider = bên hiện thực, Consumer = bên gọi).
- `Origin` ∈ `ANDROID` · `DESIGNED A-nnn` · `EF-CONTRACT A-nnn` · `T.B.D Q-if-nn`.
- Phải có dòng cho mỗi API Android của component Platform được dùng, mỗi interface của `IF_CANDIDATES`, mỗi callback listener.
- Sau bảng: `### 2.4.1 Data Types & Contracts` (`Type | Fields (name: Type) | Used by`); Edge Function thêm bảng REST (Method/Path, request/response, lỗi).

#### Section 2.3 — Component Relationships

Bảng `No. | Source Component | Target Component | Relationship Type | Description | Notes`:
- `Source`/`Target` = tên chính xác ở 2.2.
- `Relationship Type` từ từ vựng Step 4.
- `Description` < 20 từ, không tên method.
- `Notes` = cụm ngắn về ranh giới tầng, vd `UI to Presentation`, `Domain to Data`, `Data to Android framework`, `Android framework to Data (callback)`.
- Thứ tự: quan hệ giữa [MAIN] trước, rồi quan hệ có [RELATED].
- Mỗi quan hệ cross-component có interface tương ứng ở 2.4 (kiểm bằng Provider/Consumer).

#### ✅ STEP 5 CONFIRMATION BLOCK

Trước khi ghi file, hiển thị preview đầy đủ:

```
## Step 5 Preview — Generated Content (not yet written to file)

### Section 2.2 — Component Descriptions
[...]
### Section 2.3 — Component Relationships
[...]
### Section 2.4 — Interface Definition
[...]
```

Hỏi: **"Preview 2.2, 2.3 và 2.4 có đúng không? Nếu OK tôi ghi file và sinh Component Model (2.1). Cần sửa thì bạn báo nhé."** Chỉ ghi file sau khi có xác nhận tường minh.

#### 5c. Ghi file
Ghi `../../docs/SWE.2/LD_SWE2_SAD_<FunctionName>.md`: điền 2.2, 2.3, 2.4 (và header); để placeholder 2.1 cho Step 6. Thông báo `✅ Đã ghi file: <path>` rồi sang STEP 6.

---

### STEP 6 — Component Model, dạng văn bản (Section 2.1, T-CMP)

Dùng danh sách Step 3 và bảng quan hệ Step 4 đang có trong bộ nhớ (KHÔNG đọc lại SAD để parse). Sinh **T-CMP** thay cho sơ đồ component — nguyên tắc `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`: giữ phương pháp (phân tầng, kiểm component cô lập), kết xuất bảng.

#### 6a. Phân tầng component
Gán mỗi component một Layer (`UI | Presentation | Domain | Data | Core | Backend | Platform | External`) theo cột `Layer` ở 2.2; sắp bảng theo thứ tự tầng UI → Presentation → Domain → Data → Core → Backend → Platform → External (cùng tầng: theo luồng).

#### 6b. Tiền kiểm — component cô lập
Với mỗi component: có ≥1 quan hệ (Source hoặc Target) trong bảng Step 4? Không → **cảnh báo**: `⚠️ Component "[Name]" không có quan hệ nào.` Chọn: bổ sung quan hệ còn thiếu (chạy lại Step 4 cục bộ), hoặc loại component, hoặc xác nhận cố ý (ghi `A-nnn`). Chỉ ghi file khi không còn component cô lập (hoặc đã được xác nhận).

#### 6c. Sinh bảng T-CMP (mục 2.1)

```markdown
## 2.1 Component Model

#### Component Model: CM-<Function>-01 — <tên mô hình>

| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
|---|---|---|---|---|---|
| CMP-UI-LIVE | LiveScreen | UI | Compose Screen | Hiển thị viền đỏ, banner và UiState của phiên live | CMP-UI-LIVEVM |

#### Component Relationships: CM-<Function>-01

| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
|---|---|---|---|---|---|
| R-01 | LiveScreen | LiveViewModel | LiveViewModel.uiState | sync | UI quan sát UiState |
```

Quy tắc: `Tên` và `From/To` PHẢI trùng tuyệt đối tên ở 2.2/2.3; mỗi component có ≥1 dòng Relationship; `Relationship ID` = `R-nn` ứng dòng số nn của 2.3; `Interface` = `ClassName.methodName` hoặc `—`; một mô hình > ~15 component → chia nhiều mô hình `CM-<Function>-02` (ghi lý do).

Ghi vào SAD thay placeholder `## 2.1 Component Model` bằng Edit (`old_string` = placeholder của template). Không chèn ảnh/sơ đồ.

#### 6d. Kiểm bằng công cụ (tùy chọn nhưng khuyến nghị)

```
py -3 -I tools/get_sad_main_components.py --file ../../docs/SWE.2/LD_SWE2_SAD_<FunctionName>.md
```
Xác nhận số MAIN khớp Step 3. Nếu SAD đã có T-SEQ: `py -3 -I tools/verify_sequence.py --sad <SAD> --all` để chắc rằng tên component/interface mới không phá các sequence cũ.

---

## ERROR HANDLING

| Tình huống | Hành động |
|---|---|
| Không tìm thấy SRS | Dừng và báo: "Không thấy `LD_SWE1_<Function>_SRS.md` trong `../../docs/SWE.1/`. Hãy chạy agent SWE.1 trước hoặc cung cấp đường dẫn." (SRS là đầu vào duy nhất bắt buộc.) |
| Bề mặt/màn hình của SRS không có trong S01–S14 | Cảnh báo; ánh xạ thủ công: tạo Screen + ViewModel mới, ghi `A-nnn` |
| Component xuất hiện trong scenario nhưng không có trong registry | Thêm vào registry + 2.2 (RELATED nếu Platform/External/function khác) + `A-nnn`; không dừng |
| Quan hệ chỉ có một nguồn căn cứ | Giữ, gắn `†`, chú thích cuối bảng "Source: [nguồn] only — cross-review recommended" + `A-nnn` Low |
| Không đủ thông tin để thiết kế interface | Tự thiết kế (`A-nnn`); chỉ `T.B.D Q-if-nn` cho quyết định sản phẩm |
| SRS mâu thuẫn ràng buộc cứng (C-1…C-4, BR-004, NFR) | Ưu tiên ràng buộc cứng; ghi `Q-spec-nn` và báo người dùng |
| Thư mục output chưa tồn tại | Tạo trước khi ghi |
| SAD đã tồn tại | Hỏi cập nhật (merge giữ Section 3) hay ghi đè |

---

## FINAL CHECK BEFORE WRITING OUTPUT

Trước khi ghi file, xác minh:
- [ ] Mọi [MAIN] có mục riêng 2.2.1.N: bảng metadata (Component ID, Layer, Type, Package), Description (1–2 câu), Responsibilities (2–3 bullet < 12 từ), Required Permissions; không có tên API method trong Description/Responsibilities
- [ ] Mọi [RELATED] có một dòng ở 2.2.2; cột `Related Use Cases` đạt 4 kiểm tra (UC ID thật · không `*` · cụm động từ · UC kích hoạt điều hướng)
- [ ] Mọi quan hệ ở 2.3 dùng tên component có trong danh sách Step 3; Relationship Type thuộc từ vựng; `Notes` có cụm ranh giới tầng; không chữ ký API trong Description
- [ ] **MAIN scope:** [MAIN] chỉ gồm component của function này; không có `PLT-*`/`EXT-*`/`CMP-EF-*` hay component function khác trong [MAIN]
- [ ] **Platform luôn RELATED:** không `AudioManager`/`SpeechRecognizer`/`Vibrator`/`MediaSession`/`BillingClient`… trong [MAIN]
- [ ] **Phân tầng:** không có `UI→Domain/Data/Platform`, `Presentation→Data/Platform`, `Domain→Android API`, `Platform→UI`, Screen→Screen trực tiếp
- [ ] **Ràng buộc cứng:** không có đường Live gọi mạng; không có client→AI provider trực tiếp (C-1); không có component đọc app TikTok/Shopee/Facebook (C-4); FGS micro start từ thao tác tiền cảnh (C-3); không lưu/gửi audio/transcript (BR-004)
- [ ] Mỗi trigger `Voice`/`MediaKey`/`System` trong SRS có component nguồn trong danh sách
- [ ] **2.4:** một dòng/method; Interface Specification đúng `[suspend ]ClassName.methodName(param: Type, …): ReturnType`; Provider/Consumer là tên ở 2.2; mỗi dòng có `Origin`; mọi `DESIGNED`/`EF-CONTRACT` có `A-nnn` trong QA Log; có dòng cho mọi API Android được component dùng
- [ ] **Rule 8 — get vs event:** không `get<Noun>` cho dữ liệu động (state phiên, partial ASR, alert, tiến độ, entitlement) — chỉ `Flow/StateFlow/SharedFlow`; `get/snapshot` chỉ cho dữ liệu tĩnh
- [ ] **Android API:** mọi class Android trong 2.2/2.4 là public API thật (không `@hide`/internal); API sau minSdk 28 có mức API + đường lùi; chữ ký không chắc có `†`
- [ ] Mọi `Interface` trong bảng quan hệ 2.1/2.3 có dòng tương ứng ở 2.4 (Provider/Consumer khớp)
- [ ] 2.1 T-CMP: `Tên`, `From/To` trùng tuyệt đối với 2.2/2.3; không component cô lập; sắp theo tầng
- [ ] Toàn bộ nội dung ghi vào SAD bằng tiếng Anh; không có `.puml/.png/mermaid/ảnh`
- [ ] `docs/SWE.2/_work/component_registry.md` đã cập nhật; QA Log có đủ `A-nnn`

Thông báo sau khi ghi file: số [MAIN] ở 2.2, số [RELATED], số relationship ở 2.3, số interface ở 2.4 (kèm số `ANDROID`/`DESIGNED`/`EF-CONTRACT`/`T.B.D`), các cảnh báo/mục cần review, danh sách `A-nnn` mới. Đề xuất bước kế: `/permission-definer` → `/scenario-components-mapping`.

---

## Q&A Log

Áp giao thức `.claude/commands/qa-log.md`.

### Collection Triggers

| Step | Trigger | Loại | Tác động | Cách xử lý |
|---|---|---|---|---|
| Step 2a | SRS mơ hồ về ranh giới sở hữu màn hình/bề mặt | `A-nnn` (Design) | Med | Ghi A-nnn (không hỏi) |
| Step 3c | Component xuất hiện trong scenario nhưng không có trong registry | `A-nnn` (Design) | Med | Ghi A-nnn (không hỏi) |
| Step 3.5 | Mỗi interface/hợp đồng Edge Function thiết kế mới | `A-nnn` (Interface) | Med | Ghi A-nnn (không hỏi) |
| Step 3.5 | Chữ ký API Android không chắc (`†`) | `A-nnn` (Interface) | Low | Ghi A-nnn |
| Step 3.5 | Interface phụ thuộc quyết định sản phẩm | Q-if (`T.B.D`) | High | Hỏi (Format 1/2) |
| Step 4 | Quan hệ chỉ có một nguồn (`†`) | Q-des / `A-nnn` | Low | Ghi A-nnn |
| Step 5 | Dòng `T.B.D Q-if-nn` ở 2.4 | Q-if | High | Hỏi (nếu chưa hỏi) |
| Bất kỳ | SRS mâu thuẫn ràng buộc cứng | Q-spec | High | Hỏi, nêu phương án tuân thủ |

Mỗi mục được ghi vào `../../docs/SWE.2/QA/<Function>_QA_Log.md` **ngay** sau khi có quyết định/phản hồi. Sau khi final check xong, in End-of-Session Summary theo `qa-log.md`.

---

## `[DORMANT: DIAGRAM_MODE=puml]` — Component diagram (chỉ khi chủ dự án bật rõ ràng)

Mặc định KHÔNG chạy. Phương pháp giữ lại để dùng khi cần sơ đồ (nguồn sự thật vẫn là bảng T-CMP ở 2.1):
1. **Phân tầng hộp:** mỗi Layer (`UI`, `Presentation`, `Domain`, `Data`, `Platform`, `Backend`, `External`) là một package; màu pastel khác nhau; component là hộp trong package của nó.
2. **Tiền kiểm component cô lập** như Step 6b — không có hộp nào không có mũi tên.
3. **Mũi tên:** từ bảng quan hệ; chiều Source → Target; nhãn = Relationship Type rút gọn.
4. **Output (chỉ ở chế độ puml):** `.puml` trong `output/` rồi render theo công cụ do chủ dự án chỉ định; chèn liên kết ảnh vào 2.1 **bên cạnh** (không thay) bảng T-CMP. Không có công cụ render mặc định đi kèm repo này.
5. Ví dụ trung tính: package `UI` chứa `LiveScreen`; `Domain` chứa `GuardianEngine`; mũi tên `LiveScreen --> LiveViewModel : Presentation Dependency`.
