Software Architectural Design

TimelinePlanner

**Project Code: LD**

| Version | 1.0.3 |
| --- | --- |
| Effective date | 21-Dec-2026 |

Record of change

| No | Date  | Version  | Change Description  | Reason  | Creator  | Reviewer  | Approver  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15-Dec-2026 | 1.0.0 | Section 1: Add introduction<br>Section 2: Add component model, component descriptions, relationships, interfaces and SWE.1 interface traceability<br>Section 3: Add scenario realization of 3 usecases, initialization, modes, concurrency and resources | First created | AI agent (SWE.2) | Owner | - |
| 2 | 16-Dec-2026 | 1.0.1 | Section 2: align with the shared decisions A-SP-28 and A-SP-38 (the control "Bắt đầu" of S08 sends the start action to PreLiveViewModel of F10 and follows its Navigate effect, and is shown in READY and PRECHECK; `copyItems` maps the product id of each milestone by pin code; the caller of `copyItems` is SessionDuplicator)<br>Section 3: add the collector of the start effects to the initialization; update the modes | Alignment with decisions A-SP-26..A-SP-42 | AI agent (SWE.2) | Owner | - |
| 3 | 17-Dec-2026 | 1.0.2 | Section 2: align with the shared decision A-SP-43 (S08 hosts the confirmation dialog of the start when the pre-check gate is BLOCKED: it handles the effect `OpenGateDialog`, calls `PreCheckPanel.renderGateDialog(sessionId, callback)` of F04 and sends `GateOverrideConfirmed` to F10 when the callback returns CONFIRMED; new rows 39 and 40 of 2.4, RELATED PreCheckPanel, relationships R-38 and R-39)<br>Section 3: the note of the effect collector in the initialization names the new effect | Alignment with decision A-SP-43 | AI agent (SWE.2) | Owner | - |
| 4 | 21-Dec-2026 | 1.0.3 | PROP-02 and review fixes<br>Section 1: design rules, boundary and references follow shared_ports v1.2<br>Section 2: the gate dialog of S08 is shown from `PreLiveUiState.gateDialog` and every outcome sends `GateDialogResult` (A-SP-63, row 41 of 2.4); the app start gate is awaited before the owner id or the plan is read (A-SP-51, row 42); the system operations on `timeline_items` are done by `UserTableDao` (A-SP-57); `FrameCatalog` is the only source of the block names; loading state and one new message key<br>Section 3: the initialization receives the first phase and list before it publishes the first ready state; failure branches in the write sequences; `Input States:` and outputs completed; modes and concurrency updated | PROP-02 (2026-12-21) and the review reports of 17-Dec-2026 | AI agent (SWE.2) | Owner | - |

# Table of Contents

