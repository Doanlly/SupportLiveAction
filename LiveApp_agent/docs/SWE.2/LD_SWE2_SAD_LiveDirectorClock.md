Software Architectural Design

LiveDirectorClock

**Project Code: LD**

| Version | 1.0.5 |
| --- | --- |
| Effective date | 24-Dec-2026 |

Record of change

| No | Date  | Version  | Change Description  | Reason  | Creator  | Reviewer  | Approver  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15-Dec-2026 | 1.0.0 | Section 1: Add introduction<br>Section 2: Add component model, component descriptions, relationships, interfaces and SWE.1 interface traceability<br>Section 3: Add scenario realization of 6 usecases, initialization, modes, concurrency and resources | First created | AI agent (SWE.2) | Owner | - |
| 2 | 16-Dec-2026 | 1.0.1 | Section 2: align with the shared decisions A-SP-35, A-SP-37 and A-SP-40 (milestone_results is a local-only table without an owner column, descriptions of MilestoneResultRepository and MilestoneResultEntity, purposes of the shared ports of F09) | Alignment with decisions A-SP-26..A-SP-42 | AI agent (SWE.2) | Owner | - |
| 3 | 21-Dec-2026 | 1.0.3 | Section 1: design rules, scope and references follow shared_ports v1.2<br>Section 2: DirectorClock and PanicController read the phase through LiveStateReader (A-SP-48); ReportRepository no longer reads DirectorClock.state (A-SP-49); AppStartGate before the plan or the owner id is read (A-SP-51); the `unavailable` flag of ClockState (A-SP-54); `record` returns Result; `scanText` returns Result; one atomic state in PanicController; table columns (A-SP-57); six system panic texts; interfaces 55 to 57<br>Section 3: INIT and the start sequence rewritten in the start order of A-SP-54 with the failed-start branch; `ref` step limits and parameters (A-SP-50); Input States, Output lines and the failure branches of the result write and of the scan | 2026-12-21 PROP-02 and review fixes | AI agent (SWE.2) | Owner | - |
| 4 | 24-Dec-2026 | 1.0.4 | 24-Dec-2026 cross-SAD reconciliation<br>Sections 2 and 3: `DirectorClock.stop` is a suspend function that returns after the pending milestone result writes, at most 500 ms (No. 2 of 2.4, the mode and thread tables, the note of the end sequence) | Cross-SAD reconciliation (A-SP-10) | AI agent (SWE.2) | Owner | - |
| 5 | 24-Dec-2026 | 1.0.5 | 24-Dec-2026 PROP-03<br>U7: the clock pane draws the elapsed time as the large number and the remaining time smaller<br>U5: in landscape LiveScreen places the clock pane in the left column | PROP-03 (approved by the project owner) | AI agent (SWE.2) | Owner | - |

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
    - [3.1.2 DirectorClock – Display Director Clock](#312-directorclock--display-director-clock)
    - [3.1.3 DirectorClock – Announce Timeline Milestone and Record Result](#313-directorclock--announce-timeline-milestone-and-record-result)
    - [3.1.4 DirectorClock – Signal Mandatory-Phrase Milestones to the Guardian](#314-directorclock--signal-mandatory-phrase-milestones-to-the-guardian)
    - [3.1.5 PanicButtons – Show Panic Buttons for the Session Type](#315-panicbuttons--show-panic-buttons-for-the-session-type)
    - [3.1.6 PanicButtons – Use a Panic Button](#316-panicbuttons--use-a-panic-button)
    - [3.1.7 PanicButtons – Compose Custom Panic Text](#317-panicbuttons--compose-custom-panic-text)
  - [3.2 Software Modes](#32-software-modes)
  - [3.3 Concurrency Model](#33-concurrency-model)
  - [3.4 Resource Usage](#34-resource-usage)

# 1 Introduction
This document is the Software Architectural Design (SWE.2) of function F09 LiveDirectorClock of the Livestream Director app (project code LD). It turns the SWE.1 requirements of the function into components, interfaces and scenario sequences. Structures are shown as tables (T-CMP, T-SEQ); no diagram images are used.

## 1.1 Purpose
This SAD defines the software architecture of LiveDirectorClock: the components, their responsibilities, relationships and interfaces, and the dynamic realization of the 6 usecases and 26 scenarios of its SRS. LiveDirectorClock gives the seller the director clock on screen S10 (elapsed time, remaining time, next milestone), announces each milestone of the timeline with a large banner, the Ting and a vibration and records the answer "Xong" or "Bỏ qua", signals the milestones of a mandatory phrase to the Guardian, and offers three panic buttons with a popup whose text is a system template or, for a Pro user, a custom text that has passed the precheck.

Design rules that govern the implementation:
- The clock counts from the monotonic clock of the device and never from the ASR or the microphone, so it keeps running in every running phase of the session (LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK) and stops only at ENDED (A-F09-104, A-F09-105).
- The timeline is read once when LiveEngine starts the clock and never again; the clock holds an immutable milestone plan in memory (A-SP-10). LiveEngine starts the clock once, after the Guardian is armed and the teleprompter started and before it publishes the phase LIVE; screen S10 opens last, so the panes attach to a clock that already runs and F09 never starts it again. A failed start leaves the session LIVE and the clock pane shows `pane_unavailable` (A-SP-54, A-F09-211).
- DirectorClock and PanicController read the session phase through `LiveStateReader` (provider `LiveStateHolder` in `core`) and do not depend on LiveEngine; every read of the plan or of the owner id follows `AppStartGate.await()` (A-SP-48, A-SP-51, A-F09-200, A-F09-207).
- One engine coroutine on the Default dispatcher owns all clock state; the signal to the Guardian, the result write and the player calls never block it (A-F09-102, A-F09-108).
- The banner and its buttons are always shown at a milestone; the Ting needs the flag of the milestone and the setting "Âm Ting"; the vibration needs the setting "Rung". The clock never changes a stream volume (A-F09-108).
- A repeat milestone only signals the Guardian; the reminder card is the Guardian's (A-F09-110). A panic popup is opened from memory within 300 ms and holds the teleprompter position through one `holdForPopup` call per change (A-F09-116, A-F09-117).
- Custom panic text is a Pro benefit and is used in Live only when its precheck status is passed; otherwise the system template is shown without any message (A-F09-115). The precheck is a hint, not a guarantee of compliance.
- The hard constraints C-1..C-4 and BR-004 are not touched: no AI service, no payment, no data of other apps; the function sends no network request and stores no audio and no transcript, only the milestone id, the result and the elapsed seconds. The app never claims that a session is compliant (BR-005: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật.").

## 1.2 Scope
The SAD covers FR-LIVE-008 (elapsed time, remaining time and next milestone), FR-LIVE-009 (milestone banner, Ting, vibration, "Xong"/"Bỏ qua" and the recorded result), FR-LIVE-010 (three panic buttons by session type, popup, custom text for the Pro plan, precheck of the custom text), and the alert feedback settings of PROP-01/B5 as they apply at a milestone. It realizes the usecases LD_DirectorClock_UC_001..003 and LD_PanicButtons_UC_001..003.

Components in scope (MAIN): ClockBar, ClockPresenter, PanicPanel, PanicPresenter, PanicEditorPane, PanicEditorViewModel, DirectorClock, MilestoneSchedule, FeedbackPolicy, PanicController, PanicTextComposer, MilestoneResultRepository, MilestoneResultDao, PanicTemplateRepository and PanicTemplateDao. DirectorClock and PanicController are the owners of the shared port SP-10; the pane contract of the two panes follows A-SP-21.

Boundary with other functions and systems:
- LiveSessionLifecycle (F10) owns screen S10 (LiveScreen, LiveViewModel), the session state machine (LiveEngine) and the checkpoint; they appear here as RELATED components. LiveEngine starts the clock in its start order, stops it at the end and writes the session phase through `LiveStateWriter`; LiveViewModel creates the two presenters of this function when S10 opens.
- TimelinePlanner (F06) owns the milestones and the repeat milestones; the clock only reads them. LiveGuardian (F08) owns the reminder of the mandatory phrase and receives the signals. LiveTeleprompter (F07) owns the position and the return to the sentence when the popup closes.
- PreCheck (F04) owns the scan of a text; BillingEntitlement (F13) owns the plan; AppSettings (F14) owns the alert feedback settings and the players of the vibration and the Ting; SessionSetup (F02) owns the session, the products and the editing frame of S07; PostLiveReport (F11) computes the Execution Rate from the stored results, which it reads through `MilestoneResultRepository.resultsFor`; it does not read `DirectorClock.state` and takes the elapsed time from `EndedHandover` (A-SP-49).
- No Edge Function, no Supabase call, no Google Play and no AI provider is used. No Android API with a permission is used by this function; the vibration and the Ting go through the players of F14, the orientation is read by LiveScreen from the window configuration, and Compose, ViewModel, Room and Flow are the only platform libraries.

## 1.3 Definitions, Acronyms, and Abbreviations

| No | Term / Acronym | Definition |
| --- | --- | --- |
| 1 | Director clock | The pane of S10 that shows the elapsed time, the remaining time and the next milestone (FR-LIVE-008) |
| 2 | Elapsed time | Seconds since the session entered LIVE, shown as mm:ss with the minutes not capped at 59 |
| 3 | Remaining time | Planned duration minus the elapsed time, never below 00:00 |
| 4 | Milestone | One row of `timeline_items` defined by TimelinePlanner: time, action type, content, related product, sound flag |
| 5 | Repeat milestone | A milestone with `repeat_every_sec` set; it only signals the Guardian and has no banner (A-F09-110) |
| 6 | Milestone banner | The large banner with the content of the milestone and the buttons "Xong" and "Bỏ qua" |
| 7 | Ting | One short sound on the alarm/notification stream, played when the flag of the milestone and the setting "Âm Ting" are both ON |
| 8 | Milestone result | One local record (milestone id, done or skipped, elapsed seconds of the tap) used for the Execution Rate |
| 9 | Panic button / panic popup | One of three buttons fixed at the screen edge / the popup with the text of the pressed button |
| 10 | System template / custom text | `panic_templates` row with owner empty / row of the Pro user with a precheck status |
| 11 | Precheck status | `passed` when the last scan of the custom text found no severity 3 term, `not passed` otherwise |
| 12 | Pane | One part of screen S10 with its own UiState and presenter (A-SP-21); this function owns the clock pane and the panic pane |
| 13 | SP-nn | Shared port nn of `shared_ports.md`: an interface that crosses a function boundary, with a frozen signature |
| 14 | T-CMP / T-SEQ | Text component model tables of section 2.1 / text sequence tables of section 3.1 |

## 1.4 References

| # | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | Source requirements (FR-LIVE-008..010, FR-TML-001, FR-TML-003, BR-002, BR-003, BR-005, BR-008, PROP-01/B0 and B5) |
| 2 | LD_SWE1_LiveDirectorClock_SRS.md | 0.3 | SWE.1 requirements of this function: 6 usecases, 26 scenarios, with the PROP-03 package applied |
| 3 | LiveDirectorClock_QA.md (SWE.1 QA of the function) | - | SWE.1 assumptions and open questions, cited in this SAD as SRS Q1..Q21 |
| 4 | shared_ports.md | v1.2 | Shared interfaces SP-01..SP-31 with frozen signatures and shared data types |
| 5 | component_registry.md | - | Registry of component IDs, layers, packages and modules |
| 6 | LiveDirectorClock_QA_Log.md | - | SWE.2 assumptions (A-F09-nnn) and open questions of this SAD |
| 7 | Android Developers: Kotlin coroutines on Android | - | Dispatchers, Channel, SharedFlow and StateFlow, main-safe suspend functions |
| 8 | Android Developers: Room persistence library | - | Room DAO, transactions, insert conflict strategy |
| 9 | Android Developers: Jetpack Compose | - | Composable state, window configuration |

## 1.5 Overview
Section 2 gives the static architecture: the component model as T-CMP tables (2.1), the component descriptions (2.2), the relationships (2.3), the interfaces (2.4), the data types and the UI keys (2.4.1) and the traceability to the SWE.1 interfaces (2.4.2). All interfaces were designed by the agent; each designed interface is recorded with an `A-F09-nnn` row in the QA log, and the interfaces of other functions are used with the signature and the origin of their owner.

Section 3 gives the dynamic architecture: for the initialization and for each of the 26 scenarios of the 6 usecases a Scenario-Components matrix followed by its T-SEQ sequence (3.1), then the software modes (3.2), the concurrency model (3.3) and the resource usage (3.4). A scenario that needs a running clock or loaded panic buttons starts with a `ref` to the sequence that starts them (LD_DirectorClock_UC_001_SQ_001 and LD_PanicButtons_UC_001_SQ_001); the Note of a `ref` gives the data of the scenario and, for the INIT sequence, the step limit (A-SP-50).

The QA log also holds the open points: interface agreements with other functions as `Q-if-F09-nn`, requests to change the shared ports as `Q-des-F09-nn`, behavior questions as `Q-beh-F09-nn` and specification questions as `Q-spec-F09-nn`. Design decisions that no section cites by number are also listed there as `A-F09-nnn`.
# 2 Static Architecture
## 2.1 Component Model

#### Component Model: CM-LiveDirectorClock-01 — Director clock, milestone announcement, Guardian signals and panic buttons on screen S10, and the panic text editor on screen S07

| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
| --- | --- | --- | --- | --- | --- |
| CMP-UI-CLOCK | ClockBar | UI | Composable | Vẽ thời gian đã trôi qua, thời gian còn lại, mốc kế tiếp và banner mốc lớn với hai nút "Xong" và "Bỏ qua" | CMP-UI-CLOCKPRES |
| CMP-UI-CLOCKPRES | ClockPresenter | Presentation | Presenter | Gom ClockState và thông báo mốc thành ClockUiState (luồng Main), giữ banner, đóng banner ngay khi bấm nút rồi báo cho DirectorClock | CMP-LIVE-CLOCK, CMP-CORE-DISP |
| CMP-UI-PANIC | PanicPanel | UI | Composable | Vẽ ba panic button cố định cạnh phải (ngang) hoặc cạnh dưới (dọc) và popup nội dung xử lý tình huống | CMP-UI-PANICPRES |
| CMP-UI-PANICPRES | PanicPresenter | Presentation | Presenter | Gom danh sách nút và trạng thái popup thành PanicUiState, chuyển thao tác bấm nút và đóng popup sang PanicController | CMP-LIVE-PANIC, CMP-CORE-DISP |
| CMP-UI-CLK-PEDIT | PanicEditorPane | UI | Composable | Vẽ trình soạn văn bản panic trên S07: ba trường theo nút, chế độ chỉ đọc có nhãn "Pro" cho gói Free, đánh dấu cụm severity 3 | CMP-UI-CLK-PEDITVM |
| CMP-UI-CLK-PEDITVM | PanicEditorViewModel | Presentation | Hilt ViewModel | Giữ UiState của trình soạn panic trên S07 và đổi sự kiện mở, lưu thành lệnh cho PanicTextComposer | CMP-UI-CLK-COMPOSE, CMP-CORE-DISP |
| CMP-LIVE-CLOCK | DirectorClock | Domain | Kotlin engine | Đếm thời gian đã trôi qua theo đồng hồ đơn điệu, tới mốc thì thông báo (banner, Ting, rung), ghi kết quả Xong/Bỏ qua và phát tín hiệu mốc cho Guardian; start thất bại thì báo "không khả dụng" | CMP-LIVE-CLK-SCHED, CMP-LIVE-CLK-FBK, CMP-CORE-CLK-RES, CMP-CORE-TML, CMP-CORE-SESS, CMP-CORE-PRODUCT, CMP-DICT, CMP-MATCH-RULES, CMP-BILL-ENT, CMP-LIVE-CKPT, CMP-LIVE-GUARD, CMP-CORE-SET, CMP-CORE-HAPTIC, CMP-CORE-CUE, CMP-CORE-LSH, CMP-CORE-ASG, CMP-CORE-ACC-TECHLOG, CMP-CORE-TIME, CMP-CORE-DISP |
| CMP-LIVE-CLK-SCHED | MilestoneSchedule | Domain | Kotlin component (pure) | Dựng lịch mốc một lần và tính thuần túy mốc đến hạn trong khoảng thời gian và mốc kế tiếp | — |
| CMP-LIVE-CLK-FBK | FeedbackPolicy | Domain | Kotlin component (pure) | Quyết định Ting và rung của một thông báo mốc từ cờ âm báo của mốc và cài đặt phản hồi cảnh báo | — |
| CMP-LIVE-PANIC | PanicController | Domain | Kotlin component (singleton with its own scope) | Nạp ba nút panic khi phiên vào LIVE (mẫu hệ thống hoặc văn bản Pro đã qua tiền kiểm), giữ nút và popup trong một trạng thái nguyên tử, mở/đóng popup và báo teleprompter giữ vị trí | CMP-CORE-CLK-PNC, CMP-CORE-SESS, CMP-BILL-ENT, CMP-LIVE-TPR, CMP-CORE-LSH, CMP-CORE-ASG, CMP-CORE-DISP |
| CMP-UI-CLK-COMPOSE | PanicTextComposer | Domain | Kotlin use case | Chuẩn bị dữ liệu trình soạn (khóa cho Free) và lưu văn bản panic của Pro sau khi quét tiền kiểm, ghi trạng thái passed hoặc not passed; quét thất bại thì không lưu | CMP-CORE-CLK-PNC, CMP-CORE-SESS, CMP-BILL-ENT, CMP-LIVE-PRE, CMP-CORE-ASG |
| CMP-CORE-CLK-RES | MilestoneResultRepository | Data | Repository (Room) | Ghi kết quả mốc (mã mốc, Xong/Bỏ qua, số giây) cục bộ, chạy trên IO, trả Result | CMP-CORE-CLK-RESDAO, CMP-CORE-DISP |
| CMP-CORE-CLK-RESDAO | MilestoneResultDao | Data | Room DAO | Truy cập bảng milestone_results: chèn một dòng, đọc các dòng của phiên | — |
| CMP-CORE-CLK-PNC | PanicTemplateRepository | Data | Repository (Room) | Cung cấp mẫu hệ thống và văn bản tự soạn theo bộ panic của loại phiên; lưu văn bản tự soạn kèm trạng thái tiền kiểm | CMP-CORE-CLK-PNCDAO, CMP-CORE-AUTH, CMP-SYNC-ENGINE, CMP-CORE-TIME, CMP-CORE-DISP, CMP-CORE-ASG |
| CMP-CORE-CLK-PNCDAO | PanicTemplateDao | Data | Room DAO | Truy cập bảng panic_templates: đọc dòng hệ thống và dòng của chủ theo bộ, ghi hoặc cập nhật một dòng | — |
| CMP-UI-LIVE | LiveScreen | UI | Compose Screen | Màn hình S10 (F10): gọi Composable của pane, truyền hướng màn hình | CMP-UI-LIVEVM, CMP-UI-CLOCK, CMP-UI-PANIC |
| CMP-UI-SES-SCRIPT | ScriptEditorScreen | UI | Compose Screen | Khung biên tập S07 (F02): chứa trình soạn panic | CMP-UI-CLK-PEDIT |
| CMP-UI-LIVEVM | LiveViewModel | Presentation | Hilt ViewModel; composes the pane states into `LiveUiState` | ViewModel S10 (F10): tạo presenter, ghép LiveUiState | CMP-UI-CLOCKPRES, CMP-UI-PANICPRES |
| CMP-LIVE-ENGINE | LiveEngine | Domain | Session state machine; the only writer of LiveStateWriter (A-SP-48) | Máy trạng thái phiên (F10): start DirectorClock sau Guardian và teleprompter, stop khi kết thúc, ghi pha qua LiveStateWriter, mở S10 sau cùng | CMP-LIVE-CLOCK, CMP-CORE-LSH |
| CMP-LIVE-GUARD | GuardianEngine | Domain | Kotlin engine (pure) | Guardian (F08): nhận tín hiệu mốc, tự quyết định nhắc | — |
| CMP-LIVE-TPR | TeleprompterEngine | Domain | Kotlin engine | Teleprompter (F07): giữ vị trí câu khi popup mở | — |
| CMP-MATCH-RULES | EffectiveRulesResolver | Domain | Kotlin component (pure) | Luật hiệu lực (F05): câu bắt buộc theo ngành | — |
| CMP-LIVE-PRE | PreCheckService | Domain | Kotlin service (scan, coverage, gate, override log) | Tiền kiểm (F04): quét văn bản panic | — |
| CMP-CORE-TML | TimelineRepository | Data | Repository (Room) | Timeline (F06): đọc một lần khi vào LIVE | — |
| CMP-CORE-SESS | SessionRepository | Data | Repository (Room) | Phiên (F02): cấu hình phiên | — |
| CMP-CORE-PRODUCT | ProductRepository | Data | Repository (Room) | Sản phẩm (F02): ngành hàng của sản phẩm | — |
| CMP-DICT | DictionaryStore | Data | Repository (Room); implements RawRulesSource | Từ điển cục bộ (F12): snapshot | — |
| CMP-BILL-ENT | EntitlementRepository | Data | Repository (cache + Supabase) | Quyền lợi (F13): Free/Pro | — |
| CMP-LIVE-CKPT | CheckpointStore | Data | Repository (Room) | Checkpoint (F10): thời gian đã trôi qua để khôi phục | — |
| CMP-CORE-AUTH | AuthRepository | Data | Repository (Supabase Auth + CMP via PLT-CREDMGR); guest mode | Tài khoản (F01): owner id | — |
| CMP-SYNC-ENGINE | SyncEngine | Data | Sync manager (offline-first, last-write-wins) | Đồng bộ (F01): yêu cầu sau khi ghi | — |
| CMP-CORE-RPT | ReportRepository | Data | Repository (Room) | Báo cáo sau live (F11): đọc kết quả mốc qua MilestoneResultRepository, không đọc DirectorClock (A-SP-49) | CMP-CORE-CLK-RES |
| CMP-CORE-SET | AppSettingsStore | Data | Store (DataStore) | Cài đặt (F14): phản hồi cảnh báo | — |
| CMP-CORE-HAPTIC | HapticPlayer | Data | Adapter (PLT-VIB) | Rung (F14) | — |
| CMP-CORE-CUE | AudioCuePlayer | Data | Adapter (PLT-SOUND) | Âm Ting (F14) | — |
| CMP-CORE-TIME | TimeSource | Core | Kotlin interface (nowMs, elapsedNanos) | Đồng hồ hệ thống (core) | — |
| CMP-CORE-DISP | AppDispatchers | Core | Kotlin object (main, io, default, matcher = Default.limitedParallelism(1)) | Bộ dispatcher (core) | — |
| CMP-CORE-LSH | LiveStateHolder | Core | Singleton; implements LiveStateReader, LiveStateWriter, LiveActivityGate | Chủ trạng thái phiên live (core): chỉ LiveEngine ghi, engine con đọc (A-SP-48) | — |
| CMP-CORE-ASG | AppStartGate | Core | Singleton (ready flow, await) | Cổng nạp xong chủ sở hữu, gói và cài đặt trước khi đọc (A-SP-51) | — |
| CMP-CORE-ACC-TECHLOG | TechLogStore | Data | Store (Room) của F01 | Log kỹ thuật 30 ngày: một dòng khi ghi kết quả mốc thất bại (A-SP-32) | — |

#### Component Relationships: CM-LiveDirectorClock-01

| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| R-01 | LiveEngine | DirectorClock | DirectorClock.start | sync | LiveEngine khởi động đồng hồ khi phiên vào LIVE |
| R-02 | DirectorClock | ClockPresenter | DirectorClock.state | event | StateFlow thời gian đã trôi qua, còn lại, mốc kế tiếp và cờ không khả dụng |
| R-03 | LiveEngine | LiveStateHolder | LiveStateWriter.publish | sync | LiveEngine là bên ghi duy nhất của pha phiên (A-SP-48); ReportRepository không còn đọc DirectorClock (A-SP-49) |
| R-04 | ClockPresenter | DirectorClock | DirectorClock.acknowledge | sync | Presenter báo kết quả Xong/Bỏ qua, xếp hàng rồi trả về |
| R-05 | PanicController | PanicPresenter | PanicController.buttons | event | StateFlow ba nút panic |
| R-06 | PanicPresenter | PanicController | PanicController.open | sync | Presenter báo bấm một nút panic |
| R-07 | DirectorClock | MilestoneSchedule | MilestoneSchedule.build | sync | Dựng lịch mốc khi start |
| R-08 | DirectorClock | FeedbackPolicy | FeedbackPolicy.decide | sync | Quyết định Ting và rung của một thông báo |
| R-09 | DirectorClock | MilestoneResultRepository | MilestoneResultRepository.record | async | Ghi kết quả mốc trong scope kết quả của đồng hồ, không chặn vòng lặp; trả Result (A-F09-208) |
| R-10 | ReportRepository | MilestoneResultRepository | MilestoneResultRepository.resultsFor | sync | Báo cáo đọc kết quả mốc |
| R-11 | MilestoneResultRepository | MilestoneResultDao | MilestoneResultDao.insert | sync | Chèn một dòng kết quả |
| R-12 | PanicController | PanicTemplateRepository | PanicTemplateRepository.templatesFor | sync | Đọc mẫu hệ thống và văn bản của chủ theo bộ panic |
| R-13 | PanicTextComposer | PanicTemplateRepository | PanicTemplateRepository.templatesFor | sync | Đọc mẫu hệ thống và văn bản của chủ theo bộ panic |
| R-14 | PanicTemplateRepository | PanicTemplateDao | PanicTemplateDao.forSet | sync | Đọc dòng hệ thống và dòng của chủ theo bộ |
| R-15 | PanicEditorViewModel | PanicTextComposer | PanicTextComposer.editorData | sync | Nạp dữ liệu trình soạn |
| R-16 | PanicEditorViewModel | PanicEditorPane | PanicEditorViewModel.uiState | event | StateFlow trạng thái trình soạn |
| R-17 | PanicEditorPane | PanicEditorViewModel | PanicEditorViewModel.onEvent | sync | Pane gửi thao tác cho ViewModel |
| R-18 | ScriptEditorScreen | PanicEditorPane | PanicEditorPane.render | sync | Khung S07 gọi Composable của trình soạn panic |
| R-19 | ClockPresenter | LiveViewModel | ClockPresenter.state | event | StateFlow trạng thái pane, LiveViewModel là bên thu |
| R-20 | LiveViewModel | ClockPresenter | ClockPresenter.onEvent | sync | Sự kiện pane: attach/detach và Xong/Bỏ qua |
| R-21 | ClockBar | ClockPresenter | ClockPresenter.onEvent | sync | Sự kiện pane: attach/detach và Xong/Bỏ qua |
| R-22 | PanicPresenter | LiveViewModel | PanicPresenter.state | event | StateFlow trạng thái pane, LiveViewModel là bên thu |
| R-23 | LiveViewModel | PanicPresenter | PanicPresenter.onEvent | sync | Sự kiện pane: attach/detach, bấm nút, đóng popup |
| R-24 | PanicPanel | PanicPresenter | PanicPresenter.onEvent | sync | Sự kiện pane: attach/detach, bấm nút, đóng popup |
| R-25 | LiveViewModel | LiveScreen | LiveViewModel.uiState | event | StateFlow LiveUiState về màn hình |
| R-26 | LiveScreen | ClockBar | ClockBar.render | sync | Màn hình gọi Composable của pane |
| R-27 | LiveScreen | PanicPanel | PanicPanel.render | sync | Màn hình gọi Composable của pane, kèm hướng màn hình |
| R-28 | DirectorClock | TimelineRepository | TimelineRepository.items | sync | Đọc các mốc một lần khi vào LIVE |
| R-29 | DirectorClock | SessionRepository | SessionRepository.config | sync | Đọc cấu hình phiên |
| R-30 | PanicController | SessionRepository | SessionRepository.config | sync | Đọc cấu hình phiên |
| R-31 | PanicTextComposer | SessionRepository | SessionRepository.config | sync | Đọc cấu hình phiên |
| R-32 | DirectorClock | ProductRepository | ProductRepository.products | sync | Đọc sản phẩm của phiên khi start |
| R-33 | DirectorClock | DictionaryStore | DictionaryStore.snapshot | sync | Đọc snapshot từ điển khi start |
| R-34 | DirectorClock | EffectiveRulesResolver | EffectiveRulesResolver.resolve | sync | Hợp nhất luật hiệu lực khi start |
| R-35 | DirectorClock | EntitlementRepository | EntitlementRepository.current | sync | Đọc gói hiện tại |
| R-36 | PanicController | EntitlementRepository | EntitlementRepository.current | sync | Đọc gói hiện tại |
| R-37 | PanicTextComposer | EntitlementRepository | EntitlementRepository.current | sync | Đọc gói hiện tại |
| R-38 | DirectorClock | CheckpointStore | CheckpointStore.latest | sync | Đọc thời gian đã lưu khi start |
| R-39 | DirectorClock | GuardianEngine | GuardianEngine.onMilestone | async | Gửi tín hiệu mốc cho Guardian |
| R-40 | PanicController | TeleprompterEngine | TeleprompterEngine.holdForPopup | sync | Báo teleprompter popup mở/đóng |
| R-41 | DirectorClock | AppSettingsStore | AppSettingsStore.feedback | sync | Đọc cài đặt phản hồi cảnh báo |
| R-42 | DirectorClock | HapticPlayer | HapticPlayer.pulse | sync | Rung một xung |
| R-43 | DirectorClock | AudioCuePlayer | AudioCuePlayer.playTing | sync | Phát âm Ting một lần |
| R-44 | LiveStateHolder | DirectorClock | LiveStateReader.state | event | StateFlow pha phiên; đồng hồ không tiêm LiveEngine (A-SP-48) |
| R-45 | LiveStateHolder | PanicController | LiveStateReader.state | event | StateFlow pha phiên; controller không tiêm LiveEngine (A-SP-48) |
| R-46 | PanicTextComposer | PreCheckService | PreCheckService.scanText | sync | Quét văn bản panic đã gõ |
| R-47 | PanicTemplateRepository | AuthRepository | AuthRepository.ownerId | sync | Đọc owner id |
| R-48 | PanicTemplateRepository | SyncEngine | SyncEngine.requestSync | async | Yêu cầu đồng bộ sau khi ghi |
| R-49 | DirectorClock | TimeSource | TimeSource.elapsedNanos | sync | Đọc đồng hồ đơn điệu |
| R-50 | PanicTemplateRepository | TimeSource | TimeSource.nowMs | sync | Đọc giờ thật |
| R-51 | ClockPresenter | AppDispatchers | AppDispatchers.main | sync | Dispatcher Main |
| R-52 | PanicPresenter | AppDispatchers | AppDispatchers.main | sync | Dispatcher Main |
| R-53 | PanicEditorViewModel | AppDispatchers | AppDispatchers.main | sync | Dispatcher Main |
| R-54 | DirectorClock | AppDispatchers | AppDispatchers.default | sync | Dispatcher Default cho đồng hồ |
| R-55 | MilestoneResultRepository | AppDispatchers | AppDispatchers.io | sync | Dispatcher IO cho Room |
| R-56 | PanicTemplateRepository | AppDispatchers | AppDispatchers.io | sync | Dispatcher IO cho Room |
| R-57 | PanicController | AppDispatchers | AppDispatchers.default | sync | Dispatcher Default của scope singleton mà collector pha chạy trong đó (A-F09-204) |
| R-58 | DirectorClock | AppStartGate | AppStartGate.await | sync | Chờ gói và cài đặt đã nạp trước khi start đọc (A-SP-51) |
| R-59 | PanicController | AppStartGate | AppStartGate.await | sync | Chờ gói đã nạp trước khi nạp ba nút (A-SP-51) |
| R-60 | PanicTextComposer | AppStartGate | AppStartGate.await | sync | Chờ gói đã nạp trước khi đọc (A-SP-51) |
| R-61 | PanicTemplateRepository | AppStartGate | AppStartGate.await | sync | Chờ chủ sở hữu đã nạp trước khi đóng dấu ownerId (A-SP-51) |
| R-62 | DirectorClock | TechLogStore | TechLogStore.append | sync | Ghi một dòng log khi ghi kết quả mốc thất bại (A-F09-208) |

## 2.2 Component Descriptions

### 2.2.1 MAIN Components

---

#### 2.2.1.1 ClockBar

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-CLOCK |
| Layer | UI |
| Type | Composable (clock row and milestone banner) |
| Package | app.livedirector.ui.live.clock |

**Description:** The clock pane of screen S10. It draws the elapsed time as the large number, the remaining time smaller (PROP-03/U7) and the next milestone from the ClockUiState that LiveScreen passes in; in landscape LiveScreen places the pane in the left column of S10 (PROP-03/U5). It shows the times as mm:ss (the minutes are not capped at 59), the placeholder "Không có mốc kế tiếp" when no milestone follows, and the large milestone banner: the content of the milestone in white `#FFFFFF` on `#000000`, framed by `#FBBF24`, with the buttons "Xong" and "Bỏ qua", each with a touch area of at least 64 dp x 64 dp. The banner is laid out so that it never covers the three panic buttons. A tap on a button becomes a ClockUiEvent.Acknowledge. When ClockUiState.unavailable is true (the clock failed to start, the session stays LIVE) it draws the text of the key `pane_unavailable` in place of the three values and no banner.

**Responsibilities:**
- Draws the elapsed time (large), the remaining time (smaller) and the next milestone from ClockUiState
- Draws the milestone banner with its two buttons of at least 64 dp x 64 dp
- Turns a button tap into an acknowledge event for the presenter

**Required Permissions:** N/A

---

#### 2.2.1.2 ClockPresenter

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-CLOCKPRES |
| Layer | Presentation |
| Type | Presenter (pane state reducer) |
| Package | app.livedirector.ui.live.clock |

**Description:** Pane presenter of the clock, created by LiveViewModel. It collects `DirectorClock.state` and `DirectorClock.notices` when S10 opens, after the clock was started (the current ClockState arrives at once), reduces them to ClockUiState on the Main dispatcher (elapsed and remaining as mm:ss, remaining = planned minus elapsed and never below 0, the next milestone or none, the flag `unavailable` copied from ClockState), keeps the banner of the announced milestone (a new notice replaces it), closes the banner in its own state at once when the user taps "Xong" or "Bỏ qua", and then forwards the acknowledgement to DirectorClock.

**Responsibilities:**
- Reduces ClockState and notices to ClockUiState on the Main dispatcher
- Holds the banner: replace on a new notice, close at once on a tap
- Forwards the acknowledgement to DirectorClock without blocking Main

**Required Permissions:** N/A

---

#### 2.2.1.3 PanicPanel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-PANIC |
| Layer | UI |
| Type | Composable (panic buttons and popup) |
| Package | app.livedirector.ui.live.panic |

**Description:** The panic pane of screen S10. It draws the three panic buttons of the PanicUiState that LiveScreen passes in, fixed at the right edge in landscape and at the bottom edge in portrait (the orientation is a render parameter), each with a touch area of at least 64 dp x 64 dp, in the order of the set, on the `#000000` background and outside the scrolling teleprompter so that they keep their place while it scrolls. It draws the popup with the text of the pressed button and a control to close it.

**Responsibilities:**
- Draws the three panic buttons at the edge given by the orientation
- Draws the popup with the text and the close control
- Turns a tap into a panic UI event for the presenter

**Required Permissions:** N/A

---

#### 2.2.1.4 PanicPresenter

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-PANICPRES |
| Layer | Presentation |
| Type | Presenter (pane state reducer) |
| Package | app.livedirector.ui.live.panic |

**Description:** Pane presenter of the panic buttons, created by LiveViewModel. It collects `PanicController.buttons` and `PanicController.popup`, reduces them to PanicUiState on the Main dispatcher (the buttons with their labels, the popup with the text of the pressed button) and forwards the open and close events to PanicController. It holds no text of its own.

**Responsibilities:**
- Reduces the buttons and the popup state to PanicUiState
- Forwards the open and the close events to PanicController

**Required Permissions:** N/A

---

#### 2.2.1.5 PanicEditorPane

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-CLK-PEDIT |
| Layer | UI |
| Type | Composable (panic text editor of S07) |
| Package | app.livedirector.ui.live.panic.editor |

**Description:** Section of screen S07 that ScriptEditorScreen hosts by one call `render(sessionId)`. It resolves its own PanicEditorViewModel, collects the editor state and draws, for each of the three buttons of the session type, the system template and a text field. For the Pro plan the fields are editable with a save control; for the Free plan the system templates are shown as read-only text, the fields are disabled and the label "Pro" is displayed. After a save it marks a severity 3 phrase with its replacement and shows the status passed or not passed.

**Responsibilities:**
- Draws the three fields, the save control and the label "Pro"
- Draws the status and the severity 3 mark with the replacement
- Sends open, save and detach events to its ViewModel

**Required Permissions:** N/A

---

#### 2.2.1.6 PanicEditorViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-CLK-PEDITVM |
| Layer | Presentation |
| Type | Hilt ViewModel (S07 panic editor section) |
| Package | app.livedirector.ui.live.panic.editor |

**Description:** ViewModel of the panic editor section of S07. It keeps PanicEditorUiState (locked flag, the three rows with system text, custom text, status and marks), turns the events PaneAttached, OpenEditor, Save and PaneDetached into calls of PanicTextComposer on the Main scope (the composer is main-safe) and reduces the outcome into the new state.

**Responsibilities:**
- Keeps PanicEditorUiState for the S07 section
- Turns editor events into PanicTextComposer calls
- Reduces the save outcome into the state

**Required Permissions:** N/A

---

#### 2.2.1.7 DirectorClock

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-CLOCK |
| Layer | Domain |
| Type | Kotlin engine (no Android dependency) |
| Package | app.livedirector.live.clock |

**Description:** The director clock and owner of the clock ports of the shared port SP-10. LiveEngine calls `start` once, after the Guardian is armed and the teleprompter started and before the phase LIVE is published (A-SP-54); F09 never calls it again when S10 opens. `start` first waits for `AppStartGate` (the plan and the feedback settings are then loaded, A-SP-51), reads the timeline once, the session, the products, the effective rules and the checkpoint, builds the milestone plan and starts a one-second tick loop. If one of the reads fails it publishes a ClockState with `unavailable = true`, stays stopped and returns a failure; LiveEngine logs it and the session stays LIVE, the clock pane shows `pane_unavailable` (A-F09-211). One consumer coroutine on the Default dispatcher processes the ticks, the session phase (read through `LiveStateReader`, never through LiveEngine, A-SP-48) and the acknowledgements one at a time. On each tick it publishes the ClockState, announces the due milestone (notice, then vibration and Ting by the alert feedback settings), sends the due signals to the Guardian, and on "Xong" or "Bỏ qua" records one result in its own result scope (SupervisorJob, no effect on the loop); a failed write returns a failure that the clock logs with `TechLogStore` and ignores otherwise (A-F09-208). The clock keeps running in LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK and stops at ENDED; the first phase it receives may still be PRECHECK because it starts before LIVE is published, and PRECHECK changes nothing. `stop` is a suspend function: it stops the loop and the signals, then waits for the result writes that are still pending in the result scope, at most 500 ms (also when the clock already stopped at ENDED), so that a reader of the results after `stop` sees them; a write still pending after that goes on and is not cancelled (A-F09-221).

**Responsibilities:**
- Counts the elapsed time from the monotonic clock and publishes ClockState every second
- Announces due milestones and signals the Guardian; records the result of each acknowledgement
- Reads the timeline once at start and restores the elapsed time after a crash
- Publishes an unavailable state when start fails and logs a failed result write
- Returns from `stop` only after the pending result writes, at most 500 ms

**Required Permissions:** N/A

---

#### 2.2.1.8 MilestoneSchedule

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-CLK-SCHED |
| Layer | Domain |
| Type | Kotlin component (pure, no Android dependency) |
| Package | app.livedirector.live.clock |

**Description:** Pure functions over an immutable MilestonePlan. `build` sorts the milestones with a banner, keeps the repeat milestones apart and flags the milestones whose product category has a mandatory phrase; `due` returns, for a range of seconds, the latest milestone with a banner, the earlier ones passed without an answer and the signals for the Guardian (repeat occurrences computed from `at_seconds` and `repeat_every_sec`, product-change milestones); `nextAfter` returns the next milestone with a banner. It reads no clock and holds no state, so it can be tested with plain numbers.

**Responsibilities:**
- Builds the plan from the timeline items
- Returns the milestones and signals that fall in a range of seconds
- Returns the next milestone with a banner

**Required Permissions:** N/A

---

#### 2.2.1.9 FeedbackPolicy

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-CLK-FBK |
| Layer | Domain |
| Type | Kotlin component (pure, no Android dependency) |
| Package | app.livedirector.live.clock |

**Description:** Decides the feedback of one milestone announcement: the Ting is played only when the sound flag of the milestone and the setting "Âm Ting" are both ON; the vibration is one pulse of the chosen level when the setting "Rung" is ON and none when it is OFF. The banner and the buttons do not depend on this decision. It reads no setting store itself.

**Responsibilities:**
- Decides whether the Ting is played
- Decides whether and how strongly the device vibrates

**Required Permissions:** N/A

---

#### 2.2.1.10 PanicController

| Item | Value |
| --- | --- |
| Component ID | CMP-LIVE-PANIC |
| Layer | Domain |
| Type | Kotlin component (no Android dependency) |
| Package | app.livedirector.live.panic |

**Description:** Owner of the panic ports of SP-10. It is a singleton with its own scope (SupervisorJob on the Default dispatcher of `AppDispatchers`, alive as long as the process); the first call of `buttons()` starts one collector of `LiveStateReader.state` in that scope and nobody cancels it (A-F09-204, A-SP-48). When the phase is a running phase and no buttons are loaded for the session, it waits for `AppStartGate`, reads the session type and the plan and loads the three buttons of the set once (the custom text of a Pro user only when its precheck status is passed, otherwise the system template); it clears them at ENDED. The buttons and the popup live in one `PanicState` held by one StateFlow; `buttons()` and `popup()` are views of it. The collector (Default) and `open` / `close` (Main) change it only by atomic `update`, and `open` looks the code up inside the same update, so a tap after ENDED finds no button and does nothing, and the popup can never be open while the list is empty. `open` and `close` touch memory only and call `TeleprompterEngine.holdForPopup` once per change that the update really made; the clock is not touched.

**Responsibilities:**
- Loads the three buttons once when the session is LIVE and clears them at ENDED, in one atomic state with the popup
- Opens and closes the popup from memory within 300 ms
- Pairs each popup change with one holdForPopup call

**Required Permissions:** N/A

---

#### 2.2.1.11 PanicTextComposer

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-CLK-COMPOSE |
| Layer | Domain |
| Type | Kotlin use case (no Android dependency) |
| Package | app.livedirector.ui.live.panic.domain |

**Description:** Use case behind the S07 editor. `editorData` gives the three rows of the session type with the system text, the custom text and its status, and the locked flag (true for the Free plan). `save` refuses the Free plan, scans the typed text with `PreCheckService.scanText`, sets the status passed when the scan succeeded and no hit has severity 3 and not passed otherwise, stores the record in both cases through PanicTemplateRepository and returns the severity 3 marks with their replacements. When the scan returns a failure (`IndexNotReady`) the text counts as not checked, never as clean: `save` stores nothing and returns `NotChecked`, the editor keeps the typed text and the user can save again (A-F09-206, A-SP-51). Before it reads the plan it waits for `AppStartGate`. It lives in module `ui`, in the package `.domain` of the panic feature (A-SP-24, A-F09-203), because it calls billing and live-engine ports (A-F09-122).

**Responsibilities:**
- Prepares the editor rows and the locked flag
- Scans, decides the status and stores the custom text of a Pro user

**Required Permissions:** N/A

---

#### 2.2.1.12 MilestoneResultRepository

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-CLK-RES |
| Layer | Data |
| Type | Repository (Room) |
| Package | app.livedirector.core.clock |

**Description:** Stores one result record per answered milestone (session id, milestone id, result done or skipped, elapsed seconds at the tap) in the local database and reads them back for the post-live report. It moves the work to the IO dispatcher itself, so the caller never blocks, and returns `Result<Unit>` instead of throwing (A-F09-208). The records stay on the device and carry no audio and no transcript; the table `milestone_results` is local-only and never synchronised: its table spec for `UserTableDao` (F01) has `sync = false` and no owner column, and the system operations on it (export, backup, delete by owner through the sessions of the owner) are done by `UserTableDao` (A-SP-36, A-SP-40, A-SP-57, A-F09-127, A-F09-217). It is the single source of the results for PostLiveReport (port SP-24, A-SP-35, A-SP-49).

**Responsibilities:**
- Writes one result record per milestone on the IO dispatcher
- Reads the results of a session for the report

**Required Permissions:** N/A

---

#### 2.2.1.13 MilestoneResultDao

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-CLK-RESDAO |
| Layer | Data |
| Type | Room DAO |
| Package | app.livedirector.core.clock |

**Description:** Room access to the table `milestone_results` (columns beyond SRS 7.1: A-F09-109). `insert` ignores a second row for the same session and milestone, so a repeated acknowledgement stores nothing new.

**Responsibilities:**
- Inserts one result row, ignoring a duplicate
- Reads the rows of a session

**Required Permissions:** N/A

---

#### 2.2.1.14 PanicTemplateRepository

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-CLK-PNC |
| Layer | Data |
| Type | Repository (Room) |
| Package | app.livedirector.core.panic |

**Description:** Gives the panic templates of the set of a session type (sales, or share for review and knowledge): the three system templates with owner empty and the custom rows of the current owner, each with the label and the order of its button, and stores a custom text with its precheck status. Writes wait for `AppStartGate`, are stamped with the owner id and the time, marked dirty, and followed by a sync request. The set code of a session type, the ordered button codes, the labels and the six system texts of this function are the single source of the panic sets (A-F09-202); F02 keeps only the set code of its session types. The system templates are shipped with the app as the seed of section 2.4.1 (A-F09-119, A-F09-215). The system operations on the table (change of owner, mark synced, apply remote rows, delete by owner) are done by `UserTableDao` of F01, with the standard columns and `sync = true` (A-SP-57, A-F09-217).

**Responsibilities:**
- Reads the system and the custom templates of a set
- Stores a custom text with its status and requests a sync

**Required Permissions:** N/A

---

#### 2.2.1.15 PanicTemplateDao

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-CLK-PNCDAO |
| Layer | Data |
| Type | Room DAO |
| Package | app.livedirector.core.panic |

**Description:** Room access to the table `panic_templates` with the standard columns `owner_id`, `updated_at`, `deleted_at`, `dirty` (A-SP-20, A-SP-57): the rows of a set that are system rows or belong to an owner, and the upsert of one row (unique by owner, set and button).

**Responsibilities:**
- Reads the system rows and the owner rows of a set
- Inserts or updates one row

**Required Permissions:** N/A

---

### 2.2.2 RELATED Components

| No. | Component Name | Component ID | Layer | Role in LiveDirectorClock function | Related Use Cases |
| --- | --- | --- | --- | --- | --- |
| 1 | LiveScreen | CMP-UI-LIVE | UI | Screen S10 that composes the panes; it collects the LiveUiState, passes `clock` to ClockBar and `panic` and the orientation to PanicPanel, and places the clock pane in the left column in landscape (PROP-03/U5) | LD_DirectorClock_UC_001: draw the clock<br>LD_DirectorClock_UC_002: draw the banner<br>LD_PanicButtons_UC_001: draw the panic buttons at the edge of the orientation |
| 2 | ScriptEditorScreen | CMP-UI-SES-SCRIPT | UI | Screen S07 (editing frame of F02) that hosts the panic editor section by one call to PanicEditorPane | LD_PanicButtons_UC_003: host the panic editor |
| 3 | LiveViewModel | CMP-UI-LIVEVM | Presentation | Composes the pane states into LiveUiState; it creates ClockPresenter and PanicPresenter, collects their states, binds the pane handlers and sends the attach and detach events | LD_DirectorClock_UC_001: carry the clock state to the screen<br>LD_DirectorClock_UC_002: carry the banner<br>LD_PanicButtons_UC_001: carry the panic state |
| 4 | LiveEngine | CMP-LIVE-ENGINE | Domain | Session state machine: it starts DirectorClock once (after the Guardian is armed and the teleprompter started, before the phase LIVE is published), stops it at the end, writes the session phase through `LiveStateWriter.publish` and opens S10 last; DirectorClock and PanicController do not depend on it (A-SP-48, A-SP-54) | LD_DirectorClock_UC_001: start, stop<br>LD_PanicButtons_UC_001: publish the phase LIVE that loads the buttons and the phase ENDED that clears them |
| 5 | GuardianEngine | CMP-LIVE-GUARD | Domain | Receives the repeat and the product-change milestones of a mandatory phrase and decides itself whether to remind | LD_DirectorClock_UC_003: receive the signal of a milestone |
| 6 | TeleprompterEngine | CMP-LIVE-TPR | Domain | Holds the reading position while a panic popup is displayed and returns to it when the popup is closed | LD_PanicButtons_UC_002: hold the position when the popup opens |
| 7 | EffectiveRulesResolver | CMP-MATCH-RULES | Domain | Merges the effective rules of the session; the clock reads the mandatory phrases by category | LD_DirectorClock_UC_003: know which product categories have a mandatory phrase |
| 8 | PreCheckService | CMP-LIVE-PRE | Domain | Scans a text with the local dictionary and returns a Result with the hits (severity, replacement) or the failure `IndexNotReady` (A-SP-51) | LD_PanicButtons_UC_003: scan the typed panic text |
| 9 | TimelineRepository | CMP-CORE-TML | Data | Gives the milestones of the session, read once when the session enters LIVE | LD_DirectorClock_UC_001: read the milestones |
| 10 | SessionRepository | CMP-CORE-SESS | Data | Gives the planned duration, the session type, the platform and the categories of the session | LD_DirectorClock_UC_001: planned duration and rules query<br>LD_PanicButtons_UC_001: session type<br>LD_PanicButtons_UC_003: session type |
| 11 | ProductRepository | CMP-CORE-PRODUCT | Data | Gives the products of the session with their category | LD_DirectorClock_UC_003: map a product to its category |
| 12 | DictionaryStore | CMP-DICT | Data | Gives the immutable dictionary snapshot that the effective rules are built from | LD_DirectorClock_UC_003: load the mandatory phrases |
| 13 | EntitlementRepository | CMP-BILL-ENT | Data | Gives the plan (Free or Pro), read after `AppStartGate.await()`; a guest is always Free | LD_DirectorClock_UC_003: plan for the rules query<br>LD_PanicButtons_UC_002: custom text only for Pro<br>LD_PanicButtons_UC_003: lock or unlock the editor |
| 14 | CheckpointStore | CMP-LIVE-CKPT | Data | Gives the latest checkpoint of the session so that the clock continues after a crash | LD_DirectorClock_UC_001: restore the elapsed time |
| 15 | AuthRepository | CMP-CORE-AUTH | Data | Gives the owner id that stamps the custom panic rows | LD_PanicButtons_UC_003: stamp the owner |
| 16 | SyncEngine | CMP-SYNC-ENGINE | Data | Receives a sync request after a local write of a custom panic text; no-op for a guest, offline or LIVE | LD_PanicButtons_UC_003: request a sync after the save |
| 17 | ReportRepository | CMP-CORE-RPT | Data | Reads the milestone results through `MilestoneResultRepository.resultsFor` (SP-24) and the elapsed time from `EndedHandover`; it does not read `DirectorClock.state` (A-SP-49, A-F09-201) and appears in no sequence of this SAD | LD_DirectorClock_UC_002: read the results after the session |
| 18 | AppSettingsStore | CMP-CORE-SET | Data | Gives the alert feedback settings (vibration on or off and level, Ting on or off), read from memory at each announcement | LD_DirectorClock_UC_002: decide the vibration and the Ting |
| 19 | HapticPlayer | CMP-CORE-HAPTIC | Data | Plays one vibration pulse of the given level (LIGHT 100 ms, MEDIUM 200 ms, STRONG 400 ms) | LD_DirectorClock_UC_002: vibrate at the milestone |
| 20 | AudioCuePlayer | CMP-CORE-CUE | Data | Plays the Ting once on the alarm/notification stream, never on `STREAM_SYSTEM`, and changes no volume | LD_DirectorClock_UC_002: play the Ting at the milestone |
| 21 | TimeSource | CMP-CORE-TIME | Core | Gives the monotonic time for the tick and the wall time for the restore and the row stamps | LD_DirectorClock_UC_001: count the elapsed time<br>LD_DirectorClock_UC_002: take the elapsed time of a tap |
| 22 | AppDispatchers | CMP-CORE-DISP | Core | Gives the Main, Default and IO dispatchers | LD_DirectorClock_UC_001: pick the dispatcher of each step |
| 23 | LiveStateHolder | CMP-CORE-LSH | Core | Holds the session phase: LiveEngine writes it through `LiveStateWriter.publish`, DirectorClock and PanicController read it through `LiveStateReader.state` (A-SP-48) | LD_DirectorClock_UC_001: keep running in the pauses and stop at ENDED<br>LD_PanicButtons_UC_001: load the buttons at LIVE and clear them at ENDED |
| 24 | AppStartGate | CMP-CORE-ASG | Core | Returns when the owner id, the plan and the settings are loaded, at most 2 s (A-SP-51) | LD_DirectorClock_UC_001: start with the loaded plan and settings<br>LD_PanicButtons_UC_001: load the buttons with the loaded plan<br>LD_PanicButtons_UC_003: read the plan and stamp the owner after the load |
| 25 | TechLogStore | CMP-CORE-ACC-TECHLOG | Data | Keeps one technical log line (no audio, no transcript) for 30 days (A-SP-32) | LD_DirectorClock_UC_002: log a failed result write |

## 2.3 Component Relationships

| No. | Source Component | Target Component | Relationship Type | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | LiveEngine | DirectorClock | UseCase Dependency | LiveEngine starts the clock when the session enters LIVE | Domain to Domain |
| 2 | DirectorClock | ClockPresenter | Flow Subscription | Presenter collects the clock state (StateFlow) | Domain to Presentation |
| 3 | LiveEngine | LiveStateHolder | UseCase Dependency | LiveEngine is the only writer of the session phase (A-SP-48) | Domain to Core |
| 4 | ClockPresenter | DirectorClock | UseCase Dependency | Presenter reports the answer of the user (queued, returns at once) | Presentation to Domain |
| 5 | PanicController | PanicPresenter | Flow Subscription | Presenter collects the panic buttons (StateFlow) | Domain to Presentation |
| 6 | PanicPresenter | PanicController | UseCase Dependency | Presenter reports a tap on a panic button (memory only) | Presentation to Domain |
| 7 | DirectorClock | MilestoneSchedule | UseCase Dependency | Clock builds the milestone plan at start | Domain to Domain |
| 8 | DirectorClock | FeedbackPolicy | UseCase Dependency | Clock asks what feedback an announcement gives | Domain to Domain |
| 9 | DirectorClock | MilestoneResultRepository | Repository Dependency | Clock records the answer in its result scope without blocking its loop; a failure is logged | Domain to Data |
| 10 | ReportRepository | MilestoneResultRepository | Repository Dependency | Report reads the milestone results after the session | Data to Data |
| 11 | MilestoneResultRepository | MilestoneResultDao | Persistence Dependency | Repository inserts the result row | Data to Data |
| 12 | PanicController | PanicTemplateRepository | Repository Dependency | Controller and composer read the templates of the set | Domain to Data |
| 13 | PanicTextComposer | PanicTemplateRepository | Repository Dependency | Controller and composer read the templates of the set | Domain to Data |
| 14 | PanicTemplateRepository | PanicTemplateDao | Persistence Dependency | Repository reads the rows of a set | Data to Data |
| 15 | PanicEditorViewModel | PanicTextComposer | UseCase Dependency | ViewModel loads the editor data | Presentation to Domain |
| 16 | PanicEditorViewModel | PanicEditorPane | Flow Subscription | Pane collects the editor state (StateFlow) | Presentation to UI |
| 17 | PanicEditorPane | PanicEditorViewModel | Presentation Dependency | Pane sends the user actions to its ViewModel (UI to Presentation) | UI to Presentation |
| 18 | ScriptEditorScreen | PanicEditorPane | Presentation Dependency | The editing frame of S07 invokes the section Composable (UI to UI) | UI to UI |
| 19 | ClockPresenter | LiveViewModel | Flow Subscription | LiveViewModel collects the pane state (StateFlow) | Presentation to Presentation |
| 20 | LiveViewModel | ClockPresenter | Presentation Dependency | LiveViewModel and the pane send events to the presenter (Presentation and UI to Presentation) | Presentation to Presentation |
| 21 | ClockBar | ClockPresenter | Presentation Dependency | LiveViewModel and the pane send events to the presenter (Presentation and UI to Presentation) | UI to Presentation |
| 22 | PanicPresenter | LiveViewModel | Flow Subscription | LiveViewModel collects the pane state (StateFlow) | Presentation to Presentation |
| 23 | LiveViewModel | PanicPresenter | Presentation Dependency | LiveViewModel and the pane send events to the presenter (Presentation and UI to Presentation) | Presentation to Presentation |
| 24 | PanicPanel | PanicPresenter | Presentation Dependency | LiveViewModel and the pane send events to the presenter (Presentation and UI to Presentation) | UI to Presentation |
| 25 | LiveViewModel | LiveScreen | Flow Subscription | Screen collects the composed S10 state (StateFlow) | Presentation to UI |
| 26 | LiveScreen | ClockBar | Presentation Dependency | Screen invokes the pane Composable with its state and handler (UI to UI) | UI to UI |
| 27 | LiveScreen | PanicPanel | Presentation Dependency | Screen invokes the pane Composable with its state, the orientation and the handler (UI to UI) | UI to UI |
| 28 | DirectorClock | TimelineRepository | Repository Dependency | Clock reads the milestones once (never mutated in LIVE) | Domain to Data |
| 29 | DirectorClock | SessionRepository | Repository Dependency | Clock, controller and composer read the session configuration | Domain to Data |
| 30 | PanicController | SessionRepository | Repository Dependency | Clock, controller and composer read the session configuration | Domain to Data |
| 31 | PanicTextComposer | SessionRepository | Repository Dependency | Clock, controller and composer read the session configuration | Domain to Data |
| 32 | DirectorClock | ProductRepository | Repository Dependency | Clock reads the products at start | Domain to Data |
| 33 | DirectorClock | DictionaryStore | Repository Dependency | Clock reads the dictionary snapshot at start | Domain to Data |
| 34 | DirectorClock | EffectiveRulesResolver | UseCase Dependency | Clock builds the effective rules at start | Domain to Domain |
| 35 | DirectorClock | EntitlementRepository | Repository Dependency | Clock, controller and composer read the current plan | Domain to Data |
| 36 | PanicController | EntitlementRepository | Repository Dependency | Clock, controller and composer read the current plan | Domain to Data |
| 37 | PanicTextComposer | EntitlementRepository | Repository Dependency | Clock, controller and composer read the current plan | Domain to Data |
| 38 | DirectorClock | CheckpointStore | Repository Dependency | Clock reads the saved elapsed time at start | Domain to Data |
| 39 | DirectorClock | GuardianEngine | UseCase Dependency | Clock sends the signal and returns at once | Domain to Domain |
| 40 | PanicController | TeleprompterEngine | UseCase Dependency | Controller tells the teleprompter that the popup opened or closed | Domain to Domain |
| 41 | DirectorClock | AppSettingsStore | Repository Dependency | Clock reads the feedback settings | Domain to Data |
| 42 | DirectorClock | HapticPlayer | UseCase Dependency | Clock asks for one vibration pulse | Domain to Data |
| 43 | DirectorClock | AudioCuePlayer | UseCase Dependency | Clock asks for the Ting | Domain to Data |
| 44 | LiveStateHolder | DirectorClock | Flow Subscription | Clock and controller collect the session phase (StateFlow) | Core to Domain |
| 45 | LiveStateHolder | PanicController | Flow Subscription | Clock and controller collect the session phase (StateFlow) | Core to Domain |
| 46 | PanicTextComposer | PreCheckService | UseCase Dependency | Composer scans the typed text | Domain to Domain |
| 47 | PanicTemplateRepository | AuthRepository | Repository Dependency | Repository reads the owner id | Data to Data |
| 48 | PanicTemplateRepository | SyncEngine | UseCase Dependency | Repository requests a sync after the write | Data to Data |
| 49 | DirectorClock | TimeSource | UseCase Dependency | Clock reads the monotonic clock | Domain to Core |
| 50 | PanicTemplateRepository | TimeSource | UseCase Dependency | Clock and repository read the wall time | Data to Core |
| 51 | ClockPresenter | AppDispatchers | UseCase Dependency | Presenters and the editor ViewModel use the Main dispatcher | Presentation to Core |
| 52 | PanicPresenter | AppDispatchers | UseCase Dependency | Presenters and the editor ViewModel use the Main dispatcher | Presentation to Core |
| 53 | PanicEditorViewModel | AppDispatchers | UseCase Dependency | Presenters and the editor ViewModel use the Main dispatcher | Presentation to Core |
| 54 | DirectorClock | AppDispatchers | UseCase Dependency | Clock runs its loop on the Default dispatcher | Domain to Core |
| 55 | MilestoneResultRepository | AppDispatchers | UseCase Dependency | Repositories move their database work to the IO dispatcher | Data to Core |
| 56 | PanicTemplateRepository | AppDispatchers | UseCase Dependency | Repositories move their database work to the IO dispatcher | Data to Core |
| 57 | PanicController | AppDispatchers | UseCase Dependency | Controller runs its phase collector in a scope on the Default dispatcher | Domain to Core |
| 58 | DirectorClock | AppStartGate | UseCase Dependency | Clock waits for the loaded plan and settings before it reads them | Domain to Core |
| 59 | PanicController | AppStartGate | UseCase Dependency | Controller waits for the loaded plan before it loads the buttons | Domain to Core |
| 60 | PanicTextComposer | AppStartGate | UseCase Dependency | Composer waits for the loaded plan before it reads it | Domain to Core |
| 61 | PanicTemplateRepository | AppStartGate | UseCase Dependency | Repository waits for the loaded owner id before it stamps a row | Data to Core |
| 62 | DirectorClock | TechLogStore | UseCase Dependency | Clock logs one line when a result write fails | Domain to Data |

## 2.4 Interface Definition

| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | app.livedirector.live.clock | `suspend DirectorClock.start(sessionId: String): Result<Unit>` | DirectorClock | LiveEngine | Start the clock for the session after `AppStartGate.await()`: read the timeline once, build the milestone plan, start the tick loop; on a failed read publish ClockState with `unavailable = true` and return the failure (the session stays LIVE) | DESIGNED A-SP-10 |
| 2 | app.livedirector.live.clock | `suspend DirectorClock.stop(): Unit` | DirectorClock | LiveEngine | Stop the clock, the tick loop and the signals; return after the pending milestone result writes, at most 500 ms (design budget, A-F09-221); never throws | DESIGNED A-SP-10 |
| 3 | app.livedirector.live.clock | `DirectorClock.state(): StateFlow<ClockState>` | DirectorClock | ClockPresenter | Publish the elapsed time, the planned time, the running flag, the next milestone and the unavailable flag | DESIGNED A-SP-10 |
| 4 | app.livedirector.live.clock | `DirectorClock.notices(): SharedFlow<ClockNotice>` | DirectorClock | ClockPresenter | Publish one notice for each announced milestone | DESIGNED A-SP-10 |
| 5 | app.livedirector.live.clock | `DirectorClock.acknowledge(noticeId: String, action: NoticeAction): Unit` | DirectorClock | ClockPresenter | Receive the answer "Xong" or "Bỏ qua" for the announced milestone | DESIGNED A-SP-10 |
| 6 | app.livedirector.live.panic | `PanicController.buttons(): StateFlow<List<PanicButton>>` | PanicController | PanicPresenter | Publish the three panic buttons of the session with their texts | DESIGNED A-SP-10 |
| 7 | app.livedirector.live.panic | `PanicController.open(buttonCode: String): Unit` | PanicController | PanicPresenter | Open the popup of one panic button | DESIGNED A-SP-10 |
| 8 | app.livedirector.live.panic | `PanicController.close(): Unit` | PanicController | PanicPresenter | Close the popup | DESIGNED A-SP-10 |
| 9 | app.livedirector.live.panic | `PanicController.popup(): StateFlow<PanicPopupState>` | PanicController | PanicPresenter | Publish whether the popup is open and for which button | DESIGNED A-SP-10 |
| 10 | app.livedirector.live.clock | `MilestoneSchedule.build(items: List<TimelineItem>, signalProducts: Map<String, String>, skipUpToSec: Int): MilestonePlan` | MilestoneSchedule | DirectorClock | Build the plan once: milestones with a banner sorted by time, repeat milestones apart, the products whose category has a mandatory phrase | DESIGNED A-F09-103 |
| 11 | app.livedirector.live.clock | `MilestoneSchedule.due(plan: MilestonePlan, afterSec: Int, uptoSec: Int): DueMilestones` | MilestoneSchedule | DirectorClock | Return the milestone with a banner, the milestones passed unanswered and the Guardian signals whose time is in the range (afterSec, uptoSec] | DESIGNED A-F09-103 |
| 12 | app.livedirector.live.clock | `MilestoneSchedule.nextAfter(plan: MilestonePlan, elapsedSec: Int): NextMilestone?` | MilestoneSchedule | DirectorClock | Return the next milestone with a banner after the given second, or none | DESIGNED A-F09-103 |
| 13 | app.livedirector.live.clock | `FeedbackPolicy.decide(soundFlag: Boolean, settings: FeedbackSettings): FeedbackPlan` | FeedbackPolicy | DirectorClock | Decide the Ting (flag and setting both ON) and the vibration level (setting ON) of one announcement | DESIGNED A-F09-108 |
| 14 | app.livedirector.core.clock | `suspend MilestoneResultRepository.record(result: MilestoneResult): Result<Unit>` | MilestoneResultRepository | DirectorClock | Store one result record of a milestone (done or skipped, with the elapsed seconds of the tap); a write failure is returned, not thrown | DESIGNED A-F09-208 |
| 15 | app.livedirector.core.clock | `suspend MilestoneResultRepository.resultsFor(sessionId: String): List<MilestoneResult>` | MilestoneResultRepository | ReportRepository | Read the result records of a session for the Execution Rate of the report (shared port SP-24, A-SP-35; the class is the only reader of `milestone_results`, a local-only table) | DESIGNED A-SP-35 |
| 16 | app.livedirector.core.clock | `suspend MilestoneResultDao.insert(entity: MilestoneResultEntity): Unit` | MilestoneResultDao | MilestoneResultRepository | Insert one row; a second row for the same session and milestone is ignored | DESIGNED A-F09-109 |
| 17 | app.livedirector.core.clock | `suspend MilestoneResultDao.forSession(sessionId: String): List<MilestoneResultEntity>` | MilestoneResultDao | MilestoneResultRepository | Read the rows of a session | DESIGNED A-F09-109 |
| 18 | app.livedirector.core.panic | `suspend PanicTemplateRepository.templatesFor(sessionType: SessionType): List<PanicTemplate>` | PanicTemplateRepository | PanicController, PanicTextComposer | Read the three system templates and the custom rows of the current owner for the set of the session type | DESIGNED A-F09-119 |
| 19 | app.livedirector.core.panic | `suspend PanicTemplateRepository.saveCustom(sessionType: SessionType, buttonCode: String, text: String, status: PrecheckStatus): Result<PanicTemplate>` | PanicTemplateRepository | PanicTextComposer | Store the custom text of one button with its precheck status, stamp owner and time, request a sync | DESIGNED A-F09-119 |
| 20 | app.livedirector.core.panic | `suspend PanicTemplateDao.forSet(setCode: String, ownerId: String): List<PanicTemplateEntity>` | PanicTemplateDao | PanicTemplateRepository | Read the system rows and the rows of the owner for a set | DESIGNED A-F09-119 |
| 21 | app.livedirector.core.panic | `suspend PanicTemplateDao.upsert(entity: PanicTemplateEntity): Unit` | PanicTemplateDao | PanicTemplateRepository | Insert or update one row (unique by owner, set and button) | DESIGNED A-F09-119 |
| 22 | app.livedirector.ui.live.panic.domain | `suspend PanicTextComposer.editorData(sessionId: String): PanicEditorData` | PanicTextComposer | PanicEditorViewModel | Give the rows of the editor and the locked flag of the plan | DESIGNED A-F09-120 |
| 23 | app.livedirector.ui.live.panic.domain | `suspend PanicTextComposer.save(sessionId: String, buttonCode: String, text: String): PanicSaveOutcome` | PanicTextComposer | PanicEditorViewModel | Scan the text, decide the status, store the record and return the severity 3 marks; a failed scan returns NotChecked and stores nothing | DESIGNED A-F09-120 |
| 24 | app.livedirector.ui.live.panic.editor | `PanicEditorViewModel.uiState(): StateFlow<PanicEditorUiState>` | PanicEditorViewModel | PanicEditorPane | Expose the state of the panic editor section | DESIGNED A-F09-121 |
| 25 | app.livedirector.ui.live.panic.editor | `PanicEditorViewModel.onEvent(event: PanicEditorUiEvent): Unit` | PanicEditorViewModel | PanicEditorPane | Receive the events of the section: attach, open, save, detach | DESIGNED A-F09-121 |
| 26 | app.livedirector.ui.live.panic.editor | `PanicEditorPane.render(sessionId: String): Unit` | PanicEditorPane | ScriptEditorScreen | Draw the panic editor section of S07 (Composable hosted by the editing frame) | DESIGNED A-F09-121 |
| 27 | app.livedirector.ui.live.clock | `ClockPresenter.state(): StateFlow<ClockUiState>` | ClockPresenter | LiveViewModel | Expose the clock pane state that LiveViewModel composes into LiveUiState | DESIGNED A-SP-21 |
| 28 | app.livedirector.ui.live.clock | `ClockPresenter.onEvent(event: ClockUiEvent): Unit` | ClockPresenter | LiveViewModel, ClockBar | Receive the pane events: attach and detach forwarded by LiveViewModel, the acknowledgement sent by the pane through the handler that LiveViewModel binds | DESIGNED A-SP-21 |
| 29 | app.livedirector.ui.live.panic | `PanicPresenter.state(): StateFlow<PanicUiState>` | PanicPresenter | LiveViewModel | Expose the panic pane state that LiveViewModel composes into LiveUiState | DESIGNED A-SP-21 |
| 30 | app.livedirector.ui.live.panic | `PanicPresenter.onEvent(event: PanicUiEvent): Unit` | PanicPresenter | LiveViewModel, PanicPanel | Receive the pane events: attach and detach forwarded by LiveViewModel, the button taps and the close sent by the pane through the handler that LiveViewModel binds | DESIGNED A-SP-21 |
| 31 | app.livedirector.ui.live | `LiveViewModel.uiState(): StateFlow<LiveUiState>` | LiveViewModel | LiveScreen | Expose the composed S10 state (fields `clock` and `panic` are the pane states); interface owned by F10 and assumed here | DESIGNED A-SP-21 |
| 32 | app.livedirector.ui.live.clock | `ClockBar.render(state: ClockUiState, onEvent: ClockEventHandler): Unit` | ClockBar | LiveScreen | Draw the clock pane (Composable invoked by LiveScreen); the handler is bound by LiveViewModel to `ClockPresenter.onEvent` | DESIGNED A-F09-101 |
| 33 | app.livedirector.ui.live.panic | `PanicPanel.render(state: PanicUiState, orientation: ScreenOrientation, onEvent: PanicEventHandler): Unit` | PanicPanel | LiveScreen | Draw the panic pane (Composable invoked by LiveScreen) at the edge given by the orientation; the handler is bound by LiveViewModel to `PanicPresenter.onEvent` | DESIGNED A-F09-101 |
| 34 | app.livedirector.core.timeline | `suspend TimelineRepository.items(sessionId: String): List<TimelineItem>` | TimelineRepository | DirectorClock | Read the milestones of the session once when the session enters LIVE | DESIGNED A-SP-11 |
| 35 | app.livedirector.core.session | `suspend SessionRepository.config(sessionId: String): SessionConfig` | SessionRepository | DirectorClock, PanicController, PanicTextComposer | Read the planned duration, the session type, the platform and the categories | DESIGNED A-SP-03 |
| 36 | app.livedirector.core.product | `suspend ProductRepository.products(sessionId: String): List<ProductRecord>` | ProductRepository | DirectorClock | Read the products of the session to map a product to its category | DESIGNED A-SP-03 |
| 37 | app.livedirector.dict | `suspend DictionaryStore.snapshot(): DictionarySnapshot` | DictionaryStore | DirectorClock | Read the immutable dictionary snapshot for the mandatory phrases | DESIGNED A-SP-07 |
| 38 | app.livedirector.matcher.rules | `EffectiveRulesResolver.resolve(query: RulesQuery, snapshot: DictionarySnapshot, personal: List<PersonalKeyword>): EffectiveRules` | EffectiveRulesResolver | DirectorClock | Build the effective rules; only the mandatory phrases are used (A-F09-111) | DESIGNED A-SP-06 |
| 39 | app.livedirector.billing.entitlement | `EntitlementRepository.current(): StateFlow<Entitlement>` | EntitlementRepository | DirectorClock, PanicController, PanicTextComposer | Read the plan after `AppStartGate.await()`: rules query for the clock, custom text and editor lock for the panic | DESIGNED A-SP-13 |
| 40 | app.livedirector.live.checkpoint | `suspend CheckpointStore.latest(sessionId: String): Checkpoint?` | CheckpointStore | DirectorClock | Read the latest checkpoint to restore the elapsed time after a crash; shared port SP-21 owned by F10 (A-SP-30) | DESIGNED A-SP-30 |
| 41 | app.livedirector.live.guardian | `GuardianEngine.onMilestone(milestone: GuardianMilestone): Unit` | GuardianEngine | DirectorClock | Signal a repeat or a product-change milestone of a mandatory phrase to the Guardian (queue only) | DESIGNED A-SP-08 |
| 42 | app.livedirector.live.teleprompter | `TeleprompterEngine.holdForPopup(open: Boolean): Unit` | TeleprompterEngine | PanicController | Hold the position while the popup is displayed and return to it when it is closed | DESIGNED A-SP-09 |
| 43 | app.livedirector.core.settings | `AppSettingsStore.feedback(): StateFlow<FeedbackSettings>` | AppSettingsStore | DirectorClock | Read the alert feedback settings from memory at each announcement (loaded: `start` awaited AppStartGate) | DESIGNED A-SP-15 |
| 44 | app.livedirector.core.feedback | `HapticPlayer.pulse(level: HapticLevel): Unit` | HapticPlayer | DirectorClock | Vibrate one pulse of the chosen level at a milestone | DESIGNED A-SP-15 |
| 45 | app.livedirector.core.feedback | `AudioCuePlayer.playTing(): Unit` | AudioCuePlayer | DirectorClock | Play the Ting once on the alarm/notification stream at a milestone | DESIGNED A-SP-15 |
| 46 | app.livedirector.core.gate | `LiveStateReader.state(): StateFlow<LiveSessionState>` | LiveStateHolder | DirectorClock, PanicController | Follow the session phase: keep running in the pauses, stop at ENDED; load and clear the panic buttons; neither component depends on LiveEngine | DESIGNED A-SP-48 |
| 47 | app.livedirector.live.precheck | `suspend PreCheckService.scanText(sessionId: String, text: String): Result<List<MatchHit>>` | PreCheckService | PanicTextComposer | Scan a typed panic text and return the hits with severity and replacement; a failure (`IndexNotReady` after at most 3 s) means "not checked", never clean | DESIGNED A-SP-12 |
| 48 | app.livedirector.core.auth | `AuthRepository.ownerId(): StateFlow<String>` | AuthRepository | PanicTemplateRepository | Read the owner id of the custom rows | DESIGNED A-SP-14 |
| 49 | app.livedirector.sync | `SyncEngine.requestSync(reason: SyncReason): Unit` | SyncEngine | PanicTemplateRepository | Request a sync after a local write of a custom text | DESIGNED A-SP-14 |
| 50 | app.livedirector.core.time | `TimeSource.elapsedNanos(): Long` | TimeSource | DirectorClock | Read the monotonic time for the elapsed time and the tap time; implemented with `SystemClock.elapsedRealtimeNanos()` so that deep sleep is counted (A-F09-219) | DESIGNED A-SP-18 |
| 51 | app.livedirector.core.time | `TimeSource.nowMs(): Long` | TimeSource | DirectorClock, PanicTemplateRepository | Read the wall time for the restore and for the row stamp | DESIGNED A-SP-18 |
| 52 | app.livedirector.core.dispatch | `AppDispatchers.main(): CoroutineDispatcher` | AppDispatchers | ClockPresenter, PanicPresenter, PanicEditorViewModel | Dispatcher of the pane work | DESIGNED A-SP-18 |
| 53 | app.livedirector.core.dispatch | `AppDispatchers.default(): CoroutineDispatcher` | AppDispatchers | DirectorClock, PanicController | Dispatcher of the single consumer coroutine of the clock and of the scope of the phase collector of PanicController | DESIGNED A-SP-18 |
| 54 | app.livedirector.core.dispatch | `AppDispatchers.io(): CoroutineDispatcher` | AppDispatchers | MilestoneResultRepository, PanicTemplateRepository | Dispatcher of the Room reads and writes | DESIGNED A-SP-18 |
| 55 | app.livedirector.core.gate | `LiveStateWriter.publish(state: LiveSessionState): Unit` | LiveStateHolder | LiveEngine | Publish the session phase after it was written; LiveEngine is the only writer (A-SP-48) | DESIGNED A-SP-48 |
| 56 | app.livedirector.core.start | `suspend AppStartGate.await(): Unit` | AppStartGate | DirectorClock, PanicController, PanicTextComposer, PanicTemplateRepository | Return at once when ready, otherwise when the owner id, the plan and the settings are loaded or after 2 s, before the plan is read or the owner id is stamped (A-SP-51) | DESIGNED A-SP-51 |
| 57 | app.livedirector.core.techlog | `suspend TechLogStore.append(source: String, message: String): Unit` | TechLogStore | DirectorClock | Write one technical log line when a result write fails (no audio, no transcript, no milestone content) | DESIGNED A-SP-32 |

### 2.4.1 Data Types & Contracts

| Type | Fields (name: Type) | Used by |
| --- | --- | --- |
| ClockState (SP-10, owner F09) | elapsedSec: Int, plannedSec: Int, running: Boolean, next: NextMilestone? (field added by F09, A-F09-112), unavailable: Boolean (field added by F09, A-F09-211: true only when `start` failed, false otherwise and after `stop`) | DirectorClock.state |
| NextMilestone (F09) | milestoneId: String, atSec: Int, content: String | ClockState, MilestoneSchedule.nextAfter |
| ClockNotice (SP-10, owner F09) | noticeId: String (the milestone id), atSec: Int, actionType: String, content: String, productId: String?, ting: Boolean (true when the Ting was requested: flag and setting both ON) | DirectorClock.notices |
| NoticeAction (F09) | enum DONE, SKIPPED (type named by SP-10, defined here, A-F09-109) | DirectorClock.acknowledge, ClockUiEvent |
| MilestonePlan (F09) | announcements: List<TimelineItem> (no repeat, sorted by atSeconds), repeats: List<TimelineItem> (repeatEverySec set), signalProducts: Map<String, String> (productId to category, only categories with a mandatory phrase), skipUpToSec: Int (milestones at or before it are passed without banner and signal; -1 for a new session) | MilestoneSchedule.build, due, nextAfter |
| DueMilestones (F09) | announce: TimelineItem? (the latest milestone with a banner in the range), passed: List<String> (ids of earlier milestones of the range, left unanswered), signals: List<GuardianMilestone> | MilestoneSchedule.due |
| FeedbackPlan (F09) | ting: Boolean, vibrate: HapticLevel? (null = no vibration) | FeedbackPolicy.decide |
| MilestoneResult (F09) | sessionId: String, milestoneId: String, outcome: NoticeAction (DONE or SKIPPED), elapsedSec: Int (elapsed seconds at the tap) | MilestoneResultRepository.record, resultsFor |
| MilestoneResultEntity (F09) | sessionId: String, milestoneId: String (the pair is unique), outcome: String, elapsedSec: Int. Local table `milestone_results` (columns `session_id`, `milestone_id`, `outcome`, `elapsed_sec`), not in SRS 7.1, local-only and never synchronised: table spec `sync = false`, no owner column, and no creation time because nobody reads it (the retention of A-SP-45 uses `endedAtMs` of the session); `UserTableDao` (F01) exports, backs up and deletes the rows through the sessions of the owner (A-SP-36, A-SP-40, A-SP-57, A-F09-109, A-F09-127, A-F09-205, A-F09-217) | MilestoneResultDao.insert, forSession |
| PanicTemplate (F09) | setCode: String (sales or share), buttonCode: String, label: String, text: String, ownerId: String? (null = system template), status: PrecheckStatus? (null for a system template) | PanicTemplateRepository.templatesFor, saveCustom |
| PrecheckStatus (F09) | enum PASSED, NOT_PASSED (last precheck scan found no severity 3 term / found one, A-F09-120) | PanicTemplate, PanicTemplateRepository.saveCustom |
| PanicTemplateEntity (F09) | id: String, ownerId: String? (null = system), setCode: String, buttonCode: String, text: String, precheckStatus: String?, updatedAt: Long, deletedAt: Long?, dirty: Boolean. Local table `panic_templates` of SRS 7.1 with the standard columns `owner_id`, `updated_at`, `deleted_at`, `dirty` (A-SP-20, A-SP-57) and `id`, `set_code`, `button_code`, `text`, `precheck_status`; table spec `sync = true`; columns beyond the SRS: A-F09-119, A-F09-217 | PanicTemplateDao.forSet, upsert |
| PanicButton / PanicPopupState (SP-10, owner F09) | PanicButton(code: String, label: String, text: String, isCustom: Boolean); PanicPopupState(open: Boolean, buttonCode: String?) | PanicController.buttons, PanicController.popup |
| PanicState (F09, internal) | buttons: List<PanicButton>, popup: PanicPopupState; the only state of PanicController, changed by atomic `update` only; `buttons()` and `popup()` are views of it (A-F09-204) | PanicController |
| PanicEditorData (F09) | locked: Boolean (true for Free), rows: List<PanicEditorRow(buttonCode: String, label: String, systemText: String, customText: String?, status: PrecheckStatus?)> | PanicTextComposer.editorData |
| PanicSaveOutcome (F09) | sealed: Saved(status: PrecheckStatus, marks: List<PanicMark(matchedText: String, replacement: String?)>), Locked, NotChecked (the scan failed, nothing stored, A-F09-206), Failed(cause: String) | PanicTextComposer.save |
| ClockUiState (pane state of LiveUiState, owner F09) | elapsedText: String, remainingText: String (mm:ss, minutes not capped at 59, remaining never below 00:00), next: NextMilestoneUi? (timeText: String, content: String; null shows the placeholder), banner: MilestoneBannerUi? (noticeId: String, content: String), unavailable: Boolean (true: draw `pane_unavailable` instead of the values) | ClockPresenter.state, ClockBar.render |
| ClockUiEvent | sealed: PaneAttached(sessionId: String), PaneDetached, Acknowledge(noticeId: String, action: NoticeAction) | ClockPresenter.onEvent |
| ClockEventHandler | function type (event: ClockUiEvent) -> Unit; LiveViewModel binds it to `ClockPresenter.onEvent` (A-F09-101) | ClockBar.render |
| PanicUiState (pane state of LiveUiState, owner F09) | buttons: List<PanicButtonUi(code: String, label: String)> (empty when the session is not live), popup: PanicPopupUi? (buttonCode: String, label: String, text: String) | PanicPresenter.state, PanicPanel.render |
| PanicUiEvent | sealed: PaneAttached(sessionId: String), PaneDetached, OpenButton(code: String), ClosePopup | PanicPresenter.onEvent |
| PanicEventHandler | function type (event: PanicUiEvent) -> Unit; LiveViewModel binds it to `PanicPresenter.onEvent` (A-F09-101) | PanicPanel.render |
| ScreenOrientation (F09) | enum LANDSCAPE, PORTRAIT; read by LiveScreen from the window configuration and passed to PanicPanel (A-F09-118) | PanicPanel.render |
| PanicEditorUiState (S07 section, owner F09) | locked: Boolean, rows: List<PanicEditorRowUi(buttonCode, label, systemText, customText, status, marks)>, busy: Boolean, notChecked: Boolean (the last save could not be checked) | PanicEditorViewModel.uiState |
| PanicEditorUiEvent | sealed: PaneAttached(sessionId: String), OpenEditor, Save(buttonCode: String, text: String), PaneDetached | PanicEditorViewModel.onEvent |
| Checkpoint (owner F10) | sessionId: String, phase: SessionPhase, sentenceIndex: Int, elapsedSec: Int, severity1: Int, severity2: Int, severity3: Int, writtenAtMs: Long; only `elapsedSec` and `writtenAtMs` are used here | CheckpointStore.latest |
| Shared types used | TimelineItem, GuardianMilestone, MilestoneKind, FeedbackSettings, HapticLevel, SessionConfig, SessionType, ProductRecord, DictionarySnapshot, RulesQuery, EffectiveRules, MandatoryRule, MatchHit, Entitlement, Plan, LiveSessionState, SessionPhase, SyncReason, LiveUiState, EndedHandover (read by F11, not by F09): defined in `shared_ports.md` section 2 (owners F06, F08, F14, F02, F12, F05, F04, F13, F10, F01) | The interfaces of the consumed ports |

UI texts and strings. Taken verbatim from the SRS: the milestone buttons "Xong" and "Bỏ qua"; the placeholder "Không có mốc kế tiếp"; the sales panic labels "Phòng vắng", "Khách chê đắt", "Giữ chân người mới"; the sharing panic labels "Phòng vắng", "Câu hỏi khó", "Chuyển chủ đề"; the editor label "Pro". The strings below that are not in the SRS were written by this design (A-F09-212, A-F09-215) and are short proposals for the UI design. The pane uses these resource keys (NFR-MAINT-001):

| Key | Text | Shown when |
| --- | --- | --- |
| clock_milestone_done | Xong | Button of the milestone banner, touch area at least 64 dp x 64 dp |
| clock_milestone_skip | Bỏ qua | Button of the milestone banner, touch area at least 64 dp x 64 dp |
| clock_no_next_milestone | Không có mốc kế tiếp | Instead of the next milestone when no milestone with a banner follows, and from the start when the timeline has none |
| panic_label_empty_room | Phòng vắng | First button of both sets |
| panic_label_price_objection | Khách chê đắt | Second button of the sales set |
| panic_label_retain_newcomer | Giữ chân người mới | Third button of the sales set |
| panic_label_hard_question | Câu hỏi khó | Second button of the sharing set |
| panic_label_change_topic | Chuyển chủ đề | Third button of the sharing set |
| panic_editor_pro_label | Pro | Label of the panic editor for the Free plan |
| pane_unavailable | không khả dụng | Key defined by F10 for the same case, used by ClockBar in place of the three values when ClockUiState.unavailable is true |
| panic_popup_close | Đóng | Close control of the popup (string not in the SRS, A-F09-212) |
| panic_editor_save | Lưu | Save control of the editor (string not in the SRS, A-F09-212) |
| panic_editor_status_passed | Đã qua tiền kiểm | Status of a saved text with no severity 3 term (string not in the SRS, A-F09-212) |
| panic_editor_status_not_passed | Chưa qua tiền kiểm | Status of a saved text with a severity 3 term (string not in the SRS, A-F09-212) |
| panic_editor_not_checked | Chưa kiểm tra được, hãy lưu lại sau | Message when the scan failed and nothing was stored (string not in the SRS, A-F09-206, A-F09-212) |

Colors (SRS 3.1, PROP-01/B0): banner text `#FFFFFF` on `#000000` (contrast 21,00:1), frame `#FBBF24`; the panic buttons sit on the `#000000` background; no text is placed on `#DC2626` in S10. Panic set codes and button codes (A-F09-114), owned by this function (A-F09-202): set `sales` with `empty_room`, `price_objection`, `retain_newcomer`; set `share` (knowledge and review) with `empty_room`, `hard_question`, `change_topic`; the set of a session type is `sales` for a sales session and `share` for the other types.

System panic texts (seed of `panic_templates`, owner empty, status empty; written by this design in neutral Vietnamese, each at most 80 characters, A-F09-215, answer of PROP-02 to Q-spec-F09-14). They contain no severity 3 example of the SRS (for example "trị dứt điểm"), no promise of a result, no cure or treatment claim, no payment or contact redirection and no superlative; the release test scans each of them with `PreCheckService.scanText` and expects no hit. The user can replace a text only with a custom text of the Pro plan; the application never calls a text compliant (BR-005).

| Key | Set | Button | Text | Length |
| --- | --- | --- | --- | --- |
| panic_text_sales_empty_room | sales | empty_room | Phòng đang vắng, mình chia sẻ thêm về sản phẩm cho bạn mới vào nhé. | 67 |
| panic_text_sales_price_objection | sales | price_objection | Mình hiểu bạn đang cân nhắc về giá, để mình nói rõ phần bạn nhận được nhé. | 74 |
| panic_text_sales_retain_newcomer | sales | retain_newcomer | Chào bạn mới vào, mình tóm tắt nhanh nội dung buổi live cho bạn nhé. | 68 |
| panic_text_share_empty_room | share | empty_room | Phòng chưa đông, mình nhắc lại ý chính cho các bạn mới vào nhé. | 63 |
| panic_text_share_hard_question | share | hard_question | Câu hỏi hay, mình ghi lại và trả lời kỹ cho bạn ở phần sau nhé. | 63 |
| panic_text_share_change_topic | share | change_topic | Mình xin chuyển sang phần tiếp theo để kịp nội dung buổi hôm nay nhé. | 69 |

### 2.4.2 SWE.1 Interface Traceability

| SWE.1 IF ID | SWE.2 interface (No. in 2.4) | Note |
| --- | --- | --- |
| IF-DIRECTOR-SESSION-STATE | 1, 2, 35, 40, 46, 50, 51, 55 | The clock starts when LiveEngine starts it, keeps running in LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK and stops at ENDED; the panic buttons load at LIVE and clear at ENDED; the planned duration comes from the session configuration; the elapsed time is restored from the checkpoint |
| IF-LOCALDB | 14, 15, 16, 17, 18, 19, 20, 21, 34, 48, 49, 54, 57 | The milestones and the panic texts are read when the session enters LIVE; each result and each custom text is written at the moment it is recorded, on the IO dispatcher |
| IF-UI-CLOCK | 3, 4, 5, 10, 11, 12, 27, 28, 31, 32 | Elapsed, remaining and next milestone, the banner and the answers Xong and Bỏ qua travel between the clock and screen S10 through the pane contract |
| IF-AUDIO-CUE | 13, 45 | The Ting is requested once only when the flag of the milestone and the setting "Âm Ting" are both ON; the clock never touches a stream volume |
| IF-HAPTIC | 13, 44 | One vibration pulse of the chosen level (MEDIUM = 200 ms by default) when the setting "Rung" is ON; none when it is OFF |
| IF-GUARDIAN-MILESTONE | 11, 41 | The repeat milestone and the product-change milestone of a category with a mandatory phrase are signaled to the Guardian; no banner for a repeat milestone |
| IF-DICT-RULES | 36, 37, 38, 39 | The effective rules of the session tell which product categories have a mandatory phrase, so that only those product milestones signal the Guardian |
| IF-UI-PANIC | 6, 7, 8, 9, 22, 23, 24, 25, 26, 29, 30, 33 | Three panic buttons and the popup on S10, and the panic text editor on S07 |
| IF-OS-ORIENTATION | 33 | LiveScreen reads the window orientation and passes it to PanicPanel, which docks the buttons at the right edge (landscape) or the bottom edge (portrait) |
| IF-PANIC-POPUP | 42 | PanicController tells the teleprompter once when the popup opens and once when it closes; the return to the sentence belongs to F07 |
| IF-PRECHECK-SCAN | 47 | The typed panic text is scanned with the same engine as the script; severity 3 gives the status not passed; a failed scan means not checked and stores nothing |
| IF-ENTITLEMENT-STATE | 39, 56 | Only the Pro plan may save and use a custom panic text; the Free plan sees a locked editor |
| IF-APP-SETTINGS | 13, 43 | The settings "Rung" and "Âm Ting" decide the vibration and the Ting; the banner and the buttons do not depend on them |

# 3 Dynamic Architecture
## 3.1 Scenario Realization

Each scenario of the 6 usecases, and the initialization, is realized by a Scenario-Components matrix followed by the T-SEQ sequence table of the same flow.

### 3.1.1 Initialization

*[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, listeners, receivers) required for operation.]*

#### 3.1.1.1 Scenario-Components mapping

**Scenario ID:** INIT<br>
**Sequence ID:** LD_LiveDirectorClock_INIT_SQ_001<br>
**Description:** S10 opens as the last step of the start of a session: LiveEngine has already armed the Guardian, started the teleprompter and the clock and published the phase LIVE (A-SP-54), so the collectors receive the current values at once. LiveViewModel creates the two pane presenters, which register their collectors on DirectorClock and PanicController; PanicController registers its phase collector on LiveStateReader once. S07 hosts the panic editor section and needs no running session. At the end LiveEngine publishes ENDED, the clock stops, the panic buttons clear and the panes detach. Trigger: System

| Step | LiveScreen | ScriptEditorScreen | PanicEditorPane | LiveViewModel | ClockPresenter | PanicPresenter | PanicEditorViewModel | LiveEngine | LiveStateHolder | DirectorClock | PanicController | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S10 not displayed | S07 not displayed | Not displayed | Not created | Not created | Not created | — | Session LIVE, clock already started (step 1 only) | Phase LIVE (step 1 only) | Running, started by LiveEngine (steps 1 and 3), not used in step 2 | No buttons loaded, popup closed, no phase collector | — |
| 1. Open S10 and attach the clock and panic panes | 1. Show S10 and collect the LiveUiState<br>2. Collect the composed S10 state<br>*Interface: LiveViewModel.uiState* | — | — | 1. Provide the S10 state with the pane states<br>2. Create the presenters and bind the handlers<br>3. Collect the clock pane state<br>4. Forward the attach event<br>5. Collect the panic pane state<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockPresenter.state*<br>*Outgoing Interface: ClockPresenter.onEvent*<br>*Outgoing Interface: PanicPresenter.state*<br>*Outgoing Interface: PanicPresenter.onEvent* | 1. Provide the pane state flow<br>2. Receive PaneAttached<br>3. Request the Main dispatcher<br>4. Collect the clock state<br>5. Collect the milestone notices<br>*Incoming Interface: ClockPresenter.state*<br>*Incoming Interface: ClockPresenter.onEvent*<br>*Outgoing Interface: AppDispatchers.main*<br>*Outgoing Interface: DirectorClock.state*<br>*Outgoing Interface: DirectorClock.notices* | 1. Provide the pane state flow<br>2. Receive PaneAttached<br>3. Request the Main dispatcher<br>4. Collect the panic buttons<br>5. Collect the popup state<br>*Incoming Interface: PanicPresenter.state*<br>*Incoming Interface: PanicPresenter.onEvent*<br>*Outgoing Interface: AppDispatchers.main*<br>*Outgoing Interface: PanicController.buttons*<br>*Outgoing Interface: PanicController.popup* | — | — | Provide the current phase<br>*Interface: LiveStateReader.state* | 1. Provide the state flow<br>2. Provide the notice flow<br>*Interface: DirectorClock.state*<br>*Interface: DirectorClock.notices* | 1. Provide the button flow<br>2. Create the scope of the singleton on the Default dispatcher<br>3. Collect the session phase once<br>4. Provide the popup flow<br>*Incoming Interface: PanicController.buttons*<br>*Incoming Interface: PanicController.popup*<br>*Outgoing Interface: AppDispatchers.default*<br>*Outgoing Interface: LiveStateReader.state* | Provide the Main and the Default dispatchers<br>*Interface: AppDispatchers.main*<br>*Interface: AppDispatchers.default* |
| 2. Open S07 and attach the editor section | — | 1. Show S07 and host its sections<br>2. Host the panic editor section<br>*Interface: PanicEditorPane.render* | 1. Draw the section<br>2. Collect the editor state<br>3. Send the attach event<br>*Incoming Interface: PanicEditorPane.render*<br>*Outgoing Interface: PanicEditorViewModel.uiState*<br>*Outgoing Interface: PanicEditorViewModel.onEvent* | — | — | — | 1. Provide the editor state flow<br>2. Receive PaneAttached<br>3. Request the Main dispatcher<br>*Incoming Interface: PanicEditorViewModel.uiState*<br>*Incoming Interface: PanicEditorViewModel.onEvent*<br>*Outgoing Interface: AppDispatchers.main* | — | — | — | — | Provide the Main dispatcher<br>*Interface: AppDispatchers.main* |
| 3. The session ends and the clock and the buttons stop | — | — | — | — | — | Receive the buttons<br>*Interface: PanicController.buttons* | — | 1. Move the session to ENDED<br>2. Publish the phase ENDED<br>3. Stop the engines and request the stop of the clock<br>*Outgoing Interface: LiveStateWriter.publish*<br>*Outgoing Interface: DirectorClock.stop* | 1. Receive the phase ENDED<br>2. Pass it to the readers<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | 1. Receive the phase ENDED<br>2. Stop counting<br>3. Receive the stop<br>4. Cancel the phase collector<br>5. Stop the loop<br>*Incoming Interface: LiveStateReader.state*<br>*Incoming Interface: DirectorClock.stop* | 1. Receive the phase<br>2. Clear the buttons and close the popup in one update<br>3. Emit the empty button list<br>*Incoming Interface: LiveStateReader.state*<br>*Outgoing Interface: PanicController.buttons* | — |
| 4. Leave S10 and S07 | 1. Leave S10 and cancel the LiveUiState collector<br>2. Cancel the collector<br>*Interface: Not needed* | 1. Leave S07 and drop its sections<br>2. Drop the section<br>*Interface: Not needed* | 1. Leave the composition<br>2. Send the detach event<br>*Interface: PanicEditorViewModel.onEvent* | 1. Cancel the pane collectors<br>2. Forward the detach event<br>*Interface: ClockPresenter.onEvent*<br>*Interface: PanicPresenter.onEvent* | 1. Receive PaneDetached<br>2. Cancel the clock collectors<br>*Interface: ClockPresenter.onEvent* | 1. Receive PaneDetached<br>2. Cancel the panic collectors<br>*Interface: PanicPresenter.onEvent* | 1. Receive PaneDetached<br>2. Cancel the jobs<br>*Interface: PanicEditorViewModel.onEvent* | — | — | Stop publishing to the pane<br>*Interface: Not needed* | Stop publishing to the pane<br>*Interface: Not needed* | — |
| → Output State | S10 shown, left at the end | — | — | — | Attached, after exit detached | Attached, after exit detached | Attached on S07, after exit detached | — | Phase ENDED after the end | Running from the start, stopped at the end of the session | Phase collector registered once; buttons cleared and popup closed at ENDED | — |

#### 3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LiveDirectorClock_INIT_SQ_001

#### Sequence: LD_LiveDirectorClock_INIT_SQ_001 — Attach the clock pane, the panic pane and the editor section, and release them at the end   (Scenario: INIT)
Participants: P1=User · P2=System · P3=LiveScreen · P4=ScriptEditorScreen · P5=PanicEditorPane · P6=LiveViewModel · P7=ClockPresenter · P8=PanicPresenter · P9=PanicEditorViewModel · P10=LiveEngine · P11=LiveStateHolder · P12=DirectorClock · P13=PanicController · P14=AppDispatchers
Input States: LiveScreen = S10 not displayed; ScriptEditorScreen = S07 not displayed; PanicEditorPane = Not displayed; LiveViewModel = Not created; ClockPresenter = Not created; PanicPresenter = Not created; LiveStateHolder = Phase LIVE (step 1); DirectorClock = Running, started by LiveEngine (steps 1 and 3); PanicController = No buttons loaded, popup closed, no phase collector
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveScreen | open screen S10 for the session, as the last step of the start (the clock was started and the phase LIVE published before) | — | async |  | Trigger: System, thread=Main, A-SP-54: S10 opens with the clock already started |
| 1.1 | LiveScreen | LiveViewModel | LiveViewModel.uiState() | — → StateFlow<LiveUiState> | sync |  | collector registered (architectural subscription), thread=Main |
| 1.1.1 | LiveViewModel | LiveViewModel | create the clock presenter and the panic presenter for the session and bind the pane event handlers to them (internal) | — | self |  | the presenters live as long as the ViewModel, the handlers call ClockPresenter.onEvent and PanicPresenter.onEvent (A-F09-101) |
| 1.1.2 | LiveViewModel | ClockPresenter | ClockPresenter.state() | — → StateFlow<ClockUiState> | sync |  | collector registered (architectural subscription) |
| 1.1.3 | LiveViewModel | ClockPresenter | ClockPresenter.onEvent(event) | ClockUiEvent → Unit | sync |  | ClockUiEvent PaneAttached(sessionId) |
| 1.1.3.1 | ClockPresenter | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | Main dispatcher for the pane work |
| 1.1.3.2 | ClockPresenter | DirectorClock | DirectorClock.state() | — → StateFlow<ClockState> | sync |  | collector registered (architectural subscription), the current ClockState arrives at once (StateFlow), the clock was started before S10 opened (A-SP-54) |
| 1.1.3.3 | ClockPresenter | DirectorClock | DirectorClock.notices() | — → SharedFlow<ClockNotice> | sync |  | collector registered (architectural subscription), replay of the last notice so that a late collector sees the banner (A-F09-107, A-F09-218), Output: ClockPresenter = Attached |
| 1.1.4 | LiveViewModel | PanicPresenter | PanicPresenter.state() | — → StateFlow<PanicUiState> | sync |  | collector registered (architectural subscription) |
| 1.1.5 | LiveViewModel | PanicPresenter | PanicPresenter.onEvent(event) | PanicUiEvent → Unit | sync |  | PanicUiEvent PaneAttached(sessionId) |
| 1.1.5.1 | PanicPresenter | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | Main dispatcher for the pane work |
| 1.1.5.2 | PanicPresenter | PanicController | PanicController.buttons() | — → StateFlow<List<PanicButton>> | sync |  | collector registered (architectural subscription) |
| 1.1.5.2.1 | PanicController | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the singleton creates its own scope (SupervisorJob and Default) at the first call of buttons(), alive as long as the process (A-F09-204) |
| 1.1.5.2.2 | PanicController | LiveStateHolder | LiveStateReader.state() | — → StateFlow<LiveSessionState> | sync |  | collector registered once, never cancelled (architectural subscription), thread=Dispatchers.Default; the current phase LIVE arrives at once (A-F09-113, A-SP-48), Output: PanicController = phase collector registered |
| 1.1.5.3 | PanicPresenter | PanicController | PanicController.popup() | — → StateFlow<PanicPopupState> | sync |  | collector registered (architectural subscription), Output: PanicPresenter = Attached |
| 2 | User | ScriptEditorScreen | open the script editing screen S07 of the session | — | async |  | Trigger: Touch, thread=Main |
| 2.1 | ScriptEditorScreen | PanicEditorPane | PanicEditorPane.render(sessionId) | String → Unit | sync |  | thread=Main, one call with the session id (A-F09-121) |
| 2.1.1 | PanicEditorPane | PanicEditorViewModel | PanicEditorViewModel.uiState() | — → StateFlow<PanicEditorUiState> | sync |  | collector registered (architectural subscription) |
| 2.1.2 | PanicEditorPane | PanicEditorViewModel | PanicEditorViewModel.onEvent(event) | PanicEditorUiEvent → Unit | sync |  | PanicEditorUiEvent PaneAttached(sessionId) |
| 2.1.2.1 | PanicEditorViewModel | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | Main dispatcher, the composer calls are main-safe, Output: PanicEditorViewModel = Attached |
| 3 | System | LiveEngine | the session ends | — | async |  | Trigger: System, exit sequence: LiveEngine publishes ENDED first, then stops the engines (A-SP-54) |
| 3.1 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | phase ENDED, LiveEngine is the only writer (A-SP-48) |
| 3.1.1 | LiveStateHolder | DirectorClock | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default (collector registered in start), phase ENDED |
| 3.1.1.1 | DirectorClock | DirectorClock | take the phase ENDED from the loop queue: stop counting and publish the last ClockState (internal) | — | self |  | A-F09-105, Output: DirectorClock = Stopped |
| 3.1.2 | LiveStateHolder | PanicController | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default, phase ENDED |
| 3.1.2.1 | PanicController | PanicController | clear the buttons and close the popup in one atomic update of PanicState, no holdForPopup call because the teleprompter stops with the session (internal) | — | self |  | A-F09-113, A-F09-204, Output: PanicController = no buttons, popup closed; a tap that arrives later finds no button and does nothing |
| 3.1.2.2 | PanicController | PanicPresenter | PanicController.buttons() | — → List<PanicButton> | async |  | thread=Main, empty list |
| 3.2 | LiveEngine | DirectorClock | DirectorClock.stop() | — → Unit | sync |  | called after the engines stopped, idempotent: the clock may already have stopped at ENDED; suspend: it returns after the pending result writes, at most 500 ms (A-F09-221), and never throws; Output: DirectorClock = Stopped |
| 3.2.1 | DirectorClock | LiveStateHolder | cancel the phase collector | — | destroy |  | collector cancelled |
| 3.2.2 | DirectorClock | DirectorClock | cancel the tick loop and drop the plan and the announced notice (internal) | — | self |  | the loop queue is closed, a later tick or answer is ignored |
| 4 | User | LiveScreen | leave S10 | — | async |  | Trigger: Touch, exit sequence, thread=Main |
| 4.1 | LiveScreen | LiveViewModel | cancel the LiveUiState collector (lifecycle) | — | destroy |  | viewModelScope is cleared |
| 4.1.1 | LiveViewModel | ClockPresenter | ClockPresenter.onEvent(event) | ClockUiEvent → Unit | sync |  | ClockUiEvent PaneDetached |
| 4.1.1.1 | ClockPresenter | DirectorClock | cancel the state and notices collectors | — | destroy |  | collectors cancelled, Output: ClockPresenter = Detached |
| 4.1.2 | LiveViewModel | PanicPresenter | PanicPresenter.onEvent(event) | PanicUiEvent → Unit | sync |  | PanicUiEvent PaneDetached |
| 4.1.2.1 | PanicPresenter | PanicController | cancel the buttons and popup collectors | — | destroy |  | collectors cancelled, Output: PanicPresenter = Detached |
| 5 | User | ScriptEditorScreen | leave S07 | — | async |  | Trigger: Touch, thread=Main |
| 5.1 | ScriptEditorScreen | PanicEditorPane | cancel the editor section (the composition leaves) | — | destroy |  | the section is no longer displayed |
| 5.1.1 | PanicEditorPane | PanicEditorViewModel | PanicEditorViewModel.onEvent(event) | PanicEditorUiEvent → Unit | sync |  | PanicEditorUiEvent PaneDetached |
| 5.1.1.1 | PanicEditorViewModel | PanicEditorViewModel | cancel the open and save jobs of the section (internal) | — | self |  | Output: PanicEditorViewModel = Detached |

---

### 3.1.2 DirectorClock – Display Director Clock

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_DirectorClock_UC_001<br>
**Description:** The SW shall display the elapsed time, the remaining time and the next milestone of the session on the Live Mode screen, and shall keep the clock running while the session is in LIVE state or paused by an interruption.

#### 3.1.2.1 Main Scenario

##### 3.1.2.1.1 Start the Clock When the Session Enters LIVE

###### 3.1.2.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_DirectorClock_UC_001_SQ_001<br>
**Description:** The session is in PRECHECK with a planned duration of 60 minutes and a milestone at 10:00 with the sound enabled. LiveEngine arms the Guardian, starts the teleprompter, starts the clock once and then publishes LIVE (A-SP-54); S10 opens last. If a read of the start fails, the clock publishes the unavailable state and the session stays LIVE (A-F09-211). The pane shows elapsed 00:00 as the large number, remaining 60:00 smaller and the next milestone 10:00 with its content within 1 second (in the left column in landscape), and then counts every second. Trigger: System

| Step | LiveScreen | ClockBar | LiveViewModel | ClockPresenter | LiveEngine | LiveStateHolder | DirectorClock | AppStartGate | MilestoneSchedule | EffectiveRulesResolver | TimelineRepository | SessionRepository | ProductRepository | DictionaryStore | EntitlementRepository | CheckpointStore | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | — | Session in PRECHECK, Guardian armed and teleprompter started, clock not started | Phase PRECHECK | Stopped, no plan | Plan and settings loaded | — | — | One milestone at 600 s with the sound on | Planned duration 3,600 s | — | — | — | No checkpoint for the session | — | — |
| 1. Start the clock | — | — | — | — | 1. Move the session to LIVE, arm the Guardian and start the teleprompter<br>2. Start the clock for the session<br>3. Publish the phase LIVE after the start returned<br>*Outgoing Interface: DirectorClock.start*<br>*Outgoing Interface: LiveStateWriter.publish* | 1. Receive the phase LIVE<br>2. Pass it to the readers<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | 1. Start the clock<br>2. Wait for the start gate<br>3. Request the Default dispatcher<br>4. Read the monotonic base time<br>5. Read the milestones of the session<br>6. Read the session configuration<br>7. Read the products of the session<br>8. Read the dictionary snapshot<br>9. Read the plan<br>10. Build the effective rules<br>11. Read the latest checkpoint<br>12. Publish the unavailable state and return the failure when a read fails<br>13. Restore the elapsed time<br>14. Read the wall time<br>15. Set the restored elapsed time<br>16. Build the milestone plan<br>17. Collect the session phase<br>18. Find the next milestone to show<br>19. Start counting from the base time<br>20. Emit the ClockState with elapsed 0, planned 3600 s and the next milestone<br>21. Receive the phase LIVE and keep counting<br>*Incoming Interface: DirectorClock.start*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AppDispatchers.default*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: TimelineRepository.items*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: ProductRepository.products*<br>*Outgoing Interface: DictionaryStore.snapshot*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: EffectiveRulesResolver.resolve*<br>*Outgoing Interface: CheckpointStore.latest*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: MilestoneSchedule.build*<br>*Outgoing Interface: LiveStateReader.state*<br>*Outgoing Interface: MilestoneSchedule.nextAfter*<br>*Outgoing Interface: DirectorClock.state* | Return when the owner id, the plan and the settings are loaded<br>*Interface: AppStartGate.await* | 1. Return the MilestonePlan<br>2. Return NextMilestone at 600 s with its content<br>*Interface: MilestoneSchedule.build*<br>*Interface: MilestoneSchedule.nextAfter* | Return the EffectiveRules<br>*Interface: EffectiveRulesResolver.resolve* | Return the TimelineItems<br>*Interface: TimelineRepository.items* | Return the SessionConfig<br>*Interface: SessionRepository.config* | Return the ProductRecords<br>*Interface: ProductRepository.products* | Return the DictionarySnapshot<br>*Interface: DictionaryStore.snapshot* | Return the Entitlement<br>*Interface: EntitlementRepository.current* | Return the checkpoint or null<br>*Interface: CheckpointStore.latest* | Return the time<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: TimeSource.nowMs* | Provide the Default dispatcher<br>*Interface: AppDispatchers.default* |
| 2. S10 opens and shows the first frame | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw the clock row: elapsed 00:00 as the large number, remaining 60:00 smaller, next milestone 10:00; left column in landscape<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the clock state<br>2. Format the first clock texts<br>3. Publish the new ClockUiState with 00:00 and 60:00<br>*Incoming Interface: DirectorClock.state*<br>*Outgoing Interface: ClockPresenter.state* | — | — | Provide the current ClockState at once<br>*Interface: DirectorClock.state* | — | — | — | — | — | — | — | — | — | — | — |
| 3. Count the first second | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw elapsed 00:01, remaining 59:59 and the next milestone 10:00<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the clock state<br>2. Format elapsed 00:01 and remaining 59:59<br>3. Publish the new ClockUiState with 00:01 and 59:59<br>*Incoming Interface: DirectorClock.state*<br>*Outgoing Interface: ClockPresenter.state* | — | — | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 1 s<br>4. Find the next milestone to show<br>5. Emit the ClockState with elapsed 1 s and the next milestone<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter*<br>*Interface: DirectorClock.state* | — | 1. Return no milestone and no signal<br>2. Return NextMilestone at 600 s<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter* | — | — | — | — | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* | — |
| → Output State | — | Elapsed 00:01, remaining 59:59, next milestone 10:00 with its content | — | — | Session LIVE, clock started once, Guardian armed first | Phase LIVE | Running, elapsed 1 s after the first tick, no sound played | — | — | — | — | — | — | — | — | — | — | — |

###### 3.1.2.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_001_SQ_001

#### Sequence: LD_DirectorClock_UC_001_SQ_001 — Start the clock when the session enters LIVE   (Scenario: LD_DirectorClock_UC_001_SC_MAIN_001)
Participants: P1=System · P2=LiveScreen · P3=ClockBar · P4=LiveViewModel · P5=ClockPresenter · P6=LiveEngine · P7=LiveStateHolder · P8=DirectorClock · P9=AppStartGate · P10=MilestoneSchedule · P11=EffectiveRulesResolver · P12=TimelineRepository · P13=SessionRepository · P14=ProductRepository · P15=DictionaryStore · P16=EntitlementRepository · P17=CheckpointStore · P18=TimeSource · P19=AppDispatchers
Input States: LiveEngine = Session in PRECHECK, clock not started; LiveStateHolder = Phase PRECHECK; DirectorClock = Stopped, no plan; AppStartGate = Plan and settings loaded; TimelineRepository = One milestone at 600 s with the sound on; SessionRepository = Planned duration 3,600 s; CheckpointStore = No checkpoint for the session
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | the session goes from PRECHECK to LIVE: the Guardian is armed and the teleprompter started, then the clock is started before the phase LIVE is published | — | async |  | Trigger: System, transition owned by F10 (A-SP-54) |
| 1.1 | LiveEngine | DirectorClock | DirectorClock.start(sessionId) | String → Result<Unit> | sync |  | suspend call, called once by LiveEngine and never again when S10 opens; the first state is published within 1 second after LIVE (A-F09-104, A-SP-54) |
| 1.1.1 | DirectorClock | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend call: returns at once when the owner id, the plan and the settings are loaded, otherwise after at most 2 s (A-SP-51, A-F09-207) |
| 1.1.2 | DirectorClock | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the single loop coroutine of the clock runs on this dispatcher (A-F09-102) |
| 1.1.3 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic base time of the count, never the ASR or the microphone (A-F09-104) |
| 1.1.4 | DirectorClock | TimelineRepository | TimelineRepository.items(sessionId) | String → List<TimelineItem> | sync |  | main-safe suspend call, read once and never again in this session (SP-11): one milestone at 600 s with the sound on |
| 1.1.5 | DirectorClock | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | main-safe suspend call: planned duration 3,600 s, platform and categories |
| 1.1.6 | DirectorClock | ProductRepository | ProductRepository.products(sessionId) | String → List<ProductRecord> | sync |  | main-safe suspend call, read once to map a product to its category (A-F09-111) |
| 1.1.7 | DirectorClock | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | immutable snapshot, read once (A-F09-111) |
| 1.1.8 | DirectorClock | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | current value of the StateFlow, the plan for the rules query (A-SP-23) |
| 1.1.9 | DirectorClock | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure merge with an empty personal list, only the mandatory phrases are used (A-F09-111) |
| 1.1.10 | DirectorClock | CheckpointStore | CheckpointStore.latest(sessionId) | String → Checkpoint? | sync |  | main-safe suspend call, null for a new session (A-F09-106) |
| 1.1.11 | DirectorClock | DirectorClock | one of the reads failed: publish a ClockState with unavailable = true, stay stopped and return the failure (internal) | — | self | break [a read failed] | A-F09-211, A-SP-54, Output: DirectorClock = Stopped, unavailable; LiveEngine goes on, the session stays LIVE and the pane shows the key pane_unavailable |
| 1.1.11.1 | DirectorClock | ClockPresenter | DirectorClock.state() | — → ClockState | async |  | thread=Main, unavailable = true; StateFlow keeps the value, so the collector that attaches when S10 opens receives it at once |
| 1.1.11.1.1 | ClockPresenter | ClockPresenter | reduce ClockState into ClockUiState: unavailable = true, no values, no milestone (internal) | — | self |  | thread=Main |
| 1.1.11.1.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 1.1.11.1.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 1.1.11.1.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 1.1.11.1.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, ClockBar draws the text of the key pane_unavailable in place of the three values |
| 1.1.11.2 | DirectorClock | LiveEngine | return the failure of start to LiveEngine, which logs it with TechLogStore and keeps the session LIVE (F10) | — → Result<Unit> | return |  | A-F09-211, A-SP-54: the failure is not repeated by F09 |
| 1.1.11.3 | — | — | — | — | — | end |  |
| 1.1.12 | DirectorClock | DirectorClock | the checkpoint of the session exists, so continue the count from it (internal) | — | self | alt [the checkpoint of the session exists] | A-F09-106, restore after a crash, not taken in a new session |
| 1.1.12.1 | DirectorClock | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall time to add the seconds since the checkpoint was written |
| 1.1.12.2 | DirectorClock | DirectorClock | elapsed = checkpoint elapsedSec + (now minus writtenAtMs) / 1000, the milestones up to it are passed without banner and signal (internal) | — | self |  | Output: DirectorClock = elapsed restored, no milestone announced twice |
| 1.1.12.3 | — | — | — | — | — | end |  |
| 1.1.13 | DirectorClock | MilestoneSchedule | MilestoneSchedule.build(items, signalProducts, skipUpToSec) | List<TimelineItem>, Map<String, String>, Int → MilestonePlan | sync |  | pure, thread=Dispatchers.Default: one milestone with a banner at 600 s, no repeat milestone, no product that needs a signal |
| 1.1.14 | DirectorClock | LiveStateHolder | LiveStateReader.state() | — → StateFlow<LiveSessionState> | sync |  | collector registered (architectural subscription), current phase PRECHECK: it changes nothing; the clock keeps running in LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK and stops at ENDED (A-F09-105, A-SP-48) |
| 1.1.15 | DirectorClock | MilestoneSchedule | MilestoneSchedule.nextAfter(plan, elapsedSec) | MilestonePlan, Int → NextMilestone? | sync |  | pure: the first milestone with a banner after 0 s: the milestone at 600 s |
| 1.1.16 | DirectorClock | DirectorClock | set the base time, the elapsed time 0 s and the running flag, and publish the first ClockState (internal) | — | self |  | Output: DirectorClock = Running, elapsed 0 s of 3,600 s |
| 1.2 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | phase LIVE, published after start returned: the order of F10 (A-SP-54), LiveEngine is the only writer (A-SP-48) |
| 1.2.1 | LiveStateHolder | DirectorClock | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default (collector registered in start), phase LIVE |
| 1.2.1.1 | DirectorClock | DirectorClock | take the phase LIVE from the loop queue: a running phase, the count goes on (internal) | — | self |  | A-F09-105, Output: DirectorClock = Running |
| 2 | — | — | — | — | — | ref [LD_LiveDirectorClock_INIT_SQ_001] | Step 1 only: S10 opens as the last step of the start (A-SP-54) and the presenters collect the current values |
| 3 | System | DirectorClock | S10 is open: the collector of the clock pane receives the current ClockState | — | async |  | Trigger: System, thread=Main, within 1 s after LIVE (A-F09-104) |
| 3.1 | DirectorClock | ClockPresenter | DirectorClock.state() | — → ClockState | async |  | thread=Main (collector registered in INIT), elapsed 0 s of 3600 s, running, next 10:00 |
| 3.1.1 | ClockPresenter | ClockPresenter | reduce ClockState into ClockUiState: elapsed 00:00, remaining 60:00, next milestone 10:00 with its content (internal) | — | self |  | thread=Main |
| 3.1.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 3.1.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, first frame within 1 s after LIVE; elapsed large, remaining smaller, left column in landscape (PROP-03/U5 and U7) |
| 4 | System | DirectorClock | one second after the start | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104), the first tick of the loop |
| 4.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 1 s, no drift (A-F09-104) |
| 4.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (0, 1] s, no milestone is due |
| 4.3 | DirectorClock | MilestoneSchedule | MilestoneSchedule.nextAfter(plan, elapsedSec) | MilestonePlan, Int → NextMilestone? | sync |  | pure: the next milestone with a banner after 1 s |
| 4.4 | DirectorClock | ClockPresenter | DirectorClock.state() | — → ClockState | async |  | thread=Main (collector registered in INIT), elapsed 1 s of 3600 s, next 10:00 |
| 4.4.1 | ClockPresenter | ClockPresenter | reduce ClockState into ClockUiState: elapsed 00:01, remaining 59:59, next milestone 10:00 (internal) | — | self |  | thread=Main |
| 4.4.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 4.4.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 4.4.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.4.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, one update per second, no sound played |

#### 3.1.2.2 Alternate Scenario

##### 3.1.2.2.1 Advance the Next Milestone When a Milestone Is Reached

###### 3.1.2.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_DirectorClock_UC_001_SQ_002<br>
**Description:** The session is LIVE with milestones at 10:00 and 20:00 with the sound enabled. When the elapsed time reaches 10:00 the clock shows the milestone at 20:00 as the next one within 1 second; the announcement of the milestone at 10:00 is realized in LD_DirectorClock_UC_002_SQ_001. Trigger: System

| Step | LiveScreen | ClockBar | LiveViewModel | ClockPresenter | DirectorClock | MilestoneSchedule | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Next milestone 10:00 shown | — | — | Running, elapsed 599 s, milestones at 600 s and 1,200 s, both with the sound on | — | — |
| 1. The elapsed time reaches 10:00 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw the next milestone 20:00 with its content in place of 10:00<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the clock state<br>2. Format elapsed 10:00, remaining 50:00 and the next milestone 20:00<br>3. Publish the new ClockUiState with the next milestone 20:00<br>*Incoming Interface: DirectorClock.state*<br>*Outgoing Interface: ClockPresenter.state* | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 600 s<br>4. Find the next milestone to show<br>5. Emit the ClockState with elapsed 600 s and the next milestone<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter*<br>*Interface: DirectorClock.state* | 1. Return the milestone at 600 s and no signal<br>2. Return NextMilestone at 1,200 s<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | — | Elapsed 10:00, remaining 50:00, next milestone 20:00 with its content | — | — | Running, elapsed 600 s | — | — |

###### 3.1.2.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_001_SQ_002

#### Sequence: LD_DirectorClock_UC_001_SQ_002 — Advance the next milestone from 10:00 to 20:00 when 10:00 is reached   (Scenario: LD_DirectorClock_UC_001_SC_ALTERNATE_001)
Participants: P1=System · P2=LiveScreen · P3=ClockBar · P4=LiveViewModel · P5=ClockPresenter · P6=DirectorClock · P7=MilestoneSchedule · P8=TimeSource
Input States: ClockBar = Next milestone 10:00 shown; DirectorClock = Running, elapsed 599 s, milestones at 600 s and 1,200 s, both with the sound on
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_001_SQ_001] | Steps 1 to 3 only: start, LIVE, S10 opens, first frame; parameters: plan with the milestones at 600 s and 1,200 s, both with the sound on, no checkpoint (A-F09-214) |
| 2 | System | DirectorClock | 599 one-second ticks pass, no milestone is due (elapsed 599 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104), ticks 1 to 599 (A-F09-214) |
| 3 | System | DirectorClock | the tick of second 600 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 3.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 600 s, no drift (A-F09-104) |
| 3.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (599, 600] s, the milestone at 600 s is due and the milestone at 1,200 s is not, the announcement is realized in LD_DirectorClock_UC_002_SQ_001 |
| 3.3 | DirectorClock | MilestoneSchedule | MilestoneSchedule.nextAfter(plan, elapsedSec) | MilestonePlan, Int → NextMilestone? | sync |  | pure: the next milestone with a banner after 600 s |
| 3.4 | DirectorClock | ClockPresenter | DirectorClock.state() | — → ClockState | async |  | thread=Main (collector registered in INIT), elapsed 600 s of 3600 s, next 20:00 |
| 3.4.1 | ClockPresenter | ClockPresenter | reduce ClockState into ClockUiState: elapsed 10:00, remaining 50:00, next milestone 20:00 (internal) | — | self |  | thread=Main |
| 3.4.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 3.4.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 3.4.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.4.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, next milestone changed within 1 s after 10:00 |

##### 3.1.2.2.2 Keep the Clock Running While the Microphone Is Interrupted

###### 3.1.2.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_DirectorClock_UC_001_SQ_003<br>
**Description:** The session is LIVE at elapsed 12:00 and the microphone is lost to a call. The session moves to PAUSED_INTERRUPTED, the clock keeps counting from the monotonic base, and after the microphone returns the elapsed time equals the time since the start. Trigger: System The steps after the Output State of the SRS scenario are illustrative and only show that the behavior stays correct afterwards (A-F09-210).

| Step | LiveScreen | ClockBar | LiveViewModel | ClockPresenter | LiveEngine | LiveStateHolder | DirectorClock | MilestoneSchedule | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Elapsed 12:00, remaining 48:00 shown | — | — | Session LIVE | Phase LIVE | Running, elapsed 720 s of 3,600 s | — | — |
| 1. The microphone is lost | — | — | — | — | 1. Move the session to PAUSED_INTERRUPTED and publish the phase<br>2. Publish the phase PAUSED_INTERRUPTED<br>*Outgoing Interface: LiveStateWriter.publish* | 1. Receive the phase PAUSED_INTERRUPTED<br>2. Pass it to the readers<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | 1. Receive the phase<br>2. Keep counting during the interruption<br>*Incoming Interface: LiveStateReader.state* | — | — |
| 2. One second passes in the pause | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw elapsed 12:01 and remaining 47:59<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the clock state<br>2. Format elapsed 12:01 and remaining 47:59<br>3. Publish the new ClockUiState with 12:01 and 47:59<br>*Incoming Interface: DirectorClock.state*<br>*Outgoing Interface: ClockPresenter.state* | — | — | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 721 s<br>4. Find the next milestone to show<br>5. Emit the ClockState with elapsed 721 s and the next milestone<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter*<br>*Interface: DirectorClock.state* | 1. Return no milestone and no signal<br>2. Return NextMilestone at 1,200 s<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 3. The microphone returns | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw elapsed 12:02 and remaining 47:58<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the clock state<br>2. Format elapsed 12:02 and remaining 47:58<br>3. Publish the new ClockUiState with 12:02 and 47:58<br>*Incoming Interface: DirectorClock.state*<br>*Outgoing Interface: ClockPresenter.state* | 1. Move the session back to LIVE and publish the phase<br>2. Publish the phase LIVE<br>*Outgoing Interface: LiveStateWriter.publish* | 1. Receive the phase LIVE<br>2. Pass it to the readers<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | 1. Receive the phase<br>2. Keep counting in LIVE<br>3. Take the tick from the loop queue<br>4. Read the monotonic time<br>5. Ask which milestones are due up to 722 s<br>6. Find the next milestone to show<br>7. Emit the ClockState with elapsed 722 s and the next milestone<br>*Incoming Interface: LiveStateReader.state*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: MilestoneSchedule.due*<br>*Outgoing Interface: MilestoneSchedule.nextAfter*<br>*Outgoing Interface: DirectorClock.state* | 1. Return no milestone and no signal<br>2. Return NextMilestone at 1,200 s<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | — | Elapsed 12:02, remaining 47:58 | — | — | Session back in LIVE | Phase LIVE | Running, elapsed 722 s, base time unchanged by the pause | — | — |

###### 3.1.2.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_001_SQ_003

#### Sequence: LD_DirectorClock_UC_001_SQ_003 — Keep the clock running while the microphone is interrupted   (Scenario: LD_DirectorClock_UC_001_SC_ALTERNATE_002)
Participants: P1=System · P2=LiveScreen · P3=ClockBar · P4=LiveViewModel · P5=ClockPresenter · P6=LiveEngine · P7=LiveStateHolder · P8=DirectorClock · P9=MilestoneSchedule · P10=TimeSource
Input States: ClockBar = Elapsed 12:00, remaining 48:00 shown; LiveEngine = Session LIVE; LiveStateHolder = Phase LIVE; DirectorClock = Running, elapsed 720 s of 3,600 s
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_001_SQ_001] | Steps 1 to 3 only: start, LIVE, S10 opens, first frame; parameters: planned duration 3,600 s, no checkpoint (A-F09-214) |
| 2 | System | DirectorClock | 720 one-second ticks pass, no milestone is due (elapsed 720 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104), ticks 1 to 720 (A-F09-214) |
| 3 | System | LiveEngine | the microphone is lost to a call or another app | — | async |  | Trigger: System, transition owned by F10 |
| 3.1 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | phase PAUSED_INTERRUPTED, LiveEngine is the only writer (A-SP-48) |
| 3.1.1 | LiveStateHolder | DirectorClock | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default (collector registered in start), phase PAUSED_INTERRUPTED |
| 3.1.1.1 | DirectorClock | DirectorClock | take the phase from the loop queue: PAUSED_INTERRUPTED is a running phase, so the count goes on (internal) | — | self |  | A-F09-105, Output: DirectorClock = Running, base time unchanged, no tick lost |
| 4 | System | DirectorClock | the tick of second 721 in PAUSED_INTERRUPTED | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 4.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 721 s, no drift (A-F09-104) |
| 4.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (720, 721] s, no milestone is due |
| 4.3 | DirectorClock | MilestoneSchedule | MilestoneSchedule.nextAfter(plan, elapsedSec) | MilestonePlan, Int → NextMilestone? | sync |  | pure: the next milestone with a banner after 721 s |
| 4.4 | DirectorClock | ClockPresenter | DirectorClock.state() | — → ClockState | async |  | thread=Main (collector registered in INIT), elapsed 721 s of 3600 s, next 20:00 |
| 4.4.1 | ClockPresenter | ClockPresenter | reduce ClockState into ClockUiState: elapsed 12:01, remaining 47:59 (internal) | — | self |  | thread=Main |
| 4.4.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 4.4.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 4.4.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.4.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, the clock keeps changing every second in the pause |
| 5 | System | LiveEngine | the microphone returns | — | async |  | Trigger: System, transition owned by F10; the steps 5 and 6 go beyond the SRS Output State and are illustrative (A-F09-210) |
| 5.1 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | phase LIVE, LiveEngine is the only writer (A-SP-48) |
| 5.1.1 | LiveStateHolder | DirectorClock | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default, phase LIVE |
| 5.1.1.1 | DirectorClock | DirectorClock | take the phase from the loop queue: LIVE, the count was never stopped so nothing is added or lost (internal) | — | self |  | A-F09-105, Output: DirectorClock = Running |
| 6 | System | DirectorClock | the tick of second 722 in LIVE | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 6.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 722 s, no drift (A-F09-104) |
| 6.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (721, 722] s, no milestone is due |
| 6.3 | DirectorClock | MilestoneSchedule | MilestoneSchedule.nextAfter(plan, elapsedSec) | MilestonePlan, Int → NextMilestone? | sync |  | pure: the next milestone with a banner after 722 s |
| 6.4 | DirectorClock | ClockPresenter | DirectorClock.state() | — → ClockState | async |  | thread=Main (collector registered in INIT), elapsed 722 s of 3600 s, next 20:00 |
| 6.4.1 | ClockPresenter | ClockPresenter | reduce ClockState into ClockUiState: elapsed 12:02 equal to the time since the start, remaining 47:58 (internal) | — | self |  | thread=Main |
| 6.4.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 6.4.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 6.4.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 6.4.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, elapsed time equals the time since the start within 1 s |

#### 3.1.2.3 Edge Scenario

##### 3.1.2.3.1 Keep Remaining Time at 00:00 After the Planned Duration

###### 3.1.2.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_DirectorClock_UC_001_SQ_004<br>
**Description:** The session is LIVE with a planned duration of 60 minutes. When the elapsed time reaches 60:00 the remaining time shows 00:00 and stays there, the elapsed time keeps increasing to 60:01, and the clock changes no session state. Trigger: System

| Step | LiveScreen | ClockBar | LiveViewModel | ClockPresenter | DirectorClock | MilestoneSchedule | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Elapsed 59:59, remaining 00:01 shown | — | — | Running, elapsed 3,599 s of 3,600 s | — | — |
| 1. The elapsed time reaches 60:00 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw elapsed 60:00 and remaining 00:00<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the clock state<br>2. Format elapsed 60:00 and remaining 00:00<br>3. Publish the new ClockUiState with 60:00 and 00:00<br>*Incoming Interface: DirectorClock.state*<br>*Outgoing Interface: ClockPresenter.state* | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 3600 s<br>4. Keep counting past the planned duration<br>5. Find the next milestone to show<br>6. Emit the ClockState with elapsed 3600 s and the next milestone<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter*<br>*Interface: DirectorClock.state* | 1. Return no milestone and no signal<br>2. Return none<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. One more second | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw elapsed 60:01 and remaining 00:00<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the clock state<br>2. Format elapsed 60:01 and remaining 00:00<br>3. Publish the new ClockUiState with 60:01 and 00:00<br>*Incoming Interface: DirectorClock.state*<br>*Outgoing Interface: ClockPresenter.state* | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 3601 s<br>4. Find the next milestone to show<br>5. Emit the ClockState with elapsed 3601 s and the next milestone<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter*<br>*Interface: DirectorClock.state* | 1. Return no milestone and no signal<br>2. Return none<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | — | Elapsed 60:01, remaining 00:00 | — | — | Running past the plan, elapsed 3,601 s, 0 session state changes | — | — |

###### 3.1.2.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_001_SQ_004

#### Sequence: LD_DirectorClock_UC_001_SQ_004 — Keep the remaining time at 00:00 after the planned duration   (Scenario: LD_DirectorClock_UC_001_SC_EDGE_001)
Participants: P1=System · P2=LiveScreen · P3=ClockBar · P4=LiveViewModel · P5=ClockPresenter · P6=DirectorClock · P7=MilestoneSchedule · P8=TimeSource
Input States: ClockBar = Elapsed 59:59, remaining 00:01 shown; DirectorClock = Running, elapsed 3,599 s of 3,600 s
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_001_SQ_001] | Steps 1 to 3 only: start, LIVE, S10 opens, first frame; parameters: planned duration 3,600 s, no checkpoint (A-F09-214) |
| 2 | System | DirectorClock | 3,599 one-second ticks pass, no milestone is due (elapsed 3,599 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104), ticks 1 to 3599 (A-F09-214) |
| 3 | System | DirectorClock | the tick of second 3,600 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 3.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 3600 s, no drift (A-F09-104) |
| 3.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (3599, 3600] s, no milestone is due |
| 3.3 | DirectorClock | DirectorClock | the elapsed time reaches the planned duration: keep counting and change no session state (internal) | — | self |  | A-F09-105, Output: DirectorClock = Running past the plan, 0 session state changes, the end of the session stays with the user or F10 |
| 3.4 | DirectorClock | MilestoneSchedule | MilestoneSchedule.nextAfter(plan, elapsedSec) | MilestonePlan, Int → NextMilestone? | sync |  | pure: the next milestone with a banner after 3600 s |
| 3.5 | DirectorClock | ClockPresenter | DirectorClock.state() | — → ClockState | async |  | thread=Main (collector registered in INIT), elapsed 3600 s of 3600 s, next none |
| 3.5.1 | ClockPresenter | ClockPresenter | reduce ClockState into ClockUiState: elapsed 60:00, remaining max(0, 3600 minus 3600) = 00:00 (internal) | — | self |  | thread=Main |
| 3.5.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 3.5.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 3.5.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.5.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, remaining time 00:00 at 60:00 |
| 4 | System | DirectorClock | the tick of second 3,601 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 4.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 3601 s, no drift (A-F09-104) |
| 4.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (3600, 3601] s, no milestone is due |
| 4.3 | DirectorClock | MilestoneSchedule | MilestoneSchedule.nextAfter(plan, elapsedSec) | MilestonePlan, Int → NextMilestone? | sync |  | pure: the next milestone with a banner after 3601 s |
| 4.4 | DirectorClock | ClockPresenter | DirectorClock.state() | — → ClockState | async |  | thread=Main (collector registered in INIT), elapsed 3601 s of 3600 s, next none |
| 4.4.1 | ClockPresenter | ClockPresenter | reduce ClockState into ClockUiState: elapsed 60:01, remaining stays 00:00 and never negative (internal) | — | self |  | thread=Main |
| 4.4.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 4.4.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 4.4.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.4.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, elapsed time keeps increasing every second after 60:00 |

##### 3.1.2.3.2 Show No Next Milestone After the Last Milestone

###### 3.1.2.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_001_SC_EDGE_002<br>
**Sequence ID:** LD_DirectorClock_UC_001_SQ_005<br>
**Description:** The session is LIVE with a single milestone at 10:00. When the elapsed time reaches 10:00 the clock has no next milestone, the pane shows the placeholder "Không có mốc kế tiếp" within 1 second, and the elapsed and the remaining time stay displayed and keep changing. Trigger: System

| Step | LiveScreen | ClockBar | LiveViewModel | ClockPresenter | DirectorClock | MilestoneSchedule | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Next milestone 10:00 shown | — | — | Running, elapsed 599 s, one milestone at 600 s with the sound on | — | — |
| 1. The elapsed time reaches 10:00 | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw the placeholder "Không có mốc kế tiếp" in place of the next milestone, elapsed 10:00 and remaining 50:00 stay displayed<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the clock state<br>2. Replace the next milestone by the placeholder<br>3. Publish the new ClockUiState with the placeholder "Không có mốc kế tiếp"<br>*Incoming Interface: DirectorClock.state*<br>*Outgoing Interface: ClockPresenter.state* | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 600 s<br>4. Find the next milestone to show<br>5. Emit the ClockState with elapsed 600 s and the next milestone<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter*<br>*Interface: DirectorClock.state* | 1. Return the milestone at 600 s and no signal<br>2. Return none<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. The clock keeps counting | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw elapsed 10:01 and remaining 49:59 with the placeholder<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the clock state<br>2. Format elapsed 10:01 and remaining 49:59<br>3. Publish the new ClockUiState with 10:01 and 49:59 and the placeholder<br>*Incoming Interface: DirectorClock.state*<br>*Outgoing Interface: ClockPresenter.state* | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 601 s<br>4. Find the next milestone to show<br>5. Emit the ClockState with elapsed 601 s and the next milestone<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter*<br>*Interface: DirectorClock.state* | 1. Return no milestone and no signal<br>2. Return none<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | — | Placeholder "Không có mốc kế tiếp", elapsed 10:01, remaining 49:59 | — | — | Running, elapsed 601 s, next milestone none | — | — |

###### 3.1.2.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_001_SQ_005

#### Sequence: LD_DirectorClock_UC_001_SQ_005 — Show the placeholder when no milestone follows   (Scenario: LD_DirectorClock_UC_001_SC_EDGE_002)
Participants: P1=System · P2=LiveScreen · P3=ClockBar · P4=LiveViewModel · P5=ClockPresenter · P6=DirectorClock · P7=MilestoneSchedule · P8=TimeSource
Input States: ClockBar = Next milestone 10:00 shown; DirectorClock = Running, elapsed 599 s, one milestone at 600 s with the sound on
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_001_SQ_001] | Steps 1 to 3 only: start, LIVE, S10 opens, first frame; parameters: plan with one milestone at 600 s with the sound on, no checkpoint (A-F09-214) |
| 2 | System | DirectorClock | 599 one-second ticks pass, no milestone is due (elapsed 599 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104), ticks 1 to 599 (A-F09-214) |
| 3 | System | DirectorClock | the tick of second 600 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 3.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 600 s, no drift (A-F09-104) |
| 3.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (599, 600] s, the milestone at 600 s is due, the announcement is realized in LD_DirectorClock_UC_002_SQ_001 |
| 3.3 | DirectorClock | MilestoneSchedule | MilestoneSchedule.nextAfter(plan, elapsedSec) | MilestonePlan, Int → NextMilestone? | sync |  | pure: the next milestone with a banner after 600 s |
| 3.4 | DirectorClock | ClockPresenter | DirectorClock.state() | — → ClockState | async |  | thread=Main (collector registered in INIT), elapsed 600 s of 3600 s, next none |
| 3.4.1 | ClockPresenter | ClockPresenter | reduce ClockState into ClockUiState: elapsed 10:00, remaining 50:00, next milestone none so the placeholder text is used (internal) | — | self |  | thread=Main |
| 3.4.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 3.4.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 3.4.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.4.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, placeholder within 1 s after 10:00 |
| 4 | System | DirectorClock | the tick of second 601 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 4.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 601 s, no drift (A-F09-104) |
| 4.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (600, 601] s, no milestone is due |
| 4.3 | DirectorClock | MilestoneSchedule | MilestoneSchedule.nextAfter(plan, elapsedSec) | MilestonePlan, Int → NextMilestone? | sync |  | pure: the next milestone with a banner after 601 s |
| 4.4 | DirectorClock | ClockPresenter | DirectorClock.state() | — → ClockState | async |  | thread=Main (collector registered in INIT), elapsed 601 s of 3600 s, next none |
| 4.4.1 | ClockPresenter | ClockPresenter | reduce ClockState into ClockUiState: elapsed 10:01, remaining 49:59, placeholder kept (internal) | — | self |  | thread=Main |
| 4.4.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 4.4.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 4.4.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.4.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, two values keep changing every second |

#### 3.1.2.4 Exception Scenario

*None defined.*

---

### 3.1.3 DirectorClock – Announce Timeline Milestone and Record Result

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_DirectorClock_UC_002<br>
**Description:** The SW shall announce a timeline milestone with a large banner, an optional Ting sound and a vibration (the Ting sound and the vibration according to the alert feedback settings) when the elapsed time reaches the milestone, and shall record the result "Xong" or "Bỏ qua" chosen by the user for the Execution Rate.

#### 3.1.3.1 Main Scenario

##### 3.1.3.1.1 Announce Milestone with Ting

###### 3.1.3.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_DirectorClock_UC_002_SQ_001<br>
**Description:** The session is LIVE with a milestone at 10:00 with the sound enabled and the default alert feedback settings. When the elapsed time reaches 10:00 the clock shows the large banner with the buttons "Xong" and "Bỏ qua" within 1 second, plays the Ting once on the alarm/notification stream and vibrates 200 ms. Trigger: System

| Step | LiveScreen | ClockBar | LiveViewModel | ClockPresenter | DirectorClock | MilestoneSchedule | FeedbackPolicy | AppSettingsStore | HapticPlayer | AudioCuePlayer | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | No banner displayed | — | — | Running, elapsed 599 s, milestone at 600 s with the sound on pending | — | — | Vibration ON level "Vừa", Ting ON (defaults) | — | — | — |
| 1. The elapsed time reaches 10:00 | — | — | — | — | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 600 s<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due* | Return the milestone at 600 s with a banner and no signal<br>*Interface: MilestoneSchedule.due* | — | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Decide the feedback | — | — | — | — | 1. Announce the milestone at 600 s<br>2. Read the alert feedback settings<br>3. Decide the Ting and the vibration<br>*Interface: AppSettingsStore.feedback*<br>*Interface: FeedbackPolicy.decide* | — | Return the plan: Ting yes, vibration MEDIUM<br>*Interface: FeedbackPolicy.decide* | Return the FeedbackSettings<br>*Interface: AppSettingsStore.feedback* | — | — | — |
| 3. Show the banner | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw the large banner: content in #FFFFFF on #000000 framed by #FBBF24, buttons "Xong" and "Bỏ qua" of at least 64 dp x 64 dp<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the notice<br>2. Set the banner in the pane state<br>3. Publish the new ClockUiState with the banner of the milestone at 10:00<br>*Incoming Interface: DirectorClock.notices*<br>*Outgoing Interface: ClockPresenter.state* | Emit the notice of the milestone at 600 s<br>*Interface: DirectorClock.notices* | — | — | — | — | — | — |
| 4. Vibrate and play the Ting | — | — | — | — | 1. Request one vibration pulse<br>2. Request one Ting<br>*Interface: HapticPlayer.pulse*<br>*Interface: AudioCuePlayer.playTing* | — | — | — | Vibrate the device<br>*Interface: HapticPlayer.pulse* | Play the Ting<br>*Interface: AudioCuePlayer.playTing* | — |
| → Output State | — | Banner with the content of the milestone and the buttons "Xong" and "Bỏ qua" | — | — | Milestone at 600 s Announced, waiting for the answer | — | — | — | One pulse of 200 ms | One Ting on the alarm/notification stream, no volume changed | — |

###### 3.1.3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_002_SQ_001

#### Sequence: LD_DirectorClock_UC_002_SQ_001 — Announce a milestone with the banner, the Ting and the vibration   (Scenario: LD_DirectorClock_UC_002_SC_MAIN_001)
Participants: P1=System · P2=LiveScreen · P3=ClockBar · P4=LiveViewModel · P5=ClockPresenter · P6=DirectorClock · P7=MilestoneSchedule · P8=FeedbackPolicy · P9=AppSettingsStore · P10=HapticPlayer · P11=AudioCuePlayer · P12=TimeSource
Input States: ClockBar = No banner displayed; DirectorClock = Running, elapsed 599 s, milestone at 600 s with the sound on pending; AppSettingsStore = Vibration ON level "Vừa", Ting ON (defaults)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_001_SQ_001] | Steps 1 to 3 only: start, LIVE, S10 opens, first frame; parameters: plan with one milestone at 600 s with the sound on, feedback settings at their defaults (A-F09-214) |
| 2 | System | DirectorClock | 599 one-second ticks pass, no milestone is due (elapsed 599 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104), ticks 1 to 599 (A-F09-214) |
| 3 | System | DirectorClock | the tick of second 600 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 3.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 600 s, no drift (A-F09-104) |
| 3.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (599, 600] s, the milestone at 600 s has a banner and is due |
| 3.3 | DirectorClock | DirectorClock | take the milestone at 600 s as the announced one, and replace an earlier banner if there is one (internal) | — | self | alt [a milestone with a banner is due] | A-F09-107, SRS Q7: one banner at a time |
| 3.3.1 | DirectorClock | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value of the StateFlow read from memory, no I/O: vibration ON at level MEDIUM, Ting ON |
| 3.3.2 | DirectorClock | FeedbackPolicy | FeedbackPolicy.decide(soundFlag, settings) | Boolean, FeedbackSettings → FeedbackPlan | sync |  | thread=Dispatchers.Default, pure: the Ting only when the flag of the milestone and the setting are both ON, the vibration only when the setting is ON (A-F09-108) |
| 3.3.3 | DirectorClock | ClockPresenter | DirectorClock.notices() | — → ClockNotice | async |  | thread=Main (collector registered in INIT), the notice of the milestone at 600 s, ting = true; the banner budget of 1 s starts at the tick |
| 3.3.3.1 | ClockPresenter | ClockPresenter | reduce the notice into ClockUiState: the banner with the content of the milestone and the buttons "Xong" and "Bỏ qua" (internal) | — | self |  | thread=Main |
| 3.3.3.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 3.3.3.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 3.3.3.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.3.3.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, banner within 1 s after 10:00, clear of the panic buttons; Output: ClockBar = banner of the milestone at 600 s displayed |
| 3.3.4 | DirectorClock | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | one pulse of the level MEDIUM, 200 ms, the player returns at once, within 1 s of the tick (A-F09-108) |
| 3.3.5 | DirectorClock | AudioCuePlayer | AudioCuePlayer.playTing() | — → Unit | sync |  | one Ting of at most 2 s on the alarm/notification stream, never STREAM_SYSTEM, no stream volume changed (A-F09-108); audible while the media stream is muted by the session |
| 3.3.6 | — | — | — | — | — | end |  |

##### 3.1.3.1.2 Record Milestone as Done

###### 3.1.3.1.2.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_002_SC_MAIN_002<br>
**Sequence ID:** LD_DirectorClock_UC_002_SQ_002<br>
**Description:** The banner of the milestone at 10:00 is displayed and the seller taps "Xong" at elapsed 10:20. The banner closes within 1 second and exactly one result record (milestone id, done, 620 s) is stored without blocking the clock. Trigger: Touch

| Step | LiveScreen | ClockBar | LiveViewModel | ClockPresenter | DirectorClock | MilestoneResultRepository | MilestoneResultDao | TimeSource | AppDispatchers | TechLogStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Banner of the milestone at 600 s displayed | — | — | Running, milestone at 600 s Announced, elapsed 620 s | No result for the milestone at 600 s | — | — | — | — |
| 1. Tap "Xong" | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | 1. Receive the tap<br>2. Send the acknowledge event to the presenter<br>3. Draw the clock row without the banner and with the next milestone<br>*Incoming Interface: ClockBar.render*<br>*Outgoing Interface: ClockPresenter.onEvent* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the event<br>2. Close the banner in the pane state<br>3. Publish the new ClockUiState without a banner<br>4. Report the answer DONE<br>*Incoming Interface: ClockPresenter.onEvent*<br>*Outgoing Interface: ClockPresenter.state*<br>*Outgoing Interface: DirectorClock.acknowledge* | 1. Queue the answer<br>2. Accept the answer<br>3. Read the monotonic time<br>4. Mark the milestone answered<br>5. Queue the result record of the milestone at 600 s<br>6. Log the failure and go on when the record returns a failure<br>*Incoming Interface: DirectorClock.acknowledge*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: MilestoneResultRepository.record*<br>*Outgoing Interface: TechLogStore.append* | 1. Receive the record<br>2. Request the IO dispatcher<br>3. Insert the row<br>4. Return the Result, a failure when the write fails<br>*Incoming Interface: MilestoneResultRepository.record*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: MilestoneResultDao.insert* | Write the row<br>*Interface: MilestoneResultDao.insert* | Return the time<br>*Interface: TimeSource.elapsedNanos* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | Write one log line when a result is not stored<br>*Interface: TechLogStore.append* |
| → Output State | — | Banner closed, next milestone displayed | — | — | Milestone at 600 s Done | — | One row: milestone at 600 s, done, 620 s | — | — | — |

###### 3.1.3.1.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_002_SQ_002

#### Sequence: LD_DirectorClock_UC_002_SQ_002 — Record the milestone as done   (Scenario: LD_DirectorClock_UC_002_SC_MAIN_002)
Participants: P1=User · P2=System · P3=LiveScreen · P4=ClockBar · P5=LiveViewModel · P6=ClockPresenter · P7=DirectorClock · P8=MilestoneResultRepository · P9=MilestoneResultDao · P10=TimeSource · P11=AppDispatchers · P12=TechLogStore
Input States: ClockBar = Banner of the milestone at 600 s displayed; DirectorClock = Running, milestone at 600 s Announced, elapsed 620 s; MilestoneResultRepository = No result for the milestone at 600 s
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_002_SQ_001] | Steps 1 to 3 only: the clock starts with one milestone at 600 s (sound on) and the milestone is announced with the banner (A-F09-214) |
| 2 | System | DirectorClock | 20 further one-second ticks pass, the banner stays displayed (elapsed 620 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, ticks 601 to 620 (A-F09-214) |
| 3 | User | ClockBar | tap the button "Xong" on the banner of the milestone at 600 s | — | async |  | Trigger: Touch, thread=Main, the 1 s budget of the banner starts at the tap |
| 3.1 | ClockBar | ClockPresenter | ClockPresenter.onEvent(event) | ClockUiEvent → Unit | sync |  | ClockUiEvent.Acknowledge(noticeId of the milestone at 600 s, DONE), sent through the handler that LiveViewModel binds (A-F09-101) |
| 3.1.1 | ClockPresenter | ClockPresenter | remove the banner from the pane state at once, before the clock answers, and keep the next milestone (internal) | — | self |  | thread=Main |
| 3.1.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 3.1.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, banner closed within 1 s of the tap |
| 3.1.2 | ClockPresenter | DirectorClock | DirectorClock.acknowledge(noticeId, action) | String, NoticeAction → Unit | sync |  | main-safe: the answer is queued into the clock loop and the call returns at once |
| 4 | DirectorClock | DirectorClock | take the answer DONE from the loop queue: the notice is the announced one (internal) | — | self | alt [the notice id is the announced notice] | thread=Dispatchers.Default, a stale or unknown notice id is ignored (A-F09-107) |
| 4.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed seconds at the tap = 620 s |
| 4.2 | DirectorClock | DirectorClock | mark the milestone done and clear the announced notice (internal) | — | self |  | Output: DirectorClock = milestone at 600 s done, no announced notice |
| 4.3 | DirectorClock | MilestoneResultRepository | MilestoneResultRepository.record(result) | MilestoneResult → Result<Unit> | async |  | the record runs in the result scope of the clock (SupervisorJob), not in the loop, so the loop is never blocked; the write failure is returned as a Result and never thrown (A-F09-109, A-F09-208) |
| 4.3.1 | MilestoneResultRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the write |
| 4.3.2 | MilestoneResultRepository | MilestoneResultDao | MilestoneResultDao.insert(entity) | MilestoneResultEntity → Unit | sync |  | thread=Dispatchers.IO, one row: the milestone at 600 s, done, 620 s s; a duplicate row is ignored |
| 4.4 | DirectorClock | DirectorClock | the record returned a failure: log it and go on, the clock is not stopped and the write is not repeated (internal) | — | self | alt [record returned a failure] | A-F09-208, the answer of the user stays done in memory, Output: DirectorClock = still Running |
| 4.4.1 | DirectorClock | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | sync |  | suspend call in the result scope: source "clock", message "milestone result not stored", no milestone content (A-F09-208, A-SP-32) |
| 4.4.2 | — | — | — | — | — | end |  |
| 4.5 | — | — | — | — | — | end |  |

##### 3.1.3.1.3 Record Milestone as Skipped

###### 3.1.3.1.3.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_002_SC_MAIN_003<br>
**Sequence ID:** LD_DirectorClock_UC_002_SQ_003<br>
**Description:** The banner of the milestone at 10:00 is displayed and the seller taps "Bỏ qua" at elapsed 10:20. The banner closes within 1 second and exactly one result record (milestone id, skipped, 620 s) is stored; a skipped milestone is not counted as done. Trigger: Touch

| Step | LiveScreen | ClockBar | LiveViewModel | ClockPresenter | DirectorClock | MilestoneResultRepository | MilestoneResultDao | TimeSource | AppDispatchers | TechLogStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Banner of the milestone at 600 s displayed | — | — | Running, milestone at 600 s Announced, elapsed 620 s | No result for the milestone at 600 s | — | — | — | — |
| 1. Tap "Bỏ qua" | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | 1. Receive the tap<br>2. Send the acknowledge event to the presenter<br>3. Draw the clock row without the banner and with the next milestone<br>*Incoming Interface: ClockBar.render*<br>*Outgoing Interface: ClockPresenter.onEvent* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the event<br>2. Close the banner in the pane state<br>3. Publish the new ClockUiState without a banner<br>4. Report the answer SKIPPED<br>*Incoming Interface: ClockPresenter.onEvent*<br>*Outgoing Interface: ClockPresenter.state*<br>*Outgoing Interface: DirectorClock.acknowledge* | 1. Queue the answer<br>2. Accept the answer<br>3. Read the monotonic time<br>4. Mark the milestone answered<br>5. Queue the result record of the milestone at 600 s<br>6. Log the failure and go on when the record returns a failure<br>*Incoming Interface: DirectorClock.acknowledge*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: MilestoneResultRepository.record*<br>*Outgoing Interface: TechLogStore.append* | 1. Receive the record<br>2. Request the IO dispatcher<br>3. Insert the row<br>4. Return the Result, a failure when the write fails<br>*Incoming Interface: MilestoneResultRepository.record*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: MilestoneResultDao.insert* | Write the row<br>*Interface: MilestoneResultDao.insert* | Return the time<br>*Interface: TimeSource.elapsedNanos* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | Write one log line when a result is not stored<br>*Interface: TechLogStore.append* |
| → Output State | — | Banner closed, next milestone displayed | — | — | Milestone at 600 s Skipped | — | One row: milestone at 600 s, skipped, 620 s | — | — | — |

###### 3.1.3.1.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_002_SQ_003

#### Sequence: LD_DirectorClock_UC_002_SQ_003 — Record the milestone as skipped   (Scenario: LD_DirectorClock_UC_002_SC_MAIN_003)
Participants: P1=User · P2=System · P3=LiveScreen · P4=ClockBar · P5=LiveViewModel · P6=ClockPresenter · P7=DirectorClock · P8=MilestoneResultRepository · P9=MilestoneResultDao · P10=TimeSource · P11=AppDispatchers · P12=TechLogStore
Input States: ClockBar = Banner of the milestone at 600 s displayed; DirectorClock = Running, milestone at 600 s Announced, elapsed 620 s; MilestoneResultRepository = No result for the milestone at 600 s
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_002_SQ_001] | Steps 1 to 3 only: the clock starts with one milestone at 600 s (sound on) and the milestone is announced with the banner (A-F09-214) |
| 2 | System | DirectorClock | 20 further one-second ticks pass, the banner stays displayed (elapsed 620 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, ticks 601 to 620 (A-F09-214) |
| 3 | User | ClockBar | tap the button "Bỏ qua" on the banner of the milestone at 600 s | — | async |  | Trigger: Touch, thread=Main, the 1 s budget of the banner starts at the tap |
| 3.1 | ClockBar | ClockPresenter | ClockPresenter.onEvent(event) | ClockUiEvent → Unit | sync |  | ClockUiEvent.Acknowledge(noticeId of the milestone at 600 s, SKIPPED), sent through the handler that LiveViewModel binds (A-F09-101) |
| 3.1.1 | ClockPresenter | ClockPresenter | remove the banner from the pane state at once, before the clock answers, and keep the next milestone (internal) | — | self |  | thread=Main |
| 3.1.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 3.1.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, banner closed within 1 s of the tap |
| 3.1.2 | ClockPresenter | DirectorClock | DirectorClock.acknowledge(noticeId, action) | String, NoticeAction → Unit | sync |  | main-safe: the answer is queued into the clock loop and the call returns at once |
| 4 | DirectorClock | DirectorClock | take the answer SKIPPED from the loop queue: the notice is the announced one (internal) | — | self | alt [the notice id is the announced notice] | thread=Dispatchers.Default, a stale or unknown notice id is ignored (A-F09-107) |
| 4.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed seconds at the tap = 620 s |
| 4.2 | DirectorClock | DirectorClock | mark the milestone skipped and clear the announced notice (internal) | — | self |  | Output: DirectorClock = milestone at 600 s skipped, no announced notice |
| 4.3 | DirectorClock | MilestoneResultRepository | MilestoneResultRepository.record(result) | MilestoneResult → Result<Unit> | async |  | the record runs in the result scope of the clock (SupervisorJob), not in the loop, so the loop is never blocked; the write failure is returned as a Result and never thrown (A-F09-109, A-F09-208) |
| 4.3.1 | MilestoneResultRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the write |
| 4.3.2 | MilestoneResultRepository | MilestoneResultDao | MilestoneResultDao.insert(entity) | MilestoneResultEntity → Unit | sync |  | thread=Dispatchers.IO, one row: the milestone at 600 s, skipped, 620 s s; a duplicate row is ignored |
| 4.4 | DirectorClock | DirectorClock | the record returned a failure: log it and go on, the clock is not stopped and the write is not repeated (internal) | — | self | alt [record returned a failure] | A-F09-208, the answer of the user stays done in memory, Output: DirectorClock = still Running |
| 4.4.1 | DirectorClock | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | sync |  | suspend call in the result scope: source "clock", message "milestone result not stored", no milestone content (A-F09-208, A-SP-32) |
| 4.4.2 | — | — | — | — | — | end |  |
| 4.5 | — | — | — | — | — | end |  |

#### 3.1.3.2 Alternate Scenario

##### 3.1.3.2.1 Announce Milestone Without Ting

###### 3.1.3.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_DirectorClock_UC_002_SQ_004<br>
**Description:** The session is LIVE with a milestone at 10:00 whose sound is disabled. When the elapsed time reaches 10:00 the clock shows the banner and vibrates 200 ms but does not play the Ting, because the flag of the milestone is off. Trigger: System

| Step | LiveScreen | ClockBar | LiveViewModel | ClockPresenter | DirectorClock | MilestoneSchedule | FeedbackPolicy | AppSettingsStore | HapticPlayer | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | No banner displayed | — | — | Running, elapsed 599 s, milestone at 600 s with the sound off | — | — | Vibration ON level "Vừa", Ting ON (defaults) | — | — |
| 1. The elapsed time reaches 10:00 | — | — | — | — | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 600 s<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due* | Return the milestone at 600 s with a banner and no signal<br>*Interface: MilestoneSchedule.due* | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Decide the feedback | — | — | — | — | 1. Announce the milestone at 600 s<br>2. Read the alert feedback settings<br>3. Decide the Ting and the vibration<br>*Interface: AppSettingsStore.feedback*<br>*Interface: FeedbackPolicy.decide* | — | Return the plan: no Ting because the flag of the milestone is off, vibration MEDIUM<br>*Interface: FeedbackPolicy.decide* | Return the FeedbackSettings<br>*Interface: AppSettingsStore.feedback* | — | — |
| 3. Show the banner | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw the large banner with the buttons "Xong" and "Bỏ qua"<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the notice<br>2. Set the banner in the pane state<br>3. Publish the new ClockUiState with the banner of the milestone at 10:00<br>*Incoming Interface: DirectorClock.notices*<br>*Outgoing Interface: ClockPresenter.state* | Emit the notice of the milestone at 600 s<br>*Interface: DirectorClock.notices* | — | — | — | — | — |
| 4. Vibrate without the Ting | — | — | — | — | Request one vibration pulse<br>*Interface: HapticPlayer.pulse* | — | — | — | Vibrate the device<br>*Interface: HapticPlayer.pulse* | — |
| → Output State | — | Banner with the buttons "Xong" and "Bỏ qua" | — | — | Milestone at 600 s Announced, ting false | — | — | — | One pulse of 200 ms | — |

###### 3.1.3.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_002_SQ_004

#### Sequence: LD_DirectorClock_UC_002_SQ_004 — Announce a milestone whose sound flag is off without the Ting   (Scenario: LD_DirectorClock_UC_002_SC_ALTERNATE_001)
Participants: P1=System · P2=LiveScreen · P3=ClockBar · P4=LiveViewModel · P5=ClockPresenter · P6=DirectorClock · P7=MilestoneSchedule · P8=FeedbackPolicy · P9=AppSettingsStore · P10=HapticPlayer · P11=TimeSource
Input States: ClockBar = No banner displayed; DirectorClock = Running, elapsed 599 s, milestone at 600 s with the sound off; AppSettingsStore = Vibration ON level "Vừa", Ting ON (defaults)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_001_SQ_001] | Steps 1 to 3 only: start, LIVE, S10 opens, first frame; parameters: plan with one milestone at 600 s with the sound off (A-F09-214) |
| 2 | System | DirectorClock | 599 one-second ticks pass, no milestone is due (elapsed 599 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104), ticks 1 to 599 (A-F09-214) |
| 3 | System | DirectorClock | the tick of second 600 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 3.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 600 s, no drift (A-F09-104) |
| 3.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (599, 600] s, the milestone at 600 s has a banner and is due, its sound flag is off |
| 3.3 | DirectorClock | DirectorClock | take the milestone at 600 s as the announced one, and replace an earlier banner if there is one (internal) | — | self | alt [a milestone with a banner is due] | A-F09-107, SRS Q7: one banner at a time |
| 3.3.1 | DirectorClock | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value of the StateFlow read from memory, no I/O: vibration ON at level MEDIUM, Ting ON |
| 3.3.2 | DirectorClock | FeedbackPolicy | FeedbackPolicy.decide(soundFlag, settings) | Boolean, FeedbackSettings → FeedbackPlan | sync |  | thread=Dispatchers.Default, pure: the Ting only when the flag of the milestone and the setting are both ON, the vibration only when the setting is ON (A-F09-108) |
| 3.3.3 | DirectorClock | ClockPresenter | DirectorClock.notices() | — → ClockNotice | async |  | thread=Main (collector registered in INIT), the notice of the milestone at 600 s, ting = false; the banner budget of 1 s starts at the tick |
| 3.3.3.1 | ClockPresenter | ClockPresenter | reduce the notice into ClockUiState: the banner with the content of the milestone and the buttons "Xong" and "Bỏ qua" (internal) | — | self |  | thread=Main |
| 3.3.3.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 3.3.3.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 3.3.3.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.3.3.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, banner within 1 s after 10:00 |
| 3.3.4 | DirectorClock | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | one pulse of the level MEDIUM, 200 ms, the player returns at once, within 1 s of the tick (A-F09-108) |
| 3.3.5 | — | — | — | — | — | end |  |

##### 3.1.3.2.2 Play Ting Through a Bluetooth Headset

###### 3.1.3.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_DirectorClock_UC_002_SQ_005<br>
**Description:** A Bluetooth headset is connected and the milestone at 10:00 has the sound enabled. At 10:00 the clock asks for the Ting once, shows the banner and vibrates; the routing of the alarm/notification stream to the headset belongs to the player and is not verified on every OEM. Trigger: System

| Step | LiveScreen | ClockBar | LiveViewModel | ClockPresenter | DirectorClock | MilestoneSchedule | FeedbackPolicy | AppSettingsStore | HapticPlayer | AudioCuePlayer | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | — | — | Running, elapsed 599 s, milestone at 600 s with the sound on | — | — | Vibration ON level "Vừa", Ting ON (defaults) | — | Bluetooth headset connected, alarm/notification volume above 0 | — |
| 1. The elapsed time reaches 10:00 | — | — | — | — | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 600 s<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due* | Return the milestone at 600 s with a banner and no signal<br>*Interface: MilestoneSchedule.due* | — | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Decide the feedback | — | — | — | — | 1. Announce the milestone at 600 s<br>2. Read the alert feedback settings<br>3. Decide the Ting and the vibration<br>*Interface: AppSettingsStore.feedback*<br>*Interface: FeedbackPolicy.decide* | — | Return the plan: Ting yes, vibration MEDIUM<br>*Interface: FeedbackPolicy.decide* | Return the FeedbackSettings<br>*Interface: AppSettingsStore.feedback* | — | — | — |
| 3. Show the banner | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw the large banner with the buttons "Xong" and "Bỏ qua"<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the notice<br>2. Set the banner in the pane state<br>3. Publish the new ClockUiState with the banner of the milestone at 10:00<br>*Incoming Interface: DirectorClock.notices*<br>*Outgoing Interface: ClockPresenter.state* | Emit the notice of the milestone at 600 s<br>*Interface: DirectorClock.notices* | — | — | — | — | — | — |
| 4. Vibrate and play the Ting in the headset | — | — | — | — | 1. Request one vibration pulse<br>2. Request one Ting<br>*Interface: HapticPlayer.pulse*<br>*Interface: AudioCuePlayer.playTing* | — | — | — | Vibrate the device<br>*Interface: HapticPlayer.pulse* | Play the Ting<br>*Interface: AudioCuePlayer.playTing* | — |
| → Output State | — | Banner with the buttons "Xong" and "Bỏ qua" | — | — | Milestone at 600 s Announced, ting true | — | — | — | One pulse of 200 ms | One Ting requested on the alarm/notification stream | — |

###### 3.1.3.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_002_SQ_005

#### Sequence: LD_DirectorClock_UC_002_SQ_005 — Play the Ting through a Bluetooth headset   (Scenario: LD_DirectorClock_UC_002_SC_ALTERNATE_002)
Participants: P1=System · P2=LiveScreen · P3=ClockBar · P4=LiveViewModel · P5=ClockPresenter · P6=DirectorClock · P7=MilestoneSchedule · P8=FeedbackPolicy · P9=AppSettingsStore · P10=HapticPlayer · P11=AudioCuePlayer · P12=TimeSource
Input States: DirectorClock = Running, elapsed 599 s, milestone at 600 s with the sound on; AppSettingsStore = Vibration ON level "Vừa", Ting ON (defaults); AudioCuePlayer = Bluetooth headset connected, alarm/notification volume above 0
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_001_SQ_001] | Steps 1 to 3 only: start, LIVE, S10 opens, first frame; parameters: plan with one milestone at 600 s with the sound on (A-F09-214) |
| 2 | System | DirectorClock | 599 one-second ticks pass, no milestone is due (elapsed 599 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104), ticks 1 to 599 (A-F09-214) |
| 3 | System | DirectorClock | the tick of second 600 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 3.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 600 s, no drift (A-F09-104) |
| 3.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (599, 600] s, the milestone at 600 s has a banner and is due |
| 3.3 | DirectorClock | DirectorClock | take the milestone at 600 s as the announced one, and replace an earlier banner if there is one (internal) | — | self | alt [a milestone with a banner is due] | A-F09-107, SRS Q7: one banner at a time |
| 3.3.1 | DirectorClock | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value of the StateFlow read from memory, no I/O: vibration ON at level MEDIUM, Ting ON |
| 3.3.2 | DirectorClock | FeedbackPolicy | FeedbackPolicy.decide(soundFlag, settings) | Boolean, FeedbackSettings → FeedbackPlan | sync |  | thread=Dispatchers.Default, pure: the Ting only when the flag of the milestone and the setting are both ON, the vibration only when the setting is ON (A-F09-108) |
| 3.3.3 | DirectorClock | ClockPresenter | DirectorClock.notices() | — → ClockNotice | async |  | thread=Main (collector registered in INIT), the notice of the milestone at 600 s, ting = true; the banner budget of 1 s starts at the tick |
| 3.3.3.1 | ClockPresenter | ClockPresenter | reduce the notice into ClockUiState: the banner with the content of the milestone and the buttons "Xong" and "Bỏ qua" (internal) | — | self |  | thread=Main |
| 3.3.3.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 3.3.3.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 3.3.3.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.3.3.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, banner within 1 s after 10:00 |
| 3.3.4 | DirectorClock | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | one pulse of the level MEDIUM, 200 ms, the player returns at once, within 1 s of the tick (A-F09-108) |
| 3.3.5 | DirectorClock | AudioCuePlayer | AudioCuePlayer.playTing() | — → Unit | sync |  | one Ting of at most 2 s on the alarm/notification stream, never STREAM_SYSTEM, no stream volume changed (A-F09-108); the clock sends one request and no route: the player lets the system send the alarm/notification stream to the headset, which depends on the Android version and the OEM and is not verified (A-F09-126) |
| 3.3.6 | — | — | — | — | — | end |  |

##### 3.1.3.2.3 Announce Milestone Without Vibration When the User Turned Vibration Off

###### 3.1.3.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_002_SC_ALTERNATE_003<br>
**Sequence ID:** LD_DirectorClock_UC_002_SQ_006<br>
**Description:** The user turned the setting "Rung" off. At 10:00 the clock shows the banner with its buttons and plays the Ting once, and the device does not vibrate; the banner and the Ting do not depend on the vibration setting. Trigger: System

| Step | LiveScreen | ClockBar | LiveViewModel | ClockPresenter | DirectorClock | MilestoneSchedule | FeedbackPolicy | AppSettingsStore | AudioCuePlayer | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | No banner displayed | — | — | Running, elapsed 599 s, milestone at 600 s with the sound on | — | — | Vibration OFF, Ting ON | — | — |
| 1. The elapsed time reaches 10:00 | — | — | — | — | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 600 s<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due* | Return the milestone at 600 s with a banner and no signal<br>*Interface: MilestoneSchedule.due* | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Decide the feedback | — | — | — | — | 1. Announce the milestone at 600 s<br>2. Read the alert feedback settings<br>3. Decide the Ting and the vibration<br>*Interface: AppSettingsStore.feedback*<br>*Interface: FeedbackPolicy.decide* | — | Return the plan: Ting yes, no vibration<br>*Interface: FeedbackPolicy.decide* | Return the FeedbackSettings<br>*Interface: AppSettingsStore.feedback* | — | — |
| 3. Show the banner | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw the large banner in #FFFFFF on #000000 framed by #FBBF24, buttons "Xong" and "Bỏ qua" of at least 64 dp x 64 dp<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the notice<br>2. Set the banner in the pane state<br>3. Publish the new ClockUiState with the banner of the milestone at 10:00<br>*Incoming Interface: DirectorClock.notices*<br>*Outgoing Interface: ClockPresenter.state* | Emit the notice of the milestone at 600 s<br>*Interface: DirectorClock.notices* | — | — | — | — | — |
| 4. Play the Ting without vibration | — | — | — | — | Request one Ting<br>*Interface: AudioCuePlayer.playTing* | — | — | — | Play the Ting<br>*Interface: AudioCuePlayer.playTing* | — |
| → Output State | — | Banner with the buttons "Xong" and "Bỏ qua" | — | — | Milestone at 600 s Announced, ting true | — | — | — | One Ting on the alarm/notification stream | — |

###### 3.1.3.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_002_SQ_006

#### Sequence: LD_DirectorClock_UC_002_SQ_006 — Announce a milestone without vibration when the user turned vibration off   (Scenario: LD_DirectorClock_UC_002_SC_ALTERNATE_003)
Participants: P1=System · P2=LiveScreen · P3=ClockBar · P4=LiveViewModel · P5=ClockPresenter · P6=DirectorClock · P7=MilestoneSchedule · P8=FeedbackPolicy · P9=AppSettingsStore · P10=AudioCuePlayer · P11=TimeSource
Input States: ClockBar = No banner displayed; DirectorClock = Running, elapsed 599 s, milestone at 600 s with the sound on; AppSettingsStore = Vibration OFF, Ting ON
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_001_SQ_001] | Steps 1 to 3 only: start, LIVE, S10 opens, first frame; parameters: plan with one milestone at 600 s with the sound on (A-F09-214) |
| 2 | System | DirectorClock | 599 one-second ticks pass, no milestone is due (elapsed 599 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104), ticks 1 to 599 (A-F09-214) |
| 3 | System | DirectorClock | the tick of second 600 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 3.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 600 s, no drift (A-F09-104) |
| 3.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (599, 600] s, the milestone at 600 s has a banner and is due |
| 3.3 | DirectorClock | DirectorClock | take the milestone at 600 s as the announced one, and replace an earlier banner if there is one (internal) | — | self | alt [a milestone with a banner is due] | A-F09-107, SRS Q7: one banner at a time |
| 3.3.1 | DirectorClock | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value of the StateFlow read from memory, no I/O: vibration OFF, Ting ON |
| 3.3.2 | DirectorClock | FeedbackPolicy | FeedbackPolicy.decide(soundFlag, settings) | Boolean, FeedbackSettings → FeedbackPlan | sync |  | thread=Dispatchers.Default, pure: the Ting only when the flag of the milestone and the setting are both ON, the vibration only when the setting is ON (A-F09-108) |
| 3.3.3 | DirectorClock | ClockPresenter | DirectorClock.notices() | — → ClockNotice | async |  | thread=Main (collector registered in INIT), the notice of the milestone at 600 s, ting = true; the banner budget of 1 s starts at the tick |
| 3.3.3.1 | ClockPresenter | ClockPresenter | reduce the notice into ClockUiState: the banner with the content of the milestone and the buttons "Xong" and "Bỏ qua" (internal) | — | self |  | thread=Main |
| 3.3.3.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 3.3.3.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 3.3.3.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.3.3.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, banner at the same time as with vibration ON, within 1 s after 10:00 |
| 3.3.4 | DirectorClock | AudioCuePlayer | AudioCuePlayer.playTing() | — → Unit | sync |  | one Ting of at most 2 s on the alarm/notification stream, never STREAM_SYSTEM, no stream volume changed (A-F09-108); audible while the media stream is muted by the session |
| 3.3.5 | — | — | — | — | — | end |  |

##### 3.1.3.2.4 Announce Milestone Without Ting When the User Turned the Ting Sound Off

###### 3.1.3.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_002_SC_ALTERNATE_004<br>
**Sequence ID:** LD_DirectorClock_UC_002_SQ_007<br>
**Description:** The user turned the setting "Âm Ting" off while the milestone at 10:00 has the sound enabled. At 10:00 the clock shows the banner and vibrates 200 ms and does not play the Ting, because the Ting needs the flag of the milestone and the setting both ON. Trigger: System

| Step | LiveScreen | ClockBar | LiveViewModel | ClockPresenter | DirectorClock | MilestoneSchedule | FeedbackPolicy | AppSettingsStore | HapticPlayer | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | No banner displayed | — | — | Running, elapsed 599 s, milestone at 600 s with the sound on | — | — | Vibration ON level "Vừa", Ting OFF | — | — |
| 1. The elapsed time reaches 10:00 | — | — | — | — | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 600 s<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due* | Return the milestone at 600 s with a banner and no signal<br>*Interface: MilestoneSchedule.due* | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Decide the feedback | — | — | — | — | 1. Announce the milestone at 600 s<br>2. Read the alert feedback settings<br>3. Decide the Ting and the vibration<br>*Interface: AppSettingsStore.feedback*<br>*Interface: FeedbackPolicy.decide* | — | Return the plan: no Ting because the setting is OFF, vibration MEDIUM<br>*Interface: FeedbackPolicy.decide* | Return the FeedbackSettings<br>*Interface: AppSettingsStore.feedback* | — | — |
| 3. Show the banner | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw the large banner with the buttons "Xong" and "Bỏ qua"<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the notice<br>2. Set the banner in the pane state<br>3. Publish the new ClockUiState with the banner of the milestone at 10:00<br>*Incoming Interface: DirectorClock.notices*<br>*Outgoing Interface: ClockPresenter.state* | Emit the notice of the milestone at 600 s<br>*Interface: DirectorClock.notices* | — | — | — | — | — |
| 4. Vibrate without the Ting | — | — | — | — | Request one vibration pulse<br>*Interface: HapticPlayer.pulse* | — | — | — | Vibrate the device<br>*Interface: HapticPlayer.pulse* | — |
| → Output State | — | Banner with the buttons "Xong" and "Bỏ qua" | — | — | Milestone at 600 s Announced, ting false | — | — | — | One pulse of 200 ms | — |