- [1 Introduction](#1-introduction)
  - [1.1 Purpose](#11-purpose)
  - [1.2 Scope](#12-scope)
  - [1.3 Definitions, Acronyms, and Abbreviations](#13-definitions-acronyms-and-abbreviations)
  - [1.4 References](#14-references)
  - [1.5 Overview](#15-overview)
- [2 Static Architecture](#2-static-architecture)
  - [2.1 Component Model](#21-component-model)
  - [2.2 Component Descriptions](#22-component-descriptions)
    - [2.2.1 MAIN Components](#221-main-components)
    - [2.2.2 RELATED Components](#222-related-components)
  - [2.3 Component Relationships](#23-component-relationships)
  - [2.4 Interface Definition](#24-interface-definition)
    - [2.4.1 Data Types & Contracts](#241-data-types--contracts)
    - [2.4.2 SWE.1 Interface Traceability](#242-swe1-interface-traceability)
- [3 Dynamic Architecture](#3-dynamic-architecture)
  - [3.1 Scenario Realization](#31-scenario-realization)
    - [3.1.1 Initialization](#311-initialization)
    - [3.1.2 TimelinePlan – Create and Edit Milestones](#312-timelineplan--create-and-edit-milestones)
    - [3.1.3 TimelinePlan – Apply a Template Frame](#313-timelineplan--apply-a-template-frame)
    - [3.1.4 TimelinePlan – Define a Repeat Milestone](#314-timelineplan--define-a-repeat-milestone)
  - [3.2 Software Modes](#32-software-modes)
  - [3.3 Concurrency Model](#33-concurrency-model)
  - [3.4 Resource Usage](#34-resource-usage)

# 1 Introduction
This document is the Software Architectural Design (SWE.2) of function F06 TimelinePlanner of the Livestream Director app (project code LD). It turns the SWE.1 requirements of the function into components, interfaces and scenario sequences. Structures are shown as tables (T-CMP, T-SEQ); no diagram images are used.

## 1.1 Purpose
This SAD defines the software architecture of TimelinePlanner: the components, their responsibilities, relationships and interfaces, and the dynamic realization of the 3 usecases and 19 scenarios of its SRS. TimelinePlanner lets the user plan the director timeline of a session on screen S08 before going live: add, edit and delete milestones, apply a template frame in one tap, and define a repeat milestone for a mandatory phrase. The function works fully on the device and needs no network. It does not play milestones; playing them during Live Mode belongs to LiveDirectorClock (F09).

Design rules that govern the implementation:
- The timeline is edited only while the session phase is DRAFT or READY; from PRECHECK on it is read-only.
- The control "Bắt đầu" of S08 is shown while the phase is READY or PRECHECK. It sends the start action to F10, follows the navigation effect and shows the confirmation dialog of F04 while the state `gateDialog` of F10 is set; every way out of the dialog is sent back to F10; TimelinePlanner never changes the session phase (A-SP-28, A-SP-43, A-SP-63, A-F06-145, A-F06-200).
- Every change is written to the local database at the moment of the user action (offline-first); a sync request follows a successful write. A failed write keeps the open form and is reported to the user (A-F06-204).
- The owner id and the plan are read only after `AppStartGate.await()` returned (A-SP-51, A-F06-201).
- The business reads and writes of `timeline_items` go through TimelineRepository. The system operations on the table (change of owner, marking synced, applying remote rows, deleting by owner) are done by `UserTableDao` of F01; the table spec is `sync = true` with the four standard columns (A-SP-57, A-F06-202).
- The hard constraints C-1..C-4 and BR-004 are not touched: the function calls no AI service, takes no payment, uses no microphone or audio and reads no data of other apps.
- The timeline only plans and reminds; the app states nothing about the legal status of the live session (BR-005).
- The SRS has no NFR-PERF requirement for this function; the 1-second limit of the acceptance criteria is used as the test parameter (see section 3.4).

## 1.2 Scope
The SAD covers FR-TML-001 (add, edit and delete milestones, ordered list), FR-TML-002 (template frame applied in one tap and scaled to the planned duration) and FR-TML-003 (repeat milestone every N minutes for a mandatory phrase, default 15 minutes for TPBVSK), realized by the usecases LD_TimelinePlan_UC_001, LD_TimelinePlan_UC_002 and LD_TimelinePlan_UC_003. The target modules are `ui` and `core`; the screen is S08 (route `timeline`).

Components in scope (MAIN): TimelineScreen, TimelineViewModel, TimelineEditor, TemplateFramePlanner, RepeatMilestoneService, TimelineRepository and TimelineDao. TimelineRepository is the owner of the shared port SP-11.

Boundary with other functions and systems:
- SessionSetup (F02) owns sessions, products and script blocks; TimelinePlanner reads them through SessionRepository, ProductRepository and ScriptRepository (SP-03).
- TextMatcher (F05) and DictionarySync (F12) own the effective rules and the dictionary; TimelinePlanner reads the mandatory phrase through EffectiveRulesResolver and DictionaryStore (SP-06, SP-07).
- AccountPrivacy (F01) owns the owner id and the sync; TimelinePlanner reads the owner id and requests a sync (SP-14). BillingEntitlement (F13) owns the plan of the owner, which TimelinePlanner reads through EntitlementRepository (SP-13) to build the rules query. Time and dispatchers come from the core services (SP-18) and the app start gate from `AppStartGate` of the core (SP-29).
- LiveDirectorClock (F09) reads the milestones of the session when the session enters LIVE (SP-11); it is never called by TimelinePlanner. SessionSetup (F02) copies the milestones through `TimelineRepository.copyItems` when it duplicates a session; the repository maps the product id of each milestone to the product with the same pin code of the new session (A-SP-38, A-F06-146).
- LiveSessionLifecycle (F10) owns the start flow of the session. The button "Bắt đầu" of S08 sends `PreLiveUiEvent.StartRequested(sessionId)` to `PreLiveViewModel.onEvent` and the screen follows the effect `Navigate("prelive", sessionId)` through `AppNavHost.navigate`. When the pre-check gate returns BLOCKED, F10 sets `PreLiveUiState.gateDialog`; while it is set the screen shows the confirmation dialog of F04 with `PreCheckPanel.renderGateDialog(sessionId, callback)` (SP-27), and every way out of the dialog sends `PreLiveUiEvent.GateDialogResult(sessionId, result)`: CONFIRMED makes F10 ask the gate again with the override, CANCELLED clears the dialog and busy and the session stays READY (A-SP-43, A-SP-63, A-F06-200). The gate, the record of the override and the change READY to PRECHECK belong to F04 and F10 (A-SP-28). The SRS of this function has no scenario for the button, so section 3 shows only the collectors of the start flow in the initialization; the BLOCKED branch itself is realized in the scenarios of F04 and F10.
- No Edge Function, no Supabase call, no Google Play and no AI provider is used. No Android framework API with a permission is used; the Compose, ViewModel, Room and Flow libraries are the only platform dependencies.

## 1.3 Definitions, Acronyms, and Abbreviations

| No | Term / Acronym | Definition |
| --- | --- | --- |
| 1 | Timeline | The list of milestones of one session, shown in ascending order of time on S08 |
| 2 | Milestone | One row of `timeline_items`: time (seconds from the start), action type, content, related product, sound on/off (FR-TML-001) |
| 3 | Repeat milestone | A milestone whose repeat interval is not empty; it reminds a mandatory phrase every N minutes (FR-TML-003) |
| 4 | Template frame | The default set of milestones of a session type, defined as percentages of the planned duration (FR-TML-002, BR-002) |
| 5 | Scaling | Conversion of the percentages of a frame to seconds by the planned duration, rounded to the nearest second |
| 6 | Planned duration | `planned_minutes` of the session: 30, 60, 90, 120 or custom 10 to 240 minutes (FR-SES-001) |
| 7 | Pre-Live | Session phases DRAFT and READY, in which the timeline can be edited |
| 8 | TPBVSK | Thực phẩm bảo vệ sức khỏe (health supplement); its products need the mandatory phrase of BR-008 |
| 9 | UiState / UiEvent / UiEffect | State exposed by the ViewModel as StateFlow / user action sent to the ViewModel by `onEvent` / one-shot effect delivered through `Channel(BUFFERED).receiveAsFlow()` |
| 10 | Soft delete | A row is marked deleted with `deleted_at` and kept for the sync instead of being removed |
| 11 | Single-flight | At most one write command runs at a time; a write event that arrives meanwhile is dropped |
| 12 | SP-nn | Shared port nn of `shared_ports.md`: an interface that crosses a function boundary, with a frozen signature |
| 13 | T-CMP / T-SEQ | Text component model tables of section 2.1 / text sequence tables of section 3.1 |
| 14 | Main-safe | A suspend function that can be called from the Main dispatcher because it moves blocking work to another dispatcher itself |

## 1.4 References

| # | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | Source requirements (FR-TML-001..003, BR-002, BR-008, BR-005) |
| 2 | LD_SWE1_TimelinePlanner_SRS.md | 0.1 | SWE.1 requirements of this function: 3 usecases, 19 scenarios |
| 3 | TimelinePlanner_QA.md (SWE.1 QA of the function) | - | SWE.1 assumptions and open questions, cited in this SAD as SRS Q1..Q16 |
| 4 | shared_ports.md | v1.2 | Shared interfaces SP-01..SP-31 with frozen signatures and shared data types |
| 5 | component_registry.md | - | Registry of component IDs, layers, packages and modules |
| 6 | TimelinePlanner_QA_Log.md | - | SWE.2 assumptions (A-F06-nnn) and open questions of this SAD |
| 7 | Android Developers: Room persistence library | - | Room DAO, transactions, Flow return type |
| 8 | Android Developers: ViewModel and StateFlow | - | ViewModel scope, StateFlow, one-shot effects |
| 9 | Android Developers: Kotlin coroutines on Android | - | Dispatchers, main-safe suspend functions |

## 1.5 Overview
Section 2 gives the static architecture: the component model as T-CMP tables (2.1), the component descriptions (2.2), the relationships (2.3), the interfaces (2.4), the data types (2.4.1) and the traceability to the SWE.1 interfaces (2.4.2). All interfaces were designed by the agent; each designed interface is recorded as an ASSUMPTION `A-F06-nnn` in `docs/SWE.2/QA/TimelinePlanner_QA_Log.md`, and the shared ports carry the `A-SP-nn` of the shared ports log.

Section 3 gives the dynamic architecture: for the initialization and for each of the 19 scenarios of the 3 usecases a Scenario-Components matrix followed by its T-SEQ sequence (3.1), then the software modes (3.2), the concurrency model (3.3) and the resource usage (3.4).

# 2 Static Architecture
## 2.1 Component Model

#### Component Model: CM-TimelinePlanner-01 — Timeline planning on screen S08

| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
| --- | --- | --- | --- | --- | --- |
| CMP-UI-TIMELINE | TimelineScreen | UI | Compose Screen | Hiển thị danh sách mốc, biểu mẫu mốc, biểu mẫu mốc lặp và nút "Bắt đầu" của màn S08; khi gateDialog của F10 được đặt thì hiện hộp xác nhận bắt đầu của F04 và gửi mọi kết quả của hộp về F10 | CMP-UI-TIMELINEVM, CMP-UI-PRELIVEVM, CMP-UI-NAV, CMP-UI-PRECHECK |
| CMP-UI-TIMELINEVM | TimelineViewModel | Presentation | Hilt ViewModel | Giữ UiState của S08 (gồm cờ hiện nút "Bắt đầu" theo pha) và đổi UiEvent thành lệnh cho use case | CMP-UI-TML-EDIT, CMP-UI-TML-FRAME, CMP-UI-TML-REPEAT, CMP-CORE-TML, CMP-CORE-SESS, CMP-CORE-DISP |
| CMP-UI-TML-EDIT | TimelineEditor | Domain | Kotlin use case (pure) | Kiểm tra hợp lệ rồi lưu, xóa, đổi âm báo của một mốc | CMP-CORE-SESS, CMP-CORE-PRODUCT, CMP-CORE-TML |
| CMP-UI-TML-FRAME | TemplateFramePlanner | Domain | Kotlin use case (pure) | Tính khung mẫu theo loại phiên và thời lượng, thay các mốc không lặp | CMP-CORE-SESS, CMP-CORE-PRODUCT, CMP-CORE-SCRIPT, CMP-DICT, CMP-BILL-ENT, CMP-MATCH-RULES, CMP-CORE-TML, CMP-CORE-DISP, CMP-CORE-ASG |
| CMP-UI-TML-REPEAT | RepeatMilestoneService | Domain | Kotlin use case (pure) | Lấy câu bắt buộc và mặc định 15 phút, kiểm tra và lưu mốc lặp | CMP-CORE-SESS, CMP-CORE-PRODUCT, CMP-DICT, CMP-BILL-ENT, CMP-MATCH-RULES, CMP-CORE-TML, CMP-CORE-ASG |
| CMP-CORE-TML | TimelineRepository | Data | Repository (Room) | Ghi cục bộ trước, phát danh sách mốc dạng Flow, sao chép mốc cho F02 (ánh xạ sản phẩm theo mã ghim), yêu cầu đồng bộ sau khi ghi | CMP-CORE-TML-DAO, CMP-CORE-PRODUCT, CMP-CORE-AUTH, CMP-CORE-TIME, CMP-SYNC-ENGINE, CMP-CORE-DISP, CMP-CORE-ASG |
| CMP-CORE-TML-DAO | TimelineDao | Data | Room DAO | Đọc, theo dõi và ghi các dòng timeline_items của phiên | — |
| CMP-CORE-SESS | SessionRepository | Data | Repository (Room) | Cung cấp thời lượng, loại phiên, ngành hàng và pha của phiên | — |
| CMP-CORE-PRODUCT | ProductRepository | Data | Repository (Room) | Cung cấp danh sách sản phẩm của phiên | — |
| CMP-CORE-SCRIPT | ScriptRepository | Data | Repository (Room) | Cung cấp các khối kịch bản (đếm khối kiến thức) | — |
| CMP-DICT | DictionaryStore | Data | Repository (Room) | Cung cấp snapshot từ điển đang hiệu lực | — |
| CMP-MATCH-RULES | EffectiveRulesResolver | Domain | Kotlin component (pure) | Hợp nhất luật hiệu lực của phiên, gồm câu bắt buộc | — |
| CMP-BILL-ENT | EntitlementRepository | Data | Repository (cache + Supabase) | Cung cấp gói (Free/Pro) của chủ phiên để dựng truy vấn luật | — |
| CMP-CORE-AUTH | AuthRepository | Data | Repository (Supabase Auth) | Cung cấp owner id (user hoặc guest) cho mọi bản ghi cục bộ | — |
| CMP-SYNC-ENGINE | SyncEngine | Data | Sync manager | Nhận yêu cầu đồng bộ sau khi ghi cục bộ | — |
| CMP-CORE-TIME | TimeSource | Core | Kotlin interface | Cung cấp thời gian hiện tại cho updated_at và deleted_at | — |
| CMP-CORE-DISP | AppDispatchers | Core | Kotlin object | Cung cấp các dispatcher main, io, default | — |
| CMP-CORE-ASG | AppStartGate | Core | Singleton (ready flow, await) | Cho biết khi owner id và gói đã nạp xong lúc khởi động (SP-29) | — |
| CMP-LIVE-CLOCK | DirectorClock | Domain | Kotlin engine | Đọc các mốc của phiên khi vào LIVE (F09) | CMP-CORE-TML |
| CMP-UI-SES-DUP | SessionDuplicator | Domain | Kotlin use case (pure) | Nhân bản phiên (F02): sao chép sản phẩm, kịch bản rồi nhờ sao chép mốc | CMP-CORE-TML |
| CMP-UI-PRELIVEVM | PreLiveViewModel | Presentation | Hilt ViewModel | Nhận việc "Bắt đầu" và kết quả hộp xác nhận từ S08 (F10), giữ gateDialog và busy trong UiState, phát effect điều hướng sang S09 | — |
| CMP-UI-NAV | AppNavHost | UI | Compose NavHost | Thực hiện effect Navigate của S08 sau khi bắt đầu | — |
| CMP-UI-PRECHECK | PreCheckPanel | UI | Compose Composable | Vẽ hộp xác nhận bắt đầu khi S08 gọi renderGateDialog và trả CONFIRMED hoặc CANCELLED qua callback (F04, SP-27) | CMP-UI-TIMELINE |

#### Component Relationships: CM-TimelinePlanner-01

| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| R-01 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent | sync | UI gửi mọi thao tác của người dùng dưới dạng UiEvent |
| R-02 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState, TimelineViewModel.effects | event | StateFlow đẩy UiState và Channel đẩy effect về UI |
| R-03 | TimelineViewModel | TimelineEditor | TimelineEditor.save | sync | Thêm, sửa, xóa mốc và đổi âm báo |
| R-04 | TimelineViewModel | TemplateFramePlanner | TemplateFramePlanner.apply | sync | Áp dụng khung mẫu |
| R-05 | TimelineViewModel | RepeatMilestoneService | RepeatMilestoneService.save | sync | Mở biểu mẫu mốc lặp và lưu mốc lặp |
| R-06 | SessionRepository | TimelineViewModel | SessionRepository.observePhase | event | Flow pha phiên để khóa sửa ngoài DRAFT và READY |
| R-07 | TimelineRepository | TimelineViewModel | TimelineRepository.observe | event | Flow danh sách mốc, ViewModel là collector |
| R-08 | TimelineEditor | SessionRepository | SessionRepository.config | sync | Đọc thời lượng dự kiến và loại phiên |
| R-09 | TimelineEditor | ProductRepository | ProductRepository.products | sync | Đọc sản phẩm để dựng lựa chọn của biểu mẫu |
| R-10 | TimelineEditor | TimelineRepository | TimelineRepository.upsert | sync | Đọc mốc hiện có và ghi mốc |
| R-11 | TemplateFramePlanner | SessionRepository | SessionRepository.config | sync | Đọc loại phiên và thời lượng |
| R-12 | TemplateFramePlanner | ProductRepository | ProductRepository.products | sync | Đọc sản phẩm để chia khối Body |
| R-13 | TemplateFramePlanner | ScriptRepository | ScriptRepository.blocks | sync | Đếm khối kiến thức của kịch bản |
| R-14 | TemplateFramePlanner | DictionaryStore | DictionaryStore.snapshot | sync | Lấy snapshot để tìm câu bắt buộc TPBVSK |
| R-15 | TemplateFramePlanner | EffectiveRulesResolver | EffectiveRulesResolver.resolve | sync | Dựng luật hiệu lực của phiên |
| R-16 | TemplateFramePlanner | TimelineRepository | TimelineRepository.replaceNonRepeat | sync | Thay các mốc không lặp bằng khung mẫu |
| R-17 | RepeatMilestoneService | SessionRepository | SessionRepository.config | sync | Đọc thời lượng, ngành hàng và loại phiên |
| R-18 | RepeatMilestoneService | ProductRepository | ProductRepository.products | sync | Biết phiên có sản phẩm TPBVSK hay không |
| R-19 | RepeatMilestoneService | DictionaryStore | DictionaryStore.snapshot | sync | Lấy snapshot để tìm câu bắt buộc |
| R-20 | RepeatMilestoneService | EffectiveRulesResolver | EffectiveRulesResolver.resolve | sync | Dựng luật hiệu lực của phiên |
| R-21 | RepeatMilestoneService | TimelineRepository | TimelineRepository.upsert | sync | Đọc mốc hiện có và ghi mốc lặp |
| R-22 | TimelineRepository | TimelineDao | TimelineDao.upsert | sync | Ghi và đọc bảng timeline_items |
| R-23 | TimelineDao | TimelineRepository | TimelineDao.observe | event | Room phát lại danh sách khi bảng đổi |
| R-24 | TimelineRepository | AuthRepository | AuthRepository.ownerId | sync | Đọc owner id để đóng dấu bản ghi |
| R-25 | TimelineRepository | TimeSource | TimeSource.nowMs | sync | Đọc thời gian cho updated_at và deleted_at |
| R-26 | TimelineRepository | SyncEngine | SyncEngine.requestSync | async | Yêu cầu đồng bộ sau mỗi lần ghi, qua interface SyncRequester của core (A-SP-14) |
| R-27 | TimelineRepository | AppDispatchers | AppDispatchers.io | sync | Chọn dispatcher IO cho việc Room |
| R-28 | TimelineViewModel | AppDispatchers | AppDispatchers.main | sync | Chọn dispatcher Main cho việc của ViewModel |
| R-29 | TemplateFramePlanner | AppDispatchers | AppDispatchers.default | sync | Chọn dispatcher Default cho phép tính khung |
| R-30 | DirectorClock | TimelineRepository | TimelineRepository.items | sync | F09 đọc các mốc khi phiên vào LIVE |
| R-31 | TemplateFramePlanner | EntitlementRepository | EntitlementRepository.current | sync | Đọc gói của chủ phiên cho RulesQuery.plan |
| R-32 | RepeatMilestoneService | EntitlementRepository | EntitlementRepository.current | sync | Đọc gói của chủ phiên cho RulesQuery.plan |
| R-33 | SessionDuplicator | TimelineRepository | TimelineRepository.copyItems | sync | F02 nhờ sao chép các mốc khi nhân bản phiên |
| R-34 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.onEvent | sync | Nút "Bắt đầu" gửi StartRequested(sessionId) cho F10 (A-SP-28); mọi lối ra của hộp xác nhận gửi GateDialogResult(sessionId, result) (A-SP-63) |
| R-35 | PreLiveViewModel | TimelineScreen | PreLiveViewModel.effects, PreLiveViewModel.uiState | event | F10 phát effect Navigate("prelive", sessionId) và đưa gateDialog, busy trong UiState về S08 (A-SP-63) |
| R-36 | TimelineScreen | AppNavHost | AppNavHost.navigate | sync | S08 nhờ AppNavHost thực hiện effect Navigate |
| R-37 | TimelineRepository | ProductRepository | ProductRepository.products | sync | Đọc sản phẩm của phiên nguồn và phiên đích để ánh xạ productId theo mã ghim khi sao chép mốc (A-SP-38) |
| R-38 | TimelineScreen | PreCheckPanel | PreCheckPanel.renderGateDialog | sync | Khi gateDialog trong UiState của F10 được đặt, S08 gọi Composable của hộp xác nhận bắt đầu của F04 (A-SP-43, A-SP-63) |
| R-39 | PreCheckPanel | TimelineScreen | GateDialogCallback.onResult | sync | Hộp trả CONFIRMED hoặc CANCELLED cho S08 qua callback do S08 cài đặt (A-SP-43) |
| R-40 | TimelineRepository | AppStartGate | AppStartGate.await | sync | Chờ khởi động sẵn sàng trước khi đóng dấu owner id (A-SP-51) |
| R-41 | TemplateFramePlanner | AppStartGate | AppStartGate.await | sync | Chờ khởi động sẵn sàng trước khi đọc gói (A-SP-51) |
| R-42 | RepeatMilestoneService | AppStartGate | AppStartGate.await | sync | Chờ khởi động sẵn sàng trước khi đọc gói (A-SP-51) |

## 2.2 Component Descriptions

### 2.2.1 MAIN Components

---

#### 2.2.1.1 TimelineScreen

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-TIMELINE |
| Layer | UI |
| Type | Compose Screen |
| Package | app.livedirector.ui.timeline |

**Description:** The Timeline screen S08 (route `timeline`) of a session in Pre-Live. It renders the milestone list, the milestone form and the repeat milestone form from the UiState. It also shows the control "Bắt đầu" of the session while the phase is READY or PRECHECK, sends the start action to PreLiveViewModel of F10 and follows the Navigate effect to S09 through AppNavHost (A-SP-28). While `PreLiveUiState.gateDialog` of F10 is set (the pre-check gate returned BLOCKED), it shows the confirmation dialog of F04 with `PreCheckPanel.renderGateDialog(sessionId, callback)`; the callback is implemented by the screen and every way out of the dialog (continue, back, dismiss) sends `PreLiveUiEvent.GateDialogResult(sessionId, result)` to F10. The dialog comes from the state, so a rotation draws it again. The start control is disabled while `PreLiveUiState.busy` is true (A-SP-43, A-SP-63, A-F06-200). Back with an open form sends `DismissForm` and stays on S08 (A-F06-207).

**Responsibilities:**
- Renders milestone rows and both forms from UiState
- Sends every user action to the ViewModel as UiEvent
- Shows one-shot messages from UiEffect
- Shows the control "Bắt đầu" when the UiState says so, sends `PreLiveUiEvent.StartRequested(sessionId)` to F10 and performs the Navigate effect
- Shows the confirmation dialog of F04 while `gateDialog` of F10 is set and sends `GateDialogResult(sessionId, result)` to F10 for every way out of it

**Required Permissions:** N/A

---

#### 2.2.1.2 TimelineViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-TIMELINEVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.timeline |

**Description:** Holds the UiState of S08. It turns UiEvents into calls of the Domain use cases, parses the typed time, keeps the form errors, locks editing outside DRAFT and READY and tells the screen when the control "Bắt đầu" is shown (READY and PRECHECK). The first UiState is a loading state; the first ready state is published only after the first phase and the first milestone list have arrived (A-F06-203). The parser of the typed time never throws; a failed write keeps the open form and sends a message (A-F06-204, A-F06-205).

**Responsibilities:**
- Parses form input and starts one write command at a time
- Builds the rows and the form state of UiState
- Locks editing when the session phase is not DRAFT or READY
- Sets `startVisible` while the session phase is READY or PRECHECK

**Required Permissions:** N/A

---

#### 2.2.1.3 TimelineEditor

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-TML-EDIT |
| Layer | Domain |
| Type | Kotlin use case (pure, no Android dependency) |
| Package | app.livedirector.ui.timeline.domain |

**Description:** Validates one milestone and stores, deletes or changes it through the repository. It also provides the context of the form: planned duration, action types of the session type and the product choices. It lives in module `ui` because `core` cannot reach the dictionary and the rules (A-F06-119). The action types are the block names of the session type in `FrameCatalog` plus "Nhắc câu bắt buộc"; `FrameCatalog` is a constant object of the package `app.livedirector.ui.timeline.domain` and the only source of these names (A-F06-120, A-F06-206). When the stored action type of a milestone is not in that list (the session type was changed), the edit form adds it as a selectable option.

**Responsibilities:**
- Validates time range, duplicate time and content
- Saves, deletes and switches the sound of one milestone
- Provides action types and product choices of the form

**Required Permissions:** N/A

---

#### 2.2.1.4 TemplateFramePlanner

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-TML-FRAME |
| Layer | Domain |
| Type | Kotlin use case (pure, no Android dependency) |
| Package | app.livedirector.ui.timeline.domain |

**Description:** Computes the template frame of the session type, scaled to the planned duration, and replaces the non-repeat milestones with it. For a session with a TPBVSK product it also adds the default repeat milestone of the mandatory phrase. The block names and their shares of the duration come from `FrameCatalog`, which TimelineEditor reads for the action types too (A-F06-206). The plan is read only after `AppStartGate.await()` (A-SP-51).

**Responsibilities:**
- Computes frame times as shares of the planned duration
- Adds the default TPBVSK repeat milestone when a product needs it
- Replaces the non-repeat milestones in one step

**Required Permissions:** N/A

---

#### 2.2.1.5 RepeatMilestoneService

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-TML-REPEAT |
| Layer | Domain |
| Type | Kotlin use case (pure, no Android dependency) |
| Package | app.livedirector.ui.timeline.domain |

**Description:** Provides the values of the repeat milestone form: the mandatory phrase of the TPBVSK category from the effective rules and the default interval of 15 minutes. It validates and saves one repeat milestone. The plan is read only after `AppStartGate.await()` (A-SP-51).

**Responsibilities:**
- Derives the mandatory phrase and the default interval
- Validates the interval range and one repeat per phrase
- Saves the repeat milestone through the repository

**Required Permissions:** N/A

---

#### 2.2.1.6 TimelineRepository

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-TML |
| Layer | Data |
| Type | Repository (Room) |
| Package | app.livedirector.core.timeline |

**Description:** The single access point of the business reads and writes of the stored milestones and owner of the shared port SP-11. It stamps owner, time and dirty flag on every write, soft-deletes rows, publishes the sorted milestone list as a Flow and copies the milestones of a session to another session when F02 duplicates a session (A-F06-142), mapping the product id of each milestone to the product with the same pin code of the new session (A-SP-38, A-F06-146). It stamps the owner id only after `AppStartGate.await()` and returns a Room write error as a failure result (A-SP-51, A-F06-204). The system operations on the table (change of owner, marking synced, applying remote rows, deleting by owner) are done by `UserTableDao` of F01, so the repository is not the only writer (A-SP-57, A-F06-202).

**Responsibilities:**
- Persists milestones locally before any sync
- Publishes the milestone list sorted by time as a Flow
- Requests a sync after every local write
- Maps the product id of each copied milestone to the product with the same pin code of the new session

**Required Permissions:** N/A

---

#### 2.2.1.7 TimelineDao

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-TML-DAO |
| Layer | Data |
| Type | Room DAO |
| Package | app.livedirector.core.timeline |

**Description:** Room access to the table `timeline_items`. The table carries the columns `owner_id`, `updated_at`, `deleted_at` and `dirty` required for every user table (A-SP-20, A-F06-140). Its table spec for `UserTableDao` (F01) is `sync = true` with these four columns; no unique constraint is added on time or phrase (A-SP-57, A-F06-202).

**Responsibilities:**
- Reads and observes the rows of one session
- Upserts rows and marks rows deleted
- Replaces the non-repeat rows in one transaction

**Required Permissions:** N/A

---

### 2.2.2 RELATED Components

| No. | Component Name | Component ID | Layer | Role in TimelinePlanner function | Related Use Cases |
| --- | --- | --- | --- | --- | --- |
| 1 | SessionRepository | CMP-CORE-SESS | Data | Gives planned minutes, session type and categories, and publishes the session phase that locks editing and drives the control "Bắt đầu" | LD_TimelinePlan_UC_001: validate the time of a milestone<br>LD_TimelinePlan_UC_002: choose and scale the frame<br>LD_TimelinePlan_UC_003: validate the repeat interval |
| 2 | ProductRepository | CMP-CORE-PRODUCT | Data | Gives the products of the session for the form choices, the Body milestones and the TPBVSK check, and the products of the source and the new session that TimelineRepository matches by pin code when it copies milestones | LD_TimelinePlan_UC_001: offer products in the form<br>LD_TimelinePlan_UC_002: one Body milestone per product<br>LD_TimelinePlan_UC_003: find a TPBVSK product<br>No usecase of this SRS covers the copy (Q-spec-F06-17) |
| 3 | ScriptRepository | CMP-CORE-SCRIPT | Data | Gives the script blocks so that the knowledge frame has one Kiến thức milestone per knowledge block | LD_TimelinePlan_UC_002: apply the knowledge frame |
| 4 | DictionaryStore | CMP-DICT | Data | Gives the dictionary snapshot that holds the mandatory phrases, read only when a product is TPBVSK | LD_TimelinePlan_UC_002: add the default repeat milestone<br>LD_TimelinePlan_UC_003: offer the mandatory phrase |
| 5 | EffectiveRulesResolver | CMP-MATCH-RULES | Domain | Builds the effective rules of the session from the snapshot, so that the mandatory phrase of the category is found | LD_TimelinePlan_UC_002: add the default repeat milestone<br>LD_TimelinePlan_UC_003: offer the mandatory phrase |
| 6 | AuthRepository | CMP-CORE-AUTH | Data | TimelineRepository reads the owner id (user id or guest) to stamp each written row | LD_TimelinePlan_UC_001: store a milestone<br>LD_TimelinePlan_UC_002: store the frame<br>LD_TimelinePlan_UC_003: store a repeat milestone |
| 7 | SyncEngine | CMP-SYNC-ENGINE | Data | TimelineRepository asks it to sync after a local write; it does nothing for guest, offline or LIVE | LD_TimelinePlan_UC_001: sync a changed milestone<br>LD_TimelinePlan_UC_002: sync the frame<br>LD_TimelinePlan_UC_003: sync a repeat milestone |
| 8 | TimeSource | CMP-CORE-TIME | Core | TimelineRepository reads the current time for `updated_at` and `deleted_at` | LD_TimelinePlan_UC_001: stamp a write<br>LD_TimelinePlan_UC_002: stamp the frame<br>LD_TimelinePlan_UC_003: stamp a write |
| 9 | AppDispatchers | CMP-CORE-DISP | Core | Gives the Main, IO and Default dispatchers to the ViewModel, the repository and the frame planner | LD_TimelinePlan_UC_001: pick the dispatcher of a write<br>LD_TimelinePlan_UC_002: pick the Default dispatcher for the frame calculation |
| 10 | EntitlementRepository | CMP-BILL-ENT | Data | Gives the plan of the owner (a guest is always FREE) that TemplateFramePlanner and RepeatMilestoneService put in the rules query | LD_TimelinePlan_UC_002: add the default repeat milestone<br>LD_TimelinePlan_UC_003: offer the mandatory phrase |
| 11 | DirectorClock | CMP-LIVE-CLOCK | Domain | Reads the milestones of the session once when it enters LIVE; it is a consumer of SP-11 and appears in no sequence of this SAD | No usecase of this SRS covers the read in Live Mode (consumer of SP-11, realized in F09) |
| 12 | SessionDuplicator | CMP-UI-SES-DUP | Domain | Duplicates a session (F02): copies the products and the script, then calls `TimelineRepository.copyItems` | No usecase of this SRS covers the copy (Q-spec-F06-17) |
| 13 | PreLiveViewModel | CMP-UI-PRELIVEVM | Presentation | Receives the start action and the dialog result of S08 (`StartRequested`, `GateDialogResult`), holds `gateDialog` and `busy` in its UiState and streams the effect `Navigate` (opens S09); owner F10 | No usecase of this SRS covers the start control (SRS Q1); realized in F10 |
| 14 | AppNavHost | CMP-UI-NAV | UI | Performs the Navigate effect of S08 to route `prelive`; owner of the route table is the coordination layer | No usecase of this SRS covers the start control (SRS Q1); realized in F10 |
| 15 | PreCheckPanel | CMP-UI-PRECHECK | UI | Draws the confirmation dialog of the start when S08 calls `renderGateDialog` while `gateDialog` is set, and gives CONFIRMED or CANCELLED back through the callback for every way out; owner F04 (SP-27, A-SP-43, A-SP-63) | No usecase of this SRS covers the start control (SRS Q1); realized in F04 |
| 16 | AppStartGate | CMP-CORE-ASG | Core | Core singleton (SP-29): `await()` returns at once when the app start has loaded the owner id and the plan, otherwise after at most 2 s; F06 waits for it before it stamps an owner id or reads the plan (A-SP-51, A-F06-201) | LD_TimelinePlan_UC_001: stamp a write<br>LD_TimelinePlan_UC_002: read the plan, stamp the frame<br>LD_TimelinePlan_UC_003: read the plan, stamp a write |

## 2.3 Component Relationships

| No. | Source Component | Target Component | Relationship Type | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | TimelineScreen | TimelineViewModel | Presentation Dependency | UI sends user actions to the ViewModel | UI to Presentation |
| 2 | TimelineViewModel | TimelineScreen | Flow Subscription | ViewModel pushes UiState and effects to the screen | Presentation to UI (StateFlow, Channel) |
| 3 | TimelineViewModel | TimelineEditor | UseCase Dependency | ViewModel asks the editor to save, delete or change a milestone | Presentation to Domain |
| 4 | TimelineViewModel | TemplateFramePlanner | UseCase Dependency | ViewModel asks the planner to apply the template frame | Presentation to Domain |
| 5 | TimelineViewModel | RepeatMilestoneService | UseCase Dependency | ViewModel asks the service for repeat form defaults and saves | Presentation to Domain |
| 6 | SessionRepository | TimelineViewModel | Flow Subscription | ViewModel collects the session phase to lock editing | Data to Presentation (Flow, A-F06-134) |
| 7 | TimelineRepository | TimelineViewModel | Flow Subscription | ViewModel collects the milestone list through the SP-11 port | Data to Presentation (Flow, A-F06-134) |
| 8 | TimelineEditor | SessionRepository | Repository Dependency | Editor reads planned duration and session type | Domain to Data |
| 9 | TimelineEditor | ProductRepository | Repository Dependency | Editor reads the products for the form choices | Domain to Data |
| 10 | TimelineEditor | TimelineRepository | Repository Dependency | Editor reads existing milestones and writes the changed one | Domain to Data |
| 11 | TemplateFramePlanner | SessionRepository | Repository Dependency | Planner reads session type and planned duration | Domain to Data |
| 12 | TemplateFramePlanner | ProductRepository | Repository Dependency | Planner reads the products to divide the Body part | Domain to Data |
| 13 | TemplateFramePlanner | ScriptRepository | Repository Dependency | Planner counts the knowledge blocks of the script | Domain to Data |
| 14 | TemplateFramePlanner | DictionaryStore | Repository Dependency | Planner loads the snapshot for the TPBVSK phrase | Domain to Data |
| 15 | TemplateFramePlanner | EffectiveRulesResolver | UseCase Dependency | Planner builds the effective rules of the session | Domain to Domain (matcher module) |
| 16 | TemplateFramePlanner | TimelineRepository | Repository Dependency | Planner reads repeat milestones and replaces the others | Domain to Data |
| 17 | RepeatMilestoneService | SessionRepository | Repository Dependency | Service reads planned duration and categories | Domain to Data |
| 18 | RepeatMilestoneService | ProductRepository | Repository Dependency | Service checks for a TPBVSK product | Domain to Data |
| 19 | RepeatMilestoneService | DictionaryStore | Repository Dependency | Service loads the snapshot for the mandatory phrase | Domain to Data |
| 20 | RepeatMilestoneService | EffectiveRulesResolver | UseCase Dependency | Service builds the effective rules of the session | Domain to Domain (matcher module) |
| 21 | RepeatMilestoneService | TimelineRepository | Repository Dependency | Service reads existing milestones and writes the repeat milestone | Domain to Data |
| 22 | TimelineRepository | TimelineDao | Persistence Dependency | Repository reads and writes the Room table | Data to Data (Room) |
| 23 | TimelineDao | TimelineRepository | Flow Subscription | Room re-emits the rows to the repository when the table changes | Data to Data (Flow) |
| 24 | TimelineRepository | AuthRepository | Repository Dependency | Repository reads the owner id to stamp rows | Data to Data (core to core) |
| 25 | TimelineRepository | TimeSource | UseCase Dependency | Repository reads the current time for the row stamps | Data to Core |
| 26 | TimelineRepository | SyncEngine | Repository Dependency | Repository requests a sync after a write, not waiting for it | Data to Data (the repository calls the core-owned interface SyncRequester, A-SP-14) |
| 27 | TimelineRepository | AppDispatchers | UseCase Dependency | Repository runs Room work on the IO dispatcher | Data to Core |
| 28 | TimelineViewModel | AppDispatchers | UseCase Dependency | ViewModel uses the Main dispatcher for its work | Presentation to Core |
| 29 | TemplateFramePlanner | AppDispatchers | UseCase Dependency | Planner runs the frame calculation on the Default dispatcher | Domain to Core |
| 30 | DirectorClock | TimelineRepository | Repository Dependency | F09 reads the milestones once when the session enters LIVE | Domain to Data (SP-11) |
| 31 | TemplateFramePlanner | EntitlementRepository | Repository Dependency | Planner reads the plan of the owner for the rules query | Domain to Data (module billing, SP-13) |
| 32 | RepeatMilestoneService | EntitlementRepository | Repository Dependency | Service reads the plan of the owner for the rules query | Domain to Data (module billing, SP-13) |
| 33 | SessionDuplicator | TimelineRepository | Repository Dependency | F02 asks the repository to copy the milestones when it duplicates a session | Domain to Data (ui to core, SP-11) |
| 34 | TimelineScreen | PreLiveViewModel | Presentation Dependency | The control "Bắt đầu" sends the start action to F10, and every result of the confirmation dialog | UI to Presentation (A-SP-28, A-SP-63) |
| 35 | PreLiveViewModel | TimelineScreen | Flow Subscription | F10 streams the effect Navigate to S09 and the UiState with gateDialog and busy | Presentation to UI (A-SP-28, A-SP-63; 2 interfaces) |
| 36 | TimelineScreen | AppNavHost | UseCase Dependency | The screen asks the nav host to perform the Navigate effect | UI to UI |
| 37 | TimelineRepository | ProductRepository | Repository Dependency | Repository reads the products of the source and the new session to map the product id of a copied milestone by pin code | Data to Data (core to core, A-SP-38) |
| 38 | TimelineScreen | PreCheckPanel | Presentation Dependency | S08 shows the confirmation dialog of the start (F04) while gateDialog of the F10 UiState is set | UI to UI (A-SP-43, A-SP-63) |
| 39 | PreCheckPanel | TimelineScreen | Callback Dependency | The dialog gives CONFIRMED or CANCELLED to S08 through the callback of the screen | UI to UI (A-SP-43) |
| 40 | TimelineRepository | AppStartGate | UseCase Dependency | Repository waits for the app start before it stamps the owner id | Data to Core (A-SP-51) |
| 41 | TemplateFramePlanner | AppStartGate | UseCase Dependency | Planner waits for the app start before it reads the plan | Domain to Core (A-SP-51) |
| 42 | RepeatMilestoneService | AppStartGate | UseCase Dependency | Service waits for the app start before it reads the plan | Domain to Core (A-SP-51) |

## 2.4 Interface Definition

| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | app.livedirector.ui.timeline | `TimelineViewModel.onEvent(event: TimelineUiEvent): Unit` | TimelineViewModel | TimelineScreen | Receive one user action of S08 | DESIGNED A-F06-101 |
| 2 | app.livedirector.ui.timeline | `TimelineViewModel.uiState(): StateFlow<TimelineUiState>` | TimelineViewModel | TimelineScreen | Expose the state of S08 | DESIGNED A-F06-102 |
| 3 | app.livedirector.ui.timeline | `TimelineViewModel.effects(): Flow<TimelineUiEffect>` | TimelineViewModel | TimelineScreen | Stream one-shot effects such as snackbar messages | DESIGNED A-F06-103 |
| 4 | app.livedirector.ui.timeline.domain | `suspend TimelineEditor.context(sessionId: String): TimelineContext` | TimelineEditor | TimelineViewModel | Provide planned duration, action types and product choices for the forms | DESIGNED A-F06-104 |
| 5 | app.livedirector.ui.timeline.domain | `suspend TimelineEditor.save(sessionId: String, draft: MilestoneDraft): Result<TimelineItem>` | TimelineEditor | TimelineViewModel | Validate and store one milestone (add or edit) | DESIGNED A-F06-105 |
| 6 | app.livedirector.ui.timeline.domain | `suspend TimelineEditor.delete(sessionId: String, itemId: String): Result<Unit>` | TimelineEditor | TimelineViewModel | Delete one milestone | DESIGNED A-F06-106 |
| 7 | app.livedirector.ui.timeline.domain | `suspend TimelineEditor.setSound(sessionId: String, itemId: String, on: Boolean): Result<Unit>` | TimelineEditor | TimelineViewModel | Switch the sound of one milestone | DESIGNED A-F06-107 |
| 8 | app.livedirector.ui.timeline.domain | `suspend TemplateFramePlanner.apply(sessionId: String): Result<FrameResult>` | TemplateFramePlanner | TimelineViewModel | Compute and store the template frame, with the default TPBVSK repeat milestone when needed | DESIGNED A-F06-108 |
| 9 | app.livedirector.ui.timeline.domain | `suspend RepeatMilestoneService.defaults(sessionId: String): RepeatDefaults?` | RepeatMilestoneService | TimelineViewModel | Offer the mandatory phrase and the default interval of the repeat form | DESIGNED A-F06-109 |
| 10 | app.livedirector.ui.timeline.domain | `suspend RepeatMilestoneService.save(sessionId: String, draft: RepeatDraft): Result<TimelineItem>` | RepeatMilestoneService | TimelineViewModel | Validate and store one repeat milestone (add or edit) | DESIGNED A-F06-110 |
| 11 | app.livedirector.core.timeline | `suspend TimelineRepository.items(sessionId: String): List<TimelineItem>` | TimelineRepository | TimelineEditor, TemplateFramePlanner, RepeatMilestoneService, DirectorClock | Read the milestones of a session sorted by time | DESIGNED A-SP-11 |
| 12 | app.livedirector.core.timeline | `TimelineRepository.observe(sessionId: String): Flow<List<TimelineItem>>` | TimelineRepository | TimelineViewModel | Stream the milestones of a session, re-emitted on every change | DESIGNED A-SP-11 |
| 13 | app.livedirector.core.timeline | `suspend TimelineRepository.upsert(sessionId: String, item: TimelineItem): Result<Unit>` | TimelineRepository | TimelineEditor, RepeatMilestoneService | Insert or update one milestone and stamp owner, time and dirty flag | DESIGNED A-F06-111 |
| 14 | app.livedirector.core.timeline | `suspend TimelineRepository.delete(sessionId: String, itemId: String): Result<Unit>` | TimelineRepository | TimelineEditor | Soft-delete one milestone | DESIGNED A-F06-112 |
| 15 | app.livedirector.core.timeline | `suspend TimelineRepository.replaceNonRepeat(sessionId: String, frame: List<TimelineItem>): Result<Unit>` | TimelineRepository | TemplateFramePlanner | Replace all non-repeat milestones by the frame in one transaction | DESIGNED A-F06-113 |
| 16 | app.livedirector.core.timeline | `suspend TimelineDao.items(sessionId: String): List<TimelineItemEntity>` | TimelineDao | TimelineRepository | Read the not-deleted rows of a session | DESIGNED A-F06-114 |
| 17 | app.livedirector.core.timeline | `TimelineDao.observe(sessionId: String): Flow<List<TimelineItemEntity>>` | TimelineDao | TimelineRepository | Observe the not-deleted rows of a session | DESIGNED A-F06-115 |
| 18 | app.livedirector.core.timeline | `suspend TimelineDao.upsert(entity: TimelineItemEntity): Unit` | TimelineDao | TimelineRepository | Insert or update one row | DESIGNED A-F06-116 |
| 19 | app.livedirector.core.timeline | `suspend TimelineDao.softDelete(sessionId: String, itemId: String, nowMs: Long): Int` | TimelineDao | TimelineRepository | Mark one row deleted and dirty; returns the number of rows changed | DESIGNED A-F06-117 |
| 20 | app.livedirector.core.timeline | `suspend TimelineDao.replaceNonRepeat(sessionId: String, nowMs: Long, entities: List<TimelineItemEntity>): Unit` | TimelineDao | TimelineRepository | Soft-delete the non-repeat rows and insert the frame rows in one transaction | DESIGNED A-F06-118 |
| 21 | app.livedirector.core.session | `suspend SessionRepository.config(sessionId: String): SessionConfig` | SessionRepository | TimelineEditor, TemplateFramePlanner, RepeatMilestoneService | Read session type, planned minutes and categories | DESIGNED A-SP-03 |
| 22 | app.livedirector.core.session | `SessionRepository.observePhase(sessionId: String): Flow<SessionPhase>` | SessionRepository | TimelineViewModel | Observe the phase that locks the timeline outside DRAFT and READY | DESIGNED A-SP-03 |
| 23 | app.livedirector.core.product | `suspend ProductRepository.products(sessionId: String): List<ProductRecord>` | ProductRepository | TimelineEditor, TemplateFramePlanner, RepeatMilestoneService, TimelineRepository | Read the products of the session; TimelineRepository reads those of the source and the new session to map the product id of a copied milestone by pin code | DESIGNED A-SP-03 |
| 24 | app.livedirector.core.script | `suspend ScriptRepository.blocks(sessionId: String): List<ScriptBlock>` | ScriptRepository | TemplateFramePlanner | Read the script blocks to count the knowledge blocks | DESIGNED A-SP-03 |
| 25 | app.livedirector.dict | `suspend DictionaryStore.snapshot(): DictionarySnapshot` | DictionaryStore | TemplateFramePlanner, RepeatMilestoneService | Read the active dictionary snapshot | DESIGNED A-SP-07 |
| 26 | app.livedirector.matcher.rules | `EffectiveRulesResolver.resolve(query: RulesQuery, snapshot: DictionarySnapshot, personal: List<PersonalKeyword>): EffectiveRules` | EffectiveRulesResolver | TemplateFramePlanner, RepeatMilestoneService | Build the effective rules, which hold the mandatory phrases | DESIGNED A-SP-06 |
| 27 | app.livedirector.core.auth | `AuthRepository.ownerId(): StateFlow<String>` | AuthRepository | TimelineRepository | Read the owner id for the owner column | DESIGNED A-SP-14 |
| 28 | app.livedirector.sync | `SyncEngine.requestSync(reason: SyncReason): Unit` | SyncEngine | TimelineRepository | Request a sync after a local write | DESIGNED A-SP-14 |
| 29 | app.livedirector.core.time | `TimeSource.nowMs(): Long` | TimeSource | TimelineRepository | Read the current time for the row stamps | DESIGNED A-SP-18 |
| 30 | app.livedirector.core.dispatch | `AppDispatchers.main(): CoroutineDispatcher` | AppDispatchers | TimelineViewModel | Dispatcher for the ViewModel work | DESIGNED A-SP-18 |
| 31 | app.livedirector.core.dispatch | `AppDispatchers.io(): CoroutineDispatcher` | AppDispatchers | TimelineRepository | Dispatcher for the Room work | DESIGNED A-SP-18 |
| 32 | app.livedirector.core.dispatch | `AppDispatchers.default(): CoroutineDispatcher` | AppDispatchers | TemplateFramePlanner | Dispatcher for the frame calculation | DESIGNED A-SP-18 |
| 33 | app.livedirector.core.timeline | `suspend TimelineRepository.copyItems(fromSessionId: String, toSessionId: String): Result<Int>` | TimelineRepository | SessionDuplicator | Copy the milestones of a session to another session with new ids when F02 duplicates a session; the product id of each milestone is mapped to the product with the same pin code of the new session (A-SP-38); returns the number copied | DESIGNED A-SP-11 |
| 34 | app.livedirector.core.timeline | `suspend TimelineDao.insertAll(entities: List<TimelineItemEntity>): Unit` | TimelineDao | TimelineRepository | Insert several rows in one transaction (used by the copy of a session) | DESIGNED A-F06-143 |
| 35 | app.livedirector.billing.entitlement | `EntitlementRepository.current(): StateFlow<Entitlement>` | EntitlementRepository | TemplateFramePlanner, RepeatMilestoneService | Read the plan of the owner for `RulesQuery.plan` | DESIGNED A-SP-13 |
| 36 | app.livedirector.ui.prelive | `PreLiveViewModel.onEvent(event: PreLiveUiEvent): Unit` | PreLiveViewModel | TimelineScreen | Send the start action of S08 (StartRequested) and the result of the gate dialog (GateDialogResult: CONFIRMED or CANCELLED) to F10, which owns the start flow (A-SP-63) | DESIGNED A-SP-28 |
| 37 | app.livedirector.ui.prelive | `PreLiveViewModel.effects(): Flow<PreLiveUiEffect>` | PreLiveViewModel | TimelineScreen | Stream the one-shot effects of the start action: Navigate to S09 or a snackbar message; the gate dialog is not an effect, it comes from the UiState (A-SP-63) | DESIGNED A-SP-28 |
| 38 | app.livedirector.ui.nav | `AppNavHost.navigate(route: String, sessionId: String?): Unit` | AppNavHost | TimelineScreen | Perform the Navigate effect to the route prelive after the start action | DESIGNED A-SP-28 |
| 39 | app.livedirector.ui.precheck | `PreCheckPanel.renderGateDialog(sessionId: String, callback: GateDialogCallback): Unit` | PreCheckPanel | TimelineScreen | Draw the confirmation dialog of the start over S08 while `PreLiveUiState.gateDialog` is set and give every result (CONFIRMED, CANCELLED, dismissed = CANCELLED) to the host through the callback | DESIGNED A-SP-43 |
| 40 | app.livedirector.ui.precheck | `GateDialogCallback.onResult(result: GateDialogResult): Unit` | TimelineScreen | PreCheckPanel | Receive CONFIRMED or CANCELLED from the dialog; the screen sends `PreLiveUiEvent.GateDialogResult(sessionId, result)` to F10 for both (A-SP-63) | DESIGNED A-SP-43 |
| 41 | app.livedirector.ui.prelive | `PreLiveViewModel.uiState(): StateFlow<PreLiveUiState>` | PreLiveViewModel | TimelineScreen | Expose `gateDialog` and `busy`: the dialog of PreCheck is shown while `gateDialog` is set, so a rotation draws it again | DESIGNED A-SP-63 |
| 42 | app.livedirector.core.start | `suspend AppStartGate.await(): Unit` | AppStartGate | TimelineRepository, TemplateFramePlanner, RepeatMilestoneService | Wait until the app start has loaded the owner id and the plan; returns at once when ready, otherwise after at most 2 s (the defaults are then used) | DESIGNED A-SP-51 |

### 2.4.1 Data Types & Contracts

| Type | Fields (name: Type) | Used by |
| --- | --- | --- |
| TimelineItem (SP-11, owner F06) | id: String, atSeconds: Int, actionType: String, content: String, productId: String?, repeatEverySec: Int?, sound: Boolean, phraseId: String? (field added by F06, A-F06-130) | TimelineRepository.items, TimelineRepository.observe, TimelineRepository.upsert, TimelineRepository.replaceNonRepeat, TimelineRepository.copyItems, TimelineEditor.save, RepeatMilestoneService.save |
| TimelineItemEntity | sessionId: String, id: String, ownerId: String, atSeconds: Int, actionType: String, content: String, productId: String?, repeatEverySec: Int?, sound: Boolean, phraseId: String?, updatedAtMs: Long, deletedAtMs: Long?, dirty: Boolean (columns beyond SRS 7.1: A-F06-140) | TimelineDao.items, TimelineDao.observe, TimelineDao.upsert, TimelineDao.replaceNonRepeat, TimelineDao.insertAll |
| TimelineContext | sessionId: String, plannedSeconds: Int, sessionType: SessionType, actionTypes: List<String>, products: List<ProductRecord>, repeatCandidate: Boolean | TimelineEditor.context |
| FrameCatalog (constant object of the Domain, package `app.livedirector.ui.timeline.domain`) | for each SessionType the ordered list of (block name, share of the planned duration), values in the QA Log A-F06-120; the only source of the block names of the frame and of the action types of the form (A-F06-206) | TimelineEditor.context, TemplateFramePlanner.apply |
| MilestoneDraft | itemId: String?, atSeconds: Int, actionType: String, content: String, productId: String?, sound: Boolean (itemId = null means add) | TimelineEditor.save |
| RepeatDefaults | phraseId: String, phrase: String, intervalMin: Int | RepeatMilestoneService.defaults |
| RepeatDraft | itemId: String?, phraseId: String, phrase: String, intervalMin: Int | RepeatMilestoneService.save |
| FrameResult | itemCount: Int, repeatAdded: Boolean | TemplateFramePlanner.apply |
| TimelineError | sealed: TimeOutOfRange(maxSeconds: Int), DuplicateTime, EmptyContent, IntervalOutOfRange(maxMinutes: Int), DuplicateRepeat, NotFound, StorageFailed(cause: String) | Result.failure of TimelineEditor, TemplateFramePlanner, RepeatMilestoneService, TimelineRepository |
| TimelineRowUi | itemId: String, timeText: String, summary: String, soundOn: Boolean, isRepeat: Boolean | TimelineUiState |
| MilestoneFormState | itemId: String?, timeText: String, actionType: String, content: String, productId: String?, sound: Boolean, error: FormError? | TimelineUiState |
| RepeatFormState | itemId: String?, phrase: String, intervalText: String, error: FormError? | TimelineUiState |
| FormError | messageKey: String (see the UI message table below) | MilestoneFormState, RepeatFormState |
| TimelineUiState | loading: Boolean (true until the first phase and the first list arrived; editable and startVisible are false while it is true, A-F06-203), rows: List<TimelineRowUi>, milestoneForm: MilestoneFormState?, repeatForm: RepeatFormState?, actionTypes: List<String>, products: List<ProductRecord>, editable: Boolean, busy: Boolean, repeatAvailable: Boolean, startVisible: Boolean (true while the phase is READY or PRECHECK, A-F06-145) | TimelineViewModel.uiState |
| TimelineUiEvent | sealed: OpenAddForm, OpenEditForm(itemId: String), SaveMilestone(timeText: String, actionType: String, content: String, productId: String?, sound: Boolean), DeleteMilestone(itemId: String), ToggleSound(itemId: String, on: Boolean), ApplyFrame, OpenRepeatForm, OpenRepeatEditForm(itemId: String), SaveRepeat(intervalText: String), DismissForm (sent by the close control and by Back while a form is open, A-F06-207) | TimelineViewModel.onEvent |
| TimelineUiEffect | sealed: ShowSnackbar(messageKey: String) | TimelineViewModel.effects |
| GateDialogResult, GateDialogCallback (F04) | `GateDialogResult` is the enum CONFIRMED (the override was recorded) and CANCELLED (the user went back to editing); `GateDialogCallback` is a fun interface with `onResult(result: GateDialogResult): Unit`, implemented by TimelineScreen and passed to `PreCheckPanel.renderGateDialog` (SP-27, A-SP-43) | PreCheckPanel.renderGateDialog, GateDialogCallback.onResult |
| PreLiveUiEvent, PreLiveUiEffect, PreLiveUiState (F10) | Defined by F10 in its SAD section 2.4.1. S08 sends only `StartRequested(sessionId: String)` and `GateDialogResult(sessionId: String, result: GateDialogResult)`, handles the effects `Navigate(route: String, sessionId: String?)` (route `prelive`) and `ShowSnackbar(messageKey: String)`, and reads the fields `gateDialog: GateDialogUi?` and `busy: Boolean` of `PreLiveUiState`; the other cases belong to S09 (A-F06-144, A-F06-200) | PreLiveViewModel.onEvent, PreLiveViewModel.effects, PreLiveViewModel.uiState |
| Shared types used | SessionConfig, SessionPhase, SessionType, ProductRecord, ScriptBlock, DictionarySnapshot, RulesQuery, EffectiveRules, MandatoryRule, PersonalKeyword, SyncReason, Entitlement, Plan: defined in `shared_ports.md` section 2, owners F02, F10, F12, F05, F14, F01 and F13 | The interfaces of rows 21 to 28 and 35 of section 2.4 |

UI messages (keys are the `messageKey` values; the texts themselves belong to the UI resources, NFR-MAINT-001 of the SRS). The first four texts are quoted verbatim from the SRS; the last three are not in the SRS:

| Key | Text | Shown when |
| --- | --- | --- |
| time_out_of_range | Thời điểm mốc phải nằm trong 00:00–60:00 | The time is outside 0 and the planned duration (the range text follows the planned duration of the session) |
| duplicate_time | Đã có mốc ở thời điểm này | Another non-repeat milestone has the same time |
| interval_out_of_range | Nhập số phút từ 1 đến 60 | The repeat interval is outside 1 and the planned minutes (the upper number follows the planned minutes) |
| duplicate_repeat | Đã có mốc lặp cho câu bắt buộc này | A repeat milestone for the same mandatory phrase exists |
| repeat_no_phrase | Chưa có câu bắt buộc cho ngành hàng của phiên này | `RepeatMilestoneService.defaults` returns null while the button "Thêm mốc lặp" is shown (string not in the SRS, A-F06-129, A-F06-204) |
| storage_failed | Không lưu được thay đổi. Vui lòng thử lại. | A write to the local database fails (string not in the SRS, A-F06-123, A-F06-204) |
| time_format_invalid | Nhập thời điểm theo dạng phút:giây, ví dụ 10:00 | The typed time is not mm:ss (string not in the SRS, A-F06-205) |

### 2.4.2 SWE.1 Interface Traceability

| SWE.1 IF ID | SWE.2 interface (No. in 2.4) | Note |
| --- | --- | --- |
| IF-UI-TIMELINE | 1, 2, 3, 36, 37, 38, 39, 40, 41 | S08 list, forms, buttons "Thêm mốc", "Lưu mốc", "Xóa mốc", "Âm báo", "Áp dụng khung mẫu", "Thêm mốc lặp", "Lưu mốc lặp" and the input error messages go through onEvent, uiState and effects; the button "Bắt đầu" sends the start action to PreLiveViewModel and follows its Navigate effect (rows 36 to 38, A-SP-28); while `gateDialog` of F10 is set (row 41) it shows the confirmation dialog of F04 and sends every result back to F10 (rows 39 and 40, A-SP-43, A-SP-63) |
| IF-LOCALDB | 11 to 20, 23, 24, 33, 34 | `timeline_items` is read and written through TimelineRepository and TimelineDao; `products` and `script_blocks` are read through their repositories; `session_types.default_timeline` has no port, so the frame percentages are constants of the Domain (A-F06-120, A-SP-23); rows 33 and 34 copy the rows to another session for F02, with the product id mapped by pin code through row 23 (A-SP-38); the repository waits for the app start gate before it stamps the owner id (row 42, A-SP-51), and `UserTableDao` of F01 writes the same table for the system operations (A-SP-57) |
| IF-SESSION-CONFIG | 21, 22, 23 | Session type, planned duration, categories, products and the session phase come from SessionRepository and ProductRepository |
| IF-DICT-RULES | 25, 26, 35 | The mandatory phrase of the TPBVSK category is found through DictionaryStore and EffectiveRulesResolver; the plan of the rules query comes from EntitlementRepository (A-SP-23) |
| IF-TIMELINE-DATA | 11, 12 | DirectorClock reads the milestones through `TimelineRepository.items`; TimelinePlanner does not write during LIVE because the ViewModel locks editing (A-F06-127) |

# 3 Dynamic Architecture
## 3.1 Scenario Realization

Each scenario of the 3 usecases, and the initialization, is realized by a Scenario-Components matrix followed by the T-SEQ sequence table of the same flow.

Conventions of this section: (1) A write sequence shows the success path and, in an `alt` on the result, the failure paths: a Room write error keeps the open form and sends `storage_failed`; a milestone that no longer exists clears busy without a message (A-F06-204). The SRS has no scenario for these paths, so they have none of their own. (2) A typed time or interval that cannot be parsed never reaches a use case (A-F06-205). (3) The control "Bắt đầu" and the gate dialog have no scenario in this SRS; only their collectors are registered in the initialization (A-SP-63, A-F06-200).

### 3.1.1 Initialization

*[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, listeners, receivers) required for operation.]*

#### 3.1.1.1 Scenario-Components mapping

**Scenario ID:** INIT<br>
**Sequence ID:** LD_TimelinePlanner_INIT_SQ_001<br>
**Description:** Open S08 for a session: subscribe to UiState, session phase, milestones and the start flow of F10, publish the first ready state from the first values, and release the collectors when S08 is left. Trigger: System

| Step | TimelineScreen | TimelineViewModel | PreLiveViewModel | TimelineEditor | TimelineRepository | TimelineDao | SessionRepository | ProductRepository | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S08 not displayed | Not created | Created in the session flow graph (F10) | — | No collector | — | — | — | — |
| 1. Open S08 and collect UiState | Receive navigation to route timeline and collect UiState<br>*Interface: TimelineViewModel.uiState* | Create the ViewModel and provide the initial UiState: loading, no rows, editing off<br>*Interface: TimelineViewModel.uiState* | — | — | — | — | — | — | — |
| ↳ | — | Request the Main dispatcher<br>*Interface: AppDispatchers.main* | — | — | — | — | — | — | Provide the Main dispatcher<br>*Interface: AppDispatchers.main* |
| 2. Load the form context | — | Request the context of the session<br>*Interface: TimelineEditor.context* | — | 1. Receive the request<br>2. Read the session and its products<br>3. Read the block names from FrameCatalog (internal)<br>*Incoming Interface: TimelineEditor.context*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: ProductRepository.products* | — | — | Return planned minutes and session type<br>*Interface: SessionRepository.config* | Return the products of the session<br>*Interface: ProductRepository.products* | — |
| 3. Subscribe and receive the first values | — | Collect the session phase and receive its first value<br>*Interface: SessionRepository.observePhase* | — | — | — | — | Publish the phase of the session, first value at once<br>*Interface: SessionRepository.observePhase* | — | — |
| ↳ | — | Collect the milestone list and receive the first list<br>*Interface: TimelineRepository.observe* | — | — | 1. Receive the subscription<br>2. Bind the IO dispatcher<br>3. Subscribe to the Room rows<br>4. Publish the first list sorted by time<br>*Incoming Interface: TimelineRepository.observe*<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: TimelineDao.observe* | Publish the rows of the session as a Flow, first rows at once<br>*Interface: TimelineDao.observe* | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 4. Publish the first ready state | Render the list and the controls of the phase<br>*Interface: TimelineViewModel.uiState* | With the first phase and list publish UiState: loading off, editing and "Bắt đầu" by phase<br>*Interface: TimelineViewModel.uiState* | — | — | — | — | — | — | — |
| 5. Collect effects and start state | Collect one-shot effects<br>*Interface: TimelineViewModel.effects* | Provide the effect stream<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — |
| ↳ | Collect the effects of the start action<br>*Interface: PreLiveViewModel.effects* | — | Provide the effect stream of the start action: Navigate to S09 or a message<br>*Interface: PreLiveViewModel.effects* | — | — | — | — | — | — |
| ↳ | Collect the start state: gate dialog and busy<br>*Interface: PreLiveViewModel.uiState* | — | Provide the UiState that holds gateDialog and busy<br>*Interface: PreLiveViewModel.uiState* | — | — | — | — | — | — |
| 6. Leave S08 | Leave S08; the lifecycle cancels the collectors (internal)<br>*Interface: Not needed* | Cancel the collectors of phase and milestones (internal)<br>*Interface: Not needed* | Stop sending effects and state to S08; the ViewModel stays in the session flow graph (internal)<br>*Interface: Not needed* | — | Cancel the Room collector (internal)<br>*Interface: Not needed* | Stop publishing rows (internal)<br>*Interface: Not needed* | Stop publishing the phase (internal)<br>*Interface: Not needed* | — | — |
| → Output State | List, editing and start control follow the first phase and list | Ready (collectors registered, first values received), Cleared after exit | Effect and state collectors of S08 active, cancelled after exit | — | Room collector active, cancelled after exit | — | — | — | — |

#### 3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlanner_INIT_SQ_001

#### Sequence: LD_TimelinePlanner_INIT_SQ_001 — Open S08, subscribe and clean up   (Scenario: INIT)
Participants: P1=User · P2=System · P3=TimelineScreen · P4=TimelineViewModel · P5=PreLiveViewModel · P6=TimelineEditor · P7=TimelineRepository · P8=TimelineDao · P9=SessionRepository · P10=ProductRepository · P11=AppDispatchers
Input States: TimelineScreen = not displayed; TimelineViewModel = not created; PreLiveViewModel = created in the session flow graph (F10); TimelineRepository = no collector
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TimelineScreen | navigate to route timeline(sessionId) | — | sync |  | Trigger: System; thread=Main |
| 1.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.uiState() | — → StateFlow<TimelineUiState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel; initial value loading = true, editable = false, startVisible = false, no rows; thread=Main |
| 1.1.1 | TimelineViewModel | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | Main dispatcher for ViewModel work |
| 1.1.2 | TimelineViewModel | TimelineEditor | TimelineEditor.context(sessionId) | String → TimelineContext | sync |  | main-safe |
| 1.1.2.1 | TimelineEditor | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | planned minutes and session type |
| 1.1.2.2 | TimelineEditor | ProductRepository | ProductRepository.products(sessionId) | String → List<ProductRecord> | sync |  | products of the session |
| 1.1.2.3 | TimelineEditor | TimelineEditor | read the block names of the session type from FrameCatalog, add "Nhắc câu bắt buộc" and build the product choices (internal) | — | self |  | A-F06-206 |
| 1.1.3 | TimelineViewModel | SessionRepository | SessionRepository.observePhase(sessionId) | String → Flow<SessionPhase> | sync |  | collector registered (architectural subscription) |
| 1.1.3.1 | SessionRepository | TimelineViewModel | SessionRepository.observePhase(sessionId) | String → SessionPhase | async |  | first value of the phase; thread=Main (collector in viewModelScope) |
| 1.1.4 | TimelineViewModel | TimelineRepository | TimelineRepository.observe(sessionId) | String → Flow<List<TimelineItem>> | sync |  | collector registered (architectural subscription) |
| 1.1.4.1 | TimelineRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for Room work |
| 1.1.4.2 | TimelineRepository | TimelineDao | TimelineDao.observe(sessionId) | String → Flow<List<TimelineItemEntity>> | sync |  | collector registered (architectural subscription); thread=Dispatchers.IO |
| 1.1.4.2.1 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | first rows; thread=Dispatchers.IO |
| 1.1.4.2.1.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 1.1.4.2.1.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | first list; thread=Main (collector in viewModelScope) |
| 1.1.5 | TimelineViewModel | TimelineViewModel | combine the first phase and the first list and set loading = false, editable and startVisible from the real phase, rows, form closed (internal) | — | self |  | A-F06-203; Output: TimelineViewModel = Ready (collectors registered, first values received) |
| 1.1.6 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | first ready state; thread=Main; Output: TimelineScreen = List, editing and start control follow the first phase and list |
| 1.2 | TimelineScreen | TimelineViewModel | TimelineViewModel.effects() | — → Flow<TimelineUiEffect> | sync |  | collector registered (architectural subscription) |
| 1.3 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.effects() | — → Flow<PreLiveUiEffect> | sync |  | collector registered (architectural subscription); after the tap on "Bắt đầu" F10 streams Navigate("prelive", sessionId) when the start is allowed, or ShowSnackbar |
| 1.4 | TimelineScreen | PreLiveViewModel | PreLiveViewModel.uiState() | — → StateFlow<PreLiveUiState> | sync |  | collector registered (architectural subscription); while gateDialog is set (gate BLOCKED) the screen calls PreCheckPanel.renderGateDialog(sessionId, callback) and every way out of the dialog sends GateDialogResult(sessionId, result), CONFIRMED or CANCELLED; after a rotation the state draws the dialog again; the start control is disabled while busy (A-SP-63, A-F06-200); tap and dialog are realized in F10 (LD_LivePrecheck_UC_001) and F04 (LD_PreLiveCheck_UC_004); Output: PreLiveViewModel = Effect and state collectors of S08 active, cancelled after exit |
| 2 | User | TimelineScreen | leave S08 (back) | — | async |  | Trigger: Touch; exit sequence; while a form is open, Back first sends DismissForm and S08 stays (A-F06-207) |
| 2.1 | TimelineScreen | TimelineViewModel | cancel the UiState and effect collectors (lifecycle) | — | destroy |  | viewModelScope is cleared |
| 2.1.1 | TimelineViewModel | TimelineRepository | cancel the observe collector | — | destroy |  | collector cancelled |
| 2.1.1.1 | TimelineRepository | TimelineDao | cancel the observe collector | — | destroy |  | collector cancelled; Output: TimelineRepository = Room collector active, cancelled after exit |
| 2.1.2 | TimelineViewModel | SessionRepository | cancel the observePhase collector | — | destroy |  | collector cancelled; Output: TimelineViewModel = Cleared |
| 2.2 | TimelineScreen | PreLiveViewModel | cancel the effects and state collectors (lifecycle) | — | destroy |  | collectors cancelled; PreLiveViewModel stays alive, it is owned by F10 |

---

### 3.1.2 TimelinePlan – Create and Edit Milestones

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_TimelinePlan_UC_001<br>
**Description:** The SW shall let the user add, edit and delete the milestones of the session timeline on the Timeline screen S08, each milestone holding a time mm:ss, an action type, a content, a related product and a sound on/off, shall list the milestones in ascending order of time and shall save every change to the local database.

#### 3.1.2.1 Main Scenario

##### 3.1.2.1.1 Add a Milestone With Time, Action Type, Content, Product and Sound

###### 3.1.2.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_TimelinePlan_UC_001_SQ_001<br>
**Description:** The user adds a milestone at 10:00 with action type, content, product and sound; it is stored and listed. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | TimelineEditor | TimelineRepository | TimelineDao | SessionRepository | AuthRepository | SyncEngine | AppStartGate | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Add form open: 10:00, Body, SP1, sound on | Editable; form open (add) | — | Timeline = 0 milestones | — | Planned duration = 3,600 s | — | — | Ready | — |
| 1. Tap Lưu mốc | Capture the tap on Lưu mốc and send the SaveMilestone event<br>*Interface: TimelineViewModel.onEvent* | 1. Receive the event<br>2. parse 10:00 to 600 s, build MilestoneDraft, set busy (internal)<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | Request the save<br>*Interface: TimelineEditor.save* | Receive the save request<br>*Interface: TimelineEditor.save* | — | — | — | — | — | — | — |
| 2. Validate the milestone | — | — | Request the planned duration<br>*Interface: SessionRepository.config* | — | — | Return SessionConfig: 3,600 s<br>*Interface: SessionRepository.config* | — | — | — | — |
| ↳ | — | — | Request the existing milestones<br>*Interface: TimelineRepository.items* | Read the rows and return the milestones<br>*Incoming Interface: TimelineRepository.items*<br>*Outgoing Interface: TimelineDao.items* | Return the rows of the session<br>*Interface: TimelineDao.items* | — | — | — | — | — |
| ↳ | — | — | Check content, range 0–3,600 s and duplicate time (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 3. Store the milestone | — | — | Request the upsert of the milestone<br>*Interface: TimelineRepository.upsert* | 1. Receive the upsert<br>2. Wait for the app start, then read owner id and time<br>3. Write the row<br>4. Request a sync after a successful write<br>*Incoming Interface: TimelineRepository.upsert*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: TimelineDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert or update the row, dirty = true<br>*Interface: TimelineDao.upsert* | — | Return the current owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return when the app start is ready<br>*Interface: AppStartGate.await* | Return the current time<br>*Interface: TimeSource.nowMs* |
| 4. Close the form | Show the message only when the write failed<br>*Interface: TimelineViewModel.effects* | Close the form and clear busy; only on a write failure keep the form open and send storage_failed<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — | — |
| 5. Show the list | Render the list: list shows 10:00 · Body · Giới thiệu sản phẩm SP1 · SP1 · Âm báo bật<br>*Interface: TimelineViewModel.uiState* | 1. Receive the milestones<br>2. Build the row list and publish UiState<br>*Interface: TimelineRepository.observe*<br>*Interface: TimelineViewModel.uiState* | — | Map rows to milestones and sort by time<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: TimelineRepository.observe* | Re-emit the rows after the Room invalidation<br>*Interface: TimelineDao.observe* | — | — | — | — | — |
| → Output State | List shows 1 row 10:00 · Body · Giới thiệu sản phẩm SP1 · SP1 · Âm báo bật | Form closed; 1 row | — | Timeline = 1 milestone stored | — | — | — | — | — | — |

###### 3.1.2.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_001_SQ_001

#### Sequence: LD_TimelinePlan_UC_001_SQ_001 — Add a milestone   (Scenario: LD_TimelinePlan_UC_001_SC_MAIN_001)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=TimelineEditor · P5=TimelineRepository · P6=TimelineDao · P7=SessionRepository · P8=AuthRepository · P9=SyncEngine · P10=AppStartGate · P11=TimeSource
Input States: TimelineScreen = Add form open: 10:00, Body, SP1, sound on; TimelineViewModel = editable, add form open; TimelineRepository = 0 milestones; SessionRepository = Planned duration 3,600 s; AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Lưu mốc" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent SaveMilestone |
| 2.1.1 | TimelineViewModel | TimelineViewModel | parse 10:00 to 600 s, build MilestoneDraft, set busy (internal) | — | self |  | the parser never throws: a text that is not mm:ss gives the form error time_format_invalid, busy is cleared and nothing is saved (A-F06-205) |
| 2.1.2 | TimelineViewModel | TimelineEditor | TimelineEditor.save(sessionId, draft) | String, MilestoneDraft → Result<TimelineItem> | sync |  | busy flag set; main-safe |
| 2.1.2.1 | TimelineEditor | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | planned duration 3,600 s |
| 2.1.2.2 | TimelineEditor | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | existing milestones for the duplicate check |
| 2.1.2.2.1 | TimelineRepository | TimelineDao | TimelineDao.items(sessionId) | String → List<TimelineItemEntity> | sync |  | thread=Dispatchers.IO |
| 2.1.2.3 | TimelineEditor | TimelineEditor | check content, time within 0 to 3,600 s and no duplicate time (internal) | — | self | alt [valid] |  |
| 2.1.2.3.1 | TimelineEditor | TimelineRepository | TimelineRepository.upsert(sessionId, item) | String, TimelineItem → Result<Unit> | sync |  | new id; repeatEverySec = null; phraseId = null; a Room write error is caught in the repository and returned as a StorageFailed failure result, then no sync is requested |
| 2.1.2.3.1.1 | TimelineRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F06-201) |
| 2.1.2.3.1.2 | TimelineRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | current owner id (guest or user id) |
| 2.1.2.3.1.3 | TimelineRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at |
| 2.1.2.3.1.4 | TimelineRepository | TimelineDao | TimelineDao.upsert(entity) | TimelineItemEntity → Unit | sync |  | thread=Dispatchers.IO; dirty = true; Output: TimelineRepository = 1 milestone stored |
| 2.1.2.3.1.5 | TimelineRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2.3.2 | — | — | — | — | — | else [invalid] | see the EXCEPTION scenarios |
| 2.1.2.3.3 | TimelineEditor | TimelineEditor | return Result.failure(TimelineError) (internal) | — | self |  |  |
| 2.1.2.3.4 | — | — | — | — | — | end |  |
| 2.1.3 | TimelineViewModel | TimelineViewModel | check the result of the command (internal) | — | self | alt [success] | main-safe |
| 2.1.3.1 | TimelineViewModel | TimelineViewModel | close the form and clear busy (internal) | — | self |  | Output: TimelineViewModel = form closed |
| 2.1.3.2 | — | — | — | — | — | else [StorageFailed] | the Room write failed, the repository returned a failure result and nothing was stored (A-F06-204) |
| 2.1.3.3 | TimelineViewModel | TimelineViewModel | keep the form open with the typed values and clear busy (internal) | — | self |  | Output on failure only, the form is not closed |
| 2.1.3.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("storage_failed"); thread=Main |
| 2.1.3.5 | — | — | — | — | — | end |  |
| 3 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT; emitted only after a successful write |
| 3.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 3.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | thread=Main (collector in viewModelScope) |
| 3.2.1 | TimelineViewModel | TimelineViewModel | build the TimelineRowUi list and publish UiState (internal) | — | self |  | Output: TimelineViewModel = 1 row |
| 3.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = list shows 10:00 · Body · Giới thiệu sản phẩm SP1 · SP1 · Âm báo bật; 1 s budget ends |

#### 3.1.2.2 Alternate Scenario

##### 3.1.2.2.1 Re-Sort the List When the Time of a Milestone Is Edited

###### 3.1.2.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_TimelinePlan_UC_001_SQ_002<br>
**Description:** The user changes the time of the 10:00 milestone to 25:00; the list is re-sorted. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | TimelineEditor | TimelineRepository | TimelineDao | SessionRepository | AuthRepository | SyncEngine | AppStartGate | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Edit form open for 10:00, time 25:00 | Editable; form open (edit) | — | Timeline = 2 milestones (600 s, 1,200 s) | — | Planned duration = 3,600 s | — | — | Ready | — |
| 1. Tap Lưu mốc | Capture the tap on Lưu mốc and send the SaveMilestone event<br>*Interface: TimelineViewModel.onEvent* | 1. Receive the event<br>2. parse 25:00 to 1,500 s, keep the milestone id, build MilestoneDraft, set busy (internal)<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | Request the save<br>*Interface: TimelineEditor.save* | Receive the save request<br>*Interface: TimelineEditor.save* | — | — | — | — | — | — | — |
| 2. Validate the milestone | — | — | Request the planned duration<br>*Interface: SessionRepository.config* | — | — | Return SessionConfig: 3,600 s<br>*Interface: SessionRepository.config* | — | — | — | — |
| ↳ | — | — | Request the existing milestones<br>*Interface: TimelineRepository.items* | Read the rows and return the milestones<br>*Incoming Interface: TimelineRepository.items*<br>*Outgoing Interface: TimelineDao.items* | Return the 2 rows of the session<br>*Interface: TimelineDao.items* | — | — | — | — | — |
| ↳ | — | — | Check 1,500 s in range; exclude the edited id from the duplicate check (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 3. Store the milestone | — | — | Request the upsert of the milestone<br>*Interface: TimelineRepository.upsert* | 1. Receive the upsert<br>2. Wait for the app start, then read owner id and time<br>3. Write the row<br>4. Request a sync after a successful write<br>*Incoming Interface: TimelineRepository.upsert*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: TimelineDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert or update the row, dirty = true<br>*Interface: TimelineDao.upsert* | — | Return the current owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return when the app start is ready<br>*Interface: AppStartGate.await* | Return the current time<br>*Interface: TimeSource.nowMs* |
| 4. Close the form | Show the message only when the write failed<br>*Interface: TimelineViewModel.effects* | Close the form and clear busy; only on a write failure keep the form open and send storage_failed<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — | — |
| 5. Show the list | Render the list: list shows 20:00 first and 25:00 second<br>*Interface: TimelineViewModel.uiState* | 1. Receive the milestones<br>2. Build the row list and publish UiState<br>*Interface: TimelineRepository.observe*<br>*Interface: TimelineViewModel.uiState* | — | Map rows to milestones and sort by time<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: TimelineRepository.observe* | Re-emit the rows after the Room invalidation<br>*Interface: TimelineDao.observe* | — | — | — | — | — |
| → Output State | List shows 20:00 first and 25:00 second | Form closed; rows ordered 20:00, 25:00 | — | Timeline = 2 milestones, edited time 1,500 s | — | — | — | — | — | — |

###### 3.1.2.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_001_SQ_002

#### Sequence: LD_TimelinePlan_UC_001_SQ_002 — Edit the time and re-sort   (Scenario: LD_TimelinePlan_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=TimelineEditor · P5=TimelineRepository · P6=TimelineDao · P7=SessionRepository · P8=AuthRepository · P9=SyncEngine · P10=AppStartGate · P11=TimeSource
Input States: TimelineScreen = Edit form open for 10:00, time 25:00; TimelineViewModel = editable, edit form open for the 10:00 milestone, time 25:00; TimelineRepository = 2 milestones; SessionRepository = Planned duration 3,600 s; AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Lưu mốc" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent SaveMilestone |
| 2.1.1 | TimelineViewModel | TimelineViewModel | parse 25:00 to 1,500 s, keep the milestone id, build MilestoneDraft, set busy (internal) | — | self |  | the parser never throws: a text that is not mm:ss gives the form error time_format_invalid, busy is cleared and nothing is saved (A-F06-205) |
| 2.1.2 | TimelineViewModel | TimelineEditor | TimelineEditor.save(sessionId, draft) | String, MilestoneDraft → Result<TimelineItem> | sync |  | busy flag set; main-safe |
| 2.1.2.1 | TimelineEditor | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | planned duration 3,600 s |
| 2.1.2.2 | TimelineEditor | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | existing milestones at 600 s and 1,200 s |
| 2.1.2.2.1 | TimelineRepository | TimelineDao | TimelineDao.items(sessionId) | String → List<TimelineItemEntity> | sync |  | thread=Dispatchers.IO |
| 2.1.2.3 | TimelineEditor | TimelineEditor | check 1,500 s within 0 to 3,600 s; the edited id is excluded from the duplicate check (internal) | — | self | alt [valid] |  |
| 2.1.2.3.1 | TimelineEditor | TimelineRepository | TimelineRepository.upsert(sessionId, item) | String, TimelineItem → Result<Unit> | sync |  | same id; atSeconds changes from 600 to 1,500; other fields unchanged; a Room write error is caught in the repository and returned as a StorageFailed failure result, then no sync is requested |
| 2.1.2.3.1.1 | TimelineRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F06-201) |
| 2.1.2.3.1.2 | TimelineRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | current owner id (guest or user id) |
| 2.1.2.3.1.3 | TimelineRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at |
| 2.1.2.3.1.4 | TimelineRepository | TimelineDao | TimelineDao.upsert(entity) | TimelineItemEntity → Unit | sync |  | thread=Dispatchers.IO; dirty = true; Output: TimelineRepository = 2 milestones, edited time 1,500 s |
| 2.1.2.3.1.5 | TimelineRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2.3.2 | — | — | — | — | — | end |  |
| 2.1.3 | TimelineViewModel | TimelineViewModel | check the result of the command (internal) | — | self | alt [success] | main-safe |
| 2.1.3.1 | TimelineViewModel | TimelineViewModel | close the form and clear busy (internal) | — | self |  | Output: TimelineViewModel = form closed |
| 2.1.3.2 | — | — | — | — | — | else [StorageFailed] | the Room write failed, the repository returned a failure result and nothing was stored (A-F06-204) |
| 2.1.3.3 | TimelineViewModel | TimelineViewModel | keep the form open with the typed values and clear busy (internal) | — | self |  | Output on failure only, the form is not closed |
| 2.1.3.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("storage_failed"); thread=Main |
| 2.1.3.5 | — | — | — | — | — | end |  |
| 3 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT; emitted only after a successful write |
| 3.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 3.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | thread=Main (collector in viewModelScope) |
| 3.2.1 | TimelineViewModel | TimelineViewModel | build the TimelineRowUi list and publish UiState (internal) | — | self |  | Output: TimelineViewModel = rows ordered 20:00, 25:00 |
| 3.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = list shows 20:00 first and 25:00 second; 1 s budget ends |

##### 3.1.2.2.2 Turn the Sound Off for a Milestone

###### 3.1.2.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_TimelinePlan_UC_001_SQ_003<br>
**Description:** The user switches the Âm báo toggle of a milestone off; only the sound flag changes. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | TimelineEditor | TimelineRepository | TimelineDao | AuthRepository | SyncEngine | AppStartGate | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Row 10:00 shows Âm báo bật | Editable | — | Timeline = 1 milestone, sound on | — | — | — | Ready | — |
| 1. Switch the toggle | Capture the toggle and send the ToggleSound event<br>*Interface: TimelineViewModel.onEvent* | Receive the event and set busy<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | Request the sound change<br>*Interface: TimelineEditor.setSound* | Receive the request<br>*Interface: TimelineEditor.setSound* | — | — | — | — | — | — |
| 2. Find the milestone | — | — | Request the existing milestones<br>*Interface: TimelineRepository.items* | Read the rows and return the milestones<br>*Incoming Interface: TimelineRepository.items*<br>*Outgoing Interface: TimelineDao.items* | Return the rows of the session<br>*Interface: TimelineDao.items* | — | — | — | — |
| ↳ | — | — | Copy the milestone with sound off; only when it no longer exists return NotFound (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 3. Store the change | — | — | Request the upsert of the changed milestone<br>*Interface: TimelineRepository.upsert* | 1. Receive the upsert<br>2. Wait for the app start, then read owner id and time<br>3. Write the row<br>4. Request a sync after a successful write<br>*Incoming Interface: TimelineRepository.upsert*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: TimelineDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert or update the row, dirty = true<br>*Interface: TimelineDao.upsert* | Return the current owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return when the app start is ready<br>*Interface: AppStartGate.await* | Return the current time<br>*Interface: TimeSource.nowMs* |
| 4. Clear busy | Show the message only when the write failed<br>*Interface: TimelineViewModel.effects* | Clear busy and, when not found, show no message; only on a write failure send storage_failed<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — |
| 5. Show the row | Render the row with Âm báo tắt<br>*Interface: TimelineViewModel.uiState* | 1. Receive the milestones<br>2. Build the row list and publish UiState<br>*Interface: TimelineRepository.observe*<br>*Interface: TimelineViewModel.uiState* | — | Map rows to milestones and sort by time<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: TimelineRepository.observe* | Re-emit the rows after the Room invalidation<br>*Interface: TimelineDao.observe* | — | — | — | — |
| → Output State | Row shows Âm báo tắt | Idle; row 10:00 with sound off | — | sound = off; time, action type, content, product unchanged | — | — | — | — | — |

###### 3.1.2.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_001_SQ_003

#### Sequence: LD_TimelinePlan_UC_001_SQ_003 — Turn the sound off for a milestone   (Scenario: LD_TimelinePlan_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=TimelineEditor · P5=TimelineRepository · P6=TimelineDao · P7=AuthRepository · P8=SyncEngine · P9=AppStartGate · P10=TimeSource
Input States: TimelineScreen = Row 10:00 shows Âm báo bật; TimelineViewModel = editable, list shows the 10:00 row with sound on; TimelineRepository = 1 milestone, sound on; AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | switch the toggle "Âm báo" of the 10:00 row to off | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent ToggleSound(itemId, on = false) |
| 2.1.1 | TimelineViewModel | TimelineEditor | TimelineEditor.setSound(sessionId, itemId, on) | String, String, Boolean → Result<Unit> | sync |  | busy flag set; main-safe |
| 2.1.1.1 | TimelineEditor | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | find the milestone by id |
| 2.1.1.1.1 | TimelineRepository | TimelineDao | TimelineDao.items(sessionId) | String → List<TimelineItemEntity> | sync |  | thread=Dispatchers.IO |
| 2.1.1.2 | TimelineEditor | TimelineEditor | look for the milestone by id in the returned list (internal) | — | self | alt [milestone found] |  |
| 2.1.1.2.1 | TimelineEditor | TimelineEditor | copy the milestone with sound = false, other fields unchanged (internal) | — | self |  |  |
| 2.1.1.2.2 | TimelineEditor | TimelineRepository | TimelineRepository.upsert(sessionId, item) | String, TimelineItem → Result<Unit> | sync |  | same id; only sound changes; a Room write error is caught in the repository and returned as a StorageFailed failure result, then no sync is requested |
| 2.1.1.2.2.1 | TimelineRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F06-201) |
| 2.1.1.2.2.2 | TimelineRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | current owner id (guest or user id) |
| 2.1.1.2.2.3 | TimelineRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at |
| 2.1.1.2.2.4 | TimelineRepository | TimelineDao | TimelineDao.upsert(entity) | TimelineItemEntity → Unit | sync |  | thread=Dispatchers.IO; dirty = true; Output: TimelineRepository = 1 milestone, sound off |
| 2.1.1.2.2.5 | TimelineRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.1.2.3 | — | — | — | — | — | else [not found] |  |
| 2.1.1.2.4 | TimelineEditor | TimelineEditor | return a NotFound failure result, nothing is written (internal) | — | self |  |  |
| 2.1.1.2.5 | — | — | — | — | — | end |  |
| 2.1.2 | TimelineViewModel | TimelineViewModel | check the result of the command (internal) | — | self | alt [success] | main-safe |
| 2.1.2.1 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | Output: TimelineViewModel = idle |
| 2.1.2.2 | — | — | — | — | — | else [NotFound] | the milestone no longer exists (A-F06-204) |
| 2.1.2.3 | TimelineViewModel | TimelineViewModel | clear busy and show no message, the list follows the table (internal) | — | self |  |  |
| 2.1.2.4 | — | — | — | — | — | else [StorageFailed] | the Room write failed, the repository returned a failure result and nothing was stored (A-F06-204) |
| 2.1.2.5 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | the list stays as before |
| 2.1.2.6 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("storage_failed"); thread=Main |
| 2.1.2.7 | — | — | — | — | — | end |  |
| 3 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT; emitted only after a successful write |
| 3.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 3.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | thread=Main (collector in viewModelScope) |
| 3.2.1 | TimelineViewModel | TimelineViewModel | build the TimelineRowUi list and publish UiState (internal) | — | self |  | Output: TimelineViewModel = row 10:00 with sound off |
| 3.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = row shows 10:00 · Body · Giới thiệu sản phẩm SP1 · SP1 · Âm báo tắt; 1 s budget ends |

##### 3.1.2.2.3 Delete a Milestone

###### 3.1.2.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_TimelinePlan_UC_001_SQ_004<br>
**Description:** The user deletes the 10:00 milestone; it is removed at once and 20:00 stays. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | TimelineEditor | TimelineRepository | TimelineDao | SyncEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Rows 10:00 and 20:00 | Editable | — | Timeline = 2 milestones | — | — | — |
| 1. Tap Xóa mốc | Capture the tap on Xóa mốc and send the DeleteMilestone event<br>*Interface: TimelineViewModel.onEvent* | Receive the event and set busy<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — |
| ↳ | — | Request the deletion<br>*Interface: TimelineEditor.delete* | Receive the request<br>*Interface: TimelineEditor.delete* | — | — | — | — |
| 2. Delete the row | — | — | Request the deletion of the milestone<br>*Interface: TimelineRepository.delete* | 1. Receive the deletion<br>2. Read the time<br>3. Mark the row deleted<br>4. Request a sync after a successful write<br>*Incoming Interface: TimelineRepository.delete*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: TimelineDao.softDelete*<br>*Outgoing Interface: SyncEngine.requestSync* | Set deleted_at on the row, dirty = true<br>*Interface: TimelineDao.softDelete* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* |
| 3. Clear busy | Show the message only when the write failed<br>*Interface: TimelineViewModel.effects* | Clear busy and, when not found, show no message; only on a write failure send storage_failed<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — |
| 4. Show the list | Render the list without the 10:00 row<br>*Interface: TimelineViewModel.uiState* | 1. Receive the milestones<br>2. Build the row list and publish UiState<br>*Interface: TimelineRepository.observe*<br>*Interface: TimelineViewModel.uiState* | — | Map rows to milestones and sort by time<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: TimelineRepository.observe* | Re-emit the rows after the Room invalidation<br>*Interface: TimelineDao.observe* | — | — |
| → Output State | List shows only the 20:00 row | Idle; 1 row | — | Timeline = 1 milestone (20:00); 10:00 row marked deleted | — | — | — |

###### 3.1.2.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_001_SQ_004

#### Sequence: LD_TimelinePlan_UC_001_SQ_004 — Delete a milestone   (Scenario: LD_TimelinePlan_UC_001_SC_ALTERNATE_003)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=TimelineEditor · P5=TimelineRepository · P6=TimelineDao · P7=SyncEngine · P8=TimeSource
Input States: TimelineScreen = Rows 10:00 and 20:00; TimelineViewModel = editable, list shows 10:00 and 20:00; TimelineRepository = 2 milestones
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Xóa mốc" of the 10:00 row | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent DeleteMilestone(itemId) |
| 2.1.1 | TimelineViewModel | TimelineEditor | TimelineEditor.delete(sessionId, itemId) | String, String → Result<Unit> | sync |  | busy flag set; main-safe |
| 2.1.1.1 | TimelineEditor | TimelineRepository | TimelineRepository.delete(sessionId, itemId) | String, String → Result<Unit> | sync |  | soft delete (deleted_at); a Room write error gives StorageFailed, 0 rows changed gives NotFound, then no sync is requested |
| 2.1.1.1.1 | TimelineRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at and deleted_at |
| 2.1.1.1.2 | TimelineRepository | TimelineDao | TimelineDao.softDelete(sessionId, itemId, nowMs) | String, String, Long → Int | sync |  | thread=Dispatchers.IO; sets deleted_at, dirty = true; returns 1 row; Output: TimelineRepository = 1 milestone (20:00) |
| 2.1.1.1.3 | TimelineRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2 | TimelineViewModel | TimelineViewModel | check the result of the command (internal) | — | self | alt [success] | main-safe |
| 2.1.2.1 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | Output: TimelineViewModel = idle |
| 2.1.2.2 | — | — | — | — | — | else [NotFound] | the milestone no longer exists (A-F06-204) |
| 2.1.2.3 | TimelineViewModel | TimelineViewModel | clear busy and show no message, the list follows the table (internal) | — | self |  |  |
| 2.1.2.4 | — | — | — | — | — | else [StorageFailed] | the Room write failed, the repository returned a failure result and nothing was stored (A-F06-204) |
| 2.1.2.5 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | the list stays as before |
| 2.1.2.6 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("storage_failed"); thread=Main |
| 2.1.2.7 | — | — | — | — | — | end |  |
| 3 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT; emitted only after a successful write |
| 3.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 3.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | thread=Main (collector in viewModelScope) |
| 3.2.1 | TimelineViewModel | TimelineViewModel | build the TimelineRowUi list and publish UiState (internal) | — | self |  | Output: TimelineViewModel = row 20:00 only |
| 3.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = list shows only 20:00 · Urgency · Chốt đơn · Âm báo bật; 1 s budget ends |

#### 3.1.2.3 Edge Scenario

##### 3.1.2.3.1 Accept a Milestone at the End of the Planned Duration

###### 3.1.2.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_TimelinePlan_UC_001_SQ_005<br>
**Description:** The user adds a milestone at 60:00, equal to the planned duration; it is accepted. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | TimelineEditor | TimelineRepository | TimelineDao | SessionRepository | AuthRepository | SyncEngine | AppStartGate | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Add form open: 60:00, Outro, no product, sound on | Editable; form open (add) | — | Timeline = 0 milestones | — | Planned duration = 3,600 s | — | — | Ready | — |
| 1. Tap Lưu mốc | Capture the tap on Lưu mốc and send the SaveMilestone event<br>*Interface: TimelineViewModel.onEvent* | 1. Receive the event<br>2. parse 60:00 to 3,600 s, build MilestoneDraft, set busy (internal)<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | Request the save<br>*Interface: TimelineEditor.save* | Receive the save request<br>*Interface: TimelineEditor.save* | — | — | — | — | — | — | — |
| 2. Validate the milestone | — | — | Request the planned duration<br>*Interface: SessionRepository.config* | — | — | Return SessionConfig: 3,600 s<br>*Interface: SessionRepository.config* | — | — | — | — |
| ↳ | — | — | Request the existing milestones<br>*Interface: TimelineRepository.items* | Read the rows and return the milestones<br>*Incoming Interface: TimelineRepository.items*<br>*Outgoing Interface: TimelineDao.items* | Return no row<br>*Interface: TimelineDao.items* | — | — | — | — | — |
| ↳ | — | — | Check 3,600 s within 0 to 3,600 s (upper bound included) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 3. Store the milestone | — | — | Request the upsert of the milestone<br>*Interface: TimelineRepository.upsert* | 1. Receive the upsert<br>2. Wait for the app start, then read owner id and time<br>3. Write the row<br>4. Request a sync after a successful write<br>*Incoming Interface: TimelineRepository.upsert*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: TimelineDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert or update the row, dirty = true<br>*Interface: TimelineDao.upsert* | — | Return the current owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return when the app start is ready<br>*Interface: AppStartGate.await* | Return the current time<br>*Interface: TimeSource.nowMs* |
| 4. Close the form | Show the message only when the write failed<br>*Interface: TimelineViewModel.effects* | Close the form and clear busy; only on a write failure keep the form open and send storage_failed<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — | — |
| 5. Show the list | Render the list: list shows 60:00 · Outro · Chào kết thúc phiên · Âm báo bật<br>*Interface: TimelineViewModel.uiState* | 1. Receive the milestones<br>2. Build the row list and publish UiState<br>*Interface: TimelineRepository.observe*<br>*Interface: TimelineViewModel.uiState* | — | Map rows to milestones and sort by time<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: TimelineRepository.observe* | Re-emit the rows after the Room invalidation<br>*Interface: TimelineDao.observe* | — | — | — | — | — |
| → Output State | List shows 60:00 · Outro · Chào kết thúc phiên · Âm báo bật | Form closed; 1 row | — | Timeline = 1 milestone at 3,600 s | — | — | — | — | — | — |

###### 3.1.2.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_001_SQ_005

#### Sequence: LD_TimelinePlan_UC_001_SQ_005 — Accept a milestone at the planned end   (Scenario: LD_TimelinePlan_UC_001_SC_EDGE_001)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=TimelineEditor · P5=TimelineRepository · P6=TimelineDao · P7=SessionRepository · P8=AuthRepository · P9=SyncEngine · P10=AppStartGate · P11=TimeSource
Input States: TimelineScreen = Add form open: 60:00, Outro, no product, sound on; TimelineViewModel = editable, add form open at 60:00; TimelineRepository = 0 milestones; SessionRepository = Planned duration 3,600 s; AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Lưu mốc" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent SaveMilestone |
| 2.1.1 | TimelineViewModel | TimelineViewModel | parse 60:00 to 3,600 s, build MilestoneDraft, set busy (internal) | — | self |  | the parser never throws: a text that is not mm:ss gives the form error time_format_invalid, busy is cleared and nothing is saved (A-F06-205) |
| 2.1.2 | TimelineViewModel | TimelineEditor | TimelineEditor.save(sessionId, draft) | String, MilestoneDraft → Result<TimelineItem> | sync |  | busy flag set; main-safe |
| 2.1.2.1 | TimelineEditor | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | planned duration 3,600 s |
| 2.1.2.2 | TimelineEditor | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | no existing milestone |
| 2.1.2.2.1 | TimelineRepository | TimelineDao | TimelineDao.items(sessionId) | String → List<TimelineItemEntity> | sync |  | thread=Dispatchers.IO |
| 2.1.2.3 | TimelineEditor | TimelineEditor | check 3,600 s equals the planned end, so it is accepted (inclusive upper bound) (internal) | — | self | alt [valid] |  |
| 2.1.2.3.1 | TimelineEditor | TimelineRepository | TimelineRepository.upsert(sessionId, item) | String, TimelineItem → Result<Unit> | sync |  | new id; atSeconds = 3,600; no product; a Room write error is caught in the repository and returned as a StorageFailed failure result, then no sync is requested |
| 2.1.2.3.1.1 | TimelineRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F06-201) |
| 2.1.2.3.1.2 | TimelineRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | current owner id (guest or user id) |
| 2.1.2.3.1.3 | TimelineRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at |
| 2.1.2.3.1.4 | TimelineRepository | TimelineDao | TimelineDao.upsert(entity) | TimelineItemEntity → Unit | sync |  | thread=Dispatchers.IO; dirty = true; Output: TimelineRepository = 1 milestone stored |
| 2.1.2.3.1.5 | TimelineRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2.3.2 | — | — | — | — | — | end |  |
| 2.1.3 | TimelineViewModel | TimelineViewModel | check the result of the command (internal) | — | self | alt [success] | main-safe |
| 2.1.3.1 | TimelineViewModel | TimelineViewModel | close the form and clear busy (internal) | — | self |  | Output: TimelineViewModel = form closed |
| 2.1.3.2 | — | — | — | — | — | else [StorageFailed] | the Room write failed, the repository returned a failure result and nothing was stored (A-F06-204) |
| 2.1.3.3 | TimelineViewModel | TimelineViewModel | keep the form open with the typed values and clear busy (internal) | — | self |  | Output on failure only, the form is not closed |
| 2.1.3.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("storage_failed"); thread=Main |
| 2.1.3.5 | — | — | — | — | — | end |  |
| 3 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT; emitted only after a successful write |
| 3.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 3.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | thread=Main (collector in viewModelScope) |
| 3.2.1 | TimelineViewModel | TimelineViewModel | build the TimelineRowUi list and publish UiState (internal) | — | self |  | Output: TimelineViewModel = 1 row |
| 3.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = list shows 60:00 · Outro · Chào kết thúc phiên · Âm báo bật; 1 s budget ends |

#### 3.1.2.4 Exception Scenario

##### 3.1.2.4.1 Reject a Milestone Later Than the Planned Duration

###### 3.1.2.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_TimelinePlan_UC_001_SQ_006<br>
**Description:** The user saves a milestone at 61:00 in a 60-minute session; it is rejected with a message. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | TimelineEditor | TimelineRepository | TimelineDao | SessionRepository |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Add form open: 61:00 | Editable; form open (add) | — | Timeline = 0 milestones | — | Planned duration = 3,600 s |
| 1. Tap Lưu mốc | Capture the tap on Lưu mốc and send the SaveMilestone event<br>*Interface: TimelineViewModel.onEvent* | 1. Receive the event<br>2. parse 61:00 to 3,660 s, build MilestoneDraft, set busy (internal)<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — |
| ↳ | — | Request the save<br>*Interface: TimelineEditor.save* | Receive the save request<br>*Interface: TimelineEditor.save* | — | — | — |
| 2. Validate the milestone | — | — | Request the planned duration<br>*Interface: SessionRepository.config* | — | — | Return SessionConfig: 3,600 s<br>*Interface: SessionRepository.config* |
| ↳ | — | — | Request the existing milestones<br>*Interface: TimelineRepository.items* | Read the rows and return the milestones<br>*Incoming Interface: TimelineRepository.items*<br>*Outgoing Interface: TimelineDao.items* | Return no row<br>*Interface: TimelineDao.items* | — |
| ↳ | — | — | Check 3,660 s against the range 0–3,600 s (internal)<br>*Interface: Not needed* | — | — | — |
| 3. Reject the milestone | Show the message inside the open form<br>*Interface: TimelineViewModel.uiState* | Keep the form open, set the message "Thời điểm mốc phải nằm trong 00:00–60:00", clear busy, publish UiState<br>*Interface: TimelineViewModel.uiState* | Return the failure TimelineError.TimeOutOfRange(3,600); nothing is written (internal)<br>*Interface: Not needed* | — | — | — |
| → Output State | Form shows "Thời điểm mốc phải nằm trong 00:00–60:00" | Form open with message | — | Timeline = 0 milestones (unchanged) | — | — |

###### 3.1.2.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_001_SQ_006

#### Sequence: LD_TimelinePlan_UC_001_SQ_006 — Reject a milestone later than the planned duration   (Scenario: LD_TimelinePlan_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=TimelineEditor · P5=TimelineRepository · P6=TimelineDao · P7=SessionRepository
Input States: TimelineScreen = Add form open: 61:00; TimelineViewModel = editable, add form open at 61:00; TimelineRepository = 0 milestones; SessionRepository = Planned duration 3,600 s
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Lưu mốc" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent SaveMilestone |
| 2.1.1 | TimelineViewModel | TimelineViewModel | parse 61:00 to 3,660 s, build MilestoneDraft, set busy (internal) | — | self |  | the parser never throws: a text that is not mm:ss gives the form error time_format_invalid, busy is cleared and nothing is saved (A-F06-205) |
| 2.1.2 | TimelineViewModel | TimelineEditor | TimelineEditor.save(sessionId, draft) | String, MilestoneDraft → Result<TimelineItem> | sync |  | busy flag set; main-safe |
| 2.1.2.1 | TimelineEditor | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | planned duration 3,600 s |
| 2.1.2.2 | TimelineEditor | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | no existing milestone |
| 2.1.2.2.1 | TimelineRepository | TimelineDao | TimelineDao.items(sessionId) | String → List<TimelineItemEntity> | sync |  | thread=Dispatchers.IO; Output: TimelineRepository = 0 milestones (unchanged) |
| 2.1.2.3 | TimelineEditor | TimelineEditor | check 3,660 s against the range 0 to 3,600 s (internal) | — | self | alt [3,660 s is greater than the planned 3,600 s] |  |
| 2.1.2.3.1 | TimelineEditor | TimelineEditor | return Result.failure(TimelineError.TimeOutOfRange(3,600)); the error is detected here and nothing is written (internal) | — | self |  |  |
| 2.1.2.3.2 | — | — | — | — | — | end |  |
| 2.1.3 | TimelineViewModel | TimelineViewModel | handle the failure: keep the form open, set the form error "Thời điểm mốc phải nằm trong 00:00–60:00", clear busy (internal) | — | self |  | Output: TimelineViewModel = form open with message |
| 2.1.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = form shows the message; 1 s budget ends |

##### 3.1.2.4.2 Reject a Second Milestone at the Same Time

###### 3.1.2.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_001_SC_EXCEPTION_002<br>
**Sequence ID:** LD_TimelinePlan_UC_001_SQ_007<br>
**Description:** The user saves a milestone at 10:00 where one already exists; it is rejected with a message. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | TimelineEditor | TimelineRepository | TimelineDao | SessionRepository |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Add form open: 10:00 | Editable; form open (add) | — | Timeline = 1 milestone at 600 s | — | Planned duration = 3,600 s |
| 1. Tap Lưu mốc | Capture the tap on Lưu mốc and send the SaveMilestone event<br>*Interface: TimelineViewModel.onEvent* | 1. Receive the event<br>2. parse 10:00 to 600 s, build MilestoneDraft, set busy (internal)<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — |
| ↳ | — | Request the save<br>*Interface: TimelineEditor.save* | Receive the save request<br>*Interface: TimelineEditor.save* | — | — | — |
| 2. Validate the milestone | — | — | Request the planned duration<br>*Interface: SessionRepository.config* | — | — | Return SessionConfig: 3,600 s<br>*Interface: SessionRepository.config* |
| ↳ | — | — | Request the existing milestones<br>*Interface: TimelineRepository.items* | Read the rows and return the milestones<br>*Incoming Interface: TimelineRepository.items*<br>*Outgoing Interface: TimelineDao.items* | Return the row at 600 s<br>*Interface: TimelineDao.items* | — |
| ↳ | — | — | Check the range and look for another milestone at 600 s (internal)<br>*Interface: Not needed* | — | — | — |
| 3. Reject the milestone | Show the message inside the open form<br>*Interface: TimelineViewModel.uiState* | Keep the form open, set the message "Đã có mốc ở thời điểm này", clear busy, publish UiState<br>*Interface: TimelineViewModel.uiState* | Return the failure TimelineError.DuplicateTime; nothing is written (internal)<br>*Interface: Not needed* | — | — | — |
| → Output State | Form shows "Đã có mốc ở thời điểm này" | Form open with message | — | Timeline = 1 milestone at 600 s (unchanged) | — | — |

###### 3.1.2.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_001_SQ_007

#### Sequence: LD_TimelinePlan_UC_001_SQ_007 — Reject a second milestone at the same time   (Scenario: LD_TimelinePlan_UC_001_SC_EXCEPTION_002)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=TimelineEditor · P5=TimelineRepository · P6=TimelineDao · P7=SessionRepository
Input States: TimelineScreen = Add form open: 10:00; TimelineViewModel = editable, add form open at 10:00; TimelineRepository = 1 milestone at 600 s; SessionRepository = Planned duration 3,600 s
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Lưu mốc" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent SaveMilestone |
| 2.1.1 | TimelineViewModel | TimelineViewModel | parse 10:00 to 600 s, build MilestoneDraft, set busy (internal) | — | self |  | the parser never throws: a text that is not mm:ss gives the form error time_format_invalid, busy is cleared and nothing is saved (A-F06-205) |
| 2.1.2 | TimelineViewModel | TimelineEditor | TimelineEditor.save(sessionId, draft) | String, MilestoneDraft → Result<TimelineItem> | sync |  | busy flag set; main-safe |
| 2.1.2.1 | TimelineEditor | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | planned duration 3,600 s |
| 2.1.2.2 | TimelineEditor | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | existing milestone at 600 s |
| 2.1.2.2.1 | TimelineRepository | TimelineDao | TimelineDao.items(sessionId) | String → List<TimelineItemEntity> | sync |  | thread=Dispatchers.IO; Output: TimelineRepository = 1 milestone at 600 s (unchanged) |
| 2.1.2.3 | TimelineEditor | TimelineEditor | check the range and look for another non-repeat milestone at 600 s (internal) | — | self | alt [a non-repeat milestone already exists at 600 s] |  |
| 2.1.2.3.1 | TimelineEditor | TimelineEditor | return Result.failure(TimelineError.DuplicateTime); the error is detected here and nothing is written (internal) | — | self |  |  |
| 2.1.2.3.2 | — | — | — | — | — | end |  |
| 2.1.3 | TimelineViewModel | TimelineViewModel | handle the failure: keep the form open, set the form error "Đã có mốc ở thời điểm này", clear busy (internal) | — | self |  | Output: TimelineViewModel = form open with message |
| 2.1.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = form shows the message; 1 s budget ends |

---

### 3.1.3 TimelinePlan – Apply a Template Frame

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_TimelinePlan_UC_002<br>
**Description:** The SW shall apply with one tap the template frame of the session type to the timeline of the session, scaled to the planned duration, shall relate each product milestone to a product of the session, and shall add the default repeat milestone of the TPBVSK mandatory phrase when the session has a TPBVSK product.

#### 3.1.3.1 Main Scenario

##### 3.1.3.1.1 Apply the Sales Frame to a 60-Minute Session With Two Products

###### 3.1.3.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_TimelinePlan_UC_002_SQ_001<br>
**Description:** The user applies the sales frame to a 60-minute session with two products; 5 milestones are stored and listed. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | TemplateFramePlanner | TimelineRepository | TimelineDao | SessionRepository | ProductRepository | AuthRepository | SyncEngine | AppStartGate | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Empty list; Áp dụng khung mẫu shown | Editable | — | Timeline = 0 milestones | — | Sales, 3,600 s | 2 products SP1, SP2 (not TPBVSK) | — | — | Ready | — | — |
| 1. Tap Áp dụng khung mẫu | Capture the tap on Áp dụng khung mẫu and send the ApplyFrame event<br>*Interface: TimelineViewModel.onEvent* | Receive the event and set busy<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the frame<br>*Interface: TemplateFramePlanner.apply* | Receive the request<br>*Interface: TemplateFramePlanner.apply* | — | — | — | — | — | — | — | — | — |
| 2. Read the session | — | — | Request session type and planned duration<br>*Interface: SessionRepository.config* | — | — | Return SessionConfig: sales, 3,600 s<br>*Interface: SessionRepository.config* | — | — | — | — | — | — |
| ↳ | — | — | Request the products<br>*Interface: ProductRepository.products* | — | — | — | Return SP1 and SP2 (not TPBVSK)<br>*Interface: ProductRepository.products* | — | — | — | — | — |
| 3. Compute the frame | — | — | Request the Default dispatcher<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | Provide the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | Compute Hook 0, Body SP1 180, Body SP2 1,620, Urgency 3,060, Outro 3,420 s; no repeat milestone (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 5. Store the frame | — | — | Request the replacement of the non-repeat milestones<br>*Interface: TimelineRepository.replaceNonRepeat* | 1. Receive the replacement<br>2. Wait for the app start, then read owner id and time<br>3. Write in one transaction<br>4. Request a sync after a successful write<br>*Incoming Interface: TimelineRepository.replaceNonRepeat*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: TimelineDao.replaceNonRepeat*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the 5 frame rows in one transaction<br>*Interface: TimelineDao.replaceNonRepeat* | — | — | Return the current owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return when the app start is ready<br>*Interface: AppStartGate.await* | Return the current time<br>*Interface: TimeSource.nowMs* | — |
| 6. Clear busy | Show the message only when the write failed<br>*Interface: TimelineViewModel.effects* | Clear busy; only on a write failure send storage_failed<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — | — | — | — |
| 7. Show the list | Render 00:00 Hook, 03:00 Body SP1, 27:00 Body SP2, 51:00 Urgency, 57:00 Outro<br>*Interface: TimelineViewModel.uiState* | 1. Receive the milestones<br>2. Build the row list and publish UiState<br>*Interface: TimelineRepository.observe*<br>*Interface: TimelineViewModel.uiState* | — | Map rows to milestones and sort by time<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: TimelineRepository.observe* | Re-emit the rows after the Room invalidation<br>*Interface: TimelineDao.observe* | — | — | — | — | — | — | — |
| → Output State | List shows 5 rows with Âm báo bật | Idle; 5 rows | — | Timeline = 5 milestones, all sound on | — | — | — | — | — | — | — | — |

###### 3.1.3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_002_SQ_001

#### Sequence: LD_TimelinePlan_UC_002_SQ_001 — Apply the sales frame, 2 products   (Scenario: LD_TimelinePlan_UC_002_SC_MAIN_001)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=TemplateFramePlanner · P5=TimelineRepository · P6=TimelineDao · P7=SessionRepository · P8=ProductRepository · P9=AuthRepository · P10=SyncEngine · P11=AppStartGate · P12=TimeSource · P13=AppDispatchers
Input States: TimelineScreen = Empty list, Áp dụng khung mẫu shown; TimelineViewModel = editable; TimelineRepository = 0 milestones; SessionRepository = Sales, 3,600 s; ProductRepository = 2 products SP1, SP2 (not TPBVSK); AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Áp dụng khung mẫu" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent ApplyFrame |
| 2.1.1 | TimelineViewModel | TemplateFramePlanner | TemplateFramePlanner.apply(sessionId) | String → Result<FrameResult> | sync |  | busy flag set; main-safe |
| 2.1.1.1 | TemplateFramePlanner | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | sales, 60 minutes = 3,600 s |
| 2.1.1.2 | TemplateFramePlanner | ProductRepository | ProductRepository.products(sessionId) | String → List<ProductRecord> | sync |  | SP1 and SP2, none TPBVSK |
| 2.1.1.3 | TemplateFramePlanner | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | Default dispatcher for the frame calculation |
| 2.1.1.4 | TemplateFramePlanner | TemplateFramePlanner | compute 5 milestones: Hook 0 s, Body SP1 180 s, Body SP2 1,620 s, Urgency 3,060 s, Outro 3,420 s, sound on; no TPBVSK product so no repeat milestone (internal) | — | self |  | thread=Dispatchers.Default; ratios 0, 5, 45, 85, 95 percent |
| 2.1.1.5 | TemplateFramePlanner | TimelineRepository | TimelineRepository.replaceNonRepeat(sessionId, frame) | String, List<TimelineItem> → Result<Unit> | sync |  | one atomic replacement; a Room write error rolls the transaction back and is returned as a StorageFailed failure result, then no sync is requested |
| 2.1.1.5.1 | TimelineRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F06-201) |
| 2.1.1.5.2 | TimelineRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | current owner id (guest or user id) |
| 2.1.1.5.3 | TimelineRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at and deleted_at |
| 2.1.1.5.4 | TimelineRepository | TimelineDao | TimelineDao.replaceNonRepeat(sessionId, nowMs, entities) | String, Long, List<TimelineItemEntity> → Unit | sync |  | thread=Dispatchers.IO; soft-delete non-repeat rows (none) and insert 5 rows; Output: TimelineRepository = 5 milestones stored |
| 2.1.1.5.5 | TimelineRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2 | TimelineViewModel | TimelineViewModel | check the result of the command (internal) | — | self | alt [success] | main-safe |
| 2.1.2.1 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | Output: TimelineViewModel = frame applied |
| 2.1.2.2 | — | — | — | — | — | else [StorageFailed] | the Room write failed, the repository returned a failure result and nothing was stored (A-F06-204) |
| 2.1.2.3 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | the list stays as before |
| 2.1.2.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("storage_failed"); thread=Main |
| 2.1.2.5 | — | — | — | — | — | end |  |
| 3 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT; emitted only after a successful write |
| 3.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 3.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | thread=Main (collector in viewModelScope) |
| 3.2.1 | TimelineViewModel | TimelineViewModel | build the TimelineRowUi list and publish UiState (internal) | — | self |  | Output: TimelineViewModel = 5 rows |
| 3.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = list shows 00:00 · Hook, 03:00 · Body SP1, 27:00 · Body SP2, 51:00 · Urgency, 57:00 · Outro; 1 s budget ends |

#### 3.1.3.2 Alternate Scenario

##### 3.1.3.2.1 Add the Default TPBVSK Repeat Milestone With the Sales Frame

###### 3.1.3.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_TimelinePlan_UC_002_SQ_002<br>
**Description:** The user applies the sales frame to a session with two TPBVSK products; the 15-minute repeat milestone is added too. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | TemplateFramePlanner | EffectiveRulesResolver | TimelineRepository | TimelineDao | SessionRepository | ProductRepository | DictionaryStore | EntitlementRepository | AuthRepository | SyncEngine | AppStartGate | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Empty list; Áp dụng khung mẫu shown | Editable | — | — | Timeline = 0 milestones | — | Sales, 3,600 s | 2 products, category tpbvsk | Dictionary has the TPBVSK mandatory phrase | Entitlement of the owner (guest is FREE) | — | — | Ready | — | — |
| 1. Tap Áp dụng khung mẫu | Capture the tap on Áp dụng khung mẫu and send the ApplyFrame event<br>*Interface: TimelineViewModel.onEvent* | Receive the event and set busy<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the frame<br>*Interface: TemplateFramePlanner.apply* | Receive the request<br>*Interface: TemplateFramePlanner.apply* | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Read the session | — | — | Request session type and planned duration<br>*Interface: SessionRepository.config* | — | — | — | Return SessionConfig: sales, 3,600 s<br>*Interface: SessionRepository.config* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Request the products<br>*Interface: ProductRepository.products* | — | — | — | — | Return SP1 and SP2, category tpbvsk<br>*Interface: ProductRepository.products* | — | — | — | — | — | — | — |
| 3. Compute the frame | — | — | Request the Default dispatcher<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | — | — | Provide the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | Compute the 5 sales milestones at 0, 180, 1,620, 3,060, 3,420 s (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — |
| 4. Add the default repeat milestone | — | — | Request the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | — | — | — | Return the snapshot of the dictionary<br>*Interface: DictionaryStore.snapshot* | — | — | — | — | — | — |
| ↳ | — | — | Wait until the app start is ready<br>*Interface: AppStartGate.await* | — | — | — | — | — | — | — | — | — | Return when the app start is ready<br>*Interface: AppStartGate.await* | — | — |
| ↳ | — | — | Request the plan of the owner<br>*Interface: EntitlementRepository.current* | — | — | — | — | — | — | Return the Entitlement (a guest is always FREE)<br>*Interface: EntitlementRepository.current* | — | — | — | — | — |
| ↳ | — | — | Resolve the effective rules of the session<br>*Interface: EffectiveRulesResolver.resolve* | Return the rules with the TPBVSK mandatory phrase<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Request the existing milestones<br>*Interface: TimelineRepository.items* | — | Read the rows and return the milestones<br>*Incoming Interface: TimelineRepository.items*<br>*Outgoing Interface: TimelineDao.items* | Return the rows: no repeat milestone yet<br>*Interface: TimelineDao.items* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Append the repeat milestone at 900 s, every 900 s, sound off (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — |
| 5. Store the frame | — | — | Request the replacement of the non-repeat milestones<br>*Interface: TimelineRepository.replaceNonRepeat* | — | 1. Receive the replacement<br>2. Wait for the app start, then read owner id and time<br>3. Write in one transaction<br>4. Request a sync after a successful write<br>*Incoming Interface: TimelineRepository.replaceNonRepeat*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: TimelineDao.replaceNonRepeat*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the 5 frame rows and the repeat row in one transaction<br>*Interface: TimelineDao.replaceNonRepeat* | — | — | — | — | Return the current owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return when the app start is ready<br>*Interface: AppStartGate.await* | Return the current time<br>*Interface: TimeSource.nowMs* | — |
| 6. Clear busy | Show the message only when the write failed<br>*Interface: TimelineViewModel.effects* | Clear busy; only on a write failure send storage_failed<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 7. Show the list | Render the 5 frame rows and the row Mốc lặp mỗi 15 phút · Nhắc câu bắt buộc<br>*Interface: TimelineViewModel.uiState* | 1. Receive the milestones<br>2. Build the row list and publish UiState<br>*Interface: TimelineRepository.observe*<br>*Interface: TimelineViewModel.uiState* | — | — | Map rows to milestones and sort by time<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: TimelineRepository.observe* | Re-emit the rows after the Room invalidation<br>*Interface: TimelineDao.observe* | — | — | — | — | — | — | — | — | — |
| → Output State | List shows 5 frame rows and the repeat row | Idle; 6 rows | — | — | Timeline = 6 milestones: 5 frame rows and 1 repeat row | — | — | — | — | — | — | — | — | — | — |

###### 3.1.3.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_002_SQ_002

#### Sequence: LD_TimelinePlan_UC_002_SQ_002 — Apply the sales frame with TPBVSK repeat   (Scenario: LD_TimelinePlan_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=TemplateFramePlanner · P5=EffectiveRulesResolver · P6=TimelineRepository · P7=TimelineDao · P8=SessionRepository · P9=ProductRepository · P10=DictionaryStore · P11=EntitlementRepository · P12=AuthRepository · P13=SyncEngine · P14=AppStartGate · P15=TimeSource · P16=AppDispatchers
Input States: TimelineScreen = Empty list, Áp dụng khung mẫu shown; TimelineViewModel = editable; TimelineRepository = 0 milestones; SessionRepository = Sales, 3,600 s; ProductRepository = 2 products, category tpbvsk; DictionaryStore = Dictionary has the TPBVSK mandatory phrase; EntitlementRepository = Entitlement of the owner (guest is FREE); AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Áp dụng khung mẫu" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent ApplyFrame |
| 2.1.1 | TimelineViewModel | TemplateFramePlanner | TemplateFramePlanner.apply(sessionId) | String → Result<FrameResult> | sync |  | busy flag set; main-safe |
| 2.1.1.1 | TemplateFramePlanner | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | sales, 3,600 s, categories include tpbvsk |
| 2.1.1.2 | TemplateFramePlanner | ProductRepository | ProductRepository.products(sessionId) | String → List<ProductRecord> | sync |  | SP1 and SP2, category tpbvsk |
| 2.1.1.3 | TemplateFramePlanner | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | Default dispatcher for the frame calculation |
| 2.1.1.4 | TemplateFramePlanner | TemplateFramePlanner | compute the 5 sales milestones at 0, 180, 1,620, 3,060 and 3,420 s, sound on (internal) | — | self |  | thread=Dispatchers.Default |
| 2.1.1.5 | TemplateFramePlanner | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | dictionary read from Room; main-safe |
| 2.1.1.6 | TemplateFramePlanner | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the plan is read (A-SP-51, A-F06-201) |
| 2.1.1.7 | TemplateFramePlanner | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan of the owner for RulesQuery.plan (guest is always FREE); the value is read once |
| 2.1.1.8 | TemplateFramePlanner | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure; query.plan from the entitlement; personal keywords = empty list (mandatory phrases do not depend on them) |
| 2.1.1.9 | TemplateFramePlanner | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | existing repeat milestones |
| 2.1.1.9.1 | TimelineRepository | TimelineDao | TimelineDao.items(sessionId) | String → List<TimelineItemEntity> | sync |  | thread=Dispatchers.IO; no repeat milestone yet |
| 2.1.1.10 | TemplateFramePlanner | TemplateFramePlanner | decide the default repeat milestone (internal) | — | self | alt [TPBVSK product, phrase found and no repeat milestone for the phrase] |  |
| 2.1.1.10.1 | TemplateFramePlanner | TemplateFramePlanner | append the repeat milestone: 900 s, every 900 s, sound off, with the phrase id (internal) | — | self |  |  |
| 2.1.1.10.2 | — | — | — | — | — | end |  |
| 2.1.1.11 | TemplateFramePlanner | TimelineRepository | TimelineRepository.replaceNonRepeat(sessionId, frame) | String, List<TimelineItem> → Result<Unit> | sync |  | one atomic replacement; a Room write error rolls the transaction back and is returned as a StorageFailed failure result, then no sync is requested |
| 2.1.1.11.1 | TimelineRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F06-201) |
| 2.1.1.11.2 | TimelineRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | current owner id (guest or user id) |
| 2.1.1.11.3 | TimelineRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at and deleted_at |
| 2.1.1.11.4 | TimelineRepository | TimelineDao | TimelineDao.replaceNonRepeat(sessionId, nowMs, entities) | String, Long, List<TimelineItemEntity> → Unit | sync |  | thread=Dispatchers.IO; insert 6 rows: 5 frame rows and the repeat row; Output: TimelineRepository = 6 milestones stored |
| 2.1.1.11.5 | TimelineRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2 | TimelineViewModel | TimelineViewModel | check the result of the command (internal) | — | self | alt [success] | main-safe |
| 2.1.2.1 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | Output: TimelineViewModel = frame applied |
| 2.1.2.2 | — | — | — | — | — | else [StorageFailed] | the Room write failed, the repository returned a failure result and nothing was stored (A-F06-204) |
| 2.1.2.3 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | the list stays as before |
| 2.1.2.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("storage_failed"); thread=Main |
| 2.1.2.5 | — | — | — | — | — | end |  |
| 3 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT; emitted only after a successful write |
| 3.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 3.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | thread=Main (collector in viewModelScope) |
| 3.2.1 | TimelineViewModel | TimelineViewModel | build the TimelineRowUi list and publish UiState (internal) | — | self |  | Output: TimelineViewModel = 6 rows |
| 3.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = list shows the 5 frame rows and Mốc lặp mỗi 15 phút · Nhắc câu bắt buộc; 1 s budget ends |

##### 3.1.3.2.2 Apply the Knowledge Frame With Two Knowledge Blocks

###### 3.1.3.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_TimelinePlan_UC_002_SQ_003<br>
**Description:** The user applies the knowledge frame; the number of Kiến thức milestones follows the 2 knowledge blocks of the script. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | TemplateFramePlanner | TimelineRepository | TimelineDao | SessionRepository | ProductRepository | ScriptRepository | AuthRepository | SyncEngine | AppStartGate | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Empty list; Áp dụng khung mẫu shown | Editable | — | Timeline = 0 milestones | — | Knowledge, 3,600 s | — | Script has 2 knowledge blocks | — | — | Ready | — | — |
| 1. Tap Áp dụng khung mẫu | Capture the tap on Áp dụng khung mẫu and send the ApplyFrame event<br>*Interface: TimelineViewModel.onEvent* | Receive the event and set busy<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the frame<br>*Interface: TemplateFramePlanner.apply* | Receive the request<br>*Interface: TemplateFramePlanner.apply* | — | — | — | — | — | — | — | — | — | — |
| 2. Read the session | — | — | Request session type and planned duration<br>*Interface: SessionRepository.config* | — | — | Return SessionConfig: knowledge, 3,600 s<br>*Interface: SessionRepository.config* | — | — | — | — | — | — | — |
| ↳ | — | — | Request the products<br>*Interface: ProductRepository.products* | — | — | — | Return no product<br>*Interface: ProductRepository.products* | — | — | — | — | — | — |
| ↳ | — | — | Request the script blocks of the knowledge session<br>*Interface: ScriptRepository.blocks* | — | — | — | — | Return the blocks of the script: 2 knowledge blocks<br>*Interface: ScriptRepository.blocks* | — | — | — | — | — |
| 3. Compute the frame | — | — | Request the Default dispatcher<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | Provide the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | Compute Mở 0, Kiến thức 1 180, Kiến thức 2 1,350, Q&A 2,700, Kết 3,420 s (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| 5. Store the frame | — | — | Request the replacement of the non-repeat milestones<br>*Interface: TimelineRepository.replaceNonRepeat* | 1. Receive the replacement<br>2. Wait for the app start, then read owner id and time<br>3. Write in one transaction<br>4. Request a sync after a successful write<br>*Incoming Interface: TimelineRepository.replaceNonRepeat*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: TimelineDao.replaceNonRepeat*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the 5 frame rows in one transaction<br>*Interface: TimelineDao.replaceNonRepeat* | — | — | — | Return the current owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return when the app start is ready<br>*Interface: AppStartGate.await* | Return the current time<br>*Interface: TimeSource.nowMs* | — |
| 6. Clear busy | Show the message only when the write failed<br>*Interface: TimelineViewModel.effects* | Clear busy; only on a write failure send storage_failed<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — |
| 7. Show the list | Render 00:00 Mở, 03:00 Kiến thức 1, 22:30 Kiến thức 2, 45:00 Q&A, 57:00 Kết<br>*Interface: TimelineViewModel.uiState* | 1. Receive the milestones<br>2. Build the row list and publish UiState<br>*Interface: TimelineRepository.observe*<br>*Interface: TimelineViewModel.uiState* | — | Map rows to milestones and sort by time<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: TimelineRepository.observe* | Re-emit the rows after the Room invalidation<br>*Interface: TimelineDao.observe* | — | — | — | — | — | — | — | — |
| → Output State | List shows 5 rows with Âm báo bật | Idle; 5 rows | — | Timeline = 5 milestones, no product | — | — | — | — | — | — | — | — | — |

###### 3.1.3.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_002_SQ_003

#### Sequence: LD_TimelinePlan_UC_002_SQ_003 — Apply the knowledge frame, 2 blocks   (Scenario: LD_TimelinePlan_UC_002_SC_ALTERNATE_002)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=TemplateFramePlanner · P5=TimelineRepository · P6=TimelineDao · P7=SessionRepository · P8=ProductRepository · P9=ScriptRepository · P10=AuthRepository · P11=SyncEngine · P12=AppStartGate · P13=TimeSource · P14=AppDispatchers
Input States: TimelineScreen = Empty list, Áp dụng khung mẫu shown; TimelineViewModel = editable; TimelineRepository = 0 milestones; SessionRepository = Knowledge, 3,600 s; ScriptRepository = Script has 2 knowledge blocks; AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Áp dụng khung mẫu" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent ApplyFrame |
| 2.1.1 | TimelineViewModel | TemplateFramePlanner | TemplateFramePlanner.apply(sessionId) | String → Result<FrameResult> | sync |  | busy flag set; main-safe |
| 2.1.1.1 | TemplateFramePlanner | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | knowledge, 3,600 s |
| 2.1.1.2 | TemplateFramePlanner | ProductRepository | ProductRepository.products(sessionId) | String → List<ProductRecord> | sync |  | no product |
| 2.1.1.3 | TemplateFramePlanner | TemplateFramePlanner | select the frame of the session type (internal) | — | self | alt [session type is knowledge] |  |
| 2.1.1.3.1 | TemplateFramePlanner | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | count blocks with blockType = knowledge; N = 2 |
| 2.1.1.3.2 | — | — | — | — | — | end |  |
| 2.1.1.4 | TemplateFramePlanner | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | Default dispatcher for the frame calculation |
| 2.1.1.5 | TemplateFramePlanner | TemplateFramePlanner | compute 5 milestones: Mở 0 s, Kiến thức 1 at 180 s, Kiến thức 2 at 1,350 s, Q&A 2,700 s, Kết 3,420 s, sound on (internal) | — | self |  | thread=Dispatchers.Default; N = 2 knowledge blocks |
| 2.1.1.6 | TemplateFramePlanner | TimelineRepository | TimelineRepository.replaceNonRepeat(sessionId, frame) | String, List<TimelineItem> → Result<Unit> | sync |  | one atomic replacement; a Room write error rolls the transaction back and is returned as a StorageFailed failure result, then no sync is requested |
| 2.1.1.6.1 | TimelineRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F06-201) |
| 2.1.1.6.2 | TimelineRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | current owner id (guest or user id) |
| 2.1.1.6.3 | TimelineRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at and deleted_at |
| 2.1.1.6.4 | TimelineRepository | TimelineDao | TimelineDao.replaceNonRepeat(sessionId, nowMs, entities) | String, Long, List<TimelineItemEntity> → Unit | sync |  | thread=Dispatchers.IO; insert 5 rows; Output: TimelineRepository = 5 milestones stored |
| 2.1.1.6.5 | TimelineRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2 | TimelineViewModel | TimelineViewModel | check the result of the command (internal) | — | self | alt [success] | main-safe |
| 2.1.2.1 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | Output: TimelineViewModel = frame applied |
| 2.1.2.2 | — | — | — | — | — | else [StorageFailed] | the Room write failed, the repository returned a failure result and nothing was stored (A-F06-204) |
| 2.1.2.3 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | the list stays as before |
| 2.1.2.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("storage_failed"); thread=Main |
| 2.1.2.5 | — | — | — | — | — | end |  |
| 3 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT; emitted only after a successful write |
| 3.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 3.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | thread=Main (collector in viewModelScope) |
| 3.2.1 | TimelineViewModel | TimelineViewModel | build the TimelineRowUi list and publish UiState (internal) | — | self |  | Output: TimelineViewModel = 5 rows |
| 3.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = list shows 00:00 · Mở, 03:00 · Kiến thức 1, 22:30 · Kiến thức 2, 45:00 · Q&A, 57:00 · Kết; 1 s budget ends |

##### 3.1.3.2.3 Replace the Existing Milestones With the Review Frame

###### 3.1.3.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_002_SC_ALTERNATE_003<br>
**Sequence ID:** LD_TimelinePlan_UC_002_SQ_004<br>
**Description:** The user applies the review frame over existing milestones; non-repeat milestones are replaced and the repeat milestone stays. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | TemplateFramePlanner | TimelineRepository | TimelineDao | SessionRepository | ProductRepository | AuthRepository | SyncEngine | AppStartGate | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | List shows 10:00, 25:00 and the repeat row | Editable | — | Timeline = 3 milestones incl. 1 repeat row | — | Review, 3,600 s | No product | — | — | Ready | — | — |
| 1. Tap Áp dụng khung mẫu | Capture the tap on Áp dụng khung mẫu and send the ApplyFrame event<br>*Interface: TimelineViewModel.onEvent* | Receive the event and set busy<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the frame<br>*Interface: TemplateFramePlanner.apply* | Receive the request<br>*Interface: TemplateFramePlanner.apply* | — | — | — | — | — | — | — | — | — |
| 2. Read the session | — | — | Request session type and planned duration<br>*Interface: SessionRepository.config* | — | — | Return SessionConfig: review, 3,600 s<br>*Interface: SessionRepository.config* | — | — | — | — | — | — |
| ↳ | — | — | Request the products<br>*Interface: ProductRepository.products* | — | — | — | Return no product<br>*Interface: ProductRepository.products* | — | — | — | — | — |
| 3. Compute the frame | — | — | Request the Default dispatcher<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | Provide the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | Compute Mở 0, Trải nghiệm 360, Ưu-nhược 1,800, Kết luận 3,240 s (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 5. Store the frame | — | — | Request the replacement of the non-repeat milestones<br>*Interface: TimelineRepository.replaceNonRepeat* | 1. Receive the replacement<br>2. Wait for the app start, then read owner id and time<br>3. Write in one transaction<br>4. Request a sync after a successful write<br>*Incoming Interface: TimelineRepository.replaceNonRepeat*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: TimelineDao.replaceNonRepeat*<br>*Outgoing Interface: SyncEngine.requestSync* | Soft-delete the 2 non-repeat rows, insert 4 rows, keep the repeat row<br>*Interface: TimelineDao.replaceNonRepeat* | — | — | Return the current owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return when the app start is ready<br>*Interface: AppStartGate.await* | Return the current time<br>*Interface: TimeSource.nowMs* | — |
| 6. Clear busy | Show the message only when the write failed<br>*Interface: TimelineViewModel.effects* | Clear busy; only on a write failure send storage_failed<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — | — | — | — |
| 7. Show the list | Render the 4 frame rows and the repeat row Mốc lặp mỗi 20 phút<br>*Interface: TimelineViewModel.uiState* | 1. Receive the milestones<br>2. Build the row list and publish UiState<br>*Interface: TimelineRepository.observe*<br>*Interface: TimelineViewModel.uiState* | — | Map rows to milestones and sort by time<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: TimelineRepository.observe* | Re-emit the rows after the Room invalidation<br>*Interface: TimelineDao.observe* | — | — | — | — | — | — | — |
| → Output State | List shows 4 frame rows and Mốc lặp mỗi 20 phút | Idle; 5 rows | — | Timeline = 5 milestones: 4 frame rows and the kept repeat row | — | — | — | — | — | — | — | — |

###### 3.1.3.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_002_SQ_004

#### Sequence: LD_TimelinePlan_UC_002_SQ_004 — Replace the milestones with the review frame   (Scenario: LD_TimelinePlan_UC_002_SC_ALTERNATE_003)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=TemplateFramePlanner · P5=TimelineRepository · P6=TimelineDao · P7=SessionRepository · P8=ProductRepository · P9=AuthRepository · P10=SyncEngine · P11=AppStartGate · P12=TimeSource · P13=AppDispatchers
Input States: TimelineScreen = List shows 10:00, 25:00 and the repeat row; TimelineViewModel = editable; TimelineRepository = 3 milestones: 600 s, 1,500 s and one repeat milestone at 1,200 s; SessionRepository = Review, 3,600 s; ProductRepository = No product; AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Áp dụng khung mẫu" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent ApplyFrame |
| 2.1.1 | TimelineViewModel | TemplateFramePlanner | TemplateFramePlanner.apply(sessionId) | String → Result<FrameResult> | sync |  | busy flag set; main-safe |
| 2.1.1.1 | TemplateFramePlanner | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | review, 3,600 s |
| 2.1.1.2 | TemplateFramePlanner | ProductRepository | ProductRepository.products(sessionId) | String → List<ProductRecord> | sync |  | no product |
| 2.1.1.3 | TemplateFramePlanner | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | Default dispatcher for the frame calculation |
| 2.1.1.4 | TemplateFramePlanner | TemplateFramePlanner | compute 4 milestones: Mở 0 s, Trải nghiệm 360 s, Ưu-nhược 1,800 s, Kết luận 3,240 s, sound on, no product (internal) | — | self |  | thread=Dispatchers.Default; ratios 0, 10, 50, 90 percent |
| 2.1.1.5 | TemplateFramePlanner | TimelineRepository | TimelineRepository.replaceNonRepeat(sessionId, frame) | String, List<TimelineItem> → Result<Unit> | sync |  | one atomic replacement; a Room write error rolls the transaction back and is returned as a StorageFailed failure result, then no sync is requested |
| 2.1.1.5.1 | TimelineRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F06-201) |
| 2.1.1.5.2 | TimelineRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | current owner id (guest or user id) |
| 2.1.1.5.3 | TimelineRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at and deleted_at |
| 2.1.1.5.4 | TimelineRepository | TimelineDao | TimelineDao.replaceNonRepeat(sessionId, nowMs, entities) | String, Long, List<TimelineItemEntity> → Unit | sync |  | thread=Dispatchers.IO; one transaction: soft-delete the non-repeat rows at 600 s and 1,500 s, insert 4 rows, keep the repeat row at 1,200 s; Output: TimelineRepository = 5 milestones, 1 repeat row kept |
| 2.1.1.5.5 | TimelineRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2 | TimelineViewModel | TimelineViewModel | check the result of the command (internal) | — | self | alt [success] | main-safe |
| 2.1.2.1 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | Output: TimelineViewModel = frame applied |
| 2.1.2.2 | — | — | — | — | — | else [StorageFailed] | the Room write failed, the repository returned a failure result and nothing was stored (A-F06-204) |
| 2.1.2.3 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | the list stays as before |
| 2.1.2.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("storage_failed"); thread=Main |
| 2.1.2.5 | — | — | — | — | — | end |  |
| 3 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT; emitted only after a successful write |
| 3.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 3.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | thread=Main (collector in viewModelScope) |
| 3.2.1 | TimelineViewModel | TimelineViewModel | build the TimelineRowUi list and publish UiState (internal) | — | self |  | Output: TimelineViewModel = 5 rows |
| 3.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = list shows the 4 frame rows and Mốc lặp mỗi 20 phút; 1 s budget ends |

#### 3.1.3.3 Edge Scenario

##### 3.1.3.3.1 Scale the Sales Frame to the Minimum Custom Duration of 10 Minutes

###### 3.1.3.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_002_SC_EDGE_001<br>
**Sequence ID:** LD_TimelinePlan_UC_002_SQ_005<br>
**Description:** The user applies the sales frame to a 10-minute custom session; the same ratios scale to 600 seconds. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | TemplateFramePlanner | TimelineRepository | TimelineDao | SessionRepository | ProductRepository | AuthRepository | SyncEngine | AppStartGate | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Empty list; Áp dụng khung mẫu shown | Editable | — | Timeline = 0 milestones | — | Sales, 600 s | 2 products (not TPBVSK) | — | — | Ready | — | — |
| 1. Tap Áp dụng khung mẫu | Capture the tap on Áp dụng khung mẫu and send the ApplyFrame event<br>*Interface: TimelineViewModel.onEvent* | Receive the event and set busy<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the frame<br>*Interface: TemplateFramePlanner.apply* | Receive the request<br>*Interface: TemplateFramePlanner.apply* | — | — | — | — | — | — | — | — | — |
| 2. Read the session | — | — | Request session type and planned duration<br>*Interface: SessionRepository.config* | — | — | Return SessionConfig: sales, 600 s<br>*Interface: SessionRepository.config* | — | — | — | — | — | — |
| ↳ | — | — | Request the products<br>*Interface: ProductRepository.products* | — | — | — | Return SP1 and SP2 (not TPBVSK)<br>*Interface: ProductRepository.products* | — | — | — | — | — |
| 3. Compute the frame | — | — | Request the Default dispatcher<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | Provide the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | Compute 0, 30, 270, 510, 570 s from the ratios of 600 s (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 5. Store the frame | — | — | Request the replacement of the non-repeat milestones<br>*Interface: TimelineRepository.replaceNonRepeat* | 1. Receive the replacement<br>2. Wait for the app start, then read owner id and time<br>3. Write in one transaction<br>4. Request a sync after a successful write<br>*Incoming Interface: TimelineRepository.replaceNonRepeat*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: TimelineDao.replaceNonRepeat*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the 5 frame rows in one transaction<br>*Interface: TimelineDao.replaceNonRepeat* | — | — | Return the current owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return when the app start is ready<br>*Interface: AppStartGate.await* | Return the current time<br>*Interface: TimeSource.nowMs* | — |
| 6. Clear busy | Show the message only when the write failed<br>*Interface: TimelineViewModel.effects* | Clear busy; only on a write failure send storage_failed<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — | — | — | — |
| 7. Show the list | Render 00:00 Hook, 00:30 Body SP1, 04:30 Body SP2, 08:30 Urgency, 09:30 Outro<br>*Interface: TimelineViewModel.uiState* | 1. Receive the milestones<br>2. Build the row list and publish UiState<br>*Interface: TimelineRepository.observe*<br>*Interface: TimelineViewModel.uiState* | — | Map rows to milestones and sort by time<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: TimelineRepository.observe* | Re-emit the rows after the Room invalidation<br>*Interface: TimelineDao.observe* | — | — | — | — | — | — | — |
| → Output State | List shows 00:00, 00:30, 04:30, 08:30, 09:30 | Idle; 5 rows | — | Timeline = 5 milestones, all at most 600 s | — | — | — | — | — | — | — | — |

###### 3.1.3.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_002_SQ_005

#### Sequence: LD_TimelinePlan_UC_002_SQ_005 — Scale the sales frame to 10 minutes   (Scenario: LD_TimelinePlan_UC_002_SC_EDGE_001)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=TemplateFramePlanner · P5=TimelineRepository · P6=TimelineDao · P7=SessionRepository · P8=ProductRepository · P9=AuthRepository · P10=SyncEngine · P11=AppStartGate · P12=TimeSource · P13=AppDispatchers
Input States: TimelineScreen = Empty list, Áp dụng khung mẫu shown; TimelineViewModel = editable; TimelineRepository = 0 milestones; SessionRepository = Sales, 600 s; ProductRepository = 2 products (not TPBVSK); AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Áp dụng khung mẫu" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent ApplyFrame |
| 2.1.1 | TimelineViewModel | TemplateFramePlanner | TemplateFramePlanner.apply(sessionId) | String → Result<FrameResult> | sync |  | busy flag set; main-safe |
| 2.1.1.1 | TemplateFramePlanner | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | sales, custom 10 minutes = 600 s |
| 2.1.1.2 | TemplateFramePlanner | ProductRepository | ProductRepository.products(sessionId) | String → List<ProductRecord> | sync |  | SP1 and SP2, none TPBVSK |
| 2.1.1.3 | TemplateFramePlanner | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | Default dispatcher for the frame calculation |
| 2.1.1.4 | TemplateFramePlanner | TemplateFramePlanner | compute 5 milestones at 0, 30, 270, 510 and 570 s, rounded to the nearest second, all within 600 s, sound on (internal) | — | self |  | thread=Dispatchers.Default; ratios 0, 5, 45, 85, 95 percent of 600 s |
| 2.1.1.5 | TemplateFramePlanner | TimelineRepository | TimelineRepository.replaceNonRepeat(sessionId, frame) | String, List<TimelineItem> → Result<Unit> | sync |  | one atomic replacement; a Room write error rolls the transaction back and is returned as a StorageFailed failure result, then no sync is requested |
| 2.1.1.5.1 | TimelineRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F06-201) |
| 2.1.1.5.2 | TimelineRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | current owner id (guest or user id) |
| 2.1.1.5.3 | TimelineRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at and deleted_at |
| 2.1.1.5.4 | TimelineRepository | TimelineDao | TimelineDao.replaceNonRepeat(sessionId, nowMs, entities) | String, Long, List<TimelineItemEntity> → Unit | sync |  | thread=Dispatchers.IO; insert 5 rows; Output: TimelineRepository = 5 milestones stored |
| 2.1.1.5.5 | TimelineRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2 | TimelineViewModel | TimelineViewModel | check the result of the command (internal) | — | self | alt [success] | main-safe |
| 2.1.2.1 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | Output: TimelineViewModel = frame applied |
| 2.1.2.2 | — | — | — | — | — | else [StorageFailed] | the Room write failed, the repository returned a failure result and nothing was stored (A-F06-204) |
| 2.1.2.3 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | the list stays as before |
| 2.1.2.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("storage_failed"); thread=Main |
| 2.1.2.5 | — | — | — | — | — | end |  |
| 3 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT; emitted only after a successful write |
| 3.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 3.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | thread=Main (collector in viewModelScope) |
| 3.2.1 | TimelineViewModel | TimelineViewModel | build the TimelineRowUi list and publish UiState (internal) | — | self |  | Output: TimelineViewModel = 5 rows |
| 3.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = list shows 00:00, 00:30, 04:30, 08:30 and 09:30; 1 s budget ends |

##### 3.1.3.3.2 Apply the Sales Frame When the Session Has No Product

###### 3.1.3.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_002_SC_EDGE_002<br>
**Sequence ID:** LD_TimelinePlan_UC_002_SQ_006<br>
**Description:** The user applies the sales frame to a session without product; one Body milestone without product is added. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | TemplateFramePlanner | TimelineRepository | TimelineDao | SessionRepository | ProductRepository | AuthRepository | SyncEngine | AppStartGate | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Empty list; Áp dụng khung mẫu shown | Editable | — | Timeline = 0 milestones | — | Sales, 3,600 s | No product | — | — | Ready | — | — |
| 1. Tap Áp dụng khung mẫu | Capture the tap on Áp dụng khung mẫu and send the ApplyFrame event<br>*Interface: TimelineViewModel.onEvent* | Receive the event and set busy<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the frame<br>*Interface: TemplateFramePlanner.apply* | Receive the request<br>*Interface: TemplateFramePlanner.apply* | — | — | — | — | — | — | — | — | — |
| 2. Read the session | — | — | Request session type and planned duration<br>*Interface: SessionRepository.config* | — | — | Return SessionConfig: sales, 3,600 s<br>*Interface: SessionRepository.config* | — | — | — | — | — | — |
| ↳ | — | — | Request the products<br>*Interface: ProductRepository.products* | — | — | — | Return an empty list<br>*Interface: ProductRepository.products* | — | — | — | — | — |
| 3. Compute the frame | — | — | Request the Default dispatcher<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | Provide the Default dispatcher<br>*Interface: AppDispatchers.default* |
| ↳ | — | — | No product: one Body without product; Hook 0, Body 180, Urgency 3,060, Outro 3,420 s (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 5. Store the frame | — | — | Request the replacement of the non-repeat milestones<br>*Interface: TimelineRepository.replaceNonRepeat* | 1. Receive the replacement<br>2. Wait for the app start, then read owner id and time<br>3. Write in one transaction<br>4. Request a sync after a successful write<br>*Incoming Interface: TimelineRepository.replaceNonRepeat*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: TimelineDao.replaceNonRepeat*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the 4 frame rows in one transaction<br>*Interface: TimelineDao.replaceNonRepeat* | — | — | Return the current owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return when the app start is ready<br>*Interface: AppStartGate.await* | Return the current time<br>*Interface: TimeSource.nowMs* | — |
| 6. Clear busy | Show the message only when the write failed<br>*Interface: TimelineViewModel.effects* | Clear busy; only on a write failure send storage_failed<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — | — | — | — |
| 7. Show the list | Render 00:00 Hook, 03:00 Body, 51:00 Urgency, 57:00 Outro<br>*Interface: TimelineViewModel.uiState* | 1. Receive the milestones<br>2. Build the row list and publish UiState<br>*Interface: TimelineRepository.observe*<br>*Interface: TimelineViewModel.uiState* | — | Map rows to milestones and sort by time<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: TimelineRepository.observe* | Re-emit the rows after the Room invalidation<br>*Interface: TimelineDao.observe* | — | — | — | — | — | — | — |
| → Output State | List shows 4 rows with Âm báo bật | Idle; 4 rows | — | Timeline = 4 milestones, no product | — | — | — | — | — | — | — | — |

###### 3.1.3.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_002_SQ_006

#### Sequence: LD_TimelinePlan_UC_002_SQ_006 — Apply the sales frame without a product   (Scenario: LD_TimelinePlan_UC_002_SC_EDGE_002)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=TemplateFramePlanner · P5=TimelineRepository · P6=TimelineDao · P7=SessionRepository · P8=ProductRepository · P9=AuthRepository · P10=SyncEngine · P11=AppStartGate · P12=TimeSource · P13=AppDispatchers
Input States: TimelineScreen = Empty list, Áp dụng khung mẫu shown; TimelineViewModel = editable; TimelineRepository = 0 milestones; SessionRepository = Sales, 3,600 s; ProductRepository = No product; AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Áp dụng khung mẫu" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent ApplyFrame |
| 2.1.1 | TimelineViewModel | TemplateFramePlanner | TemplateFramePlanner.apply(sessionId) | String → Result<FrameResult> | sync |  | busy flag set; main-safe |
| 2.1.1.1 | TemplateFramePlanner | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | sales, 3,600 s |
| 2.1.1.2 | TemplateFramePlanner | ProductRepository | ProductRepository.products(sessionId) | String → List<ProductRecord> | sync |  | empty list |
| 2.1.1.3 | TemplateFramePlanner | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | Default dispatcher for the frame calculation |
| 2.1.1.4 | TemplateFramePlanner | TemplateFramePlanner | with no product add one Body milestone without product: Hook 0 s, Body 180 s, Urgency 3,060 s, Outro 3,420 s, sound on (internal) | — | self |  | thread=Dispatchers.Default; Body segment is not divided |
| 2.1.1.5 | TemplateFramePlanner | TimelineRepository | TimelineRepository.replaceNonRepeat(sessionId, frame) | String, List<TimelineItem> → Result<Unit> | sync |  | one atomic replacement; a Room write error rolls the transaction back and is returned as a StorageFailed failure result, then no sync is requested |
| 2.1.1.5.1 | TimelineRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F06-201) |
| 2.1.1.5.2 | TimelineRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | current owner id (guest or user id) |
| 2.1.1.5.3 | TimelineRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at and deleted_at |
| 2.1.1.5.4 | TimelineRepository | TimelineDao | TimelineDao.replaceNonRepeat(sessionId, nowMs, entities) | String, Long, List<TimelineItemEntity> → Unit | sync |  | thread=Dispatchers.IO; insert 4 rows; Output: TimelineRepository = 4 milestones stored |
| 2.1.1.5.5 | TimelineRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2 | TimelineViewModel | TimelineViewModel | check the result of the command (internal) | — | self | alt [success] | main-safe |
| 2.1.2.1 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | Output: TimelineViewModel = frame applied |
| 2.1.2.2 | — | — | — | — | — | else [StorageFailed] | the Room write failed, the repository returned a failure result and nothing was stored (A-F06-204) |
| 2.1.2.3 | TimelineViewModel | TimelineViewModel | clear busy (internal) | — | self |  | the list stays as before |
| 2.1.2.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("storage_failed"); thread=Main |
| 2.1.2.5 | — | — | — | — | — | end |  |
| 3 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT; emitted only after a successful write |
| 3.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 3.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | thread=Main (collector in viewModelScope) |
| 3.2.1 | TimelineViewModel | TimelineViewModel | build the TimelineRowUi list and publish UiState (internal) | — | self |  | Output: TimelineViewModel = 4 rows |
| 3.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = list shows 00:00 · Hook, 03:00 · Body, 51:00 · Urgency, 57:00 · Outro; 1 s budget ends |

#### 3.1.3.4 Exception Scenario

*None defined.*

---

### 3.1.4 TimelinePlan – Define a Repeat Milestone

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_TimelinePlan_UC_003<br>
**Description:** The SW shall let the user define a repeat milestone that signals a mandatory phrase every N minutes, shall store N as the repeat interval of the milestone, shall offer the default interval of 15 minutes for the TPBVSK mandatory phrase, and shall reject an interval outside the range from 1 minute to the planned duration or a second repeat milestone for the same phrase.

#### 3.1.4.1 Main Scenario

##### 3.1.4.1.1 Add the Repeat Milestone With the Default Interval of 15 Minutes

###### 3.1.4.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_TimelinePlan_UC_003_SQ_001<br>
**Description:** The user opens the repeat form, which offers 15 minutes and the TPBVSK phrase, and saves it; the repeat milestone is stored and listed. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | RepeatMilestoneService | EffectiveRulesResolver | TimelineRepository | TimelineDao | SessionRepository | ProductRepository | DictionaryStore | EntitlementRepository | AuthRepository | SyncEngine | AppStartGate | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S08 shows an empty list | Editable; repeat form closed | — | — | Timeline = 0 milestones | — | Planned duration = 3,600 s | 2 products, category tpbvsk | TPBVSK mandatory phrase in the dictionary | Entitlement of the owner (guest is FREE) | — | — | Ready | — |
| 1. Open the repeat form | Capture the tap on Thêm mốc lặp and send the OpenRepeatForm event<br>*Interface: TimelineViewModel.onEvent* | Receive the event and ask for the defaults<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the default phrase and interval<br>*Interface: RepeatMilestoneService.defaults* | Receive the request<br>*Interface: RepeatMilestoneService.defaults* | — | — | — | — | — | — | — | — | — | — | — |
| 2. Derive the defaults | — | — | Request the session<br>*Interface: SessionRepository.config* | — | — | — | Return SessionConfig<br>*Interface: SessionRepository.config* | — | — | — | — | — | — | — |
| ↳ | — | — | Request the products<br>*Interface: ProductRepository.products* | — | — | — | — | Return the TPBVSK products<br>*Interface: ProductRepository.products* | — | — | — | — | — | — |
| ↳ | — | — | Request the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | — | — | — | Return the snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | — | — | — |
| ↳ | — | — | Wait until the app start is ready<br>*Interface: AppStartGate.await* | — | — | — | — | — | — | — | — | — | Return when the app start is ready<br>*Interface: AppStartGate.await* | — |
| ↳ | — | — | Request the plan of the owner<br>*Interface: EntitlementRepository.current* | — | — | — | — | — | — | Return the Entitlement (a guest is always FREE)<br>*Interface: EntitlementRepository.current* | — | — | — | — |
| ↳ | — | — | Resolve the effective rules<br>*Interface: EffectiveRulesResolver.resolve* | Return the rules with the mandatory phrase<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Pick the TPBVSK rule and default 15 minutes (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Show the repeat form with 15 minutes and the phrase, or only when no default exists the message<br>*Interface: TimelineViewModel.uiState*<br>*Interface: TimelineViewModel.effects* | Open the repeat form with 15 minutes and the phrase, publish UiState; only when no default exists send repeat_no_phrase (internal)<br>*Interface: TimelineViewModel.uiState*<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Tap Lưu mốc lặp | Capture the tap on Lưu mốc lặp and send the SaveRepeat event<br>*Interface: TimelineViewModel.onEvent* | 1. Receive the event<br>2. Build the draft with 15 minutes and set busy (internal)<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the save<br>*Interface: RepeatMilestoneService.save* | Receive the save request<br>*Interface: RepeatMilestoneService.save* | — | — | — | — | — | — | — | — | — | — | — |
| 4. Validate the repeat milestone | — | — | Request the planned duration<br>*Interface: SessionRepository.config* | — | — | — | Return SessionConfig: 3,600 s<br>*Interface: SessionRepository.config* | — | — | — | — | — | — | — |
| ↳ | — | — | Request the existing milestones<br>*Interface: TimelineRepository.items* | — | Read the rows and return the milestones<br>*Incoming Interface: TimelineRepository.items*<br>*Outgoing Interface: TimelineDao.items* | Return no row<br>*Interface: TimelineDao.items* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Check 15 minutes within 1–60 and no repeat for the phrase (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| 5. Store the repeat milestone | — | — | Request the upsert of the repeat milestone<br>*Interface: TimelineRepository.upsert* | — | 1. Receive the upsert<br>2. Wait for the app start, then read owner id and time<br>3. Write the row<br>4. Request a sync after a successful write<br>*Incoming Interface: TimelineRepository.upsert*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: TimelineDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert or update the row, dirty = true<br>*Interface: TimelineDao.upsert* | — | — | — | — | Return the current owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return when the app start is ready<br>*Interface: AppStartGate.await* | Return the current time<br>*Interface: TimeSource.nowMs* |
| 6. Close the form | Show the message only when the write failed<br>*Interface: TimelineViewModel.effects* | Close the form and clear busy; only on a write failure keep the form open and send storage_failed<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — |
| 7. Show the list | Render the row Mốc lặp mỗi 15 phút · Nhắc câu bắt buộc<br>*Interface: TimelineViewModel.uiState* | 1. Receive the milestones<br>2. Build the row list and publish UiState<br>*Interface: TimelineRepository.observe*<br>*Interface: TimelineViewModel.uiState* | — | — | Map rows to milestones and sort by time<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: TimelineRepository.observe* | Re-emit the rows after the Room invalidation<br>*Interface: TimelineDao.observe* | — | — | — | — | — | — | — | — |
| → Output State | List shows Mốc lặp mỗi 15 phút · Nhắc câu bắt buộc | Form closed; 1 repeat row | — | — | Timeline = 1 repeat milestone: 900 s, every 900 s, sound off | — | — | — | — | — | — | — | — | — |

###### 3.1.4.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_003_SQ_001

#### Sequence: LD_TimelinePlan_UC_003_SQ_001 — Add the repeat milestone with the default interval   (Scenario: LD_TimelinePlan_UC_003_SC_MAIN_001)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=RepeatMilestoneService · P5=EffectiveRulesResolver · P6=TimelineRepository · P7=TimelineDao · P8=SessionRepository · P9=ProductRepository · P10=DictionaryStore · P11=EntitlementRepository · P12=AuthRepository · P13=SyncEngine · P14=AppStartGate · P15=TimeSource
Input States: TimelineScreen = S08 shows an empty list; TimelineViewModel = editable, repeat form closed; TimelineRepository = 0 milestones; SessionRepository = Planned duration 3,600 s; ProductRepository = 2 products, category tpbvsk; DictionaryStore = TPBVSK mandatory phrase in the dictionary; EntitlementRepository = Entitlement of the owner (guest is FREE); AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Thêm mốc lặp" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent OpenRepeatForm |
| 2.1.1 | TimelineViewModel | RepeatMilestoneService | RepeatMilestoneService.defaults(sessionId) | String → RepeatDefaults? | sync |  | main-safe |
| 2.1.1.1 | RepeatMilestoneService | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | platform, categories, session type |
| 2.1.1.2 | RepeatMilestoneService | ProductRepository | ProductRepository.products(sessionId) | String → List<ProductRecord> | sync |  | SP1 and SP2, category tpbvsk |
| 2.1.1.3 | RepeatMilestoneService | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | dictionary read from Room; main-safe |
| 2.1.1.4 | RepeatMilestoneService | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the plan is read (A-SP-51, A-F06-201) |
| 2.1.1.5 | RepeatMilestoneService | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan of the owner for RulesQuery.plan (guest is always FREE); the value is read once |
| 2.1.1.6 | RepeatMilestoneService | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure; query.plan from the entitlement; personal keywords = empty list (mandatory phrases do not depend on them) |
| 2.1.1.7 | RepeatMilestoneService | RepeatMilestoneService | pick the TPBVSK mandatory rule and set the default interval to 15 minutes (internal) | — | self |  |  |
| 2.1.2 | TimelineViewModel | TimelineViewModel | check the returned defaults (internal) | — | self | alt [a default phrase was found] |  |
| 2.1.2.1 | TimelineViewModel | TimelineViewModel | open the repeat form with 15 minutes and the TPBVSK mandatory phrase (internal) | — | self |  | Output: TimelineViewModel = repeat form open, 15 min |
| 2.1.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = repeat form shows 15 minutes and the phrase |
| 2.1.2.3 | — | — | — | — | — | else [no default phrase] | defaults returned null; the steps from the tap on "Lưu mốc lặp" do not happen (A-F06-204) |
| 2.1.2.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("repeat_no_phrase"); thread=Main; the repeat form stays closed |
| 2.1.2.5 | — | — | — | — | — | end |  |
| 3 | User | TimelineScreen | tap "Lưu mốc lặp" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 3.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent SaveRepeat |
| 3.1.1 | TimelineViewModel | TimelineViewModel | build RepeatDraft: phrase id, phrase text, 15 minutes, set busy (internal) | — | self |  | a text that is not a whole number of minutes gives the form error interval_out_of_range, busy is cleared and nothing is saved (A-F06-205) |
| 3.1.2 | TimelineViewModel | RepeatMilestoneService | RepeatMilestoneService.save(sessionId, draft) | String, RepeatDraft → Result<TimelineItem> | sync |  | busy flag set; main-safe |
| 3.1.2.1 | RepeatMilestoneService | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | planned 3,600 s = 60 minutes |
| 3.1.2.2 | RepeatMilestoneService | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | existing milestones for the phrase check |
| 3.1.2.2.1 | TimelineRepository | TimelineDao | TimelineDao.items(sessionId) | String → List<TimelineItemEntity> | sync |  | thread=Dispatchers.IO |
| 3.1.2.3 | RepeatMilestoneService | RepeatMilestoneService | check 15 minutes within 1 to 60 and no repeat milestone for the phrase (internal) | — | self | alt [valid] |  |
| 3.1.2.3.1 | RepeatMilestoneService | TimelineRepository | TimelineRepository.upsert(sessionId, item) | String, TimelineItem → Result<Unit> | sync |  | new id; atSeconds = repeatEverySec = 900; action type Nhắc câu bắt buộc; sound off; a Room write error is caught in the repository and returned as a StorageFailed failure result, then no sync is requested |
| 3.1.2.3.1.1 | TimelineRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F06-201) |
| 3.1.2.3.1.2 | TimelineRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | current owner id (guest or user id) |
| 3.1.2.3.1.3 | TimelineRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at |
| 3.1.2.3.1.4 | TimelineRepository | TimelineDao | TimelineDao.upsert(entity) | TimelineItemEntity → Unit | sync |  | thread=Dispatchers.IO; dirty = true; Output: TimelineRepository = 1 repeat milestone stored |
| 3.1.2.3.1.5 | TimelineRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 3.1.2.3.2 | — | — | — | — | — | end |  |
| 3.1.3 | TimelineViewModel | TimelineViewModel | check the result of the command (internal) | — | self | alt [success] | main-safe |
| 3.1.3.1 | TimelineViewModel | TimelineViewModel | close the form and clear busy (internal) | — | self |  | Output: TimelineViewModel = form closed |
| 3.1.3.2 | — | — | — | — | — | else [StorageFailed] | the Room write failed, the repository returned a failure result and nothing was stored (A-F06-204) |
| 3.1.3.3 | TimelineViewModel | TimelineViewModel | keep the form open with the typed values and clear busy (internal) | — | self |  | Output on failure only, the form is not closed |
| 3.1.3.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("storage_failed"); thread=Main |
| 3.1.3.5 | — | — | — | — | — | end |  |
| 4 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT; emitted only after a successful write |
| 4.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 4.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | thread=Main (collector in viewModelScope) |
| 4.2.1 | TimelineViewModel | TimelineViewModel | build the TimelineRowUi list and publish UiState (internal) | — | self |  | Output: TimelineViewModel = 1 repeat row |
| 4.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = list shows Mốc lặp mỗi 15 phút · Nhắc câu bắt buộc; 1 s budget ends |

#### 3.1.4.2 Alternate Scenario

##### 3.1.4.2.1 Add a Repeat Milestone With a Custom Interval of 20 Minutes

###### 3.1.4.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_003_SC_ALTERNATE_001<br>
**Sequence ID:** LD_TimelinePlan_UC_003_SQ_002<br>
**Description:** The user saves a repeat milestone with a 20-minute interval; first time and period are 1,200 seconds. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | RepeatMilestoneService | TimelineRepository | TimelineDao | SessionRepository | AuthRepository | SyncEngine | AppStartGate | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Repeat form open: 20 minutes | Editable; repeat form open | — | Timeline = 0 milestones | — | Planned duration = 3,600 s | — | — | Ready | — |
| 1. Tap Lưu mốc lặp | Capture the tap on Lưu mốc lặp and send the SaveRepeat event<br>*Interface: TimelineViewModel.onEvent* | 1. Receive the event<br>2. Build the draft with 20 minutes and set busy (internal)<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | Request the save<br>*Interface: RepeatMilestoneService.save* | Receive the save request<br>*Interface: RepeatMilestoneService.save* | — | — | — | — | — | — | — |
| 2. Validate the repeat milestone | — | — | Request the planned duration<br>*Interface: SessionRepository.config* | — | — | Return SessionConfig: 3,600 s<br>*Interface: SessionRepository.config* | — | — | — | — |
| ↳ | — | — | Request the existing milestones<br>*Interface: TimelineRepository.items* | Read the rows and return the milestones<br>*Incoming Interface: TimelineRepository.items*<br>*Outgoing Interface: TimelineDao.items* | Return no row<br>*Interface: TimelineDao.items* | — | — | — | — | — |
| ↳ | — | — | Check 20 minutes within 1–60 and no repeat for the phrase (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 3. Store the repeat milestone | — | — | Request the upsert of the repeat milestone<br>*Interface: TimelineRepository.upsert* | 1. Receive the upsert<br>2. Wait for the app start, then read owner id and time<br>3. Write the row<br>4. Request a sync after a successful write<br>*Incoming Interface: TimelineRepository.upsert*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: TimelineDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert or update the row, dirty = true<br>*Interface: TimelineDao.upsert* | — | Return the current owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return when the app start is ready<br>*Interface: AppStartGate.await* | Return the current time<br>*Interface: TimeSource.nowMs* |
| 4. Close the form | Show the message only when the write failed<br>*Interface: TimelineViewModel.effects* | Close the form and clear busy; only on a write failure keep the form open and send storage_failed<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — | — |
| 5. Show the list | Render Mốc lặp mỗi 20 phút · Nhắc câu bắt buộc<br>*Interface: TimelineViewModel.uiState* | 1. Receive the milestones<br>2. Build the row list and publish UiState<br>*Interface: TimelineRepository.observe*<br>*Interface: TimelineViewModel.uiState* | — | Map rows to milestones and sort by time<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: TimelineRepository.observe* | Re-emit the rows after the Room invalidation<br>*Interface: TimelineDao.observe* | — | — | — | — | — |
| → Output State | List shows Mốc lặp mỗi 20 phút · Nhắc câu bắt buộc | Form closed; 1 repeat row | — | Timeline = 1 repeat milestone: 1,200 s, every 1,200 s | — | — | — | — | — | — |

###### 3.1.4.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_003_SQ_002

#### Sequence: LD_TimelinePlan_UC_003_SQ_002 — Add a repeat milestone every 20 minutes   (Scenario: LD_TimelinePlan_UC_003_SC_ALTERNATE_001)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=RepeatMilestoneService · P5=TimelineRepository · P6=TimelineDao · P7=SessionRepository · P8=AuthRepository · P9=SyncEngine · P10=AppStartGate · P11=TimeSource
Input States: TimelineScreen = Repeat form open: 20 minutes; TimelineViewModel = editable, repeat form open with 20 minutes; TimelineRepository = 0 milestones; SessionRepository = Planned duration 3,600 s; AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Lưu mốc lặp" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent SaveRepeat |
| 2.1.1 | TimelineViewModel | TimelineViewModel | build RepeatDraft: phrase id, phrase text, 20 minutes, set busy (internal) | — | self |  | a text that is not a whole number of minutes gives the form error interval_out_of_range, busy is cleared and nothing is saved (A-F06-205) |
| 2.1.2 | TimelineViewModel | RepeatMilestoneService | RepeatMilestoneService.save(sessionId, draft) | String, RepeatDraft → Result<TimelineItem> | sync |  | busy flag set; main-safe |
| 2.1.2.1 | RepeatMilestoneService | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | planned 3,600 s = 60 minutes |
| 2.1.2.2 | RepeatMilestoneService | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | no existing milestone |
| 2.1.2.2.1 | TimelineRepository | TimelineDao | TimelineDao.items(sessionId) | String → List<TimelineItemEntity> | sync |  | thread=Dispatchers.IO |
| 2.1.2.3 | RepeatMilestoneService | RepeatMilestoneService | check 20 minutes within 1 to 60 and no repeat milestone for the phrase (internal) | — | self | alt [valid] |  |
| 2.1.2.3.1 | RepeatMilestoneService | TimelineRepository | TimelineRepository.upsert(sessionId, item) | String, TimelineItem → Result<Unit> | sync |  | new id; atSeconds = repeatEverySec = 1,200; sound off; a Room write error is caught in the repository and returned as a StorageFailed failure result, then no sync is requested |
| 2.1.2.3.1.1 | TimelineRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F06-201) |
| 2.1.2.3.1.2 | TimelineRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | current owner id (guest or user id) |
| 2.1.2.3.1.3 | TimelineRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at |
| 2.1.2.3.1.4 | TimelineRepository | TimelineDao | TimelineDao.upsert(entity) | TimelineItemEntity → Unit | sync |  | thread=Dispatchers.IO; dirty = true; Output: TimelineRepository = 1 repeat milestone stored |
| 2.1.2.3.1.5 | TimelineRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2.3.2 | — | — | — | — | — | end |  |
| 2.1.3 | TimelineViewModel | TimelineViewModel | check the result of the command (internal) | — | self | alt [success] | main-safe |
| 2.1.3.1 | TimelineViewModel | TimelineViewModel | close the form and clear busy (internal) | — | self |  | Output: TimelineViewModel = form closed |
| 2.1.3.2 | — | — | — | — | — | else [StorageFailed] | the Room write failed, the repository returned a failure result and nothing was stored (A-F06-204) |
| 2.1.3.3 | TimelineViewModel | TimelineViewModel | keep the form open with the typed values and clear busy (internal) | — | self |  | Output on failure only, the form is not closed |
| 2.1.3.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("storage_failed"); thread=Main |
| 2.1.3.5 | — | — | — | — | — | end |  |
| 3 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT; emitted only after a successful write |
| 3.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 3.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | thread=Main (collector in viewModelScope) |
| 3.2.1 | TimelineViewModel | TimelineViewModel | build the TimelineRowUi list and publish UiState (internal) | — | self |  | Output: TimelineViewModel = 1 repeat row |
| 3.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = Mốc lặp mỗi 20 phút · Nhắc câu bắt buộc; 1 s budget ends |

##### 3.1.4.2.2 Change the Interval of an Existing Repeat Milestone

###### 3.1.4.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_003_SC_ALTERNATE_002<br>
**Sequence ID:** LD_TimelinePlan_UC_003_SQ_003<br>
**Description:** The user changes a 15-minute repeat milestone to 10 minutes; its first time and period become 600 seconds. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | RepeatMilestoneService | TimelineRepository | TimelineDao | SessionRepository | AuthRepository | SyncEngine | AppStartGate | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Edit form open: 10 minutes | Editable; repeat form open (edit) | — | Timeline = 1 repeat milestone: 900 s, every 900 s | — | Planned duration = 3,600 s | — | — | Ready | — |
| 1. Tap Lưu mốc lặp | Capture the tap on Lưu mốc lặp and send the SaveRepeat event<br>*Interface: TimelineViewModel.onEvent* | 1. Receive the event<br>2. Build the draft with the same id and 10 minutes, set busy (internal)<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | Request the save<br>*Interface: RepeatMilestoneService.save* | Receive the save request<br>*Interface: RepeatMilestoneService.save* | — | — | — | — | — | — | — |
| 2. Validate the repeat milestone | — | — | Request the planned duration<br>*Interface: SessionRepository.config* | — | — | Return SessionConfig: 3,600 s<br>*Interface: SessionRepository.config* | — | — | — | — |
| ↳ | — | — | Request the existing milestones<br>*Interface: TimelineRepository.items* | Read the rows and return the milestones<br>*Incoming Interface: TimelineRepository.items*<br>*Outgoing Interface: TimelineDao.items* | Return the repeat row at 900 s<br>*Interface: TimelineDao.items* | — | — | — | — | — |
| ↳ | — | — | Check 10 minutes within 1–60; exclude the edited id from the phrase check (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 3. Store the repeat milestone | — | — | Request the upsert of the repeat milestone<br>*Interface: TimelineRepository.upsert* | 1. Receive the upsert<br>2. Wait for the app start, then read owner id and time<br>3. Write the row<br>4. Request a sync after a successful write<br>*Incoming Interface: TimelineRepository.upsert*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: TimelineDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert or update the row, dirty = true<br>*Interface: TimelineDao.upsert* | — | Return the current owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return when the app start is ready<br>*Interface: AppStartGate.await* | Return the current time<br>*Interface: TimeSource.nowMs* |
| 4. Close the form | Show the message only when the write failed<br>*Interface: TimelineViewModel.effects* | Close the form and clear busy; only on a write failure keep the form open and send storage_failed<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — | — |
| 5. Show the list | Render Mốc lặp mỗi 10 phút · Nhắc câu bắt buộc<br>*Interface: TimelineViewModel.uiState* | 1. Receive the milestones<br>2. Build the row list and publish UiState<br>*Interface: TimelineRepository.observe*<br>*Interface: TimelineViewModel.uiState* | — | Map rows to milestones and sort by time<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: TimelineRepository.observe* | Re-emit the rows after the Room invalidation<br>*Interface: TimelineDao.observe* | — | — | — | — | — |
| → Output State | List shows Mốc lặp mỗi 10 phút · Nhắc câu bắt buộc | Form closed; 1 repeat row | — | Timeline = 1 repeat milestone: 600 s, every 600 s | — | — | — | — | — | — |

###### 3.1.4.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_003_SQ_003

#### Sequence: LD_TimelinePlan_UC_003_SQ_003 — Change the interval of a repeat milestone   (Scenario: LD_TimelinePlan_UC_003_SC_ALTERNATE_002)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=RepeatMilestoneService · P5=TimelineRepository · P6=TimelineDao · P7=SessionRepository · P8=AuthRepository · P9=SyncEngine · P10=AppStartGate · P11=TimeSource
Input States: TimelineScreen = Edit form open: 10 minutes; TimelineViewModel = editable, edit form open for the repeat milestone with 10 minutes; TimelineRepository = 1 repeat milestone at 900 s; SessionRepository = Planned duration 3,600 s; AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Lưu mốc lặp" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent SaveRepeat |
| 2.1.1 | TimelineViewModel | TimelineViewModel | build RepeatDraft: keep the milestone id, phrase id, phrase text, 10 minutes, set busy (internal) | — | self |  | a text that is not a whole number of minutes gives the form error interval_out_of_range, busy is cleared and nothing is saved (A-F06-205) |
| 2.1.2 | TimelineViewModel | RepeatMilestoneService | RepeatMilestoneService.save(sessionId, draft) | String, RepeatDraft → Result<TimelineItem> | sync |  | busy flag set; main-safe |
| 2.1.2.1 | RepeatMilestoneService | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | planned 3,600 s = 60 minutes |
| 2.1.2.2 | RepeatMilestoneService | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | existing repeat milestone at 900 s |
| 2.1.2.2.1 | TimelineRepository | TimelineDao | TimelineDao.items(sessionId) | String → List<TimelineItemEntity> | sync |  | thread=Dispatchers.IO |
| 2.1.2.3 | RepeatMilestoneService | RepeatMilestoneService | check 10 minutes within 1 to 60; the edited id is excluded from the phrase check (internal) | — | self | alt [valid] |  |
| 2.1.2.3.1 | RepeatMilestoneService | TimelineRepository | TimelineRepository.upsert(sessionId, item) | String, TimelineItem → Result<Unit> | sync |  | same id; atSeconds and repeatEverySec change from 900 to 600; other fields unchanged; a Room write error is caught in the repository and returned as a StorageFailed failure result, then no sync is requested |
| 2.1.2.3.1.1 | TimelineRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F06-201) |
| 2.1.2.3.1.2 | TimelineRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | current owner id (guest or user id) |
| 2.1.2.3.1.3 | TimelineRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at |
| 2.1.2.3.1.4 | TimelineRepository | TimelineDao | TimelineDao.upsert(entity) | TimelineItemEntity → Unit | sync |  | thread=Dispatchers.IO; dirty = true; Output: TimelineRepository = 1 repeat milestone, 600 s |
| 2.1.2.3.1.5 | TimelineRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2.3.2 | — | — | — | — | — | end |  |
| 2.1.3 | TimelineViewModel | TimelineViewModel | check the result of the command (internal) | — | self | alt [success] | main-safe |
| 2.1.3.1 | TimelineViewModel | TimelineViewModel | close the form and clear busy (internal) | — | self |  | Output: TimelineViewModel = form closed |
| 2.1.3.2 | — | — | — | — | — | else [StorageFailed] | the Room write failed, the repository returned a failure result and nothing was stored (A-F06-204) |
| 2.1.3.3 | TimelineViewModel | TimelineViewModel | keep the form open with the typed values and clear busy (internal) | — | self |  | Output on failure only, the form is not closed |
| 2.1.3.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("storage_failed"); thread=Main |
| 2.1.3.5 | — | — | — | — | — | end |  |
| 3 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT; emitted only after a successful write |
| 3.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 3.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | thread=Main (collector in viewModelScope) |
| 3.2.1 | TimelineViewModel | TimelineViewModel | build the TimelineRowUi list and publish UiState (internal) | — | self |  | Output: TimelineViewModel = 1 repeat row |
| 3.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = Mốc lặp mỗi 10 phút · Nhắc câu bắt buộc; 1 s budget ends |

#### 3.1.4.3 Edge Scenario

##### 3.1.4.3.1 Accept a Repeat Interval of 1 Minute

###### 3.1.4.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_003_SC_EDGE_001<br>
**Sequence ID:** LD_TimelinePlan_UC_003_SQ_004<br>
**Description:** The user saves a repeat milestone with a 1-minute interval, the lower bound; first time and period are 60 seconds. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | RepeatMilestoneService | TimelineRepository | TimelineDao | SessionRepository | AuthRepository | SyncEngine | AppStartGate | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Repeat form open: 1 minute | Editable; repeat form open | — | Timeline = 0 milestones | — | Planned duration = 3,600 s | — | — | Ready | — |
| 1. Tap Lưu mốc lặp | Capture the tap on Lưu mốc lặp and send the SaveRepeat event<br>*Interface: TimelineViewModel.onEvent* | 1. Receive the event<br>2. Build the draft with 1 minute and set busy (internal)<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | Request the save<br>*Interface: RepeatMilestoneService.save* | Receive the save request<br>*Interface: RepeatMilestoneService.save* | — | — | — | — | — | — | — |
| 2. Validate the repeat milestone | — | — | Request the planned duration<br>*Interface: SessionRepository.config* | — | — | Return SessionConfig: 3,600 s<br>*Interface: SessionRepository.config* | — | — | — | — |
| ↳ | — | — | Request the existing milestones<br>*Interface: TimelineRepository.items* | Read the rows and return the milestones<br>*Incoming Interface: TimelineRepository.items*<br>*Outgoing Interface: TimelineDao.items* | Return no row<br>*Interface: TimelineDao.items* | — | — | — | — | — |
| ↳ | — | — | Check 1 minute (lower bound, accepted) and no repeat for the phrase (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 3. Store the repeat milestone | — | — | Request the upsert of the repeat milestone<br>*Interface: TimelineRepository.upsert* | 1. Receive the upsert<br>2. Wait for the app start, then read owner id and time<br>3. Write the row<br>4. Request a sync after a successful write<br>*Incoming Interface: TimelineRepository.upsert*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: TimelineDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert or update the row, dirty = true<br>*Interface: TimelineDao.upsert* | — | Return the current owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return when the app start is ready<br>*Interface: AppStartGate.await* | Return the current time<br>*Interface: TimeSource.nowMs* |
| 4. Close the form | Show the message only when the write failed<br>*Interface: TimelineViewModel.effects* | Close the form and clear busy; only on a write failure keep the form open and send storage_failed<br>*Interface: TimelineViewModel.effects* | — | — | — | — | — | — | — | — |
| 5. Show the list | Render Mốc lặp mỗi 1 phút · Nhắc câu bắt buộc<br>*Interface: TimelineViewModel.uiState* | 1. Receive the milestones<br>2. Build the row list and publish UiState<br>*Interface: TimelineRepository.observe*<br>*Interface: TimelineViewModel.uiState* | — | Map rows to milestones and sort by time<br>*Incoming Interface: TimelineDao.observe*<br>*Outgoing Interface: TimelineRepository.observe* | Re-emit the rows after the Room invalidation<br>*Interface: TimelineDao.observe* | — | — | — | — | — |
| → Output State | List shows Mốc lặp mỗi 1 phút · Nhắc câu bắt buộc | Form closed; 1 repeat row | — | Timeline = 1 repeat milestone: 60 s, every 60 s | — | — | — | — | — | — |

###### 3.1.4.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_003_SQ_004

#### Sequence: LD_TimelinePlan_UC_003_SQ_004 — Accept a repeat interval of 1 minute   (Scenario: LD_TimelinePlan_UC_003_SC_EDGE_001)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=RepeatMilestoneService · P5=TimelineRepository · P6=TimelineDao · P7=SessionRepository · P8=AuthRepository · P9=SyncEngine · P10=AppStartGate · P11=TimeSource
Input States: TimelineScreen = Repeat form open: 1 minute; TimelineViewModel = editable, repeat form open with 1 minute; TimelineRepository = 0 milestones; SessionRepository = Planned duration 3,600 s; AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Lưu mốc lặp" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent SaveRepeat |
| 2.1.1 | TimelineViewModel | TimelineViewModel | build RepeatDraft: phrase id, phrase text, 1 minute, set busy (internal) | — | self |  | a text that is not a whole number of minutes gives the form error interval_out_of_range, busy is cleared and nothing is saved (A-F06-205) |
| 2.1.2 | TimelineViewModel | RepeatMilestoneService | RepeatMilestoneService.save(sessionId, draft) | String, RepeatDraft → Result<TimelineItem> | sync |  | busy flag set; main-safe |
| 2.1.2.1 | RepeatMilestoneService | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | planned 3,600 s = 60 minutes |
| 2.1.2.2 | RepeatMilestoneService | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | no existing milestone |
| 2.1.2.2.1 | TimelineRepository | TimelineDao | TimelineDao.items(sessionId) | String → List<TimelineItemEntity> | sync |  | thread=Dispatchers.IO |
| 2.1.2.3 | RepeatMilestoneService | RepeatMilestoneService | check 1 minute equals the lower bound 1 and is accepted; no repeat milestone for the phrase (internal) | — | self | alt [valid] |  |
| 2.1.2.3.1 | RepeatMilestoneService | TimelineRepository | TimelineRepository.upsert(sessionId, item) | String, TimelineItem → Result<Unit> | sync |  | new id; atSeconds = repeatEverySec = 60; sound off; a Room write error is caught in the repository and returned as a StorageFailed failure result, then no sync is requested |
| 2.1.2.3.1.1 | TimelineRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F06-201) |
| 2.1.2.3.1.2 | TimelineRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | current owner id (guest or user id) |
| 2.1.2.3.1.3 | TimelineRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at |
| 2.1.2.3.1.4 | TimelineRepository | TimelineDao | TimelineDao.upsert(entity) | TimelineItemEntity → Unit | sync |  | thread=Dispatchers.IO; dirty = true; Output: TimelineRepository = 1 repeat milestone stored |
| 2.1.2.3.1.5 | TimelineRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2.3.2 | — | — | — | — | — | end |  |
| 2.1.3 | TimelineViewModel | TimelineViewModel | check the result of the command (internal) | — | self | alt [success] | main-safe |
| 2.1.3.1 | TimelineViewModel | TimelineViewModel | close the form and clear busy (internal) | — | self |  | Output: TimelineViewModel = form closed |
| 2.1.3.2 | — | — | — | — | — | else [StorageFailed] | the Room write failed, the repository returned a failure result and nothing was stored (A-F06-204) |
| 2.1.3.3 | TimelineViewModel | TimelineViewModel | keep the form open with the typed values and clear busy (internal) | — | self |  | Output on failure only, the form is not closed |
| 2.1.3.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.effects() | — → TimelineUiEffect | async |  | UiEffect ShowSnackbar("storage_failed"); thread=Main |
| 2.1.3.5 | — | — | — | — | — | end |  |
| 3 | TimelineDao | TimelineRepository | TimelineDao.observe(sessionId) | String → List<TimelineItemEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT; emitted only after a successful write |
| 3.1 | TimelineRepository | TimelineRepository | map entities to TimelineItem and sort by atSeconds ascending (internal) | — | self |  |  |
| 3.2 | TimelineRepository | TimelineViewModel | TimelineRepository.observe(sessionId) | String → List<TimelineItem> | async |  | thread=Main (collector in viewModelScope) |
| 3.2.1 | TimelineViewModel | TimelineViewModel | build the TimelineRowUi list and publish UiState (internal) | — | self |  | Output: TimelineViewModel = 1 repeat row |
| 3.2.2 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = Mốc lặp mỗi 1 phút · Nhắc câu bắt buộc; 1 s budget ends |

#### 3.1.4.4 Exception Scenario

##### 3.1.4.4.1 Reject a Repeat Interval Longer Than the Planned Duration

###### 3.1.4.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_003_SC_EXCEPTION_001<br>
**Sequence ID:** LD_TimelinePlan_UC_003_SQ_005<br>
**Description:** The user saves a repeat milestone with 61 minutes in a 60-minute session; it is rejected with a message. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | RepeatMilestoneService | TimelineRepository | TimelineDao | SessionRepository |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Repeat form open: 61 minutes | Editable; repeat form open | — | Timeline = 0 milestones | — | Planned duration = 3,600 s |
| 1. Tap Lưu mốc lặp | Capture the tap on Lưu mốc lặp and send the SaveRepeat event<br>*Interface: TimelineViewModel.onEvent* | 1. Receive the event<br>2. Build the draft with 61 minutes and set busy (internal)<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — |
| ↳ | — | Request the save<br>*Interface: RepeatMilestoneService.save* | Receive the save request<br>*Interface: RepeatMilestoneService.save* | — | — | — |
| 2. Validate the repeat milestone | — | — | Request the planned duration<br>*Interface: SessionRepository.config* | — | — | Return SessionConfig: 3,600 s<br>*Interface: SessionRepository.config* |
| ↳ | — | — | Request the existing milestones<br>*Interface: TimelineRepository.items* | Read the rows and return the milestones<br>*Incoming Interface: TimelineRepository.items*<br>*Outgoing Interface: TimelineDao.items* | Return no row<br>*Interface: TimelineDao.items* | — |
| ↳ | — | — | Check 61 minutes against 1–60 (internal)<br>*Interface: Not needed* | — | — | — |
| 3. Reject the repeat milestone | Show the message inside the open form<br>*Interface: TimelineViewModel.uiState* | Keep the form open, set the message "Nhập số phút từ 1 đến 60", clear busy, publish UiState<br>*Interface: TimelineViewModel.uiState* | Return the failure TimelineError.IntervalOutOfRange(60); nothing is written (internal)<br>*Interface: Not needed* | — | — | — |
| → Output State | Form shows "Nhập số phút từ 1 đến 60" | Form open with message | — | Timeline = 0 milestones (unchanged) | — | — |

###### 3.1.4.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_003_SQ_005

#### Sequence: LD_TimelinePlan_UC_003_SQ_005 — Reject a repeat interval longer than the planned duration   (Scenario: LD_TimelinePlan_UC_003_SC_EXCEPTION_001)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=RepeatMilestoneService · P5=TimelineRepository · P6=TimelineDao · P7=SessionRepository
Input States: TimelineScreen = Repeat form open: 61 minutes; TimelineViewModel = editable, repeat form open with 61 minutes; TimelineRepository = 0 milestones; SessionRepository = Planned duration 3,600 s
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Lưu mốc lặp" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent SaveRepeat |
| 2.1.1 | TimelineViewModel | TimelineViewModel | build RepeatDraft: phrase id, phrase text, 61 minutes, set busy (internal) | — | self |  | a text that is not a whole number of minutes gives the form error interval_out_of_range, busy is cleared and nothing is saved (A-F06-205) |
| 2.1.2 | TimelineViewModel | RepeatMilestoneService | RepeatMilestoneService.save(sessionId, draft) | String, RepeatDraft → Result<TimelineItem> | sync |  | busy flag set; main-safe |
| 2.1.2.1 | RepeatMilestoneService | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | planned 3,600 s = 60 minutes |
| 2.1.2.2 | RepeatMilestoneService | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | no existing milestone |
| 2.1.2.2.1 | TimelineRepository | TimelineDao | TimelineDao.items(sessionId) | String → List<TimelineItemEntity> | sync |  | thread=Dispatchers.IO; Output: TimelineRepository = 0 milestones (unchanged) |
| 2.1.2.3 | RepeatMilestoneService | RepeatMilestoneService | check 61 minutes against the range 1 to 60 (internal) | — | self | alt [61 minutes is greater than the planned 60 minutes] |  |
| 2.1.2.3.1 | RepeatMilestoneService | RepeatMilestoneService | return Result.failure(TimelineError.IntervalOutOfRange(60)); the error is detected here and nothing is written (internal) | — | self |  |  |
| 2.1.2.3.2 | — | — | — | — | — | end |  |
| 2.1.3 | TimelineViewModel | TimelineViewModel | handle the failure: keep the form open, set the form error "Nhập số phút từ 1 đến 60", clear busy (internal) | — | self |  | Output: TimelineViewModel = form open with message |
| 2.1.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = form shows the message; 1 s budget ends |

##### 3.1.4.4.2 Reject a Second Repeat Milestone for the Same Mandatory Phrase

###### 3.1.4.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_TimelinePlan_UC_003_SC_EXCEPTION_002<br>
**Sequence ID:** LD_TimelinePlan_UC_003_SQ_006<br>
**Description:** The user saves a repeat milestone for a phrase that already has one; it is rejected with a message. Trigger: Touch

| Step | TimelineScreen | TimelineViewModel | RepeatMilestoneService | TimelineRepository | TimelineDao | SessionRepository |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Repeat form open: 15 minutes | Editable; repeat form open | — | Timeline = 1 repeat milestone at 900 s | — | Planned duration = 3,600 s |
| 1. Tap Lưu mốc lặp | Capture the tap on Lưu mốc lặp and send the SaveRepeat event<br>*Interface: TimelineViewModel.onEvent* | 1. Receive the event<br>2. Build the draft with 15 minutes and set busy (internal)<br>*Interface: TimelineViewModel.onEvent* | — | — | — | — |
| ↳ | — | Request the save<br>*Interface: RepeatMilestoneService.save* | Receive the save request<br>*Interface: RepeatMilestoneService.save* | — | — | — |
| 2. Validate the repeat milestone | — | — | Request the planned duration<br>*Interface: SessionRepository.config* | — | — | Return SessionConfig: 3,600 s<br>*Interface: SessionRepository.config* |
| ↳ | — | — | Request the existing milestones<br>*Interface: TimelineRepository.items* | Read the rows and return the milestones<br>*Incoming Interface: TimelineRepository.items*<br>*Outgoing Interface: TimelineDao.items* | Return the repeat row at 900 s<br>*Interface: TimelineDao.items* | — |
| ↳ | — | — | Check the range and look for another repeat for the phrase (internal)<br>*Interface: Not needed* | — | — | — |
| 3. Reject the repeat milestone | Show the message inside the open form<br>*Interface: TimelineViewModel.uiState* | Keep the form open, set the message "Đã có mốc lặp cho câu bắt buộc này", clear busy, publish UiState<br>*Interface: TimelineViewModel.uiState* | Return the failure TimelineError.DuplicateRepeat; nothing is written (internal)<br>*Interface: Not needed* | — | — | — |
| → Output State | Form shows "Đã có mốc lặp cho câu bắt buộc này" | Form open with message | — | Timeline = 1 repeat milestone (unchanged) | — | — |

###### 3.1.4.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_TimelinePlan_UC_003_SQ_006

#### Sequence: LD_TimelinePlan_UC_003_SQ_006 — Reject a second repeat milestone for the same phrase   (Scenario: LD_TimelinePlan_UC_003_SC_EXCEPTION_002)
Participants: P1=User · P2=TimelineScreen · P3=TimelineViewModel · P4=RepeatMilestoneService · P5=TimelineRepository · P6=TimelineDao · P7=SessionRepository
Input States: TimelineScreen = Repeat form open: 15 minutes; TimelineViewModel = editable, repeat form open with 15 minutes; TimelineRepository = 1 repeat milestone at 900 s; SessionRepository = Planned duration 3,600 s
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_TimelinePlanner_INIT_SQ_001] | Step 1 only; S08 open, collectors registered |
| 2 | User | TimelineScreen | tap "Lưu mốc lặp" | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | TimelineScreen | TimelineViewModel | TimelineViewModel.onEvent(event) | TimelineUiEvent → Unit | sync |  | UiEvent SaveRepeat |
| 2.1.1 | TimelineViewModel | TimelineViewModel | build RepeatDraft: phrase id, phrase text, 15 minutes, set busy (internal) | — | self |  | a text that is not a whole number of minutes gives the form error interval_out_of_range, busy is cleared and nothing is saved (A-F06-205) |
| 2.1.2 | TimelineViewModel | RepeatMilestoneService | RepeatMilestoneService.save(sessionId, draft) | String, RepeatDraft → Result<TimelineItem> | sync |  | busy flag set; main-safe |
| 2.1.2.1 | RepeatMilestoneService | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | planned 3,600 s = 60 minutes |
| 2.1.2.2 | RepeatMilestoneService | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | existing repeat milestone for the phrase |
| 2.1.2.2.1 | TimelineRepository | TimelineDao | TimelineDao.items(sessionId) | String → List<TimelineItemEntity> | sync |  | thread=Dispatchers.IO; Output: TimelineRepository = 1 repeat milestone (unchanged) |
| 2.1.2.3 | RepeatMilestoneService | RepeatMilestoneService | check the range and look for another repeat milestone with the same phrase id (internal) | — | self | alt [a repeat milestone for the phrase already exists] |  |
| 2.1.2.3.1 | RepeatMilestoneService | RepeatMilestoneService | return Result.failure(TimelineError.DuplicateRepeat); the error is detected here and nothing is written (internal) | — | self |  |  |
| 2.1.2.3.2 | — | — | — | — | — | end |  |
| 2.1.3 | TimelineViewModel | TimelineViewModel | handle the failure: keep the form open, set the form error "Đã có mốc lặp cho câu bắt buộc này", clear busy (internal) | — | self |  | Output: TimelineViewModel = form open with message |
| 2.1.4 | TimelineViewModel | TimelineScreen | TimelineViewModel.uiState() | — → TimelineUiState | async |  | thread=Main; Output: TimelineScreen = form shows the message; 1 s budget ends |


## 3.2 Software Modes

The modes follow the session phases of the SRS operating modes (owner F10); TimelinePlanner reads the phase through `SessionRepository.observePhase` and does not change it; the change READY to PRECHECK is written by F10 after the start action (A-F06-127, A-F06-138, A-SP-28).

| Mode | Description | Entry Condition | Exit Condition | Behavior |
| --- | --- | --- | --- | --- |
| Loading | The first values of S08 are awaited | S08 is opened | The first phase and the first milestone list are received | No rows and no start control; write events are dropped (A-F06-203) |
| Editable | The session is in Pre-Live and the timeline can be changed | The first values arrived and the phase is DRAFT or READY | The phase becomes PRECHECK or later | All events are accepted: add, edit, delete, switch sound, apply a frame, add or edit a repeat milestone; each change is written to the local database first and a sync request follows; no network is needed; the control "Bắt đầu" is shown while the phase is READY and hidden in DRAFT; while `gateDialog` of F10 is set the confirmation dialog of F04 is shown over S08 and the session stays READY until the user confirms (A-SP-43, A-SP-63) |
| Locked | The timeline is read-only | The first phase is not DRAFT or READY, or the phase leaves DRAFT and READY while S08 is open | The phase returns to DRAFT or READY (not expected for the same session in the MVP) | The list is shown; every write event is dropped and the buttons that start a write are disabled; the control "Bắt đầu" stays shown while the phase is PRECHECK, so that the user who comes back from S09 can go on (A-F06-145); DirectorClock reads the milestones in LIVE |
| Command in progress | One write command runs (single-flight) | A write event is accepted in Editable mode | The command ends with success or failure | Further write events are dropped; the list stays as before until the Room Flow emits the new rows; a validation failure keeps the form open with its message; a write failure keeps the form open and sends `storage_failed` (A-F06-204) |

## 3.3 Concurrency Model

Thread names use the dispatchers of `AppDispatchers`; the use cases and repositories are main-safe suspend functions (A-F06-131).

| Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| Main | TimelineScreen, TimelineViewModel, TimelineEditor, RepeatMilestoneService | Main dispatcher (`AppDispatchers.main`) | UI | Each UiEvent and each Flow emission | UiState, effect channel, busy flag; read-only collectors of the UiState and effects of F10 | StateFlow with the ViewModel as single writer; busy flag drops overlapping write events; effects through `Channel(BUFFERED).receiveAsFlow()` |
| Default | TemplateFramePlanner | Dispatchers.Default (`AppDispatchers.default`) | Normal | One tap on "Áp dụng khung mẫu" | Frame constants (read-only), copies of the product and block lists | No shared mutable state; the calculation is a pure function of its inputs |
| IO | TimelineRepository, TimelineDao | Dispatchers.IO (`AppDispatchers.io`) and the Room query executor | Background | Each write; each Room invalidation of `timeline_items` | Room table `timeline_items` | Room transaction for `replaceNonRepeat`; every business write of F06 passes through TimelineRepository; `UserTableDao` of F01 writes the same table for the sync and the account operations with no lock shared with F06, so a remote row can pass the time and phrase rules that are checked before a write (A-F06-202) |

## 3.4 Resource Usage

The SRS has no performance or resource requirement for this function (SRS 4.1 and 4.5). The 1-second limit between a tap and the updated list in the acceptance criteria is the test parameter. The numbers below are estimates, recorded as A-F06-132 and A-F06-133 and not yet measured.

| No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Main | TimelineScreen, TimelineViewModel, TimelineEditor, RepeatMilestoneService | 4 | 1 | 8 | CPU steady ≤ 15 % (ASSUMPTION A-F06-132); tap to updated list ≤ 1 s (SRS acceptance criterion, test parameter) | ASSUMPTION A-F06-132: list of at most 200 rows, form state and use case objects |
| 2 | Default | TemplateFramePlanner | 1 | 0 | 5 | CPU steady ≤ 15 % (ASSUMPTION A-F06-132) | Frame of at most 20 milestones; runs once per tap; idle otherwise |
| 3 | IO | TimelineRepository, TimelineDao | 3 | 1 | 6 | CPU steady ≤ 15 % (ASSUMPTION A-F06-132) | ASSUMPTION A-F06-133: one write transaction of at most 25 rows per action; reference device is a 2019 mid-range phone with 3 GB RAM |
| 4 | Total | All components of the function | 8 | 2 | 8 | CPU steady ≤ 15 % (ASSUMPTION A-F06-132) | Steady values are summed; Peak values are not summed (the maximum is shown) because the peaks do not occur together |