###### 3.1.3.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_002_SQ_007

#### Sequence: LD_DirectorClock_UC_002_SQ_007 — Announce a milestone without the Ting when the user turned the Ting off   (Scenario: LD_DirectorClock_UC_002_SC_ALTERNATE_004)
Participants: P1=System · P2=LiveScreen · P3=ClockBar · P4=LiveViewModel · P5=ClockPresenter · P6=DirectorClock · P7=MilestoneSchedule · P8=FeedbackPolicy · P9=AppSettingsStore · P10=HapticPlayer · P11=TimeSource
Input States: ClockBar = No banner displayed; DirectorClock = Running, elapsed 599 s, milestone at 600 s with the sound on; AppSettingsStore = Vibration ON level "Vừa", Ting OFF
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_001_SQ_001] | Steps 1 to 3 only: start, LIVE, S10 opens, first frame; parameters: plan with one milestone at 600 s with the sound on (A-F09-214) |
| 2 | System | DirectorClock | 599 one-second ticks pass, no milestone is due (elapsed 599 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104), ticks 1 to 599 (A-F09-214) |
| 3 | System | DirectorClock | the tick of second 600 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 3.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 600 s, no drift (A-F09-104) |
| 3.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (599, 600] s, the milestone at 600 s has a banner and is due |
| 3.3 | DirectorClock | DirectorClock | take the milestone at 600 s as the announced one, and replace an earlier banner if there is one (internal) | — | self | alt [a milestone with a banner is due] | A-F09-107, SRS Q7: one banner at a time |
| 3.3.1 | DirectorClock | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value of the StateFlow read from memory, no I/O: vibration ON at level MEDIUM, Ting OFF |
| 3.3.2 | DirectorClock | FeedbackPolicy | FeedbackPolicy.decide(soundFlag, settings) | Boolean, FeedbackSettings → FeedbackPlan | sync |  | thread=Dispatchers.Default, pure: the Ting only when the flag of the milestone and the setting are both ON, the vibration only when the setting is ON (A-F09-108) |
| 3.3.3 | DirectorClock | ClockPresenter | DirectorClock.notices() | — → ClockNotice | async |  | thread=Main (collector registered in INIT), the notice of the milestone at 600 s, ting = false; the banner budget of 1 s starts at the tick |
| 3.3.3.1 | ClockPresenter | ClockPresenter | reduce the notice into ClockUiState: the banner with the content of the milestone and the buttons "Xong" and "Bỏ qua" (internal) | — | self |  | thread=Main |
| 3.3.3.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 3.3.3.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 3.3.3.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.3.3.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, banner within 1 s after 10:00 |
| 3.3.4 | DirectorClock | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | one pulse of the level MEDIUM, 200 ms, the player returns at once, within 1 s of the tick (A-F09-108) |
| 3.3.5 | — | — | — | — | — | end |  |

#### 3.1.3.3 Edge Scenario

##### 3.1.3.3.1 Replace an Unanswered Banner at the Next Milestone

###### 3.1.3.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_002_SC_EDGE_001<br>
**Sequence ID:** LD_DirectorClock_UC_002_SQ_008<br>
**Description:** The banner of the milestone at 10:00 is displayed and unanswered when the elapsed time reaches 20:00. The banner of the milestone at 20:00 replaces it, so exactly one banner is shown, the milestone at 10:00 gets no result record, and the Ting and the vibration run once. Trigger: System

| Step | LiveScreen | ClockBar | LiveViewModel | ClockPresenter | DirectorClock | MilestoneSchedule | FeedbackPolicy | AppSettingsStore | HapticPlayer | AudioCuePlayer | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Banner of the milestone at 600 s displayed | — | — | Running, milestone at 600 s Announced and unanswered, milestone at 1,200 s with the sound on pending | — | — | Vibration ON level "Vừa", Ting ON (defaults) | — | — | — |
| 1. The elapsed time reaches 20:00 | — | — | — | — | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 1200 s<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due* | Return the milestone at 1,200 s with a banner and no signal<br>*Interface: MilestoneSchedule.due* | — | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Replace the banner and give the feedback | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw one banner with the content of the milestone at 20:00 and the buttons "Xong" and "Bỏ qua" in place of the old banner<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the notice<br>2. Replace the banner in the pane state<br>3. Publish the new ClockUiState with exactly one banner, the one of the milestone at 20:00<br>*Incoming Interface: DirectorClock.notices*<br>*Outgoing Interface: ClockPresenter.state* | 1. Announce the milestone at 1,200 s and replace the banner<br>2. Read the alert feedback settings<br>3. Decide the Ting and the vibration<br>4. Emit the notice of the milestone at 1,200 s<br>5. Request one vibration pulse<br>6. Request one Ting<br>*Interface: AppSettingsStore.feedback*<br>*Interface: FeedbackPolicy.decide*<br>*Interface: DirectorClock.notices*<br>*Interface: HapticPlayer.pulse*<br>*Interface: AudioCuePlayer.playTing* | — | Return the plan: Ting yes, vibration MEDIUM<br>*Interface: FeedbackPolicy.decide* | Return the FeedbackSettings<br>*Interface: AppSettingsStore.feedback* | Vibrate the device<br>*Interface: HapticPlayer.pulse* | Play the Ting<br>*Interface: AudioCuePlayer.playTing* | — |
| → Output State | — | Exactly one banner, the banner of the milestone at 1,200 s | — | — | Milestone at 600 s Unanswered, milestone at 1,200 s Announced | — | — | — | One pulse of 200 ms | One Ting on the alarm/notification stream | — |

###### 3.1.3.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_002_SQ_008

#### Sequence: LD_DirectorClock_UC_002_SQ_008 — Replace an unanswered banner at the next milestone   (Scenario: LD_DirectorClock_UC_002_SC_EDGE_001)
Participants: P1=System · P2=LiveScreen · P3=ClockBar · P4=LiveViewModel · P5=ClockPresenter · P6=DirectorClock · P7=MilestoneSchedule · P8=FeedbackPolicy · P9=AppSettingsStore · P10=HapticPlayer · P11=AudioCuePlayer · P12=TimeSource
Input States: ClockBar = Banner of the milestone at 600 s displayed; DirectorClock = Running, milestone at 600 s Announced and unanswered, milestone at 1,200 s with the sound on pending; AppSettingsStore = Vibration ON level "Vừa", Ting ON (defaults)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_002_SQ_001] | Steps 1 to 3 only: the plan holds the milestones at 600 s and 1,200 s, both with the sound on; the milestone at 600 s is announced with the banner (A-F09-214) |
| 2 | System | DirectorClock | 600 more one-second ticks pass, the banner stays unanswered until second 1,199 (elapsed 1,199 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, ticks 601 to 1,199, no milestone is due (A-F09-214) |
| 3 | System | DirectorClock | the tick of second 1,200 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 3.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 1200 s, no drift (A-F09-104) |
| 3.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (1199, 1200] s, the milestone at 1,200 s has a banner and is due, the milestone at 600 s was announced before |
| 3.3 | DirectorClock | DirectorClock | take the milestone at 1,200 s as the announced one and drop the milestone at 600 s: it stays unanswered and no result record is queued (internal) | — | self | alt [a milestone with a banner is due] | A-F09-107, SRS Q11: one banner at a time, a milestone without an answer has no result, Output: DirectorClock = milestone at 600 s Unanswered, milestone at 1,200 s Announced |
| 3.3.1 | DirectorClock | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value of the StateFlow read from memory, no I/O: vibration ON at level MEDIUM, Ting ON |
| 3.3.2 | DirectorClock | FeedbackPolicy | FeedbackPolicy.decide(soundFlag, settings) | Boolean, FeedbackSettings → FeedbackPlan | sync |  | thread=Dispatchers.Default, pure: the sound flag of the milestone at 1,200 s is on and the setting is ON (A-F09-108) |
| 3.3.3 | DirectorClock | ClockPresenter | DirectorClock.notices() | — → ClockNotice | async |  | thread=Main (collector registered in INIT), the notice of the milestone at 1,200 s, ting = true; the banner budget of 1 s starts at the tick |
| 3.3.3.1 | ClockPresenter | ClockPresenter | reduce the notice into ClockUiState: the banner of the milestone at 1,200 s replaces the banner of the milestone at 600 s, the old noticeId is dropped (internal) | — | self |  | thread=Main |
| 3.3.3.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 3.3.3.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 3.3.3.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.3.3.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, exactly one banner within 1 s after 20:00 |
| 3.3.4 | DirectorClock | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | one pulse of the level MEDIUM, 200 ms, the player returns at once, within 1 s of the tick (A-F09-108) |
| 3.3.5 | DirectorClock | AudioCuePlayer | AudioCuePlayer.playTing() | — → Unit | sync |  | one Ting of at most 2 s on the alarm/notification stream, never STREAM_SYSTEM, no stream volume changed (A-F09-108); one Ting only, none for the replaced milestone |
| 3.3.6 | — | — | — | — | — | end |  |

#### 3.1.3.4 Exception Scenario

##### 3.1.3.4.1 Announce Milestone When the Ting Cannot Be Heard

###### 3.1.3.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_002_SC_EXCEPTION_001<br>
**Sequence ID:** LD_DirectorClock_UC_002_SQ_009<br>
**Description:** The alarm and notification volume is 0 or blocked by Do Not Disturb. At 10:00 the clock shows the banner, vibrates 200 ms and still requests the Ting, but changes no stream volume and shows no error message. Trigger: System

| Step | LiveScreen | ClockBar | LiveViewModel | ClockPresenter | DirectorClock | MilestoneSchedule | FeedbackPolicy | AppSettingsStore | HapticPlayer | AudioCuePlayer | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | No banner displayed | — | — | Running, elapsed 599 s, milestone at 600 s with the sound on | — | — | Vibration ON level "Vừa", Ting ON (defaults) | — | Alarm/notification volume 0 or blocked by Do Not Disturb | — |
| 1. The elapsed time reaches 10:00 | — | — | — | — | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 600 s<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due* | Return the milestone at 600 s with a banner and no signal<br>*Interface: MilestoneSchedule.due* | — | — | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Decide the feedback | — | — | — | — | 1. Announce the milestone at 600 s<br>2. Read the alert feedback settings<br>3. Decide the Ting and the vibration<br>*Interface: AppSettingsStore.feedback*<br>*Interface: FeedbackPolicy.decide* | — | Return the plan: Ting yes, vibration MEDIUM<br>*Interface: FeedbackPolicy.decide* | Return the FeedbackSettings<br>*Interface: AppSettingsStore.feedback* | — | — | — |
| 3. Show the banner | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw the large banner with the buttons "Xong" and "Bỏ qua" and no error message<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the notice<br>2. Set the banner in the pane state<br>3. Publish the new ClockUiState with the banner of the milestone at 10:00<br>*Incoming Interface: DirectorClock.notices*<br>*Outgoing Interface: ClockPresenter.state* | Emit the notice of the milestone at 600 s<br>*Interface: DirectorClock.notices* | — | — | — | — | — | — |
| 4. Vibrate and request the Ting | — | — | — | — | 1. Request one vibration pulse<br>2. Request one Ting<br>3. Leave the volumes unchanged and show no error<br>*Interface: HapticPlayer.pulse*<br>*Interface: AudioCuePlayer.playTing* | — | — | — | Vibrate the device<br>*Interface: HapticPlayer.pulse* | Play the Ting<br>*Interface: AudioCuePlayer.playTing* | — |
| → Output State | — | Banner with the buttons "Xong" and "Bỏ qua", no error message | — | — | Milestone at 600 s Announced, 0 volumes changed | — | — | — | One pulse of 200 ms | Ting requested but not audible, volume still 0 | — |

###### 3.1.3.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_002_SQ_009

#### Sequence: LD_DirectorClock_UC_002_SQ_009 — Announce a milestone when the Ting cannot be heard   (Scenario: LD_DirectorClock_UC_002_SC_EXCEPTION_001)
Participants: P1=System · P2=LiveScreen · P3=ClockBar · P4=LiveViewModel · P5=ClockPresenter · P6=DirectorClock · P7=MilestoneSchedule · P8=FeedbackPolicy · P9=AppSettingsStore · P10=HapticPlayer · P11=AudioCuePlayer · P12=TimeSource
Input States: ClockBar = No banner displayed; DirectorClock = Running, elapsed 599 s, milestone at 600 s with the sound on; AppSettingsStore = Vibration ON level "Vừa", Ting ON (defaults); AudioCuePlayer = Alarm/notification volume 0 or blocked by Do Not Disturb
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_001_SQ_001] | Steps 1 to 3 only: start, LIVE, S10 opens, first frame; parameters: plan with one milestone at 600 s with the sound on (A-F09-214) |
| 2 | System | DirectorClock | 599 one-second ticks pass, no milestone is due (elapsed 599 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104), ticks 1 to 599 (A-F09-214) |
| 3 | System | DirectorClock | the tick of second 600 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 3.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 600 s, no drift (A-F09-104) |
| 3.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (599, 600] s, the milestone at 600 s has a banner and is due |
| 3.3 | DirectorClock | DirectorClock | take the milestone at 600 s as the announced one, and replace an earlier banner if there is one (internal) | — | self | alt [a milestone with a banner is due] | A-F09-107, SRS Q7: one banner at a time |
| 3.3.1 | DirectorClock | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | current value of the StateFlow read from memory, no I/O: vibration ON at level MEDIUM, Ting ON |
| 3.3.2 | DirectorClock | FeedbackPolicy | FeedbackPolicy.decide(soundFlag, settings) | Boolean, FeedbackSettings → FeedbackPlan | sync |  | thread=Dispatchers.Default, pure: the Ting only when the flag of the milestone and the setting are both ON, the vibration only when the setting is ON (A-F09-108) |
| 3.3.3 | DirectorClock | ClockPresenter | DirectorClock.notices() | — → ClockNotice | async |  | thread=Main (collector registered in INIT), the notice of the milestone at 600 s, ting = true; the banner budget of 1 s starts at the tick |
| 3.3.3.1 | ClockPresenter | ClockPresenter | reduce the notice into ClockUiState: the banner with the content of the milestone and the buttons "Xong" and "Bỏ qua", no error text (internal) | — | self |  | thread=Main |
| 3.3.3.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 3.3.3.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 3.3.3.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.3.3.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, banner within 1 s after 10:00 whatever the audio state |
| 3.3.4 | DirectorClock | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | one pulse of the level MEDIUM, 200 ms, the player returns at once, within 1 s of the tick (A-F09-108) |
| 3.3.5 | DirectorClock | AudioCuePlayer | AudioCuePlayer.playTing() | — → Unit | sync |  | one Ting of at most 2 s on the alarm/notification stream, never STREAM_SYSTEM, no stream volume changed (A-F09-108); the stream volume is 0 or blocked by Do Not Disturb, the player returns normally and reports no error, so the clock has nothing to handle |
| 3.3.6 | DirectorClock | DirectorClock | keep the banner and the vibration, change no stream volume and show no error message because the muted Ting is not an error (internal) | — | self |  | A-F09-108, SRS Q12, Output: DirectorClock = milestone at 600 s Announced, 0 stream volumes changed, the clock never uses AudioManager |
| 3.3.7 | — | — | — | — | — | end |  |

---

### 3.1.4 DirectorClock – Signal Mandatory-Phrase Milestones to the Guardian

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_DirectorClock_UC_003<br>
**Description:** The SW shall signal to the Guardian each occurrence of a repeat milestone of a mandatory phrase and each milestone that switches to a product whose category has a mandatory phrase, so that the Guardian can remind the user to say the mandatory phrase.

#### 3.1.4.1 Main Scenario

##### 3.1.4.1.1 Signal the Repeat Milestone of the Mandatory Phrase

###### 3.1.4.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_DirectorClock_UC_003_SQ_001<br>
**Description:** The timeline holds a repeat milestone every 15 minutes for the TPBVSK mandatory phrase. When the elapsed time reaches 15:00 the clock sends one REPEAT signal with the phrase to the Guardian and shows no banner; the next occurrence is due at 30:00, 900 seconds later, and is signaled again. Trigger: System The steps after the Output State of the SRS scenario are illustrative and only show that the behavior stays correct afterwards (A-F09-210).

| Step | LiveScreen | ClockBar | LiveViewModel | ClockPresenter | DirectorClock | MilestoneSchedule | GuardianEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | No banner displayed | — | — | Running, elapsed 899 s, repeat milestone at 900 s every 900 s, occurrence pending | Plan with the repeat milestone of the TPBVSK phrase | Running | — |
| 1. The elapsed time reaches 15:00 | — | — | — | — | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 900 s<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due* | Return no banner and one signal: REPEAT with the phraseId of the TPBVSK phrase<br>*Interface: MilestoneSchedule.due* | — | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Signal the Guardian | — | — | — | — | 1. Send the signals of the range<br>2. Send the milestone signal<br>3. Schedule the next occurrence<br>*Interface: GuardianEngine.onMilestone* | — | Receive the signal in the queue<br>*Interface: GuardianEngine.onMilestone* | — |
| 3. The next-milestone display is unchanged | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw elapsed 15:00 and remaining 45:00 with the same next milestone and no banner<br>*Interface: ClockBar.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the clock state<br>2. Format elapsed 15:00 and remaining 45:00<br>3. Publish the new ClockUiState with the same next milestone and no banner<br>*Incoming Interface: DirectorClock.state*<br>*Outgoing Interface: ClockPresenter.state* | 1. Find the next milestone to show<br>2. Emit the ClockState with elapsed 900 s and the next milestone<br>*Interface: MilestoneSchedule.nextAfter*<br>*Interface: DirectorClock.state* | Return the same NextMilestone as before, a repeat milestone is never shown as next (A-F09-110)<br>*Interface: MilestoneSchedule.nextAfter* | — | — |
| 4. The next occurrence at 30:00 | — | — | — | — | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 1800 s<br>4. Send the signals of the range<br>5. Send the milestone signal<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due*<br>*Interface: GuardianEngine.onMilestone* | Return no banner and one signal: REPEAT with the phraseId of the TPBVSK phrase<br>*Interface: MilestoneSchedule.due* | Receive the signal in the queue<br>*Interface: GuardianEngine.onMilestone* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| → Output State | — | No banner, next milestone unchanged | — | — | Signal sent at 900 s and at 1,800 s, 0 banners | — | Two REPEAT signals received, the Guardian decides itself whether to remind | — |

###### 3.1.4.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_003_SQ_001

#### Sequence: LD_DirectorClock_UC_003_SQ_001 — Signal the repeat milestone of the mandatory phrase to the Guardian   (Scenario: LD_DirectorClock_UC_003_SC_MAIN_001)
Participants: P1=System · P2=LiveScreen · P3=ClockBar · P4=LiveViewModel · P5=ClockPresenter · P6=DirectorClock · P7=MilestoneSchedule · P8=GuardianEngine · P9=TimeSource
Input States: ClockBar = No banner displayed; DirectorClock = Running, elapsed 899 s, repeat milestone at 900 s every 900 s, occurrence pending; MilestoneSchedule = Plan with the repeat milestone of the TPBVSK phrase; GuardianEngine = Running
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_001_SQ_001] | Steps 1 to 3 only: start, LIVE, S10 opens, first frame; parameters: plan with the repeat milestone of the TPBVSK phrase every 900 s (A-F09-214) |
| 2 | System | DirectorClock | 899 one-second ticks pass, no milestone is due (elapsed 899 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104), ticks 1 to 899 (A-F09-214) |
| 3 | System | DirectorClock | the tick of second 900 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 3.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 900 s, no drift (A-F09-104) |
| 3.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (899, 900] s, the repeat milestone at 900 s falls in the range, it has no banner |
| 3.3 | DirectorClock | DirectorClock | send each signal of the range to the Guardian, in order (internal) | — | self | loop [each signal of the range] | A-F09-110: the signals go out in every running phase, the Guardian ignores them while it is paused |
| 3.3.1 | DirectorClock | GuardianEngine | GuardianEngine.onMilestone(milestone) | GuardianMilestone → Unit | async |  | queue only and return at once, the Guardian decides itself whether to remind (F08): GuardianMilestone REPEAT with the phraseId taken from the timeline item (A-F09-110), no banner |
| 3.3.2 | — | — | — | — | — | end |  |
| 3.4 | DirectorClock | DirectorClock | keep the last processed second 900, so the next occurrence 1,800 s = 900 + 900 falls in a later range of due and no banner is shown (internal) | — | self |  | A-F09-110, SRS Q13, Output: DirectorClock = signal sent once at 900 s, next occurrence at 1,800 s, 0 banners |
| 3.5 | DirectorClock | MilestoneSchedule | MilestoneSchedule.nextAfter(plan, elapsedSec) | MilestonePlan, Int → NextMilestone? | sync |  | pure: the next milestone with a banner after 900 s |
| 3.6 | DirectorClock | ClockPresenter | DirectorClock.state() | — → ClockState | async |  | thread=Main (collector registered in INIT), elapsed 900 s of 3600 s, next unchanged |
| 3.6.1 | ClockPresenter | ClockPresenter | reduce ClockState into ClockUiState: elapsed 15:00, remaining 45:00, next milestone unchanged, no banner (internal) | — | self |  | thread=Main |
| 3.6.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 3.6.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 3.6.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.6.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, no banner for a repeat milestone |
| 4 | System | DirectorClock | the tick of second 1,800 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104); this step goes beyond the SRS Output State and is illustrative (A-F09-210) |
| 4.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 1800 s, no drift (A-F09-104) |
| 4.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (1799, 1800] s, the second occurrence of the repeat milestone, 900 s after the first, falls in the range |
| 4.3 | DirectorClock | DirectorClock | send each signal of the range to the Guardian, in order (internal) | — | self | loop [each signal of the range] | A-F09-110: the signals go out in every running phase, the Guardian ignores them while it is paused |
| 4.3.1 | DirectorClock | GuardianEngine | GuardianEngine.onMilestone(milestone) | GuardianMilestone → Unit | async |  | queue only and return at once, the Guardian decides itself whether to remind (F08): GuardianMilestone REPEAT with the phraseId, the second occurrence at 1,800 s |
| 4.3.2 | — | — | — | — | — | end |  |

#### 3.1.4.2 Alternate Scenario

##### 3.1.4.2.1 Signal the Switch to a TPBVSK Product

###### 3.1.4.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_003_SC_ALTERNATE_001<br>
**Sequence ID:** LD_DirectorClock_UC_003_SQ_002<br>
**Description:** The timeline holds a milestone at 20:00 that introduces a product of the TPBVSK category, and the effective rules hold the TPBVSK mandatory phrase. When the elapsed time reaches 20:00 the clock sends one PRODUCT_CHANGE signal with the product and the category to the Guardian, in addition to the banner. Trigger: System

| Step | DirectorClock | MilestoneSchedule | GuardianEngine | TimeSource |
| --- | --- | --- | --- | --- |
| Input State | Running, elapsed 1,199 s, plan with the product P1 of category TPBVSK in the signal products | Milestone at 1,200 s for the product P1 | Running | — |
| 1. The elapsed time reaches 20:00 | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 1200 s<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due* | Return the milestone at 1,200 s with a banner and one signal: PRODUCT_CHANGE for P1 with the category TPBVSK<br>*Interface: MilestoneSchedule.due* | — | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Signal the Guardian | 1. Send the signals of the range<br>2. Send the milestone signal<br>3. Keep the announcement as for every milestone<br>*Interface: GuardianEngine.onMilestone* | — | Receive the signal in the queue<br>*Interface: GuardianEngine.onMilestone* | — |
| → Output State | One PRODUCT_CHANGE signal sent at 1,200 s | — | One PRODUCT_CHANGE signal received with the product P1 and the category TPBVSK | — |

###### 3.1.4.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_003_SQ_002

#### Sequence: LD_DirectorClock_UC_003_SQ_002 — Signal the switch to a TPBVSK product to the Guardian   (Scenario: LD_DirectorClock_UC_003_SC_ALTERNATE_001)
Participants: P1=System · P2=DirectorClock · P3=MilestoneSchedule · P4=GuardianEngine · P5=TimeSource
Input States: DirectorClock = Running, elapsed 1,199 s, plan with the product P1 of category TPBVSK in the signal products; MilestoneSchedule = Milestone at 1,200 s for the product P1; GuardianEngine = Running
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_001_SQ_001] | Steps 1 to 3 only: start, LIVE, S10 opens, first frame; parameters: plan with the product P1 of category TPBVSK in the signal products and its milestone at 1,200 s (A-F09-214) |
| 2 | System | DirectorClock | 1,199 one-second ticks pass, no milestone is due (elapsed 1,199 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104), ticks 1 to 1199 (A-F09-214) |
| 3 | System | DirectorClock | the tick of second 1,200 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 3.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 1200 s, no drift (A-F09-104) |
| 3.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (1199, 1200] s, the milestone at 1,200 s of the product P1 is due, P1 is in signalProducts because the category TPBVSK has a mandatory phrase in the effective rules read at start (A-F09-111) |
| 3.3 | DirectorClock | DirectorClock | send each signal of the range to the Guardian, in order (internal) | — | self | loop [each signal of the range] | A-F09-110: the signals go out in every running phase, the Guardian ignores them while it is paused |
| 3.3.1 | DirectorClock | GuardianEngine | GuardianEngine.onMilestone(milestone) | GuardianMilestone → Unit | async |  | queue only and return at once, the Guardian decides itself whether to remind (F08): GuardianMilestone PRODUCT_CHANGE with the productId of P1 and the category TPBVSK |
| 3.3.2 | — | — | — | — | — | end |  |
| 3.4 | DirectorClock | DirectorClock | leave the banner, the Ting and the vibration of the same milestone to the announcement of LD_DirectorClock_UC_002_SQ_001, the signal does not replace them (internal) | — | self |  | A-F09-110, Output: DirectorClock = signal sent once, announcement unchanged |

##### 3.1.4.2.2 Withhold the Signal for a Product Without Mandatory Phrase

###### 3.1.4.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_DirectorClock_UC_003_SC_ALTERNATE_002<br>
**Sequence ID:** LD_DirectorClock_UC_003_SQ_003<br>
**Description:** The timeline holds a milestone at 20:00 that introduces a product whose category has no mandatory phrase in the effective rules. When the elapsed time reaches 20:00 the clock sends no signal to the Guardian; the milestone is announced as usual. Trigger: System

| Step | DirectorClock | MilestoneSchedule | TimeSource |
| --- | --- | --- | --- |
| Input State | Running, elapsed 1,199 s, plan whose signal products do not hold the product of the milestone | Milestone at 1,200 s for a product of a category without a mandatory phrase | — |
| 1. The elapsed time reaches 20:00 | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 1200 s<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due* | Return the milestone at 1,200 s with a banner and no signal<br>*Interface: MilestoneSchedule.due* | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 2. Send nothing | Skip the signals<br>*Interface: Not needed* | — | — |
| → Output State | 0 signals sent at 1,200 s | — | — |

###### 3.1.4.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DirectorClock_UC_003_SQ_003

#### Sequence: LD_DirectorClock_UC_003_SQ_003 — Withhold the signal for a product without a mandatory phrase   (Scenario: LD_DirectorClock_UC_003_SC_ALTERNATE_002)
Participants: P1=System · P2=DirectorClock · P3=MilestoneSchedule · P4=TimeSource
Input States: DirectorClock = Running, elapsed 1,199 s, plan whose signal products do not hold the product of the milestone; MilestoneSchedule = Milestone at 1,200 s for a product of a category without a mandatory phrase
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_001_SQ_001] | Steps 1 to 3 only: start, LIVE, S10 opens, first frame; parameters: signal products that do not hold the product of the milestone at 1,200 s (A-F09-214) |
| 2 | System | DirectorClock | 1,199 one-second ticks pass, no milestone is due (elapsed 1,199 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104), ticks 1 to 1199 (A-F09-214) |
| 3 | System | DirectorClock | the tick of second 1,200 | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 3.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 1200 s, no drift (A-F09-104) |
| 3.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (1199, 1200] s, the milestone at 1,200 s is due, its product is not in signalProducts because its category has no mandatory phrase in the effective rules read at start (A-F09-111) |
| 3.3 | DirectorClock | DirectorClock | the range holds no signal, so the loop of signals does not run and nothing is sent to the Guardian (internal) | — | self |  | A-F09-110, Output: DirectorClock = 0 signals sent, announcement as in LD_DirectorClock_UC_002_SQ_001 |

#### 3.1.4.3 Edge Scenario

*None defined.*

#### 3.1.4.4 Exception Scenario

*None defined.*

---

### 3.1.5 PanicButtons – Show Panic Buttons for the Session Type

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_PanicButtons_UC_001<br>
**Description:** The SW shall display three panic buttons fixed at the edge of the Live Mode screen, with the labels of the session type, at the right edge in landscape and at the bottom edge in portrait.

#### 3.1.5.1 Main Scenario

##### 3.1.5.1.1 Show Sales Panic Buttons at the Right Edge

###### 3.1.5.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_PanicButtons_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_PanicButtons_UC_001_SQ_001<br>
**Description:** The session is in PRECHECK, the session type is sales and the device is in landscape. When the session enters LIVE, PanicController loads the sales set once and the pane shows the three buttons "Phòng vắng", "Khách chê đắt" and "Giữ chân người mới" fixed at the right edge within 1 second. Trigger: System

| Step | LiveScreen | PanicPanel | LiveViewModel | PanicPresenter | LiveEngine | LiveStateHolder | PanicController | SessionRepository | EntitlementRepository | PanicTemplateRepository | PanicTemplateDao | AuthRepository | AppDispatchers | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Device in landscape | No buttons displayed | — | — | Session in PRECHECK | Phase PRECHECK | No buttons loaded, no phase collector yet | Session type sales | Plan Free | Three system templates of the set sales, no custom row | — | — | — | Plan and owner id loaded |
| 1. The session enters LIVE and the buttons are loaded | 1. Collect LiveUiState<br>2. Read the screen orientation<br>3. Invoke the pane Composable with the new state, the orientation and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: PanicPanel.render* | Draw three buttons stacked at the right edge in the order of the set, each at least 64 dp x 64 dp, on #000000 and outside the scrolling teleprompter<br>*Interface: PanicPanel.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new panic field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: PanicPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the buttons<br>2. Map the buttons to their labels in the order of the set<br>3. Publish the new PanicUiState with the three buttons and no popup<br>*Incoming Interface: PanicController.buttons*<br>*Outgoing Interface: PanicPresenter.state* | 1. Move the session to LIVE, arm the Guardian, start the teleprompter and the clock<br>2. Publish the phase LIVE<br>*Outgoing Interface: LiveStateWriter.publish* | 1. Receive the phase LIVE<br>2. Pass it to the collector of PanicController<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | 1. Receive the phase<br>2. Decide to load the buttons<br>3. Wait for the start gate<br>4. Read the session type<br>5. Read the plan<br>6. Read the templates of the set<br>7. Choose the text of each button<br>8. Emit the buttons<br>*Incoming Interface: LiveStateReader.state*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: PanicTemplateRepository.templatesFor*<br>*Outgoing Interface: PanicController.buttons* | Return the SessionConfig<br>*Interface: SessionRepository.config* | Return the Entitlement<br>*Interface: EntitlementRepository.current* | 1. Return the templates<br>2. Read the owner id<br>3. Request the IO dispatcher<br>4. Read the rows of the set<br>*Incoming Interface: PanicTemplateRepository.templatesFor*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: PanicTemplateDao.forSet* | Return the rows<br>*Interface: PanicTemplateDao.forSet* | Return the owner id<br>*Interface: AuthRepository.ownerId* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | Return when the owner id and the plan are loaded<br>*Interface: AppStartGate.await* |
| → Output State | — | Three buttons stacked at the right edge in the order of the set on #000000, each at least 64 dp x 64 dp | — | — | Session LIVE | Phase LIVE | Three buttons of the set sales loaded in memory | — | — | — | — | — | — | — |

###### 3.1.5.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PanicButtons_UC_001_SQ_001

#### Sequence: LD_PanicButtons_UC_001_SQ_001 — Show the sales panic buttons at the right edge when the session enters LIVE   (Scenario: LD_PanicButtons_UC_001_SC_MAIN_001)
Participants: P1=System · P2=LiveScreen · P3=PanicPanel · P4=LiveViewModel · P5=PanicPresenter · P6=LiveEngine · P7=LiveStateHolder · P8=PanicController · P9=SessionRepository · P10=EntitlementRepository · P11=PanicTemplateRepository · P12=PanicTemplateDao · P13=AuthRepository · P14=AppDispatchers · P15=AppStartGate
Input States: LiveScreen = Device in landscape; PanicPanel = No buttons displayed; LiveEngine = Session in PRECHECK; LiveStateHolder = Phase PRECHECK; EntitlementRepository = Plan Free; AppStartGate = Plan and owner id loaded; PanicController = No buttons loaded, no phase collector yet (S10 opens in row 2); SessionRepository = Session type sales; PanicTemplateRepository = Three system templates of the set sales, no custom row
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | the session goes from PRECHECK to LIVE: the Guardian is armed, the teleprompter and the clock are started, then the phase LIVE is published | — | async |  | Trigger: System, transition owned by F10 (A-SP-54) |
| 1.1 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | phase LIVE, LiveEngine is the only writer (A-SP-48) |
| 2 | — | — | — | — | — | ref [LD_LiveDirectorClock_INIT_SQ_001] | Step 1 only: S10 opens as the last step of the start (A-SP-54); PanicPresenter attaches and PanicController registers its phase collector |
| 3 | System | LiveStateHolder | the collector of PanicController receives the current phase LIVE | — | async |  | Trigger: System, thread=Dispatchers.Default, the StateFlow gives the current value at once (A-F09-113) |
| 3.1 | LiveStateHolder | PanicController | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default (collector registered in INIT, A-F09-113, A-SP-48), phase LIVE of a session whose buttons are not loaded; the current value reaches the collector at once |
| 3.1.1 | PanicController | PanicController | the phase is LIVE and no buttons are loaded for this session, so load them once (internal) | — | self | alt [the phase is LIVE and no buttons are loaded] | A-F09-113 |
| 3.1.1.1 | PanicController | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend call: returns at once when the owner id and the plan are loaded, otherwise after at most 2 s, before the plan is read (A-SP-51, A-F09-207) |
| 3.1.1.2 | PanicController | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | main-safe suspend call: sales gives the set sales (A-F09-114) |
| 3.1.1.3 | PanicController | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | current value of the StateFlow: plan Free, so only the system templates are used |
| 3.1.1.4 | PanicController | PanicTemplateRepository | PanicTemplateRepository.templatesFor(sessionType) | SessionType → List<PanicTemplate> | sync |  | main-safe suspend call, thread=Dispatchers.IO inside: the three system templates of the set sales and no custom row of the owner |
| 3.1.1.4.1 | PanicTemplateRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id of the custom rows (guest or user id) |
| 3.1.1.4.2 | PanicTemplateRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the read |
| 3.1.1.4.3 | PanicTemplateRepository | PanicTemplateDao | PanicTemplateDao.forSet(setCode, ownerId) | String, String → List<PanicTemplateEntity> | sync |  | thread=Dispatchers.IO, the system rows and the rows of the owner for the set sales |
| 3.1.1.5 | PanicController | PanicController | take the system template for each of the three buttons because the plan is Free (internal) | — | self |  | A-F09-115, Output: PanicController = three buttons with the system texts |
| 3.1.1.6 | PanicController | PanicPresenter | PanicController.buttons() | — → List<PanicButton> | async |  | thread=Main (collector registered in INIT), three PanicButton items: empty_room, price_objection and retain_newcomer with the system texts, isCustom false |
| 3.1.1.6.1 | PanicPresenter | PanicPresenter | reduce the buttons into PanicUiState: three buttons labeled "Phòng vắng", "Khách chê đắt" and "Giữ chân người mới", no popup (internal) | — | self |  | thread=Main |
| 3.1.1.6.1.1 | PanicPresenter | LiveViewModel | PanicPresenter.state() | — → PanicUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1.6.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new panic pane state (internal) | — | self |  | thread=Main |
| 3.1.1.6.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1.6.1.1.2.1 | LiveScreen | LiveScreen | read the window orientation LANDSCAPE from the Compose configuration (internal) | — | self |  | thread=Main, A-F09-118, A-F09-126 |
| 3.1.1.6.1.1.2.2 | LiveScreen | PanicPanel | PanicPanel.render(state, orientation, onEvent) | PanicUiState, ScreenOrientation, PanicEventHandler → Unit | sync |  | thread=Main, orientation LANDSCAPE, three buttons within 1 s after LIVE; Output: PanicPanel = three sales buttons drawn at the right edge |
| 3.1.1.7 | — | — | — | — | — | end |  |

#### 3.1.5.2 Alternate Scenario

##### 3.1.5.2.1 Show Sharing Panic Buttons

###### 3.1.5.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_PanicButtons_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_PanicButtons_UC_001_SQ_002<br>
**Description:** The session type is review and the device is in landscape. When the session enters LIVE, PanicController loads the sharing set and the pane shows the three buttons "Phòng vắng", "Câu hỏi khó" and "Chuyển chủ đề" fixed at the right edge within 1 second. Trigger: System

| Step | LiveScreen | PanicPanel | LiveViewModel | PanicPresenter | LiveEngine | LiveStateHolder | PanicController | SessionRepository | EntitlementRepository | PanicTemplateRepository | PanicTemplateDao | AuthRepository | AppDispatchers | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Device in landscape | No buttons displayed | — | — | Session in PRECHECK | Phase PRECHECK | No buttons loaded, no phase collector yet | Session type review | Plan Free | Three system templates of the set share, no custom row | — | — | — | Plan and owner id loaded |
| 1. The session enters LIVE and the buttons are loaded | 1. Collect LiveUiState<br>2. Read the screen orientation<br>3. Invoke the pane Composable with the new state, the orientation and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: PanicPanel.render* | Draw three buttons stacked at the right edge in the order of the set, each at least 64 dp x 64 dp, on #000000<br>*Interface: PanicPanel.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new panic field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: PanicPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the buttons<br>2. Map the buttons to their labels in the order of the set<br>3. Publish the new PanicUiState with the three buttons of the sharing set and no popup<br>*Incoming Interface: PanicController.buttons*<br>*Outgoing Interface: PanicPresenter.state* | 1. Move the session to LIVE, arm the Guardian, start the teleprompter and the clock<br>2. Publish the phase LIVE<br>*Outgoing Interface: LiveStateWriter.publish* | 1. Receive the phase LIVE<br>2. Pass it to the collector of PanicController<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | 1. Receive the phase<br>2. Decide to load the buttons<br>3. Wait for the start gate<br>4. Read the session type<br>5. Read the plan<br>6. Read the templates of the set<br>7. Choose the text of each button<br>8. Emit the buttons<br>*Incoming Interface: LiveStateReader.state*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: PanicTemplateRepository.templatesFor*<br>*Outgoing Interface: PanicController.buttons* | Return the SessionConfig<br>*Interface: SessionRepository.config* | Return the Entitlement<br>*Interface: EntitlementRepository.current* | 1. Return the templates<br>2. Read the owner id<br>3. Request the IO dispatcher<br>4. Read the rows of the set<br>*Incoming Interface: PanicTemplateRepository.templatesFor*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: PanicTemplateDao.forSet* | Return the rows<br>*Interface: PanicTemplateDao.forSet* | Return the owner id<br>*Interface: AuthRepository.ownerId* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | Return when the owner id and the plan are loaded<br>*Interface: AppStartGate.await* |
| → Output State | — | Three buttons stacked at the right edge in the order of the set, each at least 64 dp x 64 dp | — | — | Session LIVE | Phase LIVE | Three buttons of the set share loaded in memory | — | — | — | — | — | — | — |

###### 3.1.5.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PanicButtons_UC_001_SQ_002

#### Sequence: LD_PanicButtons_UC_001_SQ_002 — Show the sharing panic buttons for a knowledge or review session   (Scenario: LD_PanicButtons_UC_001_SC_ALTERNATE_001)
Participants: P1=System · P2=LiveScreen · P3=PanicPanel · P4=LiveViewModel · P5=PanicPresenter · P6=LiveEngine · P7=LiveStateHolder · P8=PanicController · P9=SessionRepository · P10=EntitlementRepository · P11=PanicTemplateRepository · P12=PanicTemplateDao · P13=AuthRepository · P14=AppDispatchers · P15=AppStartGate
Input States: LiveScreen = Device in landscape; PanicPanel = No buttons displayed; LiveEngine = Session in PRECHECK; LiveStateHolder = Phase PRECHECK; EntitlementRepository = Plan Free; AppStartGate = Plan and owner id loaded; PanicController = No buttons loaded, no phase collector yet (S10 opens in row 2); SessionRepository = Session type review; PanicTemplateRepository = Three system templates of the set share, no custom row
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | the session goes from PRECHECK to LIVE: the Guardian is armed, the teleprompter and the clock are started, then the phase LIVE is published | — | async |  | Trigger: System, transition owned by F10 (A-SP-54) |
| 1.1 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | phase LIVE, LiveEngine is the only writer (A-SP-48) |
| 2 | — | — | — | — | — | ref [LD_LiveDirectorClock_INIT_SQ_001] | Step 1 only: S10 opens as the last step of the start (A-SP-54); PanicPresenter attaches and PanicController registers its phase collector |
| 3 | System | LiveStateHolder | the collector of PanicController receives the current phase LIVE | — | async |  | Trigger: System, thread=Dispatchers.Default, the StateFlow gives the current value at once (A-F09-113) |
| 3.1 | LiveStateHolder | PanicController | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default (collector registered in INIT, A-F09-113, A-SP-48), phase LIVE of a session whose buttons are not loaded; the current value reaches the collector at once |
| 3.1.1 | PanicController | PanicController | the phase is LIVE and no buttons are loaded for this session, so load them once (internal) | — | self | alt [the phase is LIVE and no buttons are loaded] | A-F09-113 |
| 3.1.1.1 | PanicController | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend call: returns at once when the owner id and the plan are loaded, otherwise after at most 2 s, before the plan is read (A-SP-51, A-F09-207) |
| 3.1.1.2 | PanicController | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | main-safe suspend call: review gives the set share (the set of the knowledge and the review types) (A-F09-114) |
| 3.1.1.3 | PanicController | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | current value of the StateFlow: plan Free, so only the system templates are used |
| 3.1.1.4 | PanicController | PanicTemplateRepository | PanicTemplateRepository.templatesFor(sessionType) | SessionType → List<PanicTemplate> | sync |  | main-safe suspend call, thread=Dispatchers.IO inside: the three system templates of the set share and no custom row of the owner |
| 3.1.1.4.1 | PanicTemplateRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id of the custom rows (guest or user id) |
| 3.1.1.4.2 | PanicTemplateRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the read |
| 3.1.1.4.3 | PanicTemplateRepository | PanicTemplateDao | PanicTemplateDao.forSet(setCode, ownerId) | String, String → List<PanicTemplateEntity> | sync |  | thread=Dispatchers.IO, the system rows and the rows of the owner for the set share (the set of the knowledge and the review types) |
| 3.1.1.5 | PanicController | PanicController | take the system template for each of the three buttons because the plan is Free (internal) | — | self |  | A-F09-115, Output: PanicController = three buttons with the system texts |
| 3.1.1.6 | PanicController | PanicPresenter | PanicController.buttons() | — → List<PanicButton> | async |  | thread=Main (collector registered in INIT), three PanicButton items: empty_room, hard_question and change_topic with the system texts, isCustom false |
| 3.1.1.6.1 | PanicPresenter | PanicPresenter | reduce the buttons into PanicUiState: three buttons labeled "Phòng vắng", "Câu hỏi khó" and "Chuyển chủ đề", no popup (internal) | — | self |  | thread=Main |
| 3.1.1.6.1.1 | PanicPresenter | LiveViewModel | PanicPresenter.state() | — → PanicUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1.6.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new panic pane state (internal) | — | self |  | thread=Main |
| 3.1.1.6.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1.6.1.1.2.1 | LiveScreen | LiveScreen | read the window orientation LANDSCAPE from the Compose configuration (internal) | — | self |  | thread=Main, A-F09-118, A-F09-126 |
| 3.1.1.6.1.1.2.2 | LiveScreen | PanicPanel | PanicPanel.render(state, orientation, onEvent) | PanicUiState, ScreenOrientation, PanicEventHandler → Unit | sync |  | thread=Main, orientation LANDSCAPE, three buttons within 1 s after LIVE |
| 3.1.1.7 | — | — | — | — | — | end |  |

##### 3.1.5.2.2 Move Panic Buttons to the Bottom Edge in Portrait

###### 3.1.5.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_PanicButtons_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_PanicButtons_UC_001_SQ_003<br>
**Description:** The session is LIVE with the sales buttons at the right edge in landscape. When the orientation changes to portrait, LiveScreen passes the new orientation to PanicPanel with the same state, and the three buttons move to the bottom edge within 1 second with the same labels and order. Trigger: System

| Step | LiveScreen | PanicPanel |
| --- | --- | --- |
| Input State | S10 in landscape | Three buttons at the right edge |
| 1. The orientation changes to portrait | 1. Receive the new window configuration<br>2. Read the orientation<br>3. Invoke the pane Composable with the same state and the new orientation<br>*Interface: PanicPanel.render* | Draw three buttons in a row at the bottom edge in the order of the set, each at least 64 dp x 64 dp<br>*Interface: PanicPanel.render* |
| → Output State | S10 in portrait, same PanicUiState | Three buttons in a row at the bottom edge, same labels and order, each at least 64 dp x 64 dp |

###### 3.1.5.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_PanicButtons_UC_001_SQ_003

#### Sequence: LD_PanicButtons_UC_001_SQ_003 — Move the panic buttons to the bottom edge when the screen turns to portrait   (Scenario: LD_PanicButtons_UC_001_SC_ALTERNATE_002)
Participants: P1=System · P2=LiveScreen · P3=PanicPanel
Input States: LiveScreen = S10 in landscape; PanicPanel = Three buttons at the right edge
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_PanicButtons_UC_001_SQ_001] | Steps 1 to 4: start of the session, S10 opens, the three sales buttons are loaded and drawn at the right edge (A-F09-214) |
| 2 | System | LiveScreen | the screen orientation changes to portrait | — | async |  | Trigger: System, thread=Main, the window configuration changes |
| 2.1 | LiveScreen | LiveScreen | read the window orientation PORTRAIT from the Compose configuration and recompose with the unchanged PanicUiState (internal) | — | self |  | thread=Main, A-F09-118, A-F09-126, Output: LiveScreen = orientation PORTRAIT, no call to PanicController |
| 2.2 | LiveScreen | PanicPanel | PanicPanel.render(state, orientation, onEvent) | PanicUiState, ScreenOrientation, PanicEventHandler → Unit | sync |  | thread=Main, orientation PORTRAIT within 1 s after the change, the buttons keep their labels, order and 64 dp touch area |

#### 3.1.5.3 Edge Scenario

*None defined.*

#### 3.1.5.4 Exception Scenario

*None defined.*

---

### 3.1.6 PanicButtons – Use a Panic Button

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_PanicButtons_UC_002<br>
**Description:** The SW shall open a popup with the text of the pressed panic button, using the system template or, for the Pro plan, the custom text that has passed the precheck, without moving the teleprompter position.

#### 3.1.6.1 Main Scenario

##### 3.1.6.1.1 Open Panic Popup with the System Template

###### 3.1.6.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_PanicButtons_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_PanicButtons_UC_002_SQ_001<br>
**Description:** The session is LIVE, the type is sales and no custom text is stored for "Phòng vắng". The user taps the button; the popup shows the system template text within 300 ms, the teleprompter is told that the popup is open and keeps its sentence, and the clock keeps running. Closing the popup follows to show the paired call. Trigger: Touch The steps after the Output State of the SRS scenario are illustrative and only show that the behavior stays correct afterwards (A-F09-210).

| Step | LiveScreen | ClockBar | PanicPanel | LiveViewModel | ClockPresenter | PanicPresenter | DirectorClock | MilestoneSchedule | PanicController | TeleprompterEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | Three buttons displayed, no popup | — | — | — | Running, elapsed 124 s | — | Three buttons loaded, popup closed | Following at sentence 5 | — |
| 1. Tap the button "Phòng vắng" | 1. Collect LiveUiState<br>2. Read the screen orientation<br>3. Invoke the pane Composable with the new state, the orientation and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: PanicPanel.render* | — | 1. Receive the tap<br>2. Send the open event to the presenter<br>3. Draw the popup with the system template text, 0 characters different from the stored text, and the close control<br>*Incoming Interface: PanicPanel.render*<br>*Outgoing Interface: PanicPresenter.onEvent* | 1. Collect the pane state<br>2. Compose LiveUiState with the new panic field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: PanicPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | — | 1. Receive the event<br>2. Open the popup of the button empty_room<br>3. Receive the popup state<br>4. Find the text of the button and set the popup<br>5. Publish the new PanicUiState with the popup of "Phòng vắng"<br>*Incoming Interface: PanicPresenter.onEvent*<br>*Incoming Interface: PanicController.popup*<br>*Outgoing Interface: PanicController.open*<br>*Outgoing Interface: PanicPresenter.state* | — | — | 1. Receive the open<br>2. Decide to open the popup<br>3. Tell the teleprompter that the popup opened<br>4. Emit the popup state<br>*Incoming Interface: PanicController.open*<br>*Outgoing Interface: TeleprompterEngine.holdForPopup*<br>*Outgoing Interface: PanicController.popup* | Queue the popup event<br>*Interface: TeleprompterEngine.holdForPopup* | — |
| 2. The clock keeps running behind the popup | 1. Collect LiveUiState<br>2. Invoke the pane Composable with the new state and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: ClockBar.render* | Draw elapsed 02:05 and remaining 57:55<br>*Interface: ClockBar.render* | — | 1. Collect the pane state<br>2. Compose LiveUiState with the new clock field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: ClockPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the clock state<br>2. Format elapsed 02:05 and remaining 57:55<br>3. Publish the new ClockUiState with 02:05 and 57:55<br>*Incoming Interface: DirectorClock.state*<br>*Outgoing Interface: ClockPresenter.state* | — | 1. Take the tick from the loop queue<br>2. Read the monotonic time<br>3. Ask which milestones are due up to 125 s<br>4. Find the next milestone to show<br>5. Emit the ClockState with elapsed 125 s and the next milestone<br>*Interface: TimeSource.elapsedNanos*<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter*<br>*Interface: DirectorClock.state* | 1. Return no milestone and no signal<br>2. Return NextMilestone at 600 s<br>*Interface: MilestoneSchedule.due*<br>*Interface: MilestoneSchedule.nextAfter* | — | — | Return the time<br>*Interface: TimeSource.elapsedNanos* |
| 3. Close the popup | 1. Collect LiveUiState<br>2. Read the screen orientation<br>3. Invoke the pane Composable with the new state, the orientation and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: PanicPanel.render* | — | 1. Receive the tap<br>2. Send the close event to the presenter<br>3. Draw the buttons without the popup<br>*Incoming Interface: PanicPanel.render*<br>*Outgoing Interface: PanicPresenter.onEvent* | 1. Collect the pane state<br>2. Compose LiveUiState with the new panic field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: PanicPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | — | 1. Receive the event<br>2. Close the popup<br>3. Receive the popup state<br>4. Remove the popup from the pane state<br>5. Publish the new PanicUiState without a popup<br>*Incoming Interface: PanicPresenter.onEvent*<br>*Incoming Interface: PanicController.popup*<br>*Outgoing Interface: PanicController.close*<br>*Outgoing Interface: PanicPresenter.state* | — | — | 1. Receive the close<br>2. Decide to close the popup<br>3. Tell the teleprompter that the popup closed<br>4. Emit the popup state<br>*Incoming Interface: PanicController.close*<br>*Outgoing Interface: TeleprompterEngine.holdForPopup*<br>*Outgoing Interface: PanicController.popup* | Queue the popup event<br>*Interface: TeleprompterEngine.holdForPopup* | — |
| → Output State | — | Elapsed 02:05, remaining 57:55 shown while the popup is displayed | Popup with the system template text of "Phòng vắng", then closed | — | — | — | — | — | Popup opened and closed in memory, holdForPopup called twice | Position held at sentence 5 while the popup is open | — |

###### 3.1.6.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PanicButtons_UC_002_SQ_001

#### Sequence: LD_PanicButtons_UC_002_SQ_001 — Open the panic popup with the system template   (Scenario: LD_PanicButtons_UC_002_SC_MAIN_001)
Participants: P1=User · P2=System · P3=LiveScreen · P4=ClockBar · P5=PanicPanel · P6=LiveViewModel · P7=ClockPresenter · P8=PanicPresenter · P9=DirectorClock · P10=MilestoneSchedule · P11=PanicController · P12=TeleprompterEngine · P13=TimeSource
Input States: PanicPanel = Three buttons displayed, no popup; DirectorClock = Running, elapsed 124 s; PanicController = Three buttons loaded, popup closed; TeleprompterEngine = Following at sentence 5
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DirectorClock_UC_001_SQ_001] | Steps 1 to 3 only: start, LIVE, S10 opens, first frame; parameters: planned duration 3,600 s, first milestone after 125 s (A-F09-214) |
| 2 | — | — | — | — | — | ref [LD_PanicButtons_UC_001_SQ_001] | Step 3 only: the three sales buttons are loaded when the collector receives the phase LIVE; Output: the pane draws the three buttons at the right edge (A-F09-214) |
| 3 | System | DirectorClock | 124 one-second ticks pass, no milestone is due (elapsed 124 s) | — | async |  | Trigger: System, thread=Dispatchers.Default, ticks 1 to 124 (A-F09-214) |
| 4 | User | PanicPanel | tap the button "Phòng vắng" | — | async |  | Trigger: Touch, thread=Main, the 300 ms budget of the popup starts at the tap |
| 4.1 | PanicPanel | PanicPresenter | PanicPresenter.onEvent(event) | PanicUiEvent → Unit | sync |  | PanicUiEvent.OpenButton(empty_room), sent through the handler that LiveViewModel binds (A-F09-101) |
| 4.1.1 | PanicPresenter | PanicController | PanicController.open(buttonCode) | String → Unit | sync |  | main-safe: memory only, no I/O (A-F09-117) |
| 4.1.1.1 | PanicController | PanicController | find the button empty_room in the loaded buttons while the popup is closed, so open it (internal) | — | self | alt [the code is known and the popup is closed] | A-F09-116; the lookup of the code and the opening of the popup are one atomic update of PanicState, so a tap after ENDED finds no button and does nothing (A-F09-204) |
| 4.1.1.1.1 | PanicController | TeleprompterEngine | TeleprompterEngine.holdForPopup(open) | Boolean → Unit | sync |  | argument open = true, main-safe: the event is queued and the call returns at once (A-F09-116) |
| 4.1.1.1.2 | PanicController | PanicPresenter | PanicController.popup() | — → PanicPopupState | async |  | thread=Main (collector registered in INIT), open = true for the button empty_room |
| 4.1.1.1.2.1 | PanicPresenter | PanicPresenter | reduce the popup state and the loaded buttons into PanicUiState: the popup with the label and the system text of the button "Phòng vắng" (internal) | — | self |  | thread=Main |
| 4.1.1.1.2.1.1 | PanicPresenter | LiveViewModel | PanicPresenter.state() | — → PanicUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1.1.2.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new panic pane state (internal) | — | self |  | thread=Main |
| 4.1.1.1.2.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1.1.2.1.1.2.1 | LiveScreen | LiveScreen | read the window orientation LANDSCAPE from the Compose configuration (internal) | — | self |  | thread=Main, A-F09-118, A-F09-126 |
| 4.1.1.1.2.1.1.2.2 | LiveScreen | PanicPanel | PanicPanel.render(state, orientation, onEvent) | PanicUiState, ScreenOrientation, PanicEventHandler → Unit | sync |  | thread=Main, orientation LANDSCAPE, popup within 300 ms after the tap, text equal to the stored system template; Output: PanicPanel = popup of "Phòng vắng" displayed |
| 4.1.1.1.3 | — | — | — | — | — | end |  |
| 5 | System | DirectorClock | the tick of second 125 while the popup is displayed | — | async |  | Trigger: System, thread=Dispatchers.Default, the one-second tick of the loop (A-F09-104) |
| 5.1 | DirectorClock | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic now: elapsed = (now minus the base) / 1,000,000,000 = 125 s, no drift (A-F09-104) |
| 5.2 | DirectorClock | MilestoneSchedule | MilestoneSchedule.due(plan, afterSec, uptoSec) | MilestonePlan, Int, Int → DueMilestones | sync |  | thread=Dispatchers.Default, pure: the range (124, 125] s, no milestone is due |
| 5.3 | DirectorClock | MilestoneSchedule | MilestoneSchedule.nextAfter(plan, elapsedSec) | MilestonePlan, Int → NextMilestone? | sync |  | pure: the next milestone with a banner after 125 s |
| 5.4 | DirectorClock | ClockPresenter | DirectorClock.state() | — → ClockState | async |  | thread=Main (collector registered in INIT), elapsed 125 s of 3600 s, next 10:00 |
| 5.4.1 | ClockPresenter | ClockPresenter | reduce ClockState into ClockUiState: elapsed 02:05, remaining 57:55 (internal) | — | self |  | thread=Main |
| 5.4.1.1 | ClockPresenter | LiveViewModel | ClockPresenter.state() | — → ClockUiState | async |  | thread=Main, StateFlow emission |
| 5.4.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new clock pane state (internal) | — | self |  | thread=Main |
| 5.4.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 5.4.1.1.2.1 | LiveScreen | ClockBar | ClockBar.render(state, onEvent) | ClockUiState, ClockEventHandler → Unit | sync |  | thread=Main, the clock row keeps changing every second while the popup is displayed |
| 6 | User | PanicPanel | tap the close control of the popup | — | async |  | Trigger: Touch, thread=Main, the 300 ms budget starts at the tap; this step goes beyond the SRS Output State and is illustrative (A-F09-210) |
| 6.1 | PanicPanel | PanicPresenter | PanicPresenter.onEvent(event) | PanicUiEvent → Unit | sync |  | PanicUiEvent.ClosePopup, sent through the handler that LiveViewModel binds (A-F09-101) |
| 6.1.1 | PanicPresenter | PanicController | PanicController.close() | — → Unit | sync |  | main-safe: memory only, no I/O (A-F09-117) |
| 6.1.1.1 | PanicController | PanicController | the popup is open, so close it (internal) | — | self | alt [the popup is open] | A-F09-116 |
| 6.1.1.1.1 | PanicController | TeleprompterEngine | TeleprompterEngine.holdForPopup(open) | Boolean → Unit | sync |  | argument open = false, main-safe: the event is queued and the call returns at once (A-F09-116) |
| 6.1.1.1.2 | PanicController | PanicPresenter | PanicController.popup() | — → PanicPopupState | async |  | thread=Main (collector registered in INIT), open = false |
| 6.1.1.1.2.1 | PanicPresenter | PanicPresenter | reduce the closed popup state into PanicUiState: no popup (internal) | — | self |  | thread=Main |
| 6.1.1.1.2.1.1 | PanicPresenter | LiveViewModel | PanicPresenter.state() | — → PanicUiState | async |  | thread=Main, StateFlow emission |
| 6.1.1.1.2.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new panic pane state (internal) | — | self |  | thread=Main |
| 6.1.1.1.2.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 6.1.1.1.2.1.1.2.1 | LiveScreen | LiveScreen | read the window orientation LANDSCAPE from the Compose configuration (internal) | — | self |  | thread=Main, A-F09-118, A-F09-126 |
| 6.1.1.1.2.1.1.2.2 | LiveScreen | PanicPanel | PanicPanel.render(state, orientation, onEvent) | PanicUiState, ScreenOrientation, PanicEventHandler → Unit | sync |  | thread=Main, orientation LANDSCAPE, popup closed within 300 ms after the tap, the return to the sentence is done by the teleprompter (F07) |
| 6.1.1.1.3 | — | — | — | — | — | end |  |

#### 3.1.6.2 Alternate Scenario

##### 3.1.6.2.1 Open Panic Popup with the Pro Custom Text

###### 3.1.6.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_PanicButtons_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_PanicButtons_UC_002_SQ_002<br>
**Description:** The user has the Pro plan and a custom text with the precheck status passed is stored for "Phòng vắng". When the session enters LIVE the controller loads the custom text for that button; the tap opens the popup with the custom text within 300 ms and the system template is not displayed. Trigger: Touch

| Step | LiveScreen | PanicPanel | LiveViewModel | PanicPresenter | LiveEngine | LiveStateHolder | PanicController | TeleprompterEngine | SessionRepository | EntitlementRepository | PanicTemplateRepository | PanicTemplateDao | AuthRepository | AppDispatchers | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | No buttons displayed | — | — | Session in PRECHECK, entering LIVE (the SRS Given holds after step 1) | Phase PRECHECK | No buttons loaded, no phase collector yet | Following the voice | — | Plan Pro | System templates and one custom row of the owner for empty_room with status PASSED | — | — | — | Plan and owner id loaded |
| 1. The session enters LIVE with the Pro buttons | 1. Collect LiveUiState<br>2. Read the screen orientation<br>3. Invoke the pane Composable with the new state, the orientation and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: PanicPanel.render* | Draw three buttons at the right edge, each at least 64 dp x 64 dp<br>*Interface: PanicPanel.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new panic field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: PanicPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the buttons<br>2. Map the buttons to their labels<br>3. Publish the new PanicUiState with the three buttons and no popup<br>*Incoming Interface: PanicController.buttons*<br>*Outgoing Interface: PanicPresenter.state* | 1. Move the session to LIVE, arm the Guardian, start the teleprompter and the clock<br>2. Publish the phase LIVE<br>*Outgoing Interface: LiveStateWriter.publish* | 1. Receive the phase LIVE<br>2. Pass it to the collector of PanicController<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | 1. Receive the phase<br>2. Decide to load the buttons<br>3. Wait for the start gate<br>4. Read the session type<br>5. Read the plan<br>6. Read the templates of the set<br>7. Choose the text of each button<br>8. Emit the buttons<br>*Incoming Interface: LiveStateReader.state*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: PanicTemplateRepository.templatesFor*<br>*Outgoing Interface: PanicController.buttons* | — | Return the SessionConfig<br>*Interface: SessionRepository.config* | Return the Entitlement<br>*Interface: EntitlementRepository.current* | 1. Return the templates<br>2. Read the owner id<br>3. Request the IO dispatcher<br>4. Read the rows of the set<br>*Incoming Interface: PanicTemplateRepository.templatesFor*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: PanicTemplateDao.forSet* | Return the rows<br>*Interface: PanicTemplateDao.forSet* | Return the owner id<br>*Interface: AuthRepository.ownerId* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | Return when the owner id and the plan are loaded<br>*Interface: AppStartGate.await* |
| 2. Tap the button "Phòng vắng" | 1. Collect LiveUiState<br>2. Read the screen orientation<br>3. Invoke the pane Composable with the new state, the orientation and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: PanicPanel.render* | 1. Receive the tap<br>2. Send the open event to the presenter<br>3. Draw the popup with the custom text, 0 characters different from the stored text, and the system template not displayed<br>*Incoming Interface: PanicPanel.render*<br>*Outgoing Interface: PanicPresenter.onEvent* | 1. Collect the pane state<br>2. Compose LiveUiState with the new panic field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: PanicPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the event<br>2. Open the popup of the button empty_room<br>3. Receive the popup state<br>4. Find the custom text of the button and set the popup<br>5. Publish the new PanicUiState with the popup of the custom text<br>*Incoming Interface: PanicPresenter.onEvent*<br>*Incoming Interface: PanicController.popup*<br>*Outgoing Interface: PanicController.open*<br>*Outgoing Interface: PanicPresenter.state* | — | — | 1. Receive the open<br>2. Decide to open the popup<br>3. Tell the teleprompter that the popup opened<br>4. Emit the popup state<br>*Incoming Interface: PanicController.open*<br>*Outgoing Interface: TeleprompterEngine.holdForPopup*<br>*Outgoing Interface: PanicController.popup* | Queue the popup event<br>*Interface: TeleprompterEngine.holdForPopup* | — | — | — | — | — | — | — |
| → Output State | — | Popup with the custom text of "Phòng vắng", the system template not displayed | — | — | Session LIVE | Phase LIVE | Button empty_room with the custom text, the other two with system texts, popup open | Position held at sentence 5 | — | — | — | — | — | — | — |

###### 3.1.6.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PanicButtons_UC_002_SQ_002

#### Sequence: LD_PanicButtons_UC_002_SQ_002 — Open the panic popup with the Pro custom text   (Scenario: LD_PanicButtons_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=System · P3=LiveScreen · P4=PanicPanel · P5=LiveViewModel · P6=PanicPresenter · P7=LiveEngine · P8=LiveStateHolder · P9=PanicController · P10=TeleprompterEngine · P11=SessionRepository · P12=EntitlementRepository · P13=PanicTemplateRepository · P14=PanicTemplateDao · P15=AuthRepository · P16=AppDispatchers · P17=AppStartGate
Input States: PanicPanel = No buttons displayed; LiveEngine = Session in PRECHECK, entering LIVE in row 1 (the SRS Given "session LIVE, S10 open, three buttons displayed" is reached by rows 1 to 3 and holds from row 4); LiveStateHolder = Phase PRECHECK; AppStartGate = Plan and owner id loaded; PanicController = No buttons loaded, no phase collector yet; TeleprompterEngine = Following the voice; EntitlementRepository = Plan Pro; PanicTemplateRepository = System templates and one custom row of the owner for empty_room with status PASSED
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | the session goes from PRECHECK to LIVE: the Guardian is armed, the teleprompter and the clock are started, then the phase LIVE is published | — | async |  | Trigger: System, transition owned by F10 (A-SP-54) |
| 1.1 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | phase LIVE, LiveEngine is the only writer (A-SP-48) |
| 2 | — | — | — | — | — | ref [LD_LiveDirectorClock_INIT_SQ_001] | Step 1 only: S10 opens as the last step of the start (A-SP-54); PanicPresenter attaches and PanicController registers its phase collector |
| 3 | System | LiveStateHolder | the collector of PanicController receives the current phase LIVE | — | async |  | Trigger: System, thread=Dispatchers.Default, the StateFlow gives the current value at once (A-F09-113) |
| 3.1 | LiveStateHolder | PanicController | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default (collector registered in INIT, A-F09-113, A-SP-48), phase LIVE of a session whose buttons are not loaded; the current value reaches the collector at once |
| 3.1.1 | PanicController | PanicController | the phase is LIVE and no buttons are loaded for this session, so load them once (internal) | — | self | alt [the phase is LIVE and no buttons are loaded] | A-F09-113 |
| 3.1.1.1 | PanicController | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend call: returns at once when the owner id and the plan are loaded, otherwise after at most 2 s, before the plan is read (A-SP-51, A-F09-207) |
| 3.1.1.2 | PanicController | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | main-safe suspend call: sales gives the set sales (A-F09-114) |
| 3.1.1.3 | PanicController | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | current value of the StateFlow: plan Pro |
| 3.1.1.4 | PanicController | PanicTemplateRepository | PanicTemplateRepository.templatesFor(sessionType) | SessionType → List<PanicTemplate> | sync |  | main-safe suspend call, thread=Dispatchers.IO inside: the three system templates and one custom row of the owner for empty_room with the status PASSED |
| 3.1.1.4.1 | PanicTemplateRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id of the custom rows (guest or user id) |
| 3.1.1.4.2 | PanicTemplateRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the read |
| 3.1.1.4.3 | PanicTemplateRepository | PanicTemplateDao | PanicTemplateDao.forSet(setCode, ownerId) | String, String → List<PanicTemplateEntity> | sync |  | thread=Dispatchers.IO, the system rows and the rows of the owner for the set sales |
| 3.1.1.5 | PanicController | PanicController | use the custom text for empty_room because the plan is Pro and its status is PASSED, and the system text for the two other buttons (internal) | — | self |  | A-F09-115, Output: PanicController = empty_room with the custom text and two buttons with system texts |
| 3.1.1.6 | PanicController | PanicPresenter | PanicController.buttons() | — → List<PanicButton> | async |  | thread=Main (collector registered in INIT), three PanicButton items: empty_room with the custom text and isCustom true, the other two with the system texts |
| 3.1.1.6.1 | PanicPresenter | PanicPresenter | reduce the buttons into PanicUiState: three buttons with the same labels as the system set, no popup (internal) | — | self |  | thread=Main |
| 3.1.1.6.1.1 | PanicPresenter | LiveViewModel | PanicPresenter.state() | — → PanicUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1.6.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new panic pane state (internal) | — | self |  | thread=Main |
| 3.1.1.6.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1.6.1.1.2.1 | LiveScreen | LiveScreen | read the window orientation LANDSCAPE from the Compose configuration (internal) | — | self |  | thread=Main, A-F09-118, A-F09-126 |
| 3.1.1.6.1.1.2.2 | LiveScreen | PanicPanel | PanicPanel.render(state, orientation, onEvent) | PanicUiState, ScreenOrientation, PanicEventHandler → Unit | sync |  | thread=Main, orientation LANDSCAPE, the label and the order of the buttons do not change with a custom text |
| 3.1.1.7 | — | — | — | — | — | end |  |
| 4 | User | PanicPanel | tap the button "Phòng vắng" | — | async |  | Trigger: Touch, thread=Main, the 300 ms budget of the popup starts at the tap |
| 4.1 | PanicPanel | PanicPresenter | PanicPresenter.onEvent(event) | PanicUiEvent → Unit | sync |  | PanicUiEvent.OpenButton(empty_room), sent through the handler that LiveViewModel binds (A-F09-101) |
| 4.1.1 | PanicPresenter | PanicController | PanicController.open(buttonCode) | String → Unit | sync |  | main-safe: memory only, no I/O (A-F09-117) |
| 4.1.1.1 | PanicController | PanicController | find the button empty_room in the loaded buttons while the popup is closed, so open it (internal) | — | self | alt [the code is known and the popup is closed] | A-F09-116 |
| 4.1.1.1.1 | PanicController | TeleprompterEngine | TeleprompterEngine.holdForPopup(open) | Boolean → Unit | sync |  | argument open = true, main-safe: the event is queued and the call returns at once (A-F09-116) |
| 4.1.1.1.2 | PanicController | PanicPresenter | PanicController.popup() | — → PanicPopupState | async |  | thread=Main (collector registered in INIT), open = true for the button empty_room |
| 4.1.1.1.2.1 | PanicPresenter | PanicPresenter | reduce the popup state and the loaded buttons into PanicUiState: the popup with the custom text of the button "Phòng vắng" (internal) | — | self |  | thread=Main |
| 4.1.1.1.2.1.1 | PanicPresenter | LiveViewModel | PanicPresenter.state() | — → PanicUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1.1.2.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new panic pane state (internal) | — | self |  | thread=Main |
| 4.1.1.1.2.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1.1.2.1.1.2.1 | LiveScreen | LiveScreen | read the window orientation LANDSCAPE from the Compose configuration (internal) | — | self |  | thread=Main, A-F09-118, A-F09-126 |
| 4.1.1.1.2.1.1.2.2 | LiveScreen | PanicPanel | PanicPanel.render(state, orientation, onEvent) | PanicUiState, ScreenOrientation, PanicEventHandler → Unit | sync |  | thread=Main, orientation LANDSCAPE, popup within 300 ms after the tap, text equal to the stored custom text |
| 4.1.1.1.3 | — | — | — | — | — | end |  |

#### 3.1.6.3 Edge Scenario

*None defined.*

#### 3.1.6.4 Exception Scenario

##### 3.1.6.4.1 Use the System Template When the Custom Text Has Not Passed the Precheck

###### 3.1.6.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_PanicButtons_UC_002_SC_EXCEPTION_001<br>
**Sequence ID:** LD_PanicButtons_UC_002_SQ_003<br>
**Description:** The user has the Pro plan and a custom text with the precheck status not passed is stored for "Phòng vắng". The controller keeps the system template for that button when it loads; the tap opens the popup with the system template and no message about the custom text, within 300 ms. Trigger: Touch

| Step | LiveScreen | PanicPanel | LiveViewModel | PanicPresenter | LiveEngine | LiveStateHolder | PanicController | TeleprompterEngine | SessionRepository | EntitlementRepository | PanicTemplateRepository | PanicTemplateDao | AuthRepository | AppDispatchers | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | No buttons displayed | — | — | Session in PRECHECK, entering LIVE (the SRS Given holds after step 1) | Phase PRECHECK | No buttons loaded, no phase collector yet | Following the voice | — | Plan Pro | System templates and one custom row of the owner for empty_room with status NOT_PASSED | — | — | — | Plan and owner id loaded |
| 1. The session enters LIVE and the custom text is left out | 1. Collect LiveUiState<br>2. Read the screen orientation<br>3. Invoke the pane Composable with the new state, the orientation and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: PanicPanel.render* | Draw three buttons at the right edge, each at least 64 dp x 64 dp<br>*Interface: PanicPanel.render* | 1. Collect the pane state<br>2. Compose LiveUiState with the new panic field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: PanicPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the buttons<br>2. Map the buttons to their labels<br>3. Publish the new PanicUiState with the three buttons and no popup<br>*Incoming Interface: PanicController.buttons*<br>*Outgoing Interface: PanicPresenter.state* | 1. Move the session to LIVE, arm the Guardian, start the teleprompter and the clock<br>2. Publish the phase LIVE<br>*Outgoing Interface: LiveStateWriter.publish* | 1. Receive the phase LIVE<br>2. Pass it to the collector of PanicController<br>*Incoming Interface: LiveStateWriter.publish*<br>*Outgoing Interface: LiveStateReader.state* | 1. Receive the phase<br>2. Decide to load the buttons<br>3. Wait for the start gate<br>4. Read the session type<br>5. Read the plan<br>6. Read the templates of the set<br>7. Choose the text of each button<br>8. Emit the buttons<br>*Incoming Interface: LiveStateReader.state*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: PanicTemplateRepository.templatesFor*<br>*Outgoing Interface: PanicController.buttons* | — | Return the SessionConfig<br>*Interface: SessionRepository.config* | Return the Entitlement<br>*Interface: EntitlementRepository.current* | 1. Return the templates<br>2. Read the owner id<br>3. Request the IO dispatcher<br>4. Read the rows of the set<br>*Incoming Interface: PanicTemplateRepository.templatesFor*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: PanicTemplateDao.forSet* | Return the rows<br>*Interface: PanicTemplateDao.forSet* | Return the owner id<br>*Interface: AuthRepository.ownerId* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | Return when the owner id and the plan are loaded<br>*Interface: AppStartGate.await* |
| 2. Tap the button "Phòng vắng" | 1. Collect LiveUiState<br>2. Read the screen orientation<br>3. Invoke the pane Composable with the new state, the orientation and the handler<br>*Incoming Interface: LiveViewModel.uiState*<br>*Outgoing Interface: PanicPanel.render* | 1. Receive the tap<br>2. Send the open event to the presenter<br>3. Draw the popup with the system template text and no message about the custom text<br>*Incoming Interface: PanicPanel.render*<br>*Outgoing Interface: PanicPresenter.onEvent* | 1. Collect the pane state<br>2. Compose LiveUiState with the new panic field<br>3. Publish the composed LiveUiState<br>*Incoming Interface: PanicPresenter.state*<br>*Outgoing Interface: LiveViewModel.uiState* | 1. Receive the event<br>2. Open the popup of the button empty_room<br>3. Receive the popup state<br>4. Find the system text of the button and set the popup<br>5. Publish the new PanicUiState with the popup of the system text<br>*Incoming Interface: PanicPresenter.onEvent*<br>*Incoming Interface: PanicController.popup*<br>*Outgoing Interface: PanicController.open*<br>*Outgoing Interface: PanicPresenter.state* | — | — | 1. Receive the open<br>2. Decide to open the popup<br>3. Tell the teleprompter that the popup opened<br>4. Emit the popup state<br>*Incoming Interface: PanicController.open*<br>*Outgoing Interface: TeleprompterEngine.holdForPopup*<br>*Outgoing Interface: PanicController.popup* | Queue the popup event<br>*Interface: TeleprompterEngine.holdForPopup* | — | — | — | — | — | — | — |
| → Output State | — | Popup with the system template text, no message about the custom text | — | — | Session LIVE | Phase LIVE | All three buttons with system texts, popup open | Position held at sentence 5 | — | — | — | — | — | — | — |

###### 3.1.6.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PanicButtons_UC_002_SQ_003

#### Sequence: LD_PanicButtons_UC_002_SQ_003 — Use the system template when the custom text has not passed the precheck   (Scenario: LD_PanicButtons_UC_002_SC_EXCEPTION_001)
Participants: P1=User · P2=System · P3=LiveScreen · P4=PanicPanel · P5=LiveViewModel · P6=PanicPresenter · P7=LiveEngine · P8=LiveStateHolder · P9=PanicController · P10=TeleprompterEngine · P11=SessionRepository · P12=EntitlementRepository · P13=PanicTemplateRepository · P14=PanicTemplateDao · P15=AuthRepository · P16=AppDispatchers · P17=AppStartGate
Input States: PanicPanel = No buttons displayed; LiveEngine = Session in PRECHECK, entering LIVE in row 1 (the SRS Given "session LIVE, S10 open, three buttons displayed" is reached by rows 1 to 3 and holds from row 4); LiveStateHolder = Phase PRECHECK; AppStartGate = Plan and owner id loaded; PanicController = No buttons loaded, no phase collector yet; TeleprompterEngine = Following the voice; EntitlementRepository = Plan Pro; PanicTemplateRepository = System templates and one custom row of the owner for empty_room with status NOT_PASSED
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveEngine | the session goes from PRECHECK to LIVE: the Guardian is armed, the teleprompter and the clock are started, then the phase LIVE is published | — | async |  | Trigger: System, transition owned by F10 (A-SP-54) |
| 1.1 | LiveEngine | LiveStateHolder | LiveStateWriter.publish(state) | LiveSessionState → Unit | sync |  | phase LIVE, LiveEngine is the only writer (A-SP-48) |
| 2 | — | — | — | — | — | ref [LD_LiveDirectorClock_INIT_SQ_001] | Step 1 only: S10 opens as the last step of the start (A-SP-54); PanicPresenter attaches and PanicController registers its phase collector |
| 3 | System | LiveStateHolder | the collector of PanicController receives the current phase LIVE | — | async |  | Trigger: System, thread=Dispatchers.Default, the StateFlow gives the current value at once (A-F09-113) |
| 3.1 | LiveStateHolder | PanicController | LiveStateReader.state() | — → LiveSessionState | async |  | thread=Dispatchers.Default (collector registered in INIT, A-F09-113, A-SP-48), phase LIVE of a session whose buttons are not loaded; the current value reaches the collector at once |
| 3.1.1 | PanicController | PanicController | the phase is LIVE and no buttons are loaded for this session, so load them once (internal) | — | self | alt [the phase is LIVE and no buttons are loaded] | A-F09-113 |
| 3.1.1.1 | PanicController | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend call: returns at once when the owner id and the plan are loaded, otherwise after at most 2 s, before the plan is read (A-SP-51, A-F09-207) |
| 3.1.1.2 | PanicController | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | main-safe suspend call: sales gives the set sales (A-F09-114) |
| 3.1.1.3 | PanicController | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | current value of the StateFlow: plan Pro |
| 3.1.1.4 | PanicController | PanicTemplateRepository | PanicTemplateRepository.templatesFor(sessionType) | SessionType → List<PanicTemplate> | sync |  | main-safe suspend call, thread=Dispatchers.IO inside: the three system templates and one custom row of the owner for empty_room with the status NOT_PASSED |
| 3.1.1.4.1 | PanicTemplateRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id of the custom rows (guest or user id) |
| 3.1.1.4.2 | PanicTemplateRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the read |
| 3.1.1.4.3 | PanicTemplateRepository | PanicTemplateDao | PanicTemplateDao.forSet(setCode, ownerId) | String, String → List<PanicTemplateEntity> | sync |  | thread=Dispatchers.IO, the system rows and the rows of the owner for the set sales |
| 3.1.1.5 | PanicController | PanicController | find the status NOT_PASSED on the custom text of empty_room and use the system template for the three buttons, with no message and no new scan (internal) | — | self |  | A-F09-115, Output: PanicController = three buttons with the system texts, the custom text never reaches Live |
| 3.1.1.6 | PanicController | PanicPresenter | PanicController.buttons() | — → List<PanicButton> | async |  | thread=Main (collector registered in INIT), three PanicButton items with the system texts, isCustom false for all |
| 3.1.1.6.1 | PanicPresenter | PanicPresenter | reduce the buttons into PanicUiState: three buttons with the same labels as the system set, no popup (internal) | — | self |  | thread=Main |
| 3.1.1.6.1.1 | PanicPresenter | LiveViewModel | PanicPresenter.state() | — → PanicUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1.6.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new panic pane state (internal) | — | self |  | thread=Main |
| 3.1.1.6.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 3.1.1.6.1.1.2.1 | LiveScreen | LiveScreen | read the window orientation LANDSCAPE from the Compose configuration (internal) | — | self |  | thread=Main, A-F09-118, A-F09-126 |
| 3.1.1.6.1.1.2.2 | LiveScreen | PanicPanel | PanicPanel.render(state, orientation, onEvent) | PanicUiState, ScreenOrientation, PanicEventHandler → Unit | sync |  | thread=Main, orientation LANDSCAPE, no message about the custom text |
| 3.1.1.7 | — | — | — | — | — | end |  |
| 4 | User | PanicPanel | tap the button "Phòng vắng" | — | async |  | Trigger: Touch, thread=Main, the 300 ms budget of the popup starts at the tap |
| 4.1 | PanicPanel | PanicPresenter | PanicPresenter.onEvent(event) | PanicUiEvent → Unit | sync |  | PanicUiEvent.OpenButton(empty_room), sent through the handler that LiveViewModel binds (A-F09-101) |
| 4.1.1 | PanicPresenter | PanicController | PanicController.open(buttonCode) | String → Unit | sync |  | main-safe: memory only, no I/O (A-F09-117) |
| 4.1.1.1 | PanicController | PanicController | find the button empty_room in the loaded buttons while the popup is closed, so open it (internal) | — | self | alt [the code is known and the popup is closed] | A-F09-116 |
| 4.1.1.1.1 | PanicController | TeleprompterEngine | TeleprompterEngine.holdForPopup(open) | Boolean → Unit | sync |  | argument open = true, main-safe: the event is queued and the call returns at once (A-F09-116) |
| 4.1.1.1.2 | PanicController | PanicPresenter | PanicController.popup() | — → PanicPopupState | async |  | thread=Main (collector registered in INIT), open = true for the button empty_room |
| 4.1.1.1.2.1 | PanicPresenter | PanicPresenter | reduce the popup state and the loaded buttons into PanicUiState: the popup with the system text of the button "Phòng vắng" (internal) | — | self |  | thread=Main |
| 4.1.1.1.2.1.1 | PanicPresenter | LiveViewModel | PanicPresenter.state() | — → PanicUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1.1.2.1.1.1 | LiveViewModel | LiveViewModel | compose LiveUiState with the new panic pane state (internal) | — | self |  | thread=Main |
| 4.1.1.1.2.1.1.2 | LiveViewModel | LiveScreen | LiveViewModel.uiState() | — → LiveUiState | async |  | thread=Main, StateFlow emission |
| 4.1.1.1.2.1.1.2.1 | LiveScreen | LiveScreen | read the window orientation LANDSCAPE from the Compose configuration (internal) | — | self |  | thread=Main, A-F09-118, A-F09-126 |
| 4.1.1.1.2.1.1.2.2 | LiveScreen | PanicPanel | PanicPanel.render(state, orientation, onEvent) | PanicUiState, ScreenOrientation, PanicEventHandler → Unit | sync |  | thread=Main, orientation LANDSCAPE, popup within 300 ms after the tap, 0 displays of the custom text |
| 4.1.1.1.3 | — | — | — | — | — | end |  |

---

### 3.1.7 PanicButtons – Compose Custom Panic Text

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_PanicButtons_UC_003<br>
**Description:** The SW shall let a Pro user compose a custom text for each panic button, shall run the precheck on the text and shall store its precheck status, and shall not allow the Free plan to compose custom text.

#### 3.1.7.1 Main Scenario

##### 3.1.7.1.1 Save Custom Panic Text That Passes the Precheck

###### 3.1.7.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_PanicButtons_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_PanicButtons_UC_003_SQ_001<br>
**Description:** A Pro user types a text for the button "Phòng vắng" in the panic editor of S07 and saves it. The composer scans the text with the precheck, finds no severity 3 term and stores one custom record with the status passed, which the editor shows. Trigger: Touch

| Step | PanicEditorPane | PanicEditorViewModel | PanicTextComposer | PreCheckService | SessionRepository | EntitlementRepository | PanicTemplateRepository | PanicTemplateDao | AuthRepository | SyncEngine | TimeSource | AppDispatchers | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Editor displayed for the session type sales, three fields editable | Attached, state editable | — | — | Session in DRAFT, session type sales | Plan Pro | No custom row for empty_room | — | — | — | — | — | Plan and owner id loaded |
| 1. Save the typed text | 1. Receive the typed text and the save<br>2. Send the save event<br>3. Collect the editor state<br>4. Show the saved text with the status passed<br>5. Show the message of the key panic_editor_not_checked and keep the typed text when the scan failed<br>*Incoming Interface: PanicEditorViewModel.uiState*<br>*Outgoing Interface: PanicEditorViewModel.onEvent* | 1. Receive the event<br>2. Save the typed text of the button<br>3. Set the saved text and the status passed<br>4. Publish the new PanicEditorUiState with the status passed<br>5. Keep the typed text and show the not-checked state when the outcome is NotChecked<br>*Incoming Interface: PanicEditorViewModel.onEvent*<br>*Outgoing Interface: PanicTextComposer.save*<br>*Outgoing Interface: PanicEditorViewModel.uiState* | 1. Run the save<br>2. Wait for the start gate<br>3. Read the session type<br>4. Read the plan<br>5. Scan the typed text<br>6. Decide the precheck status<br>7. Store the custom text with its status<br>8. Return NotChecked when the scan failed<br>*Incoming Interface: PanicTextComposer.save*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: PreCheckService.scanText*<br>*Outgoing Interface: PanicTemplateRepository.saveCustom* | Return the Result with the hits: none with severity 3<br>*Interface: PreCheckService.scanText* | Return the SessionConfig<br>*Interface: SessionRepository.config* | Return the Entitlement<br>*Interface: EntitlementRepository.current* | 1. Return the stored PanicTemplate<br>2. Wait for the start gate<br>3. Read the owner id<br>4. Read the wall time<br>5. Request the IO dispatcher<br>6. Write the row<br>7. Request a sync after the write<br>*Incoming Interface: PanicTemplateRepository.saveCustom*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: PanicTemplateDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Store the row<br>*Interface: PanicTemplateDao.upsert* | Return the owner id<br>*Interface: AuthRepository.ownerId* | Receive the request<br>*Interface: SyncEngine.requestSync* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | Return when the owner id and the plan are loaded<br>*Interface: AppStartGate.await* |
| → Output State | Saved text of "Phòng vắng" shown with the status passed | — | Status PASSED, no mark | — | — | — | — | One row: owner, set sales, button empty_room, typed text, PASSED | — | — | — | — | — |

###### 3.1.7.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PanicButtons_UC_003_SQ_001

#### Sequence: LD_PanicButtons_UC_003_SQ_001 — Save a custom panic text that passes the precheck   (Scenario: LD_PanicButtons_UC_003_SC_MAIN_001)
Participants: P1=User · P2=PanicEditorPane · P3=PanicEditorViewModel · P4=PanicTextComposer · P5=PreCheckService · P6=SessionRepository · P7=EntitlementRepository · P8=PanicTemplateRepository · P9=PanicTemplateDao · P10=AuthRepository · P11=SyncEngine · P12=TimeSource · P13=AppDispatchers · P14=AppStartGate
Input States: PanicEditorPane = Editor displayed for the session type sales, three fields editable; PanicEditorViewModel = Attached, state editable; SessionRepository = Session in DRAFT, session type sales; AppStartGate = Plan and owner id loaded; EntitlementRepository = Plan Pro; PanicTemplateRepository = No custom row for empty_room
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveDirectorClock_INIT_SQ_001] | Step 2 only: S07 opens and the editor section attaches; no running session is needed (A-F09-213) |
| 2 | User | PanicEditorPane | type the text for the button "Phòng vắng" and tap the save control | — | async |  | Trigger: Touch, thread=Main |
| 2.1 | PanicEditorPane | PanicEditorViewModel | PanicEditorViewModel.onEvent(event) | PanicEditorUiEvent → Unit | sync |  | PanicEditorUiEvent.Save(empty_room, the typed text) (A-F09-121) |
| 2.1.1 | PanicEditorViewModel | PanicTextComposer | PanicTextComposer.save(sessionId, buttonCode, text) | String, String, String → PanicSaveOutcome | sync |  | main-safe suspend call on the Main scope (A-F09-120) |
| 2.1.1.1 | PanicTextComposer | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend call: returns at once when the owner id and the plan are loaded, otherwise after at most 2 s, before the plan is read (A-SP-51, A-F09-207) |
| 2.1.1.2 | PanicTextComposer | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | main-safe suspend call: the session type sales gives the set sales (A-F09-114) |
| 2.1.1.3 | PanicTextComposer | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | current value of the StateFlow: plan Pro, a Free plan would get the outcome Locked and no record |
| 2.1.1.4 | PanicTextComposer | PreCheckService | PreCheckService.scanText(sessionId, text) | String, String → Result<List<MatchHit>> | sync |  | main-safe suspend call, local dictionary, no network: the typed text holds no term that the dictionary lists; the result is a failure (IndexNotReady) when the index is not ready after at most 3 s (A-SP-51) |
| 2.1.1.5 | PanicTextComposer | PanicTextComposer | the scan returned a failure: the text counts as not checked, so store nothing and return NotChecked (internal) | — | self | break [the scan failed] | A-F09-206, A-SP-51, Output: PanicTextComposer = NotChecked, no record stored |
| 2.1.1.5.1 | PanicTextComposer | PanicEditorViewModel | return the outcome NotChecked to PanicEditorViewModel | — → PanicSaveOutcome | return |  | the typed text is never marked passed |
| 2.1.1.5.1.1 | PanicEditorViewModel | PanicEditorViewModel | reduce the outcome NotChecked into PanicEditorUiState: notChecked = true and the typed text is kept (internal) | — | self |  | thread=Main |
| 2.1.1.5.1.2 | PanicEditorViewModel | PanicEditorPane | PanicEditorViewModel.uiState() | — → PanicEditorUiState | async |  | thread=Main (collector registered in INIT), StateFlow emission |
| 2.1.1.5.1.2.1 | PanicEditorPane | PanicEditorPane | Draw the text of the key panic_editor_not_checked and keep the typed text in the field (internal) | — | self |  | thread=Main, Compose recomposition, the user can save again |
| 2.1.1.5.2 | — | — | — | — | — | end |  |
| 2.1.1.6 | PanicTextComposer | PanicTextComposer | find no hit with severity 3, so the status is PASSED and no mark is returned (internal) | — | self |  | A-F09-120, Output: PanicTextComposer = PASSED, 0 marks |
| 2.1.1.7 | PanicTextComposer | PanicTemplateRepository | PanicTemplateRepository.saveCustom(sessionType, buttonCode, text, status) | SessionType, String, String, PrecheckStatus → Result<PanicTemplate> | sync |  | main-safe suspend call, the record is stored in both cases: set sales, button empty_room, the typed text, status PASSED |
| 2.1.1.7.1 | PanicTemplateRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend call: the owner id is stamped only after the gate returned (A-SP-51, A-F09-207) |
| 2.1.1.7.2 | PanicTemplateRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id stamped on the row |
| 2.1.1.7.3 | PanicTemplateRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall time stamped as updated_at |
| 2.1.1.7.4 | PanicTemplateRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the write |
| 2.1.1.7.5 | PanicTemplateRepository | PanicTemplateDao | PanicTemplateDao.upsert(entity) | PanicTemplateEntity → Unit | sync |  | thread=Dispatchers.IO, one row (owner, set sales, button empty_room, text, status PASSED, dirty), unique by owner, set and button so that a second save updates it |
| 2.1.1.7.6 | PanicTemplateRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | reason LOCAL_WRITE, request only: the engine does nothing for a guest, offline or in LIVE (A-SP-14) |
| 2.1.2 | PanicEditorViewModel | PanicEditorViewModel | reduce the outcome Saved(PASSED, no marks) into PanicEditorUiState: the row of "Phòng vắng" holds the saved text with the status passed (internal) | — | self |  | thread=Main |
| 2.1.2.1 | PanicEditorViewModel | PanicEditorPane | PanicEditorViewModel.uiState() | — → PanicEditorUiState | async |  | thread=Main (collector registered in INIT), StateFlow emission |
| 2.1.2.1.1 | PanicEditorPane | PanicEditorPane | Draw the saved text of the button "Phòng vắng" with the status passed and no mark (internal) | — | self |  | thread=Main, Compose recomposition |

#### 3.1.7.2 Alternate Scenario

##### 3.1.7.2.1 Lock Custom Panic Text for the Free Plan

###### 3.1.7.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_PanicButtons_UC_003_SC_ALTERNATE_001<br>
**Sequence ID:** LD_PanicButtons_UC_003_SQ_002<br>
**Description:** A Free user opens the panic editor for the session type sales. The editor shows the three system templates as read-only text, disables the three custom fields, shows the label "Pro", and creates no custom record. Trigger: Touch

| Step | PanicEditorPane | PanicEditorViewModel | PanicTextComposer | SessionRepository | EntitlementRepository | PanicTemplateRepository | PanicTemplateDao | AuthRepository | AppDispatchers | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Editor section attached, not opened | — | — | Session in DRAFT, session type sales | Plan Free | Three system templates of the set sales, no custom row | — | — | — | Plan and owner id loaded |
| 1. Open the panic editor | 1. Receive the open<br>2. Send the open event<br>3. Collect the editor state<br>4. Show the locked editor<br>*Incoming Interface: PanicEditorViewModel.uiState*<br>*Outgoing Interface: PanicEditorViewModel.onEvent* | 1. Receive the event<br>2. Load the editor data<br>3. Set the locked state and the three system rows<br>4. Publish the new PanicEditorUiState locked, with the label "Pro"<br>*Incoming Interface: PanicEditorViewModel.onEvent*<br>*Outgoing Interface: PanicTextComposer.editorData*<br>*Outgoing Interface: PanicEditorViewModel.uiState* | 1. Run the load<br>2. Wait for the start gate<br>3. Read the session type<br>4. Read the plan<br>5. Read the templates of the set<br>6. Lock the editor for the Free plan<br>*Incoming Interface: PanicTextComposer.editorData*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: PanicTemplateRepository.templatesFor* | Return the SessionConfig<br>*Interface: SessionRepository.config* | Return the Entitlement<br>*Interface: EntitlementRepository.current* | 1. Return the templates<br>2. Read the owner id<br>3. Request the IO dispatcher<br>4. Read the rows of the set<br>*Incoming Interface: PanicTemplateRepository.templatesFor*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: PanicTemplateDao.forSet* | Return the rows<br>*Interface: PanicTemplateDao.forSet* | Return the owner id<br>*Interface: AuthRepository.ownerId* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | Return when the owner id and the plan are loaded<br>*Interface: AppStartGate.await* |
| → Output State | System templates as read-only text, three fields disabled, label "Pro" | — | Editor data locked, 0 custom records created | — | — | — | — | — | — | — |

###### 3.1.7.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PanicButtons_UC_003_SQ_002

#### Sequence: LD_PanicButtons_UC_003_SQ_002 — Lock the custom panic text for the Free plan   (Scenario: LD_PanicButtons_UC_003_SC_ALTERNATE_001)
Participants: P1=User · P2=PanicEditorPane · P3=PanicEditorViewModel · P4=PanicTextComposer · P5=SessionRepository · P6=EntitlementRepository · P7=PanicTemplateRepository · P8=PanicTemplateDao · P9=AuthRepository · P10=AppDispatchers · P11=AppStartGate
Input States: PanicEditorPane = Editor section attached, not opened; SessionRepository = Session in DRAFT, session type sales; AppStartGate = Plan and owner id loaded; EntitlementRepository = Plan Free; PanicTemplateRepository = Three system templates of the set sales, no custom row
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveDirectorClock_INIT_SQ_001] | Step 2 only: S07 opens and the editor section attaches; no running session is needed (A-F09-213) |
| 2 | User | PanicEditorPane | open the panic editor of the session type sales | — | async |  | Trigger: Touch, thread=Main |
| 2.1 | PanicEditorPane | PanicEditorViewModel | PanicEditorViewModel.onEvent(event) | PanicEditorUiEvent → Unit | sync |  | PanicEditorUiEvent.OpenEditor (A-F09-121) |
| 2.1.1 | PanicEditorViewModel | PanicTextComposer | PanicTextComposer.editorData(sessionId) | String → PanicEditorData | sync |  | main-safe suspend call on the Main scope (A-F09-120) |
| 2.1.1.1 | PanicTextComposer | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend call: returns at once when the owner id and the plan are loaded, otherwise after at most 2 s, before the plan is read (A-SP-51, A-F09-207) |
| 2.1.1.2 | PanicTextComposer | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | main-safe suspend call: the session type sales gives the set sales (A-F09-114) |
| 2.1.1.3 | PanicTextComposer | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | current value of the StateFlow: plan Free (a guest is always Free) |
| 2.1.1.4 | PanicTextComposer | PanicTemplateRepository | PanicTemplateRepository.templatesFor(sessionType) | SessionType → List<PanicTemplate> | sync |  | main-safe suspend call, thread=Dispatchers.IO inside: the three system templates of the set sales and no custom row |
| 2.1.1.4.1 | PanicTemplateRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id of the custom rows (none exist) |
| 2.1.1.4.2 | PanicTemplateRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the read |
| 2.1.1.4.3 | PanicTemplateRepository | PanicTemplateDao | PanicTemplateDao.forSet(setCode, ownerId) | String, String → List<PanicTemplateEntity> | sync |  | thread=Dispatchers.IO, the system rows and the rows of the owner for the set sales |
| 2.1.1.5 | PanicTextComposer | PanicTextComposer | the plan is Free, so build the editor data with locked = true and the three system texts as read-only rows, and create no record (internal) | — | self |  | A-F09-120, Output: PanicTextComposer = locked, 0 custom records created |
| 2.1.2 | PanicEditorViewModel | PanicEditorViewModel | reduce the editor data into PanicEditorUiState: locked, three rows with the system text and no custom text (internal) | — | self |  | thread=Main |
| 2.1.2.1 | PanicEditorViewModel | PanicEditorPane | PanicEditorViewModel.uiState() | — → PanicEditorUiState | async |  | thread=Main (collector registered in INIT), StateFlow emission |
| 2.1.2.1.1 | PanicEditorPane | PanicEditorPane | Draw the three system templates as read-only text, the three custom fields disabled and the label "Pro" (internal) | — | self |  | thread=Main, Compose recomposition |

#### 3.1.7.3 Edge Scenario

*None defined.*

#### 3.1.7.4 Exception Scenario

##### 3.1.7.4.1 Flag Custom Panic Text That Contains a Severity 3 Term

###### 3.1.7.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_PanicButtons_UC_003_SC_EXCEPTION_001<br>
**Sequence ID:** LD_PanicButtons_UC_003_SQ_003<br>
**Description:** A Pro user saves a text that contains the severity 3 term "trị dứt điểm". The precheck marks the phrase with the replacement "hỗ trợ cải thiện" within 300 ms, the record is stored with the status not passed, and Live keeps the system template for the button. Trigger: Touch

| Step | PanicEditorPane | PanicEditorViewModel | PanicTextComposer | PreCheckService | SessionRepository | EntitlementRepository | PanicTemplateRepository | PanicTemplateDao | AuthRepository | SyncEngine | TimeSource | AppDispatchers | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Editor displayed for the session type sales, three fields editable | Attached, state editable | — | Dictionary holds "trị dứt điểm", severity 3, replacement "hỗ trợ cải thiện" | Session in DRAFT, session type sales | Plan Pro | — | — | — | — | — | — | Plan and owner id loaded |
| 1. Save the typed text | 1. Receive the typed text and the save<br>2. Send the save event<br>3. Collect the editor state<br>4. Show the mark and the replacement<br>5. Show the message of the key panic_editor_not_checked and keep the typed text when the scan failed<br>*Incoming Interface: PanicEditorViewModel.uiState*<br>*Outgoing Interface: PanicEditorViewModel.onEvent* | 1. Receive the event<br>2. Save the typed text of the button<br>3. Set the status not passed and the severity 3 mark<br>4. Publish the new PanicEditorUiState with the status not passed and one mark<br>5. Keep the typed text and show the not-checked state when the outcome is NotChecked<br>*Incoming Interface: PanicEditorViewModel.onEvent*<br>*Outgoing Interface: PanicTextComposer.save*<br>*Outgoing Interface: PanicEditorViewModel.uiState* | 1. Run the save<br>2. Wait for the start gate<br>3. Read the session type<br>4. Read the plan<br>5. Scan the typed text<br>6. Decide the precheck status<br>7. Store the custom text with its status<br>8. Return NotChecked when the scan failed<br>*Incoming Interface: PanicTextComposer.save*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: PreCheckService.scanText*<br>*Outgoing Interface: PanicTemplateRepository.saveCustom* | Return one hit: "trị dứt điểm", severity 3, replacement "hỗ trợ cải thiện"<br>*Interface: PreCheckService.scanText* | Return the SessionConfig<br>*Interface: SessionRepository.config* | Return the Entitlement<br>*Interface: EntitlementRepository.current* | 1. Return the stored PanicTemplate<br>2. Wait for the start gate<br>3. Read the owner id<br>4. Read the wall time<br>5. Request the IO dispatcher<br>6. Write the row<br>7. Request a sync after the write<br>*Incoming Interface: PanicTemplateRepository.saveCustom*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: PanicTemplateDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Store the row<br>*Interface: PanicTemplateDao.upsert* | Return the owner id<br>*Interface: AuthRepository.ownerId* | Receive the request<br>*Interface: SyncEngine.requestSync* | Return the time<br>*Interface: TimeSource.nowMs* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | Return when the owner id and the plan are loaded<br>*Interface: AppStartGate.await* |
| → Output State | The phrase "trị dứt điểm" marked as severity 3 with the replacement "hỗ trợ cải thiện", status not passed | — | Status NOT_PASSED, one mark, text used in Live stays the system template | — | — | — | — | One row: owner, set sales, button empty_room, typed text, NOT_PASSED | — | — | — | — | — |

###### 3.1.7.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PanicButtons_UC_003_SQ_003

#### Sequence: LD_PanicButtons_UC_003_SQ_003 — Flag a custom panic text that contains a severity 3 term   (Scenario: LD_PanicButtons_UC_003_SC_EXCEPTION_001)
Participants: P1=User · P2=PanicEditorPane · P3=PanicEditorViewModel · P4=PanicTextComposer · P5=PreCheckService · P6=SessionRepository · P7=EntitlementRepository · P8=PanicTemplateRepository · P9=PanicTemplateDao · P10=AuthRepository · P11=SyncEngine · P12=TimeSource · P13=AppDispatchers · P14=AppStartGate
Input States: PanicEditorPane = Editor displayed for the session type sales, three fields editable; PanicEditorViewModel = Attached, state editable; PreCheckService = Dictionary holds "trị dứt điểm", severity 3, replacement "hỗ trợ cải thiện"; SessionRepository = Session in DRAFT, session type sales; AppStartGate = Plan and owner id loaded; EntitlementRepository = Plan Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_LiveDirectorClock_INIT_SQ_001] | Step 2 only: S07 opens and the editor section attaches; no running session is needed (A-F09-213) |
| 2 | User | PanicEditorPane | type the text for the button "Phòng vắng" and tap the save control | — | async |  | Trigger: Touch, thread=Main |
| 2.1 | PanicEditorPane | PanicEditorViewModel | PanicEditorViewModel.onEvent(event) | PanicEditorUiEvent → Unit | sync |  | PanicEditorUiEvent.Save(empty_room, the typed text) (A-F09-121) |
| 2.1.1 | PanicEditorViewModel | PanicTextComposer | PanicTextComposer.save(sessionId, buttonCode, text) | String, String, String → PanicSaveOutcome | sync |  | main-safe suspend call on the Main scope (A-F09-120) |
| 2.1.1.1 | PanicTextComposer | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend call: returns at once when the owner id and the plan are loaded, otherwise after at most 2 s, before the plan is read (A-SP-51, A-F09-207) |
| 2.1.1.2 | PanicTextComposer | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | main-safe suspend call: the session type sales gives the set sales (A-F09-114) |
| 2.1.1.3 | PanicTextComposer | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | current value of the StateFlow: plan Pro, a Free plan would get the outcome Locked and no record |
| 2.1.1.4 | PanicTextComposer | PreCheckService | PreCheckService.scanText(sessionId, text) | String, String → Result<List<MatchHit>> | sync |  | main-safe suspend call, local dictionary, no network: the typed text holds "trị dứt điểm", severity 3 in the dictionary with the replacement "hỗ trợ cải thiện"; the result is a failure (IndexNotReady) when the index is not ready after at most 3 s (A-SP-51) |
| 2.1.1.5 | PanicTextComposer | PanicTextComposer | the scan returned a failure: the text counts as not checked, so store nothing and return NotChecked (internal) | — | self | break [the scan failed] | A-F09-206, A-SP-51, Output: PanicTextComposer = NotChecked, no record stored |
| 2.1.1.5.1 | PanicTextComposer | PanicEditorViewModel | return the outcome NotChecked to PanicEditorViewModel | — → PanicSaveOutcome | return |  | the typed text is never marked passed |
| 2.1.1.5.1.1 | PanicEditorViewModel | PanicEditorViewModel | reduce the outcome NotChecked into PanicEditorUiState: notChecked = true and the typed text is kept (internal) | — | self |  | thread=Main |
| 2.1.1.5.1.2 | PanicEditorViewModel | PanicEditorPane | PanicEditorViewModel.uiState() | — → PanicEditorUiState | async |  | thread=Main (collector registered in INIT), StateFlow emission |
| 2.1.1.5.1.2.1 | PanicEditorPane | PanicEditorPane | Draw the text of the key panic_editor_not_checked and keep the typed text in the field (internal) | — | self |  | thread=Main, Compose recomposition, the user can save again |
| 2.1.1.5.2 | — | — | — | — | — | end |  |
| 2.1.1.6 | PanicTextComposer | PanicTextComposer | find a hit with severity 3, so the status is NOT_PASSED and the mark is the matched phrase "trị dứt điểm" with its replacement "hỗ trợ cải thiện" (internal) | — | self |  | A-F09-120, Output: PanicTextComposer = NOT_PASSED, one mark, the text used in Live stays the system template (A-F09-115) |
| 2.1.1.7 | PanicTextComposer | PanicTemplateRepository | PanicTemplateRepository.saveCustom(sessionType, buttonCode, text, status) | SessionType, String, String, PrecheckStatus → Result<PanicTemplate> | sync |  | main-safe suspend call, the record is stored in both cases: set sales, button empty_room, the typed text, status NOT_PASSED |
| 2.1.1.7.1 | PanicTemplateRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend call: the owner id is stamped only after the gate returned (A-SP-51, A-F09-207) |
| 2.1.1.7.2 | PanicTemplateRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id stamped on the row |
| 2.1.1.7.3 | PanicTemplateRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | wall time stamped as updated_at |
| 2.1.1.7.4 | PanicTemplateRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher of the write |
| 2.1.1.7.5 | PanicTemplateRepository | PanicTemplateDao | PanicTemplateDao.upsert(entity) | PanicTemplateEntity → Unit | sync |  | thread=Dispatchers.IO, one row (owner, set sales, button empty_room, text, status NOT_PASSED, dirty), unique by owner, set and button so that a second save updates it |
| 2.1.1.7.6 | PanicTemplateRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | reason LOCAL_WRITE, request only: the engine does nothing for a guest, offline or in LIVE (A-SP-14) |
| 2.1.2 | PanicEditorViewModel | PanicEditorViewModel | reduce the outcome Saved(NOT_PASSED, one mark) into PanicEditorUiState: the row of "Phòng vắng" with the status not passed and the mark of "trị dứt điểm" with the replacement "hỗ trợ cải thiện" (internal) | — | self |  | thread=Main |
| 2.1.2.1 | PanicEditorViewModel | PanicEditorPane | PanicEditorViewModel.uiState() | — → PanicEditorUiState | async |  | thread=Main (collector registered in INIT), StateFlow emission |
| 2.1.2.1.1 | PanicEditorPane | PanicEditorPane | Mark the phrase "trị dứt điểm" as severity 3 and show the replacement "hỗ trợ cải thiện" within 300 ms after the save (internal) | — | self |  | thread=Main, Compose recomposition |


## 3.2 Software Modes

The session phases (SRS 2.3, owner F10) are not changed by this function: DirectorClock and PanicController only follow the phase that LiveEngine writes into `LiveStateHolder` and that they read through `LiveStateReader.state`; neither of them depends on LiveEngine (A-F09-105, A-F09-113, A-F09-200). The table lists the modes of the three parts of the function.

| Mode | Description | Entry Condition | Exit Condition | Behavior |
| --- | --- | --- | --- | --- |
| Clock Stopped | The clock holds no plan and no tick loop | Application start, `DirectorClock.stop()` (it returns after the pending result writes, at most 500 ms) or the phase ENDED | `DirectorClock.start(sessionId)` is called once by LiveEngine, after the Guardian is armed and before the phase LIVE is published | `state().running` is false; no tick, no banner, no signal; acknowledgements and phase events are ignored |
| Clock Unavailable | The start failed on a read; the session stays LIVE | A read of `start` fails (A-F09-211) | `DirectorClock.stop()` or the next `start` of a later session | `state().unavailable` is true and `running` is false; the pane shows the text of the key `pane_unavailable` instead of the three values; no tick, no banner, no signal; F10 logs the failure and does not call `start` again |
| Clock Running (phases LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK) | The elapsed time counts from the monotonic clock every second | Start (elapsed 0, or the restored value after a crash); the first phase it receives may still be PRECHECK and changes nothing | Stop or the phase ENDED | Publishes the state every second; announces due milestones with a banner, the Ting and the vibration by the settings; sends the Guardian signals in every running phase (the Guardian ignores them while it is paused); the pauses of the session do not stop the count |
| Clock Past Plan | The elapsed time is at or beyond the planned duration | The elapsed time reaches `plannedSec` | Stop | The remaining time stays 00:00, the elapsed time keeps increasing, the phase is not changed by the clock |
| Banner Shown | One milestone is announced and unanswered | A milestone with a banner is due | "Xong" or "Bỏ qua" (result recorded), the next milestone with a banner (the banner is replaced, no result for the old one), or stop | One banner at a time; the buttons stay until answered; the clock and the panic buttons keep working |
| Panic Hidden | No buttons are loaded | Application start or the phase ENDED | The phase LIVE of a session | `buttons()` is empty and `popup().open` is false; `open` with a code that is not in the list does nothing (A-F09-204) |
| Panic Ready | The three buttons are loaded in memory, the popup is closed | The phase LIVE of a session, after `AppStartGate.await()` | A tap on a button, or the phase ENDED | The buttons stay at the edge in every running phase; a tap needs no I/O |
| Panic Popup Open | The popup of one button is displayed over the teleprompter | `open(buttonCode)` with a known code | `close()` or the phase ENDED | The teleprompter holds its position; the clock keeps running; the buttons stay |
| Editor Locked (S07) | The panic editor shows the system templates as read-only text and the label "Pro" | The plan is Free when the editor opens | The plan becomes Pro and the editor is opened again | The three fields are disabled and accept no character; no record is created |
| Editor Editable (S07) | The Pro user can type and save the text of each button | The plan is Pro when the editor opens | Detach of the section | A save scans the text, stores the record with the status passed or not passed and shows the marks; when the scan fails nothing is stored and the message of `panic_editor_not_checked` is shown (A-F09-206) |

## 3.3 Concurrency Model

Thread names use the dispatchers of `AppDispatchers`. The state of the clock is owned by one consumer coroutine on the Default dispatcher that takes the ticks, the phase events and the acknowledgements from a queue one at a time, so it needs no lock (A-F09-102). The clock uses neither the matcher dispatcher of the Guardian hot path nor any blocking call: the Guardian signal, the result record and the player calls return at once (A-F09-108). The result write runs in a result scope of the clock (SupervisorJob), so its failure never reaches the loop (A-F09-208).

| Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| Main | ClockBar, PanicPanel, PanicEditorPane, ClockPresenter, PanicPresenter, PanicEditorViewModel | Main dispatcher (`AppDispatchers.main`) | UI | Each pane state emission (every second for the clock), each touch, each save | ClockUiState, PanicUiState, PanicEditorUiState | StateFlow with each presenter as single writer; `DirectorClock.acknowledge` only queues and returns at once |
| Default (clock loop) | DirectorClock, MilestoneSchedule, FeedbackPolicy | Dispatchers.Default (`AppDispatchers.default`) | Normal-High (1 s budget of the banner) | One tick per second, each phase event, each acknowledgement | Plan, base time, announced notice, last processed second | Single consumer coroutine over a queue; the plan is immutable; no lock |
| Default (panic load) | PanicController | Dispatchers.Default, scope of the singleton (SupervisorJob, created at the first `buttons()` call, never cancelled) | Normal | The phase LIVE or ENDED of the session | One PanicState (buttons and popup) | The phase collector is the only loader; the collector and `open` / `close` change the one PanicState only by atomic `update`, so the popup is never open while the list is empty (A-F09-204) |
| Main (panic tap) | PanicController (`open`, `close`) | Caller thread (Main) | UI-High (300 ms budget) | Each tap on a panic button | PanicState | Memory only: one atomic update and one queued `holdForPopup` call when the update really changed the popup; no I/O, no lock |
| Default (result scope) | DirectorClock | Scope of the clock with SupervisorJob and an exception handler, on `AppDispatchers.io` inside the repository | Normal | Each answer "Xong" or "Bỏ qua" | One `MilestoneResult` value | The value is immutable; a failed write is logged with `TechLogStore.append` and ignored; `stop` waits for the pending writes at most 500 ms and does not cancel them (A-F09-221) |
| IO | MilestoneResultRepository, MilestoneResultDao, PanicTemplateRepository, PanicTemplateDao, TimelineRepository, CheckpointStore | Dispatchers.IO / Room executor | Background | Once at start (reads), at each answer (one write), at each save (one write) | Room tables | Main-safe suspend calls; a read result is handed to the loop as an immutable value; the result write runs in its own coroutine |
| Default (composer) | PanicTextComposer | The caller scope (Main) with main-safe calls | Normal | Each open and each save of the editor | Editor data | `PreCheckService.scanText` and the repositories are main-safe; the composer holds no state |

## 3.4 Resource Usage

The SRS gives no performance requirement for this function (SRS 4.1, 4.5): the 1 second of the banner and the clock and the 300 ms of the popup are acceptance parameters of the scenarios. The values below are estimates, not measurements (ASSUMPTION A-F09-124).

| No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Main | ClockBar, PanicPanel, ClockPresenter, PanicPresenter | 2 | 1 | 5 | Banner within 1 s; popup within 300 ms (ASSUMPTION A-F09-124) | ASSUMPTION A-F09-124: three small state objects and one banner; one recomposition per second for the clock text |
| 2 | Default (clock loop) | DirectorClock, MilestoneSchedule, FeedbackPolicy | 1 | 1 | 3 | 1 s tick, banner within 1 s (ASSUMPTION A-F09-124) | ASSUMPTION A-F09-124: the plan of a few dozen milestones, one base time, one announced notice; one tick per second does a few comparisons |
| 3 | Default (panic load) and Main (panic tap) | PanicController | 0.1 | 0 | 1 | Popup within 300 ms (ASSUMPTION A-F09-124) | Three texts of a few hundred characters held for the whole LIVE session; a tap changes one StateFlow |
| 4 | IO | Repositories and DAOs | 1 | 0 | 5 | No SRS limit (ASSUMPTION A-F09-124) | Reads at start; one small row per answer or save; idle otherwise |
| 5 | Total | All components of the function | 4 | 2 | 5 | SRS 5.4.1: the held data are the milestones with their states, one elapsed value and three panic texts (ASSUMPTION A-F09-124) | Steady values are summed; Peak values are not summed (the maximum is shown) because the peaks do not occur together |
